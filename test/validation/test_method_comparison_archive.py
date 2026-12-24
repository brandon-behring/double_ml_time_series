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

pytestmark = pytest.mark.tier1

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "docs/audits/2026-12-23_method_comparison"
PROTOCOL = ROOT / "docs/plans/active/2026-12-23_method_comparison_protocol.md"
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


def quoted_in_chapters_1_to_7() -> dict[int, list[str]]:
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
    missing = data.loc["Chapter 7, 600 months, one model without the rate", "bias"]
    long = data.loc["Exercise 7.3, 600 months"]

    trees_4000 = shapes.loc[(4000, "DML-PLR, boosting"), "rmse"]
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
        ],
        3: [
            f"its error is {overlap['true propensity, between 0.01 and 0.99']:.2f} instead of "
            f"{overlap['true propensity, no bound']:.2f}.",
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
            f"without the last controls it is off by {drops['without the last controls']:.2f}.",
            f"at most {behind['DML, two-sided folds, lasso'][1]} behind the local projection, and "
            f"with forward folds it was {behind['DML local projection, lasso'][0]} to "
            f"{behind['DML local projection, lasso'][1]} behind.",
            f"effect rises from {first[0]:.0%} to {first[1]:.0%}.",
        ],
        7: [
            f"the mean error is {firm.loc['DML, firm', 'bias']:.2f} without the macro controls and "
            f"{firm.loc['DML, macro', 'bias']:.2f} with them.",
            f"Its spread between draws is {firm.loc['DML, macro', 'sd']:.2f}, where a linear "
            f"regression with the same controls has {firm.loc['regression, macro', 'sd']:.2f}, "
            f"and its 95% interval covers in {firm.loc['DML, macro', 'covered']:.0f} of the 200 "
            f"draws, that of the regression in {firm.loc['regression, macro', 'covered']:.0f}.",
            "Without it in the outcome model the estimate was off by "
            f"{missing['the outcome model lacks the rate']:.2f} on average, and without it in the "
            f"treatment model by {missing['the treatment model lacks the rate']:.2f}.",
            f"with a lasso the RMSE is {lasso[0]['rmse']:.2f} both with shuffled and with "
            "two-sided folds.",
            f"Its interval covers in {lasso[0]['coverage']:.0%}, and the Newey-West interval of "
            f"the two-sided folds in {lasso[1]['coverage']:.0%}.",
            "With 600 months in place of 108, the coverage of DML rises to "
            f"{share(long.loc['DML, macro'])}.",
        ],
    }


@pytest.mark.parametrize("chapter", [1, 2, 3, 5, 7])
def test_the_prose_quotes_its_studies(chapter):
    """The tables are checked above. This checks the sentences around them, in both editions."""
    for name, text in prose(chapter).items():
        absent = [q for q in quoted_in_chapters_1_to_7()[chapter] if q not in text]
        assert absent == [], name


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
    one_penalty = unit[unit.index.str.contains("for both")]["bias"]
    assert len(one_penalty) == 5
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
        f"1,000 for the treatment it is {apart[0]:.2f}, and the other way round {apart[1]:.2f}.",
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
