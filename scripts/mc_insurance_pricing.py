"""Monte Carlo for Chapter 8: the panel table by control set, and the rolling windows.

Protocol: ``docs/plans/active/2026-11-29_chapter_tables_protocol.md`` (sections 3 and 4). The
configuration below is the protocol's; ``test/integration/test_published_results.py`` checks
that the provenance file holds it, with this script's SHA-256.

**Panel.** 200 panels of the moderate insurance design (10 products, 120 months, a true
contemporaneous effect of -0.8, and an effect of the previous month's treatment). Each is fitted
with ``PanelDML`` (product effects, 5 folds of whole products, product-clustered standard
errors, ``RidgeCV(alphas=np.logspace(-3, 3, 13))`` for both learners) under two nuisance
treatments, ``basis_within`` and ``cre``, and four control sets. Every set holds the previous
month's treatment of the same product (each product's first month, which has none, is left out);
the sets add none, the four firm controls, the five macro controls, or both. With both, the
fit is the one ``validate_dgp_recovery`` makes. ``covered`` uses the interval the package
returns (normal critical values); ``covered_t`` uses ``t(N - 1)`` with ``N`` the number of
products with a scored row, computed here from the estimate and its SE (the package has no such
option). Each row counts the ``PanelNuisanceNotValidatedWarning`` its fit emitted.

**Rolling.** 200 draws of the full design (seed 42 is the chapter's listing). In each, product
zero's series (the months with three previous months, 3 to 119) is fitted with
``RollingWindowDML(window_size=40, step_size=5, n_folds=3, model_y="ridge", model_t="ridge",
random_state=0)``: it takes learners by name only. The controls are the nine columns of ``X``,
the treatment of the three previous months, and month-of-year indicators (``month % 12``; the
design's seasonal term, ``3 sin(2 pi month / 4)``, is a function of them). A window is ``pre``
when it ends before the regime break, ``post`` when it starts at or after it, and ``mixed``
otherwise; the break date is used to score windows, never to fit them. Pre and post windows are
compared with product zero's effect in that regime; mixed windows are reported as estimates
only. The break statistic of a draw is ``z = (first post estimate - last pre estimate) /
sqrt(se_post^2 + se_pre^2)``; those two windows do not overlap.

A fit that raises ``ValueError`` or ``LinAlgError``, and a window that ``RollingWindowDML``
skips, is kept as a row with its message and counts as not covering; a draw whose break test
lacks one of its two windows keeps its row with the reason and counts as not rejecting. Any
other exception stops the run.

Run from the root of the tree whose ``dml_ts`` it must use (it refuses another):

    PYTHONPATH=. python -B scripts/mc_insurance_pricing.py --workers 4 \\
        --output docs/audits/2026-11-19_time_series_dml --source-commit <sha>

``--pilot`` runs the protocol's pilot seeds instead; its output is not for publication.
"""

from __future__ import annotations

import os

THREAD_VARIABLES = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
for _name in THREAD_VARIABLES:  # set before NumPy loads: one BLAS thread in every process
    os.environ[_name] = "1"

import argparse  # noqa: E402
import csv  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import platform  # noqa: E402
import warnings  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402
import scipy  # noqa: E402
import sklearn  # noqa: E402
from scipy.stats import norm  # noqa: E402
from scipy.stats import t as student_t  # noqa: E402
from sklearn.linear_model import RidgeCV  # noqa: E402

import dml_ts  # noqa: E402
from dml_ts import PanelDML, RollingWindowDML  # noqa: E402
from dml_ts.dml import PanelNuisanceNotValidatedWarning  # noqa: E402
from dml_ts.validation import create_insurance_dgp  # noqa: E402

TREE = Path(__file__).resolve().parents[1]
if not Path(dml_ts.__file__).resolve().is_relative_to(TREE):
    raise SystemExit(f"dml_ts was imported from {dml_ts.__file__}, not from {TREE}")

