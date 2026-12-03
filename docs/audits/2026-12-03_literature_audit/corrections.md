# Corrections

Three lists: what this audit corrected in each of the two December reviews, and what it
corrected in its own plan. Each row gives what was said, what is said now and the evidence.
The full entries for the two reviews, with the places changed, are in their errata; the rows
below point to them by number. A name in code type is an entry of the
[source checks](source-checks.md).

## 1. The review of 177 works

Errata: [`docs/literature_review_2026_12/ERRATA.md`](../../literature_review_2026_12/ERRATA.md).

| # | Was | Now | Evidence |
|---|---|---|---|
| 1.1 | Reverse cross-fitting trains on everything outside the block | It trains on the larger side only; early folds on later rows, late folds on earlier rows, the central fold of an odd fold count on both sides | `ciganovic-larger-side`, `ciganovic-fold-rule` |
| 1.2 | The buffered designs do not use future data | All three are two-sided | `semenova-neighbours`, `ballinari-two-sided`, `yu-two-sided` |
| 1.3 | `TemporalPLRDML` is a forward, gap-buffered design of type (A) | Forward, expanding, `gap=0` by default; not type (A), and among the designs of that review's tables nearest to the forward adjacent windows of type (C). Those tables have no row for the progressive scheme of Lewis and Syrgkanis, whose training rule (all earlier blocks, no buffer) the default shares ([`implications.md`](implications.md), section 1) | `dml_ts/dml/temporal_plr_dml.py:337-338`, `:396-399`; `tan-forward-rolling`, `tan-no-buffer`; `lewis-progressive` |
| 1.4 | "Fold geometry may matter more than fold size", for one series too | Limited to networks and panels; withdrawn for one series | `gradina-title`, `gradina-units`, `gradina-panel` |
| 1.5 | Two papers "point the same way" against tuning on predictive loss | Contested: Ballinari and Wehrli recommend predictive loss | `ballinari-loss`, `ciganovic-tuning` |
| 1.6 | Adamek, Smeekes and Wilms: `10.1093/ectj/utae017` | `10.1093/ectj/utae012` | Crossref, 3 December 2026 ([`crossref-doi-checks.csv`](crossref-doi-checks.csv)) |
| 1.7 | 108 DOIs "all Crossref title-checked" | 108 DOIs, resolution and title re-checked on 3 December 2026; one was wrong (1.6) | the same file |
| 1.8 | 63 "preprint-only" works | 63 works with an arXiv identifier and no DOI in the registry; 9 have a venue, 3 have a DOI the registry lacks | the registry; Crossref |
| 1.9 | 47 works dated 2025 or 2026 | 45 | the registry's `year` field |
| 1.10 | 37 articles "missing on this computer" | Missing from this review's cache; 21 are in the other review's cache | DOI match of the two catalogues |
| 1.11 | Three rows of the comparison matrix (Lewis and Syrgkanis; Semenova et al.; Newey-West and Andrews) | Each restated from the source or the registry | `lewis-progressive`, `lewis-second-half`, `semenova-neighbours`, `semenova-application` |
| 1.12 | A footnote misreported an author name in the BibTeX file | It reports what the file holds | the BibTeX file |
| 1.13 | Five quotations differed from the source in wording | Restored, or marked as paraphrase | `bojinov-abstract`, `bach-did-abstract`, `zheng-abstract`, `baiardi-abstract` |
| 1.14 | `bickel1998efficient`: year 1992 and a series name as publisher in the BibTeX entry, both from the Crossref record of another book that the registry stored | 1998, Springer (from the registry; not checked against a library record); the stored record removed | the registry entry |
| 1.15 | Author order of `ham2026confidenceseq` and `bach2024doublemlr` | Crossref's order | Crossref, 3 December 2026 |
| 1.16 | The checker ended with "ALL VERIFICATION GATES PASSED"; its reconciliation of the registries compared one count; it could not run without the cache beside it, and without `pdftotext` it skipped the title check of every PDF and still passed | It compares registry, CSV and BibTeX file key by key and field by field and checks the `counts` block; it takes `--raw-papers DIR`, lists the checks that ran as what was compared, fails for a cached item without a recorded hash other than the 17 of Part 2, and exits with status 2 when the cache or `pdftotext` is absent | the script, and copies of the folder with one planted error each |
| 1.17 | Panel coverage of 52.4% and 90.6% and four HAC coverage figures, all linked to `docs/CURRENT_STATUS.md`, which holds none of 52.4, 90.6, 60.5 or 89.0 | The stress study's 243, 452 and 451 of 500, and the HAC figures, each linked to the audit page that holds it | `docs/audits/2026-11-19_time_series_dml/10-property-tests-and-falsification.md`, `README.md` and `04-reproducibility.md` of that folder |
| 1.18 | A chapter map of nine rows whose names are not the chapters' titles ("Dynamic treatment effects (`TemporalPLRDML`)", "Production pipeline") | Ten rows with the titles of the chapters | the `\chapter{…}` line of each `chapters/chapter_NN.tex` |
| 1.19 | Six statements that claimed more than was shown: the scope of Kolesár and Plagborg-Møller's result, "the verifier now guards against recurrence", the niche of `dml_ts`, re-creating the cache from the registries, "no arXiv preprint", and a count of the May list of books | Each narrowed to what its source shows | the cached abstract of `kolesar2025nonlinear`; the checker; `docs/research/books_to_acquire.md` |

