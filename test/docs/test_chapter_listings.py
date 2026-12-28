"""The Python listings of the book run in order, and print what the chapters say they print.

The web edition is read. The first test holds the LaTeX edition to the same listings.
The listings of a chapter run in one namespace, as a reader would paste them. Output is shown in one
of two ways: as comments in the listing, or as a block of plain text below it. For the listings named
in ``shown``, every printed line must appear there, in order, with the same words and integers, and
with decimals within 0.02. The others must run. ``skipped`` says which do not, and why.
"""

import builtins
import contextlib
import io
import re
import symtable
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib
import pytest

matplotlib.use("Agg")
ROOT = Path(__file__).resolve().parents[2]
CHAPTERS = ROOT / "web/src/content/chapters"
DECIMAL = re.compile(r"[-+]?\d+\.\d+")
MINTED = re.compile(r"\\begin\{minted\}(?:\[[^]]*\])?\{python\}\n(.*?)\\end\{minted\}", re.DOTALL)


@pytest.mark.tier1
@pytest.mark.parametrize("number", range(1, 11))
def test_both_editions_have_the_same_listings(number):
    printed = (ROOT / f"chapters/chapter_{number:02}.tex").read_text(encoding="utf-8")
    listings = [code.strip() for code in MINTED.findall(printed)]
    assert listings
    assert listings == [code.strip() for code, _ in _listings(f"chapter{number:02}")]


@pytest.mark.tier1
def test_the_python_listings_of_appendix_a_use_only_names_that_they_define():
    """The last one needs Julia to run. The second and the last also use the reader's own objects."""
    printed = (ROOT / "chapters/appendix_a.tex").read_text(encoding="utf-8")
    expected = [set(), {"X", "y", "model", "preds"}, set(), {"df", "T", "Y", "dml"}]
    assert [_undefined(code) for code in MINTED.findall(printed)] == expected


@dataclass(frozen=True)
class Chapter:
    prefix: str
    count: int
    shown: set[int]
    skipped: dict[int, str] = field(default_factory=dict)
    # Listings that run, and print other numbers than the chapter shows. Release 1.2.0 changes
    # the learners behind the names (#51), and the chapters keep the numbers of 1.1.4 until the
    # listings, the stored studies and the prose are measured once, after the repair of #54
    # (docs/plans/active/2026-12-24_follow_ups.md, step 4). A listing that prints what its
    # chapter shows again fails here, and is then taken off the list.
    waits: set[int] = field(default_factory=set)


FRED = "asks the FRED service, which needs a key and the network"
EXCERPT = "an excerpt: the text says that it needs the rest of the program"
OWN_DATA = "reads the reader's own data"
STUDY = "repeats a study for minutes; tables.py checks its table against the stored results"


