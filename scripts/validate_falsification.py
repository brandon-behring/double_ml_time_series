"""Paired stress experiments for the public DML estimators. Run from the repo root.

Four scenarios, each two or three rows computed on the same draws (one fit with two standard
errors in ``serial``, two or three fits in the others), so that a difference between the rows of
a scenario is a difference of method or of design and not of data:

- ``serial``: persistent scores, the lag-zero standard error against the HAC one;
- ``overlap``: a balanced binary treatment against one with weak overlap;
- ``weekly_shocks``: a panel with shocks shared by all units in a week, fitted with unit effects,
  with unit and week effects, and with unit and week effects and two-way clustering;
- ``hidden_confounder``: a common cause left out of the controls against the same data with it.

The configuration is ``CONFIG``, which the protocol
``docs/plans/active/2026-11-30_falsification_protocol.md`` prints as amended. A run whose seed and
repetitions are the protocol's is the archived run; any other is marked a pilot in its
provenance file.

``serial``, ``overlap`` and ``hidden_confounder`` fit ``Ridge(alpha=1.0)`` on the controls as
given, which is what dml_ts built for the name ``"ridge"`` until release 1.1.4. They pass it as
an object, because from 1.2.0 on the name builds a ridge on standardized controls.
"""

import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd
import scipy
import sklearn
import temporalcv
from scipy.stats import binomtest
from sklearn.linear_model import Ridge, RidgeCV
from temporalcv import newey_west_se
from threadpoolctl import threadpool_limits

import dml_ts
from dml_ts import PanelDML, TemporalPLRDML, double_ml

TREE = Path(__file__).resolve().parents[1]
if not Path(dml_ts.__file__).resolve().is_relative_to(TREE):
    raise SystemExit(f"dml_ts was imported from {dml_ts.__file__}, not from {TREE}")

CONFIG = {
    "target": 2.0,
    "nominal": 0.95,
    "master_seed": 20261130,
    "repetitions": 500,
    "streams": "numpy SeedSequence([master_seed, replication]).spawn(4), one stream a scenario",
    "serial": {
        "n": 360,
        "ar_coefficient": 0.8,
        "estimator": "TemporalPLRDML",
        "n_lags": 0,
        "n_splits": 3,
        "learner": "Ridge(alpha=1.0) for both nuisances",
        "random_state": 42,
        "methods": {"lag0": "newey_west_se with bandwidth 0", "hac": "the fit's own HAC SE"},
    },
    "overlap": {
        "n": 360,
        "estimator": "double_ml",
        "n_folds": 3,
        "learner": "Ridge(alpha=1.0) for both nuisances",
        "random_state": 42,
        "methods": {"balanced": 0.5, "weak": [0.05, 0.95]},
    },
    "weekly_shocks": {
        "units": 24,
        "weeks": 16,
        "estimator": "PanelDML",
        "nuisance": "basis_within",
        "learner": "RidgeCV(alphas=np.logspace(-3, 3, 13)) for both nuisances",
        "n_folds": 3,
        "random_state": 42,
        "methods": {
            "unit_effects": ["individual", "unit_cluster"],
            "unit_week_effects": ["twoway", "unit_cluster"],
            "unit_week_effects_two_way_se": ["twoway", "two_way_cluster"],
        },
    },
    "hidden_confounder": {
        "n": 360,
        "estimator": "double_ml",
        "n_folds": 3,
        "learner": "Ridge(alpha=1.0) for both nuisances",
        "random_state": 42,
        "methods": {"observed_only": "controls x", "include_confounder": "controls x and u"},
    },
    "failures": (
        "a fit that raises ValueError or LinAlgError, or returns a non-finite estimate or a "
        "standard error that is not positive, stays in the draws as a row with its message; "
        "coverage is reported over the successful fits and over all attempted fits"
    ),
    "checks": {
        "monte_carlo_se_multiple": 4,
        "bias": {"observed_only": 0.5, "include_confounder": 0.0},
        "paired_coverage_gain": ["hac", "unit_week_effects", "include_confounder"],
        "coverage_near_nominal": ["balanced", "include_confounder"],
        "larger_sampling_sd": ["weak", "balanced"],
        "max_failed_share": 0.02,
    },
}

