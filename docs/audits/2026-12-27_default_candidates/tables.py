"""The tables and the generated figures of this folder's README, computed from the stored fits.

Run::

    venv/bin/python docs/audits/2026-12-27_default_candidates/tables.py            # prints them
    venv/bin/python docs/audits/2026-12-27_default_candidates/tables.py --write    # writes README.md

``README.md`` is ``README.template.md`` with every ``[TABLE: name]`` and ``[VALUE: name]`` replaced
by what this module computes. So a figure of the README is a figure of the stored files, and the
README is not edited by hand.

Every figure is computed here from the stored fits, the two files ``*_draws.csv.gz``, by code that
calls no function of the drivers. The drivers stored summaries of their own. A test compares the
two, so an error in either computation shows.
"""

from __future__ import annotations

import argparse
import functools
import json
import re
import textwrap
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import binomtest, norm, spearmanr
from scipy.stats import t as student_t

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent / "2026-11-22_mathematical_review" / "summary.csv"

# The slope of both generators, the critical value of a 95% interval, and the coverage that a
# candidate of measurement B must reach in a design.
TRUTH = 2.0
Z = float(norm.ppf(0.975))
CRITERION = 0.90

NEW, RIDGE, FOREST = "ridge_boosting", "ridge_1_1_4", "forest_1_1_4"

# ---------------------------------------------------------------------------------------------
# Measurement A
# ---------------------------------------------------------------------------------------------
ARM = ["cell", "n", "controls", "folds", "learner"]
CELL_NAMES = {
    "white": "white errors",
    "ar80": "errors at 0.8",
    "ar95": "errors at 0.95",
    "ar95_controls95": "errors and controls at 0.95",
}
CONTROL_NAMES = {
    "current": "current",
    "treatment_lag": "+ lag of T",
    "all_lags": "+ lags of Y, T, X",
}
FOLD_NAMES = {"time_series_split": "forward", "two_sided": "two-sided"}
# The cells with errors at 0.95, and the arm that keeps every default of the estimator.
PERSISTENT = [(cell, n) for cell in ("ar95", "ar95_controls95") for n in (200, 500, 1000)]
EVERY_CELL = [("white", 500), ("ar80", 500), *PERSISTENT]
DEFAULT_ARM = ("treatment_lag", "time_series_split")
BASELINE = (*DEFAULT_ARM, NEW, "default")
# Each candidate as (name, controls, folds, learner, interval). It is compared with BASELINE.
CANDIDATES = [
    ("Prewhitened interval", "treatment_lag", "time_series_split", NEW, "prewhitened"),
    ("Two-sided folds", "treatment_lag", "two_sided", NEW, "default"),
    ("Two-sided folds, prewhitened", "treatment_lag", "two_sided", NEW, "prewhitened"),
    ("Lags of Y and X", "all_lags", "time_series_split", NEW, "default"),
    ("Lags of Y and X, prewhitened", "all_lags", "time_series_split", NEW, "prewhitened"),
    ("Lags of Y and X, two-sided folds", "all_lags", "two_sided", NEW, "default"),
    ("Lags of Y and X, two-sided folds, prewhitened", "all_lags", "two_sided", NEW, "prewhitened"),
]
# The mathematical review's fold layouts of its study ``refute_f3``, and its designs that have
# one lag of every variable among the controls.
REVIEW_DESIGNS = {
    "A_complete_rho80": "errors at 0.8",
    "E_complete_rho95": "errors at 0.95",
    "E2_complete_rho95_x95": "errors and controls at 0.95",
}
REVIEW_LAYOUTS = {
    "forward_gap0": "Forward",
    "forward_second_half": "Forward, first half only trains",
    "two_sided_gap0": "Two-sided",
    "two_sided_gap2": "Two-sided, gap 2",
    "two_sided_gap2_forward_rows": "Two-sided, gap 2, scored where forward folds score",
}

# ---------------------------------------------------------------------------------------------
# Measurement B
# ---------------------------------------------------------------------------------------------
SETS = {"first": "first set", "second": "second set"}
FIRST_SEED_OF_THE_SECOND_SET = 400
THRESHOLDS = (5, 10, 20, 30)
SIGNAL_NAMES = {
    "count_raw": "count",
    "count_centred": "centred count",
    "rows_off_mode": "rows off the mode",
}
ISSUE_DESIGNS = ("one_treated_row", "switch_at_398", "three_treated_rows", "switch_at_71")
ISSUE_DESIGNS += ("switch_at_200",)
DESIGN_NAMES = {
    "one_treated_row": "one treated row",
    "switch_at_398": "last 2 rows",
    "three_treated_rows": "3 single rows",
    "switch_at_71": "switch at row 71",
    "switch_at_200": "switch at row 200",
    "pulses_5": "5 single rows",
    "pulses_10": "10 single rows",
    "pulses_20": "20 single rows",
    "pulses_50": "50 single rows",
    "late_switch_5": "last 5 rows",
    "late_switch_10": "last 10 rows",
    "late_switch_20": "last 20 rows",
    "late_switch_50": "last 50 rows",
    "continuous": "continuous treatment",
    "late_switch_10_ar80": "last 10 rows, errors at 0.8",
    "pulses_10_ar80": "10 single rows, errors at 0.8",
    "switch_at_200_ar80": "switch at row 200, errors at 0.8",
    "continuous_ar80": "continuous treatment, errors at 0.8",
}
PERSISTENT_DESIGNS = tuple(name for name in DESIGN_NAMES if name.endswith("_ar80"))
WHITE_DESIGNS = tuple(name for name in DESIGN_NAMES if not name.endswith("_ar80"))
# Designs whose treated rows are the last rows of the series, with the number of those rows.
NEIGHBOURS = {"switch_at_398": 2, "late_switch_5": 5, "late_switch_10": 10, "late_switch_20": 20}
NEIGHBOURS |= {"late_switch_50": 50}
# Every interval of a fit. "lags" are the lags of the estimator's kernel, "floor" is the larger
# of the standard error with those lags and the one without.
INTERVAL_NAMES = {
    "default": "default",
    "prewhitened": "prewhitened",
    "lag0": "no lags",
    "larger": "floor",
    "hc2_normal": "hc2 normal, lags",
    "hc2_t": "hc2 t, lags",
    "hc3_normal": "hc3 normal, lags",
    "hc3_t": "hc3 t, lags",
    "hc2_lag0_normal": "hc2 normal, no lags",
    "hc2_lag0_t": "hc2 t, no lags",
    "hc3_lag0_normal": "hc3 normal, no lags",
    "hc3_lag0_t": "hc3 t, no lags",
    "hc2_larger_t": "hc2 t, floor",
    "hc3_larger_t": "hc3 t, floor",
    "hc2_larger_prewhitened_t": "hc2 t, floor, prewhitened",
}
# The intervals that the tables of every design show, and those of the threshold tables.
SHOWN = ("default", "prewhitened", "larger", "hc2_t", "hc2_lag0_t", "hc2_larger_t")
SHOWN += ("hc3_larger_t", "hc2_larger_prewhitened_t")
THRESHOLD_INTERVALS = ("default", "hc2_larger_t")


# ---------------------------------------------------------------------------------------------
# Numbers as text
# ---------------------------------------------------------------------------------------------
def rounded(value: float, decimals: int) -> str:
    """A number rounded on its shortest decimal form, a tie going to the even digit.

    A format such as ``f"{0.7475:.3f}"`` rounds the binary value of the number, which lies
    above some ties and below others: it prints 0.748 for 0.7475 and 0.777 for 0.7775.

    Examples
    --------
    >>> rounded(0.7475, 3), rounded(0.7775, 3), rounded(0.5625, 3), rounded(2.0, 1)
    ('0.748', '0.778', '0.562', '2.0')
    """
    quantum = Decimal(1).scaleb(-decimals)
    return str(Decimal(repr(float(value))).quantize(quantum, rounding=ROUND_HALF_EVEN))


def percent(share: float, decimals: int = 1) -> str:
    """A share as a percentage.

    One decimal is exact for a share of 1,000 series and two decimals for a share of 400 fits.
    The stored figures of the review come from 2,000 replications and need two.

    Examples
    --------
    >>> percent(0.941), percent(1.0), percent(0.6415, 2), percent(311 / 400, 2)
    ('94.1', '100.0', '64.15', '77.75')
    >>> percent(float("nan")), percent(0.6485), percent(1.0, 0)
    ('-', '64.8', '100')
    """
    if pd.isna(share):
        return "-"
    scaled = Decimal(repr(float(share))) * 100
    return str(scaled.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_EVEN))