@pytest.mark.parametrize(
    "chapter",
    [
        pytest.param(Chapter("chapter01", 3, {1, 2}), marks=pytest.mark.tier2),
        # EconML is part of the [full] extra
        pytest.param(
            Chapter("chapter02", 13, {1, 2, 3, 4, 5, 6, 7, 8, 12, 13}), marks=pytest.mark.tier3
        ),
        pytest.param(
            Chapter(
                "chapter03",
                12,
                {7, 10, 11},
                {3: STUDY, 4: "needs listing 3", 5: STUDY, 6: STUDY, 9: STUDY},
            ),
            marks=pytest.mark.tier3,
        ),
        pytest.param(Chapter("chapter05", 6, {1, 2, 3, 4, 6}), marks=pytest.mark.tier3),
        pytest.param(Chapter("chapter06", 7, {1, 2, 4, 5, 6, 7}), marks=pytest.mark.tier2),
        pytest.param(
            Chapter(
                "chapter07",
                13,
                {8, 10, 11, 12, 13},
                dict.fromkeys(range(3, 8), FRED),
                waits={8, 12, 13},
            ),
            marks=pytest.mark.tier2,
        ),
        pytest.param(
            Chapter(
                "chapter08",
                13,
                {2, 3, 4, 5},
                dict.fromkeys(range(8, 11), OWN_DATA)
                | {11: "raises: its check fails on purpose", 13: "100 panels, in tier 4 below"},
                waits={5},
            ),
            marks=pytest.mark.tier3,
        ),
        pytest.param(
            Chapter("chapter08", 13, {13}, dict.fromkeys(range(1, 13), "in tier 3 above")),
            marks=pytest.mark.tier4,
            id="chapter08-monte-carlo",
        ),
        pytest.param(Chapter("chapter09", 11, {2, 3, 4, 5, 8, 10, 11}), marks=pytest.mark.tier3),
        pytest.param(
            Chapter("chapter10", 12, set(), dict.fromkeys(range(2, 12), EXCERPT)),
            marks=pytest.mark.tier2,
        ),
    ],
    ids=lambda chapter: chapter.prefix,
)
def test_the_listings_of_a_chapter_run_and_print_what_it_shows(chapter, tmp_path, monkeypatch):
    listings = _listings(chapter.prefix)
    assert len(listings) == chapter.count, "the chapter gained or lost a listing: list it here"
    monkeypatch.chdir(tmp_path)  # some listings write figures
    (tmp_path / "docs").symlink_to(ROOT / "docs")
    namespace: dict[str, object] = {"__name__": "__listing__"}
    for number, (code, shown) in enumerate(listings, 1):
        if number in chapter.skipped:
            continue
        output = io.StringIO()
        with contextlib.redirect_stdout(output), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            exec(compile(code, f"{chapter.prefix}, listing {number}", "exec"), namespace)  # noqa: S102
        printed = [line for line in output.getvalue().splitlines() if line.strip()]
        if number in chapter.shown:
            assert printed, f"listing {number} prints nothing"
            missing = _missing(printed, shown)
            if number in chapter.waits:
                assert missing, f"listing {number} prints what the chapter shows: it waits no more"
            else:
                assert not missing, f"listing {number} prints lines that the chapter does not show"


@pytest.mark.tier2
def test_the_simulated_market_of_chapter_4_gives_the_numbers_in_the_text():
    """The five other listings of the chapter read data that the repository does not hold."""
    listings = _listings("chapter04")
    assert len(listings) == 6
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        exec(compile(listings[4][0], "chapter04, listing 5", "exec"), {})  # noqa: S102
    printed = [f"{float(number):.4f}" for number in DECIMAL.findall(output.getvalue())]
    assert len(printed) == 4
    (page,) = CHAPTERS.glob("chapter04*.mdx")
    text = page.read_text(encoding="utf-8").replace("−", "-")
    assert [number for number in printed if number not in text] == []


def _undefined(code: str) -> set[str]:
    """The names that a listing reads and neither defines nor imports."""
    module = symtable.symtable(code, "listing", "exec")
    defined = {name.get_name() for name in module.get_symbols() if _is_bound(name)}

    def read(table: symtable.SymbolTable) -> set[str]:
        free = {
            name.get_name()
            for name in table.get_symbols()
            if name.is_referenced() and (name.is_global() or (table is module))
        }
        return free.union(*(read(child) for child in table.get_children()))

    return read(module) - defined - set(dir(builtins))


def _is_bound(name: symtable.Symbol) -> bool:
    return name.is_assigned() or name.is_imported() or name.is_namespace()


def _listings(prefix: str) -> list[tuple[str, list[str]]]:
    """Every Python listing with the output shown for it."""
    (page,) = CHAPTERS.glob(f"{prefix}*.mdx")
    found: list[tuple[str, list[str]]] = []
    text = page.read_text(encoding="utf-8")
    for block in re.finditer(r"^```(\w*)\n(.*?)^```", text, re.MULTILINE | re.DOTALL):
        language, body = block.groups()
        if language == "python":
            comments = [line.strip()[1:] for line in body.splitlines() if line.strip()[:1] == "#"]
            found.append((body, comments))
        elif language in ("", "text") and found:
            found[-1][1].extend(body.splitlines())
    return found


def _missing(printed: list[str], shown: list[str]) -> list[str]:
    """The printed lines that are not shown, or not in this order."""
    missing, start = [], 0
    for line in printed:
        at = next((i for i in range(start, len(shown)) if _same(line, shown[i])), None)
        if at is None:
            missing.append(line)
        else:
            start = at + 1
    return missing


def _same(printed: str, shown: str) -> bool:
    if DECIMAL.sub("#", printed).split() != DECIMAL.sub("#", shown).split():
        return False
    pairs = zip(DECIMAL.findall(printed), DECIMAL.findall(shown), strict=True)
    return all(abs(float(a) - float(b)) <= 0.0201 for a, b in pairs)
