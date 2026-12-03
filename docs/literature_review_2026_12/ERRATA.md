# Errata to the review of 177 works

This review was written in one automated pass on 2 December 2026. It was audited on
3 December 2026 ([audit record](../audits/2026-12-03_literature_audit/README.md)) and landed in
the repository with the corrections below made in place. The uncorrected text is not in the
repository.

- Part 1 lists every statement that was corrected: what it said, what it says now, and the
  evidence.
- Part 2 lists what was changed for publication without changing a statement.
- Part 3 lists what is known to be wrong, unchecked or incomplete and was left as it is.

Evidence given as a name in code type, such as `ciganovic-larger-side`, is an entry of the
audit's [source checks](../audits/2026-12-03_literature_audit/source-checks.md): the quoted
passage, its file and line in the cached source, and the file's SHA-256. Crossref results are
in the audit's [`crossref-doi-checks.csv`](../audits/2026-12-03_literature_audit/crossref-doi-checks.csv).

## 1. Corrections

### 1.1 What reverse cross-fitting trains on

- **Where:** `themes/02_single_series_dependent_dml.md`, section 1, row B;
  `themes/06_temporal_cv_and_hac_inference.md`, section 1, row "Reverse cross-fitting";
  `01_taxonomy_and_comparison_matrix.md`, row `ciganovic2026dmltimeseries`.
- **Was:** "auxiliary sample is *everything outside* the block, including future observations"
  (Theme 2); "auxiliary = everything outside the block" (Theme 6); "auxiliary = all outside
  the block" (the matrix).
- **Now:** the auxiliary sample is the larger side of the series outside the block. Folds in
  the first half are trained on later observations only, folds in the second half on earlier
  observations only, and the central fold of an odd fold count on both sides. Theme 6 and the
  matrix give the first of these sentences.
- **Evidence:** `ciganovic-larger-side` ("RCF drops the smaller side of the auxiliary sample"),
  `ciganovic-fold-rule`.

### 1.2 Whether the buffered designs use future data

- **Where:** `themes/02_single_series_dependent_dml.md`, section 3, rows "Uses future data to
  fit nuisances" and "Natural for real-time forecasting use"; `00_executive_synthesis.md`,
  finding 1.
- **Was:** "No" and "Yes" for the buffered designs (A); "**Yes**" without qualification for
  reverse cross-fitting (B).
- **Now:** the buffered designs are two-sided, so they use future data and are not natural for
  real-time use; reverse cross-fitting uses future data in the first half of the folds. The
  adjacent windows (C) are marked as a forward rolling window. Finding 1 of the synthesis says
  that the buffered designs it cites are all two-sided.
- **Evidence:** `semenova-neighbours`, `ballinari-two-sided`, `yu-two-sided`: each of the three
  papers listed under (A) trains on both sides of the held-out block. `ciganovic-fold-rule`.

### 1.3 Where `TemporalPLRDML` stands

- **Where:** `themes/02_single_series_dependent_dml.md`, section 4, first item;
  `00_executive_synthesis.md`, finding 1.
- **Was:** "`TemporalPLRDML` is a forward, gap-buffered design" and "a **forward, gap-buffered
  design (A)**".
- **Now:** by default it trains on earlier rows only, in an expanding window, with `gap=0`.
  Among the designs of Theme 2's tables, that layout is nearest to the forward, adjacent
  windows of design (C). It is not design (A). The tables have no row for the progressive
  scheme of Lewis and Syrgkanis, whose training rule (all earlier blocks, no buffer) the
  default shares; the default scores every block after the first, where they score the second
  half.
- **Evidence:** `dml_ts/dml/temporal_plr_dml.py:337-338` (the defaults `n_splits=5`, `gap=0`)
  and `:396-399` (`expanding=True`), at `main` `5c34138`. `tan-forward-rolling`,
  `tan-no-buffer`, `tan-variance` for design (C); `lewis-progressive`, `lewis-second-half` for
  the progressive scheme.

### 1.4 Fold geometry

- **Where:** `00_executive_synthesis.md`, finding 2; `themes/02_single_series_dependent_dml.md`,
  section 4, second item, section 1, row E, and the subsection on fold design;
  `01_taxonomy_and_comparison_matrix.md`, row `gradina2026folddesign`.