def signed(value: float, decimals: int) -> str:
    """A number with its sign, and a zero without one.

    Examples
    --------
    >>> signed(0.0041, 3), signed(-0.0004, 3), signed(-0.2, 2)
    ('+0.004', '0.000', '-0.20')
    """
    rounding = round(value, decimals)
    return f"{0.0:.{decimals}f}" if rounding == 0 else f"{rounding:+.{decimals}f}"


def p_text(p: float) -> str:
    """A p-value with three decimals.

    Examples
    --------
    >>> p_text(0.125), p_text(0.00004), p_text(1.0)
    ('0.125', '<0.001', '1.000')
    """
    return "<0.001" if p < 0.0005 else f"{p:.3f}"


def span(values: Any, form: str = ".1f") -> str:
    """The smallest and the largest of some values.

    Examples
    --------
    >>> span([0.25, 0.75, 0.5]), span([0.831, 0.762], ".2f"), span([-1.0, 2.5], "+.1f")
    ('0.2 to 0.8', '0.76 to 0.83', '-1.0 to +2.5')
    """
    numbers = [float(value) for value in values]
    return f"{min(numbers):{form}} to {max(numbers):{form}}"


def signed_span(values: Any, decimals: int) -> str:
    """The smallest and the largest of some values, each with its sign.

    Examples
    --------
    >>> signed_span([0.021, -0.003], 2), signed_span([-2.3, 1.6, 0.4], 1)
    ('0.00 to +0.02', '-2.3 to +1.6')
    """
    numbers = [float(value) for value in values]
    return f"{signed(min(numbers), decimals)} to {signed(max(numbers), decimals)}"


def share_span(shares: Any, decimals: int = 1) -> str:
    """The smallest and the largest of some shares, as percentages.

    Examples
    --------
    >>> share_span([0.925, 0.885, 0.9])
    '88.5% to 92.5%'
    """
    numbers = [float(share) for share in shares]
    return f"{percent(min(numbers), decimals)}% to {percent(max(numbers), decimals)}%"


def markdown(header: list[str], rows: list[list[str]], words: int = 1) -> str:
    """A GitHub table. The first ``words`` columns hold words and are left-aligned.

    Examples
    --------
    >>> print(markdown(["Arm", "Coverage"], [["a", "95.0"]]))
    | Arm | Coverage |
    |---|---:|
    | a | 95.0 |
    """
    rule = "|---" * words + "|---:" * (len(header) - words) + "|"
    lines = ["| " + " | ".join(header) + " |", rule]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def bullets(items: list[str]) -> str:
    """A Markdown list, each item filled to the width of the README.

    Examples
    --------
    >>> print(bullets(["**One.** A fact.", "**Two.** Another."]))
    - **One.** A fact.
    - **Two.** Another.
    """
    wrapper = textwrap.TextWrapper(width=98, initial_indent="- ", subsequent_indent="  ")
    wrapper.break_on_hyphens = wrapper.break_long_words = False
    return "\n".join(wrapper.fill(item) for item in items)


def heading(name: str) -> str:
    """A name as the head of a column: a word gets a capital, ``hc2`` and ``hc3`` keep theirs.

    Examples
    --------
    >>> heading("no lags"), heading("hc2 t, floor"), heading("rows off the mode")
    ('No lags', 'hc2 t, floor', 'Rows off the mode')
    """
    return name if name.startswith("hc") else name[0].upper() + name[1:]


def monte_carlo_error(share: float, fits: int) -> str:
    """The Monte Carlo error of a share of ``fits`` fits, in points with one decimal.

    Examples
    --------
    >>> monte_carlo_error(0.95, 1000), monte_carlo_error(0.9, 400), monte_carlo_error(0.5, 400)
    ('0.7', '1.5', '2.5')
    """
    return f"{100 * np.sqrt(share * (1 - share) / fits):.1f}"


# ---------------------------------------------------------------------------------------------
# Measurement A: every arm, from its fits
# ---------------------------------------------------------------------------------------------
def arm_summary(draws: pd.DataFrame) -> pd.DataFrame:
    """One row for each cell and arm of measurement A, computed from its fits.

    ``bias`` is the mean error, ``sd`` the standard deviation of the estimates, ``se_over_sd``
    the mean default standard error over ``sd``, and a coverage is the share of fits whose
    interval holds the truth.

    Examples
    --------
    >>> draws = pd.DataFrame({"cell": "c", "n": 9, "controls": "current", "folds": "two_sided",
    ...     "learner": "l", "replicate": [0, 1], "theta": [2.5, 5.0], "se": [1.0, 1.0],
    ...     "se_prewhitened": [1.0, 2.0], "n_scored": 9, "score_acf1": [0.2, 0.4]})
    >>> row = arm_summary(draws).iloc[0]
    >>> float(row["bias"]), float(row["coverage"]), float(row["coverage_prewhitened"])
    (1.75, 0.5, 1.0)
    >>> round(float(row["sd"]), 4), round(float(row["se_over_sd"]), 4), int(row["n_scored"])
    (1.7678, 0.5657, 9)
    """
    error = draws["theta"] - TRUTH
    frame = draws.assign(
        error=error,
        covered=error.abs() <= Z * draws["se"],
        covered_prewhitened=error.abs() <= Z * draws["se_prewhitened"],
    )
    summary = (
        frame.groupby(ARM, sort=False)
        .agg(
            series=("theta", "size"),
            n_scored=("n_scored", "median"),
            bias=("error", "mean"),
            sd=("theta", "std"),
            mean_se=("se", "mean"),
            coverage=("covered", "mean"),
            coverage_prewhitened=("covered_prewhitened", "mean"),
            score_acf1=("score_acf1", "mean"),
        )
        .reset_index()
    )
    summary["se_over_sd"] = summary["mean_se"] / summary["sd"]
    summary["bias_mcse"] = summary["sd"] / np.sqrt(summary["series"])
    return summary


def interval_table(summary: pd.DataFrame, learner: str) -> str:
    """Coverage of both intervals for one learner: a row for each cell and arm.

    Examples
    --------
    >>> summary = pd.DataFrame({"cell": ["ar95"], "n": 500, "controls": "current",
    ...     "folds": "time_series_split", "learner": "ridge_1_1_4", "bias": 0.004, "sd": 0.2,
    ...     "se_over_sd": 0.5, "coverage": 0.652, "coverage_prewhitened": 0.85,
    ...     "score_acf1": 0.887})
    >>> print(interval_table(summary, "ridge_1_1_4").splitlines()[-1])
    | errors at 0.95 | 500 | current | forward | +0.004 | 0.200 | 0.50 | 65.2 | 85.0 | +0.89 |
    """
    header = ["Data", "Rows", "Controls", "Folds", "Bias", "Spread", "SE / spread"]
    header += ["Default, %", "Prewhitened, %", "Score autocorrelation"]
    rows = []
    chosen = summary[(summary["learner"] == learner) & summary["folds"].isin(FOLD_NAMES)]
    for _, row in chosen.iterrows():
        cells = [CELL_NAMES[row["cell"]], str(row["n"]), CONTROL_NAMES[row["controls"]]]
        cells += [FOLD_NAMES[row["folds"]], signed(row["bias"], 3), f"{row['sd']:.3f}"]
        cells += [f"{row['se_over_sd']:.2f}", percent(row["coverage"])]
        cells.append(percent(row["coverage_prewhitened"]))
        rows.append([*cells, signed(row["score_acf1"], 2)])
    return markdown(header, rows, words=4)


def default_table(summary: pd.DataFrame) -> str:
    """What a reader who keeps every default gets: the forest of 1.1.4 beside the new learner.

    Both rows of a cell have the default controls (one lag of the treatment) and forward folds.

    Examples
    --------
    >>> summary = pd.DataFrame({"cell": "ar95", "n": 500, "controls": "treatment_lag",
    ...     "folds": "time_series_split", "learner": ["forest_1_1_4", "ridge_boosting"],
    ...     "bias": [0.1, 0.0], "sd": 0.2, "coverage": [0.5, 0.6], "coverage_prewhitened": 0.8})
    >>> print(default_table(summary).splitlines()[-1])
    | errors at 0.95 | 500 | +0.100 | 50.0 | 80.0 | 0.000 | 60.0 | 80.0 |
    """
    header = ["Data", "Rows", "Bias, 1.1.4", "Default, %", "Prewhitened, %"]
    header += ["Bias, 1.2.0", "Default, %", "Prewhitened, %"]
    arm = (summary["controls"] == DEFAULT_ARM[0]) & (summary["folds"] == DEFAULT_ARM[1])
    rows = []
    for (cell, n), group in summary[arm].groupby(["cell", "n"], sort=False):
        of = group.set_index("learner")
        cells = [CELL_NAMES[str(cell)], str(n)]
        for learner in (FOREST, NEW):
            cells += [signed(of.loc[learner, "bias"], 3), percent(of.loc[learner, "coverage"])]
            cells.append(percent(of.loc[learner, "coverage_prewhitened"]))
        rows.append(cells)
    return markdown(header, rows)


