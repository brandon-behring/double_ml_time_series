"""Measurement B of 2026-12-27: what a fit can say when few rows carry the treatment (#81).

Exploratory. It fixes no default and no printed number.

The data are those of the issue: 400 rows, slope 2, two white controls, white errors, and
``TemporalPLRDML`` with ``n_lags=0`` and its default folds, which score the rows 70 to 399. The
treatment is a fixed pattern of zeros and ones, except in the reference design.

**History.** The first run was made on 2026-12-27 with the seeds 0 to 399, 14 designs, and four
adjusted intervals that all kept the kernel's lags. Its designs, signals, responses and criteria
stood in this file before that run. An independent review of that run found that the lags
themselves shorten the interval where the treated rows are neighbours. This file was then
extended, on the same day, by what is marked "added" below, and run again. What was added was
chosen after the first run and two trial runs of this file on the seeds 0 to 399 had been seen.
So the seeds 400 to 799 were added too: this file was committed before any fit on them.

**Designs.** The five of the issue. Eight more, which the plan named as "5, 10, 20 and 50 treated
rows" without saying where the rows lie: so each count comes in two layouts, as single rows
spread over the scored rows (``pulses``) and as the last rows of the series (``late_switch``).
One reference with a continuous treatment, ``T = X1 + u``. Added: four of these designs with an
outcome error that is an autoregression of order one with coefficient 0.8 and variance 1
(``_ar80``), because an interval without lags has to be seen where the errors persist.

**Seeds.** 0 to 399, the seeds of the issue's script (the first set), and, added, 400 to 799 (the
second set), in every design.

**Learners.** ``ridge_1_1_4``, ``Ridge(alpha=1.0)`` as an object: with it the five designs of the
issue must give the issue's figures exactly on the first set, and the run ends with an error if
they do not. ``ridge_boosting``, the default from 1.2.0 on.

**Signals** that a fit could compute at no cost:

- ``count_raw``: ``(sum v^2)^2 / sum v^4`` of the treatment residual ``v`` on the scored rows. It
  is 1 when one row carries all of ``sum v^2``, and the number of rows when all carry the same.
- ``count_centred``: the same of ``v`` minus its mean over the scored rows.
- ``rows_off_mode``: the number of scored rows whose treatment is not the commonest value. The
  plan did not list it. The issue names it ("scored rows that differ from the modal treatment
  value"), and it is the one count here that reads the treatment and not its residual.
- Added: ``warned``, whether the estimator itself warned that a cross-validated R² of a nuisance
  is below -0.25.

**Responses** to a low signal:

- a notice only, which needs the signal and nothing else;
- no interval below a threshold of 5, 10, 20 or 30: measured as the share of fits that lose their
  interval, and the coverage among the fits that keep it;
- an interval from scores adjusted for leverage. The estimate is the slope of a regression
  through the origin of the outcome residual on ``v``, so the leverage of a row is
  ``h = v^2 / sum v^2``. ``hc2`` divides each score by ``sqrt(1 - h)`` and ``hc3`` divides it by
  ``1 - h``. In the first run the adjusted scores went through the Newey-West computation of the
  default interval, with its lags. Added: the same without lags (``lag0``), the default scores
  without lags, and the larger of the standard error with the lags and the one without
  (``larger``), which is the kernel estimate with the lag-0 estimate as its floor. Added too,
  because the repair of #54 may select it: the prewhitened interval of the estimator
  (``hac_prewhiten=True``), and the larger of the prewhitened ``hc2`` standard error and the
  ``hc2`` one without lags. Each adjusted
  interval comes with the normal critical value and with a t critical value, whose degrees of
  freedom are those of the lag-0 variance estimate under equal-variance normal errors, matched
  by its first two moments: ``tr(AM)^2 / tr(AMAM)``, with ``M`` the residual maker of the
  regression and ``A`` the diagonal weights of the estimate. When ``k`` rows carry equal weight
  and the others none, this is ``k - 1`` for ``hc2``. With the lags the variance estimate has
  fewer degrees than that, so the t value is then too small. If a row has ``1 - h`` below
  ``1e-12``, the adjusted standard error is infinite: the fit gives no interval.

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
import hashlib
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
from scipy.signal import lfilter
from scipy.stats import norm, spearmanr
from scipy.stats import t as student_t
from sklearn.linear_model import Ridge
from temporalcv import newey_west_se

from dml_ts.dml import TemporalPLRDML

HERE = Path(__file__).resolve().parent

TRUTH = 2.0
ROWS = 400
DRAWS = 400  # seeds of one set
SETS = ("first", "second")  # the seeds 0 to 399 and 400 to 799
PERSISTENCE = 0.8
Z = float(norm.ppf(0.975))
THRESHOLDS = (5, 10, 20, 30)
SIGNALS = ("count_raw", "count_centred", "rows_off_mode")
ADJUSTMENTS = {"hc2": 0.5, "hc3": 1.0}
LEARNERS = ("ridge_1_1_4", "ridge_boosting")
FIRST_SCORED_ROW = 70
NO_LEVERAGE_LEFT = 1e-12
POOR_NUISANCE = "Nuisance model diagnostics are poor"

ISSUE_DESIGNS = (
    "one_treated_row",
    "switch_at_398",
    "three_treated_rows",
    "switch_at_71",
    "switch_at_200",
)
COUNTS = (5, 10, 20, 50)
WHITE_DESIGNS = (
    *ISSUE_DESIGNS,
    *(f"pulses_{k}" for k in COUNTS),
    *(f"late_switch_{k}" for k in COUNTS),
    "continuous",
)
PERSISTENT_DESIGNS = (
    "late_switch_10_ar80",
    "pulses_10_ar80",
    "switch_at_200_ar80",
    "continuous_ar80",
)
DESIGNS = (*WHITE_DESIGNS, *PERSISTENT_DESIGNS)
# Every interval of a fit. The first five are those of the first run, with the kernel's lags.
INTERVALS = (
    "default",
    "hc2_normal",
    "hc2_t",
    "hc3_normal",
    "hc3_t",
    "lag0",
    "hc2_lag0_normal",
    "hc2_lag0_t",
    "hc3_lag0_normal",
    "hc3_lag0_t",
    "larger",
    "hc2_larger_t",
    "hc3_larger_t",
    "prewhitened",
    "hc2_larger_prewhitened_t",
)
# The intervals that "no interval below a threshold" is measured with.
THRESHOLD_INTERVALS = ("default", "hc2_lag0_t", "hc2_larger_t")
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


def autoregression(innovations: np.ndarray, coefficient: float) -> np.ndarray:
    """An autoregression of order one with variance 1 at every date, from white innovations.

    The first value is the first innovation. Each later one is ``coefficient`` times the value
    before it plus ``sqrt(1 - coefficient^2)`` times its innovation.

    Examples
    --------
    >>> autoregression(np.array([1.0, 0.0, 0.0]), 0.5).tolist()
    [1.0, 0.5, 0.25]
    >>> values = autoregression(np.random.default_rng(0).standard_normal(200_000), 0.8)
    >>> round(float(values.var()), 2), round(float(np.corrcoef(values[1:], values[:-1])[0, 1]), 2)
    (1.0, 0.8)
    """
    scaled = np.sqrt(1.0 - coefficient**2) * innovations
    scaled[0] = innovations[0]
    return np.asarray(lfilter([1.0], [1.0, -coefficient], scaled))


def draw(design: str, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Outcome, treatment and controls of one draw, generated as the issue's script does.

    The controls and the innovations of the outcome's error are the same numbers in every
    design. A design that ends in ``_ar80`` has the pattern of the design without the ending
    and a persistent error. The reference design draws the treatment's own error last.

    Examples
    --------
    >>> y, t, x = draw("switch_at_398", 0)
    >>> y.shape, x.shape, int(t.sum()), int(t[398])
    ((400,), (400, 2), 2, 1)
    >>> [int(draw(name, 0)[1].sum()) for name in ("pulses_20", "late_switch_20", "switch_at_71")]
    [20, 20, 329]
    >>> bool(np.array_equal(draw("continuous", 0)[2], x))
    True
    >>> persistent = draw("late_switch_10_ar80", 0)
    >>> bool(np.array_equal(persistent[1], draw("late_switch_10", 0)[1]))
    True
    >>> bool(persistent[0][0] == draw("late_switch_10", 0)[0][0])
    True
    """
    pattern = design.removesuffix("_ar80")
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((ROWS, 2))
    error = rng.standard_normal(ROWS)
    if design != pattern:
        error = autoregression(error, PERSISTENCE)
    t = np.zeros(ROWS)
    if pattern == "one_treated_row":
        t[300] = 1.0
    elif pattern == "three_treated_rows":
        t[[100, 200, 300]] = 1.0
    elif pattern.startswith("switch_at_"):
        t[int(pattern.removeprefix("switch_at_")) :] = 1.0
    elif pattern.startswith("pulses_"):
        t[pulse_rows(int(pattern.removeprefix("pulses_")))] = 1.0
    elif pattern.startswith("late_switch_"):
        t[ROWS - int(pattern.removeprefix("late_switch_")) :] = 1.0
    elif pattern == "continuous":
        t = x[:, 0] + rng.standard_normal(ROWS)
    else:
        raise ValueError(f"Unknown design: {design!r}. Choose from: {', '.join(DESIGNS)}")
    return TRUTH * t + x[:, 1] + error, t, x


