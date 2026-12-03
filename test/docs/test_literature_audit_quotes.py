"""Tier-1 tests of the quotation checker of the literature audit of 3 December 2026.

``docs/audits/2026-12-03_literature_audit/verify_quotes.py`` confirms that each quotation of the
audit occurs in a cached source. The cache is third-party full text and is not in the
repository, so these tests run the checker on small files written to ``tmp_path``. They also
pin the committed record: every entry of ``quotes.json`` is well formed, and
``source-checks.md`` is what the checker renders from it. They do not show that the quotations
occur in the real sources: that needs the cache (``verify_quotes.py --cache DIR``).
"""

from __future__ import annotations

import hashlib
import importlib.util
import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.tier1

# The checker lives beside the audit, which is not an importable package; load it by path.
_AUDIT = Path(__file__).resolve().parents[2] / "docs" / "audits" / "2026-12-03_literature_audit"
_spec = importlib.util.spec_from_file_location("verify_quotes", _AUDIT / "verify_quotes.py")
assert _spec is not None and _spec.loader is not None
checker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(checker)

SOURCE = "First line.\nThe buffer\tsatisfies $b_T\\to\\infty$\n  and  $b_T/n\\to0$.\n\nLast line.\n"
QUOTE = "The buffer satisfies $b_T\\to\\infty$ and $b_T/n\\to0$."


def _check(tmp_path: Path, *, quote: str = QUOTE, line: int | None = 2, text: str = SOURCE) -> dict:
    """A check for a one-file cache under ``tmp_path``, recorded with the file's own hash."""
    path = tmp_path / "latex" / "paper" / "main.tex"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return {
        "id": "example",
        "file": "latex/paper/main.tex",
        "line": line,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "quote": quote,
    }


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("a  b", "a b"),
        ("a\nb", "a b"),
        ("a\t\n  b\r\n", "a b"),
        ("  a b  ", "a b"),
        ("$k_T \\geq h$", "$k_T \\geq h$"),
        ("", ""),
    ],
)
def test_normalise_collapses_whitespace_and_changes_nothing_else(text, expected):
    assert checker.normalise(text) == expected
    assert checker.normalise(checker.normalise(text)) == expected


def test_normalise_keeps_case_markup_and_punctuation():
    text = "The \\emph{Weights} can be NEGATIVE; see ``propensity score''."
    assert checker.normalise(text) == text


def test_a_quotation_across_a_line_break_is_found_on_its_first_line(tmp_path):
    assert checker.start_line(SOURCE, QUOTE) == 2
    assert checker.problems(_check(tmp_path), tmp_path) == []


def test_a_quotation_that_starts_inside_a_token_is_placed_on_that_tokens_line():
    assert checker.start_line("alpha\n(beta gamma)\n", "beta gamma") == 2


@pytest.mark.parametrize(
    "altered",
    [
        QUOTE.replace("satisfies", "satisfy"),
        QUOTE.replace("The buffer", "the buffer"),
        QUOTE.replace("\\to0", "\\to 0"),
    ],
)
def test_a_changed_word_case_or_spacing_inside_a_token_is_not_found(tmp_path, altered):
    assert checker.start_line(SOURCE, altered) is None
    assert checker.problems(_check(tmp_path, quote=altered), tmp_path) == [
        "the quotation does not occur in the file"
    ]


def test_a_wrong_line_is_reported(tmp_path):
    assert checker.problems(_check(tmp_path, line=3), tmp_path) == [
        "the quotation starts on line 2, not on line 3"
    ]


def test_a_changed_file_is_reported_by_its_hash(tmp_path):
    check = _check(tmp_path)
    (tmp_path / check["file"]).write_text(SOURCE + "An added line.\n", encoding="utf-8")
    assert checker.problems(check, tmp_path) == ["the file's SHA-256 differs from the recorded one"]


def test_an_absent_file_and_a_path_outside_the_cache_are_reported(tmp_path):
    check = _check(tmp_path)
    assert checker.problems({**check, "file": "latex/other/main.tex"}, tmp_path) == [
        "file absent: latex/other/main.tex"
    ]
    assert checker.problems({**check, "file": "../main.tex"}, tmp_path) == [
        "the recorded path leaves the cache folder: ../main.tex"
    ]


def test_an_absent_cache_stops_with_status_2_and_checks_nothing(tmp_path, capsys):
    assert checker.main(["--cache", str(tmp_path / "no-such-folder")]) == 2
    assert "no quotation was checked" in capsys.readouterr().err


def test_cache_and_render_together_are_refused_with_status_2(tmp_path, monkeypatch, capsys):
    written = []
    monkeypatch.setattr(checker, "RENDERED", tmp_path / "page.md")
    monkeypatch.setattr(checker, "render", lambda checks: written.append(checks) or "")
    with pytest.raises(SystemExit) as stop:
        checker.main(["--cache", str(tmp_path), "--render"])
    assert stop.value.code == 2
    assert "not allowed with argument" in capsys.readouterr().err
    assert written == [] and not (tmp_path / "page.md").exists()


def test_main_stops_with_status_1_when_a_quotation_is_absent(tmp_path, monkeypatch, capsys):
    found = _check(tmp_path)
    monkeypatch.setattr(checker, "load_checks", lambda: [found])
    assert checker.main(["--cache", str(tmp_path)]) == 0
    assert "1 of 1 quotations found" in capsys.readouterr().out

    absent = {**found, "quote": QUOTE.replace("satisfies", "satisfy")}
    monkeypatch.setattr(checker, "load_checks", lambda: [found, absent])
    assert checker.main(["--cache", str(tmp_path)]) == 1
    captured = capsys.readouterr()
    assert "FAIL example: the quotation does not occur in the file" in captured.err
    assert "1 of 2 quotations found" in captured.out


def test_every_recorded_check_is_well_formed():
    checks = checker.load_checks()
    assert len(checks) == 46
    assert len({check["id"] for check in checks}) == len(checks)
    for check in checks:
        assert set(check) == {
            "id",
            "section",
            "bibkey",
            "work",
            "version",
            "file",
            "line",
            "sha256",
            "statement",
            "quote",
        }
        assert re.fullmatch(r"[0-9a-f]{64}", check["sha256"])
        assert check["quote"] == checker.normalise(check["quote"])
        assert check["quote"] and check["statement"]
        relative = Path(check["file"])
        assert not relative.is_absolute() and ".." not in relative.parts
        assert relative.parts[0] in {"latex", "pdf"}
        if relative.suffix == ".pdf":
            assert check["line"] is None
        else:
            assert isinstance(check["line"], int) and check["line"] >= 1


def test_the_committed_page_is_what_the_checker_renders():
    rendered = checker.render(checker.load_checks())
    assert checker.RENDERED.read_text(encoding="utf-8") == rendered
    assert rendered.count("\n### `") == 46
