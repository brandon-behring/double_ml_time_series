"""Measurement B of 2026-12-27: what a fit can say when few rows carry the treatment (#81).

Exploratory. It fixes no default and no printed number.

The data are those of the issue: 400 rows, slope 2, two white controls, white errors, the seeds
0 to 399, and ``TemporalPLRDML`` with ``n_lags=0`` and its default folds, which score the rows 70
to 399. The treatment is a fixed pattern of zeros and ones, except in the reference design.

Everything below was fixed in this file before the first run.

**Designs.** The five of the issue. Eight more, which the plan named as "5, 10, 20 and 50 treated
rows" without saying where the rows lie: so each count comes in two layouts, as single rows
spread over the scored rows (``pulses``) and as the last rows of the series (``late_switch``).
One reference with a continuous treatment, ``T = X1 + u``.

**Learners.** ``ridge_1_1_4``, ``Ridge(alpha=1.0)`` as an object: with it the five designs of the
issue must give the issue's figures exactly, and the run stops if they do not.
``ridge_boosting``, the default from 1.2.0 on.

**Signals** that a fit could compute at no cost, each a count of rows:

- ``count_raw``: ``(sum v^2)^2 / sum v^4`` of the treatment residual ``v`` on the scored rows. It
  is 1 when one row carries all of ``sum v^2``, and the number of rows when all carry the same.
- ``count_centred``: the same of ``v`` minus its mean over the scored rows.
- ``rows_off_mode``: the number of scored rows whose treatment is not the commonest value. The
  plan did not list it. The issue names it ("scored rows that differ from the modal treatment
  value"), and it is the one signal here that reads the treatment and not its residual.

**Responses** to a low signal:

- a notice only, which needs the signal and nothing else;
- no interval below a threshold of 5, 10, 20 or 30: measured as the share of fits that lose their
  interval, and the coverage of the default interval among the fits that keep it;
- an interval from scores adjusted for leverage. The estimate is the slope of a regression
  through the origin of the outcome residual on ``v``, so the leverage of a row is
  ``h = v^2 / sum v^2``. ``hc2`` divides each score by ``sqrt(1 - h)`` and ``hc3`` divides it by
  ``1 - h``; the adjusted scores go through the same Newey-West computation as the default. Each
  comes with the normal critical value and with a t critical value, whose degrees of freedom are
  those of the lag-0 variance estimate under equal-variance normal errors, matched by its first
  two moments: ``tr(AM)^2 / tr(AMAM)``, with ``M`` the residual maker of the regression and ``A``
  the diagonal weights of the estimate. When ``k`` rows carry equal weight and the others none,
  this is ``k - 1`` for ``hc2``. If a row has ``1 - h`` below ``1e-12``, the adjusted standard
  error is infinite: the fit gives no interval.

**What a candidate is recommended on** (the plan's criteria): a signal must order the designs as
the coverage does; a threshold must leave at least 90% coverage in every design above it; an
adjusted interval must reach 90% in every design.

Run::

    venv/bin/python docs/audits/2026-12-27_default_candidates/few_treated_rows.py \\
        --output <folder> --workers 16

The folder receives ``few_rows_draws.csv.gz`` (one row for each fit), ``few_rows_summary.csv``,
``few_rows_thresholds.csv`` and ``few_rows_run.json``.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr
from scipy.stats import t as student_t
from sklearn.linear_model import Ridge
from temporalcv import newey_west_se

from dml_ts.dml import TemporalPLRDML

HERE = Path(__file__).resolve().parent

TRUTH = 2.0
ROWS = 400
DRAWS = 400
Z = float(norm.ppf(0.975))
THRESHOLDS = (5, 10, 20, 30)
SIGNALS = ("count_raw", "count_centred", "rows_off_mode")
ADJUSTMENTS = {"hc2": 0.5, "hc3": 1.0}
LEARNERS = ("ridge_1_1_4", "ridge_boosting")
FIRST_SCORED_ROW = 70
NO_LEVERAGE_LEFT = 1e-12

ISSUE_DESIGNS = (
    "one_treated_row",
    "switch_at_398",
    "three_treated_rows",
    "switch_at_71",
    "switch_at_200",
)
COUNTS = (5, 10, 20, 50)
DESIGNS = (
    *ISSUE_DESIGNS,
    *(f"pulses_{k}" for k in COUNTS),
    *(f"late_switch_{k}" for k in COUNTS),
    "continuous",
)
# Mean estimate, spread of the estimates, mean standard error and coverage that issue #81 prints
# for dml_ts 1.1.4 with the named ridge.
FIGURES = ("mean", "sd", "mean_se", "coverage")
ISSUE_FIGURES = {
    "one_treated_row": (2.033, 0.970, 0.056, 0.075),
    "switch_at_398": (2.014, 0.697, 0.149, 0.292),
    "three_treated_rows": (2.018, 0.546, 0.425, 0.777),
    "switch_at_71": (2.002, 0.139, 0.100, 0.843),
    "switch_at_200": (1.999, 0.097, 0.087, 0.925),
}


def pulse_rows(k: int) -> np.ndarray:
    """The ``k`` single treated rows of ``pulses_k``, spread evenly over the scored rows.

    Examples
    --------
    >>> pulse_rows(5).tolist()
    [125, 180, 234, 289, 344]
    >>> int(np.diff(pulse_rows(50)).min())
    6
    """
    return np.round(np.linspace(FIRST_SCORED_ROW, ROWS - 1, k + 2)[1:-1]).astype(int)


def draw(design: str, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Outcome, treatment and controls of one draw, generated as the issue's script does.

    The controls and the outcome's error are the same numbers in every design. The reference
    design draws the treatment's own error after them.

    Examples
    --------
    >>> y, t, x = draw("switch_at_398", 0)
    >>> y.shape, x.shape, int(t.sum()), int(t[398])
    ((400,), (400, 2), 2, 1)
    >>> [int(draw(name, 0)[1].sum()) for name in ("pulses_20", "late_switch_20", "switch_at_71")]
    [20, 20, 329]
    >>> bool(np.array_equal(draw("continuous", 0)[2], x))
    True
    """
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((ROWS, 2))
    error = rng.standard_normal(ROWS)
    t = np.zeros(ROWS)
    if design == "one_treated_row":
        t[300] = 1.0
    elif design == "three_treated_rows":
        t[[100, 200, 300]] = 1.0
    elif design.startswith("switch_at_"):
        t[int(design.removeprefix("switch_at_")) :] = 1.0
    elif design.startswith("pulses_"):
        t[pulse_rows(int(design.removeprefix("pulses_")))] = 1.0
    elif design.startswith("late_switch_"):
        t[ROWS - int(design.removeprefix("late_switch_")) :] = 1.0
    elif design == "continuous":
        t = x[:, 0] + rng.standard_normal(ROWS)
    else:
        raise ValueError(f"Unknown design: {design!r}. Choose from: {', '.join(DESIGNS)}")
    return TRUTH * t + x[:, 1] + error, t, x


