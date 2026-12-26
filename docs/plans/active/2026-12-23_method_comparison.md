# Double machine learning beside other methods: review and plan

Date: 2026-12-23, brought up to date on 2026-12-24. Status: **done, merged on 2026-12-24 as #127**
(`0a4a947`). What was built and measured is in section 6. What the owner decided on section 7 is in the
[plan of the follow-ups](2026-12-24_follow_ups.md).

The owner's request: review the repository and make sure that the traditional and the
time-series double machine learning are each well explained with examples, complete,
benchmarked, and shown in many examples that can be compared with other methods.

## 1. What the review found, before the work

The whole manuscript (`chapters/chapter_01.tex` to `chapter_10.tex`, Appendix A), the eight
examples, the estimators and validation modules, the audit reports and the open issues were
read on `main` at `562aef1`. The theory in Chapters 2 and 5 is sound where it was checked. The
comparison with other methods is the weak part.

| Topic | Explained | Runnable example | Measured in the book | Other methods beside it |
|---|---|---|---|---|
| Partially linear model, cross-section | Yes (Ch. 1, 2) | Yes, one draw | OLS only (Tables 3.1, 3.2); fold count (Table 3.3) | Promised: seven. Printed: two, both OLS |
| Interactive model (AIPW score), binary treatment | Only in passing (Ch. 10, App. A) | No | No | No |
| High-dimensional controls | Named | No | No | No (post-double-selection is never mentioned) |
| Choice of learner | Yes | Yes | **No.** Table 3.4 was never produced by its listing (#97) | |
| Run time | | Listing | **No.** Table 3.7's rows are not the methods its listing times (#97) | |
| Heterogeneous effects | Yes (Ch. 2, 9) | Yes (EconML) | Printed values are not the listing's output (#97) | No |
| Real data, cross-section | Yes (401(k), orange juice) | No | Yes | OLS only |
| Temporal partially linear model | Yes (Ch. 5) | Yes, one draw | Yes (Table 5.2), against itself: shuffled, forward, HAC | **None** |
| Impulse responses | No | No | No (measured in an audit folder only) | **None** |
| Panel | Yes (Ch. 6) | Yes | Yes | Pooled fit only |
| Real data, time series | No | No | No | No |

Two facts explain most of the table. Matched comparisons exist in `docs/audits/`
(five regressions on 3,000 datasets, fold schemes on 4,000 series, local projections against
ridge, 3,200 contest files), and the manuscript, the README and the examples do not show them.
None of them includes weighting, matching, post-double-selection or a vector autoregression.

Errors of content found while reading are listed in section 5.

## 2. What is built

1. **A comparison toolkit in the package.** One call fits every applicable method to the same
   rows and returns one table: `compare_cross_section`, `compare_time_series`,
   `compare_impulse_responses`, `compare_panel`, `compare_dynamic_treatments`
   (`dml_ts/validation/method_comparison.py`), and designs with a known effect
   (`comparison_designs.py`). Every classical method is checked against an independent
   implementation (statsmodels, or the R packages `hdm` and `Matching`).
2. **A benchmark under a frozen protocol**
   ([protocol](2026-12-23_method_comparison_protocol.md)), archived in
   `docs/audits/2026-12-23_method_comparison/`, with designs in which double machine learning
   should win, should not matter, and must fail.
3. **Three comparisons on real data:** 401(k) eligibility (no known answer), the National
   Supported Work programme with survey controls (the experiment gives the answer), and an
   effect planted on US macroeconomic series (known answer, real confounders).
4. **Examples** that print these comparisons, run in CI.
5. **The book, both editions:** the interactive model and its score, the comparison tables in
   Chapters 2, 3, 5 and 6, and the corrections of section 5.

## 3. Decisions taken

- `TemporalPLRDML` and `RollingWindowDML` accept a scikit-learn estimator, as `double_ml`,
  `PanelDML` and `DynamicGEstimationDML` do. Defaults do not change: which learner is the
  default is the owner's decision (#51), and so are two-sided folds (#53) and the default
  interval (#54). The two-sided arm of the benchmark is code of the comparison, not an option
  of the estimator. (It became one on 24 December, with #130.)
- The comparators must be right before anything is compared with them: the OLS baseline's
  standard error and the unnormalized weighting baseline (#61, items 1 and 3) are repaired
  first.
- Results are printed whatever they show.

## 4. Order of work

1. Toolkit, repaired baselines, tests.
2. Protocol frozen; pilot for timing; run; archive; report.
3. Examples and Sphinx pages.
4. Manuscript and web edition.
5. Full gate, a review by someone who did not write it, pull request. A merge publishes the web
   edition, so it waited for the owner's word. (The package documentation was not reachable at that
   time: GitHub Pages was off until 2026-12-24.)

## 5. Errors of content to correct

| Where | What is wrong |
|---|---|
| Ch. 1, "Confounding in Action" | In the printed table treatment is independent of the VIX, so there is no confounding; the text says the agreement is an accident |
| Ch. 1, regularization bias | The first-order condition of the nuisance loss is presented as Neyman orthogonality |
| Ch. 2 and Ch. 3, first-stage diagnostics | A low treatment R² is said to inflate the variance; in the partially linear model it leaves more treatment variation, not less |
| Ch. 2, practical mistakes | Two folds are called an error (#85) |
| Ch. 3, Experiments 3.4, 3.5, 3.7 | Printed results that no run produced (#97) |
| Ch. 5 | The placeholder kernel figure; the theorem without conditions or citation (#57); the forecasting argument for forward folds (#53, text only) |
| Ch. 7 | No confounding path in the first listing; the bandwidth is called data-driven; no printed output (#59, items 2 and 3) |
| Preface | "Production-ready", "complete proofs" |

## 6. What was built

| Item of section 2 | State |
|---|---|
| Toolkit | `method_comparison.py`, `comparison_designs.py`, `classical_estimators.py`; `double_ml_interactive` for the interactive model (effect on all, effect on the treated) |
| Benchmark | Run on 2026-12-23 from an export of `da22194`: 1,120 blocks, 218,800 rows, no failed fit. All 23 predictions held; a pilot had shown some of the results before they were written ([report](../../audits/2026-12-23_method_comparison/README.md)). Amended once, before any result was read for the changed part: a first run was stopped because a method's penalty was chosen badly |
| Real data | 401(k) eligibility and participation, and the National Supported Work programme, whose data are not redistributed (both Chapter 3); orange-juice prices with regressions beside three learners (Chapter 4); an effect planted on US macroeconomic series (Chapter 7) |
| Examples | Ten new ones beside the eight; CI runs all eighteen |
| Book, both editions | Comparisons with other methods in every chapter, seven figures drawn from the archive, the corrections of section 5 |

Added while the book was written, and separate from the frozen benchmark: 28 small studies for single chapters
(`chapter_studies.py`), among them an instrument for a confounder that was not measured, a study of slow
controls that corrected a wrong explanation in the draft of Chapter 5, and the reason for the bias of `PanelDML`
that Chapter 8 has printed since November: its two penalties are chosen separately.

## 7. What it does not settle

- Defaults stay as they were: the learner (#51), forward folds (#53), the interval (#54). The measurements bear on
  all three.
- The fold-geometry study (#116) has its own frozen protocol and was not touched.
- Which elasticity the orange-juice estimate measures (#49).
- The web edition numbers theorems and exercises differently from the PDF (#103).

## 8. What the reviews changed

Four reviewers read the change before the pull request. Each was a separate model session that had not written it
and ran its own checks. The fourth read the repairs as well, in three more rounds. The six points of its last round
are repaired as it proposed, and nobody has read those repairs again. None of them found an error in the draws or the summary of the benchmark. One found that
`report.py` resampled cells that share their datasets as if they were independent; it now draws them together. All of
them found claims in the text that the numbers do not support. The ones that matter most:

| The draft said | What holds | Repaired in |
|---|---|---|
| DML wins where controls act together | With the learners as set here, for one shape of four | Experiment 3.9, study `shapes` |
| Trees miss the other shapes because one control alone says nothing | That is half of the reason. Boosting also stops after ten trees without gain. With more patience it finds two of the three, at a price | Experiment 3.9, studies `shapes` and `patience` |
| The rows with the true nuisance functions show how far a score can get | Not with weak overlap, where they divide by propensities without a bound | Chapter 3, study `quoted` |
| The bias of DML is the product of the two errors | For the partially linear score the square of the treatment error counts too | Chapters 5, 7 and 10 |
| A window of 300 periods is too short for trees | The forward folds are the reason. In the first blocks the trees stop too soon, and the first block is never scored, which dates the estimate after the center | Chapter 6, study `rolling` |
| More trees help against wide controls, not against slow ones | They help against either. Where the controls are both and whole blocks are left out, little of the error goes. And they follow noise, which does harm where the trees as set leave little bias | Chapter 5, studies `slow` and `slow_zero` |
| Patience in the trees costs something only where a score divides by the propensity | The partially linear score pays too, but less | Experiment 3.9, study `patience` |
| The large dictionary biases `PanelDML` | Its two penalties do. The dictionary and the cross-fitting cause the spread | Chapter 8, study `pricing` |
| If adding the treatment to the outcome raises the estimate by 1, the fit is sound | The check can miss the fault | Chapters 6 and 8, the guide |
| All 23 predictions held | Seven of them narrowly | `report.md`, resampled verdicts |
