# Current Status

Last updated: 2026-12-27

This file is the canonical project-status source: one baseline and one roadmap. Historical
reports and roadmaps are in `docs/archive/`, older plans in `docs/plans/archive/`. The current audits are listed in
[`docs/audits/README.md`](audits/README.md). To see how the estimators compare with other
methods, read the [method comparison of 2026-12-23](audits/2026-12-23_method_comparison/README.md)
first. For what is wrong or open, read the
[time-series DML audit of 2026-11-19](audits/2026-11-19_time_series_dml/README.md).

The repository is a book-grade companion to a Double Machine Learning manuscript. It is not
deployable production software and not a stable public package.

## Where the work stands

The November 2026 work was held in one uncommitted working copy and is being landed in reviewed pull requests ([plan](plans/active/2026-11-24_backlog_landing.md)). Part I, what does not depend on the panel estimator, is landed: its last pull requests, #82 and #89, merged on 2026-11-28. Part II, the panel estimator, ended with #100, merged on 2026-11-30: the redesigned `PanelDML`, its study under a frozen protocol, an independent challenge, and the owner's decision of 2026-11-29 on what is supported. #100 also opened Part III: Chapters 6 and 8 are recomputed with the new estimator. The paired stress study followed (#109), run under a protocol frozen before it and amended twice after its reviews. Beside them, the manuscript errata of #65 (#98, #106), FRED under pandas 3 (#99), the web scaffold (#101) and three pins of the input boundary (#102) are merged. What remains of Part III is held, recorded file by file in the plan. On 2026-12-25 the owner decided what of it lands and what is archived ([roadmap review](plans/active/2026-12-25_roadmap_review.md), section 10.3).

### On `main`