def effective_count(v: np.ndarray) -> float:
    """``(sum v^2)^2 / sum v^4``: how many rows carry the sum of squares of ``v``.

    Examples
    --------
    >>> effective_count(np.array([0.0, 3.0, 0.0])), effective_count(np.ones(7))
    (1.0, 7.0)
    >>> effective_count(np.zeros(3))
    nan
    """
    fourth = float(np.sum(v**4))
    return float(np.sum(v**2)) ** 2 / fourth if fourth > 0 else float("nan")


def rows_off_mode(treatment: np.ndarray) -> int:
    """The number of rows whose treatment is not the commonest value.

    Examples
    --------
    >>> rows_off_mode(np.array([0.0, 0.0, 1.0, 0.0])), rows_off_mode(np.array([0.1, 0.2, 0.3]))
    (1, 2)
    """
    _, counts = np.unique(treatment, return_counts=True)
    return int(len(treatment) - counts.max())


def degrees_of_freedom(v: np.ndarray, power: float) -> float:
    """Degrees of freedom of the lag-0 variance estimate with scores over ``(1 - h) ** power``.

    Under equal-variance normal errors the estimate has mean ``tr(AM)`` and variance
    ``2 tr(AMAM)`` times powers of the error variance, with ``M = I - v v' / v'v`` and ``A`` the
    diagonal matrix of the weights ``v^2 / ((1 - h)^(2 power) (v'v)^2)``. A multiple of a
    chi-square with ``tr(AM)^2 / tr(AMAM)`` degrees has the same two moments. The traces have
    the closed forms ``sum a (1 - h)`` and ``sum a^2 (1 - 2h) + (sum a v^2)^2 / (v'v)^2``.

    Examples
    --------
    >>> round(degrees_of_freedom(np.ones(4), 0.5), 12)
    3.0
    >>> round(degrees_of_freedom(np.array([1.0, 1.0, 0.0, 0.0, 0.0]), 0.5), 12)
    1.0
    """
    total = float(v @ v)
    leverage = v**2 / total
    weights = v**2 / ((1 - leverage) ** (2 * power) * total**2)
    trace = float(weights @ (1 - leverage))
    trace_of_square = float(weights**2 @ (1 - 2 * leverage) + (weights @ v**2) ** 2 / total**2)
    return trace**2 / trace_of_square


