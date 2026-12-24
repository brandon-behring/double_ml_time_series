"""Summarize the draws of ``run.py`` and check the protocol's predictions against them.

    python report.py [DIR]     writes summary.csv and report.md beside DIR/draws.csv.gz

Nothing is imported from ``dml_ts``: the true effects are stated again here.
"""

import sys
from collections.abc import Callable, Iterator
from pathlib import Path

import numpy as np
import pandas as pd

CRITICAL = 1.959963984540054
CELL = ["family", "design", "n", "folds", "at", "method"]
SLOPE_OF_VARYING_EFFECT = 1.4001  # the average effect of that design is 1
FAMILIES = {
    "cross_section": "Cross-section",
    "time_series": "One series, effect within the period",
    "impulse_responses": "One series, effect after several periods",
    "panel": "Panel with unit effects",
    "dynamic_treatments": "Treatments over three periods",
}


def true_effect(family: str, at: float) -> float:
    if family == "impulse_responses":
        return (at + 1) * 0.5**at
    if family == "dynamic_treatments":
        return {1: 0.8, 2: 1.1, 3: 0.5}[int(at)]
    return 1.0


def summarize(draws: pd.DataFrame) -> pd.DataFrame:
    """One row per method and cell. A failed fit counts as an interval that does not cover."""
    draws = draws.fillna({"at": -1, "note": ""})
    rows = []
    for key, group in draws.groupby(CELL, sort=False):
        cell = dict(zip(CELL, key))
        truth = true_effect(cell["family"], cell["at"])
        failed = group["note"] != ""
        error = group.loc[~failed, "estimate"].to_numpy() - truth
        se = group.loc[~failed, "se"].to_numpy()
        count, sd = len(error), error.std(ddof=1)
        rmse = np.sqrt(np.mean(error**2))
        has_interval = not np.isnan(se).all()
        coverage = np.sum(np.abs(error) <= CRITICAL * se) / len(group) if has_interval else np.nan
        rows.append(
            {
                **cell,
                "truth": truth,
                "replications": len(group),
                "failed": int(failed.sum()),
                "bias": error.mean(),
                "bias_mc": sd / np.sqrt(count),
                "sd": sd,
                "rmse": rmse,
                "rmse_mc": np.std(error**2, ddof=1) / (2 * rmse * np.sqrt(count)),
                "mean_se": se.mean() if has_interval else np.nan,
                "coverage": coverage,
                "coverage_mc": np.sqrt(coverage * (1 - coverage) / len(group)),
            }
        )
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- predictions

TREES = ("forest", "boosting", "stack")
LEARNERS = ("lasso", "forest", "boosting", "ridge + boosting", "stack")


class Cell:
    """The summary of one cell: ``cell["method", "column"]``."""

    def __init__(self, cells, family, design, n, folds=5, at=-1):
        self.table = cells[family, design, n, folds, at].set_index("method")

    def __getitem__(self, key):
        return self.table.loc[key[0], key[1]]

    def __iter__(self):
        return iter(self.table.index)

    def bias(self, method):
        return abs(self[method, "bias"])

    def coverage(self, method):
        return self[method, "coverage"]


def nominal(coverage: float) -> bool:
    """Not more than three Monte Carlo standard errors (3.3 points) below 95%."""
    return coverage >= 0.95 - 3 * np.sqrt(0.95 * 0.05 / 400)


