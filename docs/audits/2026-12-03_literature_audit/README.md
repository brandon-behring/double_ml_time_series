# Literature audit of 3 December 2026

**The two literature reviews of 2 December 2026 are maps, not evidence.** Each held wrong
statements that its own checks could not detect. Both are now in the repository, corrected in
place, each with an errata file. This folder records what was checked, what was corrected, and
what the literature implies for the package, its benchmarks and its tests.

The question asked: read all the literature research in the repository, say what it implies,
and audit the earlier attempts skeptically.

## Files

| File | Holds |
|---|---|
| [`implications.md`](implications.md) | What the literature says, what the code does (`file:line`), and what follows, by issue |
| [`corrections.md`](corrections.md) | Was / now / evidence: 19 corrections to the review of 177 works, 8 to the review of 161 works, 7 to this audit's own plan |
| [`source-checks.md`](source-checks.md) | 46 quotations from cached primary sources, each with the work, its version, the file (and the line, for the 45 taken from LaTeX sources), and the file's SHA-256 |
| [`quotes.json`](quotes.json), [`verify_quotes.py`](verify_quotes.py) | The record behind that page and the program that checks it against the cache |
| [`crossref-doi-checks.csv`](crossref-doi-checks.csv) | The 108 DOIs of the review of 177 works as the registry held them before correction 1.6, and the corrected one, each queried at Crossref on 3 December 2026 (109 rows) |
| [`acquisition-list.md`](acquisition-list.md), [`acquisition-checks.csv`](acquisition-checks.csv) | 35 works to obtain on few clusters, cluster variance and the block bootstrap; each checked at Crossref, none read |

The two reviews: [161 works](../../research/2026-12-02_dml_time_series_review/README.md)
([errata](../../research/2026-12-02_dml_time_series_review/ERRATA.md)) and
[177 works](../../literature_review_2026_12/README.md)
([errata](../../literature_review_2026_12/ERRATA.md)).

## Verdict on each earlier attempt

| Attempt | Verdict | Basis |
|---|---|---|
| May 2026 dossier of 160 papers (`docs/research/`, top level) | A search list, not evidence. Its statement that all 163 entries were verified (line 90 of `docs/research/README.md` at `5c34138`; line 109 once this pull request has merged) does not hold | The audit of 19 November found four stored links that lead to other works and two that returned HTTP 404 (`docs/audits/2026-11-19_time_series_dml/05-literature.md:25`). The counts disagree as well: `docs/research/bib_ledger.yml` holds 174 entries at `5c34138`, each with `status: verified`, where that README says 163 |
| May dataset dossier (`docs/research/datasets/`) | Not assessed as a whole. Its benchmark page lists 21 sets, none a known-truth benchmark for one time series; it describes as clustered or panel data only generators of DoubleML's suite, and it lists the ACIC 2022 data challenge without describing its structure | `04_benchmark_dgp.md` read in full; `03_replication_packages.md` read by heading only; the pages on macroeconomic series (`01_fred_macro_timeseries.md`) and on panels (`02_admin_panel_surveys.md`) and the overview are not part of this basis |
| Audit of 19 November, `05-literature.md` | Relied on, not re-run | Its findings on the May dossier were not re-run here |
| Mathematical review of 22 November (`docs/audits/2026-11-22_mathematical_review/`) | The strongest record: 18 works checked at the level of the passage, with simulations and the issues #50 to #58. One note of it is wider than its source: it reads Ciganovic et al. as support for "two-sided folds without a gap" (`literature.md:83`), where the scheme trains on the larger side only, except in the central fold of an odd K (`ciganovic-larger-side`) | Its `literature.md`, `checks.py` and `summary.csv`; this audit re-read the passages it relies on for the fold schemes and re-used its archive |
| PanelDML design gate of 27 November | A comparison of Clarke and Polselli with Fuhr and Papies by section and equation; it already quotes four of the five within-group biases of Clarke and Polselli's simulation table (lines 14-17; the fifth, 0.754 with CART, is not quoted) | `docs/plans/active/2026-11-27_paneldml_design_gate.md`; this audit read the other rows of the simulation table and the variance passage in the sources (`clarke-cre`, `clarke-fd`, `clarke-wg`, `fuhr-variance`) |
| Review of 161 works, 2 December | Its cached files are the catalogued works (the independent integrity check; not re-run by the author), at least 21 of them in an earlier version than the one whose DOI is cited; its counts hold after two were corrected; its reading is shallow | [Errata](../../research/2026-12-02_dml_time_series_review/ERRATA.md): 8 corrections; 67 of 152 notes at the level of the abstract or of context only |
| Review of 177 works, 2 December | Several wrong statements on the fold schemes, on the package and on one DOI; its checker tested none of them | [Errata](../../literature_review_2026_12/ERRATA.md): 19 corrections |

