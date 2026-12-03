# Literature Review, December 2026: Double Machine Learning for Time Series and Panels

> **Read this first.** This review is a map of 2 December 2026, written in one automated pass
> and not audited statement by statement. An [audit of 3 December 2026](../audits/2026-12-03_literature_audit/README.md)
> found several wrong statements in it, among them what reverse cross-fitting trains on, where
> `TemporalPLRDML` stands among the published fold schemes, and one DOI. They are corrected in
> place; [ERRATA.md](ERRATA.md) lists each correction and what is known to be wrong or
> unchecked and was left. Some comparisons this review calls open were run on 22 November 2026
> ([mathematical review](../audits/2026-11-22_mathematical_review/README.md)). Read the source
> before citing a statement from here. The full-text cache (`raw_papers/`) is not in the
> repository.

A literature map, full-text cache and acquisition list for **DML in time series, dynamic regimes and panels**, built on 2 December 2026 for the `double_ml_time_series` book and `dml_ts` companion. Start with [00_executive_synthesis.md](00_executive_synthesis.md).

## Numbers (from `registries/corpus_master.json`)

| | Count |
|---|---:|
| Works in the corpus | **177** (164 papers + 13 books) |
| Full text cached locally | **136** (114 raw arXiv LaTeX trees, 22 PDFs) |
| Not in this review's cache | **41** (37 papers + 4 books) |
| Works with a DOI | 108 (104 published works and 4 working papers; resolution and title re-checked at Crossref on 3 December 2026, see [ERRATA](ERRATA.md)) |
| Works with an arXiv identifier and no DOI in the registry | 63 (9 of them carry a proceedings or journal venue in the registry, and at least 3 more have a journal or proceedings DOI that the registry lacks; see [ERRATA](ERRATA.md)) |
| Works dated 2025–2026 | 45 |

## What to read

| For… | Open |
|---|---|
| The state of the field in two pages | [00_executive_synthesis.md](00_executive_synthesis.md) |
| Side-by-side estimator comparison | [01_taxonomy_and_comparison_matrix.md](01_taxonomy_and_comparison_matrix.md) |
| **Works not in this review's cache, with DOIs** | [02_missing_papers_doi_list.md](02_missing_papers_doi_list.md) · [CSV](registries/missing_papers_dois.csv) |
| What is cached where, with SHA-256 prefixes (removed for 17 PDFs) | [03_local_cache_inventory.md](03_local_cache_inventory.md) |
| Metadata errors fixed, candidate copies rejected | [04_legacy_ledger_corrections.md](04_legacy_ledger_corrections.md) |
| BibTeX for everything | [registries/temporal_dml_2026.bib](registries/temporal_dml_2026.bib) |

### Themes

1. [Foundations: orthogonality, Riesz, higher-order](themes/01_foundations_orthogonality_riesz.md)
2. [Single series and dependent data](themes/02_single_series_dependent_dml.md)
3. [Dynamic regimes, SNMM, g-estimation](themes/03_dynamic_regimes_snmm_gestimation.md)
4. [Impulse responses, local projections, IV](themes/04_impulse_responses_local_proj_iv.md)
5. [Panel DML and unobserved heterogeneity](themes/05_panel_dml_fixed_effects.md)
6. [Temporal cross-fitting and HAC inference](themes/06_temporal_cv_and_hac_inference.md)
7. [Bridges: experiments, DiD, Double RL](themes/07_bridges_experiments_did_drl.md)
8. [Software, tuning, sensitivity](themes/08_software_and_benchmarks.md)

### Evidence cards (quotes and labels from cached sources)
[single series and IRF](evidence_cards/single_series_and_irf.md) · [dynamic and panel](evidence_cards/dynamic_snmm_and_panel.md) · [inference and tooling](evidence_cards/inference_and_splitting.md) · [bridges](evidence_cards/bridges_experiments_did_drl.md)