TARGET = CONFIG["target"]
NOMINAL = CONFIG["nominal"]
if NOMINAL != 0.95:
    raise SystemExit("the critical value below is the two-sided 95% one")
CRITICAL = NormalDist().inv_cdf(0.975)
METHODS = {
    scenario: tuple(CONFIG[scenario]["methods"])
    for scenario in ("serial", "overlap", "weekly_shocks", "hidden_confounder")
}
FIELDS = ("replication", "scenario", "method", "estimate", "se", "covered", "failure")
THREAD_VARIABLES = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "DML_N_JOBS")


def panel_learner() -> RidgeCV:
    return RidgeCV(alphas=np.logspace(-3, 3, 13))


def ridge_of_1_1_4() -> Ridge:
    """The learner that dml_ts built for the name ``"ridge"`` until 1.1.4, as a new object."""
    return Ridge(alpha=1.0)


def failure_text(exc: Exception) -> str:
    """The failure cell of a fit that raised: the exception's type and message, never empty."""
    return f"{type(exc).__name__}: {exc}"


def run_replication(key):
    """Each scenario has an independent stream and its methods share a draw."""
    master_seed, rep = key
    streams = np.random.SeedSequence([master_seed, rep]).spawn(4)
    rows = []

    def record(scenario, method, estimate, se):
        if not np.isfinite([estimate, se]).all() or se <= 0:
            rows.append(
                (rep, scenario, method, None, None, None, "Non-finite estimate or nonpositive SE")
            )
            return
        covered = int(abs(estimate - TARGET) <= CRITICAL * se)
        rows.append((rep, scenario, method, estimate, se, covered, ""))

    def estimate(scenario, name, estimator, *args):
        try:
            fit = estimator(*args)
            record(scenario, name, fit.theta, fit.se)
        except (ValueError, np.linalg.LinAlgError) as exc:
            rows.append((rep, scenario, name, None, None, None, failure_text(exc)))

    serial = CONFIG["serial"]
    n = serial["n"]
    rho = serial["ar_coefficient"]
    rng = np.random.default_rng(streams[0])
    x = rng.normal(size=(n, 2))
    shocks = rng.normal(size=(n, 2))
    for i in range(1, n):
        shocks[i] = rho * shocks[i - 1] + 0.6 * shocks[i]
    t = x[:, 0] + shocks[:, 0]
    y = TARGET * t + x[:, 1] + shocks[:, 1]
    temporal = TemporalPLRDML(
        n_lags=serial["n_lags"],
        n_splits=serial["n_splits"],
        model_y=ridge_of_1_1_4(),
        model_t=ridge_of_1_1_4(),
        random_state=serial["random_state"],
    )
    try:
        fit = temporal.fit(y, t, x)
    except (ValueError, np.linalg.LinAlgError) as exc:
        rows.extend(
            (rep, "serial", method, None, None, None, failure_text(exc))
            for method in ("lag0", "hac")
        )
    else:
        try:
            lag_zero = newey_west_se(fit.influence_scores, bandwidth=0).se
        except (ValueError, np.linalg.LinAlgError) as exc:
            rows.append((rep, "serial", "lag0", None, None, None, failure_text(exc)))
        else:
            record("serial", "lag0", fit.theta, lag_zero)
        record("serial", "hac", fit.theta, fit.se)

    def plr(design):
        def fit(y, t, x):
            return double_ml(
                y,
                t,
                x,
                n_folds=design["n_folds"],
                model=ridge_of_1_1_4(),
                random_state=design["random_state"],
            )

        return fit

    overlap = CONFIG["overlap"]
    n = overlap["n"]
    rng = np.random.default_rng(streams[1])
    x = rng.choice([-1.0, 1.0], size=(n, 1))
    draws, noise = rng.random(n), rng.normal(size=n)
    low, high = overlap["methods"]["weak"]
    for name, propensity in (
        ("balanced", overlap["methods"]["balanced"]),
        ("weak", np.where(x[:, 0] > 0, high, low)),
    ):
        t = (draws < propensity).astype(float)
        estimate("overlap", name, plr(overlap), TARGET * t + x[:, 0] + noise, t, x)

    panel = CONFIG["weekly_shocks"]
    units, weeks = panel["units"], panel["weeks"]
    rng = np.random.default_rng(streams[2])
    unit = np.repeat(np.arange(units), weeks)
    date = np.tile(np.arange(weeks), units)
    x = rng.normal(size=(len(unit), 2))
    t = x[:, 0] + rng.normal(size=weeks)[date] + rng.normal(size=len(unit))
    y = (
        TARGET * t
        + x[:, 1]
        + rng.normal(size=units)[unit]
        + rng.normal(size=weeks)[date]
        + rng.normal(size=len(unit))
    )
    for name, (fixed_effects, inference) in panel["methods"].items():
        fitter = PanelDML(
            nuisance=panel["nuisance"],
            model_y=panel_learner(),
            model_t=panel_learner(),
            fixed_effects=fixed_effects,
            inference=inference,
            n_folds=panel["n_folds"],
            random_state=panel["random_state"],
        )
        estimate("weekly_shocks", name, fitter.fit, y, t, x, unit, date)

    hidden = CONFIG["hidden_confounder"]
    n = hidden["n"]
    rng = np.random.default_rng(streams[3])
    x = rng.normal(size=(n, 2))
    u = rng.normal(size=n)
    t = x[:, 0] + u + rng.normal(size=n)
    y = TARGET * t + x[:, 1] + u + rng.normal(size=n)
    for name, controls in (("observed_only", x), ("include_confounder", np.column_stack([x, u]))):
        estimate("hidden_confounder", name, plr(hidden), y, t, controls)
    return rows