def digest_table(summary: pd.DataFrame, learner: str) -> str:
    """Coverage of both intervals in four arms of one learner: a row for each cell.

    The arms are the default one (one lag of the treatment, forward folds), the same with
    two-sided folds, and both fold layouts with one lag of the outcome, the treatment and the
    controls. Each arm shows the default interval and the prewhitened one.

    Examples
    --------
    >>> arms = [("treatment_lag", "time_series_split"), ("treatment_lag", "two_sided"),
    ...         ("all_lags", "time_series_split"), ("all_lags", "two_sided")]
    >>> summary = pd.DataFrame({"cell": "ar95", "n": 500, "learner": "ridge_boosting",
    ...     "controls": [a for a, _ in arms], "folds": [b for _, b in arms],
    ...     "coverage": [0.61, 0.62, 0.89, 0.94], "coverage_prewhitened": [0.84, 0.85, 0.9, 0.95]})
    >>> print(digest_table(summary, "ridge_boosting").splitlines()[-1])
    | errors at 0.95 | 500 | 61.0 | 84.0 | 62.0 | 85.0 | 89.0 | 90.0 | 94.0 | 95.0 |
    """
    arms = [
        (*DEFAULT_ARM, "Default arm"),
        ("treatment_lag", "two_sided", "Two-sided folds"),
        ("all_lags", "time_series_split", "Lags of Y and X"),
        ("all_lags", "two_sided", "Lags of Y and X, two-sided"),
    ]
    header = ["Data", "Rows"]
    for _, _, name in arms:
        header += [f"{name}: default, %", "prewhitened, %"]
    rows = []
    of_learner = summary[summary["learner"] == learner]
    for (cell, n), group in of_learner.groupby(["cell", "n"], sort=False):
        of = group.set_index(["controls", "folds"])
        cells = [CELL_NAMES[str(cell)], str(n)]
        for controls, folds, _ in arms:
            cells.append(percent(of.loc[(controls, folds), "coverage"]))
            cells.append(percent(of.loc[(controls, folds), "coverage_prewhitened"]))
        rows.append(cells)
    return markdown(header, rows)


def reference_table(references: pd.DataFrame, summary: pd.DataFrame) -> str:
    """The rows that repeat a design of the mathematical review, beside its stored coverage.

    The coverage here is that of the ridge of 1.1.4 in ``summary``. The last column is the
    difference over its Monte Carlo error, which combines the error of both studies.

    Examples
    --------
    >>> references = pd.DataFrame({"cell": ["ar95"], "n": 500, "controls": "current",
    ...     "folds": "time_series_split", "interval": "default", "stored": 0.6415,
    ...     "stored_replications": 2000})
    >>> summary = pd.DataFrame({"cell": ["ar95"], "n": 500, "controls": "current",
    ...     "folds": "time_series_split", "learner": "ridge_1_1_4", "series": 1000,
    ...     "coverage": 0.652, "coverage_prewhitened": 0.85})
    >>> print(reference_table(references, summary).splitlines()[-1])
    | errors at 0.95 | 500 | current | forward | default | 65.20 | 64.15 | +0.6 |
    """
    header = ["Data", "Rows", "Controls", "Folds", "Interval", "Here, %", "Review, %"]
    header.append("Difference in Monte Carlo errors")
    folds = FOLD_NAMES | {"two_sided_gap0": "two-sided, no gap"}
    of = summary[summary["learner"] == RIDGE].set_index(["cell", "n", "controls", "folds"])
    rows = []
    for _, row in references.iterrows():
        arm = of.loc[(row["cell"], row["n"], row["controls"], row["folds"])]
        here = arm["coverage" if row["interval"] == "default" else "coverage_prewhitened"]
        stored = row["stored"]
        variance = here * (1 - here) / arm["series"]
        variance += stored * (1 - stored) / row["stored_replications"]
        cells = [CELL_NAMES[row["cell"]], str(row["n"]), CONTROL_NAMES[row["controls"]]]
        cells += [folds[row["folds"]], row["interval"], percent(here, 2), percent(stored, 2)]
        rows.append([*cells, signed((here - stored) / np.sqrt(variance), 1)])
    return markdown(header, rows, words=5)


def scored_rows_table(summary: pd.DataFrame) -> str:
    """How many rows each fold layout scores, for each length of series.

    Forward folds never score the first block of rows. Two-sided folds score every row that
    has its lags.

    Examples
    --------
    >>> summary = pd.DataFrame({"cell": "c", "n": 500, "learner": "ridge_boosting",
    ...     "controls": ["current", "current", "treatment_lag"],
    ...     "folds": ["time_series_split", "two_sided", "two_sided"], "n_scored": [415, 500, 499]})
    >>> print(scored_rows_table(summary).splitlines()[-1])
    | 500 | 415 | 85 | 500 | 499 |
    """
    header = ["Rows", "Forward folds score", "and never score the first"]
    header += ["Two-sided folds score", "with one lag among the controls"]
    of = summary[summary["learner"] == NEW].drop_duplicates(["n", "controls", "folds"])
    of = of.set_index(["n", "controls", "folds"])["n_scored"]
    rows = []
    for n in sorted({int(n) for n, _, _ in of.index}):
        forward = int(of.loc[(n, "current", "time_series_split")])
        cells = [str(n), str(forward), str(n - forward)]
        cells.append(str(int(of.loc[(n, "current", "two_sided")])))
        rows.append([*cells, str(int(of.loc[(n, "treatment_lag", "two_sided")]))])
    return markdown(header, rows, words=0)


def review_folds_table(review: pd.DataFrame) -> str:
    """Coverage of five fold layouts in the mathematical review's study ``refute_f3``.

    The figures are those of the review's stored summary: the ridge of 1.1.4 with one lag of
    every variable among the controls, the default interval, 1,000 replications a row.

    Examples
    --------
    >>> review = pd.DataFrame({"study": "refute_f3", "design": "E_complete_rho95", "n": 200,
    ...     "variant": list(REVIEW_LAYOUTS), "coverage_nw": [0.796, 0.898, 0.921, 0.922, 0.909]})
    >>> print(review_folds_table(review).splitlines()[-1])
    | errors at 0.95 | 200 | 79.6 | 89.8 | 92.1 | 92.2 | 90.9 |
    """
    chosen = review[(review["study"] == "refute_f3") & review["design"].isin(REVIEW_DESIGNS)]
    of = chosen.set_index(["design", "n", "variant"])["coverage_nw"]
    rows = []
    for design, name in REVIEW_DESIGNS.items():
        for n in sorted({int(n) for d, n, _ in of.index if d == design}):
            cells = [name, str(n)]
            rows.append(cells + [percent(of.loc[(design, n, key)]) for key in REVIEW_LAYOUTS])
    return markdown(["Data", "Rows", *(f"{name}, %" for name in REVIEW_LAYOUTS.values())], rows)


def review_differences(review: pd.DataFrame, first: str, second: str) -> str:
    """Coverage of one layout of the review less that of another, as a range over its rows.

    In points. The rows are those of :func:`review_folds_table`.

    Examples
    --------
    >>> review = pd.DataFrame({"study": "refute_f3", "design": "E_complete_rho95",
    ...     "n": [200, 200, 500, 500], "variant": ["forward_gap0", "two_sided_gap0"] * 2,
    ...     "coverage_nw": [0.796, 0.921, 0.897, 0.947]})
    >>> review_differences(review, "forward_gap0", "two_sided_gap0")
    '-12.5 to -5.0'
    """
    chosen = review[(review["study"] == "refute_f3") & review["design"].isin(REVIEW_DESIGNS)]
    of = chosen.pivot(index=["design", "n"], columns="variant", values="coverage_nw")
    return signed_span(100 * (of[first] - of[second]), 1)