- **Was:** "**Fold geometry may matter more than fold size.**" and "it adds **Gradina (2026)**
  as a reason to also test fold *geometry*, not just fold *size*."; in row E "Applies to
  networks and panels; time series enter via cycles"; in the subsection "Implication for time
  series: keeping neighbours together in a fold is the *opposite* of what minimises variance,
  provided validity is preserved."; in the matrix "motivates fold-geometry tests".
- **Now:** the finding is limited to networks and panels, and the second statement is
  withdrawn. Gradina's paper designs folds of units; it does not treat folds of time points in
  one series. Row E says so, the "implication for time series" is deleted, and the matrix reads
  "not applicable to one series".
- **Evidence:** `gradina-title`, `gradina-units`, `gradina-panel`. The cycles of the paper are
  rings of units, not of time points: "Each of $g$ independent clusters is a cycle of $m = 12$
  units observed for $p = 16$ periods" (`main.tex`, line 845, of the cached source). The paper
  is a preprint by one author, submitted on 1 December 2026 (arXiv:2612.01764v1, arXiv API on
  3 December 2026).

### 1.5 Learner selection

- **Where:** `themes/08_software_and_benchmarks.md`, section 2; `00_executive_synthesis.md`,
  finding 3; `themes/02_single_series_dependent_dml.md`, section 4, third item.
- **Was:** "The two papers point the same way: do not tune nuisance learners on out-of-sample
  MSE alone." and the headline "**Tuning nuisance learners on predictive loss is not safe for
  the causal score.**"
- **Now:** the question is called contested. The review did not read the conclusions of Bach
  et al. (its own entry says so), and it left out that Ballinari and Wehrli recommend selection
  by predictive loss. Theme 2 no longer calls the result of Ciganovic et al. "a direct warning"
  for the choice of learners.
- **Evidence:** `ballinari-loss`, `ciganovic-tuning`.

### 1.6 The DOI of Adamek, Smeekes and Wilms

- **Where:** eight places: `02_missing_papers_doi_list.md`, `03_local_cache_inventory.md`,
  `04_legacy_ledger_corrections.md` (where it was presented as a correction of the May ledger),
  `evidence_cards/single_series_and_irf.md`, `registries/missing_papers_dois.csv`,
  `registries/temporal_dml_2026.bib` and `registries/corpus_master.json` (the entry and its
  stored Crossref record). It also stood in one of the pipeline scripts, which are not
  published (Part 2).
- **Was:** `10.1093/ectj/utae017`, with the stored Crossref record "Royal Economic Society
  Annual Conference 2021 Sargan Lecture", pages Ci-Cii, and `doi_verified: true`. The BibTeX
  entry carried the pages of that record, `pages = {Ci-Cii}`, and `journal = {Econometrics
  Journal}`.
- **Now:** `10.1093/ectj/utae012`, with the record of the cited paper. The BibTeX entry reads
  `journal = {The Econometrics Journal}`, `volume = {27}`, `number = {3}`,
  `pages = {323--342}`.
- **Evidence:** Crossref on 3 December 2026. `…/utae017` resolves to the Sargan Lecture
  notice. `…/utae012` resolves to "Local projection inference in high dimensions", *The
  Econometrics Journal* 27(3), 323-342 (2024), by Adamek, Smeekes and Wilms, published online
  on 17 April 2024. The review of 161 works had the right DOI.

### 1.7 What was checked about the DOIs

- **Where:** `README.md`, table "Numbers"; `02_missing_papers_doi_list.md`, title and opening;
  the header of `registries/temporal_dml_2026.bib`; `03_local_cache_inventory.md`, summary
  table and two column headings; `04_legacy_ledger_corrections.md`, sections 3 and 4;
  `README.md`, "Known limitations".
- **Was:** "Works with a published DOI, all Crossref title-checked | 108" and "Every DOI listed
  below has been **title-verified against the Crossref API**"; "% All journal DOIs verified
  against Crossref title metadata." (BibTeX header); "Verified DOI" in the title of `02`, in
  headings of `03` and `04` and in "Verified DOIs / ISBNs logged"; "Crossref-verified" twice in
  `04`, once for the table that held the wrong DOI of 1.6; "Verified DOI" as a column heading
  of the table of `02`; "Preprint-to-Journal Upgrades Verified Through December 2026" as the
  heading of section 4 of `04`; and, in "Known limitations" of `README.md`, that the DOIs of
  the 41 uncached works "were checked against Crossref".
