"""The tables and the findings of this folder's README, built from the stored files.

Run::

    venv/bin/python docs/audits/2026-12-27_default_candidates/tables.py

It prints every table of the README and every list of findings under a table. A test looks for
each printed block in the README, so a figure in the README is a figure of the stored files.
"""

from __future__ import annotations

import json
import textwrap
from collections.abc import Iterable
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = Path(__file__).resolve().parent

# The slope of both generators and the critical value of a 95% interval, as in the drivers.
TRUTH = 2.0
Z = float(norm.ppf(0.975))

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
# The cells of measurement A with errors at 0.95, and the arm that keeps every default.
PERSISTENT = [(cell, n) for cell in ("ar95", "ar95_controls95") for n in (200, 500, 1000)]
EVERY_CELL = [("white", 500), ("ar80", 500), *PERSISTENT]
DEFAULT_ARM = ("treatment_lag", "time_series_split")
# Designs of measurement B whose treated rows have untreated neighbours, and those whose
# treated rows are the last rows of the series.
SINGLE_ROWS = ("one_treated_row", "three_treated_rows", "pulses_5", "pulses_10", "pulses_20")
SINGLE_ROWS += ("pulses_50",)
LAST_ROWS = ("switch_at_398", "late_switch_5", "late_switch_10", "late_switch_20")
LAST_ROWS += ("late_switch_50",)
SIGNAL_NAMES = {
    "count_raw": "count",
    "count_centred": "centred count",
    "rows_off_mode": "rows off the mode",
}
DESIGN_NAMES = {
    "one_treated_row": "one treated row",
    "switch_at_398": "switch at row 398 (2 treated rows)",
    "three_treated_rows": "three treated rows",
    "switch_at_71": "switch at row 71 (1 untreated scored row)",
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
}


def percent(share: float, decimals: int = 1) -> str:
    """A share as a percentage.

    One decimal is exact for a share of 1,000 series. The stored figures of the review come from
    2,000 replications and need two.

    Examples
    --------
    >>> percent(0.941), percent(1.0), percent(0.6415, 2), percent(float("nan"))
    ('94.1', '100.0', '64.15', '-')
    """
    return "-" if pd.isna(share) else f"{100 * share:.{decimals}f}"


def proportion(share: float) -> str:
    """A share with three decimals, as the script of issue #81 prints its coverage.

    Examples
    --------
    >>> proportion(311 / 400), proportion(0.075), proportion(float("nan"))
    ('0.777', '0.075', '-')
    """
    return "-" if pd.isna(share) else f"{share:.3f}"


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


def signed(value: float, decimals: int) -> str:
    """A number with its sign, and a zero without one.

    Examples
    --------
    >>> signed(0.0041, 3), signed(-0.0004, 3), signed(-0.2, 2)
    ('+0.004', '0.000', '-0.20')
    """
    rounded = round(value, decimals)
    return f"{0.0:.{decimals}f}" if rounded == 0 else f"{rounded:+.{decimals}f}"


def interval_table(summary: pd.DataFrame, learner: str) -> str:
    """Coverage of both intervals for one learner: a row for each cell and arm.

    Examples
    --------
    >>> summary = pd.DataFrame({"cell": ["ar95"], "n": 500, "controls": "current", "gap": 0,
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
    >>> summary = pd.DataFrame({"cell": "ar95", "n": 500, "controls": "treatment_lag", "gap": 0,
    ...     "folds": "time_series_split", "learner": ["forest_1_1_4", "ridge_boosting"],
    ...     "bias": [0.1, 0.0], "sd": 0.2, "coverage": [0.5, 0.6], "coverage_prewhitened": 0.8})
    >>> print(default_table(summary).splitlines()[-1])
    | errors at 0.95 | 500 | +0.100 | 50.0 | 80.0 | 0.000 | 60.0 | 80.0 |
    """
    header = ["Data", "Rows", "Bias, 1.1.4", "Default, %", "Prewhitened, %"]
    header += ["Bias, 1.2.0", "Default, %", "Prewhitened, %"]
    arm = (summary["controls"] == "treatment_lag") & (summary["folds"] == "time_series_split")
    rows = []
    for (cell, n), group in summary[arm].groupby(["cell", "n"], sort=False):
        of = group.set_index("learner")
        cells = [CELL_NAMES[str(cell)], str(n)]
        for learner in ("forest_1_1_4", "ridge_boosting"):
            cells += [
                signed(of.loc[learner, "bias"], 3),
                percent(of.loc[learner, "coverage"]),
            ]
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
        ("treatment_lag", "time_series_split", "Default arm"),
        ("treatment_lag", "two_sided", "Two-sided folds"),
        ("all_lags", "time_series_split", "All lags"),
        ("all_lags", "two_sided", "All lags, two-sided"),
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