# ---------------------------------------------------------------------------------------------
# Measurement A: one interval against another, on the same series
# ---------------------------------------------------------------------------------------------
def by_arm(draws: pd.DataFrame) -> dict[tuple[Any, ...], pd.DataFrame]:
    """The fits of each arm of each cell, in the order of their series.

    Examples
    --------
    >>> draws = pd.DataFrame({"cell": "c", "n": 9, "controls": "current", "folds": "two_sided",
    ...     "learner": "l", "replicate": [1, 0], "theta": [2.5, 5.0]})
    >>> by_arm(draws)[("c", 9, "current", "two_sided", "l")]["theta"].tolist()
    [5.0, 2.5]
    """
    arms = {}
    for key, group in draws.groupby(ARM, sort=False):
        if group["replicate"].duplicated().any():
            raise ValueError(f"expected one fit a series for {key}")
        arms[key] = group.sort_values("replicate")
    return arms


def covered(
    arms: dict[tuple[Any, ...], pd.DataFrame], arm: tuple[Any, ...], interval: str = "default"
) -> np.ndarray:
    """Whether an interval of one arm covers the truth, series by series of its cell.

    Examples
    --------
    >>> draws = pd.DataFrame({"cell": "c", "n": 9, "controls": "current", "folds": "two_sided",
    ...     "learner": "l", "replicate": [1, 0], "theta": [2.5, 5.0], "se": [1.0, 1.0],
    ...     "se_prewhitened": [1.0, 2.0]})
    >>> arm = ("c", 9, "current", "two_sided", "l")
    >>> covered(by_arm(draws), arm).tolist(), covered(by_arm(draws), arm, "prewhitened").tolist()
    ([False, True], [True, True])
    """
    fits = arms[arm]
    se = fits[{"default": "se", "prewhitened": "se_prewhitened"}[interval]].to_numpy()
    return np.abs(fits["theta"].to_numpy() - TRUTH) <= Z * se


def gain(first: np.ndarray, second: np.ndarray) -> tuple[float, float]:
    """Points by which the first interval covers more often than the second, with the error.

    Both arrays say whether an interval covered, for the same series in the same order. The
    Monte Carlo error is that of the mean of the differences, series by series. It is smaller
    than the error of two independent shares when the series that one interval covers tend to
    be the series that the other covers, and larger when they tend not to be.

    Examples
    --------
    >>> gain(np.array([True, True, False, False]), np.array([True, False, False, False]))
    (25.0, 25.0)
    """
    if first.shape != second.shape:
        raise ValueError(f"expected the same series twice, got {first.shape} and {second.shape}")
    difference = first.astype(float) - second.astype(float)
    error = float(np.std(difference, ddof=1) / np.sqrt(len(difference)))
    return float(100 * difference.mean()), 100 * error


def sign_test(first: np.ndarray, second: np.ndarray) -> tuple[int, int, float]:
    """Series that only the first interval covers, that only the second covers, and a p-value.

    The p-value is that of the exact two-sided sign test: under no difference each series
    that one interval covers and the other does not is as likely to favour either.

    Examples
    --------
    >>> yes, no = np.array([True] * 4 + [False]), np.array([False] * 4 + [True])
    >>> sign_test(yes, no)
    (4, 1, 0.375)
    >>> sign_test(np.array([True] * 4), np.array([False] * 4)), sign_test(yes, yes)
    ((4, 0, 0.125), (0, 0, 1.0))
    """
    if first.shape != second.shape:
        raise ValueError(f"expected the same series twice, got {first.shape} and {second.shape}")
    gained, lost = int(np.sum(first & ~second)), int(np.sum(~first & second))
    p = 1.0 if gained + lost == 0 else float(binomtest(gained, gained + lost).pvalue)
    return gained, lost, p


def pooled(pairs: list[tuple[np.ndarray, np.ndarray]]) -> tuple[float, float]:
    """The mean over some cells of the gain of the first interval, in points, with its error.

    The cells have series of their own, so the errors of their gains combine as those of
    independent numbers.

    Examples
    --------
    >>> half, none = np.arange(100) < 50, np.zeros(100, dtype=bool)
    >>> points, error = pooled([(half, none), (none, none)])
    >>> points, round(error, 4)
    (25.0, 2.5126)
    """
    measured = [gain(first, second) for first, second in pairs]
    error = float(np.sqrt(sum(error**2 for _, error in measured)) / len(measured))
    return float(np.mean([points for points, _ in measured])), error


def comparison_table(
    arms: dict[tuple[Any, ...], pd.DataFrame],
    comparisons: list[tuple[str, tuple[str, str, str, str], tuple[str, str, str, str]]],
    cells: list[tuple[str, int]],
) -> str:
    """Each comparison of two intervals over some cells, on the same series: a row for each.

    A comparison is a name and two intervals, each as (controls, folds, learner, interval).
    The row gives the coverage of the first interval, its gain over the second in each cell as
    a range, the mean gain over the cells with its Monte Carlo error, in how many cells the
    exact sign test has a p-value below 0.05, and the range of those p-values.

    Examples
    --------
    >>> draws = pd.DataFrame({"cell": "c", "n": 9, "controls": "current", "folds": "two_sided",
    ...     "learner": "l", "replicate": range(8), "theta": 2.0, "se": [0.0] * 8,
    ...     "se_prewhitened": [1.0] * 6 + [0.0] * 2})
    >>> draws.loc[:5, "theta"] = 2.5
    >>> first, second = ("current", "two_sided", "l", "prewhitened"), ("current", "two_sided", "l", "default")
    >>> print(comparison_table(by_arm(draws), [("Wider", first, second)], [("c", 9)]).splitlines()[-1])
    | Wider | 100.0 to 100.0 | +75.0 to +75.0 | +75.00 | 16.37 | 1 of 1 | 0.031 to 0.031 |
    """
    header = ["Compared", "Coverage, %", "Gain in a cell, points", "Mean gain, points"]
    header += ["Its Monte Carlo error", "Cells with p < 0.05", "p of a cell"]
    rows = []
    for name, first, second in comparisons:
        pairs = [
            (
                covered(arms, (*cell, *first[:3]), first[3]),
                covered(arms, (*cell, *second[:3]), second[3]),
            )
            for cell in cells
        ]
        coverage = [float(one.mean()) for one, _ in pairs]
        gains = [gain(one, other)[0] for one, other in pairs]
        mean, error = pooled(pairs)
        ps = [sign_test(one, other)[2] for one, other in pairs]
        row = [name, f"{percent(min(coverage))} to {percent(max(coverage))}"]
        row += [f"{signed(min(gains), 1)} to {signed(max(gains), 1)}", signed(mean, 2)]
        row += [f"{error:.2f}", f"{sum(p < 0.05 for p in ps)} of {len(ps)}"]
        rows.append([*row, f"{p_text(min(ps))} to {p_text(max(ps))}"])
    return markdown(header, rows)


def candidate_table(arms: dict[tuple[Any, ...], pd.DataFrame]) -> str:
    """Every candidate of measurement A against the default arm, in the cells at 0.95.

    Examples
    --------
    >>> table = candidate_table(by_arm(archive()["interval"]))
    >>> [line.split(" | ")[0] for line in table.splitlines()[2:4]]
    ['| Prewhitened interval', '| Two-sided folds']
    """
    comparisons = [(name, tuple(spec), BASELINE) for name, *spec in CANDIDATES]
    return comparison_table(arms, comparisons, PERSISTENT)  # type: ignore[arg-type]


def learner_table(arms: dict[tuple[Any, ...], pd.DataFrame]) -> str:
    """The default learner of 1.2.0 against the two learners of 1.1.4, arm by arm.

    Examples
    --------
    >>> table = learner_table(by_arm(archive()["interval"]))
    >>> len(table.splitlines()) - 2
    4
    """
    lags = ("all_lags", "two_sided")
    rows = [
        ("Default arm, default interval: against the forest", (*DEFAULT_ARM, NEW, "default"))
        + ((*DEFAULT_ARM, FOREST, "default"),),
        ("Default arm, prewhitened: against the forest", (*DEFAULT_ARM, NEW, "prewhitened"))
        + ((*DEFAULT_ARM, FOREST, "prewhitened"),),
        ("Default arm, default interval: against the ridge", (*DEFAULT_ARM, NEW, "default"))
        + ((*DEFAULT_ARM, RIDGE, "default"),),
        ("Lags of Y and X, two-sided folds: against the ridge", (*lags, NEW, "default"))
        + ((*lags, RIDGE, "default"),),
    ]
    return comparison_table(arms, rows, EVERY_CELL)