- **Now:** "Works with a DOI | 108 (104 published works and 4 working papers; resolution and
  title re-checked at Crossref on 3 December 2026)". The other places say "DOI", or that the
  DOIs were re-checked at Crossref on 3 December 2026; the heading of section 4 of `04` says
  "Recorded" for "Verified", and "Known limitations" no longer says that the DOIs were
  checked.
- **Evidence:** the audit queried all 108 DOIs on 3 December 2026. All resolve. 107 titles
  match the registry (106 at a similarity of 0.9 or more; `rosenbaum2002observational` at 0.857
  because the registry title carries an edition note). One did not match (1.6). By Crossref
  type: 97 journal articles (one of them the Federal Reserve Bank of Dallas working paper
  `10.24149/wp2616`), 3 monographs, 2 edited books, 2 books, 1 book chapter, 2 posted contents
  (SSRN) and 1 report (NBER). The registry's own notes show that the first claim was not what
  was done: of the 108 entries, 89 record a title similarity, 11 record `crossref_verified`
  without one (the wrong DOI among them), 4 record a hand-entered `crossref_verified_fix`,
  2 record `crossref_verified_book_title` and 2 `discovered_via_openalex_verified_crossref`.

### 1.8 "Preprint-only" works

- **Where:** `README.md`, table "Numbers".
- **Was:** "Preprint-only works (arXiv, no DOI yet) | 63".
- **Now:** "Works with an arXiv identifier and no DOI in the registry | 63", with the two
  qualifications below.
- **Evidence:** 9 of the 63 carry a proceedings or journal venue in the registry itself
  (`chernozhukov2022riesznet`, `lewis2021dynamic`, `bica2020crn`,
  `melnychuk2022causaltransformer`, `li2020gnet`, `kallus2020doublerl`, `bach2022doublemlpy`,
  `mackey2018orthogonal`, and `bach2024hyperparam`, whose venue reads "arXiv preprint (CLeaR
  2024)"). Three more have a DOI that the registry lacks (Crossref, 3 December
  2026): `kolesar2025nonlinear` `10.1080/07350015.2025.2539478` (*Journal of Business &
  Economic Statistics*), `montielolea2026lpdoublerobust` `10.3982/ecta23345` (*Econometrica*),
  `lal2026representative` `10.1007/978-3-032-37679-4_16` (a chapter in *Lecture Notes in
  Computer Science*). The registry was not extended with them (Part 3).

### 1.9 Works dated 2025 or 2026

- **Where:** `README.md`, table "Numbers".
- **Was:** 47. **Now:** 45.
- **Evidence:** the `year` field of `registries/corpus_master.json`: 18 works dated 2025 and 27
  dated 2026.

### 1.10 "Missing on this computer"

- **Where:** `02_missing_papers_doi_list.md`, opening, summary table, the heading of Part A
  and the heading and first paragraph of Part C; `README.md`, table "Numbers", "What to read"
  and "Known limitations"; `00_executive_synthesis.md`, "Full-text coverage";
  `03_local_cache_inventory.md`, summary table; the cache notes of Themes 1, 2, 3, 4, 6, 7
  and 8, and the heading of section 5 of Theme 4; `evidence_cards/inference_and_splitting.md`
  and `evidence_cards/bridges_experiments_did_drl.md`; `00_executive_synthesis.md`, the item
  "Corrections were needed along the way".
- **Was:** papers "**missing on this computer**"; Part A as articles "with **no PDF and no
  LaTeX** anywhere on this computer" and as "Zero Local Copy"; books of which "no *verified*
  copy exists on this computer", "Not Found on Disk"; "No verified local copy"; "no local full
  text", "no local text", "no local copy", "not on disk", "Strictly Missing" and "Missing" in
  the themes, the inventory and the cards; "(mostly without local copies)" in the heading of
  Theme 4; "several local files were different works" after "an identity audit" in the
  synthesis.
- **Now:** missing from this review's cache, or "not in this review's cache"; "several
  candidate copies were different works" after "an identity check" (the word audit is kept for
  the audit of 3 December 2026). The cache note
  of Theme 1 adds that three of its six uncached classics are cached by the other review.