def adjusted_for_leverage(
    v: np.ndarray, scores: np.ndarray, power: float, bandwidth: int | str = "auto"
) -> tuple[float, float]:
    """Standard error from scores divided by ``(1 - h) ** power``, and its degrees of freedom.

    The standard error is the Newey-West one of the adjusted scores, with the bandwidth of the
    default interval unless another is given. The first example has four rows of equal weight,
    each with leverage 1/4. In the last one a single row carries everything, and no interval is
    defined.

    Examples
    --------
    >>> v, residual = np.ones(4), np.array([1.0, -1.0, 2.0, -2.0])
    >>> se, dof = adjusted_for_leverage(v, residual * v / np.mean(v**2), 0.5)
    >>> by_hand = newey_west_se(residual / np.sqrt(1 - 1 / 4), bandwidth="auto").se
    >>> bool(np.isclose(se, by_hand)), round(dof, 12)
    (True, 3.0)
    >>> adjusted_for_leverage(np.array([0.0, 1.0, 0.0]), np.array([0.0, 0.0, 0.0]), 1.0)
    (inf, nan)
    """
    rest = 1.0 - v**2 / float(v @ v)
    if rest.min() < NO_LEVERAGE_LEFT:
        return float("inf"), float("nan")
    adjusted = newey_west_se(scores / rest**power, bandwidth=bandwidth, kernel="bartlett")
    return float(adjusted.se), degrees_of_freedom(v, power)


def learner(name: str) -> Any:
    """What ``model_y`` and ``model_t`` receive for a learner of this study.

    Examples
    --------
    >>> learner("ridge_1_1_4"), learner("ridge_boosting")
    (Ridge(), 'ridge_boosting')
    """
    return {"ridge_1_1_4": Ridge(alpha=1.0), "ridge_boosting": "ridge_boosting"}[name]


def fit_one(design: str, name: str, seed: int) -> dict[str, Any]:
    """One fit: the estimate, the default standard error, the signals and the adjusted ones.

    Examples
    --------
    >>> row = fit_one("switch_at_398", "ridge_1_1_4", 0)
    >>> row["n_scored"], row["count_raw"], row["rows_off_mode"], round(row["dof_hc2"], 9)
    (330, 2.0, 2, 1.0)
    """
    y, t, x = draw(design, seed)
    spec = learner(name)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = TemporalPLRDML(n_lags=0, model_y=spec, model_t=spec, random_state=0).fit(y, t, x)
    v = result.T_residual
    scored = t[result.dropped_initial_rows :]
    assert len(scored) == len(v) == result.n_periods, (len(scored), len(v), result.n_periods)
    row: dict[str, Any] = {
        "theta": result.theta,
        "se": result.se,
        "n_scored": result.n_periods,
        "count_raw": effective_count(v),
        "count_centred": effective_count(v - v.mean()),
        "rows_off_mode": rows_off_mode(scored),
        "largest_leverage": float(np.max(v**2) / (v @ v)),
    }
    for label, power in ADJUSTMENTS.items():
        row[f"se_{label}"], row[f"dof_{label}"] = adjusted_for_leverage(
            v, result.influence_scores, power
        )
    row["warnings"] = " | ".join(sorted({f"{w.category.__name__}: {w.message}" for w in caught}))
    return row


def run_task(task: tuple[str, str, int, int]) -> list[dict[str, Any]]:
    """The fits of one design and learner for the seeds ``start`` to ``stop - 1``.

    Examples
    --------
    >>> [row["seed"] for row in run_task(("late_switch_5", "ridge_1_1_4", 3, 5))]
    [3, 4]
    """
    design, name, start, stop = task
    rows = []
    for seed in range(start, stop):
        began = time.perf_counter()
        row = fit_one(design, name, seed)
        row["seconds"] = time.perf_counter() - began
        rows.append({"design": design, "learner": name, "seed": seed} | row)
    return rows


