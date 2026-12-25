"""The comparison tables of the book and the guides, written from the stored results.

    python tables.py            writes every table into its files
    python tables.py --check    changes nothing, and exits with 1 if a printed table is out of date

A table stands between two marker comments, "begin table: NAME" and "end table: NAME". A chapter has
it twice, in chapters/*.tex and in the web edition's *.mdx; the guides have it in *.rst. This script
needs only pandas.
"""

import argparse
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
REVIEW = HERE.parent / "2026-11-22_mathematical_review"
WEB = "web/src/content/chapters"
GUIDES = "docs/sphinx/user_guide"
CHAPTER_2 = ["chapters/chapter_02.tex", f"{WEB}/chapter02-neyman-orthogonality-dml.mdx"]
CHAPTER_3 = ["chapters/chapter_03.tex", f"{WEB}/chapter03-validation-framework.mdx"]
CHAPTER_4 = ["chapters/chapter_04.tex", f"{WEB}/chapter04-cross-sectional-price-elasticity.mdx"]
CHAPTER_5 = ["chapters/chapter_05.tex", f"{WEB}/chapter05-temporal-plr-dml.mdx"]
CHAPTER_6 = ["chapters/chapter_06.tex", f"{WEB}/chapter06-panel-rolling-window.mdx"]
CHAPTER_7 = ["chapters/chapter_07.tex", f"{WEB}/chapter07-fred-macro-controls.mdx"]
CHAPTER_8 = ["chapters/chapter_08.tex", f"{WEB}/chapter08-insurance-competitor-pricing.mdx"]
CHAPTER_9 = ["chapters/chapter_09.tex", f"{WEB}/chapter09-heterogeneity.mdx"]
CHAPTER_10 = ["chapters/chapter_10.tex", f"{WEB}/chapter10-research-pipeline.mdx"]


@dataclass
class Table:
    """A caption, the column heads, and rows of cells. The first column is text.

    A row of one cell is a heading for the rows below it.
    """

    caption: str
    head: Sequence[str]
    rows: Sequence[Sequence[str]]


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(HERE / f"{name}.csv")


def signed(value: float, digits: int = 2) -> str:
    """A number with its sign, and a true minus; nothing prints as minus zero."""
    text = f"{abs(value):.{digits}f}"
    return text if not float(text) else ("−" if value < 0 else "+") + text


def number(value: float, digits: int = 2) -> str:
    return signed(value, digits).lstrip("+")


def share(value: float) -> str:
    return "—" if pd.isna(value) else f"{100 * value:.0f}%"


def _bias(row: pd.Series) -> str:
    return signed(row["bias"])


def _bias3(row: pd.Series) -> str:
    return signed(row["bias"], 3)


def _rmse(row: pd.Series) -> str:
    return number(row["rmse"])


def _rmse3(row: pd.Series) -> str:
    return number(row["rmse"], 3)


def _coverage(row: pd.Series) -> str:
    return share(row["coverage"])


def with_error(estimate: float, se: float) -> str:
    """Whole units with the standard error behind them: 8,692 (1,322)."""
    text = f"{estimate:,.0f}".replace("-", "−")
    return text if pd.isna(se) else f"{text} ({se:,.0f})"


# --------------------------------------------------------------------------- the frozen study


def cell(family: str, design: str, n: int, folds: int = 5) -> pd.DataFrame:
    """The rows of one cell of ``run.py``, from the summary that ``report.py`` writes."""
    data = read("summary")
    keep = (data["family"] == family) & (data["design"] == design)
    data = data[keep & (data["n"] == n) & (data["folds"] == folds)]
    if data.empty:
        raise KeyError(f"{family}, {design}, n = {n}, {folds} folds")
    return data.set_index("method")


def rmse_and_coverage(row: pd.Series) -> str:
    return f"{number(row['rmse'])} ({share(row['coverage'])})"


Groups = dict[str, dict[str, str]]  # heading: {method in the summary: name in the table}


def by_design(
    family: str, designs: dict[tuple[str, int], str], groups: Groups, show: Callable[..., str]
) -> list[list[str]]:
    """One row per method and one column per design. ``show`` turns a summary row into a cell."""
    cells = {key: cell(family, *key) for key in designs}
    rows: list[list[str]] = []
    for heading, methods in groups.items():
        rows.append([heading])
        for method, name in methods.items():
            shown = [show(c.loc[method]) if method in c.index else "—" for c in cells.values()]
            rows.append([name, *shown])
    return rows


CROSS_SECTIONS = {
    ("linear", 1000): "Linear",
    ("smooth", 1000): "Smooth",
    ("interaction", 1000): "Interaction",
    ("varying effect", 1000): "Effect varies",
    ("weak overlap", 1000): "Weak overlap",
    ("many controls", 500): "Many controls",
    ("hidden", 1000): "Hidden",
}
LEARNED = {"lasso": "Lasso", "forest": "Forest", "boosting": "Boosting", "stack": "Stack"}
LEARNED_ALONE = {k: v for k, v in LEARNED.items() if k != "stack"} | {
    "ridge + boosting": "Ridge + boosting"
}
CROSS_SECTION_METHODS: Groups = {
    "Regression": {
        "No controls": "No controls",
        "OLS, linear terms": "Linear terms",
        "OLS, spline terms": "Spline terms",
        "OLS, squares and products": "Squares and products",
        "Lasso, single selection": "Lasso, single selection",
        "Lasso, double selection": "Lasso, double selection",
    },
    "Matching and weighting": {
        "Matching, 4 neighbours": "Matching, 4 neighbours",
        "Inverse propensity weighting": "Weighting, logit",
        "AIPW, linear and logit": "AIPW, linear and logit",
    },
    "Boosting without the DML recipe": {
        "Boosting, plug-in": "Plug-in",
        "Boosting, no cross-fitting": "No cross-fitting",
    },
    "DML, partially linear": {f"DML-PLR, {k}": v for k, v in LEARNED.items()},
    "DML, AIPW score": {f"DML-AIPW, {k}": v for k, v in LEARNED.items()},
    "True nuisance functions": {
        "True nuisances, PLR": "Partially linear",
        "True nuisances, AIPW": "AIPW score",
    },
}


def ch03_designs() -> Table:
    rows = by_design(
        "cross_section", CROSS_SECTIONS, CROSS_SECTION_METHODS, lambda r: number(r["rmse"])
    )
    caption = "RMSE around the average effect of 1, by design, 400 datasets each"
    return Table(caption, ["Method", *CROSS_SECTIONS.values()], rows)