def run_study(repetitions, workers, master_seed):
    keys = [(master_seed, rep) for rep in range(repetitions)]
    with threadpool_limits(limits=1):
        if workers == 1:
            rows = [run_replication(key) for key in keys]
        else:
            with ProcessPoolExecutor(
                max_workers=workers, initializer=threadpool_limits, initargs=(1,)
            ) as pool:
                rows = list(pool.map(run_replication, keys, chunksize=4))
    return pd.DataFrame.from_records((row for batch in rows for row in batch), columns=FIELDS)


def summarize(draws, repetitions=None):
    """Pair by replication and named reference, including explicit rows for failed fits.

    ``coverage`` is over the successful fits. ``coverage_of_attempted`` counts a failed fit as an
    interval that does not cover. ``nominal_in_interval`` says whether the nominal rate lies in
    the exact binomial 95% interval of ``coverage``; it is False when no fit of the row succeeded.
    """
    if "master_seed" in draws and draws.master_seed.nunique(dropna=False) != 1:
        raise ValueError("A study must have one master seed")
    if draws.empty:
        raise ValueError("A study requires replication rows")
    if repetitions is None:
        repetitions = int(draws.replication.max()) + 1
    expected = pd.MultiIndex.from_tuples(
        [
            (rep, scenario, method)
            for rep in range(repetitions)
            for scenario, methods in METHODS.items()
            for method in methods
        ],
        names=["replication", "scenario", "method"],
    )
    indexed = draws.set_index(expected.names)
    if not indexed.index.is_unique or not indexed.index.sort_values().equals(
        expected.sort_values()
    ):
        raise ValueError("Missing, duplicate or unexpected replication/scenario/method rows")
    draws = indexed.reindex(expected).reset_index()
    success = draws.failure.fillna("").eq("")
    numeric = ["estimate", "se", "covered"]
    ok = draws.loc[success, numeric]
    if not np.isfinite(ok.to_numpy(dtype=float)).all() or (ok.se <= 0).any():
        raise ValueError("A successful fit requires a finite estimate, positive SE and coverage")
    if draws.loc[~success, numeric].notna().any().any():
        raise ValueError("A failed fit must leave its estimate, SE and coverage unavailable")
    reconstructed = (ok.estimate - TARGET).abs() <= CRITICAL * ok.se
    if not ok.covered.eq(reconstructed.astype(int)).all():
        raise ValueError("Archived coverage disagrees with the estimate and SE")
    output = []
    for scenario, methods in METHODS.items():
        group = draws.loc[draws.scenario == scenario]
        paired = group.pivot(index="replication", columns="method", values="covered")
        reference = methods[0]
        for method in methods:
            data = group.loc[group.method == method]
            ok = data.loc[data.failure.fillna("").eq("")]
            covered = int(ok.covered.sum())
            coverage = ok.covered.mean()
            interval = binomtest(covered, len(ok)).proportion_ci() if len(ok) else (np.nan, np.nan)
            diff = (paired[method] - paired[reference]).dropna()
            output.append(
                {
                    "scenario": scenario,
                    "method": method,
                    "attempted": len(data),
                    "successful": len(ok),
                    "failed": len(data) - len(ok),
                    "bias": ok.estimate.mean() - TARGET,
                    "empirical_sd": ok.estimate.std(),
                    "mean_se": ok.se.mean(),
                    "covered": covered,
                    "coverage": coverage,
                    "coverage_of_attempted": covered / len(data),
                    "coverage_mcse": np.sqrt(coverage * (1 - coverage) / len(ok))
                    if len(ok)
                    else np.nan,
                    "coverage_lower": interval[0],
                    "coverage_upper": interval[1],
                    "nominal_in_interval": bool(len(ok) and interval[0] <= NOMINAL <= interval[1]),
                    "paired_reference": reference,
                    "paired_n": len(diff),
                    "coverage_change": diff.mean(),
                    "paired_mcse": diff.std() / np.sqrt(len(diff)) if len(diff) > 1 else np.nan,
                }
            )
    return pd.DataFrame(output)


