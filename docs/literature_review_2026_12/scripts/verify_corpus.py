#!/usr/bin/env python3
"""Check the integrity of the corpus under docs/literature_review_2026_12/.

Registry checks. They need no cache and always run:

- ``corpus_master.json``: keys are unique; DOI and ISBN syntax; no DOI is used by two works; the
  ``counts`` block and ``total`` equal the counts recomputed from the works.
- ``missing_papers_dois.csv``: keys are unique and all in the registry; Parts A and C hold exactly
  the works without a cached copy and Part B holds cached works only; DOI, ISBN, arXiv identifier,
  title and authors of every row equal the registry's.
- ``temporal_dml_2026.bib``: keys are unique and are the registry's keys, no more and no fewer;
  title and DOI of every entry equal the registry's.
- The required Markdown files exist.

Cache checks. They run when the cache folder is given and ``pdftotext`` is installed:

- the SHA-256 of every cached file or tree for which the registry records a hash (the hashes of
  copies held before the search were removed from the registry; those files are counted, not
  compared). A cached item without a recorded hash is an error unless it is one of those copies
  (``source_origin: local_machine_copy``) or one of ``HASH_REMOVED`` (see ERRATA, Part 2);
- the ``%PDF-`` header and a minimum size of every cached PDF;
- a coarse title-token comparison of every LaTeX tree and of the first pages of every PDF with
  the cited title. It catches an unrelated file, not a swap between two works on one topic. A
  PDF recorded as a scan without a text layer is counted, not compared.

Not checked: any statement of the review, any quotation, whether a DOI resolves to the cited
work, and the years, on which the three registry files are known to disagree for seven works.
For statements, quotations and DOIs see docs/audits/2026-12-03_literature_audit/.

The full-text cache is not in the repository. Pass its location with ``--raw-papers DIR`` (the
folder that holds ``latex/`` and ``pdf/``); the default is ``raw_papers/`` beside the review.

The lines printed under "checks run" say what was compared, not that it matched; whether every
check passed is said by the last line, or by the list of errors.

Exit status: 0 every check ran and passed; 1 a check failed; 2 the registry checks passed and
the cache checks did not run, because the cache folder or ``pdftotext`` is absent.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

REVIEW_ROOT = Path(__file__).resolve().parent.parent
MASTER_PATH = REVIEW_ROOT / "registries" / "corpus_master.json"
MISSING_CSV = REVIEW_ROOT / "registries" / "missing_papers_dois.csv"
BIB_PATH = REVIEW_ROOT / "registries" / "temporal_dml_2026.bib"

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
ISBN_RE = re.compile(r"^\d{10}(\d{3})?$")

# Cached works whose hash was removed for another reason than being a copy held before the
# search: the SHA-256 of this file equals a value removed from the other review (ERRATA, Part 2).
HASH_REMOVED = frozenset({"kiefer2005newasym"})

# How the ``counts`` block names the cache states of a work.
PDF_ORIGIN_COUNT = {
    "arxiv_pdf_only": "pdf_arxiv",
    "local_machine_copy": "pdf_local",
    "open_access_pdf": "pdf_oa",
}

REQUIRED_MD = [
    "README.md",
    "00_executive_synthesis.md",
    "01_taxonomy_and_comparison_matrix.md",
    "02_missing_papers_doi_list.md",
    "03_local_cache_inventory.md",
    "04_legacy_ledger_corrections.md",
    "themes/01_foundations_orthogonality_riesz.md",
    "themes/02_single_series_dependent_dml.md",
    "themes/03_dynamic_regimes_snmm_gestimation.md",
    "themes/04_impulse_responses_local_proj_iv.md",
    "themes/05_panel_dml_fixed_effects.md",
    "themes/06_temporal_cv_and_hac_inference.md",
    "themes/07_bridges_experiments_did_drl.md",
    "themes/08_software_and_benchmarks.md",
    "evidence_cards/single_series_and_irf.md",
    "evidence_cards/dynamic_snmm_and_panel.md",
    "evidence_cards/inference_and_splitting.md",
    "evidence_cards/bridges_experiments_did_drl.md",
]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_dir(d: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(d.rglob("*")):
        if p.is_file():
            rel = p.relative_to(d).as_posix().encode("utf-8")
            h.update(rel)
            h.update(b"\0")
            h.update(sha256_file(p).encode("ascii"))
            h.update(b"\n")
    return h.hexdigest()


_STOP = {
    "a",
    "an",
    "the",
    "of",
    "for",
    "in",
    "on",
    "with",
    "and",
    "to",
    "from",
    "by",
    "using",
    "under",
    "via",
    "as",
    "is",
    "are",
}


def _tokens(text: str) -> set[str]:
    return {
        t for t in re.sub(r"[^a-z0-9]+", " ", text.lower()).split() if len(t) > 2 and t not in _STOP
    }


def _title_ratio(title: str, text: str) -> float:
    want = _tokens(title)
    have = set(re.sub(r"[^a-z0-9]+", " ", text.lower()).split())
    return sum(1 for t in want if t in have) / max(1, len(want))


def _same_text(a: str, b: str) -> bool:
    """Equal after case and everything but letters and digits are dropped."""

    def norm(s: str) -> str:
        return "".join(ch for ch in s.casefold() if ch.isalnum())

    return norm(a) == norm(b)


def cache_path(c: dict[str, Any], raw_papers: Path) -> Path:
    """Location of a cached file: its registry path with ``raw_papers/`` replaced by the folder given."""
    parts = Path(c["path"]).parts
    if not parts or parts[0] != "raw_papers":
        raise ValueError(f"cache path does not start with raw_papers/: {c['path']}")
    return raw_papers.joinpath(*parts[1:])


def is_scan(w: dict[str, Any]) -> bool:
    """A PDF that the registry records as a scan without a text layer."""
    return str(w["cache"].get("identity_audit") or "").startswith("scanned")


def identity_error(w: dict[str, Any], path: Path) -> str | None:
    """Return an error string if the cached file does not look like the cited work.

    The caller has made sure that ``pdftotext`` is installed and that the file is not a scan.
    """
    c = w["cache"]
    title = re.sub(r"\(.*?\)", "", w["title"])  # drop parenthetical edition notes
    if c["status"] == "cached_latex":
        # Compare against the document *head* (\\title{...} or the first lines after \\begin{document}),
        # not the whole body: common words appear everywhere in a paper and would mask a wrong file.
        best = 0.0
        for tex in sorted(path.rglob("*.tex")):
            raw = tex.read_text(encoding="utf-8", errors="ignore")
            heads = [
                m.group(1)
                for m in re.finditer(
                    r"\\title\s*(?:\[[^\]]*\])?\s*\{(.{0,400}?)\}", raw, flags=re.S
                )
            ]
            i = raw.find("\\begin{document}")
            if i >= 0:
                heads.append(raw[i : i + 2500])
            for h in heads:
                best = max(best, _title_ratio(title, re.sub(r"\\[a-zA-Z]+", " ", h)))
        return None if best >= 0.6 else f"LaTeX title/head matches only {best:.0%} of title tokens"
    try:
        text = subprocess.check_output(
            ["pdftotext", "-f", "1", "-l", "8", str(path), "-"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=60,
        )
    except Exception:
        return "pdftotext failed"
    r = _title_ratio(title, text)
    need = 0.6 if w["work_type"] == "book" else 0.7
    return None if r >= need else f"PDF first pages match only {r:.0%} of title tokens"


def registry_checks(master: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Checks that need no cache. Returns the errors and one line for each check that ran."""
    errors: list[str] = []
    ran: list[str] = []
    works: list[dict[str, Any]] = master["works"]
    by_key: dict[str, dict[str, Any]] = {}

    # --- the registry itself
    recount: Counter[str] = Counter()
    doi_owner: dict[str, str] = {}
    n_doi = n_isbn = 0
    for w in works:
        bk = w["bibkey"]
        if bk in by_key:
            errors.append(f"Duplicate bibkey in corpus_master.json: {bk}")
        by_key[bk] = w
        doi = w.get("doi")
        if doi:
            n_doi += 1
            if not DOI_RE.match(doi):
                errors.append(f"Invalid DOI syntax for {bk}: {doi}")
            other = doi_owner.setdefault(doi.lower(), bk)
            if other != bk:
                errors.append(f"DOI {doi} is used by two works: {other} and {bk}")
        isbn = w.get("isbn")
        if isbn:
            n_isbn += 1
            if not ISBN_RE.match(str(isbn)):
                errors.append(f"Invalid ISBN syntax for {bk}: {isbn}")
        c = w.get("cache") or {}
        st = c.get("status")
        if st == "cached_latex":
            recount["latex"] += 1
        elif st == "cached_pdf":
            name = PDF_ORIGIN_COUNT.get(c.get("source_origin"))
            if name is None:
                errors.append(
                    f"Unknown source_origin for the cached PDF of {bk}: {c.get('source_origin')}"
                )
            else:
                recount[name] += 1
        elif st == "missing":
            recount["missing"] += 1
        else:
            errors.append(f"Unknown cache status for {bk}: {st}")
    ran.append(
        f"registry: {len(works)} works; keys checked for uniqueness, {n_doi} DOIs and {n_isbn} "
        "ISBNs for syntax and DOIs for reuse"
    )

    counts = master.get("counts")
    if counts != dict(recount):
        errors.append(f"counts block {counts} != counts recomputed from the works {dict(recount)}")
    if master.get("total") != len(works):
        errors.append(f"total {master.get('total')} != number of works {len(works)}")
    ran.append(
        "registry: the counts block and total compared with counts recomputed from the works"
    )

    missing_keys = {
        bk for bk, w in by_key.items() if (w.get("cache") or {}).get("status") == "missing"
    }

    # --- the CSV against the registry
    if not MISSING_CSV.exists():
        errors.append(f"Missing {MISSING_CSV}")
    else:
        with MISSING_CSV.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        seen: set[str] = set()
        part_ac: set[str] = set()
        for r in rows:
            bk = r["bibkey"]
            if bk in seen:
                errors.append(f"Duplicate bibkey in the CSV: {bk}")
            seen.add(bk)
            w = by_key.get(bk)
            if w is None:
                errors.append(f"CSV key not in the registry: {bk}")
                continue
            bucket = r["bucket"]
            if bucket in ("A_zero_local_copy", "C_missing_book"):
                part_ac.add(bk)
            elif bucket.startswith("B_"):
                if bk in missing_keys:
                    errors.append(
                        f"CSV Part B lists {bk}, which has no cached copy in the registry"
                    )
            else:
                errors.append(f"Unknown CSV bucket for {bk}: {bucket}")
            doi = (r.get("doi") or "").strip()
            isbn = (r.get("isbn") or "").strip()
            if doi and not DOI_RE.match(doi):
                errors.append(f"Invalid DOI in CSV for {bk}: {doi}")
            if isbn and not ISBN_RE.match(isbn):
                errors.append(f"Invalid ISBN in CSV for {bk}: {isbn}")
            for field, mine, theirs in (
                ("DOI", doi.lower(), str(w.get("doi") or "").lower()),
                ("ISBN", isbn, str(w.get("isbn") or "")),
                (
                    "arXiv identifier",
                    (r.get("arxiv_id") or "").strip(),
                    str(w.get("arxiv_id") or ""),
                ),
                ("title", r.get("title") or "", w.get("title") or ""),
                ("authors", r.get("authors") or "", w.get("authors") or ""),
            ):
                if mine != theirs:
                    errors.append(
                        f"CSV {field} of {bk} differs from the registry: {mine!r} != {theirs!r}"
                    )
        if part_ac != missing_keys:
            only_csv = sorted(part_ac - missing_keys)[:5]
            only_reg = sorted(missing_keys - part_ac)[:5]
            errors.append(
                f"CSV Parts A and C ({len(part_ac)}) are not the works without a cached copy "
                f"({len(missing_keys)}): only in the CSV {only_csv}, only in the registry {only_reg}"
            )
        ran.append(
            f"CSV: {len(rows)} rows; keys checked for uniqueness and against the registry; Parts A "
            f"and C compared with the {len(missing_keys)} works without a cached copy, Part B with "
            "the cached works; DOI, ISBN, arXiv identifier, title and authors compared with the "
            "registry's"
        )

    # --- the BibTeX file against the registry
    if not BIB_PATH.exists():
        errors.append(f"Missing {BIB_PATH}")
    else:
        bib_txt = BIB_PATH.read_text(encoding="utf-8")
        entries = re.split(r"\n(?=@\w+\{)", bib_txt)
        bib: dict[str, str] = {}
        for e in entries:
            m = re.match(r"@\w+\{([^,]+),", e)
            if not m:
                continue
            if m.group(1) in bib:
                errors.append(f"Duplicate key in temporal_dml_2026.bib: {m.group(1)}")
            bib[m.group(1)] = e
        only_bib = sorted(set(bib) - set(by_key))
        only_reg = sorted(set(by_key) - set(bib))
        if only_bib:
            errors.append(
                f"BibTeX has {len(only_bib)} key(s) that the registry lacks: {only_bib[:5]}"
            )
        if only_reg:
            errors.append(f"BibTeX lacks {len(only_reg)} registry key(s): {only_reg[:5]}")
        for bk, e in bib.items():
            w = by_key.get(bk)
            if w is None:
                continue
            mt = re.search(r"^\s*title\s*=\s*\{\{(.*)\}\},?\s*$", e, flags=re.M)
            if not mt:
                errors.append(
                    f"BibTeX entry {bk} has no title line of the form title = {{{{...}}}}"
                )
            elif not _same_text(mt.group(1), w.get("title") or ""):
                errors.append(f"BibTeX title of {bk} differs from the registry: {mt.group(1)!r}")
            md = re.search(r"^\s*doi\s*=\s*\{(.*)\},?\s*$", e, flags=re.M)
            bib_doi = md.group(1).strip().lower() if md else ""
            if bib_doi != str(w.get("doi") or "").lower():
                errors.append(
                    f"BibTeX DOI of {bk} differs from the registry: {bib_doi!r} != {w.get('doi')!r}"
                )
        ran.append(
            f"BibTeX: {len(bib)} entries; keys checked for uniqueness and compared with the "
            "registry's; title and DOI of every entry compared with the registry's"
        )

    # --- required pages
    for rel in REQUIRED_MD:
        p = REVIEW_ROOT / rel
        if not p.exists():
            errors.append(f"Missing required Markdown file: {rel}")
        elif p.stat().st_size < 500:
            errors.append(f"Markdown file too short (<500B): {rel}")
    ran.append(
        f"pages: the {len(REQUIRED_MD)} required Markdown files checked for presence and size"
    )
    return errors, ran