def ch03_designs_coverage() -> Table:
    rows = by_design("cross_section", CROSS_SECTIONS, CROSS_SECTION_METHODS, _coverage)
    caption = "Coverage of the 95% interval for the average effect, by design, 400 datasets each"
    return Table(caption, ["Method", *CROSS_SECTIONS.values()], rows)


def _guide(
    family: str, designs: dict[tuple[str, int], str], methods: dict[str, str], unit: str
) -> Table:
    """A few methods of one family, RMSE and coverage in one cell."""
    cells = {name: cell(family, *key) for key, name in designs.items()}
    rows = [
        [
            name,
            *(
                rmse_and_coverage(c.loc[method]) if method in c.index else "—"
                for c in cells.values()
            ),
        ]
        for method, name in methods.items()
    ]
    caption = f"RMSE (and coverage of the 95% interval), 400 {unit} for each design"
    return Table(caption, ["Method", *designs.values()], rows)


def guide_cross_section() -> Table:
    methods = {
        "OLS, linear terms": "OLS, linear terms",
        "OLS, spline terms": "OLS, spline terms",
        "Lasso, double selection": "Lasso, double selection",
        "Matching, 4 neighbours": "Matching",
        "Inverse propensity weighting": "Weighting",
        **{f"DML-PLR, {k}": f"DML, {k}" for k in LEARNED},
        "DML-AIPW, stack": "DML, AIPW score, stack",
        "True nuisances, PLR": "DML, true nuisances",
    }
    return _guide("cross_section", CROSS_SECTIONS, methods, "datasets")


def guide_time_series() -> Table:
    methods = {
        "OLS, current controls": "OLS, current controls",
        "OLS, history": "OLS, history",
        "Lasso, double selection": "Lasso, double selection",
        **{f"DML, forward folds, {k}": f"DML, forward folds, {k}" for k in LEARNED},
        "DML, two-sided folds, stack": "DML, two-sided folds, stack",
        "True nuisances": "DML, true nuisances",
    }
    return _guide("time_series", SERIES, methods, "series")


def ch02_sizes() -> Table:
    names = {
        "OLS, linear terms": "OLS, linear terms",
        "OLS, spline terms": "OLS, spline terms",
        "OLS, squares and products": "OLS, squares and products",
        "Matching, 4 neighbours": "Matching, 4 neighbours",
        "AIPW, linear and logit": "AIPW, linear and logit",
        **{f"DML-PLR, {k}": f"DML, {v.lower()}" for k, v in LEARNED.items()},
        "True nuisances, PLR": "DML, true nuisance functions",
    }
    sizes = (250, 1000, 4000)
    cells = [cell("cross_section", "interaction", n) for n in sizes]
    rows = [
        [name, *(f(c.loc[method]) for c in cells for f in (_rmse, _coverage))]
        for method, name in names.items()
    ]
    head = ["Method", *(h for n in sizes for h in (f"{n:,} rows: RMSE", "Coverage"))]
    caption = "Confounding through an interaction, by sample size, 400 datasets each"
    return Table(caption, head, rows)


SERIES = {
    ("linear", 600): "Linear",
    ("interaction", 600): "Interaction",
    ("persistent", 600): "Persistent",
    ("feedback", 600): "Feedback",
    ("moving sums", 600): "Moving sums",
    ("many series", 200): "Many series",
    ("hidden", 600): "Hidden",
}
SERIES_METHODS: Groups = {
    "Regression": {
        "OLS, current controls": "Current controls",
        "OLS, history": "History",
        "OLS, spline terms of the history": "Spline terms of the history",
        "OLS, squares and products of the history": "Squares and products",
        "Lasso, double selection": "Lasso, double selection",
        "Boosting, plug-in": "Boosting, plug-in",
    },
    **{
        f"DML, {folds} folds": {f"DML, {folds} folds, {k}": v for k, v in LEARNED.items()}
        for folds in ("forward", "two-sided")
    },
    "True nuisance functions": {"True nuisances": "Partially linear"},
}


def ch05_designs() -> Table:
    rows = by_design("time_series", SERIES, SERIES_METHODS, lambda r: number(r["rmse"]))
    caption = "RMSE around the true effect of 1, one series, 400 series for each design"
    return Table(caption, ["Method", *SERIES.values()], rows)


def ch05_designs_coverage() -> Table:
    rows = by_design("time_series", SERIES, SERIES_METHODS, _coverage)
    caption = "Coverage of the 95% HAC interval, one series, 400 series for each design"
    return Table(caption, ["Method", *SERIES.values()], rows)


def ch05_interval() -> Table:
    """The default interval beside the prewhitened one, as the review of 22 November measured them."""
    data = pd.read_csv(REVIEW / "summary.csv")
    data = data[(data["study"] == "refute_f4") & (data["variant"] == "fitted")]
    cells = data.set_index(["design", "n"])
    noises = {"0": "0", "0.5": "0.5", "0.8": "0.8", "0.95": "0.95", "0.95, treatment only": "0"}
    rows = []
    for name, of_outcome in noises.items():
        of_treatment = float(name.split(",")[0])
        design = f"rho_u={of_treatment},rho_e={float(of_outcome)}"
        rows.append(
            [
                name,
                *(
                    share(cells.loc[(design, n), f"coverage_{kind}"])
                    for n in (100, 200, 500)
                    for kind in ("nw", "prewhite")
                ),
            ]
        )
    head = [f"{n} dates: {kind}" for n in (100, 200, 500) for kind in ("default", "prewhitened")]
    caption = (
        "Coverage of the 95% interval by the autocorrelation of the noise in treatment and outcome, "
        f"{int(data['replications'].iloc[0]):,} series for each cell"
    )
    return Table(caption, ["Autocorrelation", *head], rows)


def ch05_folds() -> Table:
    learners = LEARNED_ALONE | LEARNED
    designs = {("interaction", 600): "Interaction", ("persistent", 600): "Persistent"}
    schemes = ("shuffled", "two-sided", "forward")
    rows = [
        [
            name,
            *(
                rmse_and_coverage(cell("time_series", *key).loc[f"DML, {scheme} folds, {learner}"])
                for key in designs
                for scheme in schemes
            ),
        ]
        for learner, name in learners.items()
    ]
    head = ["Learner", *(f"{d}: {s}" for d in designs.values() for s in schemes)]
    caption = "RMSE (and coverage) by fold scheme, 600 periods, 400 series for each design"
    return Table(caption, head, rows)