def intervals(draws: pd.DataFrame) -> dict[str, np.ndarray]:
    """Half-width of every interval of every fit: the default one and the four adjusted ones.

    An infinite half-width is a fit without an interval.

    Examples
    --------
    >>> draws = pd.DataFrame({"se": [1.0], "se_hc2": [2.0], "dof_hc2": [1.0],
    ...                       "se_hc3": [np.inf], "dof_hc3": [np.nan]})
    >>> {name: round(float(half[0]), 2) for name, half in intervals(draws).items()}
    {'default': 1.96, 'hc2_normal': 3.92, 'hc2_t': 25.41, 'hc3_normal': inf, 'hc3_t': inf}
    """
    half = {"default": Z * draws["se"].to_numpy()}
    for label in ADJUSTMENTS:
        se = draws[f"se_{label}"].to_numpy()
        dof = draws[f"dof_{label}"].to_numpy()
        finite = np.isfinite(se)
        with_t = np.full(len(se), np.inf)
        with_t[finite] = student_t.ppf(0.975, dof[finite]) * se[finite]
        half[f"{label}_normal"] = Z * se
        half[f"{label}_t"] = with_t
    return half


def summarize(draws: pd.DataFrame) -> pd.DataFrame:
    """One row for each design and learner: the estimate, the signals and every interval.

    The coverage of an interval is taken over the fits that have one, and ``no_interval`` is
    the share of fits that have none. ``halfwidth`` is the median half-width.

    Examples
    --------
    >>> draws = pd.DataFrame({"design": "d", "learner": "l", "theta": [2.5, 5.0], "se": 1.0,
    ...     "n_scored": 330, "count_raw": [2.0, 4.0], "count_centred": 3.0, "rows_off_mode": 2,
    ...     "largest_leverage": 0.5, "se_hc2": 2.0, "dof_hc2": 1.0, "se_hc3": [1.0, np.inf],
    ...     "dof_hc3": [1.0, np.nan]})
    >>> row = summarize(draws).iloc[0]
    >>> float(row["coverage"]), float(row["coverage_hc2_normal"]), float(row["coverage_hc2_t"])
    (0.5, 1.0, 1.0)
    >>> float(row["count_raw"]), float(row["no_interval_hc3_t"]), float(row["coverage_hc3_t"])
    (3.0, 0.5, 1.0)
    """
    rows = []
    for (design, name), group in draws.groupby(["design", "learner"], sort=False):
        error = group["theta"].to_numpy() - TRUTH
        fits = len(group)
        row: dict[str, Any] = {"design": design, "learner": name, "fits": fits}
        row |= {"mean": float(group["theta"].mean()), "sd": float(np.std(error, ddof=1))}
        row["mean_se"] = float(group["se"].mean())
        for signal in SIGNALS:
            row[signal] = float(group[signal].median())
            row[f"{signal}_min"] = float(group[signal].min())
            row[f"{signal}_max"] = float(group[signal].max())
        row["largest_leverage"] = float(group["largest_leverage"].median())
        for interval, half in intervals(group).items():
            label = "" if interval == "default" else f"_{interval}"
            kept = np.isfinite(half)
            share = float(np.mean(np.abs(error[kept]) <= half[kept])) if kept.any() else np.nan
            row[f"coverage{label}"] = share
            row[f"coverage_mcse{label}"] = float(np.sqrt(share * (1 - share) / max(kept.sum(), 1)))
            row[f"halfwidth{label}"] = float(np.median(half))
            if interval != "default":
                row[f"no_interval{label}"] = float(1 - kept.mean())
        for label in ADJUSTMENTS:
            row[f"dof_{label}"] = float(group[f"dof_{label}"].median())
        rows.append(row)
    return pd.DataFrame(rows)


