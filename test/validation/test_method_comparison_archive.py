"""The method comparison: protocol, driver, draws, report, printed tables and figures agree."""

import hashlib
import importlib.util
import json
import re
import shutil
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


def test_the_summary_and_the_report_follow_from_the_draws(tmp_path):
    shutil.copy(STUDY / "draws.csv.gz", tmp_path)
    notes = []
    script("report").main(tmp_path, note=notes.append)
    new, stored = (pd.read_csv(d / "summary.csv") for d in (tmp_path, STUDY))
    pd.testing.assert_frame_equal(new, stored, rtol=1e-5)
    assert (tmp_path / "report.md").read_text() == (STUDY / "report.md").read_text()
    assert len(notes) == 23 and not any("FAILED" in note for note in notes)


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