def ch05_slow() -> Table:
    data = read("slow").set_index(["method", "persistence", "sd_controls"])
    columns = [(0.6, 1.0), (0.98, 1.0), (0.6, 4.0), (0.98, 4.0)]
    learners = {
        "lasso": "Lasso",
        "forest": "Forest",
        "boosting": "Boosting",
        "1,000 boosted trees": "Boosting, 1,000 trees",
        "stack": "Stack",
    }
    rows: list[list[str]] = []
    for scheme in ("shuffled", "two-sided", "forward"):
        rows.append([f"{scheme.capitalize()} folds"])
        rows += [
            [
                name,
                *(rmse_and_coverage(data.loc[(f"DML, {scheme} folds, {k}", *c)]) for c in columns),
            ]
            for k, name in learners.items()
        ]
        beyond = data["outside"].loc[f"DML, {scheme} folds, lasso"]
        rows.append(["Dates beyond the training range", *(share(beyond[c]) for c in columns)])
    head = ["Learner", *(f"{speed}: sd {sd}" for sd in (1, 4) for speed in ("Fast", "Slow"))]
    caption = (
        "RMSE (and coverage) by speed and standard deviation (sd) of the controls, 600 periods, "
        f"{int(data['datasets'].iloc[0])} series for each column"
    )
    return Table(caption, head, rows)


def ch05_responses() -> Table:
    names = {
        "Local projection": "Local projection",
        "Vector autoregression": "Vector autoregression",
        **{f"DML local projection, {k}": f"DML, {v.lower()}" for k, v in LEARNED_ALONE.items()},
    }
    horizons = (0, 1, 4, 8)
    rows: list[list[str]] = []
    for design, title in (("linear", "Linear design"), ("interaction", "Interaction design")):
        rows.append([title])
        data = cell("impulse_responses", design, 600).set_index("at", append=True)
        rows += [
            [name, *(rmse_and_coverage(data.loc[(method, h), :]) for h in horizons)]
            for method, name in names.items()
        ]
    truths = ", ".join(f"{(h + 1) * 0.5**h:.2f}" for h in horizons)
    caption = (
        f"RMSE (and coverage) for the effects {truths} after 0, 1, 4 and 8 periods. DML uses "
        "forward folds"
    )
    return Table(caption, HORIZONS, rows)


HORIZONS = ["Method", "Same period", "1 period later", "4 periods", "8 periods"]


def ch05_horizons() -> Table:
    data = read("horizons").set_index(["design", "method", "horizon"])
    rows: list[list[str]] = []
    for design, title, learner in (
        ("linear", "Linear design", "lasso"),
        ("interaction", "Interaction design", "ridge + boosting"),
    ):
        rows.append([title])
        for method, name in (
            ("Local projection", "Local projection"),
            (f"DML local projection, {learner}", f"DML, {learner}, forward folds"),
            (f"DML, two-sided folds, {learner}", f"DML, {learner}, two-sided folds"),
        ):
            rows.append(
                [
                    name,
                    *(rmse_and_coverage(data.loc[(design, method, h)]) for h in (0, 1, 4, 8)),
                ]
            )
    series = int(data["datasets"].iloc[0])
    caption = f"What the folds cost: RMSE (and coverage) on the first {series} of these series"
    return Table(caption, HORIZONS, rows)


def ch06_panel() -> Table:
    names = {
        "Pooled OLS, linear terms": "Pooled regression",
        "First differences, linear terms": "First differences",
        "Unit effects, linear terms": "Unit effects, linear terms",
        "Unit effects, cubic terms": "Unit effects, cubic terms",
        "PanelDML, ridge": "PanelDML, ridge on polynomials",
        "PanelDML, lasso": "PanelDML, lasso on polynomials",
    }
    cells = [cell("panel", design, 100) for design in ("linear", "square")]
    rows = [
        [name, *(f(c.loc[method]) for c in cells for f in (_bias, _rmse, _coverage))]
        for method, name in names.items()
    ]
    head = ["Method", "Linear: bias", "RMSE", "Coverage", "Square: bias", "RMSE", "Coverage"]
    caption = "Two panels of 100 units, 400 datasets each"
    return Table(caption, head, rows)


def ch06_joint() -> Table:
    names = {
        "All treatments, no controls": "Regression, no controls",
        "All treatments, first state": "Regression, first state",
        "All treatments, every state": "Regression, every state",
        "Linear g-estimation": "Linear g-estimation",
        **{f"Dynamic DML, {k}": f"Dynamic DML, {v.lower()}" for k, v in LEARNED_ALONE.items()},
    }
    data = cell("dynamic_treatments", "interaction", 500).reset_index()
    rows = _periods(data.rename(columns={"at": "period"}), names)
    head = ["Method"]
    for period, truth in ((1, "0.8"), (2, "1.1"), (3, "0.5")):
        head += [f"Period {period} ({truth}): bias", "Coverage"]
    caption = "Three treatments, confounding through an interaction, 400 datasets of 500 units"
    return Table(caption, head, rows)


# --------------------------------------------------------------------------- the chapters' studies


def ch02_learners() -> Table:
    data = read("learners").set_index("method")
    names = {
        "No controls": "OLS, no controls",
        "OLS, linear terms": "OLS, linear terms",
        "OLS, spline terms": "OLS, spline terms",
        "OLS, squares and products": "OLS, squares and products",
        "Boosting, plug-in": "Boosting, plug-in",
        "DML-PLR, ridge": "DML, ridge",
        "DML-PLR, lasso": "DML, lasso",
        "DML-PLR, forest": "DML, forest",
        "DML-PLR, boosting": "DML, boosting",
        "DML-PLR, lasso on squares and products": "DML, lasso on squares and products",
        "DML-PLR, stack": "DML, the five stacked",
        "True nuisances, PLR": "DML, true nuisance functions",
    }
    rows = [
        [name, *(f(data.loc[method]) for f in (_bias3, _rmse3, _coverage))]
        for method, name in names.items()
    ]
    caption = f"The design of the listings, {int(data['datasets'].iloc[0])} datasets"
    return Table(caption, ["Method", "Bias", "RMSE", "Coverage"], rows)


def ch02_splitting() -> Table:
    data = read("splitting").set_index(["method", "folds"])
    rows = [
        [
            method,
            *(
                f(data.loc[(method, folds)])
                for folds in ("none", "five")
                for f in (_bias, _rmse, _coverage)
            ),
        ]
        for method in read("splitting")["method"].unique()
    ]
    head = ["Learner", "Same rows: bias", "RMSE", "Coverage"]
    head += ["Cross-fitted: bias", "RMSE", "Coverage"]
    caption = f"Five learners with and without cross-fitting, {data['datasets'].iloc[0]} datasets"
    return Table(caption, head, rows)


