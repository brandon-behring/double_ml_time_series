# Changelog

All notable changes to the `dml_ts` book-companion package.

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning policy: see [CONTRIBUTING.md](CONTRIBUTING.md) (pre-PyPI; book listings
are the compatibility contract).

## [Unreleased]

### Added

- `double_ml_interactive` and `InteractiveDMLResult` (`dml_ts.dml.interactive`): cross-fitted AIPW
  for a binary treatment, the interactive model of Chernozhukov et al. (2018, Section 5). It
  estimates the average effect or the average effect on the treated when the effect varies from
  unit to unit; `double_ml` estimates a variance-weighted average there. Folds are stratified by
  treatment, propensities outside `[trim, 1 - trim]` (for the treated: above `1 - trim`) are set to
  the bound and counted in a warning and in the result. Estimate and standard error equal
  DoubleML's `DoubleMLIRM` on the same folds to 1e-9.
- `cv_strategy="two_sided"` in `TemporalPLRDML`: every block of rows is scored by learners that were
  trained on the rows before and after it, less `max(gap, n_lags)` rows on each side. Every row after
  the first `n_lags` is scored. It is meant for relations that are stable over time and dependence that dies out
  with distance; Chapter 5 states both conditions. `RollingWindowDML` takes `cv_strategy` and `gap` too.
  Forward folds stay the default. With the same history and gap the estimate equals that of the
  two-sided rows of `compare_time_series`, with which the benchmark was run. In Chapter 6's rolling
  windows the bias of boosting falls from 0.12 to 0.02. (#53)
- `hac_prewhiten=True` in `TemporalPLRDML`: the standard error of Andrews and Monahan (1992), as
  `temporalcv` computes it, for scores that are strongly autocorrelated. With a coefficient of 0.8 in both
  residuals and 500 rows its interval covers in 92% of the archived series, and the default one in 87%.
  It does not rescue very persistent scores. The default interval is unchanged, and the result says which
  one it holds (`hac_prewhitened`). (part of #54)
- `TemporalPLRDML` and `RollingWindowDML` accept a scikit-learn estimator for `model_y` and
  `model_t`, as `double_ml` and `PanelDML` do. (The names and the defaults change in this release:
  see "the learners behind the names" under Changed.)
- `dml_ts.validation.classical_estimators`: OLS with robust and Newey-West errors, spline and
  product terms, lasso selection with the plug-in penalty (single and double selection),
  inverse-propensity weighting, parametric AIPW, bias-adjusted nearest-neighbour matching, and
  impulse responses of a vector autoregression. Each is checked against an implementation from
  outside this package: statsmodels, or the R packages `hdm` and `Matching`
  (`test/fixtures/r_references/`). Linear g-estimation is there too. Matching,
  weighting and AIPW estimate the average effect or the effect on the treated.
- `dml_ts.validation.method_comparison`: five functions that fit double machine learning and the
  other methods to the same rows and return one table: `compare_cross_section`,
  `compare_time_series`, `compare_impulse_responses`, `compare_panel` and
  `compare_dynamic_treatments`. A method that fails keeps its row, with the message; a method that
  does not apply is listed with the reason. Several learners are combined by short-stacking.
  `repeat_comparison` runs one of them on many datasets with a known effect and returns the bias,
  the spread and the coverage of every method.
- `dml_ts.validation.comparison_designs`: the simulated designs for those tables, with their true
  effects and, where they are known, the true nuisance functions.
- Ten examples that set double machine learning beside other methods
  (`examples/example_compare_*.py`): independent rows, four shapes of an interaction, 401(k)
  eligibility, a hidden confounder with an instrument, effect functions (S-, T-, X-, DR- and
  R-learner), one series, impulse responses, a panel, treatments in several periods, and quarterly
  macroeconomic data.
- **A benchmark against other methods** (`docs/audits/2026-12-23_method_comparison/`) under a protocol
  frozen before the run: 28 cells of 400 datasets, for independent rows, one series, impulse
  responses, a panel and treatments in several periods. DML wins where its learner finds how the
  controls act and a regression has no term for it. Trees find a jump where two controls are both
  high. Boosting as set here misses a jump where two controls have the same sign, a product, and a
  jump in the signs of three controls. It finds the first two of these if it may go on for longer, or
  with products of the controls as further columns. Where a regression has the right terms, the
  regression is as good or better. Nothing repairs a hidden confounder. A repetition of the first
  tenth is byte-identical.
- **A study of fold layouts for one series** (`docs/audits/2026-12-26_fold_geometry/`,
  `scripts/validate_fold_geometry.py`) under a protocol frozen before the script was written: nine
  designs, seventeen layouts, seven intervals and 625 rules. None failed, and 21 are undetermined, 18 of
  them on the forest. Training rows next to a scored block bias the estimate from either side, if the
  treatment is related to nearby errors of the outcome and the learner follows its neighbours in time.
  For ridge on two controls the leak was shown to be below 0.05 standard deviations of the estimate in 61
  of 64 cells of 1,000 rows, and a gap gained nothing. No layout repaired the default interval for
  persistent scores. No default changes. (#116)
- Both editions of the book set DML beside other methods in all ten chapters, with measured
  tables that `tables.py` of the benchmark writes and a test compares with the stored results. New
  there: the interactive model and its AIPW score, an instrument for a hidden confounder, 401(k)
  eligibility and participation, the National Supported Work experiment, choice of learner and
  stacking, impulse responses, persistent controls, and learners for effect functions.
- Chapter 8 explains the bias of +0.15 that it prints for `PanelDML` with ten controls: cross-validation
  chooses one penalty for the outcome and another for the treatment. In that design the difference pulls
  the estimate toward 0. A smaller dictionary is no guarantee: with 55 columns, 400 rows and a noisy
  outcome the bias is -0.16 for an effect of 1. The docstring of `PanelDML` and the guide say so. A
  regression with product effects is the better estimator in that design. The behavior of `PanelDML` is
  unchanged.
- Seven figures, for print (`figures/`) and for the web edition (`web/public/figures/`), drawn by
  `figures.py` of the benchmark. The book had one.
- A guide to these comparisons (`docs/sphinx/user_guide/comparing_methods.rst`) with the results of the
  benchmark, and sections on the interactive model and on comparisons in the quickstart and the
  README. The guide on independent rows covers an instrument.
- `test/docs/test_chapter_listings.py` runs the listings of the chapters that need no key and no
  download, compares what they print with the printed output, and holds both editions to the same
  listings. `test/dml/test_instrument.py` checks the ratio of two DML slopes against DoubleML and its
  coverage.
- `test/docs/test_page_listings.py` runs the Python listings of the README, the quickstart and the user
  guide, and compares what they print with the output that the page shows.
- `test/validation/test_method_comparison_replay.py` fits the first dataset of every design of the
  benchmark again, with boosting as the only learner, and compares the rows with the stored ones.
  `test_method_comparison_archive.py` also checks the numbers that sentences of Chapters 1, 2, 3 and 5
  to 9 quote.
- Documentation only: a literature audit of 3 December 2026
  (`docs/audits/2026-12-03_literature_audit/`) and the two literature reviews of 2 December
  2026 that it checked (`docs/research/2026-12-02_dml_time_series_review/`, 161 works;
  `docs/literature_review_2026_12/`, 177 works). Both reviews are maps written in one
  automated pass; they land corrected in place, each with an `ERRATA.md` that lists what was
  corrected and what is known to be wrong or unchecked, and without their full-text caches.
  The audit records 46 quotations from cached primary sources with file, line and hash, and a
  script that checks them against a local cache (`verify_quotes.py`; its text handling, its
  exit status and the committed page are tested in tier 1). No estimator, default or
  documented claim of the package changes.
- `dml_ts/dml/_panel.py` (private): `panel_standard_error`, the standard error of a scalar panel
  score clustered by unit, by unit and date (Cameron, Gelbach and Miller), or by date with a
  Newey-West correction, checked against statsmodels to 1e-12. Identifiers are compared as
  given: `group_codes` keeps the unit `1` and the unit `"1"` apart and does not round floats,
  where converting first would have merged them; a categorical is coded in the order of its
  categories. An unknown method, scores that are not a finite real vector (complex, text or
  masked among them), identifiers that are not one per observation (a string, a set, a
  mapping, a DataFrame or a masked array among them), and a standard error that is not
  finite and positive (a zero date-HAC standard error among them) are refused. The redesigned
  `PanelDML` (below) computes its standard errors with it. With it land three audit scripts that need
  only these standard errors, each reproducing its stored output: `retail_check.py` (the
  Chapter 4 retail tables, byte for byte), `external/questions/minimum_wage.py` (exactly with
  one BLAS thread; within 4e-16 with several, where the regressions round differently) and
  the evaluation audit's `design_probes.py` (byte for byte), with the two tests that import
  them. One test of the minimum-wage case stays held: it expects a zero date-HAC standard
  error to be returned.
- `dml_ts.validation.effect_forecast` freezes a set of effect forecasts with their protocol
  under a digest, and scores them against experimental estimates that are supplied later.
- The November audits under `docs/audits/`, with 33 test files: the time-series DML audit and
  its replays of published experiments (2026-11-19), the evaluation-methods audit (2026-11-21),
  the ACIC coverage study and the mathematical review (2026-11-22). 18 files of these folders
  are not in the repository: 15 call the redesigned `PanelDML` or report numbers of the
  November working copy (recorded file by file in
  `docs/plans/active/2026-11-24_backlog_landing.md`; `insurance-rolling.csv` among them is
  superseded by #100's rolling outputs), and 3 reproduce a provider's rows under terms that do not grant
  redistribution (listed in `docs/audits/DATA_SOURCES.md`, with the licences and attributions
  of the data files that are here). Four files whose sources state no licence that grants
  redistribution are in the repository by the owner's decision of 2026-11-26: three ACIC
  result files with the organizers' true effect for each contest file, and six announced
  cricket fixtures. The reports were written against the November working copy and
  refer to the files that are not here, and to the fold transformations of a module, a script and two tests that are not landed either. 32 test cases replay external archives and skip unless `DML_TS_EXTERNAL_REPLAY=1` is
  set. Two tests that replay the archived cricket forecast are held: its fold assignment
  depends on the CPU through an unstable sort, so the forecast reproduces only on some
  machines (#86). (#65)
- The public-data experiments under `docs/audits/2026-11-21_public_data_extensions/`: recovery
  of known effects on bicycle demand, an observed household electricity offer, switchback
  designs on ride counts, and randomization inference for a repeated cooperation game, with
  their scripts, reference outputs and input digests. The reference files hold estimates
  computed here; their sources and licences are in `docs/audits/DATA_SOURCES.md`.
- `scripts/validate_falsification.py`, a paired stress study of the public estimators: four
  scenarios of 500 replications, the methods of a scenario fitted on the same draws. It lands
  with its archived run, made under a protocol frozen before it and amended twice after its
  reviews (`docs/plans/active/2026-11-30_falsification_protocol.md`; the draws and the summary
  are the first run's bytes, the provenance file is the last run's), and
  `test/validation/test_paired_stress.py`; the weekly tier 4 job replays the archived seed with
  `--check-controls`, compares its summary with the archive (`--compare`) and uploads its draws. What the run shows: under shocks shared by all
  units in a week, `PanelDML` with unit effects alone covers in 243 of 500 panels, with unit
  and week effects in 452, and with two-way clustering of that fit in 451; on persistent
  scores the HAC interval of `TemporalPLRDML` covers in 424 of 500 against 313 for the
  lag-zero interval; a common cause left out of the controls biases the slope by +0.5025 and
  no interval covers. `check_controls` checks directions (two biases, three paired gains, one
  ordering of sampling SDs), a coarse coverage band for the two rows that carry no stress, and
  that no row has more failed fits than 2% of its attempts. It does not check that the HAC or the panel intervals cover at their
  nominal rate, and they do not
  (`docs/audits/2026-11-19_time_series_dml/10-property-tests-and-falsification.md`).
- Twenty-five tests of closed forms, with no package change. Fourteen run an estimator; the
  others test the kernel routine or the panel transform directly. Each states what the code
  returns; none marks a defect as fixed.
  `test/dml/test_scientific_oracles.py` (8, through the cross-sectional estimators FWL,
  Robinson and `double_ml`): on a three-stratum population in which every stratum effect is
  positive, the slope is -1563/1769 when the treatment regression is linear in the stratum,
  and 519/323 when it is saturated (the negative-weight item of #55); with a quadratic dose
  response and a treatment residual independent of the control, the slope is the average
  partial effect plus `E[g2] E[nu^3] / E[nu^2]`.
  `test/dml/test_formula_contracts.py` (4, through `temporalcv.newey_west_se` alone): the
  expectation of the Bartlett estimate at the automatic bandwidth on scores with
  autocorrelation exactly `r**k`, as a fraction of the variance of the mean; in standard
  errors 0.7552 at 100 scores and 0.8496 at 500 for `r = 0.64` (#54). No estimator is run.
  `test/dml/test_panel_cross_fold_dependence.py` (13, six of them through `PanelDML`): in one
  stripped design (`fixed_effects="time"`, a control column of zeros, standard-normal
  treatment and noise) the held-out residuals are the data less the training units' period
  means, which correlates the scores of different units; at 24 units and 16 periods the root
  of the expected unit-clustered variance is 0.928 of the root mean squared error with 3
  folds, 0.962 with 6 and 0.975 with 24. This is the mechanism of #110 in closed form and not
  its figure: the 0.86 that #110 reports (0.867 in the stress study's own run) is for unit and
  period effects with informative controls, which no test here runs.

### Changed

- **Breaking: the learners behind the names, and the default learner** (#51).
  - One table, `dml_ts.dml._learners`, says what a name stands for, and every estimator reads it. The
    names are `"ridge_boosting"`, `"ridge"`, `"lasso"`, `"linear"`, `"random_forest"` and
    `"gradient_boosting"`. Each stands for a regressor, and for a classifier that predicts a treatment
    coded 0 and 1 where an estimator asks for one.
  - `"ridge_boosting"` is new, and it is the default of `double_ml`, `double_ml_interactive`,
    `TemporalPLRDML` and `DynamicGEstimationDML`, where the forest was. It is the class
    `RidgeThenBoosting`, exported from `dml_ts.dml`: ridge regression with a cross-validated penalty,
    then boosted trees on what it leaves. It is the learner `ridge + boosting` of the method
    comparison and moved here from `dml_ts.validation.method_comparison`, with three changes. Its
    trees stop when the held-out rows gain nothing at all, where scikit-learn asks for an absolute
    gain of 1e-7, which depends on the units of the outcome. It reads sparse controls as a dense
    array. And its trees read a column of pandas' category dtype as numbers, as its ridge regression
    does, where they read categories. A test replays the first dataset of every design of the method
    comparison with it, and the archived rows are reproduced. `robinson_estimator` and
    `RollingWindowDML` keep the forest.
  - Why `RollingWindowDML` keeps the forest: by the owner's rule of 2026-12-24 its default changes
    only if, in the study of rolling windows behind Chapter 6, the error of the new learner is not
    the larger one. It is the larger one: over 700 windows of 100 series an RMSE of 0.180 against
    0.135 for the forest, and the smaller error in 1 of the 100 series
    (`docs/audits/2026-12-27_learner_defaults`, where the rule was fixed before the first fit).
  - A limit of `"ridge_boosting"` and `"lasso"`, which their description now names with a measured
    case: they choose the penalty of the outcome model and that of the treatment model apart, and
    with many controls for few rows that multiplies the estimated effect by a factor below 1 (#126).
    On 48 datasets of 200 rows and 150 controls the factor is 0.92 for the default and 0.89 for the
    lasso; with one penalty for both models it is exactly 1. `"ridge"` and `"linear"` are no remedy
    in that design: their 95% intervals cover in 56% and 50% of the datasets (same folder).
  - Why the default changes: a tree predicts a constant beyond the values it was trained on, and a
    persistent control wanders into such values. On the design of #51 (a control with autocorrelation
    0.98, 500 rows, no lag, five forward folds, a slope of 2) the estimates of the forest are too high
    by 0.71 on the average of three series, and those of the default by 0.03 on the average of six
    (`test/dml/test_learners.py` asserts more than 0.3 and less than 0.1).
  - `"ridge"` and `"lasso"` see every control in units of its standard deviation. `"ridge"` keeps the
    penalty 1. `"lasso"` chooses its penalty by five-fold cross-validation, where it had a penalty of
    0.1 in the units of its target. Estimates with these two names differ from those of 1.1.4.
    `Ridge(alpha=1.0)` and `Lasso(alpha=0.1, max_iter=2000)`, passed as objects, are the learners of
    1.1.4. In `double_ml_interactive` the name `"ridge"` of 1.1.4 also stood for the propensity
    learner `LogisticRegression(max_iter=1000)`, on the controls as given.
  - With `"ridge"`, `"lasso"` and `"ridge_boosting"` the estimate does not depend on the units of the
    controls, the outcome and the treatment: in the tests a factor of 1,000 either way moves it by less
    than one part in ten million. One case is excepted: `double_ml` with the default gives the
    classifier to a treatment with the values 0 and 1 only. The same treatment recorded as 0 and
    1,000, or as 1 and 2, is read as continuous, and its slope is not the slope of the 0/1 coding in
    the new units (they differ by 5% in a test).
  - The default does not take a missing value in the controls, which the forest did: `double_ml`,
    `double_ml_interactive` and `TemporalPLRDML` with the default raise scikit-learn's
    `Input X contains NaN`. `"random_forest"` still fits such controls.
  - `"linear"` is a name in every estimator. `DynamicGEstimationDML` still reads `"ols"` as `"linear"`.
    Its `"random_forest"` is now the forest of the table (100 trees of depth at most 5, at least 10
    rows in a leaf), where it had a forest without these limits. The logistic regression of
    `"linear"` has no penalty and gets each control divided by its standard deviation, so that its
    solver reaches the same fit in any units.
  - A treatment coded 0 and 1. `double_ml` with the default predicts it by boosted classification
    trees, as the method comparison did. These trees hold out a tenth of their training rows and put
    at least 20 rows in a leaf. Where a training fold has fewer than two rows of an arm, or fewer
    than 45 rows, so that no tree could split, the regressor predicts the treatment and a
    `RuntimeWarning` says so. In `double_ml_interactive` every name has a classifier (`"lasso"` and
    `"linear"` are new there). There the default is refused with a `ValueError` where a fold trains
    on fewer than two rows of an arm or on fewer than eleven rows, and `"lasso"` where a fold trains
    on fewer than five rows of an arm. Where a fold trains on fewer than 45 rows, the boosted
    classifier gives all its rows one propensity, and a `RuntimeWarning` says so.
  - `"ridge_boosting"`, `"ridge"` and `"lasso"` read a sparse matrix of controls, and a pandas frame
    whose columns are all sparse, as dense numbers, and give the estimate of the same numbers held
    densely.
  - `PanelDML` refuses `"ridge_boosting"` by name where it refuses the two tree names.
  - An unknown name is refused with one message in every estimator, `Unknown model type: ...`, which
    lists the names. `RollingWindowDML` refuses it when it is fitted, where it skipped every window
    with a warning and returned no estimate.
  - Archived studies. Two scripts whose study a test replays now pass the learners of 1.1.4 as
    objects: `scripts/validate_falsification.py` (the paired stress study, Amendment 3 of its
    protocol) and the driver of the mathematical review. Fourteen other scripts under `docs/audits`
    and `scripts` that name `"ridge"` or `"lasso"`, or no learner, were left as written and were not
    run again. `docs/audits/README.md` lists them.
  - Golden values: the nine pins that are fitted by the name `"ridge"` are regenerated. Nine pins are
    added that pass `Ridge(alpha=1.0)` as an object; they hold the values of 1.1.4, which the
    estimators still reproduce to 1e-9.
- `TemporalPLRDML` and `RollingWindowDML` refuse an unknown `cv_strategy`, and a `gap` that is not a
  non-negative integer, when they are created. A rolling estimator would otherwise skip every window, with
  a warning.
- CI runs the examples four at a time.
- **Breaking: `PanelDML` is redesigned** (#84, #77). It estimated the effect after demeaning
  the controls, which is biased when the confounding is not linear in them: with 40 units, 15
  periods and a confounder `x**2`, the default forest gave a bias of +1.07 for a slope of 2
  (#84). That procedure is no longer offered. What replaces it:
  - `nuisance` is a required keyword argument with three values, each a way for the learners
    to see the controls. `"basis_within"` builds a cubic polynomial dictionary of the controls
    on levels and applies the fixed-effect transform to the outcome, the treatment and the
    dictionary; its learners must be linear regressors (alone, or after scalers in a
    pipeline): a tree learner, a classifier and a pipeline with any other step are refused.
    The dictionary has 219 columns for nine controls, and the fit degrades as it grows
    (coverage 0.73 with nine controls and 480 rows, 0.47 with twelve, where `"cre"` kept
    0.97 and 0.90). Up to 1.1.4 the package's named `"lasso"` had a fixed penalty in the
    units of its target and was not invariant to rescaling the outcome and the treatment (a
    slope of 2 came back as 1.47 with both multiplied by 0.1); from this release the name
    chooses its penalty by cross-validation (see "the learners behind the names").
    `"cre"` (correlated random effects) lets any learner see the controls and their unit
    means and takes within-unit residuals, the treatment-mean correction of Clarke and
    Polselli (2026, Section 5.1.1). `"first_difference"` learns the differenced outcome and
    treatment on the controls of both periods; it uses consecutive periods only. Which of
    them recovers the effect with intervals that cover, and with which learners, is the
    question of a simulation study under a frozen protocol
    (`docs/plans/active/2026-11-27_paneldml_protocol.md`). The study ran twice with identical
    draws (`docs/audits/2026-11-28_paneldml_study/README.md`). By its own validity rule it is
    not valid, by one replication, so it draws no verdict; its draws show that every
    candidate fails the protocol's interactive cell, whose confounder is a unit-specific
    slope that no model with an additive unit effect removes, and that `"basis_within"` with
    ridge or lasso covers and meets the bias rule in the eight other gating cell-sizes. What
    is supported is the owner's decision, below.
  - `model_y` and `model_t` are required too, and take a scikit-learn estimator as well as
    one of the package's names.
  - Folds hold out whole units, shuffled with `random_state`. Before, unit-major rows went
    to a time-series split, so the first units were trained on and never scored, and the
    result depended on the order of the rows. For a fixed `random_state` it no longer does: a
    test permutes the rows under each nuisance treatment with one-way effects, and under
    `basis_within` with two-way effects, and gets the same estimate, standard error, scored
    rows, scores, residuals and folds; another, with learners that predict zero, checks that
    each residual belongs to the row its index names and that the folds hold whole units.
  - `inference` replaces `cluster_se`: `"unit_cluster"` (the default) or `"two_way_cluster"`
    with `fixed_effects="twoway"`. There is no unclustered standard error any more.
  - Two-way effects. Under `"basis_within"` they are projected out, by solving for the date
    effects after the unit means are removed, which is exact for an unbalanced panel; one
    pass of each mean, as before, is not. (Exact to float64 beside the largest magnitude in
    a column: units that differ by many orders of magnitude are transformed less exactly in
    the small ones.) Under `"cre"` the learners are given the period means of the controls
    and of the treatment, taken over the training units (Fuhr and Papies, Section 4.5.4),
    and under `"first_difference"` a dummy for each date: the period effects are modelled
    by the learners and not projected out. With a period effect that is not in the controls,
    linear learners and boosting returned 1.97 to 2.03 for a slope of 2 and the package's
    forest 2.08 and 2.15, where leaving the effect in gives 3.6 to 3.7. Under each treatment a
    held-out date without a training row is refused; which dates those are depends on the
    fold assignment.
  - A classifier given as a learner is read through its class probabilities, as in the
    other estimators.
  - The inputs go through the input boundary of the other estimators: `Y` and `T` are read
    by value, pandas inputs with different indexes are refused, the identifiers included.
    Identifiers are compared as given and never cast: the units 1.00 to 1.29 were one unit
    and are thirty (#77). A repeated (unit, date) pair, a NaN or an infinity, and fewer units
    than folds are refused.
  - **What is supported** (the owner's decision of 2026-11-29, after the study in
    `docs/audits/2026-11-28_paneldml_study`): `"basis_within"` with a cross-validated linear
    learner. With one control, six periods and 80 or 160 units its 95% interval covered in 93 to
    96% of 1,000 panels in each of the eight gating cell-sizes other than the two with a
    unit-specific slope of the control; in those, which no treatment of this model can pass, it
    covered in fewer than 1%, and in the cells that do not gate, with feedback from the
    outcome to the treatment and with 20 units, in 86% and 89.2 to 89.5%. The study draws no verdict by its own validity
    rule (one of thirty true-nuisance checks missed by one panel in a thousand), so these are
    measurements and not a pass. `"cre"` and `"first_difference"` are not validated: every fit
    with them emits a `PanelNuisanceNotValidatedWarning` (exported from `dml_ts.dml`), and the
    names `"random_forest"` and `"gradient_boosting"` raise `ValueError` under them, because the
    package's forest and boosting failed every gating cell there; `"ridge_boosting"`, which fits
    boosted trees too and was not in the study, raises with them; an estimator object is taken
    as it is given.
  - `fit` returns a `PanelDMLResult` (a `TemporalPLRDMLResult` with the nuisance treatment,
    the inference method, the input position and fold of every scored row, and the counts
    of units, dates and rows that were not scored).
  - A treatment that the fixed effects absorb is refused under each nuisance treatment, as
    before, and so is one that the learners explain down to rounding. Under
    `"first_difference"` both are judged against the rows that enter a difference.
  - Rows of a unit with one row are neither scored nor used for training when there are unit
    effects.
  - Known limit: the unit-clustered interval needs many units whose treatment varies. On a
    panel of 30 units of 10 periods with ridge learners, it covered the slope in 13 to 34% of
    200 replications when one unit carried all the variation, in 80 to 85% with five such
    units, and in 90 to 92.5% with all thirty; the estimate itself had a mean of 2.00 to 2.03
    (`docs/audits/2026-11-28_paneldml_study/few_treated_units.py` and `.txt`; the other
    figures of this entry are in `supplementary_checks.py` and `.txt` beside it).
- **Chapters 6 and 8 are recomputed with the redesigned `PanelDML`** (#84), in both editions,
  from runs whose configuration was fixed before they were made
  (`docs/plans/active/2026-11-29_chapter_tables_protocol.md`, commit `6142040`), and printed as
  they came. `scripts/mc_panel_dml_table.py` (Chapter 6's table, 100 panels) and
  `scripts/mc_insurance_pricing.py` (Chapter 8's panel table, 200 panels under `basis_within`
  and `cre` with four control sets; one product's rolling windows over 200 draws, with a break
  test) write provenance files with each script's SHA-256, the configuration and each output's
  SHA-256. The known-issue notes become scope notes that quote the PanelDML study and say that
  the chapters' designs lie outside it.
  - Chapter 6: the listing fits `basis_within` with `RidgeCV` beside a pooled `double_ml`; two-way
    effects are the exact least-squares solve; the forward folds and the date-HAC remark are
    gone with the options; the table adds coverage with `t(39)` critical values, which the
    package does not offer. The fixed-effects intervals cover in 89 and 88 of 100 panels.
  - Chapter 8: with all ten controls `basis_within` is biased by +0.150 and covers in 69 of
    200 panels, and the unvalidated `cre` covers in 187; with the lag alone both are biased by
    about eight Monte Carlo standard errors; the listing's estimate moves from -0.453 to -0.953
    when only the fold seed changes; the rolling windows cover in 74.9% and 73.8% of windows and
    the break test rejects in 21.5% of draws; the validation check given after the
    pipeline fails on the pipeline's synthetic panel (an error of 43% on that one panel), and
    the text says so. The comparison
    without product effects is removed: in the moderate design they do not enter the
    treatment, so leaving them out adds noise and, in expectation, no bias. Applied to the same
    draws without the break (`break_test_without_break.py`, added after the review), the break
    test rejects in 22.0%: its size is about 22%, and with the break it rejects no more often
    (the paired difference is 0.5 points, SE 1.9). A code comment that read the effect of -0.8 as "0.8 units more sales" for a
    competitor rate one basis point higher now says 0.8 fewer.
  - `docs/audits/2026-11-29_chapters_6_8/checks.py` runs every complete listing as printed and
    compares, in both editions, the four output blocks, every cell of the three tables and 65
    phrases that quote numbers with the runs (122 checks; each of 320 numbers changed in a copy
    is caught). The prose outside those phrases is not checked.
    `test/integration/test_published_results.py` compares the tables of Chapters 4, 5, 6, 8
    and 10 with their archives and each provenance file with the protocol.
- `validate_dgp_recovery` takes `nuisance` as a required keyword, as `PanelDML` does, and
  fits it with `RidgeCV(alphas=np.logspace(-3, 3, 13))` for both learners, product effects,
  `min(5, n_products)` whole-product folds and product-clustered standard errors. In the
  moderate design, whose outcome also depends on the previous month's treatment, that
  treatment is a control and each product's first month is left out (before, the lag was
  omitted). `realism="full"` is refused: its effect differs by product and changes at a regime
  break, so a panel fit has no single effect to recover (before, a pooled fit was scored
  against `true_tau`). `n_sims < 1` and a configuration `PanelDML` refuses raise before any
  simulation; `empirical_se` uses `ddof=1`; the docstring no longer promises 93-97% coverage.
  Its numbers differ from earlier releases.
- `Nightly Tests` (`.github/workflows/nightly.yml`): no scheduled run fired from 2026-10-20
  to 2026-11-27. Its two crons move off the top of the hour, where GitHub delays and may
  drop scheduled runs (06:17 UTC daily, 08:23 UTC on Sundays), and the commit that changes
  them registers the schedule again. A `tier4` input lets a manual dispatch run the weekly
  tier 4 job, which before ran only on its schedule. (#88)
- Chapters 6 and 8, in both editions, opened with a known-issue note until #100. Chapter 6's
  said that its `PanelDML` demeaned the controls before the learners saw them and was biased
  under confounding nonlinear in controls that differ between units (#84), and that its
  listing and Monte Carlo table reproduced. Chapter 8's gave, for each of its four printed
  outputs, what the chapter printed and what the package returned; none reproduced. #100
  recomputes both chapters and replaces the notes with scope notes (above).
- `RollingWindowDML` fits complete windows of exactly `window_size` consecutive rows. Starts
  advance by `step_size` from row 0, and the reported center is `start + window_size // 2`.
  Before, windows were cut around centers: an odd `window_size` gave windows of
  `window_size - 1` rows, and with an even one the window that ends at the last row was dropped
  when `n - window_size` is a multiple of `step_size`. `window_size` and `step_size` must be
  positive integers, and the lengths of `Y`, `T`, `X` and `time_index` are checked. (#42)
- A classifier passed as a nuisance model supplies its conditional mean through `predict_proba`
  (numeric class values weighted by their probabilities) in `double_ml`, `robinson_estimator`
  and native `DynamicGEstimationDML`. Before, `predict` returned the most likely class. A
  classifier without `predict_proba` raises `ValueError`. `robinson_estimator` fits one `model`
  to both the outcome and the treatment, so a classifier works there only when both are
  categorical.
- The R² helpers return 0.0 only when the outcome is constant up to rounding: the norm of the
  centered outcome is at most `norm(y) * n * eps`. The cutoffs were absolute (`1e-10` and
  `1e-12` on the sum of squares) and returned 0.0 for a varying outcome in small units.
- `PanelDML` reports a treatment that its fixed effects absorb before it fits a nuisance model,
  with the message "no variation after removing ... fixed effects". The same input raised
  before, from the residual check of the inner estimator.
- Docstrings of `double_ml` and `TemporalPLRDML` describe the estimate as the slope of the
  partially linear model. They called it the ATE; with a binary treatment and effects that vary
  with X the slope weights each effect by `Var(T|X)` and can differ from the ATE.
- `dml_ts.sensitivity` describes its curve as what it is: an assumed log-gamma bias function
  applied to a two-sided normal test of a scalar estimate. It is not the Rosenbaum bound for
  matched pairs, and the module's docstrings and API page say so. The class keeps its name,
  `RosenbaumBounds`, and its summary is headed "Illustrative Rosenbaum Bounds Sensitivity
  Analysis"; the example still prints the old name. The result says whether the tested grid
  crossed the significance level and labels its threshold as a threshold or as a lower bound;
  for a grid without a crossing, `interpretation` categorizes the grid's upper end. (#44)
- `InsuranceDMLPipeline` fits nuisance preprocessing within folds and reports intervals from
  held-out scores: the partially linear score for a continuous treatment, the augmented
  inverse-probability score for a binary one. A binary treatment needs a model with
  `predict_proba` and a continuous one a regressor; folds or scored samples without both
  treatment arms raise. The pipeline hands `CausalMonitor` the held-out R² of both nuisance
  fits; for a binary treatment that is the R² of the held-out probabilities, where it was
  classification accuracy. The monitor's default thresholds (0.50 and 0.30) are unchanged and
  the pipeline has no setting for them, so a randomized binary treatment, whose best
  propensity R² is zero, is reported as critical and `evaluate_retrain_need` returns a
  trigger; both case studies of Chapter 10 are reported as critical. The monitor's alerts
  remain as #64 describes them. (#60, #64)
- `create_insurance_dgp` returns every variable in one product-major order, so an outcome, its
  treatment and its controls belong to the same product and month, and
  `InsuranceDGPResult.treatment_history(n_lags)` returns the treatment of the same product at
  the preceding months. Results computed from the generator's earlier output change. Until #100
  Chapter 8 was not regenerated: its `PanelDML` listing printed -0.8553 with a standard error
  of 0.0330 and an interval that covers the true -0.8; on the aligned rows the June estimator
  returned -0.8531 with 0.0175 and an interval that excludes it, and the recovery study of its
  exercise covered the truth in 21% of 100 draws (56% on the earlier rows; the chapter printed
  93.0%). #100 recomputes the chapter with the redesigned estimator (above).
- `OJDataLoader` checks its download against a pinned SHA-256 digest; a cached file that does
  not match is not served, and a failed download says so. `FREDLoader.get_macro_controls`
  computes year-over-year changes at the target frequency: 52 weeks, 12 months, 4 quarters or
  one year back, and for daily data the same calendar date a year earlier. A frequency without
  a fixed number of rows per year (business days, two weeks) raises for that transform. Not
  repaired: in a daily request of a series without weekend rows the filled rows repeat the
  previous row's change, and a weekly series requested daily returns no rows. (#62)
- `DMLModelRegistry` and `ResultStorage` write complete JSON documents atomically under a file
  lock; the registry keeps a deployment history, and a failed archive leaves the prior index and
  payload in place. A store or registry opened with a relative path keeps meaning the same
  directory after the working directory changes, a store that has been moved or renamed still
  loads its results, and published files have the permissions of an ordinary file. `filelock`
  is a declared dependency.
- Chapters 2 and 5 follow the audits, in both editions. Chapter 2 reports what its listings
  print: on the seeded dataset the adjusted OLS regression gives 2.501 and the forest-based DML
  estimate 2.407 for a true effect of 2.5 (the text said that OLS gave 2.134). Chapter 5's
  coverage table is recomputed from 200 simulated series per design: 89.5% at lag zero and
  88.5% with the HAC adjustment on the chapter's process, 60.5% and 89.0% with persistent
  scores (the earlier table reported 78% and 93%, and its draws could not be recovered). Two
  statements of Chapter 2 are corrected: the product condition on the nuisance errors bounds
  the drift of the score and does not replace the consistency of each error, and leave-one-out
  cross-fitting is not covered by the fixed-K argument (the text called it optimal). (#65)
- Two tests compare archived numbers exactly only under the versions that `uv.lock` pins, so
  that the weekly unpinned job (`drift.yml`, which lists every skip) can show a new drift. The
  replay of the mathematical review's tree draws (`refute_f3_trees`) gives other draws under
  scikit-learn 1.9.1 and skips there, naming the installed, locked and archived versions; the
  other ten studies are still replayed. Under the lock it also requires the archive's version,
  so a lock bump fails it until the archive is regenerated. The paired stress study's summary,
  rewritten from its archived draws, differs in its bytes under SciPy 1.18.1 (coverage bounds,
  by at most 4e-13 relative): there its values are compared to 1e-9, and the test skips only
  after every check has passed. (#70)

### Fixed

- The tutorial `docs/sphinx/user_guide/fwl_to_dml.rst` is rewritten. It showed a design without
  confounding bias as proof that linear residualization fails (one unlucky dataset; the mean error
  is zero), printed a score that is not orthogonal and is not the one the code uses, credited
  cross-fitting with removing regularization bias, asked for a treatment R² above 0.1, and had a
  listing that stopped with an error. Every output on the page is now what its listing prints.
- `docs/sphinx/user_guide/time_series_dml.rst` and the index listed recursive dynamic g-estimation as
  future work, although `DynamicGEstimationDML` implements it. The guide now also covers what the
  history has to hold, the price of forward folds, slow controls, and effects some periods later.
- `examples/example_fwl_to_dml.py` averages over datasets in place of one, and
  `examples/example_rolling_window_dml.py` has an effect that moves, beside a rolling regression.
- The README and `CLAUDE.md` named a module `cross_fitting.py` that does not exist.
- Two validation baselines that estimators are compared with (#61, items 1 and 3).
  - `OLSWithControls` counts the intercept in its standard error. It fitted one and left it out of
    the covariance, so its 95% intervals covered in 76% of 300 datasets where the model is
    correct (`DGPGenerator(n=200, p=5)`); they now cover at the nominal rate, and `validate()`
    returns PASS there. The estimates are unchanged.
  - `IPWEstimator` normalizes the weights in each arm (the Hájek form), in the estimate and in its
    bootstrap. Adding 10 to every outcome moved the earlier estimate by -0.579 on average; it now
    leaves it unchanged. Estimates and intervals of this baseline change.
  - A draw in which the treatment does not vary raises `ValueError` in the two OLS baselines. It
    received an infinite interval, which was counted as one that covers the effect.
- `create_time_series_cv("sliding")` returns sliding folds (#119). It returned expanding ones:
  before temporalcv 2.5.0, `TimeSeriesCrossValidator(expanding=False)` never moved the start of the
  training window, which grew in every fold (temporalcv#62). A test checks that the training length
  stays fixed while the start moves. No estimator, default or stored result used the branch.
- **temporalcv 2.5.0 is required** (`temporalcv>=2.5.0,<3`, was `>=2.0.0,<3`), and the lock moves to
  it from 2.2.0. Three other results change with it:
  - The automatic HAC bandwidth is `floor(n^(1/3))` exactly, as Chapter 5 defines it. When the number
    of scored rows was a perfect cube from 64 up (125, 216, ..., 1,000), it was one too small, so the
    default standard errors change at those sizes. Chapter 5's worked fits have 410 and 415 rows.
  - `TimeSeriesCrossValidator` raises `ValueError` where 2.2.0 silently returned a fold with fewer
    training rows than `min_train_size`.
  - `cv_strategy="purged_cv"` fits with large gaps that 2.2.0 refused. With 100 rows, 5 folds and a
    gap of 20 it raised `ValueError`; now 60 rows are scored. The folds it gave before are unchanged.
- Chapter 5 (both editions) no longer says that `TimeSeriesCrossValidator` handles all three
  strategies, which was false before temporalcv 2.5.0 (the package's purged walk is
  `PurgedWalkForward`), nor that the estimators select among the three with `cv_strategy` (none of
  them offers the sliding window).
- Seven manuscript errata, in both editions where a chapter has a web edition (#65). Each
  corrected number is the output of the listing beside it, or of a script in
  `docs/audits/2026-11-28_errata_65/`.
  - Appendix A's reference `DoubleML` used a score that is not Neyman-orthogonal in the
    propensity: a pooled regression of the outcome inside an inverse-propensity weight. With
    the true pooled regression, its conditional expectation given the controls and the fitted
    propensity `e` is the effect times `e0 (1 - e0) / (e (1 - e))`, for `e` inside the
    listing's clip of [0.01, 0.99]: 1.09 for a constant effect of 1 and a propensity of 0.7
    that is read as 0.74, where the AIPW score, with the true regression of each arm, stays
    at 1. Both listings now compute the cross-fitted AIPW score, with one outcome regression in
    each treatment arm, and the appendix says that the clipped score is orthogonal where the
    true propensity lies inside the clip. The Python listing reads the outcome and the
    treatment as one-dimensional arrays and fits a copy of the propensity model in each fold;
    both listings refuse a training fold that lacks a treatment arm (the Julia one returned
    NaN). The Julia listing did not run before (its `fit!` hid MLJ's, and it called a function
    MLJ does not have); it is rewritten to MLJ's interface, with its result type defined in
    the same listing, and the PythonCall example calls it with the arguments it takes. Each
    listing was run as printed, with nothing defined before it (the Julia one under Julia 1.11
    with MLJ 0.22); the audit scripts read the listings out of the appendix, run them, and
    exit non-zero when one does not give the values written into the scripts.
  - Chapter 1's variance-reduction theorem said that the residualized treatment keeps its
    variance if and only if the treatment and the controls are uncorrelated, and proved it for
    the residual from the conditional mean, for which that is false (with `X` standard normal
    and `T = X²` the two are uncorrelated and the residual is zero). It is restated and proved
    for the least-squares residual with an intercept, where it holds. A remark gives the
    condition for the conditional-mean residual (mean independence), and Exercise 1.5, which
    said "if and only if independent", says the same. The passages that rest on it are brought
    into line: the FWL theorem names least-squares residuals and states that the treatment
    must not lie in the span of the intercept and the controls; the Hilbert-space subsection
    says that the two projections of the treatment coincide when `E[T | X]` is linear, where
    in general the subspaces differ; the first-stage R² and its example are read as the share
    of the linear fit, which alone does not show weak confounding; and the chapter's recap
    defines the FWL procedure by least-squares residuals.
  - Chapter 1's propensity listing printed results that its code does not give. The naive
    difference in means is 3.565 (the text said 0.234) and the IPW estimate is 2.828 (the text
    said 2.987), for a true effect of 3; the overlap, correlation, weight and
    effective-sample-size lines change too, and Exercise 1.8 quotes the new sizes. Over 500
    fresh samples of this design the IPW estimate averages 2.996 (Monte Carlo standard error
    0.011, standard deviation 0.252), so most of the listing's error of -0.172 is sampling
    error. The overlap bounds 0.04 and 0.96 are said to be those of the sample, and Exercise
    1.8 calls `sqrt(241/175)` what it is: Kish's factor for the standard error of a weighted
    mean with fixed weights, which is not the inflation of the listing's IPW estimate.
    `checks.py` reads the numbers it checks out of both editions and exits non-zero on a
    difference.
  - Chapter 3's Experiment 3.3 did not run (`DGPGenerator` was not imported, and the result
    was read as a dictionary). It runs now, with one seed per dataset, and reports coverage.
    Its table is its output: with the default forest the standard deviation of the estimates
    falls from 0.1799 at two folds to 0.1562 at ten, and the 95% interval covers in 77 to 82
    of 100 datasets at every fold count (the table said 93.2% to 95.2%, with standard
    deviations near 0.10). What falls with the number of folds is mostly the spread of the
    forest's bias across designs; the mean standard error and the spread with ridge barely
    move. The cause of the shortfall is a bias of the forest whose sign and size depend on
    each dataset's coefficients: with the coefficients of one seed held fixed it averages 0.22
    below the true effect, with those of another 0.29 above (seeds chosen as extremes), and in
    20 designs taken in seed order the two errors of a design correlate at 0.67 at five folds.
    The 100 datasets do not resolve the differences between fold counts, in bias or in
    coverage. With `model="ridge"` the same datasets give 93 to 95 of 100. The interpretation
    and the recommendation are rewritten to what the output supports.
  - Chapter 10: the listing that called `load_insurance_data()` was already replaced on
    `main`. Two printed definitions still differed from the package and are now abridged from
    it: `RetrainScheduler.evaluate_monitoring_results` (printed as `evaluate_retrain_need`,
    with a `min_samples` field and a helper that do not exist) and the values of
    `TriggerType`. The text now says how a monitoring result maps to a trigger by default and
    what stands around that mapping (cooldown, minimum sample, scheduled retrain), and how the
    monitoring rules it prints in a short form relate to the methods of `CausalMonitor`. The
    scheduler listing is marked as an excerpt, names what it leaves out, and prints the
    WARNING condition (`trigger_on_warning`). The text says that the minimum sample applies
    only when `n_samples` is passed (as `evaluate_and_monitor` does); that
    `check_treatment_shift` compares the sample means, a difference of proportions for a
    treatment coded 0 and 1; what the 20% baseline clause of `check_nuisance_degradation`
    does; and that two methods raise on an input that is NaN or infinite, where the printed
    rules do not check for one. The printed effect-stability rule now treats a current effect
    of exactly 1e-10 as the package does, and the printed treatment-shift rule tests both
    samples for two values, as the package does. The audit script reads the names, thresholds
    and sentences out of the chapter, runs three of the printed rules beside the package, and
    exits non-zero on a difference.
  - Chapter 3 said "the table's bias of -0.04", to which the bias at ten folds (-0.0454) does
    not round; the sentence now says that the table's biases are averages over such designs.
    `chapter_03_numbers.py` checks what Chapter 3 says about Experiment 3.3, in both
    editions: 78 numbers (two of them, in the roadmap, in the tex edition only) and 8 words
    against the two runs (the forest's depth against `checks.txt`, two shares of the data
    against 100(1 - 1/K)), and 12 comparisons the text states, 11 of them computed from the
    runs. It exits non-zero on a difference.
  - Appendix A's PythonCall listing failed when run from Python: a pandas DataFrame reaches
    Julia as an iterable and not as a table, and MLJ refuses it. The listing now builds a
    Julia DataFrame from the column names and the columns, which keeps the names, as text,
    and the element types of numeric columns. `appendix_a_juliacall.py` runs it from Python through
    juliacall 0.9.30 on three controls (one named `copycols`, one labelled by the integer 0),
    compares its result with the same fit made inside Julia, and exits non-zero when a check
    fails.
- `FREDLoader.get_macro_controls` returned no rows for its default monthly call under pandas 3.
  Quarterly `GDPC1` was resampled to months first, which leaves two months of three empty, and
  the percentage change of a month against an empty month is missing: pandas 3 does not
  forward-fill before it compares (pandas 2.1 deprecated that filling; in pandas 3 `fill_method`
  accepts only `None`). A series whose own frequency is lower than the one asked for is now
  transformed at its own frequency, and each value is then carried over the periods it
  describes: a quarter's growth appears in each of its three months, the last quarter included.
  The same repairs a weekly series with a year-over-year transform in a daily frame (the frame
  was empty) and a monthly series in a weekly frame. Two more years are fetched before
  `start_date`, so that the first rows asked for have a value to carry and a value to be
  compared with: on stored FRED observations the call for 2020 and 2021 returns 24 monthly rows
  where it returned none. `missing_pct` is now the share of the frame's rows in the range that
  have no value before filling; a carried quarterly value is not missing. A frame without one
  complete row raises a `ValueError` that names the series without a value in the range, where
  it returned an empty frame.

  The output changes under pandas 2 as well. The GDP column held a quarter's growth in the
  quarter's first month and a padded zero in the other two; it now holds the growth in all
  three. `pct_change` no longer pads a missing value on any pandas version, so a missing
  observation and the one compared with it are missing, where pandas 2 reported a change of zero
  and then a change against the padded value. The numbers of four checked calls are identical
  under pandas 2.2.3 and 3.0.3.

  From the review of the repair by Codex, Gemini and a fresh Claude agent: a period without a
  row is put on the series' own grid as missing before the transform, where the next observation
  was compared across the hole and the result called one period's change; a series read from the
  cache (which has no frequency label) is told from its dates with the missing values in place,
  where one missing quarter sent it down the old path; a series whose frequency cannot be told
  is converted first with a warning; a series without an observation in the range is named in
  the `ValueError`, where the carry raised `IndexError`; a frequency alias is read whole, where
  its first letter made `BQE` a daily frequency and `min` a monthly one.

  Chapter 7's listing printed rows this call never returned (2.31 and 2.14 for the GDP column of
  January and February 2015, and a missing share of 66.7 beside one of 0.0); both editions now
  print the output of 2026-11-28, and the remark below it no longer promises 66.7%. Not
  repaired: a daily frame of a series without weekend rows still repeats Friday's year-over-year
  change on some Mondays; an unknown `series_set` still means `"basic"` without a word; a weekly
  series dated at the end of its week stands up to six days late in a daily frame, and a
  quarter's figure stands in months before its publication (#104). (#62)
- `CausalMonitor`'s alerts use the standard errors they are given (#64). With both standard
  errors, the effect-stability level follows the change in standard errors,
  `z = (current - baseline) / sqrt(current_se**2 + baseline_se**2)`: a warning from 1.96, critical
  from 3.0 (`effect_z_warning`, `effect_z_critical`), with the relative change reported beside it.
  An effect moving from 0.05 to 0.08 with standard errors of 0.20 was critical (a 60% change of
  0.11 standard errors) and is ok; one moving from 10.0 to 8.5 with standard errors of 0.01 was
  ok (15%) and is critical (−106 standard errors). Without both standard errors the relative
  rule applies as before, and the message names the one that is missing. The two standard
  errors are combined with `np.hypot`, so values such as 1e-170 or 1e200 neither underflow to a
  refusal nor overflow. A standard error that is given and is negative or not finite, or two of
  zero, raises `ValueError`, and so does a NaN or infinite effect: a NaN effect, or an infinite
  baseline, was reported as stable (an infinite current effect was critical). A NaN or infinite
  R² (current, or a baseline that is given) raises `ValueError` as well; a NaN outcome R² was
  reported as a good fit. A low treatment-model R² is a warning and never critical: a
  randomized treatment has an R² near zero. The outcome model's thresholds are unchanged, and
  the check's `value` is still the smaller of the two R² values. Consequence for
  `RetrainScheduler`, which by default retrains on critical results only: a low treatment R² no
  longer triggers a retrain unless the outcome R² is below 0.30 (on `main`, the smaller of the
  two below 0.30 did; effect stability is not among its default triggers). Consequence for
  `InsuranceDMLPipeline.fit` with a baseline: a NaN baseline effect or a negative baseline
  standard error now raises `ValueError` after cross-fitting, where it was reported as stable.
  Chapter 10's listings of the two checks, in both editions, show the new rules.
- The DML bias validator and six baselines now test mean error across independent
  Monte Carlo draws. Bootstrap resamples supply the bias interval. Validation
  intervals and the DML coverage null use the configured confidence level.
  [Effect on archived validation verdicts](docs/audits/2026-11-19_time_series_dml/08-bias-test-correction.md)
- The six validation baselines (`NaiveOLS`, `OLSWithControls`, `IPWEstimator`, `AugmentedIPW`,
  `RandomForestEstimator`, `XGBoostEstimator`) judge interval coverage with the exact binomial
  test the DML validator uses, and their status is the worse of the bias and coverage verdicts.
  They classified the bias p-value alone, so `OLSWithControls.validate()` returned PASS with 76%
  of its 95% intervals covering the truth, and `NaiveOLS` with 34%. Their bias verdict follows
  the DML validator's rule as well: FAIL needs a bias above 0.15 (with no test), or of at least
  0.1 with a rejection at the 1% level; any other rejection at the 5% level is a WARNING.
  `OLSWithControls` now fails wherever it is run, because its standard error leaves out the
  fitted intercept (#61, not repaired here). The forest and XGBoost baselines report bias, MSE
  and coverage for the simulations that had both treatment arms, and warn when they leave one
  out. A simulation without noise, whose errors are at the rounding level of the true effect,
  is refused instead of judged. (#41)
- The 401(k) comparison uses the fivefold Table 2B eligibility benchmarks and
  reports uncertainty for the mean fitted effect. Its status records whether a
  descriptive gap meets the caller's tolerance. Direct participation fits have
  no Table 3 comparator, and the comparison p-value is unavailable.
  [Published and refitted results](docs/audits/2026-11-19_time_series_dml/07-401k-replication.md)
- `BootstrapDiagnostics` and `LassoDiagnostic` cut their cross-fitting folds on the original
  observations and map them onto each bootstrap draw, so the copies of one observation stay on
  one side of every split. Folds cut after the draw scored a nuisance model on rows it was
  trained on.
- `TimeSeriesDGPGenerator` draws its first treatment lags from the joint stationary
  distribution of the treatment and the confounder signal, and warns when the error
  innovation variance is floored. `EnhancedDGPGenerator` applies `omitted_var_strength` and
  `polynomial_degree` as documented and draws measurement noise last, so runs that differ only
  in `measurement_error_std` share their latent draws. `omitted_var_strength` was ignored
  before and defaults to 0, so `p_omitted > 0` without it now gives covariates that confound
  nothing; the generator warns in that case.
- The "no treatment variation" check is relative to the size of the treatment. `fwl_estimate`,
  `robinson_estimator`, `double_ml`, `TemporalPLRDML` and panel-mode `DynamicGEstimationDML`
  raise when the norm of the treatment residuals is at most the larger of two bounds:
  `1e-6 * norm(T - mean(T))` (the controls explain all but `1e-12` of the treatment's variance)
  and `sqrt(eps) * norm(T)` (the residuals are below `1.5e-8` of the treatment's level, as for a
  constant treatment). The absolute cutoff `sum(T̃²) < 1e-10` refused healthy data in small
  units and accepted an exact fit in large ones. The error message reports the residual norm and
  the bound. A treatment whose variation is below `1.5e-8` of its level is refused; subtract a
  constant from it first. The weak-overlap warning of `TemporalPLRDML` compares `mean(T̃²)` with
  `1e-6 * var(T)` for the same reason. (#42)
- `fwl_estimate(method="ols")` takes its degrees of freedom from the rank of the controls, so a
  redundant control column no longer changes the standard error. (#42)
- Series-mode `DynamicGEstimationDML` residualizes the treatments with `model_t`. It used
  `model_y` for both the outcome and the treatments and ignored `model_t`. The outcome and the
  treatments are now fitted separately, so series-mode estimates change with the default
  learners too; with ridge for both they are unchanged. (#42)
- Panel-mode `DynamicGEstimationDML` draws one set of folds per fit and uses it for the outcome
  and treatment residuals at every stage. With `random_state=None` each residualization was
  shuffled separately.
- `TemporalPLRDML.fit` and `effect_interval` raise on `alpha` outside (0, 1), and
  `effect_interval` returns ordered bounds when `T1 < T0`.
- `fwl_estimate`, `double_ml`, `robinson_estimator`, `TemporalPLRDML` and `RollingWindowDML`
  raise `ValueError` when the outcome or the treatment is not one-dimensional. An array of shape
  `(n, 1)`, as from `df[["t"]].to_numpy()`, broadcast against `(n,)` residuals to an `(n, n)`
  product, and the result was wrong with no error: for a true slope of 2, `fwl_estimate` returned
  a slope of order 1e-16 and `double_ml` returned 0.0005, `robinson_estimator` returned -0.002
  with a standard error of 0.004, and `RollingWindowDML` returned no window. The input is
  refused, not flattened; pass `np.asarray(T).ravel()`. `fwl_estimate` with both arguments as
  columns returned the right slope and is refused as well. (#72)
- Series-mode `DynamicGEstimationDML` refuses lag effects that are not identified on the scored
  rows, before it solves for them: a lag that is constant there; a lag whose residuals are
  within the bound the other estimators use; lags, or lag residuals, that are linearly
  dependent; and a fit with no more scored rows than lags. Before, a treatment that the
  controls reproduce exactly gave a lag-0 effect of order 1e13 to 1e15 under the linear
  learner, a constant treatment ended in `LinAlgError: Singular matrix`, and an on/off
  treatment (lag 1 is a constant minus lag 0) returned two lag effects, significant at the 5%
  level under gradient boosting. As in the other estimators, a treatment whose variation is
  below `1.5e-8` of its level is refused; subtract the level first. Not covered: a learner
  that only approximates a treatment the controls determine leaves residuals far above the
  bound, so for `T = 0.5 * x0` the ridge learner, the default random forest and gradient
  boosting still return an estimate. (#42)
- `double_ml`, `robinson_estimator` and `fwl_estimate` read the outcome and the treatment by
  value and pair rows by position. `double_ml` indexed a pandas `Series` by label where it
  indexed the controls by position: a shuffled or sorted frame gave a wrong slope with no error
  (1.82 where the arrays give 2.03), and a filtered one raised `KeyError`. `fwl_estimate` and
  `robinson_estimator` multiplied two residual `Series`, which pandas aligns by label: an
  outcome and a treatment with different labels gave -0.15 for a slope of 2. `Y` and `T` are
  now read as float arrays at entry, so lists and tuples are accepted and the residuals on the
  result are arrays. A value that is not a real number is refused with the argument's name: a
  datetime or timedelta (as floats it would be integer ticks in its storage unit), a complex
  value, text, and a masked array with masked entries. An object column is judged by its
  elements, because `np.asarray(values, dtype=float)` casts a timezone-aware pandas column,
  and object arrays of `np.timedelta64` or `np.complex128` scalars, to floats without an
  error. Two pandas inputs whose indexes differ in value or in order are refused, and so are
  two whose levels are named differently: read by position, the same units in another order
  would be paired wrongly. The comparison cannot see an index
  that was reset after its rows were reordered, rows permuted among repeated labels, or a
  level that only one input names. It also refuses calls that were paired correctly before:
  the same rows under other labels (controls rebuilt from an array beside an outcome with a
  date index; the same instants in another time zone; the same values under another index
  name). Pass `.to_numpy()` when the rows are already in the same order. The next entry carries
  these rules to the other estimators and says what happens to the controls. (#75)
- One input contract for the estimators. `fwl_estimate`, `fwl_vs_ols_comparison`,
  `robinson_estimator`, `double_ml`, `TemporalPLRDML`, `RollingWindowDML` and
  `DynamicGEstimationDML` read their inputs through one function, and `fwl_residualize`,
  which takes no treatment, through the readers that function is built from. Not covered:
  `PanelDML`, which kept its own reading until its redesign (#100 puts it behind the same
  boundary), and the EconML cross-check
  `fit_econml_reference`, which still converts and flattens its arguments itself. (#77)
  - The outcome and the treatment are read by value as floats, and what a conversion would
    misread is refused by the argument's name, as in the entry above. `TemporalPLRDML` and
    `RollingWindowDML` converted everything: a treatment stored as a timedelta in seconds gave
    0.0021 for a slope of 2.09, numeric text was parsed, a complex value lost its imaginary
    part and a masked entry was read under its mask.
  - An outcome or a treatment that is not one-dimensional is refused. `DynamicGEstimationDML`
    flattened whatever it was given: outcome and treatment as `(periods, units)` matrices gave
    [-0.032, -0.306, 1.958] where the stacked rows give [0.060, -0.021, 2.075]. A matrix in
    the right order is refused as well; pass the stacked rows. The refusal of a matrix does
    not recommend flattening it, which is that misreading.
  - Rows are paired by position, and two pandas inputs with different indexes are refused by
    every one of these estimators. For a treatment that carried the outcome's labels in
    another order, `TemporalPLRDML` returned -0.18 where the arrays give 2.09, and
    `RollingWindowDML` window slopes of 0.41, -0.32 and -0.18 where they give 1.93, 2.04 and
    2.20. The refusal also covers inputs that these estimators paired correctly before: the
    same rows under other labels. Pass `.to_numpy()` when the rows are already in the same
    order. A labelled `time_index` takes part in the comparison; its values are still not
    used.
  - Controls. `robinson_estimator` and `double_ml` hand a two-dimensional `X` to the nuisance
    model as it was given and select fold rows by position: a DataFrame keeps its column names
    and dtypes (in `double_ml` a DataFrame raised an error before a model saw it), and a
    sparse matrix in any format stays sparse. A masked array with masked entries is refused
    there too, because a learner would read under the mask. The other estimators compute on
    the controls and convert them to floats under the refusals that hold for the outcome; they
    refuse a sparse matrix by name.
  - Controls and the package's own learners. When `robinson_estimator` or `double_ml` fits a
    nuisance with one of the package's learners (`model` is a string or left at its default,
    and in `double_ml` `outcome_model` and `treatment_model` are not both given), controls
    that are not numbers are refused by name: a datetime, a timedelta, a complex value, text,
    and more than two dimensions. Nobody has said how such a column is to be encoded, and the
    learners disagreed about it. The forest and gradient boosting read controls that were all
    datetime or timedelta as integer ticks in their storage unit, where ridge and lasso
    raised; text that spells numbers was parsed, in an object column by all four. Three kinds
    of call returned a number before and are refused now: numeric text, which was parsed to
    the arrays' result; all-datetime or all-timedelta controls under the two tree learners;
    and an object array with a column of `np.timedelta64` or `np.datetime64` values beside
    numeric ones, for which all four learners returned an estimate (under ridge, for a
    timedelta column, the one its integer ticks give). Where the learner raised its own error
    (a `TypeError` for a datetime column of a DataFrame beside numeric ones, "could not
    convert string to float" for a text column), the error is now a `ValueError` that names
    `X`. The controls are only checked, never converted: numeric
    controls reach the learner as they were given (`float32` stays `float32`, a sparse matrix
    stays sparse) and the estimates are bit-identical. A learner the caller supplies is not
    checked and receives the controls whatever they hold; to pass such columns to `double_ml`,
    supply the learner for both nuisances. The cost: an array is read once, into a copy that is
    thrown away (under a tenth of the time of a ridge fit on the same array, at 100,000 and at
    1,000,000 rows of 20 columns); an object array, or a frame with a column that is not
    stored as numbers, is read element by element; a sparse matrix, and a DataFrame whose
    columns are all stored as numbers, are judged by their dtypes.
  - `fwl_residualize` returns arrays and refuses an outcome that is not one-dimensional. It
    returned a labelled `Series` for a `Series`, so residualizing by hand and then regressing
    multiplied residuals by label: -0.15 for a slope of 2.03.
  - `DynamicGEstimationDML` reads `W` like the controls and includes a labelled `groups` in
    the index comparison. `groups` must hold one identifier per row and is refused when it
    has masked entries; identifiers are compared as given. A length mismatch is reported in
    the words of the other estimators ("T length (10) must match Y length (9)").
  - Also refused now, where these estimators returned the arrays' result before: numeric
    text; a complex array whose imaginary part is zero; an object array whose elements are
    not real numbers (objects that only define `__float__`); and labels that mean the same
    without being equal (the same instants in another time zone, dates beside date strings).
  - A structured (record) array is not read as numbers, also when it has a single numeric
    field. As the outcome, the treatment, the controls or `W` of `TemporalPLRDML`,
    `RollingWindowDML` and `DynamicGEstimationDML`, a one-field record was read as its field
    before and gave the arrays' result; it is now refused by the argument's name. Select the
    field first (`values["name"]`). The other estimators raised on such an array before, and
    a record with several fields raised in all of them.
- `TemporalPLRDML` raises when the treatment is constant on the rows it scores. The first block
  of a time-series split is trained on and not scored; for a treatment that varies only there,
  the "residual" on the scored rows is the error of the nuisance prediction. Over 400 draws of
  a switch at row 60 of 400, with ridge learners and `n_lags=0`, the fit returned estimates
  centered on the true slope with a standard error about 30% too small (95% intervals covered
  it in 84.5% of draws); with the default `n_lags=1` the estimates had a mean of 2.2 and a
  standard deviation of 3.0, and 52.8% of the intervals covered. The check refuses numerical
  constancy and nothing more: a treatment that varies on a few scored rows is still fitted, and
  its interval can be far too short (one treated scored row: 7.5%; #81). `RollingWindowDML`
  reports a window whose treatment varies only in the window's own first block as skipped,
  with this reason, where it returned an estimate; when every window is skipped the fit
  returns an empty result with that warning. Until its redesign (#100), `PanelDML`
  handed unit-major rows to the same split, so its unscored block was the first units. With
  unit effects, a balanced panel whose treatment outside those units was one constant, zero or
  a dose shared by all of them, was refused by this check; with zero it had returned 17.2 with
  a standard error of 5.7 for a slope of 2. Still fitted, on rounding residue of the demeaning,
  were a panel in which each scored unit has a constant dose of its own and an unbalanced panel
  with a shared non-zero dose (129 of 200 doses tried); and, under time or two-way effects, the
  zero-outside panel as well (4.50 and 4.43, with standard errors of 1.58 and 1.56). The
  redesigned estimator holds out whole units and refuses an absorbed treatment itself
  (above). (#76)

## [1.1.4] - 2026-06-14

### Added

- **Global doctest gate.** A dedicated `doctest` CI job runs `pytest --doctest-modules dml_ts/`
  (`.[dev,full]`, `MPLBACKEND=Agg`); every docstring example across the package is now runnable
  (50 executed, 19 `# doctest: +SKIP` for network / real-401(k) / multi-thousand-bootstrap
  examples). Folded in the previously-missing `Examples` for the public result/estimator classes
  (`FWLResult`, `RobinsonResult`, `DMLResult`, `TemporalPLRDMLResult`, `RollingWindowDML`,
  `PanelDML`, `DynamicGEstimationDML`/`Result`). (#36)
- **Sphinx API coverage** for the 12 previously-undocumented `dml_ts.validation` modules
  (OLS/IPW/ML baselines, baseline comparison, bootstrap config/diagnostics, enhanced DGP,
  empirical replication, lasso diagnostic, validation result, storage, plotting) — the API
  reference now documents 18/18 validation modules. (#35)
- **Runnable examples** `example_rolling_window_dml.py` and `example_panel_dml.py`; the
  `examples/` gate now covers 8/8 scripts.

### Changed

- `DynamicGEstimationDML` accessors (`effect_by_period`, `cumulative_effect`) now raise
  `ValueError` (was `RuntimeError`) when called before `fit()`, matching the `TemporalPLRDML`
  not-fitted convention.

### Fixed

- Doc-vs-code mismatches surfaced by the new doctest gate (docstring-only): `lasso_diagnostic`
  advertised an unsupported `alpha` hyperparameter (the code raises `ValueError`) → docs reduced
  to `(cv_folds, max_iter)`; the `insurance_dgp` example unpacked the `InsuranceDGPResult`
  dataclass as a tuple; the `causal_monitor` example used stale kwarg names. (#36)

Behavior-neutral except the `RuntimeError`->`ValueError` accessor change; no public estimation
result changes. No PyPI publication (pre-PyPI per CONTRIBUTING).

## [1.1.3] - 2026-06-13

### Changed

- Bumped the locked `temporalcv` to **2.2.0** (the `>=2.0.0,<3` pin already admitted it).
  Relative to the last released lock (2.0.1), 2.2.0 hardens the purged-splitter family to
  raise on under-provisioned configs (temporalcv #35/#36), makes `validators.psd`
  scale-aware (temporalcv #33), adds a lossless serialization shape and a
  `BaseCrossValidator` base for the purged splitters (temporalcv #21/#25), and — in 2.2.0
  itself — fixes a `CombinatorialPurgedCV` embargo-leakage bug by making the embargo
  one-sided per contiguous test run (temporalcv #38), deprecates `PurgedKFold(shuffle=True)`
  (temporalcv #39), and tightens `estimate_purge_gap`/`compute_label_overlap` validation
  (temporalcv #40). The temporalcv #38 embargo change is **golden-neutral for dml_ts**,
  which uses `embargo_pct=0` on the forward-only `PurgedWalkForward` everywhere: goldens
  stay 71/71 byte-identical and the full tier1+2 suite (666 tests) passes against 2.2.0.
  The `DynamicGEstimation` covariance symmetrize is retained as defense-in-depth. No
  public-behavior change here.

## [1.1.2] - 2026-06-12

### Fixed

- **`bias_validation` 'holm' now performs real Holm step-down** (#14): the
  branch labeled 'holm' applied plain Bonferroni thresholds (the sorted
  p-values were never used). Per-hypothesis rejections now delegate to
  `statsmodels.stats.multitest.multipletests` for both 'bonferroni' and
  'holm'. Truth-in-labeling fix with no observable status change: with k=2
  tests and the any-rejection status rule, Holm's first step IS the
  Bonferroni threshold, so the tri-state status coincides under both
  methods — pinned by tests, alongside the distinguishing per-hypothesis
  case the old code got wrong (`p=[0.02, 0.04]`, α=0.05: Holm rejects
  both, Bonferroni one). Degenerate inputs (NaN, empty) now raise instead
  of inheriting statsmodels' divergent silent NaN handling.

### Changed

- **temporalcv 2.0.1** (lock refresh within the `>=2.0.0,<3` pin):
  `PurgedWalkForward` now raises on under-provisioned configs instead of
  silently dropping folds (temporalcv#32) — the failure mode dml_ts's
  cross-fit shortfall warning was working around. The warning stays as
  splitter-agnostic defense-in-depth; its comment no longer cites #32.
  Golden parity 71/71 byte-identical across the bump.

## [1.1.1] - 2026-06-12

### Changed

- **`temporalcv` now resolves from PyPI** (`temporalcv>=2.0.0,<3`) instead of
  the git tag pin. temporalcv 2.0.0 reached PyPI on 2026-06-12 after repairing
  the trusted-publisher config, which had been severed by that repo's
  mirror→canonical migration (the v1.0.1 and v2.0.0 publish runs both failed
  with `invalid-publisher`; PyPI was serving a stale 1.0.0). Before the flip,
  the PyPI wheel was proven behaviorally identical to the git tag: 71/71
  golden-parity tests and the full tier1 suite (339 tests) pass against a
  PyPI-only install. Installing no longer requires git access, and removing
  the direct-URL dependency unblocks a future dml_ts PyPI upload.
  `test_temporalcv_pin_resolves` now asserts the declared range rather than
  an exact version — exact behavioral agreement remains the golden suite's
  job.

## [1.1.0] - 2026-06-11

dml_ts is now a thin causal consumer of
[temporalcv](https://github.com/brandon-behring/temporalcv) v2.0.0: the
generic time-series infrastructure (CV splitters, HAC, stationarity
diagnostics) is consumed from the pinned upstream, each retirement gated on
golden snapshots captured after the 1.0.0 inference fixes. Net effect:
~4,000 lines retired, one temporal-leakage bug fixed (`purged_cv`), every
silent numeric fallback replaced with a raise or a warning, and the
manuscript corrected wherever it taught something the code never did.

### Removed

- **`dml_ts/dml/cross_fitting.py` retired onto temporalcv v2.0.0** (Track B):
  `TimeSeriesCrossValidator` and `BlockedTimeSeriesCV` import from temporalcv
  under the same names (they were ported there verbatim with bit-exact golden
  parity); `CVFold`/`get_fold_info()` are gone (temporalcv exposes
  `SplitInfo`/`get_split_info()`). `create_time_series_cv` survives as a thin
  factory (`dml_ts/dml/cv_factory.py`) returning temporalcv objects.
- **`PurgedGroupTimeSeriesCV` removed — it was leaky.** The retired splitter
  was a bidirectional purged K-fold: it trained on observations AFTER each
  test fold, i.e. nuisances saw the future. `TemporalPLRDML
  (cv_strategy="purged_cv")` and the factory's `"purged"` strategy now use
  the forward-only `temporalcv.PurgedWalkForward` (`gap` maps directly to the
  absolute `purge_gap`). **Previous `purged_cv` results were produced with
  temporal leakage**; the purged golden-snapshot keys were regenerated with
  provenance, and a no-lookahead invariant now gates every pinned splitter.
  `gap` maps EXACTLY to `purge_gap` (`embargo_pct=0.0` is set explicitly).
  Known inherited limitation: PurgedWalkForward silently skips
  under-provisioned folds (temporalcv#32) — the estimator now WARNS when the
  CV yields fewer folds than requested.

- **`dml_ts/validation/stationarity.py` retired onto temporalcv v2.0.0**
  (Track B): `StationarityDiagnostic`, `StationarityResult`, and
  `ComprehensiveStationarityResult` are gone from `dml_ts.validation` — use
  `from temporalcv import adf_test, kpss_test, pp_test, check_stationarity`
  (results: `StationarityTestResult` / `JointStationarityResult`). The module
  had no internal consumers; its capability is tested upstream.
- **`dml_ts/dml/hac.py` retired onto temporalcv v2.0.0** (Track B):
  `HACEstimator`, `newey_west_se`, and `newey_west_covariance` are gone from
  `dml_ts.dml` — use `from temporalcv import newey_west_se,
  newey_west_covariance, optimal_bandwidth`. Golden-parity gated: every
  estimator snapshot byte-identical (the temporalcv port was proven bit-exact
  against this module at its capture time).

### Added

- `dml_ts/dml/inference.py`: the causal-layer `hac_inference` survivor, now
  raising on non-positive/non-finite `se_hac` (previously reported t=inf,
  p=0.0 — "infinitely significant" from degenerate input).

### Changed

- **Numeric hard-fails at the arithmetic boundary (B3, closes #11).** Every
  result object's `_validate()` hook (the B1 seam) now rejects degenerate
  numerics at construction via temporalcv validators: non-finite theta,
  non-positive/non-finite SEs, inverted CIs, p-values outside [0,1],
  non-PSD covariance. The four inventoried silent-fallback sites are gone:
  TemporalPLRDML and PanelDML no longer fabricate t=0/p=1.0 from degenerate
  SEs (they raise); DynamicGEstimationDML no longer clips negative variances
  to zero nor launders NaN through `max(0, .)` in the cumulative SE (it
  raises); the demo pipeline now REFUSES to run with `use_hac=True` when HAC
  components are unavailable instead of silently reporting naive iid SEs,
  and refuses the silent shuffled-KFold downgrade when `time_column` is set
  without temporal CV available.
- **RollingWindowDML no longer silently skips windows (closes #10):** a
  failed or undersized window previously vanished AND shifted every later
  estimate onto the wrong time center (the center list was truncated, not
  filtered). Skips now warn with per-window reasons, and centers are kept
  aligned with the successful fits. DynamicG's covariance is symmetrized
  before validation (float roundoff at large scales is not asymmetry).

- `TemporalPLRDML` validates `hac_bandwidth` at construction (None or
  non-negative int, parameter-named error) and raises with context on
  non-finite influence scores. `hac_bandwidth=0` now means zero lags
  (heteroskedasticity-only SEs) instead of silently selecting automatic
  bandwidth (a falsy-check quirk). Invalid bandwidths that the retired module
  silently clamped/truncated (negative, fractional) now raise.
- The demo pipeline (`dml_ts/production`) maps `hac_bandwidth=None` to
  Andrews selection explicitly (the retired module did so via an else-branch
  accident); temporalcv's Andrews uses the literature alpha(1) constant for
  Bartlett, so SEs on this demo path shift slightly. The pipeline now WARNS
  loudly when HAC components are unavailable instead of silently degrading
  to naive iid SEs.
- Chapter 5's HAC listing teaches the temporalcv function API and the
  `HACResult` long-run-variance/variance/se split; the example output block
  is regenerated from a seeded, reproducible run (the previous block was not
  producible by any shipped code); the bandwidth definition now matches the
  implemented floor(n^(1/3)) rule.

## [1.0.0] - 2026-06-10

First stable release of the causal-layer API: the headline estimators
`double_ml`, `TemporalPLRDML`, `RollingWindowDML`, `PanelDML`, and
`DynamicGEstimationDML`.

### Fixed

- **TemporalPLRDML HAC standard errors were understated by a factor of sqrt(n)**
  ([#7](https://github.com/brandon-behring/double_ml_time_series/issues/7), PR #8):
  `HACEstimator.get_variance()` already returns the variance of the mean (long-run
  variance / n); the estimator divided by n again before the square root. t-stats,
  p-values, and confidence intervals were wrong by the same factor (empirical CI
  coverage ~0.10 at nominal 0.95). `RollingWindowDML` inherited the bug via its
  per-window fits. The vacuous coverage assertion that masked it
  (`assert coverage_rate >= 0.0`) was replaced with a real >= 0.80 gate plus an
  rtol-1e-12 SE consistency pin against the hac module.
- **PanelDML cluster-robust SEs were overstated by ~the effective cluster size**
  ([#9](https://github.com/brandon-behring/double_ml_time_series/issues/9), PR #13):
  cluster-level influence sums were treated as cluster means. Replaced with CR1
  (`G_eff/(G_eff-1) * sum_g S_g^2 / n_eff^2`) with effective-cluster accounting:
  clusters falling entirely inside the CV-dropped prefix no longer count toward G
  (disclosed via RuntimeWarning) and fewer than 2 retained clusters raises instead
  of silently returning se~0 / t=0 / p=1.0.

### Added

- `temporalcv` as a core dependency, pinned to the v2.0.0 release tag via git
  (`temporalcv @ git+https://github.com/brandon-behring/temporalcv@v2.0.0`) until
  both packages debut on PyPI. This is the Track B migration target for the
  generic time-series infrastructure.
- `dml_ts.__version__`, plus a tier1 gate (`test/test_version.py`) pinning version
  agreement across `pyproject.toml`, `docs/sphinx/conf.py`, `CITATION.cff`, and the
  package, and smoke-testing the temporalcv pin.
- Governance files: `CHANGELOG.md`, `CITATION.cff`, `CONTRIBUTING.md`,
  `ASSUMPTIONS.md`, `STYLE.md`.
- `uv.lock` for reproducible development environments (replaces the descriptive
  `requirements.txt`, now removed).

### Changed

- Lint/format tooling migrated black -> ruff (`ruff==0.15.16` pinned exactly in
  the dev extra; CI and pre-commit both run that pin), aligning with the
  temporalcv ecosystem. Includes a mechanical modernization pass (~630 autofixes:
  PEP 604/585 annotations, import sorting, formatting) plus targeted residue
  fixes (exception chaining via `raise ... from e`, a previously masked rollback
  error message in the model registry, silently dropped OJ rows now warned).

## [0.1.0] - 2026-06-01

Baseline as of the `src.*` -> `dml_ts` namespace migration (development began
2025-11; the 0.1.0 version string predates this date). Initial book-companion
baseline: FWL, Robinson, and cross-sectional `double_ml`;
`TemporalPLRDML` with `RollingWindowDML`/`PanelDML` companions;
`DynamicGEstimationDML` (recursive dynamic g-estimation, Lewis-Syrgkanis);
time-series CV helpers; HAC/Newey-West inference; FRED and orange-juice loaders;
synthetic DGPs and validation suite; LaTeX manuscript (`chapters/`) with the Astro
web companion (`web/`); 4-tier test system.