def cache_checks(works: list[dict[str, Any]], raw_papers: Path) -> tuple[list[str], list[str], int]:
    """Checks of the cached files.

    Returns the errors, one line for each check that ran, and the number of cached items
    whose hash was not compared because the registry records none.
    """
    errors: list[str] = []
    n_latex = n_pdf = n_present = n_hashed = n_identity = 0
    no_hash: list[str] = []
    scans: list[str] = []

    for w in works:
        bk = w["bibkey"]
        c = w.get("cache") or {}
        st = c.get("status")
        if st not in ("cached_latex", "cached_pdf"):
            continue
        p = cache_path(c, raw_papers)
        if st == "cached_latex":
            n_latex += 1
            if not p.is_dir():
                errors.append(f"Missing LaTeX directory for {bk}: {p}")
                continue
            n_present += 1
            if not list(p.rglob("*.tex")):
                errors.append(f"No .tex files found in {p} for {bk}")
            actual_hash = sha256_dir(p)
        else:
            n_pdf += 1
            if not p.is_file():
                errors.append(f"Missing PDF file for {bk}: {p}")
                continue
            n_present += 1
            if p.stat().st_size < 10_000:
                errors.append(f"PDF too small (<10KB) for {bk}: {p.stat().st_size} bytes")
            with p.open("rb") as f:
                hdr = f.read(5)
            if hdr != b"%PDF-":
                errors.append(f"Invalid PDF header for {bk}: {hdr!r}")
            actual_hash = sha256_file(p)
        if c.get("sha256") is None:
            no_hash.append(bk)
            if c.get("source_origin") != "local_machine_copy" and bk not in HASH_REMOVED:
                errors.append(
                    f"No recorded SHA-256 for {bk}, which is not a copy held before the search"
                )
        else:
            n_hashed += 1
            if actual_hash != c["sha256"]:
                errors.append(f"SHA-256 mismatch for {bk}")
        if st == "cached_pdf" and is_scan(w):
            scans.append(bk)
        else:
            n_identity += 1
            ierr = identity_error(w, p)
            if ierr:
                errors.append(f"IDENTITY {bk}: {ierr}")

    # No stray non-PDF file in the PDF folder
    pdf_dir = raw_papers / "pdf"
    if pdf_dir.exists():
        for pf in pdf_dir.glob("*.pdf"):
            with pf.open("rb") as f:
                if f.read(5) != b"%PDF-":
                    errors.append(f"Non-PDF file in raw_papers/pdf/: {pf.name}")

    ran = [
        f"cache: {n_latex} LaTeX trees and {n_pdf} PDFs listed by the registry, {n_present} of them "
        "found; %PDF- header and minimum size of the PDFs checked",
        f"cache: SHA-256 of {n_hashed} of the {n_latex + n_pdf} cached items compared; {len(no_hash)} "
        "have no recorded hash and were not compared",
        f"cache: title tokens of {n_identity} of the {n_latex + n_pdf} cached items compared; "
        f"{len(scans)} scanned PDF(s) without a text layer not compared"
        f"{': ' + ', '.join(scans) if scans else ''}",
    ]
    return errors, ran, len(no_hash)