CONFIG: dict[str, Any] = {
    "tables": "Chapter 8: tab:macro_monte_carlo, the rolling section, Exercises 8.1 and 8.2",
    "pilot_seeds": {"first": 9000, "count": 5},
    "panel": {
        "seeds": {"first": 42, "count": 200},
        "dgp": "create_insurance_dgp(realism='moderate', n_periods=120, n_products=10, "
        "true_tau=-0.8, seed=seed)",
        "target": -0.8,
        "rows": "kept, lag = dgp.treatment_history(1)",
        "control_sets": {
            "lag": "[lag]",
            "lag+firm": "[X[kept, :4], lag]",
            "lag+macro": "[X[kept, 4:], lag]",
            "lag+firm+macro": "[X[kept, :4], X[kept, 4:], lag]",
        },
        "nuisances": ["basis_within", "cre"],
        "estimator": "PanelDML(nuisance=..., model_y=learner, model_t=learner, "
        "fixed_effects='individual', inference='unit_cluster', n_folds=5, random_state=0)",
        "learner": "RidgeCV(alphas=np.logspace(-3, 3, 13)) for both nuisances",
        "intervals": "covered: the package's 95% interval (normal); covered_t: t(n_units - 1)",
    },
    "rolling": {
        "seeds": {"first": 42, "count": 200},
        "listing_seed": 42,
        "dgp": "create_insurance_dgp(realism='full', n_periods=120, n_products=10, "
        "true_tau=-0.8, seed=seed)",
        "rows": "kept, history = dgp.treatment_history(3); product 0's rows of kept",
        "controls": "[X, history, month-of-year indicators (month % 12 == k, k = 1..11)]",
        "estimator": "RollingWindowDML(window_size=40, step_size=5, n_folds=3, "
        "model_y='ridge', model_t='ridge', random_state=0)",
        "regimes": "pre: last month < regime_shift_period; post: first month >= it; "
        "mixed: otherwise (estimates only)",
        "truth": "pre: tau_by_product[0]; post: tau_by_product[0] * (1 + regime_shift)",
        "interval": "estimate +/- norm.ppf(0.975) * se",
        "break_statistic": "(first post - last pre) / sqrt(se_post^2 + se_pre^2); "
        "rejects when |z| > norm.ppf(0.975)",
    },
    "failures": "ValueError, LinAlgError or a skipped window: a row with the message, "
    "counted as not covering",
}
CONTROL_SETS = tuple(CONFIG["panel"]["control_sets"])
NUISANCES = tuple(CONFIG["panel"]["nuisances"])
N_FIRM = 4
WINDOW, STEP = 40, 5
Z = float(norm.ppf(0.975))

PANEL_FIELDS = (
    "seed",
    "nuisance",
    "design",
    "n_controls",
    "target",
    "n_used",
    "n_units",
    "estimate",
    "se",
    "lower",
    "upper",
    "covered",
    "covered_t",
    "not_validated_warnings",
    "other_warnings",
    "failure",
)
ROLLING_FIELDS = (
    "seed",
    "window",
    "first_month",
    "last_month",
    "center_month",
    "regime",
    "truth",
    "estimate",
    "se",
    "lower",
    "upper",
    "covered",
    "failure",
)


def learner() -> RidgeCV:
    return RidgeCV(alphas=np.logspace(-3, 3, 13))


def control_columns(design: str, X: np.ndarray, lag: np.ndarray) -> np.ndarray:
    columns = []
    if "firm" in design:
        columns.append(X[:, :N_FIRM])
    if "macro" in design:
        columns.append(X[:, N_FIRM:])
    columns.append(lag)
    return np.column_stack(columns)