def ch02_instrument() -> Table:
    data = read("instrument").set_index("method")
    names = {
        "Regression, linear terms": "Regression, linear terms",
        "DML without the instrument, forest": "DML, forest",
        "DML without the instrument, boosting": "DML, boosting",
        "DML without the instrument, lasso on squares and products": "DML, lasso on squares and products",
        "Two-stage least squares, linear terms": "Two-stage least squares, linear terms",
        "Two-stage least squares, squares and products": "Two-stage least squares, squares and products",
        "DML with the instrument, forest": "Ratio of DML slopes, forest",
        "DML with the instrument, boosting": "Ratio of DML slopes, boosting",
        "DML with the instrument, lasso on squares and products": "Ratio of DML slopes, lasso on squares and products",
    }
    rows: list[list[str]] = []
    for heading, count in (
        ("Without the instrument", slice(0, 4)),
        ("With the instrument", slice(4, None)),
    ):
        rows.append([heading])
        for method, name in list(names.items())[count]:
            at = data.loc[method]
            rows.append([name, _bias3(at), number(at["sd"], 3), _rmse3(at), _coverage(at)])
    caption = "A hidden confounder and an instrument, 200 datasets of 2,000 rows, true effect 1"
    return Table(caption, ["Method", "Bias", "SD", "RMSE", "Coverage"], rows)


def ch01_nonlinear() -> Table:
    data = read("nonlinear").set_index(["n", "method"])
    names = {
        "OLS, linear terms": "Linear FWL",
        "OLS, spline terms": "FWL with spline terms",
        "DML-PLR, forest": "DML, random forest",
        "DML-PLR, boosting": "DML, boosted trees",
        "DML-PLR, cubic lasso": "DML, lasso on cubic terms",
        "DML-PLR, stack": "DML, the three stacked",
    }
    rows = []
    for method, name in names.items():
        cells = [name]
        for n in (1000, 4000):
            row = data.loc[(n, method)]
            cells += [number(2 + row["bias"]), share(row["coverage"])]
        rows.append(cells)
    datasets = int(data["datasets"].iloc[0])
    caption = (
        f"Estimates of an effect of 2 under nonlinear confounding, {datasets} datasets of each size"
    )
    head = ["Method", "Mean, n = 1,000", "Coverage", "Mean, n = 4,000", "Coverage"]
    return Table(caption, head, rows)


BASELINES = {
    "NaiveOLS": "No controls",
    "OLSWithControls": "OLS with controls",
    "IPWEstimator": "Weighting",
    "AugmentedIPW": "AIPW",
    "DML": "DML, forests",
}


def ch03_baselines() -> Table:
    data = read("baselines").query("gamma == 1").set_index("method")
    rows = [
        [
            name,
            signed(r["bias"], 3),
            number(r["rmse"], 3),
            share(r["coverage"]),
            r["bias_status"],
            r["coverage_status"],
            r["status"],
        ]
        for r, name in ((data.loc[method], name) for method, name in BASELINES.items())
    ]
    head = ["Method", "Bias", "RMSE", "Coverage", "Bias test", "Coverage test", "Status"]
    return Table("Five methods on 100 datasets, confounding strength 1", head, rows)


def ch03_confounding() -> Table:
    data = read("baselines").set_index(["method", "gamma"])
    strengths = (0.0, 0.5, 1.0, 1.5, 2.0)
    rows = [
        [
            name,
            *(
                f"{r['rmse']:.2f} ({share(r['coverage'])})"
                for r in (data.loc[(method, g)] for g in strengths)
            ),
        ]
        for method, name in BASELINES.items()
    ]
    caption = "RMSE (and coverage) by the strength of the confounding, 100 datasets each"
    return Table(caption, ["Method", "Strength 0", *(f"{g:g}" for g in strengths[1:])], rows)


def ch03_nuisance() -> Table:
    data = read("nuisance").replace({"RandomForest": "Random forest"})
    rows: list[list[str]] = []
    for design, title in (("linear", "Linear design"), ("nonlinear", "Nonlinear design")):
        rows.append([title])
        for _, r in data[data["design"] == design].iterrows():
            rows.append(
                [r["method"], signed(r["bias"], 3), number(r["rmse"], 3), share(r["coverage"])]
            )
    caption = "DML with four learners, 100 datasets of 1,000 rows and 10 controls"
    return Table(caption, ["Learner", "Bias", "RMSE", "Coverage"], rows)


def ch03_cate() -> Table:
    data = read("cate")
    rows = [
        [
            signed(r.x0, 0) if r.x0 else "0",
            number(r.truth),
            number(r.truth + r.bias),
            number(r.sd),
            share(r.coverage),
        ]
        for r in data.itertuples()
    ]
    caption = f"The effect at five values of the first control, {data['datasets'].iloc[0]} datasets"
    head = ["First control", "True effect", "Mean estimate", "SD", "Coverage"]
    return Table(caption, head, rows)


def ch03_runtime() -> Table:
    cost = read("runtime").set_index("method")["seconds_per_dataset"]
    names = {
        **BASELINES,
        "RandomForest": "Outcome regressions, forest, bootstrap",
        "XGBoost": "Outcome regressions, boosting, bootstrap",
    }
    rows = [
        [names[method], number(value, 2), f"{number(value / cost['OLSWithControls'], 0)}"]
        for method, value in cost.sort_values(kind="stable").items()
    ]
    caption = "Seconds per dataset of 2,000 rows and 10 controls, one thread"
    return Table(caption, ["Method", "Seconds", "OLS with controls = 1"], rows)


def seconds(value: float) -> str:
    if value < 0.01:
        return "under 0.01"
    return number(value, 2) if value < 10 else f"{value:.0f}"


def ch03_learner_runtime() -> Table:
    data = read("learner_runtime").set_index(["method", "n"])["seconds"].unstack()
    names = {
        "OLS": "One regression, for comparison",
        "ridge": "Ridge",
        "lasso": "Lasso, penalty by cross-validation",
        "boosting": "Boosting, early stopping",
        "forest": "Forest, 100 trees",
    }
    rows = [
        [name, *(seconds(data.loc[method, n]) for n in data.columns)]
        for method, name in names.items()
    ]
    caption = "Seconds for one DML fit with five folds and 10 controls, one thread"
    return Table(caption, ["Learner", *(f"{n:,} rows" for n in data.columns)], rows)