def report_failure(errors: list[str]) -> None:
    print(f"\nFAILED with {len(errors)} error(s):", file=sys.stderr)
    for e in errors[:40]:
        print(f"  - {e}", file=sys.stderr)
    if len(errors) > 40:
        print(f"  ... and {len(errors) - 40} more", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument(
        "--raw-papers",
        type=Path,
        default=REVIEW_ROOT / "raw_papers",
        metavar="DIR",
        help="folder holding latex/ and pdf/ (default: raw_papers/ beside the review)",
    )
    raw_papers: Path = parser.parse_args(argv).raw_papers.expanduser().resolve()

    if not MASTER_PATH.exists():
        print(f"FAIL: missing {MASTER_PATH}", file=sys.stderr)
        return 1
    master: dict[str, Any] = json.loads(MASTER_PATH.read_text(encoding="utf-8"))
    works: list[dict[str, Any]] = master["works"]
    print(f"Loaded corpus_master.json: {len(works)} works")

    errors, ran = registry_checks(master)
    print("Registry checks run:")
    for line in ran:
        print(f"  - {line}")

    not_run: str | None = None
    n_no_hash = 0
    if not raw_papers.is_dir():
        not_run = (
            f"the full-text cache is absent ({raw_papers}). It is not part of the repository; "
            "pass its location with --raw-papers DIR"
        )
    elif shutil.which("pdftotext") is None:
        not_run = (
            "the title-token check of the cached PDFs needs `pdftotext` (poppler-utils), which is "
            "not on PATH; no cache check was run"
        )
    else:
        cache_errors, cache_ran, n_no_hash = cache_checks(works, raw_papers)
        errors += cache_errors
        print("Cache checks run:")
        for line in cache_ran:
            print(f"  - {line}")

    if errors:
        report_failure(errors)
        if not_run:
            print(f"NOT RUN: the cache checks: {not_run}.", file=sys.stderr)
        return 1
    if not_run:
        print("The registry checks listed above passed.")
        print(
            f"NOT RUN: the cache checks (hashes, PDF headers, title tokens): {not_run}.",
            file=sys.stderr,
        )
        return 2
    print(
        f"Every check listed above passed. {n_no_hash} cached item(s) have no recorded SHA-256 and "
        "were counted, not compared. No statement, quotation, year or DOI resolution was checked."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