The review of 177 works does not use the mathematical review, and it presents as open two
comparisons that were run on 22 November: two-sided against forward folds (#53), and the
fixed-b, cosine and prewhitened intervals (#54). The review of 161 works starts from the
mathematical review's literature page and links it (in its `search-log.md` and `review.md`).
A search of its pages for the mathematical review by name, for #53 and #54 and for the names
of the review's result files found no use of the simulation results. By title, neither review
holds a work on inference with few clusters, on cluster variance beyond Chiang, Kato, Ma and
Sasaki, or on the block bootstrap ([`implications.md`](implications.md), section 10, gives the
search). One title of the review of 161 works, on small samples and short panels, is a
candidate that was not read.

## What the audit adds

Each item is set out in [`implications.md`](implications.md).

- The default fold layout of `TemporalPLRDML` matches none of the six schemes read here
  exactly. Its training rule is that of Lewis and Syrgkanis's progressive scheme; it scores
  more blocks than they do, and the package states no martingale condition (section 1).
- Part of the shortfall of the default standard error is deterministic: for AR(1) scores its
  expectation has an exact value, which a test of the oracle pull request pins (section 2,
  #54). The test does not measure coverage.
- Exact tests, on two designs, of what the partially linear slope estimates (section 3, #55).
- The mechanism that #110 calls plausible is in the code, and its closed form for period
  effects is pinned by tests; whether it accounts for the whole of #110's shortfall is not
  established. Two of the sources read name the problem: Wu, Sun and Xiao change the folds and
  state a variance estimator for their own estimators, which was not read here, and Fuhr and
  Papies call the variance unsettled. No passage read here covers the layout `PanelDML` uses
  (section 5).
- That Clarke and Polselli's simulation table, of which the design gate quoted the
  within-group rows, has not been replayed with `PanelDML` (section 9).
- A frozen protocol, not run, for a study of fold geometry (a separate pull request).

The tests are in a separate pull request (#111, branch `test/literature-oracles`). They pin
what the estimators and the variance formulas return today, the standard-error shortfalls
included. None measures coverage. They do not change the package.

## Method

1. The statements of every earlier attempt were read.
2. The statements on which a design decision would rest were read again in the cached primary
   sources. Each is recorded with its quotation, file, line and hash, and a program confirms
   that the quotation is in the file (`verify_quotes.py`). That a statement follows from its
   quotation is a reading, and is the author's.
3. The code was read on `main`, first at `d6d41c4` with pull request #109 and then at the merge
   commit `5c34138`. Every `file:line` of the repository in this folder was checked at
   `5c34138`. The lines of `hac.py` are those of temporalcv 2.2.0, the version that `uv.lock`
   pins at that commit; the lines of the source checks are lines of the cached files.
4. Five independent read-only checks were run by agents that had not seen the author's
   conclusions: the integrity of each December review, a map of the tests and benchmarks, an
   attempt to refute the author's closed forms numerically, and a benchmark design. Their
   reports are not in the repository. A finding of theirs is stated here as a fact only where
   the author re-ran it or a test pins it; otherwise the text names the independent check as
   its source.
5. Crossref was queried for the 108 DOIs of the review of 177 works as its registry held them,
   for the DOI that correction 1.6 put in place of one of them, and for the 35 works of the
   acquisition list. The arXiv API was queried for the versions of four preprints. For the 14
   other preprints quoted, the file quoted has the same SHA-256 as a member of the archive
   that the review of 161 works holds under the version recorded (its `artifact-manifest.csv`
   gives the versions). Only public identifiers and titles were sent.
6. A read-only review of this record for overclaims re-ran the checks before the pull request
   opened. Where `implications.md` gives a figure that this review computed, it says so.

## What was not checked

- **Most statements of the two reviews.** The audit checked their counts, their files, their
  identifiers and a sample of statements. A statement that is not in the errata was not
  thereby confirmed.
- **Proofs and journal texts.** Passages were read in the cached preprints. Where a work is
  cited by a journal DOI, the journal text was not compared with the preprint.
- **The May dossier**, beyond what the audit of 19 November found.
- **The May dataset dossier, beyond its benchmark page.** Its pages on macroeconomic series
  and on panels and its overview are not part of the verdict's basis.
- **The DOI file of the review of 161 works** (239 identifiers) as a whole. 65 of its DOIs are
  shared with the other review as corrected and were re-checked there.
- **Years and authors in the Crossref table.** `crossref-doi-checks.csv` records the year and
  the first author that Crossref gives beside the registry's. Seven years differ, each by one,
  and were not reconciled.
- **The works of the acquisition list.** None was read.
- **Numbers that no test pins.** `implications.md` marks each of them.
  - The standard-error fractions and the same-fold and different-fold shares for the
    configuration of #110 with unit and period effects and a ridge dictionary were computed by
    the independent refutation pass.
  - The exact fraction for the Lazarus rule (0.932) was computed by the refutation pass and
    reproduced by the review of this record.
  - The panel fractions at 4 and 64 periods and for a t(3) treatment were reported by the
    review of the tests and recomputed by the review of this record.
  - The figures of section 2 for the archived cell (the ratio of the mean standard error to
    the sampling SD, the coverage under permutation, the correlation) were computed from the
    archived draws for this audit.
- **The first-order boundary derivation** of `implications.md`, section 1. It is the author's
  algebra, and no simulation has tested it. The archived cells with tree learners at several
  gaps were not examined against it.
- **Versions.** The version of the cached copy of Bojinov, Rambachan and Shephard is not
  recorded. The cached PDF of Lazarus et al. is a manuscript dated 14 July 2018; which
  circulated version it is was not established. The version labels of the archive of the
  review of 161 works, on which 14 recorded versions rest, were not checked against arXiv.
- **The one quotation from a PDF, under other versions of `pdftotext`.** The checker reads the
  PDF of Lazarus et al. through `pdftotext`, and the quotation is of the text that program
  extracts. It was checked with version 26.01.0 of Poppler only.
- **The end-to-end review of 22 November.** Its literature page is not in the repository; it
  was read in the working copy and is not cited here.

No study was run for this audit. The closed forms were checked numerically, and one test of
the oracle pull request computes three fractions, each the root of a ratio of two expectations
averaged over 2,000 random treatment paths.

## Re-running the checks

The full-text caches are third-party papers and are not in the repository. With a cache
folder `DIR` that holds `latex/` and `pdf/`:

```bash
python -I docs/audits/2026-12-03_literature_audit/verify_quotes.py --cache DIR
python -I docs/literature_review_2026_12/scripts/verify_corpus.py --raw-papers DIR
venv/bin/python -m pytest test/docs/test_literature_audit_quotes.py --no-cov -q
```

On 3 December 2026 the first printed "46 of 46 quotations found with the recorded hash and
line". The second found the 136 cached items that the registry lists (114 LaTeX trees and
22 PDFs) and ended with "Every check listed above passed. 17 cached item(s) have no recorded
SHA-256 and were counted, not compared. No statement, quotation, year or DOI resolution was
checked." The third passed (20 tests).

With a cache folder that is absent, the first stops with status 2 and reports that no
quotation was checked. The second reports that its cache checks did not run, runs its
registry checks, and also ends with status 2. With no `--cache` argument, or with `--cache`
and `--render` together, the first stops with a usage error, also with status 2. The first
needs `pdftotext` for the one quotation that is taken from a PDF, and reports that quotation
as failed where the program is missing. The third needs no cache: it tests the checker on
small files and confirms that `source-checks.md` is what the checker renders from
`quotes.json`; it does not show that the quotations are in the sources.