- **Evidence:** 21 of the 37 works of Part A are cached by the
  [review of 161 works](../research/2026-12-02_dml_time_series_review/README.md) written on the
  same day, matched by DOI. Four of them were held before either review
  (`angrist2018semiparametric`, `stock2018identification`, `plagborgmoller2021lpvar`,
  `bergmeir2018note`). Seventeen were fetched by that review: `frisch1933partial`,
  `lovell1963seasonal`, `robinson1988rootn`, `robins1986newapproach`, `robins2000marginal`,
  `murphy2003dtr`, `jorda2005lp`, `romer2004new`, `mertens2013dynamic`, `imai2019fixedeffects`,
  `andrews1992improved`, `driscoll1998consistent`, `kiefer2002bartlett`, `sun2008optimal`,
  `vogelsang2012panelhar`, `chang2020diddml`, `rambachan2023honestdid`. Several of those copies
  are working-paper versions, and three are scans or have a damaged text layer; see that
  review's errata.

### 1.11 Three rows of the comparison matrix

- **Where:** `01_taxonomy_and_comparison_matrix.md`; for the second row also
  `themes/05_panel_dml_fixed_effects.md`, section 3.
- **Was / now:**
  - `lewis2021dynamic`, cross-fitting: "cross-fit" became "cross-fit for a panel; for one
    series, progressive fitting on earlier blocks only, the second half of the blocks scored".
  - `semenova2023orthoml`: "generic cross-fitting for weak dependence" became "neighbours-left-out
    (NLO) cross-fitting over blocks of time", and "closest analogue of Chapter 4" became a
    statement of what the two share: the paper's application is price elasticities from grocery
    scanner data, and Chapter 4's elasticity example is cross-sectional. Theme 5 said "The
    *closest published analogue of Chapter 4* per the November audit (grocery price
    elasticity)" and now carries the matrix's sentence.
  - Newey-West and Andrews: "titles only" now says that both PDFs are cached in full and were
    not read for the table.
- **Evidence:** `lewis-progressive`, `lewis-second-half`; `semenova-neighbours`,
  `semenova-fold-count`, `semenova-application`; the registry entries `newey1987simple` and
  `andrews1991hac` (`cache.status: cached_pdf`).

### 1.12 A footnote that misreported the BibTeX file

- **Where:** `themes/01_foundations_orthogonality_riesz.md`, footnote on Escanciano and
  Terschuur.
- **Was:** "whereas `registries/temporal_dml_2026.bib` lists `Terschuur, Julian`".
- **Now:** the BibTeX file lists `Terschuur, Joël R.`, as the cached source does.
- **Evidence:** `registries/temporal_dml_2026.bib`, entry `escanciano2026secondorder`. The
  unverified name survives in the registry's `authors_original_unverified` field.

### 1.13 Five quotations

- **Where and was / now:**
  - `evidence_cards/bridges_experiments_did_drl.md`, `bojinov2021panel`: "as either the sample
    size or the number of time periods grows" became "as either the sample size or the duration
    of the experiment increases".
  - The same file, `bach2025didsens`: "to violations of the conditional parallel trends
    assumption" became "to violations of this assumption due to unobservable confounders".
  - `evidence_cards/inference_and_splitting.md`, `zheng2019hvblockbibd`: "in which he implied
    that" became "In his paper, he implied that".
  - `themes/05_panel_dml_fixed_effects.md`, `baiardi2026paneliv`: "becomes unreliable" became
    "become unreliable", with the subject the source gives.
  - `themes/03_dynamic_regimes_snmm_gestimation.md`: "treatment residual variation must be
    bounded away from zero" stood in quotation marks and is not in the source; it is now marked
    as the review's paraphrase.
- **Evidence:** `bojinov-abstract`, `bach-did-abstract`, `zheng-abstract`, `baiardi-abstract`.
  An independent check compared 115 quoted fragments of the evidence cards and 59 of the
  themes with the cached sources. Apart from markup, expanded citations and self-references,
  these five differed from the source in wording; a sixth, "a deterministic scheme [that]" for
  the source's "This deterministic scheme" in Theme 2, is an edited opening and was left.

### 1.14 A BibTeX entry built from another book's record

- **Where:** `registries/temporal_dml_2026.bib`, entry `bickel1998efficient`;
  `registries/corpus_master.json`, the Crossref record stored with the same entry.
- **Was:** `year = {1992}`, `publisher = {Sources in the History of Mathematics and Physical
  Sciences}`. The registry stored under `crossref` the record of another book: Andersen,
  *Brook Taylor's Work on Linear Perspective* (1992), DOI `10.1007/978-1-4612-0935-5`.
