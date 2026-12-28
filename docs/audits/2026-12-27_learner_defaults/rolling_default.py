"""Which learner ``RollingWindowDML`` fits by default: the rolling study of Chapter 6, two learners.

The owner's rule of 2026-12-24: the default of ``RollingWindowDML`` becomes ``"ridge_boosting"``,
the default of ``TemporalPLRDML``, only if in the study of rolling windows behind Chapter 6 the
new learner's error is not the larger one. Its default in 1.1.4 is ``"random_forest"``.

Fixed on 2026-12-27, before the first fit of either learner on these series:

- The series are those of ``rolling`` in ``docs/audits/2026-12-23_method_comparison/
  chapter_studies.py``: ``draw(np.random.default_rng([6, seed]))`` of
  ``examples/example_rolling_window_dml.py`` for seed 0 to 99 (1,500 periods, an effect that
  rises from 0.5 to 2.5), in windows of 300 periods every 200, which gives seven windows.
- Each learner is fitted as the example fits its learners:
  ``RollingWindowDML(300, 200, model_y=name, model_t=name, random_state=0)``, so with the
  estimator's default folds (three forward folds).
- **The error that decides** is the RMSE of Chapter 6's table: the root of the mean squared
  difference between the estimate of a window and the effect at its center, over the 700
  windows. The default changes only if the RMSE of ``"ridge_boosting"`` is not larger than that
  of ``"random_forest"``. The paired Monte Carlo error of the difference is reported and does
  not enter the rule.
- For information only: the same two learners with ``cv_strategy="two_sided"``, bias and
  coverage, and the error against the mean effect of the rows that a forward fit scores.

Added for the archive, after the first run and outside the rule: a third arm with the boosted
trees that the chapter's study fits (``default_learners()["boosting"]``). Its rows must repeat
the stored table of that study, ``rolling.csv``, to its four digits. That shows that the series,
the windows and the errors of this file are those of the chapter.

The stored files come from a run of this file. Its first run, on 2026-12-27 and outside the
repository, had the same rule and the same fits of the two learners; the README of this folder
compares the two runs.

Usage, from the root of the checkout, with one numerical thread a process::

    venv/bin/python docs/audits/2026-12-27_learner_defaults/rolling_default.py \
        --output docs/audits/2026-12-27_learner_defaults --workers 16
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pandas as pd

from dml_ts.dml import RollingWindowDML
from dml_ts.validation.method_comparison import default_learners

LEARNERS = ("ridge_boosting", "random_forest")
# The boosted trees of the chapter's study, outside the rule: the rows of this arm must repeat
# the stored table of that study.
REFERENCE = "chapter_boosting"
LAYOUTS: dict[str, dict[str, Any]] = {"forward": {}, "two-sided": {"cv_strategy": "two_sided"}}
SERIES = 100
# Under three forward folds the first quarter of a window only trains: 75 of 300 rows.
ONLY_TRAINS = 75
THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "DML_N_JOBS")
ROOT = Path(__file__).resolve().parents[3]


def example() -> ModuleType:
    """The example whose series and windows the chapter's study uses.

    Examples
    --------
    >>> source = example()
    >>> source.PERIODS, source.WINDOW, source.STEP
    (1500, 300, 200)
    """
    path = ROOT / "examples" / "example_rolling_window_dml.py"
    spec = importlib.util.spec_from_file_location("example_rolling_window_dml", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load the example at {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def learner_of(name: str) -> Any:
    """What the estimator is given for an arm: the name itself, or the chapter's boosted trees.

    Examples
    --------
    >>> learner_of("random_forest"), type(learner_of("chapter_boosting")).__name__
    ('random_forest', 'HistGradientBoostingRegressor')
    """
    return default_learners()["boosting"].regressor if name == REFERENCE else name


def fit_windows(
    Y: np.ndarray, T: np.ndarray, X: np.ndarray, learner: Any, layout: str
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Centers, estimates and standard errors of the windows, fitted as the example fits them.

    Examples
    --------
    >>> source = example()
    >>> Y, T, X, effect = source.draw(np.random.default_rng([6, 0]))
    >>> centers, estimates, errors = fit_windows(Y, T, X, "ridge_boosting", "forward")
    >>> centers.tolist(), estimates.shape, bool((errors > 0).all())
    ([150, 350, 550, 750, 950, 1150, 1350], (7,), True)
    """
    source = example()
    model = RollingWindowDML(
        source.WINDOW,
        source.STEP,
        model_y=learner,
        model_t=learner,
        random_state=0,
        **LAYOUTS[layout],
    )
    centers, estimates, errors = model.fit(Y, T, X).get_effects()
    return np.asarray(centers), np.asarray(estimates), np.asarray(errors)