def kernel_share(k: int, lags: int) -> float:
    """Expected kernel variance estimate over the lag-0 one, for ``k`` neighbours of equal weight.

    The scores of ``k`` adjacent rows that alone carry the treatment are the errors of those
    rows minus their mean, so they sum to zero and their products at the lags are negative on
    average. With white errors of variance 1 the lag-0 sum of squares has mean ``k - 1``. The
    Bartlett weights ``1 - d / (lags + 1)`` give the kernel sum the mean
    ``k - (1 / k) * sum over |d| <= lags of weight(d) * (k - |d|)``. For two rows the ratio is
    ``1 / (lags + 1)`` exactly, in every draw, because the two scores are ``+r`` and ``-r``.

    Examples
    --------
    >>> [round(kernel_share(k, 6), 3) for k in (2, 5, 10, 20, 50)]
    [0.143, 0.286, 0.511, 0.726, 0.884]
    >>> round(7 * kernel_share(2, 6), 12), kernel_share(40, 0)
    (1.0, 1.0)
    """
    if k < 2 or lags < 0:
        raise ValueError(f"expected at least two rows and no negative lag, got k={k}, lags={lags}")
    distances = np.arange(1, min(lags, k - 1) + 1)
    weighted = float(np.sum((1 - distances / (lags + 1)) * (k - distances)))
    return (k - (k + 2 * weighted) / k) / (k - 1)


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
    v: np.ndarray,
    scores: np.ndarray,
    power: float,
    bandwidth: int | str = "auto",
    prewhiten: bool = False,
) -> tuple[float, float]:
    """Standard error from scores divided by ``(1 - h) ** power``, and its degrees of freedom.

    The standard error is the Newey-West one of the adjusted scores, with the bandwidth of the
    default interval unless another is given; bandwidth 0 uses no lag, and ``prewhiten`` is the
    estimator's ``hac_prewhiten``. The first example has four rows of equal weight, each with
    leverage 1/4. In the last one a single row carries everything, and no interval is defined.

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
    adjusted = newey_west_se(
        scores / rest**power, bandwidth=bandwidth, kernel="bartlett", prewhiten=prewhiten
    )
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
    """One fit: the estimate, its standard errors with and without lags, and the signals.

    Two treated rows at the end are neighbours, and the six lags of the default interval then
    divide its variance estimate by exactly seven.

    Examples
    --------
    >>> row = fit_one("switch_at_398", "ridge_1_1_4", 0)
    >>> row["n_scored"], row["count_raw"], row["rows_off_mode"], round(row["dof_hc2"], 9)
    (330, 2.0, 2, 1.0)
    >>> round((row["se_lag0"] / row["se"]) ** 2, 9), row["warned"]
    (7.0, False)
    """
    y, t, x = draw(design, seed)
    spec = learner(name)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = TemporalPLRDML(n_lags=0, model_y=spec, model_t=spec, random_state=0).fit(y, t, x)
    v, scores = result.T_residual, result.influence_scores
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
        row[f"se_{label}"], row[f"dof_{label}"] = adjusted_for_leverage(v, scores, power)
    row["se_lag0"] = float(newey_west_se(scores, bandwidth=0, kernel="bartlett").se)
    for label, power in ADJUSTMENTS.items():
        row[f"se_{label}_lag0"], _ = adjusted_for_leverage(v, scores, power, bandwidth=0)
    whitened = newey_west_se(scores, bandwidth="auto", kernel="bartlett", prewhiten=True)
    row["se_prewhitened"] = float(whitened.se)
    row["se_hc2_prewhitened"], _ = adjusted_for_leverage(
        v, scores, ADJUSTMENTS["hc2"], prewhiten=True
    )
    said = sorted({f"{w.category.__name__}: {w.message}" for w in caught})
    row["warned"] = any(POOR_NUISANCE in text for text in said)
    row["warnings"] = " | ".join(said)
    return row


def run_task(task: tuple[str, str, int, int]) -> list[dict[str, Any]]:
    """The fits of one design and learner for the seeds ``start`` to ``stop - 1``.

    Examples
    --------
    >>> [row["seed"] for row in run_task(("late_switch_5", "ridge_1_1_4", 403, 405))]
    [403, 404]
    """
    design, name, start, stop = task
    rows = []
    for seed in range(start, stop):
        began = time.perf_counter()
        row = fit_one(design, name, seed)
        row["seconds"] = time.perf_counter() - began
        rows.append({"design": design, "learner": name, "seed": seed} | row)
    return rows


def seed_set(seeds: pd.Series) -> np.ndarray:
    """The set of each seed: ``first`` for 0 to 399, ``second`` from 400 on.

    Examples
    --------
    >>> seed_set(pd.Series([0, 399, 400, 799])).tolist()
    ['first', 'first', 'second', 'second']
    """
    return np.where(seeds.to_numpy() < DRAWS, SETS[0], SETS[1])


def intervals(draws: pd.DataFrame) -> dict[str, np.ndarray]:
    """Half-width of every interval of every fit, by the names of ``INTERVALS``.

    ``default`` and ``lag0`` are the scores as the estimator forms them, with the kernel's lags
    and without, and ``larger`` is the wider of the two. The others divide the scores by a power
    of ``1 - h`` first. An infinite half-width is a fit without an interval.

    Examples
    --------
    >>> draws = pd.DataFrame({"se": [1.0], "se_lag0": [1.5], "se_hc2": [2.0], "dof_hc2": [1.0],
    ...     "se_hc2_lag0": [3.0], "se_hc3": [np.inf], "dof_hc3": [np.nan],
    ...     "se_hc3_lag0": [np.inf], "se_prewhitened": [0.5], "se_hc2_prewhitened": [4.0]})
    >>> half = {name: round(float(width[0]), 2) for name, width in intervals(draws).items()}
    >>> half["default"], half["lag0"], half["hc2_normal"], half["hc2_t"], half["hc2_lag0_t"]
    (1.96, 2.94, 3.92, 25.41, 38.12)
    >>> half["larger"], half["hc2_larger_t"], half["hc3_larger_t"]
    (2.94, 38.12, inf)
    >>> half["prewhitened"], half["hc2_larger_prewhitened_t"]
    (0.98, 50.82)
    >>> half["hc3_normal"], half["hc3_lag0_t"], tuple(half) == INTERVALS
    (inf, inf, True)
    """
    half = {"default": Z * draws["se"].to_numpy(), "lag0": Z * draws["se_lag0"].to_numpy()}
    half["larger"] = np.maximum(half["default"], half["lag0"])
    for label in ADJUSTMENTS:
        dof = draws[f"dof_{label}"].to_numpy()
        for lags in ("", "_lag0"):
            se = draws[f"se_{label}{lags}"].to_numpy()
            finite = np.isfinite(se)
            with_t = np.full(len(se), np.inf)
            with_t[finite] = student_t.ppf(0.975, dof[finite]) * se[finite]
            half[f"{label}{lags}_normal"] = Z * se
            half[f"{label}{lags}_t"] = with_t
        half[f"{label}_larger_t"] = np.maximum(half[f"{label}_t"], half[f"{label}_lag0_t"])
    half["prewhitened"] = Z * draws["se_prewhitened"].to_numpy()
    whitened = draws["se_hc2_prewhitened"].to_numpy()
    finite = np.isfinite(whitened)
    with_t = np.full(len(whitened), np.inf)
    with_t[finite] = student_t.ppf(0.975, draws["dof_hc2"].to_numpy()[finite]) * whitened[finite]
    half["hc2_larger_prewhitened_t"] = np.maximum(with_t, half["hc2_lag0_t"])
    return {name: half[name] for name in INTERVALS}


def summarize(draws: pd.DataFrame) -> pd.DataFrame:
    """One row for each design, learner and set of seeds: the estimate, signals and intervals.

    The coverage of an interval is taken over the fits that have one, and ``no_interval`` is
    the share of fits that have none. ``halfwidth`` is the median half-width, and ``warned`` the
    share of fits in which the estimator warned of a poor nuisance fit.

    Examples
    --------
    >>> draws = pd.DataFrame({"design": "d", "learner": "l", "seed": [0, 1], "theta": [2.5, 5.0],
    ...     "se": 1.0, "se_lag0": 2.0, "n_scored": 330, "count_raw": [2.0, 4.0],
    ...     "count_centred": 3.0, "rows_off_mode": 2, "largest_leverage": 0.5, "se_hc2": 2.0,
    ...     "dof_hc2": 1.0, "se_hc2_lag0": 2.0, "se_hc3": [1.0, np.inf], "dof_hc3": [1.0, np.nan],
    ...     "se_hc3_lag0": [1.0, np.inf], "se_prewhitened": 1.0, "se_hc2_prewhitened": 1.0,
    ...     "warned": [True, False]})
    >>> row = summarize(draws).iloc[0]
    >>> row["set"], float(row["coverage"]), float(row["coverage_lag0"]), float(row["warned"])
    ('first', 0.5, 1.0, 0.5)
    >>> float(row["coverage_hc2_normal"]), float(row["coverage_hc2_t"])
    (1.0, 1.0)
    >>> float(row["count_raw"]), float(row["no_interval_hc3_t"]), float(row["coverage_hc3_t"])
    (3.0, 0.5, 1.0)
    """
    rows = []
    keyed = draws.assign(set=seed_set(draws["seed"]))
    for (design, name, seeds), group in keyed.groupby(["design", "learner", "set"], sort=False):
        error = group["theta"].to_numpy() - TRUTH
        fits = len(group)
        row: dict[str, Any] = {"design": design, "learner": name, "set": seeds, "fits": fits}
        row |= {"mean": float(group["theta"].mean()), "sd": float(np.std(error, ddof=1))}
        row["mean_se"] = float(group["se"].mean())
        for signal in SIGNALS:
            row[signal] = float(group[signal].median())
            row[f"{signal}_min"] = float(group[signal].min())
            row[f"{signal}_max"] = float(group[signal].max())
        row["largest_leverage"] = float(group["largest_leverage"].median())
        row["warned"] = float(group["warned"].mean())
        for interval, half in intervals(group).items():
            label = "" if interval == "default" else f"_{interval}"
            kept = np.isfinite(half)
            share = float(np.mean(np.abs(error[kept]) <= half[kept])) if kept.any() else np.nan
            row[f"coverage{label}"] = share
            row[f"coverage_mcse{label}"] = float(np.sqrt(share * (1 - share) / max(kept.sum(), 1)))
            row[f"halfwidth{label}"] = float(np.median(half))
            if interval not in ("default", "lag0"):
                row[f"no_interval{label}"] = float(1 - kept.mean())
        for label in ADJUSTMENTS:
            row[f"dof_{label}"] = float(group[f"dof_{label}"].median())
        rows.append(row)
    return pd.DataFrame(rows)


def thresholds(draws: pd.DataFrame) -> pd.DataFrame:
    """For each learner, set, signal, threshold and interval: what "no interval below" leaves.

    A fit loses its interval when its signal is below the threshold, so a fit whose signal
    equals the threshold keeps it. A design counts as above the threshold when at least half of
    its fits keep their interval, and ``designs_split`` counts the designs in which some fits
    keep it and some lose it. ``lowest_coverage`` is the lowest coverage of the interval among
    the designs above, over the fits that keep it, and ``lowest_design`` names the design. The
    plan's criterion is ``lowest_coverage >= 0.90``. Only the designs with white errors enter.

    Examples
    --------
    >>> draws = pd.DataFrame({"design": ["a", "a", "b", "b"], "learner": "l", "seed": [0, 1] * 2,
    ...     "theta": [2.0, 9.0, 2.0, 2.0], "se": 1.0, "se_lag0": 1.0, "se_hc2": 1.0,
    ...     "se_hc2_lag0": 9.0, "dof_hc2": 5.0, "se_hc3": 1.0, "se_hc3_lag0": 1.0, "dof_hc3": 5.0,
    ...     "se_prewhitened": 1.0, "se_hc2_prewhitened": 1.0,
    ...     "count_raw": [1.0, 1.0, 50.0, 50.0], "count_centred": 50.0,
    ...     "rows_off_mode": [5, 4, 50, 50]})
    >>> table = thresholds(draws).set_index(["signal", "threshold", "interval"])
    >>> row = table.loc[("count_raw", 5, "default")]
    >>> row["designs_below"], float(row["lowest_coverage"]), row["lowest_design"]
    ('a', 1.0, 'b')
    >>> row = table.loc[("count_centred", 5, "default")]
    >>> row["designs_below"], float(row["lowest_coverage"]), row["lowest_design"]
    ('', 0.5, 'a')
    >>> float(table.loc[("count_centred", 5, "hc2_lag0_t"), "lowest_coverage"])
    1.0
    >>> int(table.loc[("rows_off_mode", 5, "default"), "designs_split"])
    1
    """
    rows = []
    white = draws[~draws["design"].str.endswith("_ar80")]
    keyed = white.assign(set=seed_set(white["seed"]))
    for (name, seeds), part in keyed.groupby(["learner", "set"], sort=False):
        groups = [(str(design), group) for design, group in part.groupby("design", sort=False)]
        halves = {design: intervals(group) for design, group in groups}
        for signal in SIGNALS:
            for threshold in THRESHOLDS:
                for interval in THRESHOLD_INTERVALS:
                    below, coverage, split = [], {}, 0
                    for design, group in groups:
                        kept = group[signal].to_numpy() >= threshold
                        split += int(0 < kept.mean() < 1)
                        if kept.mean() < 0.5:
                            below.append(design)
                            continue
                        half = halves[design][interval]
                        kept &= np.isfinite(half)
                        error = np.abs(group["theta"].to_numpy() - TRUTH)
                        coverage[design] = float(np.mean(error[kept] <= half[kept]))
                    lowest = min(coverage, key=lambda key: coverage[key]) if coverage else ""
                    row = {"learner": name, "set": seeds, "signal": signal}
                    row |= {"threshold": threshold, "interval": interval}
                    row |= {"designs_below": " ".join(below), "designs_above": len(coverage)}
                    row |= {"designs_split": split}
                    row["lowest_coverage"] = coverage[lowest] if coverage else np.nan
                    rows.append(row | {"lowest_design": lowest})
    return pd.DataFrame(rows)


def order_of_the_signals(summary: pd.DataFrame) -> dict[str, dict[str, dict[str, float]]]:
    """Spearman's rank correlation of each signal with the default coverage, across designs.

    It is 1 when a signal orders the designs exactly as the coverage does. One figure for each
    learner and group of designs: the designs with white errors in the first set of seeds
    (``first``) and in the second (``second``), and the five designs of the issue in the first
    set (``issue``), which is what the issue asked about.

    Examples
    --------
    >>> summary = pd.DataFrame({"design": ["switch_at_398", "switch_at_71", "pulses_5"],
    ...     "learner": "l", "set": "first", "coverage": [0.1, 0.5, 0.9],
    ...     "count_raw": [1.0, 2.0, 3.0], "count_centred": [3.0, 2.0, 1.0],
    ...     "rows_off_mode": [1.0, 3.0, 2.0]})
    >>> order = order_of_the_signals(summary)["l"]
    >>> order["first"]
    {'count_raw': 1.0, 'count_centred': -1.0, 'rows_off_mode': 0.5}
    >>> list(order), order["issue"]["count_raw"]
    (['first', 'issue'], 1.0)
    """
    table: dict[str, dict[str, dict[str, float]]] = {}
    white = summary[~summary["design"].str.endswith("_ar80")]
    for name, of_learner in white.groupby("learner", sort=False):
        groups = {str(seeds): group for seeds, group in of_learner.groupby("set", sort=False)}
        if SETS[0] in groups:
            first = groups[SETS[0]]
            groups["issue"] = first[first["design"].isin(ISSUE_DESIGNS)]
        table[str(name)] = {
            label: {
                signal: round(float(spearmanr(group[signal], group["coverage"]).statistic), 4)
                for signal in SIGNALS
            }
            for label, group in sorted(groups.items())
        }
    return table


def compare_with_issue(summary: pd.DataFrame) -> pd.DataFrame:
    """The five designs of the issue with ``ridge_1_1_4`` on the issue's seeds, beside its figures.

    ``same`` says whether all four figures agree after rounding to three decimals.

    Examples
    --------
    >>> summary = pd.DataFrame({"design": ["switch_at_200"], "learner": "ridge_1_1_4",
    ...     "set": "first", "mean": 1.9991, "sd": 0.0972, "mean_se": 0.0868, "coverage": 0.925})
    >>> compare_with_issue(summary)[["design", "same"]].values.tolist()
    [['switch_at_200', True]]
    """
    rows = []
    chosen = (summary["learner"] == "ridge_1_1_4") & (summary["set"] == SETS[0])
    of_ridge = summary[chosen].set_index("design")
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
    >>> record["fits"], record["warnings"], record["mean_seconds_of_a_fit"], record["seeds"]
    (2, {'RuntimeWarning: w': 1}, {'l': 0.5}, '0 to 1 in every design')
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
        "study": "few treated rows (#81), exploratory, second run",
        "commit": git("rev-parse", "HEAD"),
        "driver_sha256": sha256(Path(__file__).resolve()),
        "uncommitted_changes": git("status", "--porcelain"),
        "versions": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "scikit-learn": sklearn.__version__,
            "temporalcv": temporalcv.__version__,
            "dml_ts": dml_ts.__version__,
        },
        "seeds": f"{draws['seed'].min()} to {draws['seed'].max()} in every design",
        "fits": len(draws),
        "workers": workers,
        "threads": {name: os.environ.get(name) for name in ("OMP_NUM_THREADS", "DML_N_JOBS")},
        "wall_seconds": round(seconds, 1),
        "mean_seconds_of_a_fit": {str(k): round(float(v), 4) for k, v in by_learner.items()},
        "warnings": dict(messages.most_common()),
    }


def sha256(path: Path) -> str:
    """The SHA-256 of a file, as the record of a run stores it for each file that it wrote.

    Examples
    --------
    >>> import tempfile
    >>> with tempfile.TemporaryDirectory() as folder:
    ...     _ = Path(folder, "empty").write_bytes(b"")
    ...     sha256(Path(folder, "empty"))[:16]
    'e3b0c44298fc1c14'
    """
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv: list[str] | None = None) -> None:
    """Run the study, or the part of it that ``--seeds`` asks for.

    Examples
    --------
    ``main(["--output", "/tmp/out", "--seeds", "4", "--workers", "2"])`` writes four files.
    """
    parser = argparse.ArgumentParser(description=str(__doc__).splitlines()[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=16)
    parser.add_argument("--seeds", type=int, default=len(SETS) * DRAWS, help="seeds from 0 on")
    parser.add_argument("--chunk", type=int, default=25, help="seeds in one task")
    options = parser.parse_args(argv)
    if not 1 <= options.workers <= 16:
        parser.error("this study runs on at most 16 processes")
    threads = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "DML_N_JOBS")
    if any(os.environ.get(name) != "1" for name in threads):
        parser.error(f"set each of {', '.join(threads)} to 1: every process computes on one thread")
    options.output.mkdir(parents=True, exist_ok=True)

    tasks = [
        (design, name, start, min(start + options.chunk, options.seeds))
        for name in reversed(LEARNERS)
        for design in DESIGNS
        for start in range(0, options.seeds, options.chunk)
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
    summary.to_csv(options.output / "few_rows_summary.csv", index=False, float_format="%.10g")
    table = thresholds(stored)
    table.to_csv(options.output / "few_rows_thresholds.csv", index=False, float_format="%.10g")
    issue = compare_with_issue(summary)
    record["rank_correlation_of_signal_and_coverage"] = order_of_the_signals(summary)
    record["issue_figures_reproduced"] = bool(issue["same"].all())
    written = ("few_rows_draws.csv.gz", "few_rows_summary.csv", "few_rows_thresholds.csv")
    record["sha256"] = {name: sha256(options.output / name) for name in written}
    (options.output / "few_rows_run.json").write_text(json.dumps(record, indent=2) + "\n")
    print(issue.to_string(index=False))
    print(f"{len(draws)} fits in {seconds:.0f} seconds on {options.workers} processes")
    if options.seeds >= DRAWS and not bool(issue["same"].all()):
        raise SystemExit("a design of the issue does not give the issue's figures")


if __name__ == "__main__":
    main()
