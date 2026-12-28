"""Two penalties chosen apart: the slope of ``double_ml`` with many controls for few rows.

``"lasso"`` and ``"ridge_boosting"`` choose a penalty for the outcome model and another for the
treatment model, each by its own cross-validation. Issue #126 showed for ``PanelDML`` that two
ridge penalties chosen apart multiply the effect by a factor that is not 1, and that one penalty
for both models does not. This script measures the factor for ``double_ml`` in one design. The
docstring of ``dml_ts.dml._learners`` quotes its figures.

**Design.** 200 rows and 150 standard normal controls. Every control has the coefficient
``1 / sqrt(150)`` in the treatment and in the outcome, so the controls carry half of the
treatment's variance::

    T = X b + v,    Y = effect * T + X b + e,    v and e standard normal.

A dataset is one draw of ``X``, ``v`` and ``e``. It gives three outcomes, for the effects -1, 0
and 1, so the three estimates of an arm differ in the effect only. Each fit is
``double_ml(Y, T, X, n_folds=5)`` with its default folds. There are 48 datasets and not more,
because the fits of ``"lasso"`` are slow here: they take most of the time of a run.

The effect decides how strongly the outcome depends on the controls: ``Y = (effect + 1) X b +
effect * v + e``. At the effect -1 it does not depend on them at all, at 0 as the treatment
does, at 1 twice as strongly. A model that chooses its penalty by the outcome therefore chooses
differently at each effect. The run records which ridge penalty the treatment and each outcome
choose on all rows of a dataset.

**Arms.** The four names that fit lines: ``"lasso"``, ``"ridge_boosting"``, ``"ridge"`` and
``"linear"``. And four ridge regressions on standardized controls, passed as objects, which
separate the choice of the penalty from the penalty itself:

- ``ridge_cv_each``: each model chooses its penalty, as the linear part of the default does.
- ``ridge_100_both``: the penalty 100 for both models.
- ``ridge_10_1000`` and ``ridge_1000_10``: the penalties 10 and 1,000, for the outcome and the
  treatment in this order and in the other.

**What is reported.** For an arm, ``factor`` is the mean over the datasets of half the difference
between the estimates at the effects 1 and -1, and ``shift`` is the mean estimate at the effect
0. Both come with the Monte Carlo error of that mean. Where the two penalties are given, the
two models are linear maps that do not depend on the outcome, and the estimate is exactly a
line in the effect: the factor is what the effect is multiplied by, the shift what is added.
Where a model chooses its penalty, the estimate is not a line, and the two figures summarize
the bias at the three effects, which the summary also holds.

Usage, from the root of the checkout, with one numerical thread a process::

    venv/bin/python docs/audits/2026-12-27_learner_defaults/penalties_apart.py \
        --output docs/audits/2026-12-27_learner_defaults --workers 16
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge, RidgeCV
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler

from dml_ts.dml import double_ml

ROWS, CONTROLS, DATASETS = 200, 150, 48
SEED = (20261227, 126)
EFFECTS = (-1.0, 0.0, 1.0)
NAMES = ("lasso", "ridge_boosting", "ridge", "linear")
# Outcome penalty and treatment penalty of the ridge arms; None lets the model choose.
RIDGES: dict[str, tuple[float | None, float | None]] = {
    "ridge_cv_each": (None, None),
    "ridge_100_both": (100.0, 100.0),
    "ridge_10_1000": (10.0, 1000.0),
    "ridge_1000_10": (1000.0, 10.0),
}
ARMS = (*NAMES, *RIDGES)
PENALTIES = np.logspace(-3, 4, 29)  # the grid of the default learner's ridge
THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "DML_N_JOBS")
ROOT = Path(__file__).resolve().parents[3]


def draw(dataset: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Controls, treatment and the two parts of the outcome that do not depend on the effect.

    The outcome for an effect is ``effect * T + confounded + noise``.

    Examples
    --------
    >>> X, T, confounded, noise = draw(0)
    >>> X.shape, T.shape, bool(np.allclose(confounded, X.sum(axis=1) / np.sqrt(150)))
    ((200, 150), (200,), True)
    >>> bool(np.array_equal(draw(0)[3], noise)), bool(np.array_equal(draw(1)[3], noise))
    (True, False)
    """
    rng = np.random.default_rng([*SEED, dataset])
    X = rng.standard_normal((ROWS, CONTROLS))
    confounded = X.sum(axis=1) / np.sqrt(CONTROLS)
    T = confounded + rng.standard_normal(ROWS)
    return X, T, confounded, rng.standard_normal(ROWS)