def one_series(seed: int, learners: tuple[str, ...] = (*LEARNERS, REFERENCE)) -> pd.DataFrame:
    """Every window of one series: the estimate of each arm under each fold layout.

    ``effect_of_scored_rows`` is the mean effect of the rows that a forward fit scores: all rows
    of the window but its first quarter.

    Examples
    --------
    >>> rows = one_series(0, learners=("ridge_boosting",))
    >>> rows.shape, sorted(set(rows["layout"])), int(rows["center"].iloc[0])
    ((14, 9), ['forward', 'two-sided'], 150)
    >>> round(float(rows["effect_at_center"].iloc[0]), 4)
    0.7001
    >>> round(float(rows["effect_of_scored_rows"].iloc[0]), 4)
    0.7495
    """
    source = example()
    Y, T, X, effect = source.draw(np.random.default_rng([6, seed]))
    rows = []
    for learner in learners:
        for layout in LAYOUTS:
            began = time.perf_counter()
            centers, estimates, errors = fit_windows(Y, T, X, learner_of(learner), layout)
            seconds = time.perf_counter() - began
            half = source.WINDOW // 2
            scored = [effect[c - half + ONLY_TRAINS : c + half].mean() for c in centers]
            columns = {"seed": seed, "learner": learner, "layout": layout, "center": centers}
            columns |= {"estimate": estimates, "se": errors, "effect_at_center": effect[centers]}
            columns |= {"effect_of_scored_rows": scored, "seconds": seconds / len(centers)}
            rows.append(pd.DataFrame(columns))
    return pd.concat(rows, ignore_index=True)


def summarize(draws: pd.DataFrame) -> pd.DataFrame:
    """One row for each fold layout and learner, over all windows of all series.

    Bias, spread, RMSE and coverage are set against the effect at the center of the window; the
    two columns that end in ``scored_rows`` against the mean effect of the rows that a forward
    fit scores.

    Examples
    --------
    >>> draws = pd.DataFrame({"seed": [0, 0, 1, 1], "learner": "random_forest",
    ...     "layout": "forward", "center": [150, 350] * 2, "estimate": [1.2, 0.9, 1.4, 1.1],
    ...     "se": 0.1, "effect_at_center": 1.0, "effect_of_scored_rows": 1.1})
    >>> row = summarize(draws).iloc[0]
    >>> [round(float(row[name]), 4) for name in ("bias", "rmse", "coverage", "rmse_scored_rows")]
    [0.15, 0.2345, 0.5, 0.1871]
    >>> int(row["windows"])
    4
    """
    error = draws["estimate"] - draws["effect_at_center"]
    scored = draws["estimate"] - draws["effect_of_scored_rows"]
    limit = 1.96 * draws["se"]
    parts = draws.assign(
        error=error,
        square=error**2,
        covers=error.abs() < limit,
        square_scored=scored**2,
        covers_scored=scored.abs() < limit,
    )
    groups = parts.groupby(["layout", "learner"], sort=False)
    table = {"bias": groups["error"].mean(), "sd": groups["error"].std()}
    table |= {"rmse": np.sqrt(groups["square"].mean()), "coverage": groups["covers"].mean()}
    table["rmse_scored_rows"] = np.sqrt(groups["square_scored"].mean())
    table["coverage_scored_rows"] = groups["covers_scored"].mean()
    table["windows"] = groups.size()
    return pd.DataFrame(table).reset_index()