- **Now:** `year = {1998}`, `publisher = {Springer}`; the registry's `crossref` field of the
  entry is `null`.
- **Evidence:** the registry's own entry (`year: 1998`, `venue: Springer`,
  `isbn: 9780387984735`). The corrected values were not checked against a library record: a
  Crossref search by this ISBN returned nothing on 3 December 2026.

### 1.15 The order of authors of two works

- **Where:** `registries/corpus_master.json` (`authors`) and `registries/temporal_dml_2026.bib`
  for both works; `registries/missing_papers_dois.csv` and `02_missing_papers_doi_list.md` for
  `ham2026confidenceseq`, the only one of the two that they list.
- **Was:** `ham2026confidenceseq` as Ham, Bojinov, Lindon, Tingley; `bach2024doublemlr` as
  Bach, Chernozhukov, Kurz, Spindler, Klaassen.
- **Now:** Ham, Lindon, Tingley, Bojinov; Bach, Kurz, Chernozhukov, Spindler, Klaassen.
- **Evidence:** Crossref on 3 December 2026 for `10.1287/mnsc.2024.08235` and
  `10.18637/jss.v108.i03`; the registry's own `authors_verified` field already had this order.

### 1.16 The corpus checker

- **Where:** `scripts/verify_corpus.py`; `README.md`, "Layout", "Verify" and "How the evidence
  is labelled"; `00_executive_synthesis.md`, "Honest limits of
  this review"; `04_legacy_ledger_corrections.md`, section 3, "Identity checks".
- **Was:** the script looked for the cache beside the review only and ended with "ALL
  VERIFICATION GATES PASSED." Its reconciliation of the registries compared one number, the
  count of rows in Parts A and C of the CSV with the count of missing works, and checked that
  the BibTeX keys were unique and held the registry's keys; the `counts` block was not
  checked. When `pdftotext` was not installed it skipped the title check of every PDF and
  still reported success. The README called its output "CSV/corpus reconciliation", and the
  synthesis said that "the verifier now guards against recurrence" of the errors found.
- **Now:** the script takes `--raw-papers DIR`. It first runs and reports the checks that need
  no cache: in the registry, unique keys, DOI and ISBN syntax, no DOI used twice, and the
  `counts` block and `total` against counts recomputed from the works; for every row of the
  CSV, that its key is in the registry, that Parts A and C are exactly the works without a
  cached copy and Part B holds cached works only, and that DOI, ISBN, arXiv identifier, title
  and authors equal the registry's; for the BibTeX file, that its keys are the registry's, no
  more and no fewer, and that title and DOI of every entry equal the registry's. With the
  cache and `pdftotext` it then checks hashes, PDF headers and title tokens. It exits with
  status 2, naming what did not run, when the cache folder or `pdftotext` is absent, and its
  last lines list the checks that ran and say that no statement, quotation, year or DOI
  resolution was checked. Each line of that list says what was compared, not that it
  matched; whether every check passed is said by the last line or by the list of errors. A
  cached item without a recorded hash is an error unless it is one of the 17 named in Part 2. The pages named above say the same; the README also says that
  Theme 1 carries no **[R]** or **[B]** mark.
- **Evidence:** the script. Run on 3 December 2026 against the cache: the registry checks
  pass; 114 LaTeX trees and 22 PDFs are present; the SHA-256 of 119 of the 136 cached items
  was compared (17 have no recorded hash, see Part 2); the title tokens of 135 were compared
  (one scan has no text layer); exit status 0. Without the cache: the registry checks pass,
  exit status 2. On copies of the folder with one planted error each, the script failed for a
  CSV key that the registry lacks, a changed BibTeX title, an extra BibTeX key, a `counts`
  block of 999 and a CSV DOI that differs from the registry's; with `pdftotext` off the path
  it exited with status 2. After the second review of this folder it also failed (status 1)
  with one registry hash set to `null`, and with an empty cache folder, where it reports 0 of
  the 136 cached items found.

### 1.17 Repository figures quoted from a run that cannot be repeated, and the files that hold them

- **Where:** `00_executive_synthesis.md`, "What this means for `dml_ts`", third experiment;
  `themes/05_panel_dml_fixed_effects.md`, section 5; `themes/06_temporal_cv_and_hac_inference.md`,
  section 4.