def scaled_ridge(penalty: float | None) -> Pipeline:
    """Ridge regression on standardized controls, with a penalty or with its own choice of one.

    Examples
    --------
    >>> scaled_ridge(100.0).steps[1][1].alpha, type(scaled_ridge(None).steps[1][1]).__name__
    (100.0, 'RidgeCV')
    """
    ridge = RidgeCV(PENALTIES) if penalty is None else Ridge(alpha=penalty)
    return make_pipeline(StandardScaler(), ridge)


def chosen_penalty(X: np.ndarray, target: np.ndarray) -> float:
    """The ridge penalty that a target chooses on all rows, as a model of ``ridge_cv_each`` does.

    Examples
    --------
    The treatment of the first dataset, and its outcome at the effect -1, which does not depend
    on the controls and takes the largest penalty of the grid.

    >>> X, T, confounded, noise = draw(0)
    >>> round(chosen_penalty(X, T), 1), chosen_penalty(X, -T + confounded + noise)
    (177.8, 10000.0)
    """
    return float(scaled_ridge(None).fit(X, target).steps[1][1].alpha_)


def learners(arm: str) -> dict[str, Any]:
    """The learner arguments of ``double_ml`` for an arm.

    Examples
    --------
    >>> learners("lasso")
    {'model': 'lasso'}
    >>> both = learners("ridge_10_1000")
    >>> both["outcome_model"].steps[1][1].alpha, both["treatment_model"].steps[1][1].alpha
    (10.0, 1000.0)
    """
    if arm in NAMES:
        return {"model": arm}
    outcome, treatment = RIDGES[arm]
    return {"outcome_model": scaled_ridge(outcome), "treatment_model": scaled_ridge(treatment)}


def run_task(task: tuple[int, int, tuple[str, ...]]) -> list[dict[str, Any]]:
    """Fit the given arms at every effect on the datasets ``start`` to ``stop - 1``.

    A fit records whether a learner warned, and the first sentence of each warning. Every row
    also carries the ridge penalties that the treatment and the outcome of its dataset and
    effect choose on all rows; they belong to the data and are the same for every arm.

    Examples
    --------
    >>> rows = run_task((0, 1, ("ridge", "ridge_100_both")))
    >>> len(rows), rows[0]["arm"], rows[0]["effect"], rows[-1]["arm"], rows[-1]["effect"]
    (6, 'ridge', -1.0, 'ridge_100_both', 1.0)
    >>> rows[0]["warned"], rows[0]["warnings"], rows[0]["outcome_penalty"]
    (False, '', 10000.0)
    """
    start, stop, arms = task
    rows = []
    for dataset in range(start, stop):
        X, T, confounded, noise = draw(dataset)
        outcomes = {effect: effect * T + confounded + noise for effect in EFFECTS}
        chosen = {effect: chosen_penalty(X, Y) for effect, Y in outcomes.items()}
        of_treatment = chosen_penalty(X, T)
        for arm in arms:
            for effect, Y in outcomes.items():
                began = time.perf_counter()
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    fit = double_ml(Y, T, X, n_folds=5, **learners(arm))
                said = {f"{w.category.__name__}: {str(w.message).split('.')[0]}" for w in caught}
                row = {"dataset": dataset, "arm": arm, "effect": effect, "theta": fit.theta}
                row |= {"se": fit.se, "covers": bool(fit.ci_lower <= effect <= fit.ci_upper)}
                row |= {"outcome_penalty": chosen[effect], "treatment_penalty": of_treatment}
                row |= {"warned": bool(said), "seconds": time.perf_counter() - began}
                row["warnings"] = " | ".join(sorted(said))
                rows.append(row)
    return rows