def paired(draws: pd.DataFrame, layout: str) -> dict[str, float | int]:
    """Mean squared error of each learner under a layout, and the paired difference by series.

    Examples
    --------
    >>> draws = pd.DataFrame({"seed": [0, 0, 1, 1], "layout": "forward",
    ...     "learner": ["ridge_boosting", "random_forest"] * 2, "estimate": [1.3, 1.1, 0.8, 0.9],
    ...     "effect_at_center": 1.0})
    >>> result = paired(draws, "forward")
    >>> round(result["mse_ridge_boosting"], 4), round(result["mse_random_forest"], 4)
    (0.065, 0.01)
    >>> round(result["difference"], 4), round(result["mcse_of_difference"], 4)
    (0.055, 0.025)
    >>> result["series_where_ridge_boosting_is_smaller"], result["series"]
    (0, 2)
    """
    part = draws[draws["layout"] == layout]
    square = (part["estimate"] - part["effect_at_center"]) ** 2
    by_series = square.groupby([part["seed"], part["learner"]]).mean().unstack("learner")
    difference = by_series["ridge_boosting"] - by_series["random_forest"]
    return {
        "mse_ridge_boosting": float(by_series["ridge_boosting"].mean()),
        "mse_random_forest": float(by_series["random_forest"].mean()),
        "difference": float(difference.mean()),
        "mcse_of_difference": float(difference.std(ddof=1) / np.sqrt(len(difference))),
        "series_where_ridge_boosting_is_smaller": int((difference < 0).sum()),
        "series": int(len(difference)),
    }


def reference_rows(draws: pd.DataFrame) -> pd.DataFrame:
    """The reference arm by window, under the names and with the digits of the chapter's table.

    Examples
    --------
    >>> draws = pd.DataFrame({"seed": [0, 1], "learner": "chapter_boosting", "layout": "forward",
    ...     "center": 150, "estimate": [1.2, 1.4], "se": 0.1, "effect_at_center": 1.0,
    ...     "effect_of_scored_rows": 1.1})
    >>> rows = reference_rows(draws)
    >>> rows["method"].tolist()
    ['DML, boosting', 'DML, boosting, effect of its scored rows']
    >>> [float(value) for value in rows.iloc[0, 1:]]
    [150.0, 0.3, 0.1414, 0.3162, 0.0, 2.0]
    >>> [float(value) for value in rows.iloc[1, 1:]]
    [150.0, 0.2, 0.1414, 0.2236, 0.5, 2.0]
    """
    arm = draws[draws["learner"] == REFERENCE]
    parts = [
        ("DML, boosting", "forward", "effect_at_center"),
        ("DML, boosting, two-sided", "two-sided", "effect_at_center"),
        ("DML, boosting, effect of its scored rows", "forward", "effect_of_scored_rows"),
    ]
    rows = []
    for method, layout, truth in parts:
        fits = arm[arm["layout"] == layout]
        error = fits["estimate"] - fits[truth]
        covers = error.abs() < 1.96 * fits["se"]
        for center, index in fits.groupby("center").groups.items():
            part = error[index]
            row = {"method": method, "center": int(center), "bias": part.mean(), "sd": part.std()}
            row |= {"rmse": float(np.sqrt((part**2).mean())), "coverage": covers[index].mean()}
            rows.append(row | {"datasets": len(part)})
    return pd.DataFrame(rows).round(4)


def decide(draws: pd.DataFrame) -> dict[str, Any]:
    """The rule applied: both layouts compared, and whether the default changes.

    The default changes only if under forward folds the mean squared error of
    ``"ridge_boosting"`` is not larger than that of ``"random_forest"``.

    Examples
    --------
    >>> draws = pd.DataFrame({"seed": [0, 0, 1, 1] * 2,
    ...     "layout": ["forward"] * 4 + ["two-sided"] * 4,
    ...     "learner": ["ridge_boosting", "random_forest"] * 4,
    ...     "estimate": [1.3, 1.1, 0.8, 0.9, 1.0, 1.2, 1.0, 0.7], "effect_at_center": 1.0})
    >>> decide(draws)["default_changes"]
    False
    >>> decide(draws.assign(layout=draws["layout"].map({"forward": "two-sided",
    ...     "two-sided": "forward"})))["default_changes"]
    True
    """
    rule: dict[str, Any] = {layout: paired(draws, layout) for layout in LAYOUTS}
    forward = rule["forward"]
    rule["default_changes"] = bool(forward["mse_ridge_boosting"] <= forward["mse_random_forest"])
    return rule


