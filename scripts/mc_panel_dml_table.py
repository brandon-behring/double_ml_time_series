"""Monte Carlo for Chapter 6's table ``tab:panel_monte_carlo``.

Protocol: ``docs/plans/active/2026-11-29_chapter_tables_protocol.md`` (section 2). The
configuration below is the protocol's; ``test/integration/test_published_results.py`` checks
that the provenance file holds it, with this script's SHA-256.

One panel design: 40 units of 15 periods, a true slope of 2, unit effects that enter the
treatment and the outcome, two controls drawn independently of the unit effects, confounding
linear in the first control, and no period effects. Three fits per panel, each with
``RidgeCV(alphas=np.logspace(-3, 3, 13))`` for both learners:

- ``pooled``: ``double_ml`` on the stacked rows (5 folds of rows; its standard error treats
  the rows as independent);
- ``individual`` and ``twoway``: ``PanelDML(nuisance="basis_within")`` with unit or two-way
  effects (5 folds of whole units, unit-clustered standard error).

``covered`` uses the interval the package returns (normal critical values). ``covered_t``
uses ``t(N - 1)`` critical values with ``N`` the number of units with a scored row, computed
here from the estimate and its SE (the package has no such option); it is left empty for the
pooled fit, whose SE is not clustered. A fit that raises ``ValueError`` or ``LinAlgError`` is
kept as a row with its exception and counts as not covering; any other exception stops the run.

Run from the root of the tree whose ``dml_ts`` it must use (it refuses another):

    PYTHONPATH=. python -B scripts/mc_panel_dml_table.py --workers 4 \\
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
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any, Literal  # noqa: E402

import numpy as np  # noqa: E402
import scipy  # noqa: E402
import sklearn  # noqa: E402
from scipy.stats import t as student_t  # noqa: E402
from sklearn.linear_model import RidgeCV  # noqa: E402

import dml_ts  # noqa: E402
from dml_ts import PanelDML, double_ml  # noqa: E402
from dml_ts.dml.double_ml import DMLResult  # noqa: E402
from dml_ts.dml.temporal_plr_dml import PanelDMLResult  # noqa: E402

TREE = Path(__file__).resolve().parents[1]
if not Path(dml_ts.__file__).resolve().is_relative_to(TREE):
    raise SystemExit(f"dml_ts was imported from {dml_ts.__file__}, not from {TREE}")

CONFIG: dict[str, Any] = {
    "table": "Chapter 6, tab:panel_monte_carlo",
    "seeds": {"first": 1000, "count": 100},
    "pilot_seeds": {"first": 9000, "count": 5},
    "design": {
        "n_units": 40,
        "n_periods": 15,
        "true_tau": 2.0,
        "draws": "rng = np.random.default_rng(seed); alpha_i = rng.normal(size=40); "
        "X = rng.normal(size=(600, 2)); T = 0.5 X[:, 0] + 0.8 alpha_i + rng.normal(size=600); "
        "Y = 2 T + X[:, 0] + alpha_i + rng.normal(size=600); rows unit-major",
    },
    "learner": "RidgeCV(alphas=np.logspace(-3, 3, 13)) for both nuisances",
    "methods": {
        "pooled": "double_ml(Y, T, X, n_folds=5, model=learner, random_state=0)",
        "individual": "PanelDML(nuisance='basis_within', fixed_effects='individual', "
        "inference='unit_cluster', n_folds=5, random_state=0)",
        "twoway": "PanelDML(nuisance='basis_within', fixed_effects='twoway', "
        "inference='unit_cluster', n_folds=5, random_state=0)",
    },
    "intervals": "covered: the package's 95% interval (normal); covered_t: t(n_units - 1) "
    "critical value, PanelDML fits only",
    "failures": "ValueError or LinAlgError: a row with the exception, counted as not covering",
}
METHODS = ("pooled", "individual", "twoway")
FIXED_EFFECTS: dict[str, Literal["individual", "twoway"]] = {
    "individual": "individual",
    "twoway": "twoway",
}
FIELDS = (
    "seed",
    "method",
    "theta",
    "se",
    "ci_lower",
    "ci_upper",
    "covered",
    "covered_t",
    "n_scored",
    "n_units",
    "warnings",
    "error",
)


def learner() -> RidgeCV:
    return RidgeCV(alphas=np.logspace(-3, 3, 13))


def panel(seed: int) -> tuple[np.ndarray, ...]:
    design = CONFIG["design"]
    n_units, n_periods = design["n_units"], design["n_periods"]
    rng = np.random.default_rng(seed)
    n = n_units * n_periods
    unit = np.repeat(np.arange(n_units), n_periods)
    date = np.tile(np.arange(n_periods), n_units)
    alpha = rng.normal(size=n_units)[unit]
    X = rng.normal(size=(n, 2))
    T = 0.5 * X[:, 0] + 0.8 * alpha + rng.normal(size=n)
    Y = design["true_tau"] * T + X[:, 0] + alpha + rng.normal(size=n)
    return Y, T, X, unit, date


def fit_row(
    seed: int,
    method: str,
    Y: np.ndarray,
    T: np.ndarray,
    X: np.ndarray,
    unit: np.ndarray,
    date: np.ndarray,
) -> dict[str, Any]:
    truth = CONFIG["design"]["true_tau"]
    row: dict[str, Any] = dict.fromkeys(FIELDS, "")
    row.update(seed=seed, method=method, covered=0)
    fit: DMLResult | PanelDMLResult
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            if method == "pooled":
                fit = double_ml(Y, T, X, n_folds=5, model=learner(), random_state=0)
                row["n_scored"] = len(Y)
            else:
                panel_fit = PanelDML(
                    nuisance="basis_within",
                    model_y=learner(),
                    model_t=learner(),
                    fixed_effects=FIXED_EFFECTS[method],
                    inference="unit_cluster",
                    n_folds=5,
                    random_state=0,
                ).fit(Y, T, X, unit, date)
                row["n_scored"] = panel_fit.n_periods
                row["n_units"] = panel_fit.n_units
                critical = student_t.ppf(0.975, panel_fit.n_units - 1)
                row["covered_t"] = int(abs(panel_fit.theta - truth) <= critical * panel_fit.se)
                fit = panel_fit
            row.update(
                theta=float(fit.theta),
                se=float(fit.se),
                ci_lower=float(fit.ci_lower),
                ci_upper=float(fit.ci_upper),
                covered=int(fit.ci_lower <= truth <= fit.ci_upper),
            )
        except (ValueError, np.linalg.LinAlgError) as exc:
            row["error"] = f"{type(exc).__name__}: {exc}"
            if method != "pooled":
                row["covered_t"] = 0
    row["warnings"] = " | ".join(sorted({f"{w.category.__name__}: {w.message}" for w in caught}))
    return row


def run_seed(seed: int) -> list[dict[str, Any]]:
    Y, T, X, unit, date = panel(seed)
    return [fit_row(seed, method, Y, T, X, unit, date) for method in METHODS]


def summarize(rows: list[dict]) -> list[dict]:
    truth = CONFIG["design"]["true_tau"]
    summary = []
    for method in METHODS:
        mine = [r for r in rows if r["method"] == method]
        fits = [r for r in mine if not r["error"]]
        theta = np.array([r["theta"] for r in fits], dtype=float)
        se = np.array([r["se"] for r in fits], dtype=float)
        n = len(mine)
        coverage = sum(r["covered"] for r in mine) / n
        sd = float(theta.std(ddof=1)) if len(fits) > 1 else math.nan
        summary.append(
            {
                "method": method,
                "n_draws": n,
                "n_failed": n - len(fits),
                "bias": float(theta.mean() - truth) if fits else math.nan,
                "empirical_sd": sd,
                "mean_se": float(se.mean()) if fits else math.nan,
                "n_covered": sum(r["covered"] for r in mine),
                "coverage": coverage,
                "mcse": math.sqrt(coverage * (1 - coverage) / n),
                "n_covered_t": "" if method == "pooled" else sum(r["covered_t"] for r in mine),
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
    seeds = CONFIG["pilot_seeds" if args.pilot else "seeds"]
    args.output.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        draw_seeds = range(seeds["first"], seeds["first"] + seeds["count"])
        rows = [row for draw in pool.map(run_seed, draw_seeds) for row in draw]
    outputs = {"panel-draws.csv": rows, "panel-summary.csv": summarize(rows)}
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
    (args.output / "panel-provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    for line in outputs["panel-summary.csv"]:
        print(
            ", ".join(
                f"{k}={v:.4f}" if isinstance(v, float) else f"{k}={v}" for k, v in line.items()
            )
        )


if __name__ == "__main__":
    main()