def reference_table(references: pd.DataFrame) -> str:
    """The rows that repeat a design of the mathematical review, beside its stored coverage.

    Examples
    --------
    >>> references = pd.DataFrame({"cell": ["ar95"], "n": 500, "controls": "current",
    ...     "folds": "time_series_split", "interval": "default", "coverage": 0.652,
    ...     "series": 1000, "stored": 0.6415, "stored_replications": 2000, "z": 0.58})
    >>> print(reference_table(references).splitlines()[-1])
    | errors at 0.95 | 500 | current | forward | default | 65.20 | 64.15 | +0.6 |
    """
    header = ["Data", "Rows", "Controls", "Folds", "Interval", "Here, %", "Review, %"]
    header.append("Difference in Monte Carlo errors")
    folds = FOLD_NAMES | {"two_sided_gap0": "two-sided, no gap"}
    rows = []
    for _, row in references.iterrows():
        cells = [CELL_NAMES[row["cell"]], str(row["n"]), CONTROL_NAMES[row["controls"]]]
        cells += [folds[row["folds"]], row["interval"], percent(row["coverage"], 2)]
        rows.append([*cells, percent(row["stored"], 2), signed(row["z"], 1)])
    return markdown(header, rows, words=5)


def few_rows_table(summary: pd.DataFrame, learner: str) -> str:
    """Measurement B for one learner: a row for each design, with the signals and the intervals.

    Examples
    --------
    >>> summary = pd.DataFrame({"design": ["late_switch_5"], "learner": "ridge_boosting",
    ...     "sd": 0.478, "mean_se": 0.198, "coverage": 0.5625, "count_raw": 5.0,
    ...     "count_centred": 5.155, "rows_off_mode": 5.0, "coverage_hc2_normal": 0.595,
    ...     "coverage_hc2_t": 0.7375, "coverage_hc3_normal": 0.65, "coverage_hc3_t": 0.7825})
    >>> print(few_rows_table(summary, "ridge_boosting").splitlines()[-1])
    | last 5 rows | 0.478 | 0.198 | 0.562 | 5.0 | 5.2 | 5 | 0.595 | 0.738 | 0.650 | 0.782 |
    """
    header = ["Design", "Spread", "Mean SE", "Default", "Count", "Centred count"]
    header += ["Rows off the mode", "hc2 normal", "hc2 t", "hc3 normal", "hc3 t"]
    rows = []
    for _, row in summary[summary["learner"] == learner].iterrows():
        cells = [
            DESIGN_NAMES[row["design"]],
            f"{row['sd']:.3f}",
            f"{row['mean_se']:.3f}",
        ]
        cells += [proportion(row["coverage"]), f"{row['count_raw']:.1f}"]
        cells += [f"{row['count_centred']:.1f}", f"{row['rows_off_mode']:.0f}"]
        adjusted = ("hc2_normal", "hc2_t", "hc3_normal", "hc3_t")
        rows.append(cells + [proportion(row[f"coverage_{name}"]) for name in adjusted])
    return markdown(header, rows)