def chosen_penalties(draws: pd.DataFrame) -> dict[str, float | int]:
    """Medians over the datasets of the ridge penalties that the two targets choose.

    Examples
    --------
    >>> draws = pd.DataFrame({"dataset": [0, 0, 0, 1, 1, 1] * 2, "arm": ["a"] * 6 + ["b"] * 6,
    ...     "effect": [-1.0, 0.0, 1.0] * 4, "treatment_penalty": [100.0] * 3 + [300.0] * 3 + [0.0] * 6,
    ...     "outcome_penalty": [10000.0, 200.0, 50.0, 1000.0, 400.0, 150.0] + [0.0] * 6})
    >>> chosen_penalties(draws)["treatment"], chosen_penalties(draws)["outcome_at_0"]
    (200.0, 300.0)
    >>> chosen_penalties(draws)["datasets_with_the_largest_penalty_at_-1"]
    1
    """
    first = draws[draws["arm"] == draws["arm"].iloc[0]]
    of_treatment = first.groupby("dataset")["treatment_penalty"].first()
    result: dict[str, float | int] = {"treatment": float(of_treatment.median())}
    for effect in EFFECTS:
        of_outcome = first.loc[first["effect"] == effect, "outcome_penalty"]
        result[f"outcome_at_{effect:g}"] = float(of_outcome.median())
    at_minus_one = first.loc[first["effect"] == -1.0, "outcome_penalty"]
    largest = int(np.isclose(at_minus_one, PENALTIES.max()).sum())
    return result | {"datasets_with_the_largest_penalty_at_-1": largest}


def summarize(draws: pd.DataFrame) -> pd.DataFrame:
    """One row for each arm: the factor, the shift, their errors, and bias and coverage by effect.

    Examples
    --------
    >>> draws = pd.DataFrame({"dataset": [0, 0, 0, 1, 1, 1], "arm": "lasso",
    ...     "effect": [-1.0, 0.0, 1.0] * 2, "theta": [-0.8, 0.1, 1.0, -0.6, 0.3, 1.2],
    ...     "se": 0.1, "covers": [False, True, True, False, False, False],
    ...     "warned": [True, False, False, False, False, False]})
    >>> row = summarize(draws).iloc[0]
    >>> [round(float(row[name]), 3) for name in ("factor", "shift", "shift_mcse", "bias_at_1")]
    [0.9, 0.2, 0.1, 0.1]
    >>> float(row["coverage_at_-1"]), int(row["datasets"]), int(row["fits_that_warned"])
    (0.0, 2, 1)
    >>> round(float(row["mean_se_at_0"]), 3), round(float(row["sd_at_0"]), 3)
    (0.1, 0.141)
    """
    rows = []
    for arm, fits in draws.groupby("arm", sort=False):
        wide = fits.pivot(index="dataset", columns="effect", values="theta")
        covers = fits.pivot(index="dataset", columns="effect", values="covers")
        errors = fits.pivot(index="dataset", columns="effect", values="se")
        half = (wide[1.0] - wide[-1.0]) / 2
        count = len(wide)
        row: dict[str, Any] = {"arm": arm, "datasets": count}
        row |= {
            "factor": float(half.mean()),
            "factor_mcse": float(half.std(ddof=1) / np.sqrt(count)),
        }
        row |= {"shift": float(wide[0.0].mean())}
        row["shift_mcse"] = float(wide[0.0].std(ddof=1) / np.sqrt(count))
        for effect in EFFECTS:
            label = f"{effect:g}"
            row[f"bias_at_{label}"] = float((wide[effect] - effect).mean())
            row[f"sd_at_{label}"] = float(wide[effect].std(ddof=1))
            row[f"mean_se_at_{label}"] = float(errors[effect].mean())
            row[f"coverage_at_{label}"] = float(covers[effect].mean())
        row["fits_that_warned"] = int(fits["warned"].sum())
        rows.append(row)
    return pd.DataFrame(rows)


