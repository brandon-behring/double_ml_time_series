"""The method comparison's driver and its frozen protocol must say the same."""

import json
import re
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.tier1

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "docs/audits/2026-12-23_method_comparison"
PROTOCOL = ROOT / "docs/plans/active/2026-12-23_method_comparison_protocol.md"


@pytest.fixture(scope="module")
def run():
    sys.path.insert(0, str(STUDY))
    try:
        import run

        yield run
    finally:
        sys.path.remove(str(STUDY))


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