SHAPES = {
    "corner": "Corner",
    "same sign": "Same sign",
    "product": "Product",
    "three signs": "Three signs",
}


def ch03_shapes() -> Table:
    data = read("shapes").set_index(["n", "method", "shape"])
    methods = {
        1000: {
            "OLS, squares and products": "OLS, squares and products",
            "DML-PLR, boosting": "DML, boosting",
            "DML-PLR, patient boosting": "DML, patient boosting",
            "DML-PLR, patient boosting, best round": "DML, patient boosting, best round",
            "DML-PLR, boosting with products": "DML, boosting with products",
        },
        4000: {
            "OLS, spline terms": "OLS, spline terms",
            "OLS, squares and products": "OLS, squares and products",
            "DML-PLR, forest": "DML, forest",
            "DML-PLR, deep forest": "DML, forest of deep trees",
            "DML-PLR, boosting": "DML, boosting",
            "DML-PLR, patient boosting": "DML, patient boosting",
            "DML-PLR, patient boosting, best round": "DML, patient boosting, best round",
            "DML-PLR, ridge + boosting": "DML, ridge + boosting",
            "DML-PLR, boosting with products": "DML, boosting with products",
            "DML-PLR, ridge + boosting with products": "DML, ridge + boosting with products",
            "DML-PLR, stack": "DML, stack of the five learners",
        },
    }
    rows: list[list[str]] = []
    for n, names in methods.items():
        rows.append([f"{n:,} rows"])
        for method, name in names.items():
            rows.append(
                [name, *(rmse_and_coverage(data.loc[(n, method, shape)]) for shape in SHAPES)]
            )
    datasets = int(data["datasets"].iloc[0])
    caption = (
        f"RMSE (and coverage) by the shape of the interaction, {datasets} datasets each. The DML "
        "rows use the partially linear score"
    )
    return Table(caption, ["Method", *SHAPES.values()], rows)


def ch03_pension() -> Table:
    data = read("pension").set_index(["target", "method"]).loc["ate"]
    logit = read("pension_logit").query("target == 'ate' and terms == 'spline'").set_index("method")
    rows: list[list[str]] = []

    def row(name: str, estimate: float, se: float, low: float = 0, high: float = 0) -> None:
        cells = [1000 * x for x in (low, high)]
        spread = f"{cells[0]:,.0f} to {cells[1]:,.0f}" if low != high else "—"
        rows.append([name, f"{1000 * estimate:,.0f}", f"{1000 * se:,.0f}", spread])

    for method in ("No controls", "OLS, linear terms", "OLS, spline terms"):
        row(method, *data.loc[method, ["estimate", "se"]])
    for method in (
        "OLS, squares and products",
        "Lasso, double selection",
        "Matching, 4 neighbours",
    ):
        row(method, *data.loc[method, ["estimate", "se"]])
    for method, name in (
        ("Inverse propensity weighting", "Inverse propensity weighting"),
        ("AIPW, linear and logit", "AIPW"),
    ):
        row(f"{name}, linear terms", *data.loc[method, ["estimate", "se"]])
        row(f"{name}, spline terms", *logit.loc[method, ["estimate", "se"]])
    for family in ("DML-PLR", "DML-AIPW"):
        for learner in ("lasso", "forest", "boosting", "stack"):
            columns = ["estimate", "se", "lowest_split", "highest_split"]
            row(f"{family}, {learner}", *data.loc[f"{family}, {learner}", columns])
    caption = (
        "Effect of 401(k) eligibility on net financial assets in dollars, nine controls. DML: "
        "medians over 11 partitions, and the lowest and highest of them"
    )
    return Table(caption, ["Method", "Effect", "SE", "Partitions"], rows)


def ch03_participation() -> Table:
    data = read("participation").set_index("method")
    names = {
        "Regression, linear terms": "Regression on participation, linear terms",
        "DML without the instrument, forest": "DML-PLR on participation, forest",
        "DML without the instrument, boosting": "DML-PLR on participation, boosting",
        "Two-stage least squares, linear terms": "Two-stage least squares, linear terms",
        "Two-stage least squares, squares and products": "Two-stage least squares, squares and products",
        "DML with the instrument, forest": "Ratio of DML-PLR slopes, forest",
        "DML with the instrument, boosting": "Ratio of DML-PLR slopes, boosting",
        "DML for the compliers, forest": "Ratio of DML-AIPW effects, forest",
        "DML for the compliers, boosting": "Ratio of DML-AIPW effects, boosting",
    }
    rows: list[list[str]] = []
    for heading, kept in (("Without the instrument", "without|Regression"), ("With it", "")):
        rows.append([heading])
        for method, name in names.items():
            if bool(re.search("without|Regression", method)) == bool(kept):
                at = data.loc[method]
                low, high = at["lowest_split"], at["highest_split"]
                spread = f"{low:,.0f} to {high:,.0f}" if low != high else "—"
                rows.append([name, f"{at['estimate']:,.0f}", f"{at['se']:,.0f}", spread])
    caption = (
        "Effect of taking part in a 401(k) plan on net financial assets in dollars. DML: medians "
        "over 11 partitions, and the lowest and highest of them"
    )
    return Table(caption, ["Method", "Effect", "SE", "Partitions"], rows)


def ch03_nsw() -> Table:
    data = read("nsw").set_index(["group", "method"])
    slopes = [
        *("No controls", "OLS, linear terms", "OLS, spline terms", "OLS, squares and products"),
        *("Lasso, double selection", "DML-PLR, lasso", "DML-PLR, forest", "DML-PLR, boosting"),
        "DML-PLR, stack",
    ]
    averages = [
        *("Matching, 4 neighbours", "Inverse propensity weighting", "AIPW, linear and logit"),
        *("DML-AIPW, lasso", "DML-AIPW, forest", "DML-AIPW, boosting", "DML-AIPW, stack"),
    ]
    rows: list[list[str]] = []
    for title, methods in (("Slopes", slopes), ("Averages over the trained men", averages)):
        rows.append([title])
        for method in methods:
            cells = [data.loc[(g, method)] for g in ("experiment", "PSID", "CPS")]
            rows.append([method, *(with_error(c["estimate"], c["se"]) for c in cells)])
    caption = (
        "Effect of the training programme on earnings in 1978, in dollars (standard error), by the "
        "control group"
    )
    return Table(caption, ["Method", "Randomized", "PSID", "CPS"], rows)