def check_controls(summary):
    """Check the directions the designs imply, and that few fits failed.

    Checked against four Monte Carlo standard errors: the two biases of the hidden-confounder
    design; a paired gain in coverage for ``hac`` over ``lag0``, for ``unit_week_effects`` over
    ``unit_effects`` and for ``include_confounder`` over ``observed_only``; and coverage near
    the nominal rate for ``balanced`` and ``include_confounder``, the two rows that carry no
    stress (the choice is the protocol's: the model of ``weak`` holds as well, and its coverage
    is not checked).

    Checked with no margin: that the sampling SD under weak overlap exceeds the balanced one,
    and that no row has more failed fits than the configured share of its attempts.

    Not checked: that ``hac``, ``weak`` or any panel interval covers at the nominal rate. A
    gain over a reference is not calibration; the summary's ``nominal_in_interval`` column
    says, row by row, whether the nominal rate lies in the coverage's exact binomial interval.
    """
    checks = CONFIG["checks"]
    multiple = checks["monte_carlo_se_multiple"]
    rows = summary.set_index("method")
    too_many = rows.loc[rows.failed > checks["max_failed_share"] * rows.attempted, "failed"]
    if len(too_many):
        listed = ", ".join(f"{method} {int(count)}" for method, count in too_many.items())
        raise ValueError(
            f"More failed fits than {checks['max_failed_share']:.0%} of a row: {listed}"
        )
    for method, expected_bias in checks["bias"].items():
        row = rows.loc[method]
        if (
            row.successful < 2
            or not np.isfinite([row.bias, row.empirical_sd]).all()
            or abs(row.bias - expected_bias) > multiple * row.empirical_sd / np.sqrt(row.successful)
        ):
            raise ValueError(f"{method}: estimated bias {row.bias} disagrees with {expected_bias}")
    for method in checks["paired_coverage_gain"]:
        row = rows.loc[method]
        if row.paired_n < 2 or not row.coverage_change > multiple * row.paired_mcse:
            raise ValueError(f"{method}: expected a detectable paired coverage gain")
    for method in checks["coverage_near_nominal"]:
        row = rows.loc[method]
        tolerance = multiple * np.sqrt(NOMINAL * (1 - NOMINAL) / max(row.successful, 1))
        if row.successful < 2 or not abs(row.coverage - NOMINAL) <= tolerance:
            raise ValueError(
                f"{method}: coverage {row.coverage} is not within {tolerance:.4f} of {NOMINAL}"
            )
    larger, smaller = checks["larger_sampling_sd"]
    if not rows.loc[larger, "empirical_sd"] > rows.loc[smaller, "empirical_sd"]:
        raise ValueError("Weak overlap should increase sampling variability in this design")