- **Was:** "the repo already measured 52.4% coverage with unit clustering vs 90.6% with two-way
  clustering" and "coverage was **52.4% with unit clustering and 90.6% with two-way
  clustering** … This is the empirical motivation for multiway cluster-robust DML", both
  linked to `docs/CURRENT_STATUS.md`; "the repo's pre-demeaned positional splits" as a
  description of the present estimator; the coverage figures 89.5%, 88.5%, 60.5% and 89.0%
  and the two changes of temporalcv 2.2.0, linked to `docs/CURRENT_STATUS.md`.
- **Now:** the panel figures are those of the stress study of 30 November 2026: in 500 panels
  of 24 units and 16 weeks with shocks shared by all units in a week, unit-clustered intervals
  covered in 243 with unit effects alone and in 452 once week effects were absorbed as well,
  and two-way clustering of that second fit covered in 451. The gain comes from absorbing the
  week effects, not from two-way clustering, and neither interval reaches the nominal rate.
  Theme 5 says that `PanelDML` now holds out whole units and no longer demeans the controls
  before the learners see them. Theme 6 links the files that hold its figures and adds the
  run of 500 draws (62.6% at lag zero, 84.8% with HAC).
- **Evidence:** `docs/CURRENT_STATUS.md` holds none of the figures 52.4, 90.6, 60.5 or 89.0
  and does not name the two temporalcv changes. The audit page
  [`10-property-tests-and-falsification.md`](../audits/2026-11-19_time_series_dml/10-property-tests-and-falsification.md)
  gives 243/500, 452/500 and 451/500 and says that the run of 20 November 2026 "used the panel
  estimator of the November working copy, which was never landed" and that its two panel rows
  "cannot be repeated with the package". A search of the repository's Markdown, TeX, Python
  and data files on 3 December 2026 found 52.4% and 90.6% as panel coverage nowhere outside
  this review. The same page gives 313/500 and 424/500 for persistent scores. The audit's
  [`README.md`](../audits/2026-11-19_time_series_dml/README.md) and
  [`04-reproducibility.md`](../audits/2026-11-19_time_series_dml/04-reproducibility.md) give
  89.5%, 88.5%, 60.5% and 89.0%, each of 200 draws. `CHANGELOG.md` holds the two temporalcv
  changes. For `PanelDML`: `docs/CURRENT_STATUS.md` ("folds hold out whole units") and the
  class docstring in `dml_ts/dml/temporal_plr_dml.py`.

### 1.18 The chapter map of the README

- **Where:** `README.md`, "Map to the manuscript".
- **Was:** nine rows under the heading "Chapter (`main.tex`)", among them "1–2 Potential
  outcomes, FWL, Neyman orthogonality", "3 Validation battery", "5 Dynamic treatment effects
  (`TemporalPLRDML`)" and "10 Production pipeline".
- **Now:** ten rows, each with the title of the chapter, among them "5 Temporal PLR DML for
  Time Series (`TemporalPLRDML`)" and "10 Research Pipeline Utilities for Causal Inference".
  The themes assigned to each chapter are unchanged.
- **Evidence:** the `\chapter{…}` line of each `chapters/chapter_NN.tex`. The old names
  follow the comments beside the `\include` lines of `main.tex` ("Dynamic Treatment Effects",
  "Production Pipeline"), not the titles of the chapters. `CLAUDE.md` asks that
  `TemporalPLRDML` not be described as estimating period-specific effects (it is a scalar
  estimator) and that the repository not be described as production-grade.

### 1.19 Six statements that claimed more than was shown

- **Where and was / now:**
  - `00_executive_synthesis.md`, finding 4: "Kolesár & Plagborg-Møller show linear LPs identify
    *weighted averages* even under nonlinearity" now reads "linear LPs onto observed shocks or
    proxies identify *weighted averages* of causal effects".
  - `00_executive_synthesis.md`, "Honest limits of this review": "They were fixed and the
    verifier now guards against recurrence" now says what the checker compares and that it
    does not check author lists (1.16).
  - `themes/08_software_and_benchmarks.md`, section 1: "This is the niche `dml_ts` fills" now
    says what `dml_ts` implements and that the other packages' present features were not
    checked.
  - `README.md`, "Layout": "Re-create it from the registries, or copy the folder" now says
    that the repository does not hold what is needed to re-create the cache.
  - `04_legacy_ledger_corrections.md`, section 3, and `themes/07_bridges_experiments_did_drl.md`,
    section 3: "this article has no arXiv preprint" (`rambachan2023honestdid`) now reads "no
    arXiv preprint of this article was found".
  - `04_legacy_ledger_corrections.md`, section 3, "Revised book accounting": Davidson and
    MacKinnon was counted among the 8 books of the May list. It is not on that list; the
    sentence now names the three listed books that are cached.