def ch04_retail() -> Table:
    data = read("retail").set_index(["brand", "method"])
    rows = []
    for method in data.loc[False].index:
        cells = [
            data.loc[(brand, method)] for brand in (False, True) if (brand, method) in data.index
        ]
        slopes = [f"{number(c['slope'])} ({c['se_two_way']:.2f})" for c in cells]
        rows.append([method, *slopes, *["—"] * (2 - len(slopes))])
    caption = "Slope of log sales on log price, with its two-way standard error, 28,947 rows"
    return Table(caption, ["Method", "Original controls", "And brand"], rows)


def ch04_gasoline() -> Table:
    data = read("gasoline").set_index(["controls", "method"])
    names = {
        "No controls": "Price alone",
        "OLS, linear terms": "OLS, linear terms",
        "OLS, squares and products": "OLS, squares and products",
        "DML-PLR, lasso": "DML, lasso",
        "DML-PLR, forest of the listing": "DML, the listing's forest",
        "DML-PLR, boosting": "DML, boosted trees",
        "DML-PLR, stack": "DML, stack",
    }
    rows = []
    for method, name in names.items():
        without, with_oil = (data.loc[(c, method)] for c in ("without oil", "with oil"))
        cells = [signed(without["bias"]), share(without["coverage"])]
        if method == "No controls":
            cells += ["—"] * 3
        else:
            cells += [signed(with_oil["bias"]), number(with_oil["sd"]), share(with_oil["coverage"])]
        rows.append([name, *cells])
    caption = (
        f"The simulated elasticity of −0.35, {int(data['datasets'].iloc[0])} datasets of 5,000 rows"
    )
    head = ["Method", "Bias, no oil", "Coverage", "Bias, with oil", "SD", "Coverage"]
    return Table(caption, head, rows)


def ch06_rolling() -> Table:
    data = read("rolling")
    means = data.groupby("method", sort=False).agg(
        {"bias": "mean", "rmse": lambda r: (r**2).mean() ** 0.5, "coverage": "mean"}
    )
    names = {
        "one regression": "One regression, all periods",
        "regression": "Regression by window",
        "DML, ridge": "DML by window, ridge, forward folds",
        "DML, boosting": "DML by window, boosting, forward folds",
        "DML, no early stop": "DML by window, no early stop, forward folds",
        "DML, boosting, two-sided": "DML by window, boosting, two-sided folds",
        "DML, no early stop, two-sided": "DML by window, no early stop, two-sided folds",
        "DML, random folds": "DML by window, boosting, random folds",
        "DML, learned once": "DML learned once, boosting, slope by window",
    }
    rows = [
        [name, signed(r["bias"]), number(r["rmse"]), share(r["coverage"])]
        for r, name in ((means.loc[method], name) for method, name in names.items())
    ]
    caption = (
        f"An effect that rises from 0.5 to 2.5, estimated in {data['center'].nunique()} windows "
        f"of 300 periods, {int(data['datasets'].iloc[0])} series"
    )
    return Table(caption, ["Method", "Bias", "RMSE", "Coverage"], rows)


def _periods(data: pd.DataFrame, methods: dict[str, str]) -> list[list[str]]:
    """One row per method: bias and coverage for the effect of each period's treatment."""
    cells = data.set_index(["method", "period"])
    return [
        [
            name,
            *(f(cells.loc[(method, k)]) for k in (1, 2, 3) for f in (_bias, _coverage)),
        ]
        for method, name in methods.items()
    ]


def ch06_dynamics() -> Table:
    data = read("dynamics")
    names = {
        "All treatments, no controls": "Regression, no controls",
        "All treatments, first state": "Regression, first state",
        "All treatments, every state": "Regression, every state",
        "Linear g-estimation": "Linear g-estimation",
        "Dynamic DML, ridge": "DynamicGEstimationDML, ridge",
        "DynamicDML of EconML, ridge": "DynamicDML of EconML, ridge",
    }
    head = ["Method"]
    for period, truth in ((1, "2.2"), (2, "2.9"), (3, "1.5")):
        head += [f"Period {period} ({truth}): bias", "Coverage"]
    caption = f"Effects of three treatments, {int(data['datasets'].iloc[0])} datasets"
    return Table(caption, head, _periods(data, names))


def ch07_macro() -> Table:
    data = read("macro").set_index(["confounding", "method"])
    rows: list[list[str]] = [["Regressions"]]

    def row(name: str, method: str) -> None:
        cells = [data.loc[(confounding, method)] for confounding in ("linear", "joint")]
        rows.append([name, *(f(c) for c in cells for f in (_bias, _coverage))])

    for method, name in (
        ("OLS, history", "OLS"),
        ("OLS, spline terms of the history", "OLS, spline terms"),
        ("OLS, squares and products of the history", "OLS, squares and products"),
        ("Lasso, double selection", "Lasso, double selection"),
    ):
        row(name, method)
    for folds in ("shuffled", "two-sided", "forward"):
        rows.append([f"DML, {folds} folds"])
        for learner in ("lasso", "boosting", "stack"):
            row(learner.capitalize(), f"DML, {folds} folds, {learner}")
    caption = (
        f"A planted effect of 1 on 202 real quarters, {int(data['datasets'].iloc[0])} draws. "
        "Controls: the last quarter of every series, and the current macro series"
    )
    head = ["Method", "Linear: bias", "Coverage", "Joint: bias", "Coverage"]
    return Table(caption, head, rows)


def ch07_responses() -> Table:
    data = read("macro_responses").set_index(["method", "horizon"])
    horizons = (1, 4, 8, 12)
    rows = []
    for method in read("macro_responses")["method"].unique():
        cells = [data.loc[(method, h)] for h in horizons]
        name = method.replace("DML local projection", "DML projection")
        rows.append([name, *(f"{signed(c['estimate'])} ({c['se']:.2f})" for c in cells)])
    caption = (
        "Change of unemployment, in points, after a rise of the bill rate by one point "
        "(standard error)"
    )
    head = ["Method", "1 quarter later", "4 quarters", "8 quarters", "12 quarters"]
    return Table(caption, head, rows)


def ch09_recipes() -> Table:
    data = read("effects").set_index(["recipe", "design"])
    names = {
        "One effect for all": "One effect for all (mean of the AIPW signal)",
        "S-learner": "S-learner",
        "T-learner": "T-learner",
        "X-learner": "X-learner",
        "DR-learner": "DR-learner",
        "R-learner": "R-learner",
        "Causal forest": "Causal forest (EconML)",
        "Line through the AIPW signal": "Regression of the AIPW signal",
    }
    rows = [
        [name, *(number(data.loc[(r, d), "error"]) for d in ("varying effect", "interaction"))]
        for r, name in names.items()
    ]
    caption = (
        f"Root mean squared error of the estimated effect function, {int(data['datasets'].iloc[0])} "
        "datasets of 2,000 rows"
    )
    return Table(caption, ["Estimator", "Effect varies", "Effect is constant"], rows)