def width_table(summary: pd.DataFrame, learner: str) -> str:
    """Median half-width of each interval of measurement B, beside the spread of the estimates.

    An interval that covers at its nominal level has a half-width near twice the spread.

    Examples
    --------
    >>> summary = pd.DataFrame({"design": ["one_treated_row"], "learner": "ridge_1_1_4",
    ...     "sd": 0.97, "halfwidth": 0.098, "halfwidth_hc2_t": 9.498, "halfwidth_hc3_t": 247.07,
    ...     "dof_hc2": 1.003})
    >>> print(width_table(summary, "ridge_1_1_4").splitlines()[-1])
    | one treated row | 0.970 | 0.10 | 9.50 | 247.07 | 1.0 |
    """
    header = [
        "Design",
        "Spread",
        "Default",
        "hc2 t",
        "hc3 t",
        "Degrees of freedom, hc2",
    ]
    rows = []
    for _, row in summary[summary["learner"] == learner].iterrows():
        cells = [
            DESIGN_NAMES[row["design"]],
            f"{row['sd']:.3f}",
            f"{row['halfwidth']:.2f}",
        ]
        cells += [f"{row['halfwidth_hc2_t']:.2f}", f"{row['halfwidth_hc3_t']:.2f}"]
        rows.append([*cells, f"{row['dof_hc2']:.1f}"])
    return markdown(header, rows)


def threshold_table(thresholds: pd.DataFrame, learner: str) -> str:
    """For each signal and threshold: how many designs lose their interval, and what is left.

    Examples
    --------
    >>> thresholds = pd.DataFrame({"learner": ["ridge_boosting"], "signal": "rows_off_mode",
    ...     "threshold": 30, "designs_below": "a b c", "designs_above": 4,
    ...     "lowest_coverage": 0.8775, "lowest_design": "late_switch_50"})
    >>> print(threshold_table(thresholds, "ridge_boosting").splitlines()[-1])
    | rows off the mode | 30 | 3 | 4 | 0.877 | last 50 rows |
    """
    header = ["Signal", "Threshold", "Designs below", "Designs above"]
    header += ["Lowest coverage above", "In the design"]
    rows = []
    for _, row in thresholds[thresholds["learner"] == learner].iterrows():
        below = len(str(row["designs_below"]).split()) if pd.notna(row["designs_below"]) else 0
        cells = [SIGNAL_NAMES[row["signal"]], str(row["threshold"]), str(below)]
        cells += [str(row["designs_above"]), proportion(row["lowest_coverage"])]
        rows.append([*cells, DESIGN_NAMES[row["lowest_design"]]])
    return markdown(header, rows)


def covered(
    draws: pd.DataFrame,
    cell: str,
    n: int,
    controls: str,
    folds: str,
    learner: str,
    interval: str = "default",
) -> np.ndarray:
    """Whether an interval of one arm covers the truth, series by series of its cell.

    Examples
    --------
    >>> draws = pd.DataFrame({"cell": "c", "n": 9, "controls": "current", "folds": "two_sided",
    ...     "learner": "l", "replicate": [1, 0], "theta": [2.5, 5.0], "se": [1.0, 1.0],
    ...     "se_prewhitened": [1.0, 2.0]})
    >>> covered(draws, "c", 9, "current", "two_sided", "l").tolist()
    [False, True]
    >>> covered(draws, "c", 9, "current", "two_sided", "l", "prewhitened").tolist()
    [True, True]
    """
    chosen = draws[
        (draws["cell"] == cell)
        & (draws["n"] == n)
        & (draws["controls"] == controls)
        & (draws["folds"] == folds)
        & (draws["learner"] == learner)
    ].sort_values("replicate")
    if chosen.empty or chosen["replicate"].duplicated().any():
        raise ValueError(f"expected one fit a series for {(cell, n, controls, folds, learner)}")
    se = chosen["se" if interval == "default" else "se_prewhitened"].to_numpy()
    return np.abs(chosen["theta"].to_numpy() - TRUTH) <= Z * se