def predictions(s: pd.DataFrame) -> list[tuple[str, str, bool, str]]:
    """(number, statement, whether it held, the numbers it rests on)."""
    found: list[tuple[str, str, bool, str]] = []
    cells = dict(iter(s.groupby(["family", "design", "n", "folds", "at"], sort=False)))

    def check(number: str, statement: str, held: bool, numbers: dict[str, float]) -> None:
        shown = ", ".join(f"{name} {value:.3f}" for name, value in numbers.items())
        found.append((number, statement, bool(held), shown))

    def cross(design: str, n: int = 1000, folds: int = 5) -> Cell:
        return Cell(cells, "cross_section", design, n, folds)

    def series(design: str, n: int = 600) -> Cell:
        return Cell(cells, "time_series", design, n)

    c = cross("linear")
    ols = "OLS, linear terms"
    margins = {
        m: c[m, "rmse"] - c[ols, "rmse"] + 2 * np.hypot(c[m, "rmse_mc"], c[ols, "rmse_mc"])
        for m in c
        if m.startswith("DML")
    }
    check(
        "1",
        "Linear confounding: no DML row has an RMSE below that of linear OLS by more than two "
        "Monte Carlo standard errors.",
        min(margins.values()) >= 0,
        {"OLS": c[ols, "rmse"]} | {m: c[m, "rmse"] for m in c if m.startswith("DML")},
    )

    c = cross("smooth")
    linear_rows = [
        ols,
        "Lasso, double selection",
        "Inverse propensity weighting",
        "AIPW, linear and logit",
        "DML-PLR, lasso",
        "DML-AIPW, lasso",
    ]
    check(
        "2",
        "Smooth confounding: every method with linear terms, DML with a lasso included, covers in "
        "less than 10% of draws; OLS with spline terms covers at the nominal rate.",
        max(c.coverage(m) for m in linear_rows) < 0.10 and nominal(c.coverage("OLS, spline terms")),
        {m: c.coverage(m) for m in [*linear_rows, "OLS, spline terms"]},
    )

    c = cross("interaction")
    without_trees = [
        m
        for m in c
        if not np.isnan(c.coverage(m))
        and not m.startswith("True")
        and not any(word in m for word in ("forest", "oosting", "stack"))
    ]
    trees = [f"DML-{score}, {name}" for score in ("PLR", "AIPW") for name in TREES]
    check(
        "3a",
        "Interaction, 1,000 rows: every method without trees covers in less than 20% of draws.",
        max(c.coverage(m) for m in without_trees) < 0.20,
        {m: c.coverage(m) for m in without_trees},
    )
    check(
        "3b",
        "Interaction, 1,000 rows: DML with a forest, with boosting and with the stack has less "
        "than a third of the bias of linear OLS.",
        max(c.bias(m) for m in trees) < c.bias(ols) / 3,
        {m: c[m, "bias"] for m in [ols, *trees]},
    )

    small, large = cross("interaction", 250), cross("interaction", 4000)
    stack, spline = "DML-PLR, stack", "OLS, spline terms"
    ratio = {m: small[m, "rmse"] / large[m, "rmse"] for m in (stack, spline)}
    check(
        "4",
        "Interaction, from 250 to 4,000 rows: the RMSE of the DML-PLR stack falls by more than a "
        "factor of three, that of OLS with spline terms by less than 1.5.",
        ratio[stack] > 3 and ratio[spline] < 1.5,
        ratio,
    )

    c = cross("varying effect")
    middle = (1 + SLOPE_OF_VARYING_EFFECT) / 2
    center = {m: 1 + c[m, "bias"] for m in trees}
    check(
        "5",
        "Varying effect: DML-PLR with trees centers nearer to the variance-weighted effect of 1.40, "
        "DML-AIPW with trees nearer to the average effect of 1.",
        all((value > middle) == ("PLR" in m) for m, value in center.items()),
        center,
    )

    c = cross("weak overlap")
    spread = {name: c[f"DML-AIPW, {name}", "sd"] / c[f"DML-PLR, {name}", "sd"] for name in LEARNERS}
    check(
        "6",
        "Weak overlap: with every learner the standard deviation of DML-AIPW is larger than that of "
        "DML-PLR.",
        min(spread.values()) > 1,
        spread,
    )

    for number, c, limit in (("7", cross("hidden"), 0.05), ("15", series("hidden"), 0.10)):
        covered = {m: c.coverage(m) for m in c if not np.isnan(c.coverage(m))}
        best = max(covered, key=lambda m: covered[m])
        family = "Cross-section" if number == "7" else "Series"
        check(
            number,
            f"{family} with a hidden confounder: every method covers in less than {limit:.0%} of "
            "draws" + (", true nuisances given the controls included." if number == "7" else "."),
            covered[best] < limit,
            {f"largest: {best}": covered[best]},
        )

    c = cross("many controls", 500)
    double, single = "Lasso, double selection", "Lasso, single selection"
    check(
        "8",
        "Many controls: double selection, DML-PLR with the lasso and OLS cover at the nominal rate, "
        "single selection in less than 10%; the standard deviation of OLS is at least 1.2 times "
        "that of double selection.",
        all(nominal(c.coverage(m)) for m in (double, "DML-PLR, lasso", ols))
        and c.coverage(single) < 0.10
        and c[ols, "sd"] > 1.2 * c[double, "sd"],
        {m: c.coverage(m) for m in (double, "DML-PLR, lasso", ols, single)}
        | {"SD ratio": c[ols, "sd"] / c[double, "sd"]},
    )

    folds = {
        f"{n} rows, {name}, {k} folds": cross("interaction", n, k).bias(f"DML-PLR, {name}")
        for n in (250, 1000)
        for name in TREES
        for k in (2, 10)
    }
    values = list(folds.values())
    check(
        "9",
        "Interaction: DML-PLR with a forest, boosting and the stack has more bias with 2 folds than "
        "with 10, at 250 and at 1,000 rows.",
        all(two > ten for two, ten in zip(values[::2], values[1::2])),
        folds,
    )

    c = series("linear")
    rmse = {m: c[m, "rmse"] for m in c if not np.isnan(c.coverage(m)) and m != "True nuisances"}
    check(
        "10",
        "Series, linear: OLS on the current controls has the smallest RMSE of all methods.",
        min(rmse, key=lambda m: rmse[m]) == "OLS, current controls",
        dict(sorted(rmse.items(), key=lambda item: item[1])[:4]),
    )

    c = series("interaction")
    pairs = {
        f"{name}, {side}": c[f"DML, {side} folds, {name}", "rmse"]
        for name in LEARNERS[1:]
        for side in ("forward", "two-sided")
    }
    values = list(pairs.values())
    check(
        "11",
        "Series, interaction, 600 periods: forward folds have a larger RMSE than two-sided folds "
        "with every learner but the lasso.",
        all(forward > both for forward, both in zip(values[::2], values[1::2])),
        pairs,
    )

    c = series("persistent")
    forest, mixed = "DML, forward folds, forest", "DML, forward folds, ridge + boosting"
    check(
        "12",
        "Series, persistent controls, forward folds: the forest has a bias above 0.2, ridge + "
        "boosting one below 0.1.",
        c.bias(forest) > 0.2 and c.bias(mixed) < 0.1,
        {m: c[m, "bias"] for m in (forest, mixed)},
    )

    c = series("feedback")
    static, dynamic = "OLS, current controls", "OLS, history"
    check(
        "13",
        "Series with feedback: OLS on the current controls covers in less than 5% of draws, OLS on "
        "the history at the nominal rate.",
        c.coverage(static) < 0.05 and nominal(c.coverage(dynamic)),
        {m: c.coverage(m) for m in (static, dynamic)},
    )

    c = series("moving sums")
    independent, robust = "DML, shuffled folds, lasso", "DML, two-sided folds, lasso"
    check(
        "14",
        "Series with moving-sum errors, lasso: the interval for independent rows covers at least "
        "one point less than the Newey-West interval.",
        c.coverage(independent) <= c.coverage(robust) - 0.01,
        {m: c.coverage(m) for m in (independent, robust)},
    )

    c = series("many series", 200)
    learned = "DML, two-sided folds, lasso"
    check(
        "16",
        "Many series: DML with the lasso and two-sided folds, and double selection, have a smaller "
        "RMSE than OLS on the history.",
        max(c[learned, "rmse"], c[double, "rmse"]) < c[dynamic, "rmse"],
        {m: c[m, "rmse"] for m in (learned, double, dynamic)},
    )

    projection, vector = "Local projection", "Vector autoregression"
    ratios = {}
    for h in (4, 8):
        c = Cell(cells, "impulse_responses", "linear", 600, at=h)
        ratios[f"horizon {h}"] = c[vector, "sd"] / c[projection, "sd"]
    check(
        "17",
        "Impulse responses, linear: at horizons 4 and 8 the standard deviation of the vector "
        "autoregression is less than 0.7 times that of the local projection.",
        max(ratios.values()) < 0.7,
        ratios,
    )
    c = Cell(cells, "impulse_responses", "interaction", 600, at=0)
    learned = "DML local projection, boosting"
    check(
        "18",
        "Impulse responses, interaction, horizon 0: the DML local projection with boosting has less "
        "than half the bias of the local projection and of the autoregression.",
        c.bias(learned) < 0.5 * min(c.bias(projection), c.bias(vector)),
        {m: c[m, "bias"] for m in (learned, projection, vector)},
    )

    c = Cell(cells, "panel", "square", 100)
    fixed = "Unit effects, linear terms"
    learned_rows = ["PanelDML, ridge", "PanelDML, lasso"]
    check(
        "19",
        "Panel, square: unit effects with linear terms cover in less than 5% of draws, PanelDML at "
        "the nominal rate with both learners.",
        c.coverage(fixed) < 0.05 and all(nominal(c.coverage(m)) for m in learned_rows),
        {m: c.coverage(m) for m in [fixed, *learned_rows]},
    )

    first, second, third = (
        Cell(cells, "dynamic_treatments", "linear", 500, at=p) for p in (1, 2, 3)
    )
    g, every, initial = (
        "Linear g-estimation",
        "All treatments, every state",
        "All treatments, first state",
    )
    check(
        "20",
        "Dynamic treatments, linear: linear g-estimation covers at the nominal rate in every "
        "period. Controls for every state fail in periods 1 and 2, controls for the first state in "
        "period 3 (less than 10%).",
        all(nominal(c.coverage(g)) for c in (first, second, third))
        and max(first.coverage(every), second.coverage(every), third.coverage(initial)) < 0.10,
        {f"g-estimation, {k}": c.coverage(g) for k, c in enumerate((first, second, third), 1)}
        | {
            "every state, 1": first.coverage(every),
            "every state, 2": second.coverage(every),
            "first state, 3": third.coverage(initial),
        },
    )
    c = Cell(cells, "dynamic_treatments", "interaction", 500, at=3)
    learned = "Dynamic DML, boosting"
    check(
        "21",
        "Dynamic treatments, interaction, period 3: dynamic DML with boosting has less than half the "
        "bias of linear g-estimation.",
        c.bias(learned) < 0.5 * c.bias(g),
        {m: c[m, "bias"] for m in (learned, g)},
    )

    known = s[s["method"].str.startswith("True") & (s["design"] != "hidden")]
    known = known[~((known["design"] == "varying effect") & known["method"].str.contains("PLR"))]
    worst = known.loc[known["coverage"].idxmin()]
    check(
        "22",
        "With the true nuisances every row covers at the nominal rate, where nothing is hidden and "
        "the row estimates the average effect.",
        nominal(worst["coverage"]),
        {f"lowest: {worst['design']}, n={worst['n']}, {worst['method']}": worst["coverage"]},
    )
    return sorted(found, key=lambda row: (int(row[0].rstrip("ab")), row[0]))


