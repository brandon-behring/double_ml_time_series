"""Run one Python listing of a chapter as it is printed, and print what it prints.

Usage:
    venv/bin/python docs/audits/2026-11-28_errata_65/run_listing.py chapters/chapter_01.tex "Generate propensity score with overlap"

The listing is the ``minted`` Python block that contains the given text. It is executed
unchanged, with matplotlib on a backend that opens no window, and with ``__name__`` set to
``"__main__"``, so that a block under ``if __name__ == "__main__":`` runs as it would when
the listing is run as a script.
"""

import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")


def listing(path: Path, marker: str) -> str:
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(
        r"\\begin\{minted\}(?:\[[^\]]*\])?\{python\}\n(.*?)\\end\{minted\}", text, re.S
    )
    hits = [block for block in blocks if marker in block]
    if len(hits) != 1:
        raise SystemExit(
            f"{len(hits)} Python listings of {path} contain {marker!r}; need exactly one"
        )
    return hits[0]


if __name__ == "__main__":
    code = listing(Path(sys.argv[1]), sys.argv[2])
    exec(compile(code, f"{sys.argv[1]}:{sys.argv[2]}", "exec"), {"__name__": "__main__"})