def panel_draw(seed: int) -> list[dict]:
    target = CONFIG["panel"]["target"]
    dgp = create_insurance_dgp(
        realism="moderate", n_periods=120, n_products=10, true_tau=target, seed=seed
    )
    if dgp.X.shape[1] != N_FIRM + dgp.X_macro.shape[1] or not np.array_equal(
        dgp.X[:, N_FIRM:], dgp.X_macro
    ):
        raise RuntimeError("X is not [four firm controls, the macro controls]")
    kept, lag = dgp.treatment_history(1)
    rows = []
    for nuisance in NUISANCES:
        for design in CONTROL_SETS:
            controls = control_columns(design, dgp.X[kept], lag)
            row: dict[str, Any] = dict.fromkeys(PANEL_FIELDS, "")
            row.update(
                seed=seed,
                nuisance=nuisance,
                design=design,
                n_controls=controls.shape[1],
                target=target,
                covered=0,
                covered_t=0,
            )
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                try:
                    fit = PanelDML(
                        nuisance=nuisance,
                        model_y=learner(),
                        model_t=learner(),
                        fixed_effects="individual",
                        inference="unit_cluster",
                        n_folds=5,
                        random_state=0,
                    ).fit(
                        dgp.Y[kept],
                        dgp.T[kept],
                        controls,
                        dgp.product_index[kept],
                        dgp.time_index[kept],
                    )
                    critical = student_t.ppf(0.975, fit.n_units - 1)
                    row.update(
                        n_used=fit.n_periods,
                        n_units=fit.n_units,
                        estimate=float(fit.theta),
                        se=float(fit.se),
                        lower=float(fit.ci_lower),
                        upper=float(fit.ci_upper),
                        covered=int(fit.ci_lower <= target <= fit.ci_upper),
                        covered_t=int(abs(fit.theta - target) <= critical * fit.se),
                    )
                except (ValueError, np.linalg.LinAlgError) as exc:
                    row["failure"] = f"{type(exc).__name__}: {exc}"
            not_validated = [w for w in caught if w.category is PanelNuisanceNotValidatedWarning]
            others = sorted(
                {f"{w.category.__name__}: {w.message}" for w in caught}
                - {f"{w.category.__name__}: {w.message}" for w in not_validated}
            )
            row["not_validated_warnings"] = len(not_validated)
            row["other_warnings"] = " | ".join(others)
            rows.append(row)
    return rows


