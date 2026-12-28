"""Measurement A of 2026-12-27: candidates for the repair of the too-short interval (#54).

Exploratory. It fixes no default and no printed number: where a default is to change, a study
with a rule fixed in advance and seeds of its own follows.

What is measured. ``TemporalPLRDML`` is fitted to simulated series whose slope is 2, and for
each fit two 95% intervals are formed from its scores: the default one (Newey-West, Bartlett
weights, ``floor(n ** (1/3))`` lags, normal critical value) and the prewhitened one
(``hac_prewhiten=True``). The table says how often each covers 2.

What is varied, all of it listed here before the run:

- **Data.** The generator of the mathematical review of 2026-11-22 (``stress_data`` in
  ``docs/audits/2026-11-22_mathematical_review/checks.py``), with seeds of this study:
  ``T = X1 + u`` and ``Y = 2 T + X2 + e``, where ``u`` and ``e`` are autoregressions of order one
  with the same coefficient. Coefficient 0 and 0.8 with 500 rows; coefficient 0.95 with white
  controls and with controls of coefficient 0.95, each with 200, 500 and 1,000 rows.
- **Controls.** ``current``: X1 and X2 of the same date. ``treatment_lag``: these and one lag of
  the treatment, which is what the default ``n_lags=1`` adds. ``all_lags``: these and one lag of
  the outcome, the treatment and both controls, which makes the errors of both equations white.
- **Folds.** ``time_series_split`` (the default: earlier rows train) and ``two_sided`` (rows on
  both sides train), five folds each, with the gap that the docstring of ``TemporalPLRDML`` asks
  for: none for forward folds, and for two-sided folds the longest lag among the controls.
- **Learners.** ``ridge_boosting``, the default from 1.2.0 on, in every arm. ``ridge_1_1_4``,
  ``Ridge(alpha=1.0)`` on the controls as given, in every arm: it links this table to the stored
  figures of the review. ``forest_1_1_4``, the default up to 1.1.4, in the one arm that was the
  default then (``treatment_lag`` with forward folds).
- One more arm exists only as a link to a stored figure: ``all_lags`` with two-sided folds and
  no gap, ``ridge_1_1_4``, as the review ran it.

1,000 series a cell. A pilot of 20 series (``--series 20``) reads times only.

Run::

    venv/bin/python docs/audits/2026-12-27_default_candidates/interval_candidates.py \\
        --output <folder> --workers 16

The folder receives ``interval_draws.csv.gz`` (one row for each fit), ``interval_summary.csv``,
``interval_references.csv`` and ``interval_run.json``. The run stops with an error if a row that
repeats a design of the review differs from its stored coverage by more than three Monte Carlo
errors.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.linear_model import Ridge
from temporalcv import newey_west_se

from dml_ts.dml import TemporalPLRDML

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent / "2026-11-22_mathematical_review" / "checks.py"

TRUTH = 2.0
SERIES = 1000
SEED = 20261227
FOLDS = 5
Z = float(norm.ppf(0.975))

# name: (arguments of the generator, numbers of rows)
CELLS: dict[str, tuple[dict[str, float], tuple[int, ...]]] = {
    "white": ({"ru": 0.0, "re": 0.0}, (500,)),
    "ar80": ({"ru": 0.8, "re": 0.8}, (500,)),
    "ar95": ({"ru": 0.95, "re": 0.95}, (200, 500, 1000)),
    "ar95_controls95": ({"ru": 0.95, "re": 0.95, "rx": 0.95}, (200, 500, 1000)),
}
# name: (conditioning set of the review's stress_controls, n_lags of the estimator, longest lag
# among the controls)
CONTROLS: dict[str, tuple[str, int, int]] = {
    "current": ("current", 0, 0),
    "treatment_lag": ("current", 1, 1),
    "all_lags": ("full", 0, 1),
}
LEARNERS = ("ridge_boosting", "ridge_1_1_4", "forest_1_1_4")


def arms() -> list[tuple[str, str, str, int, str]]:
    """Every arm as (controls, label of the folds, cv_strategy, gap, learner).

    Examples
    --------
    >>> len(arms()), arms()[0]
    (14, ('current', 'time_series_split', 'time_series_split', 0, 'ridge_boosting'))
    >>> [arm[3] for arm in arms() if arm[:2] == ("all_lags", "two_sided")]
    [1, 1]
    """
    listed = []
    for controls, (_, _, longest_lag) in CONTROLS.items():
        for layout in ("time_series_split", "two_sided"):
            gap = longest_lag if layout == "two_sided" else 0
            listed += [(controls, layout, layout, gap, name) for name in LEARNERS[:2]]
            if (controls, layout) == ("treatment_lag", "time_series_split"):
                listed.append((controls, layout, layout, gap, "forest_1_1_4"))
    listed.append(("all_lags", "two_sided_gap0", "two_sided", 0, "ridge_1_1_4"))
    return listed


# Coverage of the default interval that the review stored for ridge_1_1_4, as
# (cell, rows, controls, folds, interval, stored coverage, stored replications). The rows of
# refute_f4 have 2,000 replications and those of refute_f3 have 1,000
# (docs/audits/2026-11-22_mathematical_review/summary.csv).
REFERENCES: list[tuple[str, int, str, str, str, float, int]] = [
    ("white", 500, "current", "time_series_split", "default", 0.9425, 2000),
    ("white", 500, "current", "time_series_split", "prewhitened", 0.9415, 2000),
    ("ar80", 500, "current", "time_series_split", "default", 0.8730, 2000),
    ("ar80", 500, "current", "time_series_split", "prewhitened", 0.9235, 2000),
    ("ar80", 500, "all_lags", "time_series_split", "default", 0.931, 1000),
    ("ar80", 500, "all_lags", "two_sided_gap0", "default", 0.939, 1000),
    ("ar95", 200, "current", "time_series_split", "default", 0.5785, 2000),
    ("ar95", 200, "current", "time_series_split", "prewhitened", 0.7600, 2000),
    ("ar95", 500, "current", "time_series_split", "default", 0.6415, 2000),
    ("ar95", 500, "current", "time_series_split", "prewhitened", 0.8495, 2000),
    ("ar95", 200, "all_lags", "time_series_split", "default", 0.796, 1000),
    ("ar95", 200, "all_lags", "two_sided_gap0", "default", 0.921, 1000),
    ("ar95", 500, "all_lags", "time_series_split", "default", 0.897, 1000),
    ("ar95", 500, "all_lags", "two_sided_gap0", "default", 0.947, 1000),
    ("ar95_controls95", 200, "all_lags", "time_series_split", "default", 0.683, 1000),
    ("ar95_controls95", 200, "all_lags", "two_sided_gap0", "default", 0.909, 1000),
    ("ar95_controls95", 500, "all_lags", "time_series_split", "default", 0.827, 1000),
    ("ar95_controls95", 500, "all_lags", "two_sided_gap0", "default", 0.927, 1000),
]


def review() -> ModuleType:
    """The driver of the mathematical review, whose generator this study uses.

    Examples
    --------
    >>> review().stress_data(np.random.default_rng(0), 2, 7)["Y"].shape
    (2, 7)
    """
    name = "mathematical_review_checks"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, REVIEW)
        assert spec is not None and spec.loader is not None, REVIEW
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


def cell_seed(cell: str, n: int) -> np.random.SeedSequence:
    """The seed of one cell: the study's seed, the issue, the cell and its number of rows.

    Examples
    --------
    >>> cell_seed("ar95", 500).entropy
    [20261227, 54, 2, 500]
    """
    return np.random.SeedSequence([SEED, 54, list(CELLS).index(cell), n])


def learner(name: str) -> Any:
    """What ``model_y`` and ``model_t`` receive for a learner of this study.

    Examples
    --------
    >>> learner("ridge_boosting"), learner("ridge_1_1_4"), learner("forest_1_1_4")
    ('ridge_boosting', Ridge(), 'random_forest')
    """
    return {
        "ridge_boosting": "ridge_boosting",
        "ridge_1_1_4": Ridge(alpha=1.0),
        "forest_1_1_4": "random_forest",
    }[name]


def fit_arm(
    Y: np.ndarray,
    T: np.ndarray,
    W: np.ndarray,
    n_lags: int,
    cv_strategy: str,
    gap: int,
    name: str,
) -> dict[str, Any]:
    """One fit of ``TemporalPLRDML`` and both standard errors from its scores.

    The prewhitened standard error is the call that the estimator makes itself with
    ``hac_prewhiten=True``; ``test/validation/test_default_candidates.py`` compares the two.

    Examples
    --------
    >>> data = review().stress_data(np.random.default_rng(0), 1, 200)
    >>> Y, T, W = review().stress_controls(data, 0, "current")
    >>> row = fit_arm(Y, T, W, 0, "two_sided", 0, "ridge_1_1_4")
    >>> row["n_scored"], bool(row["se_prewhitened"] > row["se"])
    (200, True)
    """
    spec = learner(name)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = TemporalPLRDML(
            n_lags=n_lags,
            model_y=spec,
            model_t=spec,
            cv_strategy=cv_strategy,  # type: ignore[arg-type]
            n_splits=FOLDS,
            gap=gap,
            random_state=0,
        ).fit(Y, T, W)
    scores = result.influence_scores
    centred = scores - scores.mean()
    prewhitened = newey_west_se(scores, bandwidth="auto", kernel="bartlett", prewhiten=True)
    return {
        "theta": result.theta,
        "se": result.se,
        "se_prewhitened": float(prewhitened.se),
        "n_scored": result.n_periods,
        "score_acf1": float(centred[1:] @ centred[:-1] / (centred @ centred)),
        "warnings": " | ".join(sorted({f"{w.category.__name__}: {w.message}" for w in caught})),
    }


def run_task(task: tuple[str, int, int, int, str]) -> str:
    """Fit every arm on the series ``start`` to ``stop - 1`` of one cell and write the rows.

    The whole cell is drawn again from its seed, so a task does not depend on the others. A
    part that exists is kept: a run that was interrupted goes on where it stopped.

    Examples
    --------
    >>> import tempfile
    >>> with tempfile.TemporaryDirectory() as folder:
    ...     Path(folder, "parts").mkdir()
    ...     name = run_task(("white", 500, 0, 1, folder))
    ...     part = pd.read_csv(Path(folder, "parts", name))
    >>> name, len(part), sorted(part["learner"].unique())
    ('white_500_0000.csv', 14, ['forest_1_1_4', 'ridge_1_1_4', 'ridge_boosting'])
    """
    cell, n, start, stop, folder = task
    part = Path(folder) / "parts" / f"{cell}_{n}_{start:04d}.csv"
    if part.exists():
        return part.name
    source = review()
    data = source.stress_data(
        np.random.default_rng(cell_seed(cell, n)), SERIES, n, **CELLS[cell][0]
    )
    rows = []
    for replicate in range(start, stop):
        for controls, folds, cv_strategy, gap, name in arms():
            kind, n_lags, _ = CONTROLS[controls]
            Y, T, W = source.stress_controls(data, replicate, kind)
            began = time.perf_counter()
            row = fit_arm(Y, T, W, n_lags, cv_strategy, gap, name)
            row["seconds"] = time.perf_counter() - began
            key = {"cell": cell, "n": n, "replicate": replicate, "controls": controls}
            rows.append(key | {"folds": folds, "gap": gap, "learner": name} | row)
    temporary = part.with_suffix(".tmp")
    pd.DataFrame(rows).to_csv(temporary, index=False)
    temporary.rename(part)
    return part.name


def summarize(draws: pd.DataFrame) -> pd.DataFrame:
    """One row for each cell and arm: bias, spread, and both intervals.

    ``se_over_sd`` is the mean standard error over the standard deviation of the estimates,
    which is 1 for a standard error that is right on average. A Monte Carlo error is the
    standard error of the figure before it, over the series of the cell.

    Examples
    --------
    >>> draws = pd.DataFrame({"cell": "c", "n": 9, "controls": "current", "folds": "f", "gap": 0,
    ...     "learner": "l", "theta": [1.0, 3.0], "se": [1.0, 0.1], "se_prewhitened": [1.0, 1.0],
    ...     "n_scored": 9, "score_acf1": 0.5})
    >>> row = summarize(draws).iloc[0]
    >>> float(row["bias"]), float(row["coverage"]), float(row["coverage_prewhitened"])
    (0.0, 0.5, 1.0)
    """
    keys = ["cell", "n", "controls", "folds", "gap", "learner"]
    rows = []
    for key, group in draws.groupby(keys, sort=False):
        error = group["theta"].to_numpy() - TRUTH
        series, sd = len(group), float(np.std(error, ddof=1))
        row: dict[str, Any] = dict(zip(keys, key, strict=True))
        row |= {"series": series, "n_scored": float(group["n_scored"].mean())}
        row |= {"bias": float(error.mean()), "bias_mcse": sd / np.sqrt(series), "sd": sd}
        for label, column in (("", "se"), ("_prewhitened", "se_prewhitened")):
            se = group[column].to_numpy()
            share = float(np.mean(np.abs(error) <= Z * se))
            row[f"se_over_sd{label}"] = float(se.mean()) / sd
            row[f"coverage{label}"] = share
            row[f"coverage_mcse{label}"] = float(np.sqrt(share * (1 - share) / series))
        row["score_acf1"] = float(group["score_acf1"].mean())
        rows.append(row)
    return pd.DataFrame(rows)


def compare_with_review(summary: pd.DataFrame) -> pd.DataFrame:
    """The rows that repeat a design of the review, beside its stored coverage.

    ``z`` is the difference in units of its Monte Carlo error, which combines both studies.

    Examples
    --------
    >>> summary = pd.DataFrame({"cell": ["ar95"], "n": 500, "controls": "current", "gap": 0,
    ...     "folds": "time_series_split", "learner": "ridge_1_1_4", "series": 1000,
    ...     "coverage": 0.6415, "coverage_prewhitened": 0.8795})
    >>> rows = compare_with_review(summary)
    >>> rows["interval"].tolist(), rows["stored"].tolist(), rows["z"].round(2).tolist()
    (['default', 'prewhitened'], [0.6415, 0.8495], [0.0, 2.3])
    """
    rows = []
    for cell, n, controls, folds, interval, stored, replications in REFERENCES:
        match = summary[
            (summary["cell"] == cell)
            & (summary["n"] == n)
            & (summary["controls"] == controls)
            & (summary["folds"] == folds)
            & (summary["learner"] == "ridge_1_1_4")
        ]
        if match.empty:
            continue
        label = "" if interval == "default" else "_prewhitened"
        here, series = float(match[f"coverage{label}"].iloc[0]), int(match["series"].iloc[0])
        error = np.sqrt(here * (1 - here) / series + stored * (1 - stored) / replications)
        row = {"cell": cell, "n": n, "controls": controls, "folds": folds, "interval": interval}
        row |= {"coverage": here, "series": series, "stored": stored}
        rows.append(row | {"stored_replications": replications, "z": (here - stored) / error})
    return pd.DataFrame(rows)


def provenance(draws: pd.DataFrame, seconds: float, workers: int) -> dict[str, Any]:
    """What ran: the commit, the versions, the seeds, the time and every warning with its count.

    Examples
    --------
    >>> draws = pd.DataFrame({"cell": "white", "n": 500, "replicate": [0, 1], "seconds": 0.5,
    ...     "controls": "current", "folds": "two_sided", "learner": "ridge_1_1_4",
    ...     "warnings": ["RuntimeWarning: w", None]})
    >>> record = provenance(draws, 1.0, 2)
    >>> record["series_a_cell"], record["fits"], record["warnings"]
    (2, 2, {'RuntimeWarning: w': 1})
    >>> record["mean_seconds_of_a_fit"]
    {'500 / current / two_sided / ridge_1_1_4': 0.5}
    """
    import sklearn
    import temporalcv

    import dml_ts

    def git(*arguments: str) -> str:
        done = subprocess.run(["git", *arguments], cwd=HERE, capture_output=True, text=True)
        return done.stdout.strip()

    messages: Counter[str] = Counter()
    for text in draws["warnings"].dropna():
        messages.update(part for part in str(text).split(" | ") if part)
    by_arm = draws.groupby(["n", "controls", "folds", "learner"])["seconds"].mean()
    return {
        "study": "interval candidates (#54), exploratory",
        "commit": git("rev-parse", "HEAD"),
        "uncommitted_changes": git("status", "--porcelain"),
        "versions": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "scikit-learn": sklearn.__version__,
            "temporalcv": temporalcv.__version__,
            "dml_ts": dml_ts.__version__,
        },
        "seed": [SEED, 54, "index of the cell", "rows"],
        "series_a_cell": int(draws.groupby(["cell", "n"])["replicate"].nunique().min()),
        "fits": len(draws),
        "workers": workers,
        "threads": {name: os.environ.get(name) for name in ("OMP_NUM_THREADS", "DML_N_JOBS")},
        "wall_seconds": round(seconds, 1),
        "fit_seconds": round(float(draws["seconds"].sum()), 1),
        "mean_seconds_of_a_fit": {
            " / ".join(map(str, key)): round(v, 4) for key, v in by_arm.items()
        },
        "warnings": dict(messages.most_common()),
    }


def main(argv: list[str] | None = None) -> None:
    """Run the study, or the part of it that ``--series`` asks for."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=16)
    parser.add_argument("--series", type=int, default=SERIES, help="series a cell (pilot: 20)")
    parser.add_argument("--chunk", type=int, default=20, help="series in one task")
    options = parser.parse_args(argv)
    if not 1 <= options.workers <= 16:
        parser.error("this study runs on at most 16 processes")
    threads = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "DML_N_JOBS")
    if any(os.environ.get(name) != "1" for name in threads):
        parser.error(f"set each of {', '.join(threads)} to 1: every process computes on one thread")
    (options.output / "parts").mkdir(parents=True, exist_ok=True)

    tasks = [
        (cell, n, start, min(start + options.chunk, options.series), str(options.output))
        for cell, (_, sizes) in CELLS.items()
        for n in sizes
        for start in range(0, options.series, options.chunk)
    ]
    # The longest cells first, so that the last tasks are short ones.
    tasks.sort(key=lambda task: -task[1])
    began = time.perf_counter()
    with ProcessPoolExecutor(max_workers=options.workers) as pool:
        for done, name in enumerate(pool.map(run_task, tasks), start=1):
            if done % 20 == 0 or done == len(tasks):
                minutes = (time.perf_counter() - began) / 60
                print(f"{done}/{len(tasks)} tasks, {minutes:.1f} min, last {name}", flush=True)
    seconds = time.perf_counter() - began

    parts = [options.output / "parts" / f"{task[0]}_{task[1]}_{task[2]:04d}.csv" for task in tasks]
    draws = pd.concat([pd.read_csv(part) for part in parts], ignore_index=True)
    order = {name: position for position, name in enumerate(CELLS)}
    draws["_cell"] = draws["cell"].map(order)
    draws["_arm"] = draws.groupby(["cell", "n", "replicate"]).cumcount()
    draws = draws.sort_values(["_cell", "n", "replicate", "_arm"]).drop(columns=["_cell", "_arm"])
    record = provenance(draws, seconds, options.workers)
    stored = draws.drop(columns=["seconds", "warnings"])
    stored.to_csv(
        options.output / "interval_draws.csv.gz",
        index=False,
        float_format="%.10g",
        compression={"method": "gzip", "mtime": 0},
    )
    summary = summarize(stored)
    summary.to_csv(options.output / "interval_summary.csv", index=False, float_format="%.6g")
    references = compare_with_review(summary)
    references.to_csv(options.output / "interval_references.csv", index=False, float_format="%.6g")
    record["largest_z_against_the_review"] = float(references["z"].abs().max())
    (options.output / "interval_run.json").write_text(json.dumps(record, indent=2) + "\n")
    print(references.to_string(index=False, float_format=lambda value: f"{value:.4f}"))
    print(f"{len(draws)} fits in {seconds / 60:.1f} minutes on {options.workers} processes")
    if options.series == SERIES and bool((references["z"].abs() > 3).any()):
        raise SystemExit("a row that repeats the review differs from it by more than 3 errors")


if __name__ == "__main__":
    main()