def interval_findings(summary: pd.DataFrame) -> str:
    """What the arms of measurement A show for the default learner of 1.2.0, as a list.

    Examples
    --------
    >>> print(interval_findings(arm_summary(archive()["interval"])).splitlines()[0])
    - **White errors.** The default interval covers 91.3% to 92.7% in the 6 arms.
    """
    of = summary.set_index(ARM)
    lags = ("all_lags", "two_sided")

    def figures(cells: list[tuple[str, int]], arm: tuple[str, str], learner: str) -> pd.DataFrame:
        return pd.DataFrame([of.loc[(*cell, *arm, learner)] for cell in cells])

    def biases(rows: pd.DataFrame) -> str:
        return f"{signed(rows['bias'].min(), 3)} and {signed(rows['bias'].max(), 3)}"

    white = of.xs(("white", 500, NEW), level=("cell", "n", "learner"))
    default = figures(PERSISTENT, DEFAULT_ARM, NEW)
    best = figures(PERSISTENT, lags, NEW)
    current = figures(PERSISTENT, ("current", "time_series_split"), NEW)
    old_forest = figures(PERSISTENT, DEFAULT_ARM, FOREST)
    everywhere = figures(EVERY_CELL, lags, NEW)
    ridge_everywhere = figures(EVERY_CELL, lags, RIDGE)
    at_80 = [of.loc[("ar80", 500, *arm, NEW), "coverage"] for arm in (DEFAULT_ARM, lags)]
    shrink = default["sd"].to_numpy() / best["sd"].to_numpy()
    return bullets(
        [
            f"**White errors.** The default interval covers {share_span(white['coverage'])} in "
            f"the {len(white)} arms.",
            "**Errors at 0.95, every default kept.** The default interval covers "
            f"{share_span(default['coverage'])} in the {len(default)} cells, and the "
            f"prewhitened one {share_span(default['coverage_prewhitened'])}.",
            "**Errors at 0.95, one lag of the outcome and of the controls, two-sided folds.** "
            f"The default interval covers {share_span(best['coverage'])}, and the spread of "
            f"the estimates is {span(shrink)} times smaller than in the default arm.",
            f"**Errors at 0.8.** The default arm covers {percent(at_80[0])}%, and one lag of the "
            f"outcome and of the controls with two-sided folds {percent(at_80[1])}%.",
            "**The scores.** Their mean first-order autocorrelation with errors at 0.95 is "
            f"{signed_span(current['score_acf1'], 2)} with the current controls and forward "
            f"folds, {signed_span(default['score_acf1'], 2)} in the default arm, and "
            f"{signed_span(best['score_acf1'], 2)} with one lag of the outcome and of the "
            "controls and two-sided folds.",
            "**Bias.** In the default arm with errors at 0.95 the bias of the forest of 1.1.4 "
            f"lies between {biases(old_forest)}, and that of the default learner of 1.2.0 "
            f"between {biases(default)}. With one lag of the outcome and of the controls and "
            f"two-sided folds, in all {len(everywhere)} cells, the bias of the default learner "
            f"of 1.2.0 lies between {biases(everywhere)}, with a Monte Carlo error of "
            f"{span(everywhere['bias_mcse'], '.3f')}, and the ridge's between "
            f"{biases(ridge_everywhere)}.",
        ]
    )


# ---------------------------------------------------------------------------------------------
# Measurement B: every interval of every fit, and every design
# ---------------------------------------------------------------------------------------------
def halfwidths(draws: pd.DataFrame) -> pd.DataFrame:
    """Half-width of every interval of every fit of measurement B, a column for each interval.

    A t critical value has the degrees of freedom that the fit stores for its adjustment. A
    "floor" is the wider of the interval with the kernel's lags and the one without. A fit
    without an interval has an infinite half-width.

    Examples
    --------
    >>> draws = pd.DataFrame({"se": [1.0], "se_lag0": [1.5], "se_hc2": [2.0], "dof_hc2": [1.0],
    ...     "se_hc2_lag0": [3.0], "se_hc3": [np.inf], "dof_hc3": [np.nan],
    ...     "se_hc3_lag0": [np.inf], "se_prewhitened": [0.5], "se_hc2_prewhitened": [4.0]})
    >>> half = halfwidths(draws).iloc[0].round(2)
    >>> [float(half[name]) for name in ("default", "lag0", "larger", "hc2_t", "hc2_lag0_t")]
    [1.96, 2.94, 2.94, 25.41, 38.12]
    >>> [float(half[name]) for name in ("prewhitened", "hc2_larger_prewhitened_t", "hc3_t")]
    [0.98, 50.82, inf]
    >>> list(halfwidths(draws).columns) == list(INTERVAL_NAMES)
    True
    """
    width = {
        "default": Z * draws["se"].to_numpy(),
        "prewhitened": Z * draws["se_prewhitened"].to_numpy(),
        "lag0": Z * draws["se_lag0"].to_numpy(),
    }
    width["larger"] = np.maximum(width["default"], width["lag0"])
    quantile = {}
    for label in ("hc2", "hc3"):
        dof = draws[f"dof_{label}"].to_numpy()
        quantile[label] = np.full(len(dof), np.inf)
        known = np.isfinite(dof)
        quantile[label][known] = student_t.ppf(0.975, dof[known])
        with_lags = draws[f"se_{label}"].to_numpy()
        without = draws[f"se_{label}_lag0"].to_numpy()
        width[f"{label}_normal"] = Z * with_lags
        width[f"{label}_t"] = quantile[label] * with_lags
        width[f"{label}_lag0_normal"] = Z * without
        width[f"{label}_lag0_t"] = quantile[label] * without
        width[f"{label}_larger_t"] = np.maximum(width[f"{label}_t"], width[f"{label}_lag0_t"])
    whitened = quantile["hc2"] * draws["se_hc2_prewhitened"].to_numpy()
    width["hc2_larger_prewhitened_t"] = np.maximum(whitened, width["hc2_lag0_t"])
    return pd.DataFrame(width, index=draws.index)[list(INTERVAL_NAMES)]


def design_summary(draws: pd.DataFrame) -> pd.DataFrame:
    """One row for each design, learner and set of seeds of measurement B, from its fits.

    ``coverage_<interval>`` is the share of the fits with that interval whose interval holds
    the truth, ``width_<interval>`` the median half-width, and ``none_<interval>`` the number
    of fits without it. A signal is its median over the fits, and ``warned`` the share of fits
    in which the estimator warned of a poor nuisance fit.

    Examples
    --------
    >>> draws = pd.DataFrame({"design": "d", "learner": "l", "seed": [0, 1], "theta": [2.5, 5.0],
    ...     "se": 1.0, "se_lag0": 2.0, "count_raw": [2.0, 4.0], "count_centred": 3.0,
    ...     "rows_off_mode": 2, "se_hc2": 2.0, "dof_hc2": 1.0, "se_hc2_lag0": 2.0,
    ...     "se_hc3": [1.0, np.inf], "dof_hc3": [1.0, np.nan], "se_hc3_lag0": [1.0, np.inf],
    ...     "se_prewhitened": 1.0, "se_hc2_prewhitened": 1.0, "warned": [True, False]})
    >>> row = design_summary(draws).iloc[0]
    >>> row["set"], float(row["coverage_default"]), float(row["coverage_lag0"])
    ('first', 0.5, 1.0)
    >>> float(row["count_raw"]), float(row["warned"]), int(row["none_hc3_t"])
    (3.0, 0.5, 1)
    >>> float(row["coverage_hc3_t"]), round(float(row["width_hc2_t"]), 2)
    (1.0, 25.41)
    """
    half = halfwidths(draws)
    error = (draws["theta"] - TRUTH).abs()
    late = draws["seed"] >= FIRST_SEED_OF_THE_SECOND_SET
    keyed = draws.assign(set=np.where(late, "second", "first"))
    rows = []
    for (design, learner, seeds), group in keyed.groupby(["design", "learner", "set"], sort=False):
        row: dict[str, Any] = {"design": design, "learner": learner, "set": seeds}
        row |= {"fits": len(group), "sd": float(group["theta"].std())}
        row |= {
            "warned": float(group["warned"].mean()),
            "dof_hc2": float(group["dof_hc2"].median()),
        }
        row |= {signal: float(group[signal].median()) for signal in SIGNAL_NAMES}
        for name in INTERVAL_NAMES:
            width = half.loc[group.index, name]
            there = np.isfinite(width)
            inside = error[group.index][there] <= width[there]
            row[f"coverage_{name}"] = float(inside.mean()) if there.any() else float("nan")
            row[f"width_{name}"] = float(width.median())
            row[f"none_{name}"] = int((~there).sum())
        rows.append(row)
    return pd.DataFrame(rows)


