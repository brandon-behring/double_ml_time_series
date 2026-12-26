"""The method comparison: protocol, driver, draws, report, printed tables and figures agree."""

import hashlib
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

from dml_ts.validation.comparison_designs import CROSS_SECTION

pytestmark = pytest.mark.tier1

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "docs/audits/2026-12-23_method_comparison"
PROTOCOL = ROOT / "docs/plans/active/2026-12-23_method_comparison_protocol.md"
REVIEW = ROOT / "docs/audits/2026-11-22_mathematical_review"
WEB = ROOT / "web/src/content/chapters"


def script(name: str):
    """A script of the study as a module. Its name is unique: other studies have a run.py too."""
    spec = importlib.util.spec_from_file_location(f"method_comparison_{name}", STUDY / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def run():
    return script("run")


@pytest.fixture(scope="module")
def draws():
    return pd.read_csv(STUDY / "draws.csv.gz")


def test_the_driver_runs_the_configuration_of_the_protocol(run):
    block = re.search(r"```json\n(.*?)\n```", PROTOCOL.read_text(), flags=re.DOTALL)
    assert block is not None
    assert json.loads(block.group(1)) == run.CONFIG


def test_the_report_checks_the_predictions_of_the_protocol():
    """Every statement of section 7 is a string of the report script, up to its line breaks."""
    section = PROTOCOL.read_text().split("## 7. Predictions")[1].split("**What I had seen")[0]
    listed = re.findall(r"^- \*\*(\w+)\.\*\* (.+)$", section, flags=re.MULTILINE)
    assert len(listed) == 23
    source = re.sub(r'"\s+"', "", (STUDY / "report.py").read_text())
    for number, statement in listed:
        if number not in ("7", "15"):  # these two are composed from parts
            assert f'"{number}",' in source
            assert statement in source, number


def test_every_cell_names_a_design(run):
    for family, design, n, folds in run.CONFIG["cells"]:
        assert design in run.FAMILIES[family]
        assert n > 0 and folds >= 2


def test_the_draws_are_those_of_the_recorded_run(run, draws):
    record = json.loads((STUDY / "provenance.json").read_text())
    digest = hashlib.sha256((STUDY / "draws.csv.gz").read_bytes()).hexdigest()
    assert digest == record["sha256"]["draws.csv.gz"]
    assert record["config"] == run.CONFIG

    cells = draws.groupby(["family", "design", "n", "folds"])["replication"]
    expected = run.CONFIG["replications"]
    assert sorted(cells.groups) == sorted(tuple(c) for c in run.CONFIG["cells"])
    assert (cells.nunique() == expected).all()
    row = ["family", "design", "n", "folds", "replication", "at", "method"]
    assert not draws.duplicated(row).any()
    assert draws["estimate"].notna().all()  # no fit failed


def test_the_summary_and_the_verdicts_follow_from_the_draws(draws):
    """The report itself takes longer: test_method_comparison_replay.py writes it again."""
    report = script("report")
    summary = report.summarize(draws)
    stored = pd.read_csv(STUDY / "summary.csv")
    pd.testing.assert_frame_equal(summary, stored, rtol=1e-5, check_dtype=False)
    assert [held for _, _, held, _ in report.predictions(summary)] == [True] * 23


def test_every_printed_table_follows_from_the_archive():
    tables = script("tables")
    for path in sorted({p for _, places in tables.TABLES.values() for p in places}):
        text = (ROOT / path).read_text(encoding="utf-8")
        assert tables.updated(path, text) == text, f"{path}: run tables.py"


def test_every_small_study_is_stored_with_its_record():
    source = (STUDY / "chapter_studies.py").read_text()
    listed = re.search(r"^EVERY = \((.*?)^\)", source, flags=re.DOTALL | re.MULTILINE).group(1)
    record = json.loads((STUDY / "chapter_studies.json").read_text())
    assert set(record) == set(re.findall(r"\w+", listed))
    for name in record:
        assert len(pd.read_csv(STUDY / f"{name}.csv")), name


def test_every_figure_exists_for_print_and_web_and_is_used_in_both():
    source = (STUDY / "figures.py").read_text()
    names = set(re.findall(r"^def (ch\d\d_\w+)\(\) -> Figure:", source, flags=re.MULTILINE))
    assert len(names) == 7
    assert {p.stem for p in (ROOT / "figures").glob("*.pdf")} == names
    assert {p.stem for p in (ROOT / "web/public/figures").glob("ch*.svg")} == names

    for name in names:
        chapter = name[2:4]
        printed = (ROOT / f"chapters/chapter_{chapter}.tex").read_text()
        [page] = WEB.glob(f"chapter{chapter}-*.mdx")
        assert printed.count(f"{{figures/{name}.pdf}}") == 1, name
        assert printed.count(rf"\Cref{{fig:{name}}}") >= 1, name
        assert page.read_text().count(f'src="/figures/{name}.svg"') == 1, name


def test_figures_on_one_page_share_no_ids_but_letters():
    """Two figures are inlined into the same HTML page, where an id must mean one thing."""
    seen: dict[str, tuple[str, str]] = {}
    for path in sorted((ROOT / "web/public/figures").glob("ch*.svg")):
        svg = path.read_text()
        assert "<style" not in svg, path.name
        for element in re.findall(r'<(?:path|clipPath|marker|g)\b[^>]*\bid="[^"]+"[^>]*>', svg):
            name = re.search(r'\bid="([^"]+)"', element).group(1)
            page = path.name[:4]
            other = seen.setdefault(f"{page} {name}", (path.name, element))
            assert other[0] == path.name or other[1] == element, (path.name, name)


def prose(chapter: int) -> dict[str, str]:
    """Both editions of a chapter as one line of text, without the markup of commands and formulas."""
    pages = {}
    for pattern in (f"chapters/chapter_{chapter:02d}.tex", f"{WEB}/chapter{chapter:02d}-*.mdx"):
        (page,) = ROOT.glob(pattern.removeprefix(f"{ROOT}/"))
        text = re.sub(
            r"\\(?:texttt|emph|textbf)\{([^}]*)\}", r"\1", page.read_text(encoding="utf-8")
        )
        pages[page.name] = " ".join(re.sub(r"\\\(|\\\)|\\(?=%)|[$`*]", "", text).split())
    return pages


def quoted_from_the_review() -> list[str]:
    """Chapter 5's sentences on two-sided folds and on the interval, from the study of 22 November."""
    review = pd.read_csv(REVIEW / "summary.csv")
    review = review.set_index(["study", "design", "n", "variant"]).sort_index()

    def two_sided_less_forward(study: str, column: str) -> pd.Series:
        by_folds = review.loc[study, column].abs().unstack("variant")
        return by_folds["two_sided_gap2"] - by_folds["forward_gap0"]

    more = two_sided_less_forward("refute_f3", "bias")
    assert len(more) == 24
    assert sum("feedback" in design for design, _ in more.index) == 12
    points = 100 * two_sided_less_forward("refute_f3", "coverage_nw")
    lacks_a_lag = {"C_feedback_confounded", "E3_incomplete_rho95"}
    assert set(points.nsmallest(6).index.get_level_values("design")) == lacks_a_lag
    trees = 100 * two_sided_less_forward("refute_f3_trees", "coverage_nw")
    assert len(trees) == 7 and trees.max() < 0
    assert two_sided_less_forward("refute_f3_trees", "sd").max() < 0
    assert two_sided_less_forward("refute_f3_trees", "bias").min() > -0.0015

    schemes = review.loc["refute_f3"]
    rmse = schemes["rmse"].unstack("variant")
    five, ten = (
        100 * (rmse[f"neighbours_out_k{folds}"] / rmse["two_sided_gap2"] - 1) for folds in (5, 10)
    )
    assert five.min() > 0 and ten.min() > -12
    fits = review.loc["refute_f4"].xs("fitted", level="variant")
    wider = (100 * (fits["width_prewhite"] / fits["width_nw"] - 1)).unstack("n")
    no_need = ["rho_u=0.0,rho_e=0.0", "rho_u=0.95,rho_e=0.0"]
    assert wider.loc[no_need].abs().max(axis=None) < 0.5
    lost = 100 * (fits["coverage_nw"] - fits["coverage_prewhite"]).loc[no_need]
    assert lost.min() >= 0
    strong, extreme = (wider.loc[f"rho_u={r},rho_e={r}"] for r in (0.8, 0.95))
    assert 60 < extreme.min() < 100 * 2 / 3 < extreme.max() < 75
    long = fits.loc[("rho_u=0.8,rho_e=0.8", 500)]
    rescued = fits.loc["rho_u=0.95,rho_e=0.95", "coverage_prewhite"]

    current, full = (schemes.loc[(f"E{d}_rho95", 500)] for d in ("3_incomplete", "_complete"))
    before, after, both = (
        current.loc["forward_gap0"],
        full.loc["forward_gap0"],
        full.loc["two_sided_gap2"],
    )
    return [
        "and rounded up, meets it with four folds or more: it leaves out the neighbouring blocks,",
        "with ridge regressions and a gap of two dates, the bias exceeded that of forward folds by "
        f"at most {more.max():.3f} in 24 settings. In "
        "half of them the treatment responds to the last outcome. With five folds, the default, a "
        "gap of one block instead of two dates raised the RMSE in all 24, by up to "
        f"{five.max():.0f}%. Ten folds with such a gap stayed within {ten.max():.0f}% of five "
        "folds with a gap of two dates.",
        f"In {(points > 0).sum()} of the 24 it covered more often than with forward folds, by up to "
        f"{points.max():.0f} points. In {(points < 0).sum()} it covered less often, by up to "
        f"{-points.min():.0f} points, most of all where the controls lack a lag.",
        f"it covered less often in all seven settings, by up to {-trees.min():.0f} points: the "
        "estimates spread less, and their bias stays or grows.",
        "The mean widths of the two intervals then differ by less than half a percent, and "
        f"prewhitening lowers the coverage by at most {lost.max():.1f} points.",
        "With a coefficient of 0.8 in both noises and 500 dates the coverage rises from "
        f"{long['coverage_nw']:.0%} to {long['coverage_prewhite']:.0%}, and the interval is "
        f"{strong[500]:.0f}% wider. With 200 and 100 dates it is {strong[200]:.0f}% and "
        f"{strong[100]:.0f}% wider.",
        "With 0.95 the interval is wider by two thirds, and still covers in only "
        f"{rescued.min():.0%} to {rescued.max():.0%}.",
        "With the current covariates as controls the default interval covers in "
        f"{before['coverage_nw']:.0%}, and the RMSE is {before['rmse']:.2f}. With the last outcome, "
        f"treatment and covariates beside them it covers in {after['coverage_nw']:.0%}, and the "
        f"RMSE is {after['rmse']:.2f}. With two-sided folds as well, it covers in "
        f"{both['coverage_nw']:.0%}.",
    ]


def quoted_in_the_chapters() -> dict[int, list[str]]:
    """Sentences that quote a small study, with the numbers taken from its file."""
    data = pd.read_csv(STUDY / "quoted.csv").set_index(["place", "case"])
    trees = pd.read_csv(STUDY / "nonlinear.csv").set_index(["n", "method"])["bias"]
    whole = pd.read_csv(STUDY / "summary.csv").set_index(["design", "n", "method"]).sort_index()
    shapes = pd.read_csv(STUDY / "shapes.csv").set_index(["n", "method", "shape"]).sort_index()
    ahead = (
        pd.read_csv(STUDY / "horizons.csv").set_index(["design", "method", "horizon"]).sort_index()
    )

    cube = data.loc["Chapter 1, without the cube", "bias"]
    terms = data.loc["Chapter 2, regression on linear terms", "bias"]
    near = data.loc["Chapter 2, matching"]
    overlap = data.loc["Chapter 3, weak overlap", "rmse"]
    hac = data.loc["Chapter 5, HAC"]
    drops = data.loc["Chapter 5, double selection", "bias"]
    firm = data.loc["Chapter 7, firm and macro controls"]
    missing = data.loc["Chapter 7, 600 months, one model without the rate", ["bias", "rmse"]]
    long = data.loc["Exercise 7.3, 600 months"]

    patience = pd.read_csv(STUDY / "patience.csv")
    patience["method"] = patience["method"].str.removeprefix("DML-AIPW, ")
    patience = patience.set_index(["n", "design", "method"]).sort_index()
    covers, exact = patience["coverage"], patience["rmse"]
    patience = exact.map("{:.2f}".format)
    linear, narrow = patience[1000, "linear"], patience[1000, "weak overlap"]
    alike, product = patience[4000, "same sign"], patience[4000, "product"]
    stacks = whole.loc[("smooth", 1000), "bias"]
    raw = shapes.loc[(4000, "No controls"), "bias"]
    assert f"{raw['same sign']:.2f}" == f"{raw['three signs']:.2f}"
    windows = pd.read_csv(STUDY / "rolling.csv").groupby("method")["bias"].mean()
    late = windows["DML, boosting"] - windows["DML, boosting, effect of its scored rows"]
    recipes = pd.read_csv(STUDY / "effects.csv").set_index(["design", "recipe"])["error"]
    left = recipes["varying effect"]

    trees_4000 = shapes.loc[(4000, "DML-PLR, boosting"), "rmse"]
    longer = shapes.loc[(4000, "DML-PLR, patient boosting")]
    best = shapes.loc[(4000, "DML-PLR, patient boosting, best round"), "rmse"]
    best_round = "patient boosting, best round"
    binary = [design for design in CROSS_SECTION if (1000, design, best_round) in covers.index]
    covers_less = [d for d in binary if covers[1000, d, best_round] < covers[1000, d, "boosting"]]
    assert (len(covers_less), len(binary)) == (4, 6)
    partial = {
        d: [exact[1000, d, f"DML-PLR, {k}"] for k in ("boosting", "patient boosting")]
        for d in ("linear", "weak overlap")
    }
    deep = shapes.loc[(4000, "DML-PLR, deep forest"), "rmse"]
    augmented = shapes.loc[(4000, "DML-AIPW, boosting with products"), "coverage"]
    signs = shapes.xs((4000, "three signs"), level=["n", "shape"])["bias"]
    with_products = shapes.loc[(4000, "DML-PLR, boosting with products")]
    assert f"{with_products.loc['product', 'rmse']:.2f}" == (
        f"{with_products.loc['same sign', 'rmse']:.2f}"
    )
    assert f"{with_products.loc['product', 'coverage']:.0%}" == (
        f"{with_products.loc['same sign', 'coverage']:.0%}"
    )
    assert shapes.xs((4000, "three signs"), level=["n", "shape"])["coverage"].max() == 0

    def share(row: pd.Series) -> str:
        return f"{100 * row['covered'] / row['draws']:.0f}%"

    behind = {}
    for folds in ("DML, two-sided folds, lasso", "DML local projection, lasso"):
        ratio = (
            ahead.loc[("linear", folds), "rmse"] / ahead.loc[("linear", "Local projection"), "rmse"]
        )
        behind[folds] = [f"{100 * (r - 1):.0f}%" for r in (ratio.min(), ratio.max())]
    persistent = data.loc["Chapter 5, persistent series", "rmse"]
    other_trees = {
        k: [f"{persistent[f'{f} folds, {k}']:.2f}" for f in ("shuffled", "two-sided", "forward")]
        for k in ("patient boosting", "deep forest")
    }
    speeds, no_effect = (
        pd.read_csv(STUDY / f"{name}.csv")
        .set_index(["method", "persistence", "sd_controls"])
        .sort_index()
        for name in ("slow", "slow_zero")
    )

    def of_trees(
        folds: str, persistence: float, sd: float, rows: pd.DataFrame = speeds
    ) -> tuple[list[str], list[str]]:
        """RMSE and coverage of boosting as set, and with 1,000 trees."""
        cells = [
            rows.loc[(f"DML, {folds} folds, {k}", persistence, sd)]
            for k in ("boosting", "1,000 boosted trees")
        ]
        return [f"{c['rmse']:.2f}" for c in cells], [f"{c['coverage']:.0%}" for c in cells]

    wide, _ = of_trees("shuffled", 0.6, 4)
    slow, _ = of_trees("forward", 0.98, 1)
    both = [of_trees(folds, 0.98, 4)[0] for folds in ("two-sided", "forward")]
    unpulled, _ = of_trees("shuffled", 0.6, 4, no_effect)
    (fast_errors, fast_covers), (slow_errors, slow_covers) = (
        of_trees("shuffled", persistence, 1) for persistence in (0.6, 0.98)
    )
    assert fast_covers[1] == slow_covers[1]
    as_set = {
        sd: [
            speeds.loc[(f"DML, {folds} folds, {k}", 0.6, sd), "rmse"]
            for folds in ("shuffled", "two-sided", "forward")
            for k in ("forest", "boosting")
        ]
        for sd in (1, 4)
    }
    slower = {
        folds: [
            speeds.loc[(f"DML, {folds} folds, {k}", 0.98, 1), "rmse"]
            / speeds.loc[(f"DML, {folds} folds, {k}", 0.6, 1), "rmse"]
            for k in ("forest", "boosting")
        ]
        for folds in ("two-sided", "forward")
    }
    assert min(slower["two-sided"]) > 2 and 2.5 < min(slower["forward"]) < 3 < max(
        slower["forward"]
    )
    first = [
        ahead.loc[("interaction", f"{folds}, ridge + boosting", 0), "coverage"]
        for folds in ("DML local projection", "DML, two-sided folds")
    ]
    sums = whole.loc[("moving sums", 600)]
    lasso = [sums.loc[f"DML, {folds} folds, lasso"] for folds in ("shuffled", "two-sided")]
    assert f"{lasso[0]['rmse']:.2f}" == f"{lasso[1]['rmse']:.2f}"
    return {
        1: [
            f"the forest would be off by {cube['DML, forest']:.2f} instead of "
            f"{trees[1000, 'DML-PLR, forest']:.2f}, and boosting by {cube['DML, boosting']:.2f} "
            f"instead of {trees[1000, 'DML-PLR, boosting']:.2f}.",
        ],
        2: [
            f"On average they are off by {terms['as in the listings']:.3f}",
            "Without the exponential the bias of the regression would be "
            f"{terms['without the exponential']:.3f}.",
            f"its bias is {near.loc['4,000 rows, 10 controls', 'bias']:.2f}",
            f"these two controls it is {near.loc['4,000 rows, 2 controls', 'bias']:.2f}, and the "
            "interval covers in "
            f"{near.loc['4,000 rows, 2 controls', 'covered']:.0f} of "
            f"{near.loc['4,000 rows, 2 controls', 'draws']:.0f} datasets",
            f"the RMSE is {overlap['true propensity, between 0.01 and 0.99']:.2f} for all units, "
            f"{overlap['true propensity, effect on the treated']:.2f} for the treated and "
            f"{overlap['true propensity, rows between 0.05 and 0.95']:.2f} between 0.05 and 0.95.",
        ],
        3: [
            f"its error is {overlap['true propensity, between 0.01 and 0.99']:.2f} instead of "
            f"{overlap['true propensity, no bound']:.2f}.",
            f"the two estimates with the stack are {stacks['DML-PLR, stack']:.2f} and "
            f"{stacks['DML-AIPW, stack']:.2f} too high on average.",
            f"the estimate is off by {raw['corner']:.2f} at the corner, by {raw['product']:.2f} for "
            f"the product, and by {raw['same sign']:.2f} for the other two shapes.",
            f"With 4,000 rows the RMSE falls to {longer.loc['same sign', 'rmse']:.2f} for the same "
            f"sign and {longer.loc['product', 'rmse']:.2f} for the product, and the intervals "
            f"cover in {longer.loc['same sign', 'coverage']:.0%} and "
            f"{longer.loc['product', 'coverage']:.0%}. With the AIPW score it falls from "
            f"{alike['boosting']} to {alike['patient boosting']} and from {product['boosting']} to "
            f"{product['patient boosting']}. Patience in one of the two models brings most of it, "
            f"and in the propensity model more ({alike['only the propensity patient']} and "
            f"{product['only the propensity patient']}) than in the outcome model "
            f"({alike['only the outcome model patient']} and "
            f"{product['only the outcome model patient']}). A forest of deep trees comes less far "
            f"than patient boosting, with {deep['same sign']:.2f} and {deep['product']:.2f} for the "
            "partially linear score.",
            f"patience raises the RMSE of the AIPW estimate from {linear['boosting']} to "
            f"{linear['patient boosting']} in the linear design, and from {narrow['boosting']} to "
            f"{narrow['patient boosting']} with weak overlap. That of the partially linear estimate "
            f"rises from {partial['linear'][0]:.3f} to {partial['linear'][1]:.3f} and from "
            f"{partial['weak overlap'][0]:.3f} to {partial['weak overlap'][1]:.3f}.",
            f"limit this: with them the two errors of the AIPW estimate are {linear[best_round]} "
            f"and {narrow[best_round]}. But in four of the six designs with a binary treatment the "
            "interval then covers less often than with the trees as set: in the linear one in "
            f"{covers[1000, 'linear', best_round]:.0%} of the datasets against "
            f"{covers[1000, 'linear', 'boosting']:.0%}. And they "
            f"find less of the two shapes: {alike[best_round]} and {product[best_round]} with the "
            f"AIPW score, and {best['same sign']:.2f} and {best['product']:.2f} with the partially "
            "linear one.",
            f"With the AIPW score they cover in {augmented['same sign']:.0%} and "
            f"{augmented['product']:.0%}.",
            f"the regression with spline terms is {signs['OLS, spline terms']:.2f} too high on "
            f"average, and the stack {signs['DML-PLR, stack']:.2f}.",
            f"With 4,000 rows the RMSE of DML with boosting is {trees_4000['corner']:.2f} at the "
            f"corner, {trees_4000['same sign']:.2f} for the same sign, {trees_4000['product']:.2f} "
            f"for the product and {trees_4000['three signs']:.2f} for the three signs.",
            "for the same sign the error of boosting falls from "
            f"{shapes.loc[(1000, 'DML-PLR, boosting', 'same sign'), 'rmse']:.2f} to "
            f"{trees_4000['same sign']:.2f}.",
            f"an RMSE of {with_products.loc['same sign', 'rmse']:.2f} for the same sign and for "
            f"the product, and cover in {with_products.loc['product', 'coverage']:.0%}.",
            "every method has an RMSE of at least "
            f"{shapes.xs((4000, 'three signs'), level=['n', 'shape'])['rmse'].min():.2f}, and no "
            "interval contains the effect.",
        ],
        5: [
            f"covers the mean in {share(hac.loc['bandwidth 0'])}, and those with bandwidth 7 and "
            f"20 in {share(hac.loc['bandwidth 7'])} and {share(hac.loc['bandwidth 20'])}",
            f"Its interval covers the mean in {hac.loc['prewhitened', 'covered']:.0f} of the "
            f"{hac.loc['prewhitened', 'draws']:,.0f} series, and the one with bandwidth 7 in "
            f"{hac.loc['bandwidth 7', 'covered']:.0f}.",
            *quoted_from_the_review(),
            f"without the last controls it is off by {drops['without the last controls']:.2f}.",
            f"at most {behind['DML, two-sided folds, lasso'][1]} behind the local projection, and "
            f"with forward folds it was {behind['DML local projection, lasso'][0]} to "
            f"{behind['DML local projection, lasso'][1]} behind.",
            f"effect rises from {first[0]:.0%} to {first[1]:.0%}.",
            f"the errors of the trees as set here are {min(as_set[1]):.2f} to {max(as_set[1]):.2f} "
            f"for a standard deviation of 1, and {min(as_set[4]):.2f} to {max(as_set[4]):.2f} for 4.",
            "With wide controls and shuffled folds the error of boosting falls from "
            f"{wide[0]} to {wide[1]}, and with slow controls and forward folds from {slow[0]} to "
            f"{slow[1]}. Where the controls are both and whole blocks are left out, only a quarter "
            f"of the error goes ({both[0][0]} to {both[0][1]}), or a tenth ({both[1][0]} to "
            f"{both[1][1]}):",
            "the patience of Chapter 2 has errors of {}, {} and {} with the three kinds of folds, "
            "and a forest of deep trees {}, {} and {}.".format(
                *other_trees["patient boosting"], *other_trees["deep forest"]
            ),
            "a thousand trees lower the error with wide controls and shuffled folds only from "
            f"{unpulled[0]} to {unpulled[1]}.",
            f"the error rises from {fast_errors[0]} to {fast_errors[1]} for fast controls and to "
            f"{slow_errors[1]} for slow ones, and the intervals cover in {fast_covers[1]}, not "
            f"{fast_covers[0]} and {slow_covers[0]}.",
        ],
        6: [
            f"where the effect is {late:.2f} higher, and no learner repairs that.",
            f"With them the estimates are {windows['DML, boosting']:.2f} too high on average, in "
            f"windows of 300 periods: {late:.2f} because the scored rows come late, and "
            f"{windows['DML, boosting, effect of its scored rows']:.2f} because the trees learned "
            "too little, mostly because they stopped too soon. Without early stopping they are "
            f"{windows['DML, no early stop']:.2f} too "
            f"high, and with random folds {windows['DML, random folds']:.2f}.",
            f"Without early stopping they learn more of the jump, and the bias falls from "
            f"{windows['DML, boosting']:.2f} to {windows['DML, no early stop']:.2f}",
            f"Without a gap their bias is {windows['DML, boosting, two-sided']:.2f} here, and "
            f"{windows['DML, no early stop, two-sided']:.2f} without early stopping.",
        ],
        7: [
            f"the mean error is {firm.loc['DML, firm', 'bias']:.2f} without the macro controls and "
            f"{firm.loc['DML, macro', 'bias']:.2f} with them.",
            f"Its spread between draws is {firm.loc['DML, macro', 'sd']:.2f}, where a linear "
            f"regression with the same controls has {firm.loc['regression, macro', 'sd']:.2f}, "
            f"and its 95% interval covers in {firm.loc['DML, macro', 'covered']:.0f} of the 200 "
            f"draws, that of the regression in {firm.loc['regression, macro', 'covered']:.0f}.",
            "Without it in the outcome model the estimate was off by "
            f"{missing.loc['the outcome model lacks the rate', 'bias']:.2f} on average, and "
            "without it in the treatment model by "
            f"{missing.loc['the treatment model lacks the rate', 'bias']:.2f}.",
            f"The RMSE was {missing.loc['both have the rate', 'rmse']:.2f} with the rate in both "
            f"models, {missing.loc['the outcome model lacks the rate', 'rmse']:.2f} without it in "
            f"the outcome model, and {missing.loc['the treatment model lacks the rate', 'rmse']:.2f} "
            "without it in the treatment model.",
            f"with a lasso the RMSE is {lasso[0]['rmse']:.2f} both with shuffled and with "
            "two-sided folds.",
            f"Its interval covers in {lasso[0]['coverage']:.0%}, and the Newey-West interval of "
            f"the two-sided folds in {lasso[1]['coverage']:.0%}.",
            "With 600 months in place of 108, the coverage of DML rises to "
            f"{share(long.loc['DML, macro'])}.",
        ],
        9: [
            "with the true nuisance functions they would still be off by "
            f"{left['DR-learner, true nuisances']:.2f} and "
            f"{left['R-learner, true nuisances']:.2f}.",
        ],
    }


@pytest.mark.parametrize("chapter", [1, 2, 3, 5, 6, 7, 9])
def test_the_prose_quotes_its_studies(chapter):
    """The tables are checked above. This checks the sentences around them, in both editions."""
    for name, text in prose(chapter).items():
        absent = [q for q in quoted_in_the_chapters()[chapter] if q not in text]
        assert absent == [], name


def test_the_guide_on_time_series_quotes_the_same_numbers():
    text = " ".join((ROOT / "docs/sphinx/user_guide/time_series_dml.rst").read_text().split())
    schemes = pd.read_csv(REVIEW / "summary.csv").set_index(["study", "design", "n", "variant"])
    cover = schemes.loc["refute_f3", "coverage_nw"].sort_index()
    before = cover["E3_incomplete_rho95", 500, "forward_gap0"]
    after, both = cover["E_complete_rho95", 500][["forward_gap0", "two_sided_gap2"]]
    windows = pd.read_csv(STUDY / "rolling.csv").groupby("method")["bias"].mean()
    for sentence in (
        f"raises the coverage of the default interval from {before:.0%} to {after:.0%}, and "
        f"two-sided folds raise it to {both:.0%}.",
        f"The bias is then {windows['DML, boosting, two-sided']:.2f}, and "
        f"{windows['DML, no early stop, two-sided']:.2f} without early stopping.",
    ):
        assert sentence in text


def test_chapter_8_quotes_its_study_of_ordinary_regressions():
    """The table is checked above. This checks the sentences around it, in both editions."""
    data = (
        pd.read_csv(STUDY / "pricing.csv").set_index(["controls", "effects", "method"]).sort_index()
    )
    checks = (
        pd.read_csv(STUDY / "pricing_checks.csv").set_index(["controls", "quantity"]).sort_index()
    )
    ten = "lag, firm, macro"
    unit = data.loc[ten, "individual"]
    regression, dml = (
        unit.loc["Unit effects, linear terms"],
        unit.loc["PanelDML, a penalty for each model"],
    )
    common = unit[unit.index.str.contains("for both")]
    one_penalty = common["bias"]
    assert len(one_penalty) == 5
    small = pd.read_csv(STUDY / "quoted.csv").set_index(["place", "case"])["bias"]
    small = small["PanelDML, small dictionary"]
    assert abs(small["Unit effects, cubic terms"]) < 0.01
    apart = [unit.loc[f"PanelDML, penalties {p}", "bias"] for p in ("10 and 1,000", "1,000 and 10")]
    free = unit.loc["PanelDML, no penalty"]
    rises = pd.read_csv(STUDY / "pricing_rise.csv").set_index("effect")
    up, down = rises.loc[0.8], rises.loc[-0.8]
    gap = checks.xs("cre minus the regression", level="quantity")[["min", "max"]].abs().max().max()
    months = data.loc[ten, "twoway"].loc["Unit and period effects, linear terms", "rmse"]
    quoted = [
        f"With all ten controls its RMSE is {regression.rmse:.3f}, and that of PanelDML with the "
        f"supported treatment is {dml.rmse:.3f}.",
        f"contains the effect in {200 * regression.coverage:.0f} of 200 panels, that of PanelDML "
        f"in {200 * dml.coverage:.0f}.",
        f"no two estimates differ by more than {math.ceil(1000 * gap) / 1000:.3f}.",
        f"285 columns has an RMSE of {unit.loc['Unit effects, cubic terms', 'rmse']:.3f}.",
        f"the bias lies between {one_penalty.min():.2f} and {one_penalty.max():.2f}, at each of five",
        f"the RMSE is {common.loc['PanelDML, penalty 1 for both', 'rmse']:.2f} with a penalty "
        f"of 1, and {common.loc['PanelDML, penalty 10,000 for both', 'rmse']:.2f} with 10,000.",
        f"an effect of 1 came out {-small['PanelDML, a penalty for each model']:.2f} too low",
        f"1,000 for the treatment the bias is {apart[0]:.2f}, and the other way round "
        f"{apart[1]:.2f}.",
        f"Its bias is {abs(free.bias):.2f}, but its RMSE is {free.rmse:.3f}.",
        f"Over the 200 panels it rises by {down['rise']:.2f} on average.",
        f"in {up['near: panels']:.0f} of 200 panels, and in those the estimate is still off by "
        f"{up['near: bias']:.2f} on average.",
        f"The RMSE rises from {regression.rmse:.3f} to {months:.3f}.",
        f"have an RMSE of {unit.loc['Pooled OLS, linear terms', 'rmse']:.3f} without the product "
        f"effects and {regression.rmse:.3f} with them.",
        f"the better estimator here (RMSE {regression.rmse:.3f} against {dml.rmse:.3f})",
    ]
    for name, text in prose(8).items():
        assert [sentence for sentence in quoted if sentence not in text] == [], name