RESAMPLES = 200


def resampled(draws: pd.DataFrame, seed: int = 0) -> Iterator[pd.DataFrame]:
    """Summaries of ``RESAMPLES`` archives in which the datasets of a cell are drawn with
    replacement. All methods keep their common datasets, and so do the cells that differ in folds
    only, so differences between them are paired."""
    rng = np.random.default_rng(seed)
    keys, statistics = [], []
    drawn: dict[tuple, np.ndarray] = {}
    draws = draws.fillna({"at": -1})
    for key, cell in draws.groupby(["family", "design", "n", "folds"], sort=False):
        wide = cell.pivot(index="replication", columns=["at", "method"], values=["estimate", "se"])
        columns = wide["estimate"].columns
        error = wide["estimate"].to_numpy() - [true_effect(key[0], at) for at, _ in columns]
        se, count = wide["se"].to_numpy(), len(wide)
        covers = np.where(np.isnan(se), np.nan, np.abs(error) <= CRITICAL * se)
        if key[:3] not in drawn:
            drawn[key[:3]] = (
                rng.multinomial(count, np.full(count, 1 / count), size=RESAMPLES) / count
            )
        times = drawn[key[:3]]
        mean, square, fourth = (times @ error**power for power in (1, 2, 4))
        rmse, spread = np.sqrt(square), count / (count - 1)
        keys += [(*key, at, method) for at, method in columns]
        statistics.append(
            {
                "bias": mean,
                "sd": np.sqrt((square - mean**2) * spread),
                "rmse": rmse,
                "rmse_mc": np.sqrt((fourth - square**2) * spread / count) / (2 * rmse),
                "coverage": times @ covers,
            }
        )
    names = pd.DataFrame(keys, columns=CELL)
    joined = {name: np.hstack([part[name] for part in statistics]) for name in statistics[0]}
    for k in range(RESAMPLES):
        yield names.assign(**{name: values[k] for name, values in joined.items()})