## 2. The review of 161 works

Errata: [`docs/research/2026-12-02_dml_time_series_review/ERRATA.md`](../../research/2026-12-02_dml_time_series_review/ERRATA.md).

| # | Was | Now | Evidence |
|---|---|---|---|
| 1.1 | A note and a table row cited "Fig. 2" of a paper, labelled as read in the primary source | Marked: no copy was obtained | four HTTP 403 responses in `retrieval-log.csv`; no file in the manifest |
| 1.2 | Three anchors pointed at the wrong label (Yu et al.; Ciganovic et al.; Kolesár and Plagborg-Møller) | The labels that hold the statement | `yu-buffer`, `yu-buffer-rate`, `ciganovic-larger-side`, `kolesar-negative-weights` |
| 1.3 | Ciganovic et al. cited as the "July 2026 journal version" | The journal record; the text read was arXiv v2 | the manifest |
| 1.4 | Author fields "Leeper, Walker and Yang (2013)" and "Ramey (2016)" | The authors' names | first pages of the cached working papers |
| 1.5 | "102 original LaTeX source archives"; "318 retrieved … artifacts" | 100 archives and 2 gzipped `.tex` files; 318 marked as not reproducible | `artifact-manifest.csv`, `retrieval-log.csv` |
| 1.6 | A link to a file that is not in the repository | Plain text | `main` |
| 1.7 | The copies came from publisher, author, arXiv and repository pages; "Each stored file has a SHA-256 and provenance record" | Six copies came from other third-party pages; the manifest gives a provenance entry for each file, a SHA-256 for 205 of 254 and a source URL for 242 | `artifact-manifest.csv` |
| 1.8 | "201 ledger entries" | 174, the entries of the committed `docs/research/bib_ledger.yml`; 201 was the count of an uncommitted working copy | the file at `5c34138` |

## 3. This audit's own plan

The plan's section on implications was written before two independent checks had reported.
The keys below refer to the table of that section, section D of the plan as approved. The
table is not reproduced in the
[plan record](../../plans/active/2026-12-03_literature_audit.md), so the "Was" column quotes
it. The rows give what the two checks changed, what was found while the tests were written,
and what a read-only review of this record changed before the pull request opened:

| Plan, section D | Was | Now | Evidence |
|---|---|---|---|
| Row 1 | "The default matches none of the published designs." | It matches none of the six schemes read here exactly. Its training rule (all earlier rows, no buffer) is that of Lewis and Syrgkanis's progressive scheme, which scores the second half of the blocks where the default scores every block after the first. With Tan et al. it shares forward training on adjacent windows and differs in the expanding window and the HAC variance. An intermediate wording, "nearest to Tan et al.", was withdrawn by the review of this record | `lewis-progressive`, `lewis-second-half`, `tan-forward-rolling`, `tan-no-buffer`, `tan-variance` |
| Row 2 | "the default SE is 0.858 of the truth by the kernel alone" at 500 rows | 0.858 is the limit for a fixed bandwidth; the exact expectation at 500 rows is 0.8496 (0.7552 at 100) | pinned by `test_bartlett_expectation_on_ar1_scores_is_short_of_the_variance_of_the_mean` (oracle pull request) |
| Row 2 | "a coverage ceiling of 90.7%" | Not a ceiling: the archived oracle fits of the design with both residuals AR 0.8 (415 scored rows) cover 88.4%. An intermediate explanation, that the standard error and the absolute error are correlated, was withdrawn by the review of this record: their correlation in those draws is 0.03 | `docs/audits/2026-11-22_mathematical_review/summary.csv:345`; `draws.csv.gz` of the same folder, computed for this audit and not pinned |
| Row 2 | "the Lazarus rule gives 0.963" | 0.963 is the limit; the exact fraction is 0.932 | refutation pass; reproduced by the review of this record; not pinned by a test |
| Row 3 | The slope equals the average partial effect "for symmetric residuals" | For a quadratic dose response and a residual independent of the controls, when `E[g2] E[nu^3] = 0`; with a cubic term symmetry is not enough | pinned by the dose-response tests of `test/dml/test_scientific_oracles.py` (oracle pull request) |
| Row 5 | (first derivation, not in the plan's text) SE fraction 0.933 for period effects alone; `4qr/(np)` for the addition from the dictionary | 0.928 with CR1's factor and centring; the rule is withdrawn (it overstates by a third at 3 folds and by a factor of two at 24) | pinned by `test/dml/test_panel_cross_fold_dependence.py` (0.928, and that 0.933 is too high); refutation pass (the rule) |
| Row 11 | Issue column "#58" | The defect is recorded upstream as temporalcv#59, which is open | the upstream issue |

One step was taken out of the plan's order: pull request #109 was merged before Step 0 (the
restoration of the primary checkout) had run. Nothing depended on the order.