def thresholds(draws: pd.DataFrame) -> pd.DataFrame:
    """For each learner, signal and threshold: what "no interval below it" would leave.

    A fit loses its interval when its signal is below the threshold. A design counts as above
    the threshold when at least half of its fits keep their interval. ``lowest_coverage`` is the
    lowest coverage of the default interval among those designs, over the fits that keep it, and
    ``lowest_design`` names the design. The plan's criterion is ``lowest_coverage >= 0.90``.

    Examples
    --------
    >>> draws = pd.DataFrame({"design": ["a", "a", "b", "b"], "learner": "l",
    ...     "theta": [2.0, 9.0, 2.0, 2.0], "se": 1.0, "count_raw": [1.0, 1.0, 50.0, 50.0],
    ...     "count_centred": 50.0, "rows_off_mode": 50})
    >>> table = thresholds(draws).set_index(["signal", "threshold"])
    >>> row = table.loc[("count_raw", 5)]
    >>> row["designs_below"], float(row["lowest_coverage"]), row["lowest_design"]
    ('a', 1.0, 'b')
    >>> row = table.loc[("count_centred", 5)]
    >>> row["designs_below"], float(row["lowest_coverage"]), row["lowest_design"]
    ('', 0.5, 'a')
    """
    rows = []
    for name, of_learner in draws.groupby("learner", sort=False):
        for signal in SIGNALS:
            for threshold in THRESHOLDS:
                below, coverage = [], {}
                for design, group in of_learner.groupby("design", sort=False):
                    kept = group[signal].to_numpy() >= threshold
                    if kept.mean() < 0.5:
                        below.append(str(design))
                        continue
                    error = np.abs(group["theta"].to_numpy() - TRUTH)[kept]
                    coverage[str(design)] = float(
                        np.mean(error <= Z * group["se"].to_numpy()[kept])
                    )
                lowest = min(coverage, key=lambda key: coverage[key]) if coverage else ""
                row = {"learner": name, "signal": signal, "threshold": threshold}
                row |= {"designs_below": " ".join(below), "designs_above": len(coverage)}
                row["lowest_coverage"] = coverage[lowest] if coverage else np.nan
                rows.append(row | {"lowest_design": lowest})
    return pd.DataFrame(rows)


def order_of_the_signals(summary: pd.DataFrame) -> dict[str, dict[str, float]]:
    """Spearman's rank correlation of each signal with the default coverage, across designs.

    It is 1 when a signal orders the designs exactly as the coverage does.

    Examples
    --------
    >>> summary = pd.DataFrame({"learner": "l", "coverage": [0.1, 0.5, 0.9],
    ...     "count_raw": [1.0, 2.0, 3.0], "count_centred": [3.0, 2.0, 1.0],
    ...     "rows_off_mode": [1.0, 3.0, 2.0]})
    >>> order_of_the_signals(summary)
    {'l': {'count_raw': 1.0, 'count_centred': -1.0, 'rows_off_mode': 0.5}}
    """
    table: dict[str, dict[str, float]] = {}
    for name, group in summary.groupby("learner", sort=False):
        table[str(name)] = {
            signal: round(float(spearmanr(group[signal], group["coverage"]).statistic), 4)
            for signal in SIGNALS
        }
    return table


def compare_with_issue(summary: pd.DataFrame) -> pd.DataFrame:
    """The five designs of the issue with ``ridge_1_1_4``, beside the figures the issue prints.

    ``same`` says whether all four figures agree after rounding to three decimals.

    Examples
    --------
    >>> summary = pd.DataFrame({"design": ["switch_at_200"], "learner": "ridge_1_1_4",
    ...     "mean": 1.9991, "sd": 0.0972, "mean_se": 0.0868, "coverage": 0.925})
    >>> compare_with_issue(summary)[["design", "same"]].values.tolist()
    [['switch_at_200', True]]
    """
    rows = []
    of_ridge = summary[summary["learner"] == "ridge_1_1_4"].set_index("design")
    for design, printed in ISSUE_FIGURES.items():
        if design not in of_ridge.index:
            continue
        here = tuple(round(float(of_ridge.loc[design, column]), 3) for column in FIGURES)
        row = {"design": design} | dict(zip(FIGURES, here, strict=True))
        row |= {f"issue_{column}": value for column, value in zip(FIGURES, printed, strict=True)}
        rows.append(row | {"same": here == printed})
    return pd.DataFrame(rows)