def table(summary: pd.DataFrame) -> str:
    """The summary as the table of the README.

    Examples
    --------
    >>> summary = pd.DataFrame({"arm": ["lasso"], "factor": [0.9], "factor_mcse": [0.011],
    ...     "shift": [0.2], "shift_mcse": [0.1], "bias_at_-1": [0.3], "bias_at_0": [0.2],
    ...     "bias_at_1": [0.1], "sd_at_0": [0.12], "mean_se_at_0": [0.08],
    ...     "coverage_at_-1": [0.5], "coverage_at_0": [0.9], "coverage_at_1": [0.95]})
    >>> print(table(summary).splitlines()[2])
    | `lasso` | 0.900 | 0.011 | +0.200 | 0.100 | +0.300 | +0.200 | +0.100 | 0.120 | 0.080 | 50 | 90 | 95 |
    """
    lines = [
        "| Arm | Factor | Its error | Shift | Its error | Bias at -1 | at 0 | at 1 | SD at 0 "
        "| Mean SE at 0 | Coverage at -1, % | at 0, % | at 1, % |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, row in summary.iterrows():
        cells = [f"`{row['arm']}`", f"{row['factor']:.3f}", f"{row['factor_mcse']:.3f}"]
        cells += [f"{row['shift']:+.3f}", f"{row['shift_mcse']:.3f}"]
        cells += [f"{row[f'bias_at_{effect:g}']:+.3f}" for effect in EFFECTS]
        cells += [f"{row['sd_at_0']:.3f}", f"{row['mean_se_at_0']:.3f}"]
        cells += [f"{100 * row[f'coverage_at_{effect:g}']:.0f}" for effect in EFFECTS]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def provenance(draws: pd.DataFrame, seconds: float, workers: int) -> dict[str, Any]:
    """Commit, versions, seeds and time of a run.

    Examples
    --------
    >>> draws = pd.DataFrame({"seconds": [1.0, 3.0], "warnings": ["", "UserWarning: x"]})
    >>> record = provenance(draws, 2.0, 1)
    >>> record["fits"], record["warnings"], record["seed"]
    (2, {'UserWarning: x': 1}, [20261227, 126, 'dataset'])
    """

    def git(*arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], capture_output=True, text=True, check=False, cwd=ROOT
        )
        return done.stdout.strip()

    said = draws["warnings"][draws["warnings"] != ""].str.split(" | ", regex=False).explode()
    packages = ("numpy", "scikit-learn", "dml_ts")
    return {
        "study": "two penalties chosen apart, double_ml, 200 rows and 150 controls",
        "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "commit": git("rev-parse", "HEAD"),
        "uncommitted_changes": git("status", "--porcelain", "--", "dml_ts", "uv.lock"),
        "versions": {name: version(name) for name in packages},
        "seed": [*SEED, "dataset"],
        "fits": len(draws),
        "workers": workers,
        "threads": {name: os.environ.get(name) for name in THREADS},
        "wall_seconds": round(seconds, 1),
        "mean_seconds_of_a_fit": round(float(draws["seconds"].mean()), 3),
        "warnings": {str(text): int(count) for text, count in said.value_counts().items()},
    }


def main(argv: list[str] | None = None) -> None:
    """Run the study, or the part of it that ``--datasets`` asks for."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=16)
    parser.add_argument("--datasets", type=int, default=DATASETS)
    options = parser.parse_args(argv)
    if not 1 <= options.workers <= 16:
        parser.error("this study runs on at most 16 processes")
    if any(os.environ.get(name) != "1" for name in THREADS):
        parser.error(f"set each of {', '.join(THREADS)} to 1: every process computes on one thread")
    options.output.mkdir(parents=True, exist_ok=True)

    tasks = [(start, start + 1, ARMS) for start in range(options.datasets)]
    began = time.perf_counter()
    with ProcessPoolExecutor(max_workers=options.workers) as pool:
        rows = [row for part in pool.map(run_task, tasks) for row in part]
    seconds = time.perf_counter() - began
    draws = pd.DataFrame(rows)
    record = provenance(draws, seconds, options.workers)
    record["mean_seconds_of_a_fit_by_arm"] = {
        str(arm): round(float(seconds_of_arm), 2)
        for arm, seconds_of_arm in draws.groupby("arm", sort=False)["seconds"].mean().items()
    }
    # The summary is computed from the fits as they are stored, so that anyone who reads the
    # stored fits gets the same figures to the last digit.
    path = options.output / "penalties_apart_draws.csv"
    draws.drop(columns=["seconds", "warnings"]).to_csv(path, index=False, float_format="%.12g")
    stored = pd.read_csv(path)
    summary = summarize(stored)
    summary.to_csv(options.output / "penalties_apart_summary.csv", index=False)
    record["chosen_ridge_penalties"] = chosen_penalties(stored)
    (options.output / "penalties_apart_run.json").write_text(json.dumps(record, indent=2) + "\n")
    print(table(summary))
    print(f"{len(draws)} fits in {seconds:.0f} seconds on {options.workers} processes")


if __name__ == "__main__":
    main()