def compare_with_archive(summary, archive: Path, rtol: float = 1e-6):
    """Raise unless ``summary`` equals the archived one: labels and counts exactly, the other
    numbers to a relative ``rtol`` or an absolute 1e-12 (another processor may round a fit
    differently)."""
    stored = pd.read_csv(Path(archive) / "stress-summary.csv", float_precision="round_trip")
    if list(stored.columns) != list(summary.columns) or len(stored) != len(summary):
        raise ValueError("The archived summary has other rows or columns than this run's")
    for column in summary.columns:
        new, old = summary[column], stored[column]
        if pd.api.types.is_float_dtype(new):
            same = np.isclose(
                new.to_numpy(float), old.to_numpy(float), rtol=rtol, atol=1e-12, equal_nan=True
            )
        else:
            same = (new.astype(str) == old.astype(str)).to_numpy()
        if not same.all():
            row = int(np.flatnonzero(~same)[0])
            raise ValueError(
                f"{summary.method[row]}, {column}: this run gives {new[row]!r}, "
                f"the archive {old[row]!r}"
            )


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(
        description="Paired stress experiments for the public DML estimators."
    )
    parser.add_argument("--repetitions", type=int, default=CONFIG["repetitions"])
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--seed", type=int, default=CONFIG["master_seed"])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-commit", default="", help="Commit the run was exported from.")
    parser.add_argument(
        "--compare",
        type=Path,
        default=None,
        help="Folder of an archived run: fail unless this run's summary equals its summary.",
    )
    parser.add_argument(
        "--check-controls",
        action="store_true",
        help="Apply design-specific checks of direction to the completed study.",
    )
    args = parser.parse_args()
    if min(args.repetitions, args.workers) < 1:
        parser.error("repetitions and workers must be positive")
    args.output.mkdir(parents=True, exist_ok=True)
    draws = run_study(args.repetitions, args.workers, args.seed)
    draws.insert(0, "master_seed", args.seed)
    with (args.output / "stress-draws.csv.gz").open("wb") as target:
        with gzip.GzipFile(filename="", mode="wb", fileobj=target, mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8", newline="") as stream:
                draws.to_csv(stream, index=False, quoting=csv.QUOTE_MINIMAL)
    summary = summarize(draws, args.repetitions)
    summary.to_csv(args.output / "stress-summary.csv", index=False)
    script = Path(__file__).resolve()
    outputs = ("stress-draws.csv.gz", "stress-summary.csv")
    provenance = {
        "script": script.relative_to(TREE).as_posix(),
        "script_sha256": sha256(script),
        "source_commit": args.source_commit,
        "pilot": (args.seed, args.repetitions) != (CONFIG["master_seed"], CONFIG["repetitions"]),
        "master_seed": args.seed,
        "repetitions": args.repetitions,
        "config": CONFIG,
        "dml_ts": Path(dml_ts.__file__).resolve().relative_to(TREE).as_posix(),
        "versions": {
            "python": platform.python_version(),
            "dml_ts": dml_ts.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "scikit-learn": sklearn.__version__,
            "temporalcv": temporalcv.__version__,
        },
        "threads": {name: os.environ.get(name, "") for name in THREAD_VARIABLES},
        "outputs": {name: sha256(args.output / name) for name in outputs},
    }
    (args.output / "stress-provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(summary.to_string(index=False))
    if args.compare is not None:
        compare_with_archive(summary, args.compare)
    if args.check_controls:
        check_controls(summary)


if __name__ == "__main__":
    main()