def ch08_regressions() -> Table:
    data = read("pricing").set_index(["controls", "effects", "method"])
    cells = [data.loc[controls] for controls in ("lag, macro", "lag, firm, macro")]
    groups = {
        "Least squares": {
            ("individual", "Pooled OLS, linear terms"): "No product effects",
            ("individual", "First differences, linear terms"): "First differences",
            ("individual", "Unit effects, linear terms"): "Product effects",
            ("twoway", "Unit and period effects, linear terms"): "Product and month effects",
            ("individual", "Unit effects, cubic terms"): "Product effects, cubic dictionary",
        },
        "PanelDML, product effects, cubic dictionary": {
            ("individual", "PanelDML, a penalty for each model"): "A penalty for each model",
            ("individual", "PanelDML, penalty 100 for both"): "One penalty (100) for both",
        },
    }

    def covered(row: pd.Series) -> str:
        return f"{row['coverage'] * row['datasets']:.0f}"

    rows: list[list[str]] = []
    for heading, methods in groups.items():
        rows.append([heading])
        for key, name in methods.items():
            rows.append(
                [name, *(show(c.loc[key]) for c in cells for show in (_bias3, _rmse3, covered))]
            )
    head = ["Method", "Lag, macro: bias", "RMSE", "Covered", "All ten: bias", "RMSE", "Covered"]
    panels = int(data["datasets"].iloc[0])
    caption = f"Ordinary panel regressions and PanelDML on the same {panels} panels"
    return Table(caption, head, rows)


def ch08_rise() -> Table:
    data = read("pricing_rise")

    def of(share: float, panels: float) -> str:
        return f"{share * panels:.0f}"

    rows = [
        [
            signed(r["effect"], 1),
            signed(r["bias"], 3),
            of(r["coverage"], r["panels"]),
            number(r["rise"]),
            of(1, r["near: panels"]),
            signed(r["near: bias"], 3),
            of(r["near: coverage"], r["near: panels"]),
        ]
        for _, r in data.iterrows()
    ]
    caption = (
        "PanelDML with a penalty for each model and all ten controls, "
        f"{int(data['panels'].iloc[0])} panels for each true effect. Rise: by how much the "
        "estimate grows when the treatment is added to the outcome once. Near 1: within 0.1"
    )
    near = [f"Near 1: {name}" for name in ("panels", "bias", "covered")]
    head = ["True effect", "Bias", "Covered", "Mean rise", *near]
    return Table(caption, head, rows)


def ch09_insurance() -> Table:
    data = read("insurance")
    titles = {
        "moderate": "Moderate generator: one effect for all products",
        "full": "Full generator: the effect differs by product and period",
    }
    rows: list[list[str]] = []
    for realism, title in titles.items():
        rows.append([title])
        for _, r in data[data["realism"] == realism].iterrows():
            columns = ["rmse", "level_error", "spread", "true_spread"]
            rows.append([r["method"], *(number(r[c]) for c in columns)])
    caption = (
        f"Distance from the true direct effect, months 90 to 119, {int(data['datasets'].iloc[0])} "
        "draws"
    )
    head = ["Method", "RMSE", "Error of the mean", "Spread of estimates", "True spread"]
    return Table(caption, head, rows)


def ch10_repeated() -> Table:
    data = read("retention").set_index(["design", "treatment", "method"])
    titles = {
        "as printed": "As above: no control moves both treatment and outcome",
        "confounded": "With the first control in the outcome as well",
    }
    names = {
        "No controls": "Regression without controls",
        "Regression": "Regression with controls",
        "Pipeline": "DML pipeline",
    }
    rows: list[list[str]] = []
    for design, title in titles.items():
        rows.append([title])
        for method, name in names.items():
            cells = [data.loc[(design, treatment, method)] for treatment in ("price", "offer")]
            rows.append(
                [
                    name,
                    *(
                        f
                        for c in cells
                        for f in (signed(c["bias"], 3), number(c["sd"], 3), share(c["coverage"]))
                    ),
                ]
            )
    head = ["Method", "Price: bias", "SD", "Coverage", "Offer: bias", "SD", "Coverage"]
    caption = f"The two retention studies on {int(data['datasets'].iloc[0]):,} datasets each"
    return Table(caption, head, rows)


def appendix_speed() -> Table:
    def two(value: float) -> str:  # two significant digits
        return f"{float(f'{value:.2g}'):,g}"

    names = {
        "series": "A series with feedback, 600 periods, period by period",
        "plr_small": "Partialling out, 200 rows",
        "plr_large": "Partialling out, 20,000 rows",
        "hac": "HAC standard error of a mean, 50,000 periods",
        "forests": "The AIPW listing below, forests, 2,000 rows",
    }
    data = 1000 * read("speed").pivot(index="task", columns="language", values="seconds")
    rows = []
    for task, name in names.items():
        python, julia = data.loc[task, "Python"], data.loc[task, "Julia"]
        rows.append([name, two(python), two(julia), two(python / julia)])
    caption = "Milliseconds for the same work, one thread each"
    return Table(caption, ["Work", "Python", "Julia", "Python / Julia"], rows)