| Subject | State |
|---|---|
| Core numerics (#69, #74) | The "no treatment variation" check is relative to the treatment's size; a column vector as outcome or treatment is refused by `fwl_estimate`, `robinson_estimator`, `double_ml`, `TemporalPLRDML`, `RollingWindowDML`, `PanelDML` and `DynamicGEstimationDML`; series-mode `DynamicGEstimationDML` refuses lags that are not identified |
| Validation inference (#68, #78) | The bias test of the seven validators tests mean error across independent simulations; the six baselines also give a coverage verdict; the 401(k) comparison uses the published fivefold benchmarks |
| Applications (#80, #89) | The insurance pipeline scores held-out rows in the treatment's units; the insurance generator returns its rows in one product-major order; the sensitivity module's docstrings call its curve a log-gamma bias curve (its printed summary is still headed "Rosenbaum Bounds"); the orange-juice loader checks a pinned digest; the registry and the result store write atomically; `CausalMonitor`'s alerts follow the standard errors they are given (#64) |
| Input contract (#79, #82, #102, #100) | Every estimator, `PanelDML` included since #100, reads inputs by value and pairs them by position, refuses by name what a conversion would misread, and refuses two pandas inputs with different indexes (`as_validated_arrays`, `dml_ts/dml/_utils.py`); a one-field structured array is refused, which `main` read before #82. The EconML cross-check `fit_econml_reference` still converts its arguments itself |
| Continuous integration (#73, #94) | Installs from `uv.lock`; a weekly job with unpinned dependencies reports drift and blocks nothing; the nightly crons run off the hour, and on 2026-11-29 both fired and passed (tier 3 and tier 4) |
| Audits and Chapters 2 and 5 (#83, #87) | The four November audit folders with their tests, the effect-forecast module, both editions of Chapters 2 and 5, and the public-data experiments of 2026-11-21 |
| Manuscript errata (#98, #106) | Five errata of Appendix A and Chapters 1, 3 and 10, and two found while checking them; a script compares Chapter 3's quoted numbers with their runs, and Appendix A's PythonCall listing is run from Python (`docs/audits/2026-11-28_errata_65/`) |
| FRED and the web scaffold (#99, #101) | The default monthly macro call returns its rows under pandas 3; the web companion uses scaffold 4.26.2 |

### With #100 (merged on 2026-11-30 as `d6d41c4`) and after it

| Subject | State |
|---|---|
| `PanelDML` redesigned | `nuisance`, `model_y` and `model_t` are required; folds hold out whole units; unit-clustered inference by default; identifiers compared as given (#77); for a fixed `random_state` the result does not depend on the order of the rows. Supported: `nuisance="basis_within"` with a cross-validated linear learner. `"cre"` and `"first_difference"` warn on every fit that they are not validated |
| Chapters 6 and 8 recomputed | Both editions, from runs under a protocol frozen before them; every complete listing runs as printed, and the output blocks, the three tables and 65 phrases that quote numbers are checked against the runs (`docs/audits/2026-11-29_chapters_6_8/`; the prose outside those phrases is not) |
| Paired stress study (#109) | Four scenarios of 500 replications, the methods of a scenario on the same draws, under a protocol frozen before the run (`docs/plans/active/2026-11-30_falsification_protocol.md`, two amendments after its reviews); the weekly tier 4 job replays the archived seed and compares with the archive. Its check passes; it does not check that the HAC or the panel intervals cover at 95%, and they do not (424, 452 and 451 of 500; `docs/audits/2026-11-19_time_series_dml/10-property-tests-and-falsification.md`) |
| Literature audit of 3 December 2026 | The two literature reviews of 2 December 2026 are in the repository as maps, corrected in place, each with errata; the audit checked their counts, files and identifiers and a sample of their statements, and records 46 quotations from cached sources that a script checks against a local cache (`docs/audits/2026-12-03_literature_audit/`). It ran no study and changes no estimator; one test of its oracle pull request averages over 2,000 random treatment paths. What it implies for the fold schemes, the HAC interval, the estimand of the slope and the panel variance is set against the code by issue (#53, #54, #55, #110) |

### With the method comparison (#127, merged on 2026-12-24 as `0a4a947`)

A review of the whole repository asked whether double machine learning for independent rows and for
time series is well explained, complete, benchmarked and shown beside other methods. The theory was
mostly sound. The benchmarks against other methods were the weak part, the interactive model was
missing, and several printed results had never been produced. The
[plan](plans/active/2026-12-23_method_comparison.md) lists what was built and what stays open.

| Subject | State |
|---|---|
| Interactive model | `double_ml_interactive` (from `dml_ts.dml`) estimates the average effect of a 0/1 treatment, or its average over the treated, with the cross-fitted AIPW score. Its tests compare it with DoubleML |
| Learners | `TemporalPLRDML` and `RollingWindowDML` take scikit-learn estimators as `model_y` and `model_t`, as `double_ml` and `PanelDML` do |
| Comparators | `dml_ts.validation.classical_estimators`: regressions with other terms, lasso selection, weighting, parametric AIPW, matching, VAR responses and linear g-estimation. Each is compared with statsmodels or with the R packages `hdm` and `Matching`, and the standard errors of linear g-estimation with a bootstrap. The OLS baseline counts its intercept and the IPW baseline is normalized (#61, items 1 and 3) |
| Comparisons | `dml_ts.validation.method_comparison`: one function each for independent rows, one series, impulse responses, a panel, and treatments in several periods. It sets DML and the classical methods on the same rows |
| Benchmark | 28 cells of 400 datasets under a protocol frozen before the run and amended once before any draw was read. DML wins where its learner finds how the controls act and a regression has no term for it. Trees find a jump where two controls are both high. Boosting as set here misses three other shapes of an interaction, and finds two of them with more patience or with products of the controls. Where a regression has the right terms, the regression is as good or better. Nothing repairs a hidden confounder. All 23 predictions held, seven of them narrowly, and a pilot had shown the outcome of twelve in whole or in part. `docs/audits/2026-12-23_method_comparison/` |
| Book | Both editions set DML beside other methods in all ten chapters. Tables are written from the stored results by a script, and a test compares them. Seven figures are new. Chapter 2 has the interactive model and an instrument, Chapter 3 the 401(k) data and the National Supported Work experiment. #57, #59, #85, #97 and #105 are resolved |
| Examples and tests | Ten examples that compare methods. Of the 96 listings of the chapters 67 run in tests that compare their output with the page, and so do those of the README and the guides |

### With the follow-ups of the method comparison (since 2026-12-24)

| Subject | State |
|---|---|
| Subtitle and documentation site (#128) | "Theory, Code, and Measured Comparisons"; the Sphinx documentation is online |
| Folds of the time-series estimators (#53) | `cv_strategy="two_sided"` in `TemporalPLRDML` and `RollingWindowDML` trains on both sides of a scored block and scores every row. Forward folds stay the default. Chapter 5 states the two conditions: stable relations, and dependence that dies out with distance |
| Interval of `TemporalPLRDML` (part of #54) | `hac_prewhiten=True` prewhitens the scores (Andrews and Monahan 1992). The default interval is unchanged; the cosine interval of the mathematical review is not in the package |
| Fold study (#116) | Nine designs, seventeen fold layouts and seven intervals under a protocol frozen before the driver was written. None of its 625 rules failed; 21 are undetermined, 18 of them on the forest, whose 500 replications were too few. Training rows next to a scored block bias the estimate from either side, if the treatment is related to nearby errors of the outcome and the learner follows its neighbours in time. For ridge on two controls the leak was shown to be below 0.05 standard deviations of the estimate in 61 of 64 cells of 1,000 rows; shorter series are not settled. A gap gained nothing for ridge. No layout repaired the default interval for persistent scores. No design has lags among the controls, and the outcome and the treatment always have the same learner. The study changes no default (`docs/audits/2026-12-26_fold_geometry/`) |

### Open, and what follows from it

- **What the PanelDML study supports, and no more.** The study measured `basis_within` with a
  cross-validated linear learner on one control, six periods and 80 or 160 units: its 95%
  interval covered in 93 to 96% of 1,000 panels in each gating cell whose model holds (all but
  the cell with a unit-specific slope, below). The study is not valid by its own rule
  (one of thirty checks missed by one panel in a thousand), so these are measurements, not a
  pass. Outside it the estimator does worse, and the chapters print what it does:
  - with a slope of the controls that differs from unit to unit, which no treatment of this
    model removes, the interval covered in fewer than 1% of the panels;
  - Chapter 8's design (ten controls, 285 dictionary columns, ten products): `basis_within` is
    biased by +0.150 and covers in 69 of 200 panels, the unvalidated `cre` in 187, and the
    listing's estimate moves from -0.453 to -0.953 when only the fold seed changes. The cause of the bias
    is that cross-validation chooses one penalty for the outcome and another for the treatment. One small
    penalty for both removes the bias and leaves most of the spread, and a regression with product
    effects has the smallest error there.
    The owner decided on 2026-12-24 to correct the slope and to keep both penalties, after a study
    whose rules are fixed in advance (#126);
  - Chapter 8's break test between two rolling windows rejects in about one draw in five with
    the break and without it (21.5% and 22.0% of 200 draws): its size is about 22%, not 5%,
    because the windows' standard errors are too small;
  - with few clusters the normal intervals can be too narrow, and the package offers no `t`
    critical values (Chapter 6's 40 units: 89 and 88 of 100; the study's 20 units: 89.2 to
    89.5%);
  - with unit and period effects the unit-clustered standard error can be too small for
    another reason: the scores of units in different folds are correlated. In the stress
    study's panel (24 units, 16 weeks) it averages 0.867 of the sampling SD and the intervals
    cover in 452 and 451 of 500, of which `t` critical values would recover 8 and 13 (#110);
  - nothing says so when a fit runs: `cre` and `first_difference` warn on every fit, and
    `basis_within` never does (#107).
- **Held for Part III**, recorded file by file in the plan: the audit files that call the
  `PanelDML` of the November working copy or report its numbers, the end-to-end review of
  2026-11-22 and the second audit it reviews, five test files that need a held file, and one
  test of the minimum-wage case that expects a zero date-HAC standard error to be returned
  rather than refused. That `PanelDML` never landed, because #100 brought another design: what
  was written for it is archived, and the two reviews land after release 1.2.0. #100 lands the
  held publication test and recomputed versions of the held Chapter 6 and 8 draws. Several
  landed audit reports link `09-panel-retail-insurance.md` of the 2026-11-19 folder, a held
  report of the November working copy; `docs/audits/2026-11-29_chapters_6_8/` supersedes it for
  Chapters 6 and 8.
- **Held for their licence:** the rows of the Survey of Professional Forecasters and two
  receipts that embed them ([`DATA_SOURCES.md`](audits/DATA_SOURCES.md)).

### Known limits of what is on `main`

- `PanelDML` outside the study's design, above (with #100).
- **The archived cricket forecast replays only on some machines:** `GroupKFold` orders groups
  of equal size with an unstable sort. The issued forecast stands; the two tests that replay
  it are held (#86).
- The default interval of `TemporalPLRDML` is far too short when few scored rows carry the
  treatment's variation (#81), and under persistent scores (#54). For the second case there is the option
  `hac_prewhiten=True`, which helps and does not rescue very persistent scores.
- The default learners are biased under persistent covariates (#51); with the lasso learner the
  estimate depends on the treatment's units. The validation gates cannot detect these failures
  (#56).
- Series-mode g-estimation returns direct effects, not blips, under feedback from treatment to
  state (#50).
- `FREDLoader`: in a daily frame, a series with no weekend rows repeats Friday's year-over-year
  change on some Mondays, and an unknown `series_set` means `"basic"` without a word (the two cases
  of #62 that #99 did not repair); a lower-frequency value stands at FRED's date, so a week-ending
  series stands up to six days late and a quarter months before its publication (#104). The 401(k)
  default control list includes post-treatment wealth (#63).
- `fwl_residualize` reports an R² of NaN for data scaled to 1e-170 or 1e155, where the right
  value is about 0.51: the sums of squares underflow or overflow (#90). `double_ml` and
  `robinson_estimator` refuse at those scales. `fwl_vs_ols_comparison` reports a match for a
  wrong OLS slope at extreme treatment scales (#95).
- Open findings on the manuscript: #49 and #103. #65 is repaired (#98, #106) and closed. Its checks
  that need no Julia pass on `main` after #127, and the eight Julia blocks of Appendix A parse.
- The benchmark changed no default. The owner chose on 2026-12-24 what follows from it, and the
  [plan of the follow-ups](plans/active/2026-12-24_follow_ups.md) carries it out one pull request at a
  time, except that the learners (#51) and the repair of #54 share one (the owner's answer of
  2026-12-27, section 7 of that plan). Until a step is merged, the limits stand as they are written here.

## Baseline

Gate on `d105ac0` (step 3 of the follow-ups; the commit after it changes this section only), in the
locked environment (`uv sync --locked --all-extras`, Python 3.13), with one thread per process. The
test suite was split over several processes, by file for tiers 1 and 2 and by test function for tiers
3 and 4:

| Gate | Result |
| --- | --- |
| `ruff check`, `ruff format --check` | pass (183 files) |
| `mypy dml_ts/` | no issues in 50 source files |
| Test collection | 3,317 collected |
| Tier 1 | 914 passed, 2 skipped |
| Tier 1 + Tier 2, coverage | 3,091 passed, 6 skipped; coverage 88.83% (gate 70%) |
| Tier 3 + Tier 4 | 209 passed, 26 skipped; the four tests of the fold study passed |
| Examples | 18 of 18 run |
| Doctests | 75 passed, 12 skipped |
| Sphinx `-W` | build succeeded |
| Book (`make`) | 264 pages, no fatal TeX errors; overfull and underfull boxes are reported, not blocking |
| Web (`npm run validate`, `npm run build`) | 10 chapters, no errors; the build succeeded |
| Drift guard | every ported chapter's recorded hash matches its `.tex` (the guard compares hashes, not content) |
| Tables of the method comparison (`tables.py --check`) | every printed table equals the stored results |
| Chapters 6 and 8 (`docs/audits/2026-11-29_chapters_6_8/checks.py`) | 122 checks agree |
| Paired stress study (the weekly step's command) | recomputes the archived draws and summary byte for byte; its checks and the comparison with the archive pass |

Step 3 changed no file of the package, the examples, the book, the website or the documentation pages.
So these results stand from step 2: the tests of tiers 3 and 4 on `13fa3b1`, the examples, the doctests
and the paired stress study on `a8f652f`, the book and the website on `5261c01`. Since the first of
these commits one line of the package has changed, which converts an argument of `compare_time_series`
to a Python integer, and since the second none.

The fold study adds four tests to tier 3, and they were run on `56a403f`. Two of them need the table of
all its draws (163 MB), which will be attached to release 1.2.0. Without it they are skipped.

Not run: the test cases that replay external archives (6 in tiers 1 and 2, 26 in tiers 3 and 4), and
29 of the 96 listings of the chapters. For each of these `test/docs/test_chapter_listings.py` names the
reason: it needs a key for FRED, data that the repository does not hold, or the reader's own data, it is
an excerpt, or it repeats a study that takes minutes.

## Roadmap

The owner's goal, stated on 2026-12-25: a finished book for working data scientists. It is done when
release 1.2.0 is out and the landing of November is closed. The
[roadmap review](plans/active/2026-12-25_roadmap_review.md), section 10, has the decisions and the order.
Section 7 of the [plan of the follow-ups](plans/active/2026-12-24_follow_ups.md) has the owner's answers of
2026-12-27.

| Stage | Content | Gate |
|---|---|---|
| **Part II** | Done in #100: `PanelDML` rebuilt with the nuisance treatment a required argument, the study under its frozen protocol, the challenge; the owner's decision of 2026-11-29 on what is supported | merged on 2026-11-30 (`d6d41c4`) |
| Alongside Part II | Done: #65's errata (#98, #106), the web scaffold (#101), FRED under pandas 3 (#99). #57, #59, #85, #97 and #105 with the method comparison. Next: #49, #103; the comments of `main.tex` | one pull request each |
| **Part III** | Begun in #100 (Chapters 6 and 8 recomputed) and continued with the paired stress study (#109), run under a protocol frozen before it and amended twice after its reviews. What remains, by the owner's decision of 2026-12-25: the two dated reviews of 2026-11-22 land unchanged, and what was written for the `PanelDML` of the November working copy is archived with a public note | after release 1.2.0 |
| Method comparison | Done in #127: benchmark, comparisons in every chapter, interactive model | merged on 2026-12-24 (`0a4a947`) |
| Its follow-ups | [Plan of 2026-12-24](plans/active/2026-12-24_follow_ups.md): done are two-sided folds (#53) and the prewhitened interval (part of #54) as options and the fold study (#116); next are the learners (#51), the slope of `PanelDML` (#126) and its notice (#107), release 1.2.0. By the owner's decision of 2026-12-25 the release also waits for the repair of #50, #54 and #81 | one pull request a step, except that the learners (#51) and the repair of #54 share one; merged when all checks pass and an independent reviewer has nothing open |
| Close | A final conservation check against the snapshot; old branches, the retired working copy and the mirror backups removed, except the branch that holds the archived files | the owner |
| Methodology | #56; then #61, #63, #44, #41, #42, #58, #66, #21, #70, #71, #86. Not yet placed in this order: #62, #104, #90, #95, #108, #124, #129, #132. The row Research has #52, #55, #110, #133 and #134 | after the close; by what printed numbers depend on |
| Research | [Review of 2026-12-25](plans/active/2026-12-25_roadmap_review.md), section 5: candidates by subject, most with a size, none begun. The cross-check of `PanelDML` against DoubleML (#135) runs beside the release. After the close, by the owner's decision, intervals come first, then effects over several periods and examples with real data. Their issues are #110, #133 and #134 (and #81, if 1.2.0 only refuses or warns), and #52 and #55. Also tracked: Clarke and Polselli's table (#115), the literature still to read (#114), one registry of works (#117) | the owner chooses; a study runs under a protocol frozen before it |
| Deferred | EconML heterogeneity examples as tested features; blocking stationarity, cointegration and overlap diagnostics, opt-in and built on temporalcv; heterogeneous `theta_t(X)`; other book content from a new baseline | after the methodology stage |

## History

From May to June 2026 the repository went through a truth-first remediation (2026-05-02:
overclaims removed, toolchains gated in CI), the web companion (`web/`, all ten chapters ported
by 2026-06-01, drift-guarded), the `dml_ts` namespace (2026-06-01), `DynamicGEstimationDML`
(2026-06-04) and the move onto temporalcv 2.2.0 (golden-neutral, 1.1.3 and 1.1.4). Its decisions are in the [2026-05-30 audit](audits/2026-05-30_repo_quality_methodology_audit.md), the CHANGELOG and `docs/archive/`; its last baseline (2026-06-14: 851 tests collected, a 209-page book) is in the version of this file before 2026-11-27 (`git show c84ce72:docs/CURRENT_STATUS.md`). The web companion's working notes are in `web/CLAUDE.md` and
`web/UPSTREAM_ISSUES.md`.

## Canonical References

- Current audits: the November 2026 folders listed in `docs/audits/README.md`
- Data sources, licences and held files: `docs/audits/DATA_SOURCES.md`
- Superseded audits: `docs/audits/2026-05-30_repo_quality_methodology_audit.md`,
  `docs/audits/2026-05-02_repo_quality_methodology_audit.md`
- Historical status and reports: `docs/archive/`; older plans: `docs/plans/archive/`
- Active plans: `docs/plans/active/`
- Package documentation: <https://brandon-behring.github.io/double_ml_time_series/>, served since
  2026-12-24 from the branch `gh-pages`, which the docs workflow writes
- Web companion: `web/CLAUDE.md`, `web/UPSTREAM_ISSUES.md`

## Working Rules

- Runtime behavior, tests, examples, build logs and primary literature outrank old roadmaps or
  status files.
- Public snippets in README, Sphinx, examples and chapters either execute under documented
  dependencies or are labeled as conceptual.
- The current temporal estimator is scalar temporal PLR DML, not recursive dynamic
  g-estimation.
- "Production" language means book-companion production concepts unless code is explicitly
  tested as deployable software.
- LaTeX `chapters/*.tex` is canonical book content; the `web/` MDX is a parallel port,
  drift-guarded against it.
