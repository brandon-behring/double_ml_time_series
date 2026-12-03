#!/usr/bin/env python3
"""Check that every quotation of this audit occurs in the cached source it names.

``quotes.json`` holds, for each check, the cached file (relative to the cache folder), the line
on which the quotation starts, the SHA-256 of the file and the quotation itself. This script
confirms, for every check, that

* the file exists under the cache folder and has the recorded hash;
* the quotation occurs in the file's text, compared after runs of whitespace are collapsed to
  one space (nothing else is changed: no case folding, no removal of LaTeX commands);
* the quotation starts on the recorded line (LaTeX sources only).

For a PDF the text is taken from ``pdftotext``; a quotation from a PDF is therefore a quotation
of the extracted text, and no line is recorded for it.

The cache is third-party full text and is not in the repository. Read it as data::

    python -I verify_quotes.py --cache DIR      # DIR holds latex/ and pdf/

Exit status: 0 every quotation found; 1 a quotation, a hash or a line differs, or a cached file
is absent or cannot be read; 2 the cache folder is absent, or the arguments are wrong (neither
``--cache`` nor ``--render``, or both). ``--render`` writes ``source-checks.md`` from
``quotes.json``, needs no cache and checks no quotation.

What a pass means: the words quoted are in the file. It does not mean that the statement
written beside a quotation follows from it; that is a reading, recorded in ``source-checks.md``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
QUOTES = HERE / "quotes.json"
RENDERED = HERE / "source-checks.md"


def normalise(text: str) -> str:
    """Collapse every run of whitespace to one space and strip the ends."""
    return " ".join(text.split())


def tokens_with_lines(raw: str) -> list[tuple[str, int]]:
    """Whitespace-separated tokens of ``raw``, each with its 1-based line number."""
    return [
        (token, number) for number, line in enumerate(raw.split("\n"), 1) for token in line.split()
    ]


def start_line(raw: str, quote: str) -> int | None:
    """Line on which ``quote`` starts in ``raw``, or None if it does not occur.

    The comparison is made on the normalised text; the position found is mapped back to the
    line of the token that holds the quotation's first character.
    """
    tokens = tokens_with_lines(raw)
    position = " ".join(token for token, _ in tokens).find(normalise(quote))
    if position < 0:
        return None
    end = -1
    for token, number in tokens:
        end += len(token) + 1  # the token and the space after it
        if position < end:
            return number
    return None


def source_text(path: Path) -> str:
    """Text of a cached source: a LaTeX file as it is, a PDF through ``pdftotext``."""
    if path.suffix.lower() == ".pdf":
        if shutil.which("pdftotext") is None:
            raise RuntimeError("pdftotext is not installed")
        done = subprocess.run(
            ["pdftotext", str(path), "-"], check=True, capture_output=True, text=True
        )
        return done.stdout
    return path.read_text(encoding="utf-8", errors="replace")


def load_checks(path: Path = QUOTES) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))["checks"]
    return checks


def problems(check: dict[str, Any], cache: Path) -> list[str]:
    """What differs between one check and the cache; empty when the check passes."""
    relative = Path(check["file"])
    if relative.is_absolute() or ".." in relative.parts:
        return [f"the recorded path leaves the cache folder: {check['file']}"]
    path = cache / relative
    if not path.is_file():
        return [f"file absent: {check['file']}"]
    found: list[str] = []
    if hashlib.sha256(path.read_bytes()).hexdigest() != check["sha256"]:
        found.append("the file's SHA-256 differs from the recorded one")
    try:
        raw = source_text(path)
    except (RuntimeError, subprocess.CalledProcessError) as error:
        return [*found, f"the text could not be read: {error}"]
    if normalise(check["quote"]) not in normalise(raw):
        return [*found, "the quotation does not occur in the file"]
    if check["line"] is not None and start_line(raw, check["quote"]) != check["line"]:
        found.append(
            f"the quotation starts on line {start_line(raw, check['quote'])}, not on line {check['line']}"
        )
    return found


def render(checks: list[dict[str, Any]]) -> str:
    """The Markdown page of the checks, in the order of ``quotes.json``."""
    out = [
        "# Source checks",
        "",
        "Written by `verify_quotes.py --render` from [`quotes.json`](quotes.json); do not edit by hand.",
        "",
        "Each entry gives a statement this audit relies on, the work and the version that was read,",
        "the cached file and the line on which the quotation starts, the SHA-256 of that file, and",
        "the quotation as it stands in the source (LaTeX markup included). `verify_quotes.py --cache DIR`",
        "confirms that every quotation occurs in the file with that hash. That the statement follows",
        "from the quotation is this audit's reading, not something the script checks.",
        "",
        "The cache is third-party full text and is not in the repository; file names are relative",
        "to the cache folder of the review of 177 works.",
    ]
    section = None
    for check in checks:
        if check["section"] != section:
            section = check["section"]
            out += ["", f"## {section}"]
        where = check["file"] if check["line"] is None else f"{check['file']}:{check['line']}"
        out += [
            "",
            f"### `{check['id']}`",
            "",
            f"- **Statement:** {check['statement']}",
            f"- **Work:** {check['work']} (`{check['bibkey']}`), {check['version']}",
            f"- **Where:** `{where}`",
            f"- **SHA-256 of the file:** `{check['sha256']}`",
            "",
            "```latex",
            check["quote"],
            "```",
        ]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check this audit's quotations against the cached sources."
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--cache", type=Path, metavar="DIR", help="folder holding latex/ and pdf/")
    mode.add_argument(
        "--render", action="store_true", help="write source-checks.md from quotes.json"
    )
    args = parser.parse_args(argv)
    checks = load_checks()
    if args.render:
        RENDERED.write_text(render(checks), encoding="utf-8")
        print(f"wrote {RENDERED.name}: {len(checks)} checks")
        return 0
    if args.cache is None:
        parser.error("give --cache DIR (the full-text cache is not in the repository) or --render")
    cache = args.cache.expanduser().resolve()
    if not cache.is_dir():
        print(
            f"NOT RUN: the cache folder is absent ({cache}); no quotation was checked.",
            file=sys.stderr,
        )
        return 2
    failed = 0
    for check in checks:
        found = problems(check, cache)
        if found:
            failed += 1
            for problem in found:
                print(f"FAIL {check['id']}: {problem}", file=sys.stderr)
    print(
        f"{len(checks) - failed} of {len(checks)} quotations found with the recorded hash and line"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