def rolling_draw(seed: int) -> tuple[list[dict], dict]:
    dgp = create_insurance_dgp(
        realism="full", n_periods=120, n_products=10, true_tau=-0.8, seed=seed
    )
    params = dgp.true_params
    assert params.tau_by_product is not None
    kept, history = dgp.treatment_history(3)
    mine = dgp.product_index[kept] == 0
    rows = kept[mine]
    months = dgp.time_index[rows]
    if not np.array_equal(months, np.arange(months[0], months[0] + len(months))):
        raise RuntimeError("product zero's months are not consecutive and in order")
    indicators = np.column_stack([(months % 12 == k).astype(float) for k in range(1, 12)])
    controls = np.column_stack([dgp.X[rows], history[mine], indicators])
    truth = {
        "pre": float(params.tau_by_product[0]),
        "post": float(params.tau_by_product[0] * (1 + params.regime_shift)),
    }
    rolling = RollingWindowDML(
        window_size=WINDOW,
        step_size=STEP,
        n_folds=3,
        model_y="ridge",
        model_t="ridge",
        random_state=0,
    )
    starts = range(0, len(rows) - WINDOW + 1, STEP)
    fitted: dict[int, tuple[float, float]] = {}
    message = ""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            rolling.fit(dgp.Y[rows], dgp.T[rows], controls, time_index=months)
            centers, estimates, ses = rolling.get_effects()
            fitted = {
                int(c): (float(e), float(s))
                for c, e, s in zip(centers, estimates, ses, strict=True)
            }
        except (ValueError, np.linalg.LinAlgError) as exc:
            message = f"{type(exc).__name__}: {exc}"
    skipped = " | ".join(
        sorted({str(w.message) for w in caught if issubclass(w.category, RuntimeWarning)})
    )
    windows = []
    for number, start in enumerate(starts):
        first, last = int(months[start]), int(months[start + WINDOW - 1])
        center = start + WINDOW // 2
        if last < params.regime_shift_period:
            regime = "pre"
        elif first >= params.regime_shift_period:
            regime = "post"
        else:
            regime = "mixed"
        row: dict[str, Any] = dict.fromkeys(ROLLING_FIELDS, "")
        row.update(
            seed=seed,
            window=number,
            first_month=first,
            last_month=last,
            center_month=int(months[center]),
            regime=regime,
            truth=truth.get(regime, ""),
            covered=0 if regime != "mixed" else "",
        )
        if center in fitted:
            estimate, se = fitted[center]
            row.update(estimate=estimate, se=se, lower=estimate - Z * se, upper=estimate + Z * se)
            if regime != "mixed":
                row["covered"] = int(abs(estimate - truth[regime]) <= Z * se)
        else:
            row["failure"] = message or skipped or "no estimate at this center"
        windows.append(row)
    pre = [w for w in windows if w["regime"] == "pre"][-1]
    post = [w for w in windows if w["regime"] == "post"][0]
    test: dict[str, Any] = {
        "seed": seed,
        "pre_window": pre["window"],
        "post_window": post["window"],
    }
    if pre["failure"] or post["failure"]:
        test.update(z="", rejects=0, failure="a window of the test has no estimate")
    else:
        post_estimate, pre_estimate = float(post["estimate"]), float(pre["estimate"])
        z = (post_estimate - pre_estimate) / math.hypot(float(post["se"]), float(pre["se"]))
        test.update(z=z, rejects=int(abs(z) > Z), failure="")
    # Every warning the draw's fits emitted (one per window that emitted it), the skipped
    # windows' included.
    counts = Counter(f"{w.category.__name__}: {w.message}" for w in caught)
    test["warnings"] = " | ".join(f"{n} x {text}" for text, n in sorted(counts.items()))
    return windows, test


def coverage_by_draw(windows: list[dict], regime: str) -> np.ndarray:
    """The share of a regime's windows that cover, draw by draw (windows of a draw overlap)."""
    by_seed: dict[int, list[int]] = {}
    for w in windows:
        if w["regime"] == regime:
            by_seed.setdefault(w["seed"], []).append(w["covered"])
    return np.array([np.mean(v) for _, v in sorted(by_seed.items())])


def panel_summary(rows: list[dict]) -> list[dict]:
    summary = []
    for nuisance in NUISANCES:
        for design in CONTROL_SETS:
            mine = [r for r in rows if r["nuisance"] == nuisance and r["design"] == design]
            fits = [r for r in mine if not r["failure"]]
            estimate = np.array([r["estimate"] for r in fits], dtype=float)
            se = np.array([r["se"] for r in fits], dtype=float)
            n = len(mine)
            coverage = sum(r["covered"] for r in mine) / n
            sd = float(estimate.std(ddof=1)) if len(fits) > 1 else math.nan
            summary.append(
                {
                    "nuisance": nuisance,
                    "design": design,
                    "n_controls": mine[0]["n_controls"],
                    "n_draws": n,
                    "n_failed": n - len(fits),
                    "bias": float(estimate.mean() - mine[0]["target"]) if fits else math.nan,
                    "empirical_sd": sd,
                    "mean_se": float(se.mean()) if fits else math.nan,
                    "n_covered": sum(r["covered"] for r in mine),
                    "coverage": coverage,
                    "mcse": math.sqrt(coverage * (1 - coverage) / n),
                    "n_covered_t": sum(r["covered_t"] for r in mine),
                    "not_validated_warnings": sum(r["not_validated_warnings"] for r in mine),
                }
            )
    return summary