def provenance(draws: pd.DataFrame, seconds: float, workers: int) -> dict[str, Any]:
    """What ran: the commit, the versions, the time and every warning with its count.

    Examples
    --------
    >>> draws = pd.DataFrame({"design": "d", "learner": "l", "seed": [0, 1], "seconds": 0.5,
    ...                       "warnings": ["RuntimeWarning: w", ""]})
    >>> record = provenance(draws, 1.0, 2)
    >>> record["fits"], record["warnings"], record["mean_seconds_of_a_fit"]
    (2, {'RuntimeWarning: w': 1}, {'l': 0.5})
    """
    import sklearn
    import temporalcv

    import dml_ts

    def git(*arguments: str) -> str:
        done = subprocess.run(["git", *arguments], cwd=HERE, capture_output=True, text=True)
        return done.stdout.strip()

    messages: Counter[str] = Counter()
    for text in draws["warnings"].fillna(""):
        messages.update(part for part in str(text).split(" | ") if part)
    by_learner = draws.groupby("learner", sort=False)["seconds"].mean()
    return {
        "study": "few treated rows (#81), exploratory",
        "commit": git("rev-parse", "HEAD"),
        "uncommitted_changes": git("status", "--porcelain"),
        "versions": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "scikit-learn": sklearn.__version__,
            "temporalcv": temporalcv.__version__,
            "dml_ts": dml_ts.__version__,
        },
        "seeds": "0 to 399 in every design, as in the issue's script",
        "fits": len(draws),
        "workers": workers,
        "threads": {name: os.environ.get(name) for name in ("OMP_NUM_THREADS", "DML_N_JOBS")},
        "wall_seconds": round(seconds, 1),
        "mean_seconds_of_a_fit": {str(k): round(float(v), 4) for k, v in by_learner.items()},
        "warnings": dict(messages.most_common()),
    }


def main(argv: list[str] | None = None) -> None:
    """Run the study, or the part of it that ``--draws`` asks for.

    Examples
    --------
    ``main(["--output", "/tmp/out", "--draws", "4", "--workers", "2"])`` writes four files.
    """
    parser = argparse.ArgumentParser(description=str(__doc__).splitlines()[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=16)
    parser.add_argument("--draws", type=int, default=DRAWS, help="draws a design (pilot: 20)")
    parser.add_argument("--chunk", type=int, default=25, help="draws in one task")
    options = parser.parse_args(argv)
    if not 1 <= options.workers <= 16:
        parser.error("this study runs on at most 16 processes")
    threads = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "DML_N_JOBS")
    if any(os.environ.get(name) != "1" for name in threads):
        parser.error(f"set each of {', '.join(threads)} to 1: every process computes on one thread")
    options.output.mkdir(parents=True, exist_ok=True)

    tasks = [
        (design, name, start, min(start + options.chunk, options.draws))
        for name in reversed(LEARNERS)
        for design in DESIGNS
        for start in range(0, options.draws, options.chunk)
    ]
    began = time.perf_counter()
    with ProcessPoolExecutor(max_workers=options.workers) as pool:
        rows = [row for part in pool.map(run_task, tasks) for row in part]
    seconds = time.perf_counter() - began

    draws = pd.DataFrame(rows)
    order = {name: position for position, name in enumerate(DESIGNS)}
    draws["_design"] = draws["design"].map(order)
    draws["_learner"] = draws["learner"].map({name: i for i, name in enumerate(LEARNERS)})
    draws = draws.sort_values(["_design", "_learner", "seed"]).drop(columns=["_design", "_learner"])
    record = provenance(draws, seconds, options.workers)
    stored = draws.drop(columns=["seconds", "warnings"])
    stored.to_csv(
        options.output / "few_rows_draws.csv.gz",
        index=False,
        float_format="%.10g",
        compression={"method": "gzip", "mtime": 0},
    )
    summary = summarize(stored)
    summary.to_csv(options.output / "few_rows_summary.csv", index=False, float_format="%.6g")
    table = thresholds(stored)
    table.to_csv(options.output / "few_rows_thresholds.csv", index=False, float_format="%.6g")
    issue = compare_with_issue(summary)
    record["rank_correlation_of_signal_and_coverage"] = order_of_the_signals(summary)
    record["issue_figures_reproduced"] = bool(issue["same"].all())
    (options.output / "few_rows_run.json").write_text(json.dumps(record, indent=2) + "\n")
    print(issue.to_string(index=False))
    print(f"{len(draws)} fits in {seconds:.0f} seconds on {options.workers} processes")
    if options.draws == DRAWS and not bool(issue["same"].all()):
        raise SystemExit("a design of the issue does not give the issue's figures")


if __name__ == "__main__":
    main()
