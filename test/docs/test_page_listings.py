"""The Python listings of the documentation run, and print what the pages say they print.

The listings of a page run in order, in one namespace, as a reader would paste them. A block of
plain text directly below a listing, with nothing between them, must be its output: the same words
and integers, and decimal numbers within 0.02. Another processor may round a sum differently, and a
tree learner then splits elsewhere.
"""

import contextlib
import io
import re
import warnings
from pathlib import Path

import pytest

pytestmark = pytest.mark.tier2
ROOT = Path(__file__).resolve().parents[2]
DECIMAL = re.compile(r"[-+]?\d+\.\d+")
PAGES = [
    "README.md",
    "docs/sphinx/getting_started/quickstart.rst",
    "docs/sphinx/user_guide/fwl_to_dml.rst",
    "docs/sphinx/user_guide/time_series_dml.rst",
    "docs/sphinx/user_guide/comparing_methods.rst",
    "docs/sphinx/user_guide/production_pipeline.rst",
]


# Listings, by page and position, that run and print other numbers than the page shows. Release
# 1.2.0 changes the default learner (#51), and the pages keep the numbers of 1.1.4 until the
# listings and the prose are measured once, after the repair of #54
# (docs/plans/active/2026-12-24_follow_ups.md, step 4). A listing that prints what its page shows
# again fails here, and is then taken off the list.
WAITS = {("docs/sphinx/user_guide/fwl_to_dml.rst", 2)}


def listings(page: str) -> list[tuple[str, str | None]]:
    """Every Python listing of a page, in order, with the output shown directly below it."""
    text = (ROOT / page).read_text(encoding="utf-8") + "\n"
    if page.endswith(".md"):
        pattern = r"^```(\w+)\n(.*?)^```\n"
    else:
        pattern = r"^\.\. code-block:: (\w+)\n((?:\n|[ ]{3,}.*\n)+)"
    found: list[tuple[str, str | None]] = []
    end_of_listing = -1
    for block in re.finditer(pattern, text, re.MULTILINE | re.DOTALL * page.endswith(".md")):
        language, body = block.groups()
        if page.endswith(".rst"):
            body = "\n".join(line[3:] for line in body.strip("\n").split("\n"))
        if language == "python":
            found.append((body, None))
            end_of_listing = block.end()
        elif language == "text" and not text[end_of_listing : block.start()].strip() and found:
            found[-1] = (found[-1][0], body)
    return found


@pytest.mark.parametrize("page", PAGES)
def test_the_listings_of_a_page_run_and_print_what_it_shows(page):
    namespace: dict[str, object] = {"__name__": "__page__"}
    pairs = listings(page)
    assert pairs
    for position, (listing, shown) in enumerate(pairs):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            exec(compile(listing, page, "exec"), namespace)  # noqa: S102
        if shown is not None:
            printed = output.getvalue()
            numbers = [float(x) for x in DECIMAL.findall(printed)]
            numbers_shown = pytest.approx([float(x) for x in DECIMAL.findall(shown)], abs=0.02)
            if (page, position) in WAITS:
                same_words = DECIMAL.sub("#", printed).split() == DECIMAL.sub("#", shown).split()
                assert not (same_words and numbers == numbers_shown), "it waits no more"
                continue
            assert DECIMAL.sub("#", printed).split() == DECIMAL.sub("#", shown).split()
            assert numbers == numbers_shown


def test_the_listings_that_wait_exist():
    for page, position in WAITS:
        assert page in PAGES and listings(page)[position][1] is not None


def test_every_example_is_in_the_documentation():
    index = (ROOT / "docs/sphinx/examples/index.rst").read_text(encoding="utf-8")
    missing = [p.name for p in (ROOT / "examples").glob("*.py") if p.name not in index]
    assert missing == []