## Map to the manuscript

| Chapter (title in `chapters/chapter_NN.tex`) | Most relevant themes |
|---|---|
| 1 Potential Outcomes and the Frisch-Waugh-Lovell Theorem | 1 |
| 2 Neyman Orthogonality and Double Machine Learning | 1 |
| 3 Comprehensive Validation Framework | 6, 8 |
| 4 Cross-Sectional Application: Price Elasticity with Sensitivity Analysis | 1, 5 |
| 5 Temporal PLR DML for Time Series (`TemporalPLRDML`) | 2, 4, 6 |
| 6 Panel DML and Rolling Window Methods (`PanelDML`, `DynamicGEstimationDML`) | 3, 5 |
| 7 FRED Integration: Macroeconomic Controls | 4 |
| 8 Competitor Pricing: An Insurance Application | 5, 7 |
| 9 Heterogeneity Analysis | 1 |
| 10 Research Pipeline Utilities for Causal Inference | 8 |

## How the evidence is labelled
Inside the themes, **[R]** marks a statement *read in the cached source*; **[B]** marks background that was not re-derived here. Evidence cards quote the source and give `\label{}` keys (not printed theorem numbers). Reading depth varies; each card lists what was not read. Theme 1 carries no **[R]** or **[B]** mark at all.

## Layout

```text
docs/literature_review_2026_12/
  README.md, 00_*.md ... 04_*.md      index, synthesis, ledgers
  themes/                              eight thematic reviews
  evidence_cards/                      source-level notes
  registries/                          corpus_master.json, CSV, BibTeX
  scripts/verify_corpus.py             registry and cache checks
  raw_papers/                          GITIGNORED: latex/<bibkey>__<arxiv>/ and pdf/<bibkey>.pdf
```

`raw_papers/` is ignored by git on purpose (large; works of third parties). The repository does not hold what is needed to re-create it; see [ERRATA](ERRATA.md), Part 3.

## Verify

```bash
python docs/literature_review_2026_12/scripts/verify_corpus.py --raw-papers DIR
```
`DIR` is the folder that holds `latex/` and `pdf/`. The cache is not in the repository; without `--raw-papers` the script looks for `raw_papers/` beside this file.

The script first runs the checks that need no cache and reports them: in the registry, unique keys, DOI and ISBN syntax, no DOI used twice, and the `counts` block against counts recomputed from the works; the keys, cache state, DOI, ISBN, arXiv identifier, title and authors of every CSV row against the registry; the keys, titles and DOIs of the BibTeX file against the registry; and that every required Markdown file exists. With the cache and `pdftotext` it then checks the SHA-256 of every cached file or tree for which the registry records one (17 PDFs have none in this published copy; they are counted, not compared, and any other cached item without a hash fails the check), `%PDF-` headers, and a *coarse* title-token match of each LaTeX tree and PDF with its cited work (it catches unrelated files, not near-topic swaps; one scan without a text layer is counted, not compared). Its last lines list the checks that ran, each worded as what was compared; whether they passed is said by the last line or by the list of errors.

Exit status: 0 when every check ran and passed; 1 when a check failed; 2 when the registry checks passed and the cache checks did not run, because the cache folder or `pdftotext` is absent. The script checks no statement of the review, no quotation, no year and no DOI resolution; for those see the [audit record](../audits/2026-12-03_literature_audit/README.md).

## Known limitations
- The cached full texts are works of third parties and are not redistributed: `raw_papers/` is ignored by git.
- 41 works have no copy in this review's cache. 21 of them are cached by the [other review of the same day](../research/2026-12-02_dml_time_series_review/README.md) (see [ERRATA](ERRATA.md)). A DOI that resolves is not the same as "full text available".
- The discovery sweep is bounded by arXiv, OpenAlex and Crossref as of 2 December 2026.
- Dates in the Nov 2026 audit are cited from the repository and not independently re-verified.