TABLES: dict[str, tuple[Callable[[], Table], list[str]]] = {
    "ch01_nonlinear": (
        ch01_nonlinear,
        ["chapters/chapter_01.tex", f"{WEB}/chapter01-fwl-potential-outcomes.mdx"],
    ),
    "ch02_learners": (ch02_learners, CHAPTER_2),
    "ch02_sizes": (ch02_sizes, CHAPTER_2),
    "ch02_splitting": (ch02_splitting, CHAPTER_2),
    "ch02_instrument": (ch02_instrument, CHAPTER_2),
    "ch03_baselines": (ch03_baselines, CHAPTER_3),
    "ch03_confounding": (ch03_confounding, CHAPTER_3),
    "ch03_nuisance": (ch03_nuisance, CHAPTER_3),
    "ch03_cate": (ch03_cate, CHAPTER_3),
    "ch03_runtime": (ch03_runtime, CHAPTER_3),
    "ch03_learner_runtime": (ch03_learner_runtime, CHAPTER_3),
    "ch03_designs": (ch03_designs, CHAPTER_3),
    "ch03_designs_coverage": (ch03_designs_coverage, CHAPTER_3),
    "ch03_shapes": (ch03_shapes, [*CHAPTER_3, f"{GUIDES}/comparing_methods.rst"]),
    "ch03_pension": (ch03_pension, CHAPTER_3),
    "ch03_participation": (ch03_participation, CHAPTER_3),
    "ch03_nsw": (ch03_nsw, CHAPTER_3),
    "ch04_retail": (ch04_retail, CHAPTER_4),
    "ch04_gasoline": (ch04_gasoline, CHAPTER_4),
    "ch05_interval": (ch05_interval, [*CHAPTER_5, f"{GUIDES}/time_series_dml.rst"]),
    "ch05_folds": (ch05_folds, CHAPTER_5),
    "ch05_slow": (ch05_slow, CHAPTER_5),
    "ch05_designs": (ch05_designs, CHAPTER_5),
    "ch05_designs_coverage": (ch05_designs_coverage, CHAPTER_5),
    "ch05_responses": (ch05_responses, CHAPTER_5),
    "ch05_horizons": (ch05_horizons, CHAPTER_5),
    "ch06_rolling": (ch06_rolling, [*CHAPTER_6, f"{GUIDES}/time_series_dml.rst"]),
    "ch06_panel": (ch06_panel, CHAPTER_6),
    "ch06_joint": (ch06_joint, CHAPTER_6),
    "ch06_dynamics": (ch06_dynamics, CHAPTER_6),
    "ch07_macro": (ch07_macro, CHAPTER_7),
    "ch07_responses": (ch07_responses, CHAPTER_7),
    "ch08_regressions": (ch08_regressions, CHAPTER_8),
    "ch08_rise": (ch08_rise, CHAPTER_8),
    "ch09_recipes": (ch09_recipes, CHAPTER_9),
    "ch09_insurance": (ch09_insurance, CHAPTER_9),
    "ch10_repeated": (ch10_repeated, CHAPTER_10),
    "appendix_speed": (appendix_speed, ["chapters/appendix_a.tex"]),  # no web edition
    "guide_cross_section": (guide_cross_section, [f"{GUIDES}/comparing_methods.rst"]),
    "guide_time_series": (guide_time_series, [f"{GUIDES}/comparing_methods.rst"]),
}


# --------------------------------------------------------------------------- the notations


def latex(name: str, table: Table) -> str:
    def cell(text: str) -> str:
        text = text.replace("%", r"\%").replace("&", r"\&").replace("—", "---")
        text = re.sub(r"\bn = ([\d,]+)", lambda m: f"$n={m.group(1).replace(',', '{,}')}$", text)
        return re.sub(
            r"(?<![\w$])([−+])(\d+(?:,\d{3})*(?:\.\d+)?)",
            lambda m: f"${m.group(1).replace('−', '-')}{m.group(2)}$",
            text,
        )

    def head(text: str) -> str:
        """A long column head on two lines: broken after a colon, or near the middle."""
        if len(text) <= 12 or " " not in text:
            return cell(text)
        middle = len(text) / 2
        breaks = [m.start() for m in re.finditer(": " if ": " in text else " ", text)]
        at = min(breaks, key=lambda i: abs(i - middle))
        first, second = text[:at].rstrip(":"), text[at:].lstrip(": ")
        return rf"\shortstack[r]{{{cell(first)}\\{cell(second)}}}"

    spec = "@{}l" + "r" * (len(table.head) - 1) + "@{}"
    lines = [
        " & ".join(cell(c) for c in row) + r" \\"
        if len(row) > 1
        else rf"\multicolumn{{{len(table.head)}}}{{@{{}}l}}{{\textit{{{cell(row[0])}}}}} \\"
        for row in table.rows
    ]
    return "\n".join(
        [
            r"\begin{table}[htbp]",
            r"\centering",
            rf"\caption{{{cell(table.caption)}}}",
            rf"\label{{tab:{name}}}",
            r"\small",
            r"\setlength{\tabcolsep}{4pt}",
            rf"\begin{{tabular}}{{{spec}}}",
            r"\toprule",
            " & ".join([cell(table.head[0]), *map(head, table.head[1:])]) + r" \\",
            r"\midrule",
            *lines,
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table}",
        ]
    )


def markdown(_: str, table: Table) -> str:
    def row(cells: Sequence[str]) -> str:
        if len(cells) == 1:
            return f"| *{cells[0]}* |" + " |" * (len(table.head) - 1)
        return "| " + " | ".join(cells) + " |"

    rule = "|---|" + "---:|" * (len(table.head) - 1)
    return "\n".join(
        [f"**{table.caption}**", "", row(table.head), rule, *(row(r) for r in table.rows)]
    )


def restructured(_: str, table: Table) -> str:
    lines = [f".. list-table:: {table.caption}", "   :header-rows: 1", ""]
    for cells in (table.head, *table.rows):
        if len(cells) == 1:
            cells = [f"*{cells[0]}*", *[""] * (len(table.head) - 1)]
        lines += [f"   {'* -' if i == 0 else '  -'} {c}" for i, c in enumerate(cells)]
    return "\n".join(lines)


NOTATION = {
    ".tex": ("% begin table: {}", "% end table: {}", latex),
    ".mdx": ("{{/* begin table: {} */}}", "{{/* end table: {} */}}", markdown),
    ".rst": (".. begin table: {}", ".. end table: {}", restructured),
}


def updated(path: str, text: str) -> str:
    """The text of a file with every table in it rendered anew."""
    begin, end, render = NOTATION[Path(path).suffix]
    for name, (build, places) in TABLES.items():
        if path in places:
            first, last = begin.format(name), end.format(name)
            pattern = re.compile(re.escape(first) + r"\n.*?" + re.escape(last), re.DOTALL)
            if len(pattern.findall(text)) != 1:
                raise ValueError(f"{path} needs the markers of {name} exactly once")
            block = f"{first}\n\n{render(name, build())}\n\n{last}"
            if path.endswith(".tex"):
                block = f"{first}\n{render(name, build())}\n{last}"
            start, end_of = pattern.search(text).span()
            text = text[:start] + block + text[end_of:]
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = []
    for path in sorted({p for _, places in TABLES.values() for p in places}):
        text = (ROOT / path).read_text(encoding="utf-8")
        new = updated(path, text)
        if new != text:
            stale.append(path)
            if not args.check:
                (ROOT / path).write_text(new, encoding="utf-8")
    print("\n".join(stale) or "every table is up to date")
    return 1 if args.check and stale else 0


if __name__ == "__main__":
    raise SystemExit(main())