def gain(first: np.ndarray, second: np.ndarray) -> tuple[float, float]:
    """Points by which the first interval covers more often than the second, with the error.

    Both arrays say whether an interval covered, for the same series in the same order. The
    Monte Carlo error is that of the mean of the differences. It is smaller than the error of
    two independent shares when the two intervals cover the same series.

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


def span(values: Iterable[float], form: str = ".1f") -> str:
    """The smallest and the largest of some values.

    Examples
    --------
    >>> span([0.25, 0.75, 0.5]), span([0.831, 0.762], ".2f"), span([-1.0, 2.5], "+.1f")
    ('0.2 to 0.8', '0.76 to 0.83', '-1.0 to +2.5')
    """
    numbers = list(values)
    return f"{min(numbers):{form}} to {max(numbers):{form}}"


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


def gains(pairs: list[tuple[np.ndarray, np.ndarray]]) -> str:
    """The differences of some pairs of intervals in words: their range, and how sure they are.

    Examples
    --------
    >>> yes, no = np.ones(100, dtype=bool), np.zeros(100, dtype=bool)
    >>> half = np.arange(100) < 50
    >>> gains([(yes, half), (half, half)])
    '0.0 to +50.0 points (Monte Carlo errors 0.0 to 5.0 points; 1 of 2 exceed two errors)'
    >>> gains([(half, yes), (no, half)])
    '-50.0 to -50.0 points (Monte Carlo errors 5.0 to 5.0 points; 2 of 2 exceed two errors)'
    """
    measured = [gain(first, second) for first, second in pairs]
    sure = sum(abs(points) > 2 * error for points, error in measured)
    points = [round(value, 1) + 0.0 for value, _ in measured]
    low, high = (signed(value, 1) for value in (min(points), max(points)))
    errors = span([error for _, error in measured])
    return (
        f"{low} to {high} points (Monte Carlo errors {errors} points; "
        f"{sure} of {len(measured)} exceed two errors)"
    )


def interval_findings(summary: pd.DataFrame, draws: pd.DataFrame) -> str:
    """What measurement A shows for the default learner of 1.2.0, as a list of figures.

    A difference between two intervals is taken on the same series, and its Monte Carlo error
    is that of a paired difference (:func:`gain`).

    Examples
    --------
    >>> summary = pd.read_csv(HERE / "interval_summary.csv")
    >>> draws = pd.read_csv(HERE / "interval_draws.csv.gz")
    >>> print(interval_findings(summary, draws).splitlines()[0])
    - **White errors.** The default interval covers 91.3% to 92.7% in the six arms.
    """
    new, ridge, forest = "ridge_boosting", "ridge_1_1_4", "forest_1_1_4"
    of = summary.set_index(["cell", "n", "controls", "folds", "learner"])
    lags_two_sided = ("all_lags", "two_sided")

    def cover(cell: str, n: int, arm: tuple[str, str], learner: str, interval: str) -> np.ndarray:
        return covered(draws, cell, n, *arm, learner, interval)

    def against_default(arm: tuple[str, str], learner: str, interval: str) -> str:
        return gains(
            [
                (cover(*cell, arm, learner, interval), cover(*cell, DEFAULT_ARM, new, "default"))
                for cell in PERSISTENT
            ]
        )

    def figures(cells: list[tuple[str, int]], arm: tuple[str, str], learner: str) -> pd.DataFrame:
        return pd.DataFrame([of.loc[(*cell, *arm, learner)] for cell in cells])

    white = of.xs(("white", 500, new), level=("cell", "n", "learner"))
    default = figures(PERSISTENT, DEFAULT_ARM, new)
    best = figures(PERSISTENT, lags_two_sided, new)
    current = figures(PERSISTENT, ("current", "time_series_split"), new)
    old_forest = figures(PERSISTENT, DEFAULT_ARM, forest)
    new_everywhere = figures(EVERY_CELL, lags_two_sided, new)
    ridge_everywhere = figures(EVERY_CELL, lags_two_sided, ridge)
    at_80 = [of.loc[("ar80", 500, *arm, new), "coverage"] for arm in (DEFAULT_ARM, lags_two_sided)]
    shrink = default["sd"].to_numpy() / best["sd"].to_numpy()

    def biases(rows: pd.DataFrame) -> str:
        return f"{signed(rows['bias'].min(), 3)} and {signed(rows['bias'].max(), 3)}"

    return bullets(
        [
            "**White errors.** The default interval covers "
            f"{percent(white['coverage'].min())}% to {percent(white['coverage'].max())}% in the "
            "six arms.",
            "**Errors at 0.95, every default kept.** The default interval covers "
            f"{percent(default['coverage'].min())}% to {percent(default['coverage'].max())}% in "
            "the six cells. Each candidate below is compared with this arm on the same series.",
            "**The prewhitened interval, nothing else changed.** The coverage changes by "
            f"{against_default(DEFAULT_ARM, new, 'prewhitened')}.",
            "**Two-sided folds, nothing else changed.** The coverage changes by "
            f"{against_default(('treatment_lag', 'two_sided'), new, 'default')}.",
            "**One lag of the outcome and of the controls, forward folds.** The coverage changes "
            f"by {against_default(('all_lags', 'time_series_split'), new, 'default')}.",
            "**One lag of the outcome and of the controls, two-sided folds.** The coverage "
            f"changes by {against_default(lags_two_sided, new, 'default')}. The interval covers "
            f"{percent(best['coverage'].min())}% to {percent(best['coverage'].max())}%, and the "
            f"spread of the estimates is {span(shrink)} times smaller than in the default arm.",
            f"**Errors at 0.8.** The default arm covers {percent(at_80[0])}%, and one lag of the "
            f"outcome and of the controls with two-sided folds {percent(at_80[1])}%.",
            "**The current controls only, forward folds** (not the default). The prewhitened "
            "interval differs from the default interval of the same fits by "
            + gains(
                [
                    (
                        cover(*cell, ("current", "time_series_split"), new, "prewhitened"),
                        cover(*cell, ("current", "time_series_split"), new, "default"),
                    )
                    for cell in PERSISTENT
                ]
            )
            + ". The mean first-order autocorrelation of the scores is "
            f"{span(current['score_acf1'], '.2f')} there, and "
            f"{span(default['score_acf1'], '.2f')} in the default arm.",
            "**The forest of 1.1.4 in the default arm.** Its coverage differs from that of the "
            f"default learner of 1.2.0 by {against_default(DEFAULT_ARM, forest, 'default')}. Its "
            f"bias lies between {biases(old_forest)}, and that of the default learner of 1.2.0 "
            f"between {biases(default)}.",
            "**The ridge of 1.1.4 with the lags and two-sided folds, all eight cells.** The "
            "coverage of the default learner of 1.2.0 differs from the ridge's by "
            + gains(
                [
                    (
                        cover(*cell, lags_two_sided, new, "default"),
                        cover(*cell, lags_two_sided, ridge, "default"),
                    )
                    for cell in EVERY_CELL
                ]
            )
            + f". Its bias lies between {biases(new_everywhere)}, with a Monte Carlo error of "
            f"{span(new_everywhere['bias_mcse'], '.3f')}, and the ridge's between "
            f"{biases(ridge_everywhere)}.",
        ]
    )


def few_rows_findings(
    summary: pd.DataFrame, thresholds: pd.DataFrame, order: dict[str, float], learner: str
) -> str:
    """The three criteria of measurement B applied to one learner, as a list of figures.

    ``order`` holds Spearman's rank correlation of each signal with the coverage of the default
    interval across the designs, as the run's record stores it.

    Examples
    --------
    >>> summary = pd.read_csv(HERE / "few_rows_summary.csv")
    >>> thresholds = pd.read_csv(HERE / "few_rows_thresholds.csv", keep_default_na=False)
    >>> order = {"count_raw": 0.7569, "count_centred": 0.7569, "rows_off_mode": 0.7389}
    >>> text = few_rows_findings(summary, thresholds, order, "ridge_boosting")
    >>> print(text.splitlines()[0])
    - **Order.** Spearman's rank correlation of a signal with the coverage of the default interval
    """
    of = summary[summary["learner"] == learner].set_index("design")
    limits = thresholds[thresholds["learner"] == learner].reset_index(drop=True)
    lowest = pd.to_numeric(limits["lowest_coverage"])
    best = limits.loc[lowest.idxmax()]
    kinds = {"": "the default interval", "_hc2_normal": "hc2 normal", "_hc2_t": "hc2 t"}
    kinds |= {"_hc3_normal": "hc3 normal", "_hc3_t": "hc3 t"}
    enough = ", ".join(
        f"{name} {int((of[f'coverage{label}'] >= 0.9).sum())}" for label, name in kinds.items()
    )
    pairs = ", ".join(
        f"{proportion(of.loc[f'late_switch_{k}', 'coverage'])} against "
        f"{proportion(of.loc[f'pulses_{k}', 'coverage'])} with {k} rows"
        for k in (5, 10, 20, 50)
    )
    with_t = of["coverage_hc2_t"]
    early = of.loc["switch_at_71"]
    return bullets(
        [
            "**Order.** Spearman's rank correlation of a signal with the coverage of the default "
            f"interval across the {len(of)} designs is "
            + ", ".join(f"{order[key]:.2f} for the {name}" for key, name in SIGNAL_NAMES.items())
            + ". It is 1 when a signal orders the designs as the coverage does. "
            f'"{DESIGN_NAMES["switch_at_71"]}" has a count of {early["count_raw"]:.1f} and '
            f"covers {proportion(early['coverage'])}. The designs whose treated rows are the "
            f"last rows cover, against as many single rows: {pairs}.",
            f"**Thresholds.** {int((lowest >= 0.9).sum())} of {len(limits)} thresholds leave at "
            "least 0.900 in every design above them. The one that leaves most is "
            f"{best['threshold']} for the {SIGNAL_NAMES[best['signal']]}: "
            f'{proportion(lowest.max())}, in "{DESIGN_NAMES[best["lowest_design"]]}".',
            f"**Adjusted intervals.** Designs of {len(of)} with a coverage of at least 0.900: "
            f"{enough}. With hc2 and the t critical value the coverage is "
            f"{span(with_t[list(SINGLE_ROWS)], '.3f')} in the {len(SINGLE_ROWS)} designs with "
            f"single treated rows, {span(with_t[list(LAST_ROWS)], '.3f')} in the "
            f"{len(LAST_ROWS)} designs whose treated rows are the last rows, and "
            f'{proportion(early["coverage_hc2_t"])} in "{DESIGN_NAMES["switch_at_71"]}", where '
            f"the largest leverage of a row is {early['largest_leverage']:.3f} and the default "
            f"interval covers {proportion(early['coverage'])}.",
        ]
    )


def all_tables(folder: Path = HERE) -> dict[str, str]:
    """Every table and list of findings of the README by its name, from the files in ``folder``.

    Examples
    --------
    >>> blocks = all_tables()
    >>> len(blocks), "interval_findings" in blocks, "few_rows_findings_ridge_boosting" in blocks
    (14, True, True)
    """
    interval = pd.read_csv(folder / "interval_summary.csv")
    references = pd.read_csv(folder / "interval_references.csv")
    few_rows = pd.read_csv(folder / "few_rows_summary.csv")
    thresholds = pd.read_csv(folder / "few_rows_thresholds.csv", keep_default_na=False)
    thresholds["lowest_coverage"] = pd.to_numeric(thresholds["lowest_coverage"])
    record = json.loads((folder / "few_rows_run.json").read_text())
    order = record["rank_correlation_of_signal_and_coverage"]
    tables = {
        "interval_defaults": default_table(interval),
        "interval_digest": digest_table(interval, "ridge_boosting"),
        "interval_findings": interval_findings(
            interval, pd.read_csv(folder / "interval_draws.csv.gz")
        ),
        "interval_ridge_boosting": interval_table(interval, "ridge_boosting"),
        "interval_ridge_1_1_4": interval_table(interval, "ridge_1_1_4"),
        "interval_references": reference_table(references),
    }
    for learner in ("ridge_boosting", "ridge_1_1_4"):
        tables[f"few_rows_{learner}"] = few_rows_table(few_rows, learner)
        tables[f"few_rows_findings_{learner}"] = few_rows_findings(
            few_rows, thresholds, order[learner], learner
        )
        tables[f"widths_{learner}"] = width_table(few_rows, learner)
        tables[f"thresholds_{learner}"] = threshold_table(thresholds, learner)
    return tables


def main() -> None:
    """Print every table and every list of findings under its name.

    Examples
    --------
    ``main()`` prints ``## interval_defaults`` and its table first.
    """
    for name, table in all_tables().items():
        print(f"## {name}\n\n{table}\n")


if __name__ == "__main__":
    main()