- **Evidence:** the abstract of the cached source of `kolesar2025nonlinear` ("linear local
  projections onto observed shocks or proxies identify weighted averages of causal effects
  regardless of the extent of nonlinearities"); `scripts/verify_corpus.py`, which compares
  title tokens only; the entry of Theme 8 itself ("this review does not verify the other
  packages' current temporal features"); Part 3 below on provenance; the registry note of
  `rambachan2023honestdid` ("no arXiv preprint of this article was found");
  `docs/research/books_to_acquire.md`, section 2, whose eight rows are `angrist2009mostly`,
  `pearl2009causality`, `imbens2015causal`, `van2000asymptotic`, `dePrado2018`,
  `rosenbaum2002observational`, `rosenbaum2010design` and `bickel1998efficient`.

## 2. Changes made for publication

- **Local paths removed.** `registries/corpus_master.json` held 127 paths on the computer of
  the search (`path`, `file_path` and `original_local_path` values of local copies). The 16
  `cache.original_local_path` fields read `[local path removed]`; the other 111 went with the
  `local` blocks of the next item. The paths of the cache itself (`raw_papers/…`) are relative
  and were kept.
- **Records, hashes and sizes of files held before the search removed.** Every work of
  `registries/corpus_master.json` carried a `local` block that listed the files and index
  entries matched to it on the computer of the search: 90 file matches and 25 index matches in
  all, with sizes and SHA-256 values. The block is deleted from all 177 works. `cache.sha256`
  and `cache.bytes` are `null` for 17 works: the 16 whose cached PDF is a copy held before the
  search (`cache.source_origin: local_machine_copy`) and `kiefer2005newasym`, whose SHA-256
  equals a value removed from the baseline of the other review. `cache.bytes` is also `null`
  for `chernozhukov2024causalmlbook`, whose size equals one recorded in a deleted block.
  `03_local_cache_inventory.md` reads `removed` in the same
  cells: 18 sizes and 17 SHA-256 prefixes. The corpus checker counts the 17 PDFs without a
  recorded hash and does not compare them (1.16). A search of this folder for each removed
  SHA-256, its first twelve digits and each removed size found none on 3 December 2026. One
  removed value remains in the repository outside this folder: the audit's source checks
  (`source-checks.md`, and `quotes.json`, from which that page is written) record the SHA-256
  of the cached manuscript of `lazarus2018har`.
- **Descriptions of the local library removed.** In `02_missing_papers_doi_list.md` (opening)
  and `04_legacy_ledger_corrections.md` (section 3: the passages on the local library and the
  names of local files) each passage reads `[description of the local library removed]`; the
  opening of `04` and the link to it in `README.md` speak of candidate copies, not of local
  files. The
  same marker stands in five `cache.identity_audit` notes of the registry; the note of
  `newey1994automatic` was shortened.
- **The pipeline scripts are not published.** The first version held, in
  `scripts/provenance/`, five scripts of the pipeline that searched, fetched and catalogued the
  works, with a README. They describe the search of the computer on which the review was
  written: the stores searched, the files found there and a local database. They are kept
  outside the repository, and the pages no longer refer to them. They were snapshots that do
  not run as they stand, and the checker of 1.16 does not use them.
- **The URL of a third-party page removed.** The cached PDF of `newey1994automatic` was
  retrieved from a page that belongs neither to a publisher, to arXiv, to an author nor to a
  working-paper repository. `oa_pdf_url` and `cache.oa_url` of its registry entry read
  `[third-party page; URL removed]`.
  Its DOI, `10.2307/2297912`, is unchanged.
- **Clauses on legality and ownership removed.** The pages no longer say how a copy was held
  or whether obtaining one was lawful: "where legally and technically possible"
  (`00_executive_synthesis.md`), "zero paywall or anti-bot bypassing"
  (`02_missing_papers_doi_list.md`), "owned" (`02`, `04`, Theme 8 and one evidence card),
  "paywalled" (`03`, `04` and Theme 1), "Copied from Local Computer Stores" and "Verified
  local machine PDF copy" (`03`), "for private research use" and "third-party copyright"
  (`README.md`).
- **First and second person removed** from `00_executive_synthesis.md` ("I had entered"),
  `01_taxonomy_and_comparison_matrix.md` (the reading guide), `02_missing_papers_doi_list.md`
  ("in case you want", "You already have"), `04_legacy_ledger_corrections.md` ("my error"),
  `README.md` ("If you want…", "Papers you are missing") and Theme 7 (the heading and table of
  section 1).
- **Notices and qualifications added.** The "Read this first" notice at the head of
  `README.md`; in the summary table of `02_missing_papers_doi_list.md`, the sentence on what
  the first version said (1.10); in row B of Theme 2, the label `sec:mechanics` (1.1); in
  `03_local_cache_inventory.md` and `04_legacy_ledger_corrections.md`, the notes on what
  `removed` and "Missing" mean. The title of `04` and the heading of its section 3 no longer
  speak of a local hygiene audit.
- **The cache is not in the repository.** `raw_papers/` (114 LaTeX trees and 22 PDFs of third
  parties) is ignored by git.

## 3. Known and left as it is

- **Reading depth.** The review marks what it read with **[R]**; Theme 1 carries no mark. The
  audit checked a sample of statements, listed in its record; it did not check every statement.
- **Comparisons called open that have been run.** The "decisive comparison" of section 4 of
  Theme 2, the "suggested first experiment" of Theme 4 and the open questions of Theme 6 do not
  mention the simulations of 22 November 2026, which ran forward, second-half, two-sided and
  neighbours-left-out folds and the fixed-b, cosine and prewhitened intervals
  ([mathematical review](../audits/2026-11-22_mathematical_review/README.md), issues #53 and
  #54).
- **Years.** The BibTeX file and the registry disagree on the year of seven further works, and
  the CSV and the registry on five of them. In each case one is the year of first publication
  online and the other the year of the issue: `naimi2017introduction` (2016 in the BibTeX file,
  2017 in the registry), `clarke2025dmlpanel` (2026, 2025), `han2023popinterference` (2024,
  2023), `xiong2024switchback` (2023, 2024), `zhang2025contdid` (2026, 2025),
  `imbens2024longterm` (2025, 2024), `dorn2024sensitivity` (2025, 2024).
- **Three DOIs the registry lacks** (1.8).
- **Versions and identities of cached files**, reported by the independent integrity check of
  3 December 2026 and not re-run by the audit's author:
  - `li2020gnet`: the cached LaTeX tree is a version with a different title from the cited one.
  - `rosenbaum2010design`: the cached PDF is the second edition (2020), cited with the DOI and
    year of the first.
  - `lazarus2018har` and `kiefer2005newasym`: working-paper versions, as their cards say.
  - `newey1994automatic`: a scan without a text layer; its identity is not machine-checkable.
- **Hashes that the repository does not record.** The SHA-256 of 17 cached PDFs is not in
  the repository (Part 2), so the checker cannot tell whether one of them was replaced.
- **A field value kept.** The registry's `cache.source_origin` calls the PDF of
  `newey1994automatic` `open_access_pdf`; its source was a third-party page (Part 2). The
  value `local_machine_copy` of the same field was kept for the 16 copies held before the
  search, and the Origin column of `03_local_cache_inventory.md` shows it in their 16 rows.
- **The four working-paper DOIs** are not DOIs of published versions: `10.24149/wp2616`,
  `10.3386/w30302` and the two SSRN records (`cao2025neighborhood`, `xiong2024switchback`).
- **The venue note of `lal2026representative`.** The registry gives "arXiv preprint (June
  2026)" for the arXiv identifier `2506.07462`, whose prefix is that of June 2025. Which of
  the two is right was not checked.
- **Names kept from the first version.** `registries/missing_papers_dois.csv` keeps the bucket
  name `A_zero_local_copy`, and `02_missing_papers_doi_list.md` and
  `04_legacy_ledger_corrections.md` keep the word "Missing" in headings and tables; both mean
  "not in this review's cache" (1.10).
- **Provenance is not reproducible from the repository.** The pipeline that built the
  registries and the cache is not published (Part 2), and the inventory it read was written
  outside the review folder. The registries and the cache cannot be rebuilt from the
  repository.
- **The cached versions are not recorded.** The registry gives an arXiv identifier without a
  version. For the passages the audit quotes, the version was established by comparing the
  cached file with the versioned archive of the review of 161 works.