def table(summary: pd.DataFrame) -> str:
    """The summary as the table of the README.

    Examples
    --------
    >>> summary = pd.DataFrame({"layout": ["forward"], "learner": ["random_forest"],
    ...     "bias": [0.1068], "sd": [0.083], "rmse": [0.1352], "coverage": [0.6714],
    ...     "rmse_scored_rows": [0.1009], "coverage_scored_rows": [0.8357], "windows": [700]})
    >>> print(table(summary).splitlines()[2])
    | forward | `random_forest` | +0.107 | 0.083 | 0.135 | 67.1 | 0.101 | 83.6 | 700 |
    """
    lines = [
        "| Folds | Learner | Bias | SD | RMSE | Coverage, % "
        "| RMSE, scored rows | Coverage, scored rows, % | Windows |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, row in summary.iterrows():
        cells = [str(row["layout"]), f"`{row['learner']}`", f"{row['bias']:+.3f}"]
        cells += [f"{row['sd']:.3f}", f"{row['rmse']:.3f}", f"{100 * row['coverage']:.1f}"]
        cells += [f"{row['rmse_scored_rows']:.3f}", f"{100 * row['coverage_scored_rows']:.1f}"]
        cells.append(str(int(row["windows"])))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def provenance(timed: pd.DataFrame, seconds: float, workers: int) -> dict[str, Any]:
    """Commit, versions, threads and times of a run.

    Examples
    --------
    >>> timed = pd.DataFrame({"learner": ["random_forest", "ridge_boosting"],
    ...     "seconds": [0.4, 0.06], "estimate": 1.0})
    >>> record = provenance(timed, 2.0, 1)
    >>> record["fits_of_a_window"], record["seconds_a_window"]
    (2, {'random_forest': 0.4, 'ridge_boosting': 0.06})
    """

    def git(*arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], capture_output=True, text=True, check=False, cwd=ROOT
        )
        return done.stdout.strip()

    by_learner = timed.groupby("learner")["seconds"].mean()
    return {
        "study": "RollingWindowDML by default: ridge_boosting against random_forest",
        "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "commit": git("rev-parse", "HEAD"),
        "uncommitted_changes": git("status", "--porcelain", "--", "dml_ts", "examples", "uv.lock"),
        "versions": {name: version(name) for name in ("numpy", "scikit-learn", "dml_ts")},
        "seed": [6, "series"],
        "fits_of_a_window": len(timed),
        "workers": workers,
        "threads": {name: os.environ.get(name) for name in THREADS},
        "wall_seconds": round(seconds, 1),
        "seconds_a_window": {str(k): round(float(v), 4) for k, v in by_learner.items()},
    }


def main(argv: list[str] | None = None) -> None:
    """Run the study and write its draws, its summary and its record."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=16)
    parser.add_argument("--series", type=int, default=SERIES)
    options = parser.parse_args(argv)
    if not 1 <= options.workers <= 16:
        parser.error("this study runs on at most 16 processes")
    if any(os.environ.get(name) != "1" for name in THREADS):
        parser.error(f"set each of {', '.join(THREADS)} to 1: every process computes on one thread")
    options.output.mkdir(parents=True, exist_ok=True)

    began = time.perf_counter()
    with ProcessPoolExecutor(max_workers=options.workers) as pool:
        timed = pd.concat(pool.map(one_series, range(options.series)), ignore_index=True)
    seconds = time.perf_counter() - began
    # The summary and the rule are computed from the fits as they are stored, so that anyone
    # who reads the stored fits gets the same figures to the last digit.
    path = options.output / "rolling_default_draws.csv.gz"
    packed = {"method": "gzip", "mtime": 0}
    timed.drop(columns="seconds").to_csv(
        path, index=False, float_format="%.12g", compression=packed
    )
    draws = pd.read_csv(path)
    summary = summarize(draws)
    summary.to_csv(options.output / "rolling_default_summary.csv", index=False)
    record = provenance(timed, seconds, options.workers) | {"rule": decide(draws)}
    (options.output / "rolling_default_run.json").write_text(json.dumps(record, indent=2) + "\n")
    print(table(summary))
    print(json.dumps(record["rule"], indent=2))


if __name__ == "__main__":
    main()