def rolling_summary(windows: list[dict], tests: list[dict]) -> list[dict]:
    summary = []
    for regime in ("pre", "post", "mixed"):
        mine = [w for w in windows if w["regime"] == regime]
        fits = [w for w in mine if not w["failure"]]
        estimate = np.array([w["estimate"] for w in fits], dtype=float)
        se = np.array([w["se"] for w in fits], dtype=float)
        row = {
            "row": regime,
            "n_windows": len(mine),
            "n_failed": len(mine) - len(fits),
            "mean_estimate": float(estimate.mean()) if fits else math.nan,
            "mean_se": float(se.mean()) if fits else math.nan,
            "bias": "",
            "error_sd": "",
            "coverage": "",
            "mcse_by_draw": "",
        }
        if regime != "mixed":
            errors = np.array([w["estimate"] - w["truth"] for w in fits], dtype=float)
            by_draw = coverage_by_draw(windows, regime)
            row.update(
                bias=float(errors.mean()),
                error_sd=float(errors.std(ddof=1)),
                coverage=float(np.mean([w["covered"] for w in mine])),
                mcse_by_draw=float(by_draw.std(ddof=1) / math.sqrt(len(by_draw))),
            )
        summary.append(row)
    rejects = np.array([t["rejects"] for t in tests], dtype=float)
    z = np.array([t["z"] for t in tests if not t["failure"]], dtype=float)
    summary.append(
        {
            "row": "break_test",
            "n_windows": len(tests),
            "n_failed": sum(1 for t in tests if t["failure"]),
            "mean_estimate": float(z.mean()),
            "mean_se": "",
            "bias": "",
            "error_sd": float(z.std(ddof=1)),
            "coverage": float(rejects.mean()),
            "mcse_by_draw": float(math.sqrt(rejects.mean() * (1 - rejects.mean()) / len(rejects))),
        }
    )
    return summary


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-commit", required=True, help="Commit the tree was exported from.")
    parser.add_argument("--pilot", action="store_true", help="Run the pilot seeds only.")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("Use at least one worker.")

    def seeds(part: str) -> range:
        chosen = CONFIG["pilot_seeds"] if args.pilot else CONFIG[part]["seeds"]
        return range(chosen["first"], chosen["first"] + chosen["count"])

    args.output.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        panel = [row for draw in pool.map(panel_draw, seeds("panel")) for row in draw]
        rolled = list(pool.map(rolling_draw, seeds("rolling")))
    windows = [w for draw, _ in rolled for w in draw]
    tests = [test for _, test in rolled]
    outputs = {
        "insurance-panel-draws.csv": panel,
        "insurance-panel-summary.csv": panel_summary(panel),
        "insurance-rolling-draws.csv": windows,
        "insurance-rolling-tests.csv": tests,
        "insurance-rolling-summary.csv": rolling_summary(windows, tests),
    }
    for name, table in outputs.items():
        write_csv(args.output / name, table)
    script = Path(__file__).resolve()
    provenance = {
        "script": script.relative_to(TREE).as_posix(),
        "script_sha256": sha256(script),
        "source_commit": args.source_commit,
        "pilot": args.pilot,
        "config": CONFIG,
        "dml_ts": Path(dml_ts.__file__).resolve().relative_to(TREE).as_posix(),
        "versions": {
            "python": platform.python_version(),
            "dml_ts": dml_ts.__version__,
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "scikit-learn": sklearn.__version__,
        },
        "threads": {name: os.environ[name] for name in THREAD_VARIABLES},
        "outputs": {name: sha256(args.output / name) for name in outputs},
    }
    (args.output / "insurance-provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    for line in outputs["insurance-panel-summary.csv"] + outputs["insurance-rolling-summary.csv"]:
        print(
            ", ".join(
                f"{k}={v:.4f}" if isinstance(v, float) else f"{k}={v}" for k, v in line.items()
            )
        )


if __name__ == "__main__":
    main()