def holds_in_resamples(draws: pd.DataFrame) -> dict[str, float]:
    """For every prediction, the share of resampled archives in which it holds."""
    counts: dict[str, int] = {}
    for summary in resampled(draws):
        for number, _, held, _ in predictions(summary):
            counts[number] = counts.get(number, 0) + held
    return {number: count / RESAMPLES for number, count in counts.items()}


# --------------------------------------------------------------------------- the report


def show(value: float, pattern: str) -> str:
    return "" if np.isnan(value) else pattern.format(value)


def cell_table(cell: pd.DataFrame) -> list[str]:
    lines = [
        "| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in cell.itertuples():
        lines.append(
            f"| {row.method} | {row.bias:+.3f} | {row.sd:.3f} | {row.rmse:.3f} | "
            f"{show(row.mean_se, '{:.3f}')} | {show(100 * row.coverage, '{:.1f}%')} | {row.failed} |"
        )
    return lines


def weighted_effect(draws: pd.DataFrame) -> list[str]:
    """How often the intervals contain the variance-weighted effect, where the effect varies."""
    cell = draws[(draws["family"] == "cross_section") & (draws["design"] == "varying effect")]
    lines = [
        "| Method | Contains the weighted effect | Contains the average effect |",
        "|---|---|---|",
    ]
    for method, group in cell[cell["se"].notna()].groupby("method", sort=False):
        shares = [
            np.mean((group["estimate"] - target).abs() <= CRITICAL * group["se"])
            for target in (SLOPE_OF_VARYING_EFFECT, 1.0)
        ]
        lines.append(f"| {method} | " + " | ".join(f"{100 * x:.1f}%" for x in shares) + " |")
    return lines


def write_report(summary: pd.DataFrame, draws: pd.DataFrame, path: Path) -> None:
    checked = predictions(summary)
    lines = [
        "# Method comparison: results",
        "",
        "Written by `report.py` from `draws.csv.gz`. Do not edit.",
        "",
        f"## Predictions: {sum(held for _, _, held, _ in checked)} of {len(checked)} held",
        "",
        "| No. | Prediction | Held | Numbers |",
        "|---|---|---|---|",
        *(
            f"| {k} | {text} | {'yes' if held else '**no**'} | {n} |"
            for k, text, held, n in checked
        ),
    ]
    shares = holds_in_resamples(draws)
    close = {number: share for number, share in shares.items() if share < 0.95}
    lines += [
        "",
        "## Added after the results were read",
        "",
        "### Would the verdicts come out the same again?",
        "",
        f"The datasets of every cell were drawn again with replacement, {RESAMPLES} times, and the "
        f"predictions checked on each of these archives. {len(shares) - len(close)} of the "
        f"{len(shares)} verdicts come out as above in at least 95% of them. The others are close "
        "to their limits, and another run of the same size could turn them:",
        "",
        "| No. | Share of the resampled archives in which it holds |",
        "|---|---|",
        *(f"| {number} | {100 * share:.0f}% |" for number, share in close.items()),
        "",
        "### The weighted effect",
        "",
        "In the design with a varying effect, a regression slope estimates the average weighted by "
        f"the variance of the treatment, {SLOPE_OF_VARYING_EFFECT:.2f}, and not the average effect "
        "of 1. Share of the 95% intervals that contain each number:",
        "",
        *weighted_effect(draws),
    ]
    largest = summary["coverage_mc"].max()
    lines += [
        "",
        "## All cells",
        "",
        f"{summary['replications'].min()} replications a cell. The Monte Carlo standard error of a "
        f"coverage is at most {100 * largest:.1f} points, and 1.1 points at 95%. An empty coverage "
        "means that the method has no valid standard error. `summary.csv` has the Monte Carlo "
        "errors of bias and RMSE.",
    ]
    for family, title in FAMILIES.items():
        lines += ["", f"### {title}"]
        part = summary[summary["family"] == family]
        for (design, n, folds, at), cell in part.groupby(
            ["design", "n", "folds", "at"], sort=False
        ):
            label = f"{design}, n = {n:,}"
            if folds != 5:
                label += f", {folds} folds"
            if at >= 0:
                word = "horizon" if family == "impulse_responses" else "period"
                label += f", {word} {int(at)} (effect {cell['truth'].iloc[0]:.3f})"
            lines += ["", f"#### {label}", "", *cell_table(cell)]
    path.write_text("\n".join(lines) + "\n")


def main(folder: Path, note: Callable[[str], None] = print) -> None:
    draws = pd.read_csv(folder / "draws.csv.gz")
    summary = summarize(draws)
    summary.to_csv(folder / "summary.csv", index=False, float_format="%.6g")
    write_report(summary, draws, folder / "report.md")
    for number, _, held, numbers in predictions(summary):
        note(f"{number:>3} {'held' if held else 'FAILED'}: {numbers}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