def of_design(summary: pd.DataFrame, learner: str, seeds: str) -> pd.DataFrame:
    """The rows of one learner and set of seeds, by design.

    Examples
    --------
    >>> summary = pd.DataFrame({"design": ["a", "a"], "learner": "l", "set": ["first", "second"],
    ...     "sd": [1.0, 2.0]})
    >>> float(of_design(summary, "l", "second").loc["a", "sd"])
    2.0
    """
    chosen = summary[(summary["learner"] == learner) & (summary["set"] == seeds)]
    return chosen.set_index("design")


def few_rows_table(summary: pd.DataFrame, learner: str, seeds: str) -> str:
    """Measurement B for one learner and set of seeds: a row for each design.

    Examples
    --------
    >>> table = few_rows_table(design_summary(archive()["few_rows"]), "ridge_1_1_4", "first")
    >>> print(table.splitlines()[0])
    | Design | Count | Warned, % | Default | Prewhitened | Floor | hc2 t, lags | hc2 t, no lags | hc2 t, floor | hc3 t, floor | hc2 t, floor, prewhitened |
    >>> print(table.splitlines()[3][:44])
    | last 2 rows | 2.0 | 0 | 29.25 | 27.00 | 57
    """
    header = ["Design", "Count", "Warned, %", *(heading(INTERVAL_NAMES[name]) for name in SHOWN)]
    rows = []
    for design, row in of_design(summary, learner, seeds).iterrows():
        cells = [DESIGN_NAMES[str(design)], f"{row['count_raw']:.1f}", percent(row["warned"], 0)]
        rows.append(cells + [percent(row[f"coverage_{name}"], 2) for name in SHOWN])
    return markdown(header, rows)


def lowest(rows: pd.DataFrame, column: str) -> str:
    """The lowest value of a column of shares, with the name of its design.

    Examples
    --------
    >>> rows = pd.DataFrame({"coverage": [0.9, 0.84]}, index=["continuous", "switch_at_71"])
    >>> lowest(rows, "coverage")
    '84.00 (switch at row 71)'
    """
    design = rows[column].idxmin()
    return f"{percent(rows.loc[design, column], 2)} ({DESIGN_NAMES[str(design)]})"


def reach_table(summary: pd.DataFrame, learner: str) -> str:
    """The criterion of measurement B applied to every interval of one learner.

    For each set of seeds: how many of the designs with white errors reach the criterion, the
    lowest coverage among them, and the lowest among those in which the estimator gives no
    warning. Then the lowest coverage among the designs with persistent errors, second set.

    Examples
    --------
    >>> table = reach_table(design_summary(archive()["few_rows"]), "ridge_1_1_4")
    >>> print(table.splitlines()[2][:60])
    | default | 5 | 5 | 7.50 (one treated row) | 9.75 (one treat
    """
    header = ["Interval", "Reach 90%, first set", "second set", "Lowest, first set, %"]
    header += ["second set, %", "Lowest without a warning, first set, %", "second set, %"]
    header.append("Persistent errors: lowest, second set, %")
    rows = []
    for name, label in INTERVAL_NAMES.items():
        column = f"coverage_{name}"
        white = [of_design(summary, learner, seeds).loc[list(WHITE_DESIGNS)] for seeds in SETS]
        quiet = [rows_of_set[rows_of_set["warned"] < 0.5] for rows_of_set in white]
        cells = [label, *(str(int((part[column] >= CRITERION).sum())) for part in white)]
        cells += [lowest(part, column) for part in white]
        cells += [lowest(part, column) for part in quiet]
        persistent = of_design(summary, learner, "second").loc[list(PERSISTENT_DESIGNS)]
        rows.append([*cells, lowest(persistent, column)])
    return markdown(header, rows)


def order_table(summary: pd.DataFrame) -> str:
    """Spearman's rank correlation of each signal with the coverage of the default interval.

    Across the five designs of the issue in the first set of seeds, and across the designs with
    white errors in each set. It is 1 when a signal orders the designs as the coverage does.

    Examples
    --------
    >>> table = order_table(design_summary(archive()["few_rows"]))
    >>> print(table.splitlines()[2])
    | default learner of 1.2.0 | the 5 designs of the issue, first set | 1.000 | 1.000 | 0.564 |
    """
    header = ["Learner", "Designs", *(heading(name) for name in SIGNAL_NAMES.values())]
    learners = {NEW: "default learner of 1.2.0", RIDGE: "ridge of 1.1.4"}
    white = f"the {len(WHITE_DESIGNS)} designs with white errors"
    issue = f"the {len(ISSUE_DESIGNS)} designs of the issue"
    groups = [
        (f"{issue}, first set", "first", ISSUE_DESIGNS),
        (f"{issue}, second set", "second", ISSUE_DESIGNS),
        (f"{white}, first set", "first", WHITE_DESIGNS),
        (f"{white}, second set", "second", WHITE_DESIGNS),
    ]
    rows = []
    for learner, name in learners.items():
        for label, seeds, designs in groups:
            part = of_design(summary, learner, seeds).loc[list(designs)]
            cells = [name, label]
            for signal in SIGNAL_NAMES:
                rho = spearmanr(part[signal], part["coverage_default"]).statistic
                cells.append(f"{float(rho):.3f}")
            rows.append(cells)
    return markdown(header, rows, words=2)


def layout_table(summary: pd.DataFrame) -> str:
    """Coverage of the default interval with as many treated rows in two layouts.

    Examples
    --------
    >>> table = layout_table(design_summary(archive()["few_rows"]))
    >>> print(table.splitlines()[2])
    | default learner of 1.2.0 | 5 | 87.75 | 84.50 | 56.25 | 59.00 |
    """
    header = ["Learner", "Treated rows", "Single rows: first set, %", "second set, %"]
    header += ["Last rows: first set, %", "second set, %"]
    rows = []
    for learner, name in {NEW: "default learner of 1.2.0", RIDGE: "ridge of 1.1.4"}.items():
        for k in (5, 10, 20, 50):
            cells = [name, str(k)]
            for layout in ("pulses", "late_switch"):
                for seeds in SETS:
                    part = of_design(summary, learner, seeds)
                    cells.append(percent(part.loc[f"{layout}_{k}", "coverage_default"], 2))
            rows.append(cells)
    return markdown(header, rows)


def threshold_rows(draws: pd.DataFrame, learner: str, seeds: str) -> pd.DataFrame:
    """What "no interval below a threshold" leaves, for each signal, threshold and interval.

    A fit keeps its interval when its signal is at least the threshold. A design is below the
    threshold when fewer than half of its fits keep theirs, and split when some keep it and
    some lose it. ``lowest_coverage`` is the lowest coverage among the other designs, over the
    fits that keep their interval. Only the designs with white errors enter.

    Examples
    --------
    >>> draws = pd.DataFrame({"design": ["pulses_5"] * 3 + ["continuous"] * 2, "learner": "l",
    ...     "seed": [0, 1, 2, 0, 1], "theta": [2.0, 9.0, 9.0, 2.0, 2.0], "se": 1.0,
    ...     "se_lag0": 1.0, "se_hc2": 1.0, "se_hc2_lag0": 9.0, "dof_hc2": 5.0, "se_hc3": 1.0,
    ...     "se_hc3_lag0": 1.0, "dof_hc3": 5.0, "se_prewhitened": 1.0, "se_hc2_prewhitened": 1.0,
    ...     "count_raw": [5.0, 5.0, 4.0, 50.0, 50.0], "count_centred": 50.0,
    ...     "rows_off_mode": [9, 4, 4, 50, 50]})
    >>> table = threshold_rows(draws, "l", "first").set_index(["signal", "threshold", "interval"])
    >>> row = table.loc[("count_raw", 5, "default")]
    >>> row["designs_below"], int(row["designs_split"]), float(row["lowest_coverage"])
    ('', 1, 0.5)
    >>> row = table.loc[("rows_off_mode", 5, "default")]
    >>> row["designs_below"], int(row["designs_split"]), row["lowest_design"]
    ('pulses_5', 1, 'continuous')
    >>> float(table.loc[("count_raw", 5, "hc2_larger_t"), "lowest_coverage"])
    1.0
    """
    late = draws["seed"] >= FIRST_SEED_OF_THE_SECOND_SET
    chosen = draws[(draws["learner"] == learner) & (late == (seeds == "second"))]
    chosen = chosen[chosen["design"].isin(WHITE_DESIGNS)]
    half = halfwidths(chosen)
    error = (chosen["theta"] - TRUTH).abs()
    rows = []
    for signal in SIGNAL_NAMES:
        for threshold in THRESHOLDS:
            keeps = chosen[signal] >= threshold
            share = keeps.groupby(chosen["design"], sort=False).mean()
            below = [str(design) for design in share.index[share < 0.5]]
            split = int(((share > 0) & (share < 1)).sum())
            for interval in THRESHOLD_INTERVALS:
                inside = (error <= half[interval])[keeps & np.isfinite(half[interval])]
                coverage = inside.groupby(chosen.loc[inside.index, "design"], sort=False).mean()
                coverage = coverage[~coverage.index.isin(below)]
                row = {"signal": signal, "threshold": threshold, "interval": interval}
                row |= {"designs_below": " ".join(below), "designs_above": len(coverage)}
                row |= {"designs_split": split, "lowest_coverage": float(coverage.min())}
                rows.append(row | {"lowest_design": str(coverage.idxmin())})
    return pd.DataFrame(rows)


def threshold_table(draws: pd.DataFrame, learner: str, seeds: str) -> str:
    """For each signal and threshold: how many designs lose their interval, and what is left.

    Examples
    --------
    >>> table = threshold_table(archive()["few_rows"], "ridge_1_1_4", "first")
    >>> print(table.splitlines()[2])
    | count | 5 | 3 | 0 | 56.75 (last 5 rows) | 86.75 (switch at row 71) |
    """
    header = ["Signal", "Threshold", "Designs below", "Designs split"]
    header += [f"Lowest above, {INTERVAL_NAMES[name]}, %" for name in THRESHOLD_INTERVALS]
    table = threshold_rows(draws, learner, seeds)
    rows = []
    for (signal, threshold), group in table.groupby(["signal", "threshold"], sort=False):
        of = group.set_index("interval")
        first = of.iloc[0]
        cells = [SIGNAL_NAMES[str(signal)], str(threshold)]
        cells += [str(len(first["designs_below"].split())), str(first["designs_split"])]
        for name in THRESHOLD_INTERVALS:
            design = DESIGN_NAMES[of.loc[name, "lowest_design"]]
            cells.append(f"{percent(of.loc[name, 'lowest_coverage'], 2)} ({design})")
        rows.append(cells)
    return markdown(header, rows)


def width_table(summary: pd.DataFrame, learner: str, seeds: str) -> str:
    """Median half-width of four intervals of measurement B, beside the spread of the estimates.

    An interval that covers at its nominal level has a half-width near 1.96 times the spread
    when its degrees of freedom are many.

    Examples
    --------
    >>> table = width_table(design_summary(archive()["few_rows"]), "ridge_1_1_4", "first")
    >>> print(table.splitlines()[2])
    | one treated row | 0.970 | 1.901 | 0.098 | 0.103 | 9.575 | 9.575 | 1.0 |
    """
    shown = ("default", "larger", "hc2_lag0_t", "hc2_larger_t")
    header = ["Design", "Spread", "1.96 x spread"]
    header += [heading(INTERVAL_NAMES[key]) for key in shown]
    header.append("Degrees of freedom, hc2")
    rows = []
    for design, row in of_design(summary, learner, seeds).iterrows():
        cells = [DESIGN_NAMES[str(design)], f"{row['sd']:.3f}", f"{Z * row['sd']:.3f}"]
        cells += [f"{row[f'width_{name}']:.3f}" for name in shown]
        rows.append([*cells, f"{row['dof_hc2']:.1f}"])
    return markdown(header, rows)


def expected_share(k: int, lags: int) -> float:
    """Expected kernel sum over the expected lag-0 sum, for ``k`` neighbours that carry all.

    The scores of ``k`` adjacent rows of equal weight are their errors minus the mean of those
    errors. With white errors of variance 1 the covariance of two such scores is 1 if they are
    the same and 0 otherwise, less ``1 / k``. The kernel sum weights the product of two scores
    ``d`` rows apart by ``1 - d / (lags + 1)``, and by 0 beyond ``lags``.

    Examples
    --------
    >>> [round(expected_share(k, 6), 3) for k in (2, 5, 10, 20, 50)]
    [0.143, 0.286, 0.511, 0.726, 0.884]
    >>> expected_share(7, 0)
    1.0
    """
    rows = np.arange(k)
    distance = np.abs(rows[:, None] - rows[None, :])
    weight = np.clip(1 - distance / (lags + 1), 0, None)
    covariance = np.eye(k) - 1 / k
    return float((weight * covariance).sum() / np.trace(covariance))


def kernel_lags(scored_rows: int) -> int:
    """The number of lags of the default interval: the cube root of the scored rows, cut off.

    Examples
    --------
    >>> kernel_lags(330), kernel_lags(343), kernel_lags(1000)
    (6, 7, 10)
    """
    return int(np.floor(round(scored_rows ** (1 / 3), 9)))


def kernel_share_table(draws: pd.DataFrame) -> str:
    """The kernel's variance estimate over the one without lags, where treated rows are neighbours.

    "Expected" is :func:`expected_share`. "Measured" is the mean squared default standard error
    over the mean squared standard error without lags, in the fits of a design, learner and
    set of seeds.

    Examples
    --------
    >>> print(kernel_share_table(archive()["few_rows"]).splitlines()[2])
    | last 2 rows | 2 | 0.143 | 0.143 | 0.143 | 0.143 | 0.143 |
    """
    header = ["Design", "Treated rows", "Expected", "Default learner: first set", "second set"]
    header += ["Ridge of 1.1.4: first set", "second set"]
    lags = kernel_lags(int(draws["n_scored"].iloc[0]))
    late = draws["seed"] >= FIRST_SEED_OF_THE_SECOND_SET
    rows = []
    for design, k in NEIGHBOURS.items():
        cells = [DESIGN_NAMES[design], str(k), f"{expected_share(k, lags):.3f}"]
        for learner in (NEW, RIDGE):
            for second in (False, True):
                fits = draws[(draws["design"] == design) & (draws["learner"] == learner)]
                fits = fits[late[fits.index] == second]
                share = float((fits["se"] ** 2).mean() / (fits["se_lag0"] ** 2).mean())
                cells.append(f"{share:.3f}")
        rows.append(cells)
    return markdown(header, rows)


# ---------------------------------------------------------------------------------------------
# The archive, the page
# ---------------------------------------------------------------------------------------------
@functools.cache
def archive(folder: Path = HERE) -> dict[str, Any]:
    """The stored files that this page is computed from, read once.

    Examples
    --------
    >>> stored = archive()
    >>> len(stored["interval"]), len(stored["few_rows"]), len(stored["references"])
    (112000, 28800, 18)
    """
    return {
        "interval": pd.read_csv(folder / "interval_draws.csv.gz"),
        "references": pd.read_csv(folder / "interval_references.csv"),
        "few_rows": pd.read_csv(folder / "few_rows_draws.csv.gz"),
        "few_rows_record": json.loads((folder / "few_rows_run.json").read_text()),
        "interval_record": json.loads((folder / "interval_run.json").read_text()),
        "review": pd.read_csv(REVIEW),
    }


def all_tables(folder: Path = HERE) -> dict[str, str]:
    """Every table and list of findings of the README by its name, from the files in ``folder``.

    Examples
    --------
    >>> blocks = all_tables()
    >>> len(blocks), "interval_candidates" in blocks, "few_rows_reach_ridge_boosting" in blocks
    (23, True, True)
    """
    stored = archive(folder)
    arms = by_arm(stored["interval"])
    interval = arm_summary(stored["interval"])
    few_rows = design_summary(stored["few_rows"])
    tables = {
        "interval_defaults": default_table(interval),
        "interval_digest": digest_table(interval, NEW),
        "interval_candidates": candidate_table(arms),
        "interval_findings": interval_findings(interval),
        "interval_learners": learner_table(arms),
        "scored_rows": scored_rows_table(interval),
        "review_folds": review_folds_table(stored["review"]),
        "interval_ridge_boosting": interval_table(interval, NEW),
        "interval_ridge_1_1_4": interval_table(interval, RIDGE),
        "interval_references": reference_table(stored["references"], interval),
        "kernel_share": kernel_share_table(stored["few_rows"]),
        "few_rows_order": order_table(few_rows),
        "few_rows_layouts": layout_table(few_rows),
    }
    for learner in (NEW, RIDGE):
        tables[f"few_rows_reach_{learner}"] = reach_table(few_rows, learner)
        for seeds in SETS:
            tables[f"few_rows_{learner}_{seeds}"] = few_rows_table(few_rows, learner, seeds)
        tables[f"thresholds_{learner}"] = threshold_table(stored["few_rows"], learner, "second")
        tables[f"widths_{learner}"] = width_table(few_rows, learner, "second")
    return tables


def names(items: list[str]) -> str:
    """Some names as a phrase.

    Examples
    --------
    >>> names([]), names(["a"]), names(["a", "b"]), names(["a", "b", "c"])
    ('none', '"a"', '"a" and "b"', '"a", "b" and "c"')
    """
    quoted = [f'"{item}"' for item in items]
    if len(quoted) < 2:
        return quoted[0] if quoted else "none"
    return ", ".join(quoted[:-1]) + " and " + quoted[-1]


def reaching(summary: pd.DataFrame, designs: tuple[str, ...]) -> list[str]:
    """The intervals that reach the criterion in each of some designs, in both sets, both learners.

    Examples
    --------
    >>> summary = design_summary(archive()["few_rows"])
    >>> reaching(summary, ("continuous", "pulses_50"))[:3]
    ['default', 'prewhitened', 'no lags']
    """
    found = []
    for name, label in INTERVAL_NAMES.items():
        parts = [of_design(summary, learner, seeds) for learner in (NEW, RIDGE) for seeds in SETS]
        if all((part.loc[list(designs), f"coverage_{name}"] >= CRITERION).all() for part in parts):
            found.append(label)
    return found


def count_excess(summary: pd.DataFrame) -> float:
    """The largest share by which the count of single rows exceeds that of as many last rows.

    Over the numbers of treated rows that come in both layouts, the learners and the sets.

    Examples
    --------
    >>> summary = pd.DataFrame({"design": ["pulses_5", "late_switch_5"], "learner": "l",
    ...     "set": "first", "count_raw": [5.5, 5.0]})
    >>> round(count_excess(summary), 12)
    0.1
    """
    count = summary.set_index(["learner", "set", "design"])["count_raw"]
    excess = [
        count[(learner, seeds, design)] / count[(learner, seeds, "late_switch" + design[6:])] - 1
        for learner, seeds, design in count.index
        if design.startswith("pulses_") and not design.endswith("_ar80")
    ]
    return float(max(excess))


def all_values(folder: Path = HERE) -> dict[str, str]:
    """Every figure that the text of the README states, by its name.

    Examples
    --------
    >>> values = all_values()
    >>> values["fits_a"], values["fits_b"], values["lags"], values["issue_counts"]
    ('112,000', '28,800', '6', '30, 117, 311, 337 and 370')
    """
    stored = archive(folder)
    interval, few_rows = stored["interval"], stored["few_rows"]
    summary = design_summary(few_rows)
    series = int(interval.groupby(ARM).size().iloc[0])
    fits = int(summary["fits"].iloc[0])
    ridge = of_design(summary, RIDGE, "first")
    counts = [round(fits * float(ridge.loc[d, "coverage_default"])) for d in ISSUE_DESIGNS]
    warned = summary.groupby("design", sort=False)["warned"].agg(["min", "max"])
    always = [DESIGN_NAMES[str(d)] for d in warned.index[warned["min"] == 1]]
    never = int((warned["max"] == 0).sum())
    quiet = tuple(str(d) for d in warned.index[warned["max"] == 0] if d in WHITE_DESIGNS)
    hardest = summary[summary["design"] == "late_switch_10_ar80"]
    hardest = hardest[[f"coverage_{name}" for name in INTERVAL_NAMES]]
    record = stored["few_rows_record"]
    review = stored["review"]
    shown = review[(review["study"] == "refute_f3") & review["design"].isin(REVIEW_DESIGNS)]
    shown = shown[shown["variant"].isin(REVIEW_LAYOUTS)]
    review_error = np.sqrt(
        shown["coverage_nw"] * (1 - shown["coverage_nw"]) / shown["replications"]
    )
    early = summary.loc[summary["design"] == "switch_at_71", "count_raw"]
    adjusted = ["se_hc2", "se_hc3", "se_hc2_lag0", "se_hc3_lag0", "se_hc2_prewhitened"]
    values = {
        "fits_a": f"{len(interval):,}",
        "fits_b": f"{len(few_rows):,}",
        "series_a": f"{series:,}",
        "fits_of_a_design": f"{fits:,}",
        "error_a_95": monte_carlo_error(0.95, series),
        "error_a_90": monte_carlo_error(0.90, series),
        "error_a_65": monte_carlo_error(0.65, series),
        "error_b_95": monte_carlo_error(0.95, fits),
        "error_b_90": monte_carlo_error(0.90, fits),
        "error_b_50": monte_carlo_error(0.50, fits),
        "criterion": percent(CRITERION, 0),
        "lags": str(kernel_lags(int(few_rows["n_scored"].iloc[0]))),
        "scored_b": str(int(few_rows["n_scored"].iloc[0])),
        "designs_b": str(few_rows["design"].nunique()),
        "designs_white": str(len(WHITE_DESIGNS)),
        "designs_persistent": str(len(PERSISTENT_DESIGNS)),
        "intervals_b": str(len(INTERVAL_NAMES)),
        "issue_counts": ", ".join(map(str, counts[:-1])) + f" and {counts[-1]}",
        "without_interval": f"{int((~np.isfinite(few_rows[adjusted])).any(axis=1).sum()):,}",
        "warned_fits": f"{int(few_rows['warned'].sum()):,}",
        "warned_designs": names(always),
        "designs_never_warned": str(never),
        "reach_everywhere": names(reaching(summary, WHITE_DESIGNS)),
        "reach_without_warning": names(reaching(summary, quiet)),
        "quiet_designs": str(len(quiet)),
        "reach_persistent": names(reaching(summary, PERSISTENT_DESIGNS)),
        "hardest_highest": percent(float(hardest.to_numpy().max()), 2),
        "count_switch_71": f"{early.min():.0f} to {early.max():.0f}",
        "count_excess": f"{100 * count_excess(summary):.0f}",
        "rows_off_mode_switch_71": " or ".join(
            str(int(rows))
            for rows in sorted(
                set(few_rows.loc[few_rows["design"] == "switch_at_71", "rows_off_mode"])
            )
        ),
        "review_replications": ", ".join(f"{int(n):,}" for n in sorted(set(shown["replications"]))),
        "review_error": f"{100 * float(review_error.max()):.1f}",
        "review_forward": review_differences(review, "forward_gap0", "two_sided_gap0"),
        "review_half": review_differences(review, "forward_second_half", "two_sided_gap0"),
        "review_rows": review_differences(review, "two_sided_gap2_forward_rows", "two_sided_gap2"),
        "minutes_a": f"{stored['interval_record']['wall_seconds'] / 60:.0f}",
        "seconds_b": f"{record['wall_seconds']:.0f}",
        "commit_a": stored["interval_record"]["commit"][:7],
        "commit_b": record["commit"][:7],
    }
    return values


def render(template: str, tables: dict[str, str], values: dict[str, str]) -> str:
    """The README: the template with each ``[TABLE: name]`` and ``[VALUE: name]`` filled in.

    Examples
    --------
    >>> render("[VALUE: n] fits.\\n\\n[TABLE: t]\\n", {"t": "| a |"}, {"n": "5"})
    '5 fits.\\n\\n| a |\\n'
    >>> render("[TABLE: missing]", {}, {})
    Traceback (most recent call last):
        ...
    KeyError: 'the template asks for the table "missing", which tables.py does not compute'
    """

    def fill(kind: str, known: dict[str, str], text: str) -> str:
        def one(match: re.Match[str]) -> str:
            if match.group(1) not in known:
                word = kind.lower()
                raise KeyError(
                    f'the template asks for the {word} "{match.group(1)}", '
                    "which tables.py does not compute"
                )
            return known[match.group(1)]

        return re.sub(rf"\[{kind}: (\w+)\]", one, text)

    return fill("VALUE", values, fill("TABLE", tables, template))


def main(argv: list[str] | None = None) -> None:
    """Print every table and figure under its name, or write the README with ``--write``.

    Examples
    --------
    ``main([])`` prints ``## interval_defaults`` and its table first.
    """
    parser = argparse.ArgumentParser(description=str(__doc__).splitlines()[0])
    parser.add_argument("--write", action="store_true", help="write README.md from the template")
    options = parser.parse_args(argv)
    tables, values = all_tables(), all_values()
    if options.write:
        template = (HERE / "README.template.md").read_text()
        (HERE / "README.md").write_text(render(template, tables, values))
        return
    for name, table in tables.items():
        print(f"## {name}\n\n{table}\n")
    print("## values\n\n" + "\n".join(f"{name}: {value}" for name, value in values.items()))


if __name__ == "__main__":
    main()
