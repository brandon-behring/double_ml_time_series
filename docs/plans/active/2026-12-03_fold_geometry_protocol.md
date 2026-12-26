# Fold geometry and intervals for a scalar partially linear estimate: its protocol (frozen)

Date: 2026-12-03. Status: **frozen.** No driver, no pilot and no run of this study exists.
Before the freeze, fresh agents checked every prediction of sections 6 and 7 against the
passages of section 3 and against Appendix A, in two rounds; the rule changes they caused are
listed in section 11. The SHA-256 of this file as frozen is recorded in the plan record
`docs/plans/active/2026-12-03_literature_audit.md` (which is in the pull request of branch
`docs/literature-audit`, whose number is not known when this one opens), in a commit that is
pushed before any run of the master seed. A change after that is an amendment, dated, with its
reason, appended to section 11; the results of every run are kept.

## 1. Source and rule

**The question.** For a scalar partially linear estimate on one series, whose learners see the
current controls only: when does the geometry of the folds, or a buffer between training and
scored rows, change the part of the bias that comes from dependence between training rows and
scored rows? And how do seven intervals cover on each geometry? The first part is answered by
rules (section 6). The second is answered by description for the greater part: only P9a to P10b
are rules about intervals, and no rule compares the coverage of two geometries. The study does
not measure the whole effect of a geometry on the bias (section 5.2 says what the twin's
difference removes), and it runs no design in which a lag of the outcome or of the treatment is
among the controls (section 10).

**What is governed.** A study that does not exist yet: `scripts/validate_fold_geometry.py` and
`test/validation/test_fold_geometry.py`, written in a later slice. This file is written first,
so that the predictions are fixed before any estimate can be seen.

- The configuration is fixed here, before the run, and the results are **printed whatever they
  show**. A re-run after the results are seen is an amendment (section 11).
- **Failures.** A *fit* fails if it raises `ValueError` or `LinAlgError`, or returns an estimate
  that is not finite. An *interval* fails if its standard error is not finite or not positive;
  the other intervals of the same row stand. A failure stays in the draws, with the
  exception's type and message where there is one. No draw is dropped, and no seed is replaced.
  Any other exception stops the run and is a defect of the driver; its repair and the re-run
  are an amendment (section 11). Coverage is reported twice: over the successful fits, and over
  all attempted fits with a failure counted as an interval that does not cover. Rule C
  (section 6.1) counts over all 1,000 attempted fits, a failed fit or interval counting as not
  covering. Rule U, and the sharper thresholds of P9c, pass only if the covering intervals plus
  the failed ones number fewer than the threshold, so that a failure cannot help a prediction
  of under-coverage. The means that rules Z, M, S and V read are over the successful fits,
  and those of P10a and P10b over the fits whose two intervals did not fail. A cell is
  **unreadable** for a rule if more than 2% of what the rule reads failed: the fits,
  for a rule on estimates; the fits and that interval together, for a rule on an interval. An
  unreadable cell fails every rule of section 6 that reads it; in section 7 it is reported as
  unreadable and decides nothing.
- **Confirmatory** means: listed in section 6 or 7, with its rule, its kind (section 6.1) and,
  where one was derived, its error rate; an entry without an error rate says so. Everything
  else the study prints is **description**, with an exact binomial 95% interval where it is a
  coverage and a Monte Carlo standard error where it is a mean.
- **No package change.** `TemporalPLRDML` is a scalar estimator that takes one of four learner
  names and not an estimator object (`dml_ts/dml/temporal_plr_dml.py:334`, `:493`;
  `dml_ts/dml/_utils.py:36`, `:39-80`), and it chooses its folds by name among three strategies,
  the default being expanding forward folds (`dml_ts/dml/temporal_plr_dml.py:391-423`). It
  takes neither a list of folds nor a learner of the study's own. The study therefore
  cross-fits in its own code, on `cross_fit_predictions` (`dml_ts/dml/_utils.py:269-309`),
  which accepts any list of `(train, test)` index pairs. It adds no option to `TemporalPLRDML`
  and no estimator to the package, and its results recommend none.
- **No arm is `TemporalPLRDML` as shipped.** Its defaults are the random forest for both
  nuisances and one lag of the treatment among the controls
  (`dml_ts/dml/temporal_plr_dml.py:333-335`, `:225`). No arm of this study has a lagged
  control, and the forest runs in one small study. A result on the arm F5 with the interval
  `default` is about that fold layout and that variance call, with the learners and the
  controls of this study, and not about the estimator's defaults.

**What is frozen and what is not.** Frozen at the freeze are the designs, the arms, the
learners, the intervals, the studies, the cells each rule reads, the rules, their thresholds and
their kinds, the reading of failures, the definition of a failure and its limit, the streams,
the replication counts, the seeds and the predicted values: sections 4 to 7, the Configuration
block, and the script that reproduces the predicted values (section 11). Not frozen, because it
does not exist, is the driver: the code that draws the designs, builds the folds, fits, and
applies the rules. The earlier protocol of this repository was frozen in the commit that also
holds its script, and its pilot had run before the freeze
(`docs/plans/active/2026-11-30_falsification_protocol.md:3-5`, `:119-121`). This freeze is
weaker for that reason: the code is written after the predictions, by a writer who knows them.
Section 11 binds the driver slice so that what it does is visible: the Configuration block is
not replaced, every execution of the driver before the master-seed run is listed, a change to
anything frozen is labelled a deviation, and a reviewer who did not write the driver checks it
before the master seed runs.

**How statements are marked.** *Read* means that the passage was opened for this protocol; it
carries a `file:line` or a page. Where this file says "I", the drafting session reports what it
read. "A fresh agent" is a reviewing session that did not write the file. *Ours* means derived
for this protocol and taken from no paper. *Inferred* means a forecast that was neither measured
nor derived exactly. *Not read* means what it says. The papers are not in the repository: they
are cited as `<bibkey>/<file>:<line>` in the TeX source of the arXiv submission, or by page,
with the arXiv identifier at first mention. A version is stated here only where a file of the
repository gives it. For the works that the literature audit of 3 December 2026 quotes, the
version and the SHA-256 of the file read are in its source checks
(`docs/audits/2026-12-03_literature_audit/source-checks.md`). That audit record, and the plan
record named in the status paragraph, are in the pull request of branch `docs/literature-audit`,
and their paths resolve once both pull requests have merged. The authors' code of the reverse
cross-fitting paper is cited by its path inside the archive of Zenodo record 21030557, which
`docs/audits/2026-11-19_time_series_dml/external/sequential/italy.py:23-24` pins by address and
SHA-256.

## Glossary

- **Twin.** A second sample with the sample's controls, row for row, and independent copies of
  every other innovation (section 5.2).
- **`theta_hat`, `theta_twin`, `D`, `D_bar`.** The estimate whose nuisances are trained on the
  sample; the same with nuisances trained on the twin; their difference on one draw,
  `D = theta_hat - theta_twin`; and the mean of `D` over replications.
- **Leak, `q`.** The expectation of `D`, and the value Appendix A predicts for it to first order
  (step 4).
- **Designs** (section 4). D0, the white null; D1(rho), a treatment that responds to filtered
  past outcome shocks; D2, D1(0.8) with its rows reversed; D3(rho), independent persistent
  residuals; D4, the irreversible design; D5, a randomized treatment with a persistent outcome
  error. The block writes D1(0.8) as `D1_rho80`, and so on.
- **Arms** (section 5.1). A letter for the layout and the number of folds `K`: F forward, P
  progressive, R reverse, T two-sided, Tb two-sided with a buffer, N neighbours left out; IS is
  no split.
- **Learners** (section 5.3). `ridge`; `tknn5` and `tknn20`, the same ridge plus the mean of its
  residuals over the 5 or 20 training rows nearest in time; `forest`.
- **Studies** (section 5.6). A, the grid; B, the size of the leak; F, the forest cell.
- **Cell.** One study, design, size, learner and arm.
- **`SD`, `SD(D)`, MCSE, `z0`.** Defined once, in section 6.1: the standard deviation of
  `theta_hat`, that of `D`, the Monte Carlo standard error of a mean, and `|q| / MCSE`.
- **Rules and kinds.** Rules Z, M, S, V, C and U, and the seven kinds of rule, are defined in
  section 6.1.

## 2. What was run and seen before this protocol was frozen

**No estimate, standard error or coverage of this study exists.** What the repository holds on
this question is listed here, whether or not it was read before the predictions were fixed. The
list was completed by a search of the tracked Python files outside `dml_ts/` and `test/`:

    grep -rIlE "TimeSeriesCrossValidator|TimeSeriesSplit|KFold|PurgedKFold|n_splits|buffered_two_sided|make_splits|cv_strategy|gap=" --include=*.py docs scripts examples notebooks

It names 32 files that build folds. The fold-building lines of each were read, and the files
that compare fold layouts, gaps, or a split against no split were opened. The search covered
`.py` files only. Outside it, `chapters/chapter_09.tex:483` describes retrospective date folds
that exclude a three-month buffer on either side of each inner validation block, which the
mathematical review records as contradicting chapter 5
(`docs/audits/2026-11-22_mathematical_review/README.md:240`). In this file `review/` stands for
`docs/audits/2026-11-22_mathematical_review/` and `nov/` for
`docs/audits/2026-11-19_time_series_dml/`.

### 2.1 Read before the predictions were fixed

- **The archived checks of the mathematical review**, `review/checks.py`. The file's SHA-256
  today equals the one its run recorded (`review/run.json:18`); the run took 626.3 seconds on
  36 workers and wrote 371,354 rows (`run.json:20-21`, `:212`). Of its eleven studies I read
  six before the predictions were fixed, named below, and the rows of its `summary.csv` that I
  quote. The other five (`f1_single`, `f1_coverage`, `f5_default_forest`, `f5_repair`,
  `f5_units`) were read afterwards and are in section 2.2.
  - **Fold schemes** (`review_f3`, `refute_f3`, `refute_f2`, `refute_f3_trees`;
    `checks.py:261-291`, `:921-930`, `:971-979`, `:1087-1168`, `:1210-1230`): forward folds
    with gaps of 0 and 5 rows, forward folds that score the second half only, two-sided folds
    with gaps of 0, 2 and 10 rows, and neighbours-left-out folds. Forward and second-half folds
    ran at five folds only. Ten folds ran for neighbours-left-out (`checks.py:929`) and for one
    two-sided scheme whose gap is a whole block (`checks.py:1105-1108`). Twenty folds never
    ran. In these four studies the learner was ridge, except in the seven cells of
    `refute_f3_trees` (`checks.py:1352-1362`): six with gradient boosting (`:1354-1357`) and
    one with the random forest (`:1358`).
  - **Intervals** (`review_f2_f4`, `refute_f4`; `checks.py:854-887`, `:1061-1086`,
    `:1184-1207`, `:1431-1447`). Lag zero, the default bandwidth and the cosine interval were
    computed for every fit of these six studies, whatever its folds (`:876-878`). On forward
    folds with five splits and ridge, two more of the seven intervals of section 5.5 were run:
    the prewhitened one, and Bartlett weights at about `1.3 sqrt(n)` lags with the recalled
    cubic as critical value. The number of lags was `ceil(1.3 sqrt(n))` in `review_f2_f4`
    (`checks.py:1079-1080`) and `ceil(1.3 sqrt(n)) - 1` in `refute_f4` (`:1203`). `refute_f4`
    ran all five on residuals that are independent AR(1) with the coefficient pairs (0, 0),
    (0.95, 0), (0.5, 0.5), (0.8, 0.8) and (0.95, 0.95), at 100, 200 and 500 rows, 2,000
    replications a cell, with fitted and with true nuisances.
- **Its numbers that I had read** (`review/summary.csv`, by line):
  - Ridge, design `E_complete_rho95`, 200 rows (`:178-185`): lag-zero coverage 0.918 with
    two-sided folds and no gap, 0.914 with second-half scoring, 0.908 with neighbours-left-out
    at ten folds, 0.747 at five folds, 0.728 with forward folds.
  - Ridge, design `complete_rho80`, two-sided, ten folds, gap of a block, 500 rows (`:49`):
    bias -0.0002, lag-zero coverage 0.953.
  - Gradient boosting, design `T1_feedback_default_controls`, 200 rows, five folds (`:352-358`):
    the bias runs from -0.0345 to -0.0433 over the seven schemes, and two-sided gaps of 0, 2 and
    10 rows give -0.0390, -0.0389 and -0.0391 on the same draws. The gap left the bias of this
    design unchanged to 0.0003. That is one design; the same archive shows a gap lowering
    coverage elsewhere (section 2.2, the review's conclusions).
  - Ridge, design `B_feedback_white`, in which the treatment responds to the past outcome
    (`:74-97`): no bias beyond 0.0083 in absolute value at any size, and none beyond 0.0020 at
    500 rows, on eight fold schemes.
  - The intervals of `refute_f4` at 500 rows (415 scored), forward folds, fitted nuisances, in
    the order lag zero, default, prewhitened, cosine, 1.3 sqrt(n). Pair (0, 0), `:326`: 0.943,
    0.943, 0.942, 0.946, 0.947. Pair (0.95, 0), whose scores are uncorrelated, `:332`: 0.926,
    0.914, 0.914, 0.924, 0.926; with the true nuisances, `:333`: 0.944, 0.935, 0.935, 0.936,
    0.940. Pair (0.8, 0.8), `:344`: 0.609, 0.873, 0.923, 0.929, 0.928. Pair (0.95, 0.95),
    `:350`: 0.301, 0.641, 0.850, 0.820, 0.831.
  - Of the intervals on folds that are not forward I had read the lag-zero coverage only; the
    biases quoted above I had read on every scheme.
- **The paired stress study** (`scripts/validate_falsification.py`, scenario `serial`): one
  forward fit with three splits on 360 rows whose two residuals are AR(1) with coefficient
  0.8. In its archived run the lag-zero interval covered in 313 of 500 and the HAC interval in
  424 (`nov/stress-summary.csv:2-3`).
- **Reverse cross-fitting has never been simulated here.** A search of the repository's Python
  files for `reverse cross`, `reverse_cross` and `rcf` finds none. The only use is
  `nov/external/sequential/italy.py`, which runs the authors' own scripts on the Italian series
  in a separate interpreter; beside it the repository fits its own forward comparison (ridge,
  three splits, `italy.py:61-98`).
- Of the paired experiment I had read only its run record (`nov/paired/run.json`).

### 2.2 Read after the predictions were written

The items below were read on 3 December 2026, in the review of this protocol, after the
predicted values and the cells were fixed and before the freeze. No predicted value and no cell
changed on reading them. Two items cite design lines of `review/checks.py` (`:919`, `:936-943`):
the design tables (`checks.py:911-960`) were read with the studies, before the predictions; the
result rows below were read after. The rule changes made after reading them are listed in
section 11.

- **The paired study of 21 November**, `nov/paired/`, titled "When does a time-forward split
  change the causal estimate?" (`README.md:1`). 500 seeds; 300 and 1,200 dates; four regimes
  (independent, serial with AR coefficient 0.6, a break in the effect, a hidden common cause);
  three learners (linear, additive spline, boosted trees); four folds; and four fold layouts
  on the same scored rows with the same number of training rows: shuffled, two-sided with a
  five-row buffer, past only, and past only with a five-row buffer (`README.md:7-11`,
  `experiment.py:31-33`, `:38-62`). Its two disturbances are independent streams, so the design
  has no cross-covariance.
  - Serial regime, 1,200 dates, trees (`README.md:13-18`): bias +0.047 shuffled, +0.045
    two-sided with a buffer, +0.044 past only, +0.046 past only with a buffer; HAC coverage
    83.6%, 80.2%, 81.8% and 80.0%.
  - From shuffled to buffered past-only folds the bias of the trees changed by -0.0012, with a
    paired 95% Monte Carlo interval of -0.0049 to +0.0026, and HAC coverage by -3.6 points (-7.1
    to -0.1) (`README.md:22`). The paired differences of all three layouts from the shuffled one
    are in `paired.csv:65-73`: for trees -0.0030, -0.0012 and -0.0022 with Monte Carlo standard
    errors of 0.0019 to 0.0020; for the linear learner, whose bias is +0.60, -0.0040, -0.0040
    and -0.0031 with standard errors of 0.0006 to 0.0008. Each is a layout minus the shuffled
    layout on the same draws (`README.md:22`). For the linear learner they are 3.8 to 6.7 Monte
    Carlo standard errors (`paired.csv:65-67`), and for the spline, at -0.0039, -0.0041 and
    -0.0053, 3.0 to 3.3 (`:68-70`), in a design with no cross-covariance. Without a twin, a
    layout difference mixes a leak with the change of training rows.
  - So a paired comparison of fold layouts on the same scored rows is not new here. New are
    the twin, a temporally local learner, reverse folds, and designs with a cross-covariance.
- **Its check of the variance multiplier with the true nuisances** (`nov/paired/README.md:36-38`,
  `oracle.csv:4-5`). With both disturbances AR(1) at 0.6 the multiplier of the score's variance
  is 2.125; with only the outcome's disturbance persistent it is 1. At 1,200 dates the
  measured values were 2.120 (Monte Carlo standard error 0.136) and 1.004 (0.063), and the
  mean automatic HAC estimates 1.969 and 1.004. The second case is the premise of D5 and of
  P9b, already seen with true nuisances.
- **The fixed-trees comparison**, `nov/adversarial/simulation_crossfit.py` ("Hold the fitted
  trees fixed and change whether a scored row was in their training sample", `:1`) and
  `nov/adversarial/simulation.md:77-89`. Independent data, 1,200 rows, 500 replications,
  boosted trees, three confounding functions. Root mean squared error and coverage for
  held-out rows, for the same fitted trees on rows they were trained on, and for one fit on all
  rows: linear 0.0357 and 88.8%, 0.0365 and 88.6%, 0.0337 and 89.8%; additive 0.0350 and
  89.0%, 0.0332 and 91.8%, 0.0333 and 91.8%; interaction 0.0453 and 80.6%, 0.0425 and 82.4%,
  0.0431 and 82.4% (`:83-87`). It is a paired control for training membership and a split
  against no split, on independent data. The serial arm of the same audit used one layout,
  three expanding folds with a five-row gap (`simulation.md:18`, `simulation.py:60-65`).
- **The same four layouts with unequal learner pairs**,
  `docs/audits/2026-11-21_evaluation_methods/experiments/learner_pairs.py:115-123` and
  `experiments/factorial.csv:254-289` there: nine pairings of the three learners for the
  outcome and for the treatment. In the serial regime at 1,200 dates the bias of a pairing
  differs across the four layouts by at most 0.017 (linear outcome learner with spline
  treatment learner: +0.149 shuffled against +0.132 to +0.134 on the other three, with
  unpaired Monte Carlo standard errors near 0.004), while the biases themselves run from -0.44
  to +0.60. It is the only earlier run in which the two nuisances use different learners, the
  case of Appendix A's remark on unequal weights.
- **`E3_incomplete_rho95`** (`review/checks.py:919`, `review/summary.csv:218-241`): both
  residuals AR(1) at 0.95, current controls, ridge, eight fold schemes, at 120, 200 and 500
  rows, 1,000 replications. At 500 rows the coverage of lag zero, default and cosine was 0.275,
  0.627 and 0.808 on forward folds; 0.275, 0.616 and 0.804 on forward folds with a gap of 5;
  0.304, 0.601 and 0.781 with second-half scoring; 0.249, 0.606 and 0.806 on two-sided folds;
  0.250, 0.605 and 0.804 on two-sided folds with a gap of 2; 0.276, 0.613 and 0.789 on
  two-sided folds with a gap of 2 that score the forward rows only; 0.222, 0.528 and 0.724 with
  neighbours left out at five folds; and 0.246, 0.572 and 0.788 at ten folds (`:234-241`). At
  120 and 200 rows lag zero covered in 0.24 to 0.34 and default in 0.43 to 0.57. No bias
  exceeded 0.014 in absolute value. **So P9c has been seen on forward, second-half, two-sided
  and neighbours-left-out folds at up to 500 rows.**
- **The designs with one persistent residual** (`review/checks.py:936-943`,
  `review/summary.csv:254-271`): ridge, 200 and 500 rows, forward folds and two-sided folds
  with a gap of 2, 1,000 replications.
  - The treatment's residual AR(1) at 0.8 and the outcome's error white, current controls
    (`:254-255`, `:260-261`): lag zero covered in 0.931 and 0.933 at 200 rows (forward,
    two-sided) and in 0.927 and 0.934 at 500; default in 0.920, 0.920, 0.925 and 0.933.
  - The outcome's error AR(1) at 0.8 and the treatment's residual white, current controls
    (`:266-267`, `:270-271`). This is D5's own neighbour. Lag zero covered in 0.936 and 0.935
    at 200 rows and in 0.936 and 0.937 at 500; default in 0.938, 0.939, 0.935 and 0.942;
    cosine in 0.960, 0.947, 0.940 and 0.945.
  - **So the case of P9b has been seen at 0.8**, on forward and two-sided folds at up to 500
    rows: about one and a half points below nominal on both.
- **The forest on forward and on two-sided folds**, `f5_default_forest`
  (`review/checks.py:1257-1277`, `review/summary.csv:401-408`, `review/README.md:193-200`):
  `T = 0.5 x + noise`, `Y = 2 T + x + noise`, 500 rows, 120 replications; the package's default
  forest on its forward folds against the same forest on two-sided folds with a gap of 5
  (`checks.py:1267`). With the covariate AR(1) at 0.98 the bias was +0.746 forward and +0.369
  two-sided, and the default interval covered in 0.058 and 0.350. With the covariate at 0.5 the
  bias was +0.018 and +0.011, and the coverage 0.900 and 0.950. The review reads it so: "With a
  persistent covariate a held-out block is a covariate-shifted sample, which is why two-sided
  folds only halved the bias" (`README.md:222-223`). This is the largest effect of geometry on
  a bias in the archive. It is not a leak in this protocol's sense, and the twin's difference
  removes it (section 5.2).
- **The other four studies of `checks.py`.** `f1_single` and `f1_coverage`
  (`review/checks.py:990-1058`, `review/summary.csv:2-34`) concern the recursive g-estimator on
  a series, which is another estimator. They prototype progressive fits on disjoint blocks and
  forward fits with a gap; at 3,000 rows and 200 replications the three blips were covered in
  0.935, 0.955 and 0.935 by the progressive prototype and in 0.920, 0.940 and 0.940 by the
  forward one (`:23-28`). `f5_repair` and `f5_units` (`checks.py:1280-1324`,
  `summary.csv:409-430`) vary the learner and the units of a covariate on forward folds only.
  None compares layouts for the scalar estimate.
- **The conclusions the review's README states** (`review/README.md`):
  - "two-sided folds showed no look-ahead bias, including under outcome-to-treatment
    feedback: with ridge their |bias| exceeded the forward folds' by at most 0.003"
    (`:260-262`).
  - "the coverage gain is confined to the three lag-completed designs with AR 0.8 or 0.95 (up
    to 34.8 points)" (`:263-264`); in the lag-completed design with both residuals at 0.8,
    lag-zero coverage was 82.5% on forward folds against 92.4% on two-sided folds at 120 rows,
    and 93.6% against 95.5% at 500 (`:242-248`).
  - "No systematic benefit of a gap appeared, and at small n with persistence a gap cost
    coverage: forward gap 5 against gap 0 gave 59.9% against 73.6% at AR 0.95, n = 120"
    (`:269-270`).
  - With ten folds, leaving neighbours out "behaved like a two-row gap except at AR 0.95"
    (`:271-273`).
  - On intervals: "the cosine interval beat the default in all 15 cells with fitted nuisances
    and never exceeded nominal coverage (maximum 94.55%)" (`:304-305`), and prewhitening "beat
    the cosine interval at AR 0.95 with n = 500" (`:312-313`).
- **The impulse-response benchmark**, `nov/classical/impulse.py:42-50`
  (`classical/impulse-summary.csv:2-13`, `classical/README.md:24-26`): the ridge temporal
  estimate on three forward folds with a gap equal to the horizon, against joint OLS on the
  same scored rows; a white randomized shock, an AR(0.6) outcome, the lagged outcome as
  control, 500 paths. It compares no layouts; its gap changes with the horizon only. The bias
  of the cross-fitted estimate at horizons 0, 1 and 4 was +0.0007, +0.0219 and +0.0323 at 300
  rows (Monte Carlo standard errors 0.0031, 0.0047 and 0.0059) and +0.0006, +0.0040 and
  +0.0075 at 1,200 (0.0015, 0.0023 and 0.0027); that of OLS was -0.0017, -0.0021 and -0.0090,
  and +0.0009, -0.0009 and -0.0011. That is a small-sample bias of a forward ridge fit with a
  lagged outcome as control and a lead as outcome, a case this study does not run.
- **Two checks on bike-rental series with simulated treatments.**
  - `nov/pilots/bike.py:92-94` (`pilots/bike.md:43-54`): the observed daily series held fixed,
    the treatment drawn again 200 times, ridge, four forward folds, a seven-day gap against
    none. With independent assignment the intervals covered in 70.5% against 68.5%, and with
    persistent assignment in 72.0% against 64.5% (Monte Carlo standard errors 3.2 to 3.4
    points); the bias was -153 against -137 rentals, and -58 against -46 (standard errors 13
    to 22). The pilot traces the bias to the first fold (`bike.md:37-39`).
  - `docs/audits/2026-11-21_public_data_extensions/checks/bike_temporal_plr.py:77`,
    `:119-135` (`time_series_dml.md:63-70` there): hourly series, four draws of simulated
    offers; the same ridge on the audit's calendar folds against the package's five purged
    forward folds, on the same scored hours. The mean estimate at horizon zero was 13.01
    against 7.65, where the known effect is 10: "Changing the training dates moved the
    estimates even with the learners fixed" (`:70`). Four draws; no coverage.
- **A count without an estimate**,
  `docs/audits/2026-11-21_evaluation_methods/reproduction/design_probes.py:41-47`: how many
  training labels are not yet available at a forecast origin with a gap of 0 and of 4.
- **`nov/chapter5_check.py`** (`nov/chapter5-draws.csv`; `nov/04-reproducibility.md:17-23`;
  `nov/README.md:29`): 200 replications of 500 rows in each of two designs. On the chapter's own
  generator it fits a shuffled five-fold forest with `double_ml` beside the forward
  `TemporalPLRDML` forest (`chapter5_check.py:52-55`): mean bias -0.0292 against -0.0457,
  coverage 175 and 179 of 200 (`04-reproducibility.md:17-18`). The change of layout also changes
  the controls and the scored rows (`:23`), so it is not a paired comparison of layouts. In the
  second design, with both disturbances AR(1) at 0.8 and forward ridge folds only, lag zero
  covered in 121 of 200 and the automatic bandwidth in 178 (`:20-21`).
- **Comparisons on real data, where no truth is known.** `nov/retail_check.py:26-66`
  (`nov/retail-results.csv:2-5`): the forest on shuffled against forward folds, -1.167 against
  -1.365 with the base controls and -2.629 against -2.612 with brand indicators, on samples of
  different length. `nov/pilots/iflex_temporal.py:36-39` (`pilots/iflex.md:29-33`): a training
  gap of 2 days against 7, -0.571 against -0.599 with a standard error of 0.200. An R script,
  outside the search, compares a split by participant with a forward split by study day
  (`nov/pilots/heartsteps.md:23-25`). None of these numbers bears on a prediction here.

### 2.3 What follows from the two lists

- **Part of this study's question has been seen.**
  - Intervals: on forward folds at up to 500 rows, lag zero and the default interval fail when
    both residuals persist, no interval reaches 90% at 0.95, and with one persistent residual
    the fitted nuisances cost about two points. With both residuals at 0.95 the same failure
    was seen on second-half, two-sided and neighbours-left-out folds.
  - Geometry and gaps with ridge: no bias from two-sided training under feedback, and no
    systematic benefit of a gap.
  - Geometry with trees and a forest: a paired comparison found no change of bias beyond its
    Monte Carlo error for boosted trees; the forest's bias differed by geometry with a
    persistent covariate, which the review reads as covariate shift.
  - P6a, P9a, P9b, P9c and the ridge cells of section 7 say what of this they restate.
- **Never run in any file the search found:** the twin, that is a control for what the
  training rows knew about the scored rows; a temporally local learner; reverse folds on
  simulated data; twenty folds for a cross-fitted estimate (`nov/external/forward/gdp.py:159`
  uses 104 one-row forward folds to score forecasts); a variance averaged over folds; and the
  automatic bandwidth of Newey and West (1994) on the scores of a cross-fitted estimate. One
  replay of a published instrumental-variable regression translates an automatic Bartlett
  selector from the source of `ivreg2` (`nov/classical/README.md:48`), on real data; the
  translation is not among the repository's files, and whether it is the 1994 rule was not
  checked.
- **Why the archived ridge runs showed no boundary effect: one reading.** Under Appendix A
  (ours; linear smoothers with equal weights for the two nuisances) only a learner that puts
  its weight on temporally near rows has a first-order boundary bias of material size. That is
  one reading of the archived ridge runs. The derivation does not cover the archived tree
  cells, the forest, or the lag-completed designs.
- **Arithmetic done while writing this file** (ours; no simulation, no random draw of a
  design): the expectation formulas of Appendix A evaluated on every fold layout, the
  bandwidth each arm receives from temporalcv 2.2.0, a comparison of the forward and two-sided
  layouts with that package's splitters, and the error rates of section 6. It was done by
  scratch scripts that are not in the repository. The predicted values of the configuration
  can be reproduced from the repository: a script that evaluates the sums of Appendix A lands
  beside this file as `docs/plans/active/2026-12-03_fold_geometry_predictions.py` (section 11
  says who wrote it and gives its SHA-256). The other numbers marked *ours* or *inferred*, the
  forecasts of noise and the error rates, are reproduced by no file of the repository; the
  driver slice re-derives each in tested code before any of them gates a result (section 11).
- **Not read beyond their fold-building lines:** the other 21 files that the search lists.
  They are forecast evaluations, cross-sectional benchmarks with shuffled, stratified or
  grouped folds, panel checks that split by unit, and single fits with one forward layout; for
  example `nov/external/forward/gdp.py`,
  `docs/audits/2026-11-21_evaluation_methods/additional/acic.py` and
  `docs/audits/2026-11-28_paneldml_study/challenge/b3_refit.py`. None of their numbers is used
  here. Of `learner_pairs.py` only the table quoted above was read. The R scripts of the
  audits were not searched.
- **The master seed of this protocol, 20261203, has not been run.**

## 3. What was read from the sources

Three items had to be read from their sources before the design could be fixed. Each was read
for this file.

### 3.1 The bandwidth of Newey and West (1994)

Read from the article: Newey and West, "Automatic Lag Selection in Covariance Matrix
Estimation", Review of Economic Studies 61(4), 631-653. The copy read is page images, so the
formulas below are transcribed in ASCII.

- Journal page 634, equation (2.2): `n = [4(T/100)^(2/9)]`,
  `s1 = 2 sum_{j=1}^{n} j sigma_j`, `s0 = sigma_0 + 2 sum_{j=1}^{n} sigma_j`,
  `gamma = 1.1447 ({s1/s0}^2)^(1/3)`. The same page says: "Our recommended procedure, then,
  includes prewhitening", and that the autocovariances are "defined using (T-1)^-1 rather than
  T^-1 to account for the observation lost in fitting the VAR(1)".
- Journal page 635: the bandwidth is `m = [gamma T^(1/3)]`, and `n` is named the lag selection
  parameter. `[.]` is defined as the integer part on journal page 640 (Table I, note 2). Page
  634 says the procedures "weight the j-th autocovariance by a smooth function of the ratio of
  j to the bandwidth m + 1", which for the Bartlett kernel is the weight `1 - j/(m+1)`.
- Journal page 641, Table II, panel C, "Feasible Estimators, Bandwidth Chosen By Our Procedure",
  under "Formula for lag selection parameter n", lists four entries for the Bartlett kernel:
  `[4(T/100)^(2/9)]`, `[12(T/100)^(2/9)]` and `12` without prewhitening, and `[3(T/100)^(2/9)]`
  with it. Panel A, "bandwidth not chosen by our procedure", lists `[4(T/100)^(1/4)]` as a
  Bartlett bandwidth.

**So the bandwidth of the paper depends on the data.** `4(T/100)^(2/9)` is the number of
autocovariances used to choose it, not a bandwidth. Three places use the expression as a
bandwidth: the docstring of temporalcv 2.2.0 calls it "Newey & West (1994)'s own rule of thumb"
for the bandwidth (`temporalcv/hac.py:66-69`, `:328-329`); that package's `compute_hac_variance`
uses it as its automatic bandwidth under the comment "Andrews (1991) rule"
(`temporalcv/statistical_tests.py:477-479`), to which `hac.py:66-69` points; and the authors'
code of section 3.3 offers it as one of eight selectable truncation rules
(`core/stage_two_estimation.py:195-206`, `:243`); that code's default is another rule (`:456`).
This protocol relies on none of them. Section 5.5 defines the rule the study uses: the paper's
rule without prewhitening, with the first lag selection parameter that panel C of Table II lists
for the Bartlett kernel. That is not the procedure the paper recommends, which includes
prewhitening; the interval is named `nw94_pooled` and the report says so where it names it.

### 3.2 Ballinari and Wehrli: the design and the variance of the averaged estimate

Read from `ballinari2025dmlirf/arxiv_paper_version.tex` (arXiv 2411.10009).

- **The buffer** (`:240`): the training rows of fold `i` are
  `{t : t < inf(T_i) - k_T or t > sup(T_i) + k_T}`.
- **The recommendation** (`:366`): "As a guideline, we recommend that practitioners set $K$ to
  either 10 or 20, and, following \cite{Semenova2023}, use $k_T = \lfloor T / K \rfloor$ as an
  initial choice."
- **Their simulation** (`:422`): "we remove $k_T=T/K$ coordinates at the boundary of the
  estimation and inference samples. Following our practical recommendation, we set $K=10$",
  for `T` in {125, 250, 500, 1,000, 8,000}. The design (`:391-404`) has a binary treatment
  with a propensity in two covariates, an effect that varies with five covariates, an outcome
  with its own lag at coefficient 0.6 and GARCH(1,1) errors, and twelve covariates from a
  vector ARMA(2,1). "Results are presented throughout using random forests" (`:389`).
- **Their estimator** is the weighted average over folds of the mean of a score for that
  binary treatment (`:242-250`, `:311-316`). It is not a partially linear slope.
- **The variance** (`:341-355`, the theorem labelled `thm:variance`), in ASCII: with `v_t` the
  score of row `t` minus the overall estimate, `w(s,m_T) = 1 - s/(m_T+1)` and
  `T_{i,s} = {t in T_i : t - s >= inf(T_i)}`,
  `V_i = (1/|T_i|) ( sum_{t in T_i} v_t^2 + 2 sum_{s=1}^{m_T} w(s,m_T) sum_{t in T_{i,s}}
  v_t v_{t-s} )` and `V = sum_i (|T_i|/T) V_i`. The scores are centred at the overall estimate
  and are not centred again within a fold; products of rows from two folds do not enter. The
  interval uses the normal quantile (`:356-360`).
- **The bandwidth and the critical value.** The bandwidth "is a function of the sample size"
  (`:333`). `:379`: "A valid choice would be, for example, $m_T=\gamma T^{1/3}$ where $\gamma$
  is determined by the procedure proposed by \cite{NeweyWest1994}", and in the same paragraph:
  "For practical applications, we thus advise to use fixed-bandwidth critical values when
  performing inference." In the simulation (`:416`): "we use the approach in
  \cite{NeweyWest1994} to determine the bandwidth $m_T$".
- **What they report, and their explanation** (`:426`): "Unreported results indeed show that,
  on average, our variance estimator is slightly smaller than the empirical variance of the
  IRF estimates across realizations. This downward bias is expected because, while the
  variance estimator is derived under the assumption of known nuisance functions, it is in
  practice constructed using estimates thereof."

**The theorem uses one bandwidth `m_T` for every fold**, a function of the full sample size
(`:333`, `:341-355`, `:379`). **Not stated:** on which scores `gamma` is estimated, and whether
with prewhitening; and how a fixed-bandwidth critical value is obtained for an average over
folds. The source read holds the article, its bibliography and result figures, and no code. The
study is made independent of all three: section 5.5 defines the per-fold interval with each such
choice marked as ours, it uses the normal critical value only, and no prediction of section 6
depends on reproducing a number of that paper.

**What the study takes from them:** ten and twenty folds, the buffer of one block (which is the
neighbours-left-out arm, section 5.1) and the form of the variance. It does not take their
estimator or their design (section 10). **The interval `nw94_per_fold` of section 5.5 is not
their interval:** it is applied to another estimator and another score, it uses the normal
critical value where they advise fixed-bandwidth ones, and its choices of bandwidth are ours.
Its bandwidth is chosen fold by fold, which departs from their theorem's single bandwidth. A
result on it is no result on theirs. P10a predicts that the per-fold variance at the pooled
bandwidth gives a standard error below the pooled one, by a mechanism of ours, the products lost
at fold boundaries; their explanation of the downward bias they report is the estimated
nuisances. Both mechanisms could act in their simulation, whose blocks are short; this study
does not test which one explains the bias they report.

### 3.3 Reverse cross-fitting: the tie and the centre fold, in the paper and in the code

**The paper**, read from `ciganovic2026dmltimeseries/main.tex` (arXiv 2603.10999). The
repository's replay of the authors' package cites the second version, the revision of July
2026, and notes that the March preprint "uses different tuning and folds"
(`docs/audits/2026-11-19_time_series_dml/external/sequential/README.md:5`); the version of the
source read here is in the literature audit's source checks (section 1). The paper states the
rule three times.

- In words, for five folds (`:145`): "Nuisance functions are therefore estimated in
  time-reversed mode in the first two folds, in forward mode in the last two, and in both
  directions in the central fold."
- By size (`:147`): "RCF drops the smaller side of the auxiliary sample: $D_{\text{aux},k} =
  D_{L,k}$ if $|D_{L,k}| > |D_{R,k}|$, $D_{\text{aux},k} = D_{R,k}$ if $|D_{R,k}| >
  |D_{L,k}|$, and $D_{\text{aux},k} = D_{L,k} \cup D_{R,k}$ if $|D_{L,k}| = |D_{R,k}|$."
- By index (`:183-187`): "If \(K\) is even, the auxiliary sample is \(B_k^R\) for \(k\le K/2\)
  and \(B_k^L\) for \(k>K/2\). If \(K\) is odd, it is \(B_k^R\) for \(k<(K+1)/2\), \(B_k^L\)
  for \(k>(K+1)/2\), and \(B_k^L\cup B_k^R\) for the central fold \(k=(K+1)/2\)."
- The estimator (`:203`): "The RCF-DML estimator is the average of the $K$ fold-specific
  estimates".

With blocks of equal length the statements by size and by index are one rule (ours): fold `k`
has `k-1` blocks on its left and `K-k` on its right, so the sides tie only at `k = (K+1)/2`,
which exists only for odd `K`.

**The code.** It is `core/reverse_cross_fitting.py` (1,118 lines) in the archive of Zenodo
record 21030557 that `italy.py:23-24` pins; the copy read has the pinned SHA-256. I read it as
text and executed nothing from it.

- Blocks (`:402`, `:405`): `Tblock = n // K`, and block `k` is the rows `k*Tblock` to
  `(k+1)*Tblock - 1`. Rows beyond `K*Tblock` belong to no block.
- First half (`:543`): `if k <= K // 2 - 1:` with `k` counted from zero. These folds train on
  the later rows only, passed to the learner in reversed row order.
- Centre fold (`:571`): `elif k == K // 2 and K % 2 == 1:`. It fits each nuisance twice, once on
  the later rows and once on the earlier rows, and sets
  `outcome_residuals[main_idx] = 0.5 * (ry_right + ry_left)` (`:620`), the treatment residuals
  likewise.
- The remaining folds (`else`, from `:634`) train on the earlier rows only.
- Stage two (`core/stage_two_estimation.py:578`): `coef = np.mean(treatment_effects)`, the
  average of one slope per block. The authors' empirical script uses six blocks, Lasso
  learners and an intercept in each block's regression (`replications/01_empirical_example.py`
  `:42`, `:93-94`, `:124`).

**Do paper and code agree?**

- **On ties: yes, for the layouts they can both express.** The code never compares the sizes
  of the two sides; it decides by the fold's index. With its equal blocks that is the paper's
  index rule, and for even `K` no tie arises in either.
- **On the centre fold of an odd `K` the paper does not say how the two sides are combined.**
  The auxiliary sample is the union (`:147`, `:186`), and the nuisances are estimated "in both
  directions" (`:145`). The code fits each side separately and averages the two residuals,
  which is one reading of that sentence. A single fit on the union is another reading. This
  file does not say that paper and code disagree.
- Two further differences from this study, neither a difference between paper and code: the
  authors' estimate is the average of the fold slopes, and their "time reversal" is a reversed
  row order, which changes nothing for a learner that ignores the order of its rows (ours).

**What the study does.** Every confirmatory statement about reverse folds is made at ten or
twenty folds, where no centre fold exists and paper and code give one layout. At five folds
the study's arm R5 trains its centre block once on the union of both sides. That is one
reading of the paper and a choice of ours; the arm is reported as description, and the code's
variant is not run. The study pools the slope over all scored rows, as every other arm does,
so its reverse arm is the reverse fold layout and not the authors' estimator; the average of
the fold slopes is recorded beside it as description.

**Where the paper places the scheme.** "RCF uses more data than NLO for $K=3,\ldots,9$, the two
coincide at $K=11$, and NLO uses more data at $K=10$ and for $K\geq 12$. Thus, RCF is not
uniformly dominant, but is especially attractive in the moderate-$K$ range relevant for short
macroeconomic samples" (`:171`). The arms R10 and R20 lie outside that range, and R5 inside
it. A result on R10 or R20 is about the layout at that `K`, not about the paper's recommended
use.

**The paper's condition and where it says it can fail** (read; used in sections 4 and 6). The
sufficient condition (`:350-356`) is that the residuals of a main block have conditional mean
zero given the controls and the auxiliary sample. "Canonical examples include omitted
persistent states, residual serial dependence after conditioning, asymmetric volatility
structures in which volatility affects the conditional mean, and contemporaneously endogenous
regimes" (`:369`). "Short-memory leakage can be addressed by neighbor deletion in the spirit
of NLO CF, inserting a buffer around each main block with size depending on the persistence of
the leakage" (`:371`). Time reversibility "neither implies weak dependence nor guarantees
conditional stability" (`:382`).

**The paper's own robustness designs** (read, `:622-624`). One "augments the benchmark SVAR
with GARCH errors", "breaking time reversibility while preserving the conditional mean
structure of the residual innovations"; another raises the persistence of an idiosyncratic
error, "making conditional stability increasingly demanding" (`:622`). The paper reports:
"Coverage remains close to nominal under GARCH and under the exogenous and lagged-endogenous
state designs, and deteriorates more visibly only when the state is contemporaneously
endogenous or idiosyncratic persistence is high" (`:624`). So for its own estimator and
designs the paper has reported that irreversibility alone costs little. D4 of section 4 is of
that kind, and is not a case the paper claims to fail.

### 3.4 Other passages the design rests on

- **Lazarus, Lewis, Stock and Watson** (`lazarus2018har.pdf`, the manuscript dated July 14,
  2018; formulas transcribed in ASCII). PDF page 5, equation (3): "S = 1.3T^(1/2)
  (loss-minimizing rule, NW)". PDF page 6, equation (4): "nu = 0.4T^(2/3) (loss-minimizing
  rule, EWP/EWC)", and "for T = 200, the rule (3) yields S = 19 (rounded up)". PDF page 10:
  the Newey-West estimator "uses the Bartlett kernel k(v) = (1 - |v|)1(|v| <= 1)", evaluated
  at `j/S`. Its weight at lag `j` is therefore `1 - j/S`, which in temporalcv, whose weight is
  `1 - j/(bandwidth + 1)` (`temporalcv/hac.py:214`), is `bandwidth = S - 1` (ours).
- **Kiefer and Vogelsang.** The copy read (`kiefer2005newasym.pdf`) is the working paper (CAE
  Working Paper 05-08, January 2005, 49 pages), not the journal article. Its Table I (PDF page
  26), "Asymptotic Critical Values for t*_b Using Bartlett Kernel", gives the 97.5% point at
  `b` = 0.02, 0.04, ..., 0.20 as 2.018, 2.072, 2.125, 2.179, 2.235, 2.296, 2.355, 2.417, 2.481
  and 2.553, with the note "The bandwidth is given by M = bT." **This copy contains no
  polynomial.** The cubic of `checks.py:174` therefore stays what `checks.py:165` calls it,
  recalled and not read; the authors' code of section 3.3 carries the same four coefficients
  (`core/stage_two_estimation.py:98`), which is a second copy and not the source. The journal
  article, which that code names as its source (`core/stage_two_estimation.py:96-98`), was not
  read. On the table's grid from 0.02 to 0.20 the cubic lies 0.1% to 1.2% above the table
  (ours). It lies 0.6% to 1.6% above the simulation archived in `run.json:156-197`, at the
  values of `b` that the simulation has within that grid (ours).
- **Semenova and co-authors** (`semenova2023orthoml/main.tex`, arXiv 1712.09988): the
  training set of a block leaves out the block "and its immediate neighbors" (`:537`), and "we
  recommend $K\geq 10$, to ensure that at least $70\%$ of data is used for this task" (`:540`).
- **Yu, Chen, Du and Li** (`yu2026dynamicivts/main.tex`, arXiv 2609.27531): "the training set
  should be separated from the validation set by a growing buffer $b_T$" (`:250`), with
  "$b_T\to\infty$ and $b_T/n_h\to0$" (`:419`). The theory gives rates only. For its simulation
  the paper sets `b_T = max{h+1, ceil(log T)}`, and "The main design gives \(b_T=7\)"
  (`simulation_supplement.tex:67-71`, which `main.tex:2711` includes). The buffers of section
  5.1 are ours and follow neither the rates nor that formula.
- **Lewis and Syrgkanis** (`lewis2021dynamic/main.tex`, arXiv 2002.07285): "To avoid using
  future samples to train models that will be used in prior samples (which would ruin the
  martingale structure), we instead propose a progressive nuisance estimation fitting
  approach, where at every period, all prior blocks are used to train the nuisance models and
  then they are evaluated on the next block" (`:585`), scored on the blocks `b` in
  `{B/2, ..., B}` (`:620`). The study takes this fold layout only; their estimator is the
  dynamic one. Their reason for forward fitting is the martingale structure. D1 of section 4
  is built outside the setting in which they argue for it: its treatment responds to past
  outcome errors that the learners do not see. P2a is therefore no statement against their
  argument.
- **Not read:** `lin2025unifyingts`; `tan2026causallag` (arXiv 2610.05618);
  `gradina2026folddesign` (arXiv 2612.01764, "Fold Design for Cross-Fitting on Networks and
  Panels"), of which only the title and the abstract were read: it analyses how the split of
  units into folds changes the variance, to first order for a linear smoother; any paper on
  estimation without sample splitting (the no-split arm of section 5.1 has one precedent here:
  in their simulation Ballinari and Wehrli also compute the impulse response with the doubly
  robust score "without relying on cross-fitting (DR)",
  `ballinari2025dmlirf/arxiv_paper_version.tex:389`); and every part of the papers above that
  this section does not cite. Appendix A makes no claim of novelty.

## 4. Designs

The target effect is 1 in each. Every design has two controls, each a stationary Gaussian AR(1)
with coefficient 0.8 and unit variance, independent of each other and of all else. With `v` the
treatment's disturbance and `e` the outcome's:

    T_t = X1_t + v_t,        Y_t = 1 * T_t + X2_t + e_t,

and the learners see the current `(X1_t, X2_t)` only. Each series is cut from a longer one
after 200 discarded rows. "White" means independent standard normal, and `u` and `z` below are
white sequences independent of all else. Write `c(h) = E[v_{t+h} e_t] + E[e_{t+h} v_t]` for the
cross-covariance of the two disturbances at distance `h`; in every design `E[v_t e_t] = 0`, so
the target is unconfounded. "Null" in the names of D0 and D5 does not mean an effect of zero:
it means that the design has no cross-covariance and uncorrelated scores, so that no leak is
predicted and the lag-zero variance is the right one.

- **D0, the white null.** `v = u` and `e` white. `c(h) = 0`.
- **D1(rho), treatment responding to filtered past outcome shocks**, at `rho` = 0, 0.8 and
  0.95. `e` is white, `S_t = rho S_{t-1} + (1 - rho) e_t`, and `v_t = u_t + 0.5 S_{t-1}`. Then
  (ours) `c(h) = 0.5 (1 - rho) rho^(|h|-1)` for `h` other than zero: its sum over one side is
  0.5 at every `rho`, spread over a range `L = 1/(1 - rho)` of 1, 5 and 20 rows. The variance
  of `v` is 1.25, 1.0278 and 1.0064. `e_t` is independent of `v_t` and of the past, so the
  slope of the population is 1 and the scores `e_t v_t` are martingale differences: the
  lag-zero variance is the right one.
- **D2, the anticipation mirror.** A draw of D1(0.8) with the order of its rows reversed, so
  that the treatment's disturbance carries the filtered *future* outcome shocks. It has its own
  stream: it is a fresh draw and not the draw used for D1(0.8), and its twin is reversed with
  it. `c(h)` is that of D1(0.8). The scores are uncorrelated and the slope is 1 (ours).
- **D3(rho), independent persistent residuals**, at `rho` = 0.8 and 0.95. `v` and `e` are
  independent stationary AR(1) with coefficient `rho` and unit variance. `c(h) = 0`. The scores
  are correlated at every lag, with autocorrelation `rho^(2h)` (ours).
- **D4, the irreversible design.** `v_t = 0.8 v_{t-1} + 0.6 a_t` with `a_t` a chi-squared
  variable on one degree of freedom, centred and scaled to unit variance (skewness 2.83). `e`
  is GJR-GARCH(1,1): `e_t = s_t z_t`,
  `s_t^2 = 0.075 + (0.05 + 0.15 [e_{t-1} < 0]) e_{t-1}^2 + 0.80 s_{t-1}^2`, which has unit
  variance and a finite fourth moment (ours: the moment condition evaluates to 0.904, below
  one). `v` and `e` are independent, so `c(h) = 0`. Neither series is time-reversible. The
  volatility does not enter the conditional mean, so D4 is *not* the failure the paper names
  at `main.tex:369`; it is irreversibility and serial dependence with no cross-covariance. The
  paper itself reports a design of this kind, GARCH errors that break time reversibility, and
  finds coverage "close to nominal" there (`main.tex:622-624`, section 3.3). D4 is therefore no
  test of a claim of the paper.
- **D5, the randomized-treatment null.** `T_t = u_t`, white and independent of the controls
  and of `e`; `e` is a stationary AR(1) with coefficient 0.95 and unit variance. `c(h) = 0`,
  and the scores are martingale differences although the outcome's error is persistent (ours).

The sufficient condition of section 3.3 fails in D3, in D4 and in D5, because a disturbance is
predictable from its own values in the auxiliary rows (`v` in D3 and D4, `e` in D3 and D5).
Appendix A says that this alone biases nothing: only `c(h)` enters the first-order bias, and
when `e` is independent of `v` and of the controls, both estimates are unbiased for `ridge` and
for the local learner apart from a term of the ridge penalty that is second order (inferred),
and which rule Z tolerates only if it is small against 4 MCSE (step 5; section 6.1). For these
two learners that is a theorem under assumptions 1 and 2 of Appendix A, and not something the
study can find false: in these designs P1 is a control of the driver (section 6.3). The reading
could fail for a learner whose weights depend on the outcomes, and the study runs no such
learner in these designs (section 10).

## 5. Arms

### 5.1 Fold geometries

Seventeen arms. `n` is 200, 500 or 1,000, and every block count divides every `n`. Only the
progressive arm has unequal blocks, at 20 folds and 500 rows: its 250 scored rows are cut as
`numpy.array_split` cuts them (`checks.py:281`), into ten blocks of 13 rows followed by ten of
12.

| Code | Layout | Rows scored at n = 200, 500, 1,000 |
|---|---|---|
| F5 | forward, 5 folds | 165, 415, 830 |
| F10 | forward, 10 folds | 180, 450, 900 |
| F20 | forward, 20 folds | 180, 460, 940 |
| P5, P10, P20 | progressive, 5, 10, 20 folds | 100, 250, 500 |
| R5, R10, R20 | reverse, 5, 10, 20 folds | all |
| T5, T10, T20 | two-sided, 5, 10, 20 folds | all |
| Tb10, Tb20 | two-sided with a buffer, 10, 20 folds | all |
| N10, N20 | neighbours-left-out, 10, 20 folds | all |
| IS | no split | all |

- **F, forward:** temporalcv's `TimeSeriesCrossValidator`, expanding, with no gap, which is
  the default fold layout of `TemporalPLRDML` (`dml_ts/dml/temporal_plr_dml.py:396-400`); five
  is its default number of folds (`:337`). Its test blocks have `floor(n/(K+1))` rows and end
  at the last row (`temporalcv/cv.py:1029-1059`); the scored rows above are from that code
  (ours, checked against the splitter in temporalcv 2.2.0). The arm is the layout, not the
  estimator as shipped (section 1).
- **P, progressive:** the second half of the rows in `K` blocks, each trained on all earlier
  rows: `make_splits("half")` of the archived checks (`checks.py:280-283`).
- **R, reverse:** `K` blocks of `n/K` rows; the first half of the blocks are trained on all
  later rows and the rest on all earlier rows. It is new and study-local. For even `K` it is
  the rule on which paper and code agree. In R5 the centre block is trained once on the rows
  of both sides, which is one reading of the paper and a choice of ours (section 3.3). The arm
  is the fold layout with the pooled slope; it is not the authors' estimator, and R10 and R20
  lie outside the range of `K` in which the paper presents the scheme as using more data
  (section 3.3).
- **T, two-sided:** each block is trained on every other row: `buffered_two_sided_splits` with
  no gap (`checks.py:225-258`).
- **Tb, two-sided with a buffer:** as T, less 6, 8 or 10 rows on each side of the block at
  `n` = 200, 500, 1,000. The three numbers are `ceil(n^(1/3))`, a choice of ours that grows
  with `n` and stays far below a block; the configuration fixes the numbers, not the formula.
- **N, neighbours-left-out:** each block is trained on every block but itself and its two
  neighbours: `make_splits("neighbours_out")` (`checks.py:284-290`). With blocks of `n/K`
  rows it is the buffer `k_T = T/K` of section 3.2 (ours, from `:240` there).
- **IS, no split:** one fit on all rows, scored on the same rows.
- The smallest training set of any fold has 20 rows (the first fold of F10 and of F20 at 200
  rows).

**What the repository's own text says about training on later rows.** The manuscript calls
two-sided training for nuisances "itself lookahead" (`chapters/chapter_05.tex:142-147`), and a
comment in the estimator calls training after a test fold "temporal leakage"
(`dml_ts/dml/temporal_plr_dml.py:409-413`). The mathematical review recorded this as a finding,
"Forward folds are defended by a forecasting argument"
(`docs/audits/2026-11-22_mathematical_review/README.md:21`), which is tracked as issue #53. P2a
and P4 predict, for a learner under assumptions 1 to 4 of Appendix A, to first order, that a
training row leaks the same before or after the scored row. If P2a and P4 hold, the reason those
passages give for forward folds does not hold for learners under Appendix A. They say nothing
about the estimator's defaults. Chapter 9 already uses two-sided buffered folds
(`chapters/chapter_09.tex:483`). This study changes neither passage; what follows for the text
is decided under issue #53.

### 5.2 The twin: the control that isolates the leak

Each draw comes with a **twin**: a second sample with the same controls, row for row, and
independent copies of every other innovation. For each arm and learner the study computes two
estimates on the same folds:

- `theta_hat`: the nuisances are trained on the training rows of the sample;
- `theta_twin`: the nuisances are trained on the same training rows *of the twin*, and the
  residuals are taken for the sample's scored rows.

The twin's nuisances have the law of the sample's but are independent of the scored rows'
disturbances. `D = theta_hat - theta_twin` is the paired difference of the two estimates on
one draw.

**The word "leak" has one meaning in this file:** the expectation of `D`. `D_bar` is its
estimate, the mean of `D` over replications. `q` is the value Appendix A predicts for it to
first order (step 4). The first sum of Appendix A, step 2, is called the leak's numerator.

The leak is what the training rows knew about the scored rows. The part of the bias that the
nuisances' own noise causes, which is the same with or without dependence between training and
scored rows, is in both estimates and cancels in the mean of `D` to first order: the two
estimates have different denominators (Appendix A, steps 3 and 4).

**What the twin's difference does not measure.** The twin has the sample's controls. Whatever
a geometry does to the estimate through the controls alone is therefore in both estimates and
is removed from `D`: for example a held-out block that is a covariate-shifted sample of a
persistent control, which is how the mathematical review reads the largest effect of geometry
on a bias in the archive (section 2.2; `review/README.md:222-223`). The leak is one part of the
effect of a geometry on the bias and not the whole of it. The biases of `theta_hat` and of
`theta_twin` are printed for every cell as description.

One twin serves every arm and learner of a draw. With the package's function this is one call
on the stacked `2n` rows, with the training indices shifted into the twin's half. The time
column that the local learner reads (section 5.3) holds the row's time in its own series, 0 to
`n - 1`, in both halves of the stack, and not the position in the stack. In D2 the sample and
its twin are both reversed, and the time column holds the time after the reversal.

### 5.3 Learners

- **`ridge`**: `get_nuisance_model("ridge", 0)`, which is `Ridge(alpha=1.0)`
  (`dml_ts/dml/_utils.py:58`), for both nuisances.
- **`tknn5` and `tknn20`, the temporally local positive control.** A study-local estimator:
  the same ridge, plus the mean of its training residuals over the `k` training rows nearest
  in time to the row being predicted (`k` = 5 or 20; nearest by absolute difference of row
  index, a tie going to the earlier row; in the no-split arm the row itself is one of the
  `k`). The row index reaches the learner as a third column that it uses for nothing else. Its
  footprint is known exactly: weight `1/k` on `k` named rows. It is the simplest learner with
  a known temporal footprint; whether any practical learner behaves like it is outside this
  study. No learner of the package receives a time index. **It is a control and not a
  recommendation**: Appendix A, step 4, predicts that its estimate is biased in D1 and D2
  under every geometry, the twin included.
- **`forest`**, in one small study: `get_nuisance_model("random_forest", 42)`, which is 100
  trees of depth 5 with at least 10 rows a leaf (`dml_ts/dml/_utils.py:62-68`).

### 5.4 The estimate and its scores

With `Yr` and `Tr` the residuals of the scored rows, the estimate is the pooled slope
`sum(Yr Tr) / sum(Tr^2)` and the score of a row is `(Yr - theta_hat Tr) Tr / mean(Tr^2)`, as in
`residual_slope` (`checks.py:308-319`); the package's scores have the same form
(`dml_ts/dml/temporal_plr_dml.py:584`). Their mean over the scored rows is exactly zero. The
average of the slopes of the single folds is recorded as `theta_fold_average`, as description.

### 5.5 Intervals

Seven intervals, each from the scores of `theta_hat`, each at the nominal 95%. `n_s` is the
number of scored rows.

1. **`lag0`**: `newey_west_se` with bandwidth 0; normal critical value.
2. **`default`**: the package's own call, `newey_west_se(scores, bandwidth="auto",
   kernel="bartlett")` (`dml_ts/dml/temporal_plr_dml.py:595-599`); normal critical value. In
   temporalcv 2.2.0 `"auto"` is `floor(n_s ** (1/3))` in floating point
   (`temporalcv/hac.py:355`), **which is 9 and not 10 at 1,000 scored rows**: the float cube
   root of 1,000 falls just below 10, as it does at every perfect cube from 64 to 1,728 (ours,
   computed). Every arm that scores exactly 1,000 rows (R, T, Tb, N and IS at `n` = 1,000) gets
   bandwidth 9. The interval is that variance call on this study's scores; it is not the
   estimator as shipped (section 1).
3. **`prewhitened`**: the same call with `prewhiten=True`. The bandwidth is then resolved on
   the whitened series of `n_s - 1` rows (`temporalcv/hac.py:140-142`, `:609-612`).
4. **`cosine_t`**: `cosine_long_run_variance` with `nu = max(2, floor(0.4 n_s^(2/3)))` terms
   (`checks.py:116-159`) and the critical value of Student's t on `nu` degrees of freedom
   (section 3.4, equation (4)). The formula is evaluated in floating point, as
   `0.4 * n_s ** (2/3)`. **At 1,000 scored rows that gives 39 and not 40:** the float value is
   39.99999999999999 where the exact one is 40 (ours, computed). The configuration pins `nu`
   by value.
5. **`fixed_b`**: Bartlett weights with `S = ceil(1.3 sqrt(n_s))` (section 3.4, equation (3)),
   which is temporalcv's `bandwidth = S - 1`, and the critical value at `b = S/n_s` by linear
   interpolation in the 97.5% row of Table I as read in section 3.4. The same standard error
   with the recalled cubic is reported beside it as `fixed_b_cubic`, as description.
6. **`nw94_pooled`**: Bartlett weights with the bandwidth of section 3.1, without
   prewhitening: `n_lag = floor(4 (T/100)^(2/9))`, `sigma_j = (1/T) sum_{t>j} psi_t psi_{t-j}`
   with no centring, `s1`, `s0` and `gamma` as on journal page 634, `m = floor(gamma T^(1/3))`,
   with `T = n_s`; `m` is capped at `T - 1` and is 0 if `s0` is 0 (the two caps are ours).
   Normal critical value. A study-local helper with a test against a hand-worked answer. **It
   is not the procedure Newey and West recommend**, which includes prewhitening (section 3.1).
7. **`nw94_per_fold`**: the variance of section 3.2 applied to the scores of this estimate
   (ours): `V_i` for each fold from its own rows, centred at nothing further, with the bandwidth
   of item 6 chosen **fold by fold** on the fold's own scores (`T = |T_i|`), and
   `V = sum_i (|T_i|/n_s) V_i`; the standard error is `sqrt(V/n_s)`; normal critical value. For
   the no-split arm it is item 6. **The choice fold by fold departs from the paper**, whose
   theorem uses one bandwidth for every fold, a function of the full sample size (section 3.2).
   The same variance at the *pooled* bandwidth of item 6, one bandwidth for every fold chosen on
   all scored rows, is computed as `per_fold_pooled_bandwidth`. It separates the products lost
   at fold boundaries from the choice of bandwidth; P10a reads it (section 6.3), and elsewhere
   it is description. **Neither is the interval of Ballinari and Wehrli** (section 3.2).

**The bandwidth each arm uses** follows from its scored rows (ours, read back from temporalcv
2.2.0 on a series of each length; `S`, `nu` and `n_lag` evaluated in floating point):

| Scored rows | Arms | `default` | `prewhitened` | `S`; `b`; Table I value | `nu` | `n_lag` |
|---|---|---|---|---|---|---|
| 100 | P at 200 | 4 | 4 | 13; 0.1300; 2.3255 | 8 | 4 |
| 165 | F5 at 200 | 5 | 5 | 17; 0.1030; 2.2442 | 12 | 4 |
| 180 | F10, F20 at 200 | 5 | 5 | 18; 0.1000; 2.2350 | 12 | 4 |
| 200 | the others at 200 | 5 | 5 | 19; 0.0950; 2.2210 | 13 | 4 |
| 250 | P at 500 | 6 | 6 | 21; 0.0840; 2.1902 | 15 | 4 |
| 415 | F5 at 500 | 7 | 7 | 27; 0.0651; 2.1387 | 22 | 5 |
| 450 | F10 at 500 | 7 | 7 | 28; 0.0622; 2.1310 | 23 | 5 |
| 460 | F20 at 500 | 7 | 7 | 28; 0.0609; 2.1273 | 23 | 5 |
| 500 | the others at 500; P at 1,000 | 7 | 7 | 30; 0.0600; 2.1250 | 25 | 5 |
| 830 | F5 at 1,000 | 9 | 9 | 38; 0.0458; 2.0873 | 35 | 6 |
| 900 | F10 at 1,000 | 9 | 9 | 39; 0.0433; 2.0808 | 37 | 6 |
| 940 | F20 at 1,000 | 9 | 9 | 40; 0.0426; 2.0788 | 38 | 6 |
| 1,000 | the others at 1,000 | 9 | 9 | 42; 0.0420; 2.0773 | 39 | 6 |

**The driver reads each bandwidth back from the result of the call** (`HACResult.bandwidth`,
`temporalcv/hac.py:624`) and writes it in the row; it does not recompute it. A test compares
the bandwidths in the draws with this table. The configuration pins `S`, `nu` and the pooled
`n_lag` by value for each number of scored rows, as it pins the automatic bandwidth, and the
same test compares them. The bandwidths of items 6 and 7 depend on the data and are written in
the row as well; the `n_lag` of item 7 follows from the formula at each fold's size.

### 5.6 The three studies

- **Study A, the grid.** 9 designs, 3 sizes, the learners `ridge`, `tknn5` and `tknn20`, 17
  arms, 1,000 replications: 1,377,000 rows. Each row holds `theta_hat`, `theta_twin`,
  `theta_fold_average` and the seven intervals.
- **Study B, the size of the leak.** Designs D1(0), D1(0.8), D1(0.95) and D2; 200 and 500
  rows; `tknn5`; the arms F20, P20, R20, T20, Tb20 and N20; 10,000 replications: 480,000 rows,
  each with `theta_hat` and `theta_twin` and no interval. It exists because the leak is small
  beside the noise of the paired difference: at 1,000 replications the leaks of `tknn5` in the
  grid at 1,000 rows and `rho` = 0.8 are forecast at 0.0 to 7.2 Monte Carlo standard errors
  over the cross-fitted arms, and at 0.5 to 7.2 over the twelve arms without a buffer (section
  6.2), too few for a rule about their size.
- **Study F, the forest cell.** Designs D1(0.8), D1(0.95) and D2; 500 rows; `forest`; the arms
  F5, F10, P10, R10, T10 and N10; 500 replications: 9,000 rows, as in Study A.

Every replication of a study, design and size takes three independent streams from
`numpy.random.SeedSequence([master_seed, study, design, n, replication]).spawn(3)`: the
controls, the sample's other innovations, and the twin's. The entries are integers: `study` is
1, 2 or 3 for A, B and F; `design` is 0 to 8 in the order of the configuration's `designs` (D0,
D1(0), D1(0.8), D1(0.95), D2, D3(0.8), D3(0.95), D4, D5); `n` is the number of rows; and
`replication` counts from 0. D2 has the design code 4 and therefore its own stream: its draws
are independent of those of D1(0.8), which the rule of P4 assumes. Arms and learners share the
draw.

## 6. Confirmatory predictions

### 6.1 The rules, their kinds and their error rates

For a cell (a design, size, learner and arm) with `R` replications read: `D_bar` is the mean of
`D`; `SD(D)` is the standard deviation of `D`; `MCSE`, the Monte Carlo standard error of a mean,
is `SD(D) / sqrt(R)` for `D_bar`, and the same expression for any other mean a rule reads; and
`SD` is the standard deviation of `theta_hat`. Each is a sample standard deviation (`ddof` = 1)
over the replications the rule reads (section 11 says which). A forecast of `SD` or of `SD(D)`
is inferred (Appendix A, the forecasts of noise).

- **Z, no leak detected:** `|D_bar| <= max(4 MCSE, 0.02 SD)`. Z is a consistency check. A pass
  says that no leak larger than the cell's 4 MCSE, or than 0.02 SD where that is larger, was
  detected; its tightness is the 4 MCSE, which the report prints beside the result.
- **M, immaterial,** with three outcomes. The cell is **shown immaterial** if
  `|D_bar| + 4 MCSE <= 0.05 SD`, **shown material** if `|D_bar| - 4 MCSE > 0.05 SD`, and
  **undetermined** otherwise. A prediction of immateriality holds in a cell only when the cell
  is shown immaterial, and fails when it is shown material. "Undetermined" is reported as such
  and counts neither way.
- **S, negative:** `D_bar < -4 MCSE`.
- **V, value:** `|Q_bar - q| <= 4 MCSE(Q) + 0.20 |q|`, for a mean `Q_bar` and the value `q`
  that Appendix A predicts for it. The 20% is the allowance for what first order drops
  (Appendix A, step 6). One of the three dropped parts, the ridge part of the local learner,
  was evaluated before the freeze, with the approximate weights of step 7 (ours): it changes the
  leak by 0.6% to 8.3% and lowers the twin's bias in the cells of P8 by 2% to 16%, so that in
  the worst cell of P8 the 20% leaves about 4% of `q` for the two parts that were not computed.
- **C, not shown miscalibrated:** the interval covers in 922 to 973 of the 1,000 attempted fits,
  both ends included.
- **U, under-covering:** the intervals that cover, plus the failed ones, number fewer than 922
  of the 1,000 attempted fits. P9c uses sharper thresholds in the same form.

**Three thresholds of materiality.** The rules use three shares of `SD`: 0.02 (rule Z), 0.05
(rule M) and 0.10 (section 7). They answer different questions: Z and M are about the leak of
one arm, and section 7 about the difference between two arms. A number between 0.05 and 0.10 SD
is material for M and not for section 7; the report says which question a number answers.

**Kinds.** Every rule of this section has one of seven kinds, which say what its failure would
mean.

- **Control of the driver.** Appendix A makes the prediction exact, and not first order, for the
  learners of the cell, so that the rule fails only by chance, at the rates below, or through a
  defect of the driver. These are the 255 rules of P1. P5 at `rho` = 0 is not one: its
  prediction holds to first order only (P5).
- **Replicate in law.** The cell has the same law as another cell that a rule also reads, so
  that a failure in one and not in the other points to the driver or to chance. These are the
  cells of D2 on the arms whose layout is unchanged when the rows are reversed (R, T, Tb, N and
  IS): D2 is a draw of D1(0.8) reversed, twin included (section 4). The law is the same exactly
  only for `ridge`. For the local learners a tie goes to the earlier row, and reversing the rows
  makes the earlier row the later one, so the two laws differ slightly, although Appendix A's
  values are the same either way (ours); the forest's random draws likewise fall on other rows.
  A failure in both cells is read as the original cell's kind says; a failure in one cell only
  points to the driver, to chance or, for the local learners and the forest, to that difference
  in law. In all 38 rules: P2a 4, P2b 6, P4 4 (R20 and T20, where the two cells that the rule
  compares have one law), P6a 10, P6b 3, P7 3 and P8 8.
- **Positive control.** P9a (15 rules): intervals expected to cover near nominal in the white
  null; with these three intervals the archived neighbour covered in 0.9425 to 0.9455
  (`review/summary.csv:326`). A failure says that the intervals or the driver are wrong.
- **Restated from the archive.** P9c (10 rules): seen already on four of its five geometries
  (section 2.2).
- **Arithmetical sign.** P10a (12 rules): at a common bandwidth the sign follows from dropping
  products that are positive in expectation.
- **Forecast, not derived.** The prediction rests on a forecast that Appendix A does not derive:
  the expected ridge weights of step 7, an approximation (P6a 54, P6b 9); an extrapolation to a
  learner outside the derivation (P7 15); a reading of ours about fitted nuisances (P9b 10); or
  the behaviour of two estimators under a data-dependent bandwidth, which was not derived (P10b
  6). In all 94 rules. **A failed forecast is reported as the forecast failing; it says nothing
  about Appendix A.**
- **At risk.** The other 106 rules, which the derivation could fail: P2a 24, P2b 18, P3 20, P4
  4, P5 12 and P8 28. They are fewer independent tests than their number: in the 20 cells of D1
  that P2a and P3 share, a pass of P3 implies a pass of P2a wherever the realised `|q| / MCSE`
  is above 10, which the forecasts put at every cell but one (D1(0), 200 rows, R20, at 9.9).

Section 7 adds 95 rules: the 94 rules of `ridge`, forecast, not derived, and the registered
counterexample, at risk.

**How failures are read.**

- A failed control of the driver, or a failed replicate, stops the interpretation of what it
  touches until it is explained, and it is reported first.
- A failed at-risk rule is reported as the derivation failing in that cell, with no appeal to
  chance, and a failed forecast as the forecast failing. The error rates below say how unlikely
  a failure by chance is; they excuse none.
- **Support.** The derivation is **supported** if and only if every at-risk rule of P2a, P2b,
  P3, P4, P5 and P8 passes (106 rules), no failed control or replicate that touches their cells
  is unexplained, and none of their cells is unreadable. It is **not supported** if one of those
  rules fails in a readable cell that no unexplained failure of a control or replicate touches;
  the report names the failed rules. Otherwise it is **not decided**, and the report names the
  unreadable cells and the unexplained failures. An unreadable cell fails its rules (section 1)
  but leaves the support not decided. There is no pass mark of `k` out of `n`.
- **The registered counterexample of section 7 is not in this set.** It is the test of H that
  section 7 registers, and its rule asks for more than a sign: the difference must exceed 0.10
  of `SD`, a line that the forecasts (inferred) put at 4.8 paired MCSE against a forecast
  difference of 11.1 of them. At its own forecast it fails by chance with probability about
  1e-10; at 0.6 of the forecast with about 0.03, and at half of it with about 0.22. It is
  reported on its own.
- **Immateriality read as a whole.** For P6a, P7 and the `ridge` rules of section 7 the report
  also reads the prediction as a whole: it holds if every cell is shown immaterial, fails if any
  cell is shown material, and is not decided otherwise. The report gives the three counts.
- The rules of one study, design and size read the same draws, so their failures are not
  independent. Failures within one study, design and size are reported together, as one event.
  The 530 rules of section 6 read 32 such groups (21 in Study A, 8 in B, 3 in F); with the 95
  rules of section 7, 38.
- An unreadable cell (section 1) fails the rules of this section that read it, and is reported
  as unreadable.

**Error rates**, recomputed for this file with scipy (ours). Those of Z, M, S and V rest on the
normal approximation to a mean of at least 500 paired differences; those of C and U are exact
binomial sums. P7, P10a and P10b have none, and their entries say why.

- A mean whose expectation is at the centre of a 4-MCSE band falls outside it with probability
  6.33e-5 (two-sided; 3.17e-5 one-sided). This bounds the chance that Z or V fails when its
  prediction holds exactly. For Z in P1, whose prediction holds up to the second-order term of
  Appendix A, step 5, the bound needs that term to be small against 4 MCSE (inferred): where 4
  MCSE is the larger threshold of Z, as in the cells of the local learners, a term of 1 MCSE
  raises the rate of a rule to 1.3e-3.
- **What Z misses.** Where 4 MCSE is the larger threshold, a true leak of 4 MCSE passes with
  probability 0.50, one of 5.28 MCSE with 0.10, one of 6 MCSE with 0.023. The floor of 0.02 SD
  binds only where SD(D) is below 0.16 of `SD` at 1,000 replications. The forecasts of SD(D)
  (inferred) are about 0.07 of `SD` for `ridge` without a split at 1,000 rows (0.09 at 500 and
  0.16 at 200), and about `SD` itself for `tknn5` on T20 in D1(0.8) at 1,000 rows, where 4 MCSE
  is then about 0.13 SD.
- **M.** When the truth is immaterial, the rule shows it material with probability at most
  6.33e-5; when the truth is material, it shows it immaterial with probability at most 3.17e-5.
  The price is "undetermined". The rule can show immateriality only where 4 MCSE is below
  0.05 SD, that is where SD(D) is at most 0.40 of `SD` at 1,000 replications and 0.28 at 500.
  With a true leak of 0.022 SD, the largest forecast of P6a, it does so with probability one
  half or more only if SD(D) is at most 0.22 of `SD`.
- **What S needs.** A true leak of 5 MCSE fails S with probability 0.159, one of 6 MCSE with
  0.023, one of 7 MCSE with 0.0013. A true leak of zero passes S with probability 3.17e-5.
- **What V can tell apart**, with `z0 = |q| / MCSE`: a truth of zero or of `2q` passes with
  probability 0.21 at `z0` = 6 and 3.2e-5 at `z0` = 10. A truth of `0.5q` or `1.5q` passes
  with 0.84 at `z0` = 10, 0.14 at 17, below 1e-6 at 30. A truth of `0.7q` or `1.3q` passes with
  0.99 at `z0` = 17, 0.84 at 30 and 0.16 at 50.
- **C.** An interval that covers in exactly 95% fails it with probability 0.00016 (0.00006
  below, 0.00010 above). It passes a true coverage of 0.94 with probability 0.991, 0.93 with
  0.854, 0.92 with 0.437, 0.91 with 0.100 and 0.90 with 0.0099; and one of 0.96 with 0.989, 0.97
  with 0.736 and 0.98 with 0.076. It passes with probability 0.95 or more only between 0.935 and
  0.964, and with probability one half at 0.921 and at 0.973. **A pass says that the coverage
  was not shown to lie outside roughly 92% to 97%, and nothing finer**: at 1,000 replications a
  coverage has a standard error of 0.7 points. That is why the rule is named "not shown
  miscalibrated" and not "calibrated". A narrower band of 930 to 967 would fail an interval that
  truly covers in 95% with probability 0.0060 and one that covers in 94% with 0.084, which over
  the 25 rules of C would make a failure by chance likely (0.89) at a true coverage of 94%.
- **U.** An interval that truly covers in 95% passes it with probability 0.00006, one that
  covers in 91% with 0.90, one that covers in 90% with 0.990. The rates of the thresholds of
  P9c are in P9c.

### 6.2 Forecasts of the leak (ours and inferred)

Appendix A gives the leak of the local learner as a sum over the fold layout. Evaluated for
`tknn5` (ours; the mean), with the forecast of `|q| / MCSE` at the cell's replications
(inferred; it treats the disturbances as white when it forecasts the noise):

| Cell | F | P | R | T | Tb | N |
|---|---|---|---|---|---|---|
| D1(0.8), 200 rows, 20 folds: leak | -0.0259 | -0.0364 | -0.0240 | -0.0360 | -0.0093 | -0.0037 |
| the same: forecast at 10,000 | 34 | 40 | 33 | 50 | 14 | 5 |
| D1(0.8), 500 rows, 20 folds: leak | -0.0116 | -0.0202 | -0.0107 | -0.0193 | -0.0032 | -0.0001 |
| the same: forecast at 10,000 | 19 | 29 | 17 | 38 | 6 | 0.1 |
| D1(0.8), 1,000 rows, 20 folds: leak | -0.0057 | -0.0107 | -0.0053 | -0.0101 | -0.0011 | 0.0000 |
| the same: forecast at 1,000 | 3.2 | 5.5 | 3.0 | 7.2 | 0.8 | 0.0 |
| D1(0.8), 1,000 rows, 10 folds: leak | -0.0030 | -0.0053 | -0.0027 | -0.0048 | -0.0005 | 0.0000 |
| the same: forecast at 1,000 | 1.2 | 2.1 | 1.1 | 2.5 | 0.3 | 0.0 |

The last four lines are why Study B exists. In the same designs the twin's own bias, which the
leak is measured against, is forecast at +0.022 to +0.026 for `tknn5` at `rho` = 0.8, +0.048
to +0.053 at `rho` = 0 and +0.007 to +0.008 at `rho` = 0.95 (ours; Appendix A, step 4). The
values the rules use are in the configuration.

### 6.3 The predictions

Each entry states the prediction, its kind (section 6.1), the cells it reads, its rule and the
number of rules.

- **P1. At 1,000 rows, for a learner under assumptions 1 and 2 of Appendix A (`ridge` and
  the local learners): no leak detected where the cross-covariance is zero**, the
  irreversible design and the randomized one included.
  *Kind:* control of the driver (255). *Cells:* Study A; D0, D3(0.8), D3(0.95), D4 and D5;
  1,000 rows; the three learners; all 17 arms. *Rule:* Z. *Rules:* 255.
  For these learners, which meet assumptions 1 and 2 of Appendix A, the prediction is exact and
  not first order (Appendix A, step 5): with `e` independent of `v` and of the controls, both
  estimates are unbiased apart from a term of the ridge penalty. That term enters both
  estimates, but not with equal expectation, because their denominators differ; it is second
  order (inferred), and the rates of rule Z hold only if it is small against 4 MCSE (section
  6.1). P1 tests the driver; that the condition of section 3.3 is not necessary for these
  learners is Appendix A's claim, not the study's. It says nothing about a forest or any learner
  whose weights depend on the outcomes, and the study runs none in these designs (section 10).
  Nor does it say anything about the reverse cross-fitting paper's design with persistent
  idiosyncratic errors in a dynamic factor model, which that paper calls its most adverse case
  (`ciganovic2026dmltimeseries/main.tex:622-624`). The union bound on a failure by chance among
  the 255 rules is 0.02, under the same condition.
- **P2a. For the local learner, a negative leak, forward folds included, when the treatment
  responds to past outcome shocks, and in the mirror.** *Kind:* at risk (24); replicate (4: D2
  on R20 and T20). *Cells:* Study B; D1(0.8), D1(0.95) and D2 at 200 and 500 rows, D1(0) at 200
  rows; F20, P20, R20, T20. *Rule:* S. *Rules:* 28.
  The forecasts of `|q| / MCSE` are 9.9 to 50 (inferred). The forward and progressive arms are
  in it because, for a learner under assumptions 1 to 4, to first order, the leak of a training
  row is the same on either side of the scored row (Appendix A, consequence 2): in D1 forward
  folds leak through the outcome's nuisance. **This is the prediction that says forward folds
  are not safe by construction, for such a learner in a design like D1, whose treatment responds
  to past outcome errors that the learners do not see.** It is no statement against the reason
  Lewis and Syrgkanis give for forward fitting: D1 is built outside the setting in which they
  argue for it (section 3.4). D1(0) at 500 rows is left out of the rule: its forecasts are 4.8
  to 10.9.
- **P2b. For the local learners, a negative leak without a split.** *Kind:* at risk (18);
  replicate (6: D2). *Cells:* Study A; D1(0), D1(0.8), D1(0.95) and D2; the three sizes;
  `tknn5` and `tknn20`; IS. *Rule:* S. *Rules:* 24.
  Forecasts 9.9 to 210 (inferred), with each estimate over its own expected denominator
  (Appendix A, the forecasts of noise).
- **P3. For the local learner, the leak has the size the boundary sum gives, geometry by
  geometry.** *Kind:* at risk (20). *Cells:* Study B; D1(0.8) and D1(0.95) at 200 and 500 rows,
  D1(0) at 200 rows; F20, P20, R20, T20. *Rule:* V on `D`, with the values of the
  configuration. *Rules:* 20.
  The forecasts of `z0` are 9.9 to 50 (inferred). By section 6.1 the rule tells a leak of half
  or of one and a half times the predicted size from the predicted one in the seventeen cells
  above 17, and a leak 30% off only in the one cell at 50. The three cells at or below 17 are
  D1(0) at 200 rows with R20 (9.9), F20 (10.8) and P20 (16.3). **It is a test of order of
  magnitude, not of the second digit.** The ratios between geometries follow from the same
  numbers, and no rule reads them: at 500 rows and `rho` = 0.8 the reverse leak is 0.92 of the
  forward one, the two-sided 1.67 times and the progressive 1.74 times.
- **P4. For a learner under assumptions 1 to 4 of Appendix A, to first order, the leak has no
  direction: the mirror leaks as its original does.** *Kind:* at risk (4: F20 and P20);
  replicate (4: R20 and T20, whose layouts are unchanged by the reversal, so that the two cells
  of the rule have one law). *Cells:* Study B; D2 against D1(0.8); 200 and 500 rows; F20, P20,
  R20, T20; `tknn5`.
  *Rule:* with `d1` and `d2` the two means and `q` their common predicted value,
  `|d2 - d1| <= 4 sqrt(MCSE1^2 + MCSE2^2) + 0.10 |q|`. *Rules:* 8.
  If the mirror did not leak under forward folds at all, the rule would fail with probability
  above 0.999 in the cell with the weakest forecast (inferred). The rule treats the two means as
  independent, which the separate streams of D2 and D1(0.8) make them (section 5.6).
- **P5. For the local learner, a buffer of `b` rows reduces the leak to the predicted level,
  near `rho^b` times the unbuffered leak, and removes it at `rho` = 0.** *Kind:* at risk (12).
  *Cells:* Study B; D1(0), D1(0.8) and D1(0.95); 200 and 500 rows; Tb20 and N20. *Rule:* V on
  `D`, with the values of the configuration. *Rules:* 12.
  At `rho` = 0 the predicted values are zero, and V is then `|D_bar| <= 4 MCSE`. That holds to
  first order only (ours): D1(0) is 1-dependent (`v_t = u_t + 0.5 e_{t-1}`) and every buffer of
  P5 is at least 6 rows, so that fold by fold the sample's training rows are independent of its
  scored rows, the sample and the twin have the same law, and `E[N] = E[N']` and
  `E[sum Tr^2] = E[sum Tr'^2]` hold exactly; but the pooled slope is a ratio whose numerator and
  denominator share rows across folds in the sample and not in the twin, so `E[D] = 0` holds to
  first order and not exactly. The exact sums give these ratios to the unbuffered two-sided arm,
  each 0.2% to 5.8% below `rho^b`, that is within 6% of it: 0.26 and 0.17 for Tb20 at 200 and
  500 rows with `rho` = 0.8, and 0.10 and 0.004 for N20; 0.73 and 0.66, and 0.59 and 0.27, with
  `rho` = 0.95 (ours). If the buffer did nothing, eleven of the twelve rules would fail with
  probability 0.93 or more (inferred). The twelfth, Tb20 at 200 rows and `rho` = 0.95, cannot
  tell: six rows are predicted to remove only a quarter of that leak. **In four cells a complete
  removal could pass V as the predicted level:** a leak of zero would pass V with probability
  1.00 for N20 at 500 rows and 0.46 at 200 rows with `rho` = 0.8, 0.15 for Tb20 at 500 rows with
  `rho` = 0.8, and 0.05 for N20 at 500 rows with `rho` = 0.95 (inferred, from the forecasts of
  `z0`). In those cells a pass shows that the buffer removed most of the leak, not that it left
  `rho^b` of it.
- **P6a. At 1,000 rows, the `ridge` leak is immaterial under every cross-fitted arm.** *Kind:*
  forecast, not derived (54); replicate (10: D2 on the ten cross-fitted arms whose layout is
  unchanged by the reversal). *Cells:* Study A; D1(0), D1(0.8), D1(0.95) and D2; 1,000 rows;
  `ridge`; the 16 cross-fitted arms. *Rule:* M. *Rules:* 64.
  The largest forecast is 0.022 SD (F20, `rho` = 0.95; ours, with the expected ridge weights of
  Appendix A, step 7). At 500 rows the same forecast is 0.042 SD and at 200 rows 0.08 SD; those
  cells are description. Rule M can show immateriality here only where SD(D) is at most 0.40 of
  `SD` (section 6.1). This file has no forecast of SD(D) for the cross-fitted `ridge` arms; the
  one it has, for `ridge` without a split, is about 0.07 of `SD` at 1,000 rows (inferred, from
  the forecasts of P6b). **Restated in part:** the archived ridge runs found no bias from
  two-sided training under feedback, its absolute value at most 0.003 above that of forward
  folds, on forward, second-half, two-sided and neighbours-left-out folds at up to 500 rows
  (section 2.2). New here are the twin, reverse folds, twenty folds and 1,000 rows.
- **P6b. Without a split the `ridge` leak is negative.** *Kind:* forecast, not derived (9);
  replicate (3: D2). *Cells:* Study A; the same designs; the three sizes; `ridge`; IS. *Rule:*
  S. *Rules:* 12.
  Forecasts -0.0105 to -0.0013, with `|q| / MCSE` of 17 to 36 (ours and inferred). No value is
  tested: the ridge weights are known in expectation only.
- **P7. At 500 rows, in D1(0.8), D1(0.95) and D2, for one forest at five and ten folds: the
  forest's leak is immaterial.** *Kind:* forecast, not derived (15); replicate (3: D2 on R10,
  T10 and N10, up to where the forest's random draws fall). *Cells:* Study F; all 18 cells.
  *Rule:* M. *Rules:* 18.
  **P7 is an extrapolation, and it has no error rate.** Appendix A does not cover a learner whose
  weights depend on the outcomes or whose two nuisances use different weights. The forecast
  (inferred) is that a forest of the controls alone puts about a tenth of the local learner's
  weight on temporally adjacent rows. No forecast of SD(D) exists for the forest. At 500
  replications rule M can show immateriality only where SD(D) is at most 0.28 of `SD`, and how
  often a cell of P7 will end "undetermined" is unknown. The bound of section 6.1 on showing an
  immaterial leak material holds for P7 as for every rule M; what is missing is any forecast
  that the forest's leak is in fact immaterial.
- **P8. The local learner's estimate is biased under every geometry, by the product term.**
  *Kind:* at risk (28); replicate (8: D2 on R20, T20, Tb20 and N20). *Cells:* Study B; D1(0),
  D1(0.8) and D2; 200 and 500 rows; all six arms. *Rule:* V on `theta_twin - 1`, with the values
  of the configuration (+0.022 to +0.053). *Rules:* 36.
  The forecasts of `z0`, with the standard deviation of `theta_twin`, are 25.6 to 112
  (inferred). D1(0.95), where the values are +0.007 to +0.008 and the forecasts of `z0` are 7.5
  to 14.6, is description. The values are those of the local learner's own weights (Appendix A,
  step 6). With its ridge part put back, with the expected weights of step 7 (an
  approximation), the twin's bias in these cells falls by 2% to 16%: 16.0% for F20 at 200 rows
  in D1(0.8) and 11.9% in D1(0), and 9% to 10% for N20, R20 and Tb20 at 200 rows. Rule V's 20%
  covers that with about 4% of `q` to spare in the worst cell.
- **P9a. At 1,000 rows, in the white null, with `ridge`: `lag0`, `default` and `cosine_t` are
  not shown miscalibrated on five geometries.** *Kind:* positive control (15). *Cells:* Study A;
  D0; 1,000 rows; `ridge`; F5, P10, R10, T10, N10. *Rule:* C. *Rules:* 15.
  The archived neighbour (white residuals, forward folds, 415 scored rows) covered in 0.943,
  0.943 and 0.946 (section 2.1).
- **P9b. At 1,000 rows, with uncorrelated scores and dependent data, with `ridge`: `lag0` is not
  shown miscalibrated on five geometries.** *Kind:* forecast, not derived (10). *Cells:* Study
  A; D4 and D5; 1,000 rows; `ridge`; the same five arms. *Rule:* C on `lag0`. *Rules:* 10.
  **Restated in part, and blind to a shortfall of two points.** The archived rows of D5's kind,
  with the outcome's error AR(1) at 0.8 (D5 has 0.95) and the treatment's residual white,
  covered at lag zero in 0.935 to 0.937 on forward folds and on two-sided folds with a gap of 2,
  at 200 and 500 rows (`review/summary.csv:266-267`, `:270-271`), and the paired study's check
  with the true nuisances found the variance multiplier of that case to be 1 (section 2.2). A
  true coverage of 0.93 passes rule C with probability 0.85, so a pass of P9b does not tell such
  a shortfall from none. The mirror of D5, with the treatment's residual AR(1) at 0.95 and the
  outcome's error white, covered in 0.926 with fitted nuisances and in 0.944 with the true ones,
  on forward folds at 415 scored rows (`review/summary.csv:332-333`, section 2.1). I read that
  gap as the error of a fitted nuisance that is common to a whole fold and is larger where the
  training set is short; this reading is ours, it is not derived in Appendix A, and the forecast
  from it is inferred: a coverage of 0.935 to 0.94 for F5 at 1,000 rows, which rule C passes
  with probability 0.96 to 0.99, and one nearer 0.95 for the four arms whose training sets have
  500 rows or more. At that forecast the chance that at least one of the ten rules fails is
  about 0.02 to 0.09, with F5 at 0.935 to 0.94 and the other arms at 0.945 to 0.95 (exact
  binomial sums for each rule, combined as if the rules were independent; the union bound gives
  0.02 to 0.10). `default` and `cosine_t` in these two designs are description: in the mirror
  cell `default` covered in 0.914.
- **P9c. At 1,000 rows, with persistent scores, with `ridge`: `lag0` and `default` under-cover
  on five geometries, `lag0` in fewer than 500 of 1,000 and `default` in fewer than 850.**
  *Kind:* restated from the archive (10). *Cells:* Study A; D3(0.95); 1,000 rows; `ridge`; the
  same five arms. *Rule:* U, with the threshold 500 for `lag0` and 850 for `default`; a failed
  fit or interval counts as covering. *Rules:* 10.
  **Restated.** Seen on forward folds at 415 scored rows, 0.301 and 0.641 (section 2.1), and,
  with both residuals AR(1) at 0.95 and current controls, on forward, second-half, two-sided and
  neighbours-left-out folds at up to 500 rows: at 500 rows `lag0` covered in 0.22 to 0.30 and
  `default` in 0.53 to 0.63 (`E3_incomplete_rho95`, section 2.2). New here are reverse folds,
  ten folds for the progressive and two-sided arms, 1,000 rows and persistent controls. The
  prediction is that no geometry repairs an interval whose bandwidth is too short for the
  scores. The arithmetic (ours; for scores that are the product of the two true residuals, and
  for the mean of the variance estimate only) gives `lag0` a standard error of 0.23 of the true
  one at 1,000 scored rows, with which a normal interval would cover in about 34%, and
  `default` one of 0.61, about 77%; at 500 scored rows `default` gets 0.55, about 72%. At `rho`
  = 0.8 it gives `default` 0.850 at 500 scored rows, 0.881 at 1,000 and 0.798 at 200, and a
  normal interval would cover in 90.4% at 500. The archived runs found less at 415 scored rows,
  0.641 and 0.873: the arithmetic leaves out the noise of the variance estimate. **The two
  thresholds were set after the archived rows had been read** (section 11). By exact binomial
  sums, "fewer than 500" passes a true coverage of 0.45 with probability 0.999, 0.47 with 0.97,
  0.50 with 0.49 and 0.53 with 0.03; "fewer than 850" passes 0.80 with probability 0.99997,
  0.83 with 0.95, 0.85 with 0.48 and 0.87 with 0.03. The other five intervals in D3(0.95), and
  all seven in D3(0.8), are description.
- **P10a. At the pooled bandwidth, the per-fold standard error is below the pooled one when
  scores persist.** *Kind:* arithmetical sign (12). *Cells:* Study A; D3(0.8) and D3(0.95); 200
  and 500 rows; `ridge`; T20, R20, N20. *Rule:* the mean over replications of
  `se(per_fold_pooled_bandwidth) - se(nw94_pooled)` is below minus four of its Monte Carlo
  standard errors. *Rules:* 12.
  At a common bandwidth the per-fold variance is the pooled one minus the products that cross
  the `K - 1` boundaries, which are positive in expectation when the scores persist (ours). The
  two standard errors of the rule share the bandwidth of `nw94_pooled`, so the rule reads that
  identity. At the bandwidth of `default` the forecast is a standard error 3% to 9% lower in
  these cells; its size at the bandwidth of `nw94_pooled`, which depends on the data, was not
  forecast. No error rate is attached: the Monte Carlo standard error of the difference was not
  forecast. The same difference for `nw94_per_fold`, whose bandwidth is chosen fold by fold
  (section 5.5), is description. The mechanism is ours; Ballinari and Wehrli explain the
  downward bias they report for their own variance by another (section 3.2).
- **P10b. The two agree when scores are uncorrelated.** *Kind:* forecast, not derived (6).
  *Cells:* Study A; D0 and D5; 1,000 rows; `ridge`; T10, R10, N10. *Rule:*
  `|mean se(nw94_per_fold) / mean se(nw94_pooled) - 1| <= 0.05`. *Rules:* 6.
  No error rate is attached: the bias of either estimator under a data-dependent bandwidth was
  not derived.

**Section 6 has 530 rules: 255 controls of the driver, 38 replicates in law, 15 positive
controls, 10 restated, 12 arithmetical signs, 94 forecasts, not derived, and 106 at risk.** With
the 95 rules of section 7 (94 forecasts and one at risk) there are 625, 107 of them at risk. The
union bounds below assume that every prediction holds, exactly where it is exact and at its
forecast where it is a forecast. Each is quoted to one digit.

- Over the 255 controls of the driver, all in P1, the bound on a failure by chance is 0.02, if
  the second-order term of Appendix A, step 5, is small against 4 MCSE in every cell (inferred;
  section 6.1).
- Over the 413 rules with a 4-MCSE band (P1, P3, P4, P5, P6a, P7 and P8) it is 0.03. That
  assumes that each truth lies within what its rule allows: zero for Z, with the second-order
  term of P1 small against 4 MCSE; within 20% of `q` for V; no difference for P4; at most 0.05
  SD for M. For V that needs the terms that step 6 of Appendix A drops to stay within 20% of
  `q`: the part that was evaluated uses up to 16%, and the other two were not computed. For P7
  no forecast supports it.
- The bound omits the 64 rules of rule S, whose rate of false failure depends on forecasts of
  MCSE that are inferred. At the smallest of those forecasts, about 9.9 MCSE (P2b, `tknn5`,
  D1(0.95), 200 rows; P2a, D1(0), R20, at 9.94), a true leak equal to its forecast fails S with
  probability about 2e-9; were the forecast 1.5 times too large (6.6 MCSE), with about 0.005.
- Over the 106 rules that decide whether the derivation is supported, with every truth at its
  forecast, the bound is about 0.004: 64 rules with a 4-MCSE band at 6.33e-5 each, and 42 rules
  S at about 2e-9 or less each.
- A normal tail at four standard errors is optimistic for the mean of skewed differences, such
  as those of D4, whose treatment disturbance is skewed and whose outcome error has GARCH
  volatility. That is one reason the bounds are quoted to one digit.
- Over the 25 rules of rule C the bound is 0.004 if every interval covers in exactly 95%, and
  0.2 if every one covers in 94%.

**How each interval covers on each geometry** is otherwise answered by description: the
coverage of each of the seven intervals in every cell of Study A and Study F, with its exact
binomial 95% interval and a flag that says whether 0.95 lies in it. Only P9a to P10b are
confirmatory about intervals. **The report calls no interval calibrated or miscalibrated, and
ranks none, on description alone.** There are 9,765 such flags, 9,639 in Study A and 126 in
Study F. If every interval covered in exactly 95%, about 409 of them would read "not nominal":
0.95 lies outside the exact interval with probability 0.042 at 1,000 replications and 0.040 at
500 (ours).

## 7. The working hypothesis, read learner by learner

**Where it comes from.** An earlier draft of this plan stated the hypothesis that buffering
helps only when the block is short relative to the range of the dependence; the draft is not in
the repository, and a reader cannot check it. This section states it so that it can fail, and
the derivation predicts that it fails for the local learners.

**Two readings, kept apart.** A buffer can *change* an estimate, by removing a leak, without
making it *more accurate*. The first is what the derivation is about, and it is confirmatory
here. The second depends on what else biases the estimate, and it is description (the last
paragraph of this section says why).

**H.** A buffer between training and scored rows changes a cross-fitted estimate materially
only where the block is short relative to the range of the dependence.

**In the study's terms.** For a buffered arm (N or Tb) and the two-sided arm with the same
number of folds, on the same draws, let `d_bar` be the mean of the difference of their
estimates, the two-sided arm's minus the buffered arm's. A difference is **material** when its
true size exceeds 0.10 of the two-sided arm's `SD`. The `ridge` rules read it with rule M's
three outcomes at that share; the counterexample's rule asks that `|d_bar|` exceed four of its
Monte Carlo standard errors and 0.10 of that `SD`. **"Range" means the range of the
cross-covariance between the treatment's disturbance and past outcome errors**:
`L = 1/(1 - rho)` in D1 and D2 (1, 5 and 20 rows). The other designs have no cross-covariance
and count as having no range, D3(0.95) included, although its disturbances persist. The block is
short when `n/K <= 3L`. Study A has 324 pairs of a learner, design, size and buffered arm; 42
are short and 282 are not, 94 for each learner.

**H is read per learner.** A result in the cells of one learner is no evidence about another.
In particular, a result in the local learners' cells is no evidence about `ridge`, a forest or
any learner of the package.

- **`ridge`: no material difference where the block is not short.** This agrees with H and with
  the derivation's stronger prediction of none anywhere; it is no evidence for H's mechanism.
  *Kind:* forecast, not derived (it rests on the expected ridge weights of Appendix A, step 7);
  restated in part, because the archived ridge runs found no bias from two-sided training under
  feedback and no systematic benefit of a gap (section 2.3). *Cells:* Study A; `ridge`; the 94
  pairs whose block is not short. *Rule:* rule M's three outcomes at 0.10 SD: a pair is **shown
  immaterial** if `|d_bar| + 4 MCSE <= 0.10 SD`, **shown material** if
  `|d_bar| - 4 MCSE > 0.10 SD`, and **undetermined** otherwise, with `SD` that of the two-sided
  arm; the report prints 4 MCSE in units of `SD` beside each pair. *Rules:* 94.
  The derivation, with the expected ridge weights of step 7, predicts no material difference in
  any cell, short blocks included: the largest forecast over all 108 `ridge` pairs is 0.045 SD
  (D1(0.8), 200 rows, N20 against T20, a short pair), and over the 94 that the rule reads 0.033
  SD (D1(0.8) and D2, 200 rows, N10 against T10). In the 34 of those pairs that lie in D1 and
  D2, the forecasts (inferred) put 4 MCSE at 0.001 to 0.011 SD at 1,000 replications, so the
  rule is forecast to show them immaterial; for the 60 pairs in the other designs no forecast of
  the noise was made. If every true difference is at most 0.10 SD, a pair is shown material by
  chance with probability at most 6.33e-5, and at least one of the 94 with probability at most
  0.006 (union bound).
- **The local learners: H is predicted to be false.** What governs the leak in Appendix A is
  not the ratio of block to range but the share of scored rows within reach of a boundary,
  times the weight the learner puts on its nearest rows. One positive rule is registered:
  - **The counterexample** (ours). *Kind:* at risk. *Cell:* Study A; `tknn5`; D1(0.8); 1,000
    rows; T20 against N20. The block has 50 rows, ten times the range. *Rule:* `d_bar` is
    negative, `|d_bar|` exceeds four of its Monte Carlo standard errors, and it exceeds 0.10 of
    the two-sided arm's `SD`. *Rules:* 1.
    The predicted difference is -0.01023. The forecast (inferred) is 0.232 of the two-sided
    arm's `SD` and 11.1 Monte Carlo standard errors of the paired difference at 1,000
    replications; the line of 0.10 SD then lies at 4.8 of them. If the truth is 0.6 of the
    forecast (0.14 SD), the rule passes with probability about 0.97; if it is half (0.12 SD),
    about 0.78 (inferred). At its own forecast it fails with probability about 1e-10. It stays
    outside the supported set of section 6.1 and is reported on its own.
  - **The other thirty cells**, which the same sum predicts above 0.10 SD, are description. No
    rule reads them, and the report prints each with its `d_bar`, its Monte Carlo standard error
    and its ratio to `SD`. They are all in D1 and D2, with the two local learners. A row marked
    "D1(0.8), D2" stands for two cells, whose predicted values are equal (section 6.1, replicate
    in law); the row of the counterexample's own pair stands for its D2 cell only.

| Design | Rows | Learner | Pair | Predicted difference | Share of `SD` | Paired MCSE (forecast) |
|---|---|---|---|---|---|---|
| D1(0.8), D2 | 500 | `tknn5` | T20, N20 | -0.01941 | 0.338 | 14.7 |
| D1(0.8), D2 | 500 | `tknn5` | T20, Tb20 | -0.01608 | 0.280 | 10.3 |
| D1(0.8), D2 | 200 | `tknn5` | T10, N10 | -0.02222 | 0.246 | 10.1 |
| D2 | 1,000 | `tknn5` | T20, N20 | -0.01023 | 0.232 | 11.1 |
| D1(0.8), D2 | 1,000 | `tknn5` | T20, Tb20 | -0.00905 | 0.205 | 6.5 |
| D1(0.8), D2 | 200 | `tknn5` | T10, Tb10 | -0.01626 | 0.180 | 6.7 |
| D1(0.8), D2 | 500 | `tknn20` | T20, N20 | -0.00859 | 0.178 | 9.6 |
| D1(0) | 200 | `tknn5` | T20, N20 | -0.01320 | 0.164 | 6.1 |
| D1(0.8), D2 | 500 | `tknn5` | T10, N10 | -0.00979 | 0.154 | 6.8 |
| D1(0) | 200 | `tknn5` | T20, Tb20 | -0.01227 | 0.153 | 6.1 |
| D1(0.95) | 1,000 | `tknn20` | T10, N10 | -0.00515 | 0.146 | 9.1 |
| D1(0.8), D2 | 500 | `tknn20` | T20, Tb20 | -0.00692 | 0.143 | 11.3 |
| D1(0.8), D2 | 200 | `tknn20` | T10, N10 | -0.01024 | 0.134 | 7.3 |
| D1(0.8), D2 | 1,000 | `tknn20` | T20, N20 | -0.00442 | 0.130 | 7.6 |
| D1(0.8), D2 | 500 | `tknn5` | T10, Tb10 | -0.00800 | 0.126 | 3.9 |
| D1(0.95) | 1,000 | `tknn5` | T10, N10 | -0.00625 | 0.116 | 5.2 |
| D1(0.8), D2 | 1,000 | `tknn20` | T20, Tb20 | -0.00383 | 0.112 | 8.5 |
| D1(0) | 500 | `tknn5` | T20, N20 | -0.00528 | 0.101 | 4.4 |

The values are first-order differences of the local learner's own weights (ours); the shares of
`SD` and the Monte Carlo standard errors are forecasts (inferred). Several cells lie near the
line of 0.10 SD, and a cell forecast at 0.08 to 0.10 SD may come out above it; the table is
description and nothing rests on that line. Of the 42 short pairs, 16 are forecast above 0.10
SD; they are description too.

**Unreadable cells.** A pair is unreadable when more than 2% of its replications lack a
successful fit in either arm (section 11); it is reported as unreadable and decides nothing in
this section: it neither supports nor contradicts H.

**Whether the change is an improvement is a separate question, and it is description.** For each
pair the study prints the paired difference of squared errors and of coverage, with Monte Carlo
standard errors. The derivation does not predict that a buffer helps the local learner: its
estimate carries the product term of P8, of the opposite sign to the leak, so removing the leak
can move the estimate away from the target. In the counterexample cell the forecast (inferred)
is a root mean squared error of 0.047 without the buffer and 0.051 with it. At `rho` = 0.95 the
product term is smaller and the forecasts for `tknn5` are mixed: with neighbours left out the
root mean squared error changes by -1% to +5% over the six cells, and with the short buffer by
-7% to 0%. The 7% (Tb20 at 200 rows) is a smaller variance. The forecast shows the same at
`rho` = 0.8 (0.090 against 0.083), and it computes the variance as if the disturbances were
white, so the gain is a property of this learner's neighbour sets and not of the dependence. A
rule on accuracy would therefore credit the buffer with something that has nothing to do with
leakage. **No accuracy claim about buffers is confirmatory in this study.**

## 8. Runs and compute

- **Pilot** (once the driver exists and before any run of the master seed; for time, memory and
  failures only): the pilot seed, 9000, in the place of the master seed, five replications a
  cell, output to a scratch folder. **Its output holds the timings, the peak memory and the
  failure flags of each task, and no estimate, standard error, coverage or leak**; a test of the
  driver slice asserts its columns (section 11). Those columns are read; nothing else is
  computed from the pilot. A pilot finding may change the timings, the number of workers and the
  grouping of tasks into chunks, and nothing that section 1 calls frozen.
- **Tests and debugging** of the driver use hand-built inputs or the pilot seed, never the
  master seed, and read no mean over replications of an estimate, a leak or a coverage
  (section 11).
- **The archived run:** from a `git archive` export of the commit that holds this protocol as
  frozen and the configuration amendment of section 11, with `PYTHONPATH` set to the export,
  the locked environment, one numerical thread a process (`OPENBLAS_NUM_THREADS`,
  `OMP_NUM_THREADS`, `MKL_NUM_THREADS` and `DML_N_JOBS` all 1), master seed 20261203. Studies
  A, B and F run one after the other, each under the memory guard
  (`systemd-run --user --scope -q -p MemoryMax=40G -p MemorySwapMax=0`) with 15 workers, which
  with the parent is 16 processes.
- **The one-worker check:** the tasks whose replication index is a multiple of 50 (2% of each
  study) are run again on one worker, and their rows are compared with the archived ones. Every
  number must agree within 1e-12 in absolute value, and the failures and their messages must be
  the same. A mismatch is a defect of the driver: the run is not reported, and the repair and
  the re-run are an amendment (section 11).
- If a rule of section 6 or 7 fails, the outputs are kept and archived all the same, and the
  failure is reported in the report's first paragraph.

**Compute (inferred, not measured).** No timing of this study exists. The figures per draw below
come from an earlier draft of this plan, which is not in the repository, so a reader cannot
check how they were obtained; they were scaled from three archived records: the checks of
section 2 (626.3 seconds on 36 workers, `review/run.json:20-21`), the paired experiment (48,000
estimates in 80.5 seconds on 24 workers, `nov/paired/run.json:5`, `:7`, `:14`) and the paired
stress study (500 replications in 28 seconds on one worker,
`docs/plans/active/2026-11-24_backlog_landing.md:1618`). About 4 seconds a draw of the grid, 45
seconds a draw with the forest and half a second a draw of Study B (ours) give for the three
studies of this protocol: A about 30 core-hours (2 hours), B about 11 core-hours (under an
hour), F about 19 core-hours (1.3 hours), and the one-worker check about 1.2 hours: **about 5
hours, with a range of 3 to 9.** Memory is forecast below 1 GiB a worker. Every figure of this
paragraph is inferred; the pilot replaces them with measured ones.

## 9. Outputs

In `docs/audits/YYYY-MM-DD_fold_geometry/`, where `YYYY-MM-DD` is the UTC date on which the
master-seed run starts: `draws.csv.gz` (one row a study, design, size, learner, arm and
replication, with the failure flags of the fit and of each interval), `summary.csv` (one row a
cell), `predictions.csv` (one row a rule of sections 6 and 7: the prediction, its kind, the
cells it read, the statistic, the threshold, and the outcome, which is pass, fail, undetermined
(rule M and the `ridge` rules of section 7) or unreadable) and `provenance.json` (the script's
hash, the configuration, the versions, the thread settings and the hashes of the outputs). The
helpers this file cites from the archived `checks.py` (the fold constructors, the cosine
variance) are either imported from it, and its hash is then recorded too, or copied into the
driver under test; the driver slice decides. The draws are forecast at about 40 MB compressed
(inferred); whether they are committed whole is decided in the driver slice.

The report prints, for every cell: the bias of `theta_hat` and of `theta_twin`, the leak with
its Monte Carlo standard error, the empirical `SD`, the failed fits, and for each interval the
mean standard error, the failed intervals, the intervals that cover out of the attempted fits,
and whether 0.95 lies in the exact binomial 95% interval of the coverage. Where it names a
result of `nw94_pooled`, it says that this is not the procedure Newey and West recommend, which
includes prewhitening (section 3.1). It prints every rule of `predictions.csv`, whatever its
outcome, the failed rules of the controls and replicates first, the reading of support (section
6.1), and for P6a, P7 and the `ridge` rules of section 7 the three counts of the reading as a
whole. `test/validation/test_fold_geometry.py` rebuilds each of those numbers from the draws.

## 10. Left out, with reasons

- **Any new option of `TemporalPLRDML`** (two-sided or reverse folds, a buffer, prewhitening,
  the cosine or the per-fold variance). The project's rule is that a methodology claim needs an
  executable test behind it; this study adds none and is not a case for one.
- **The forest in the designs without a cross-covariance.** Study F runs the forest in D1(0.8),
  D1(0.95) and D2 only; it is not run in D0, D3, D4 or D5. Appendix A's remark on unequal
  weights predicts a term there for a learner whose two nuisances use different weights, and
  P1 says nothing about a forest. A forest's leak in those designs is therefore neither
  predicted nor measured by this study.
- **Ballinari and Wehrli's own estimator, and a run on their design.** Their estimator is an
  average of scores for a binary treatment (section 3.2), which would be a new estimator
  here; on their design, where the effect varies with the covariates, a partially linear slope
  targets a different quantity than their estimator does (ours), so a run would test neither
  their method nor this one.
- **The authors' reverse cross-fitting estimator**: the average of fold slopes with an
  intercept a block, the tuning of its Lasso, the reversed row order and the averaged centre
  fold of the code (section 3.3). The study takes the fold layout.
- **Tuning of any learner.** It would confound the geometry with the tuning.
- **Boosting.** It ran at five folds in the archived checks, where a gap left the bias of one
  design unchanged to 0.0003 (section 2.1); the forest cell is the tree learner here.
- **Lag-completed designs.** They are where the archive found its only large effect of
  geometry on coverage: the review states that the coverage gain of two-sided over forward
  folds "is confined to the three lag-completed designs with AR 0.8 or 0.95 (up to 34.8
  points)", and that it mostly repairs the expanding window's small first folds
  (`review/README.md:263-266`, section 2.2). They are left out because they change what the
  learners see, which the question of section 1 excludes, and because the archived checks
  cover them at five folds and with neighbours left out at ten. This study therefore says
  nothing about the effect of geometry on coverage where the archive found it largest.
- **Re-estimating the Italian series** with study-local reverse folds. It would be a new
  empirical claim.
- **A design in which volatility enters the conditional mean**, the failure the paper names at
  `main.tex:369`. D4 is not that design, and the study says nothing about it.
- **A fixed-bandwidth critical value for the per-fold variance.** The source does not say how
  it is obtained (section 3.2).
- **Other kernels, the bandwidth of Andrews, bootstraps, shuffled folds, panels, and series
  shorter than 200 rows.**

## Configuration

**No driver exists, so this block is not yet the driver's.** It states the values the driver
must reproduce, and it is frozen with this file. It is not replaced when the driver exists: the
driver's `CONFIG` must contain it leaf by leaf, which a test of the driver slice checks, on the
pattern of `test/validation/test_paired_stress.py:905-908` but by containment, unlike that test,
which asserts equality (`:908`); and the keys the driver adds are listed in the amendment of
section 11. The predicted tables and the registered difference are also compared with the script
of section 11, at 0.00001.

```json
{
  "target": 1.0,
  "nominal": 0.95,
  "master_seed": 20261203,
  "pilot_seed": 9000,
  "pilot_repetitions": 5,
  "streams": {
    "seed": "numpy.random.SeedSequence([master_seed, study, design, n, replication]).spawn(3)",
    "children": ["controls", "the sample's other innovations", "the twin's other innovations"],
    "study": {"A": 1, "B": 2, "F": 3},
    "design": {
      "D0": 0, "D1_rho00": 1, "D1_rho80": 2, "D1_rho95": 3, "D2": 4, "D3_rho80": 5,
      "D3_rho95": 6, "D4": 7, "D5": 8
    },
    "n": "the number of rows", "replication": "counted from 0",
    "bit_generator": "numpy.random.PCG64; one numpy.random.Generator for each child",
    "draws": "one call for each child, standard_normal((burn_in + n, 2)), before any other use",
    "columns": {
      "controls": ["innovation of X1", "innovation of X2"],
      "D0": ["u", "e"], "D1_rho00, D1_rho80, D1_rho95": ["u", "e"],
      "D3_rho80, D3_rho95": ["innovation of v", "innovation of e"],
      "D4": ["z_a, with a = (z_a^2 - 1) / sqrt(2)", "z"], "D5": ["u", "innovation of e"]
    },
    "D2": "drawn as D1_rho80 and then reversed, twin included",
    "start": "every recursion at 0, and s^2 at 1 in D4; the first burn_in rows are discarded"
  },
  "burn_in": 200,
  "controls": {"count": 2, "ar_coefficient": 0.8, "variance": 1.0},
  "equations": {"T": "X1 + v", "Y": "target * T + X2 + e", "learners_see": "current X1 and X2"},
  "designs": {
    "D0": {"v": "white", "e": "white"},
    "D1_rho00": {
      "v": "u + 0.5 * S[t-1]", "S": "rho * S[t-1] + (1 - rho) * e[t]", "e": "white", "rho": 0.0
    },
    "D1_rho80": {
      "v": "u + 0.5 * S[t-1]", "S": "rho * S[t-1] + (1 - rho) * e[t]", "e": "white", "rho": 0.8
    },
    "D1_rho95": {
      "v": "u + 0.5 * S[t-1]", "S": "rho * S[t-1] + (1 - rho) * e[t]", "e": "white", "rho": 0.95
    },
    "D2": {
      "as": "D1_rho80", "rows": "in reversed order", "stream": "its own: a fresh draw of D1_rho80",
      "twin": "reversed with the sample"
    },
    "D3_rho80": {"v": "AR(1), unit variance", "e": "AR(1), unit variance", "rho": 0.8},
    "D3_rho95": {"v": "AR(1), unit variance", "e": "AR(1), unit variance", "rho": 0.95},
    "D4": {
      "v": "0.8 * v[t-1] + 0.6 * a[t]", "a": "(chi2(1) - 1) / sqrt(2)", "e": "s[t] * z[t]",
      "s_squared": "omega + (alpha + gamma * [e[t-1] < 0]) * e[t-1]^2 + beta * s[t-1]^2",
      "omega": 0.075, "alpha": 0.05, "gamma": 0.15, "beta": 0.8
    },
    "D5": {"T": "v", "v": "white", "e": "AR(1), unit variance", "rho": 0.95}
  },
  "sizes": [200, 500, 1000],
  "arms": {
    "F": {
      "layout": "TimeSeriesCrossValidator(n_splits=K, gap=0, expanding=True)", "K": [5, 10, 20]
    },
    "P": {
      "layout": "K blocks of the second half, each trained on all earlier rows", "K": [5, 10, 20]
    },
    "R": {
      "layout": "blocks 1 to K/2 trained on all later rows, the others on all earlier rows",
      "odd_K": "the centre block is trained once on the rows of both sides", "K": [5, 10, 20]
    },
    "T": {"layout": "each block trained on all other rows", "K": [5, 10, 20]},
    "Tb": {
      "layout": "T less the buffer rows on each side of the block", "K": [10, 20],
      "buffer_rows": {"200": 6, "500": 8, "1000": 10}
    },
    "N": {
      "layout": "each block trained on all blocks but itself and its two neighbours", "K": [10, 20]
    },
    "IS": {"layout": "one fit on all rows, scored on the same rows"}
  },
  "twin": {
    "draw": "the sample's controls, independent copies of all other innovations",
    "fit": "each fold's nuisances are trained on the twin's training rows",
    "residuals": "taken for the sample's scored rows",
    "time_column": "the row's time in its own series, 0 to n - 1, not its position in the stack"
  },
  "learners": {
    "ridge": "get_nuisance_model('ridge', 0)",
    "tknn5": {
      "base": "ridge", "plus": "the mean ridge residual of the k training rows nearest in time",
      "k": 5, "ties": "the earlier row", "no_split": "the row itself is one of the k"
    },
    "tknn20": {"as": "tknn5", "k": 20},
    "forest": "get_nuisance_model('random_forest', 42)"
  },
  "estimate": {
    "theta": "sum(Yr * Tr) / sum(Tr^2) over the scored rows",
    "score": "(Yr - theta * Tr) * Tr / mean(Tr^2)"
  },
  "intervals": {
    "lag0": {"call": "newey_west_se", "bandwidth": 0, "critical_value": "normal"},
    "default": {
      "call": "newey_west_se", "bandwidth": "auto", "kernel": "bartlett",
      "critical_value": "normal"
    },
    "prewhitened": {
      "call": "newey_west_se", "bandwidth": "auto", "prewhiten": true, "critical_value": "normal"
    },
    "cosine_t": {
      "call": "cosine_long_run_variance", "terms": "max(2, floor(0.4 * n_s^(2/3)))",
      "critical_value": "Student t on as many degrees of freedom as terms"
    },
    "fixed_b": {
      "call": "newey_west_se", "S": "ceil(1.3 * sqrt(n_s))", "bandwidth": "S - 1",
      "critical_value": "table_I, interpolated linearly at b = S / n_s"
    },
    "nw94_pooled": {
      "kernel": "bartlett", "n_lag": "floor(4 * (T / 100)^(2/9))",
      "gamma": "1.1447 * ((s1 / s0)^2)^(1/3)",
      "bandwidth": "floor(gamma * T^(1/3)), at most T - 1, and 0 if s0 is 0", "prewhiten": false,
      "T": "n_s", "critical_value": "normal"
    },
    "nw94_per_fold": {
      "variance": "sum over folds of (|T_i| / n_s) * V_i",
      "V_i": "from the fold's own rows, with no centring within the fold",
      "bandwidth": "the rule of nw94_pooled on the fold's own scores, T = |T_i|",
      "critical_value": "normal"
    }
  },
  "descriptive_columns": ["theta_fold_average", "fixed_b_cubic", "per_fold_pooled_bandwidth"],
  "descriptive_columns_read_by_a_rule": {"per_fold_pooled_bandwidth": "P10a, in its cells"},
  "table_I": {
    "0.02": 2.018, "0.04": 2.072, "0.06": 2.125, "0.08": 2.179, "0.10": 2.235, "0.12": 2.296,
    "0.14": 2.355, "0.16": 2.417, "0.18": 2.481, "0.20": 2.553
  },
  "auto_bandwidth_by_scored_rows": {
    "100": 4, "165": 5, "180": 5, "200": 5, "250": 6, "415": 7, "450": 7, "460": 7, "500": 7,
    "830": 9, "900": 9, "940": 9, "1000": 9
  },
  "fixed_b_S_by_scored_rows": {
    "100": 13, "165": 17, "180": 18, "200": 19, "250": 21, "415": 27, "450": 28, "460": 28,
    "500": 30, "830": 38, "900": 39, "940": 40, "1000": 42
  },
  "cosine_terms_by_scored_rows": {
    "100": 8, "165": 12, "180": 12, "200": 13, "250": 15, "415": 22, "450": 23, "460": 23,
    "500": 25, "830": 35, "900": 37, "940": 38, "1000": 39
  },
  "nw94_pooled_n_lag_by_scored_rows": {
    "100": 4, "165": 4, "180": 4, "200": 4, "250": 4, "415": 5, "450": 5, "460": 5, "500": 5,
    "830": 6, "900": 6, "940": 6, "1000": 6
  },
  "pinned_values": "in floating point; at 1,000 scored rows the exact cosine_t terms are 40",
  "studies": {
    "A": {
      "designs": "all nine", "sizes": [200, 500, 1000], "learners": ["ridge", "tknn5", "tknn20"],
      "arms": "all seventeen", "repetitions": 1000, "intervals": true
    },
    "B": {
      "designs": ["D1_rho00", "D1_rho80", "D1_rho95", "D2"], "sizes": [200, 500],
      "learners": ["tknn5"], "arms": ["F20", "P20", "R20", "T20", "Tb20", "N20"],
      "repetitions": 10000, "intervals": false
    },
    "F": {
      "designs": ["D1_rho80", "D1_rho95", "D2"], "sizes": [500], "learners": ["forest"],
      "arms": ["F5", "F10", "P10", "R10", "T10", "N10"], "repetitions": 500, "intervals": true
    }
  },
  "failures": {
    "raises": ["ValueError", "LinAlgError"],
    "or_returns": "an estimate that is not finite",
    "interval_fails": "if its standard error is not finite or not positive; the others stand",
    "other_exception": "stops the run; it is a defect of the driver",
    "kept": "as a row with the exception's type and message",
    "coverage": "over the successful fits, and over all attempted fits",
    "rule_C": "over all attempted fits; a failed fit or interval does not cover",
    "rule_U": "passes only if the covering intervals plus the failed ones are below the threshold",
    "means": "Z, M, S and V over the successful fits; P10a and P10b over fits with both intervals",
    "unreadable": "more than max_failed_share of what a rule reads failed",
    "unreadable_cell": "fails the rules of section 6 that read it; decides nothing in section 7"
  },
  "runs": {
    "workers": 15, "threads_per_process": 1,
    "one_worker_check": "replications whose index is a multiple of 50",
    "pilot_output": "timings, peak memory and failure flags; no estimate, error, coverage or leak",
    "pilot_may_change": "timings, the number of workers and the grouping of tasks; nothing frozen",
    "one_worker_tolerance": 1e-12,
    "one_worker_mismatch": "a defect of the driver; the run is not reported (section 8)"
  },
  "checks": {
    "monte_carlo_se_multiple": 4, "max_failed_share": 0.02, "no_leak_sd_share": 0.02,
    "immaterial_sd_share": 0.05, "value_tolerance": 0.2, "direction_tolerance": 0.1,
    "coverage_band_of_1000": [922, 973], "per_fold_equal_tolerance": 0.05, "material_sd_share": 0.1,
    "short_block": "n / K <= 3 / (1 - rho)",
    "rule_names": {
      "Z": "no leak detected", "M": "immaterial", "S": "negative", "V": "value",
      "C": "not shown miscalibrated", "U": "under-covering"
    },
    "M_outcomes": {
      "shown_immaterial": "|D_bar| + 4 MCSE <= immaterial_sd_share * SD",
      "shown_material": "|D_bar| - 4 MCSE > immaterial_sd_share * SD",
      "undetermined": "otherwise; counts neither way"
    },
    "coverage_band_inclusive": true,
    "V_reads_q": "the value in this block as written",
    "mcse": "sample SD (ddof = 1) of what the mean averages, over sqrt(replications read)",
    "mcse_P4": "the root of the sum of the squares of the two cells' MCSE",
    "sd": "sample standard deviation (ddof = 1) of theta_hat over the replications the rule reads",
    "replications_read": {
      "rule_on_D": "those in which theta_hat and theta_twin both succeeded",
      "P8": "those in which theta_twin succeeded",
      "P4": "each cell as a rule on D reads it; unreadable if either cell is",
      "P10a_and_P10b": "those in which the fit and both of its intervals succeeded",
      "section_7_pair": "those in which theta_hat succeeded in both arms",
      "section_7_pair_unreadable": "if more than max_failed_share of its replications lack one"
    }
  },
  "reading": {
    "kinds": {
      "section_6": {
        "control_of_the_driver": 255, "replicate_in_law": 38, "positive_control": 15,
        "restated_from_the_archive": 10, "arithmetical_sign": 12, "forecast_not_derived": 94,
        "at_risk": 106, "all": 530
      },
      "with_section_7": {
        "control_of_the_driver": 255, "replicate_in_law": 38, "positive_control": 15,
        "restated_from_the_archive": 10, "arithmetical_sign": 12, "forecast_not_derived": 188,
        "at_risk": 107, "all": 625
      }
    },
    "supported_if": [
      "every at-risk rule of P2a, P2b, P3, P4, P5 and P8 passes",
      "no failed control or replicate that touches their cells is unexplained",
      "none of their cells is unreadable"
    ],
    "not_supported_if": "one of them fails in a readable cell that no unexplained failure touches",
    "not_supported_report": "the failed rules are named",
    "not_decided_if": "otherwise: a cell is unreadable, or a failure touching them is unexplained",
    "supported_rules": 106,
    "registered_counterexample": "outside the supported set; reported on its own",
    "pass_mark": "none",
    "failed_control_or_replicate": "stops the interpretation of what it touches; reported first",
    "failed_at_risk_rule": "the derivation failing in that cell, with no appeal to chance",
    "failed_forecast": "the forecast failing; it says nothing about Appendix A",
    "immaterial_as_a_whole": {
      "predictions": ["P6a", "P7", "working_hypothesis.ridge"],
      "holds": "every cell shown immaterial", "fails": "any cell shown material",
      "not_decided": "otherwise; the three counts are reported"
    },
    "one_event": "failures within one study, design and size",
    "groups": {"section_6": 32, "with_section_7": 38}
  },
  "predictions": {
    "P1": {
      "study": "A", "designs": ["D0", "D3_rho80", "D3_rho95", "D4", "D5"], "sizes": [1000],
      "learners": ["ridge", "tknn5", "tknn20"], "arms": "all seventeen", "rule": "Z", "rules": 255,
      "kinds": {"control_of_the_driver": 255}
    },
    "P2a": {
      "study": "B",
      "designs": {
        "D1_rho80": [200, 500], "D1_rho95": [200, 500], "D2": [200, 500], "D1_rho00": [200]
      },
      "arms": ["F20", "P20", "R20", "T20"],
      "rule": "S",
      "rules": 28,
      "kinds": {"at_risk": 24, "replicate_in_law": 4}
    },
    "P2b": {
      "study": "A", "designs": ["D1_rho00", "D1_rho80", "D1_rho95", "D2"],
      "sizes": [200, 500, 1000], "learners": ["tknn5", "tknn20"], "arms": ["IS"], "rule": "S",
      "rules": 24,
      "kinds": {"at_risk": 18, "replicate_in_law": 6}
    },
    "P3": {
      "study": "B",
      "designs": {"D1_rho80": [200, 500], "D1_rho95": [200, 500], "D1_rho00": [200]},
      "arms": ["F20", "P20", "R20", "T20"],
      "rule": "V on the leak",
      "rules": 20,
      "kinds": {"at_risk": 20}
    },
    "P4": {
      "study": "B", "designs": ["D2 against D1_rho80"], "sizes": [200, 500],
      "arms": ["F20", "P20", "R20", "T20"],
      "rule": "difference of the two leaks, direction_tolerance", "rules": 8,
      "kinds": {"at_risk": 4, "replicate_in_law": 4}
    },
    "P5": {
      "study": "B", "designs": ["D1_rho00", "D1_rho80", "D1_rho95"], "sizes": [200, 500],
      "arms": ["Tb20", "N20"], "rule": "V on the leak", "rules": 12,
      "kinds": {"at_risk": 12}
    },
    "P6a": {
      "study": "A", "designs": ["D1_rho00", "D1_rho80", "D1_rho95", "D2"], "sizes": [1000],
      "learners": ["ridge"], "arms": "the sixteen cross-fitted arms", "rule": "M", "rules": 64,
      "kinds": {"forecast_not_derived": 54, "replicate_in_law": 10}
    },
    "P6b": {
      "study": "A", "designs": ["D1_rho00", "D1_rho80", "D1_rho95", "D2"],
      "sizes": [200, 500, 1000], "learners": ["ridge"], "arms": ["IS"], "rule": "S", "rules": 12,
      "kinds": {"forecast_not_derived": 9, "replicate_in_law": 3}
    },
    "P7": {
      "study": "F", "cells": "all eighteen", "rule": "M", "rules": 18,
      "kinds": {"forecast_not_derived": 15, "replicate_in_law": 3}
    },
    "P8": {
      "study": "B", "designs": ["D1_rho00", "D1_rho80", "D2"], "sizes": [200, 500],
      "arms": ["F20", "P20", "R20", "T20", "Tb20", "N20"], "rule": "V on theta_twin - target",
      "rules": 36,
      "kinds": {"at_risk": 28, "replicate_in_law": 8}
    },
    "P9a": {
      "study": "A", "designs": ["D0"], "sizes": [1000], "learners": ["ridge"],
      "arms": ["F5", "P10", "R10", "T10", "N10"], "intervals": ["lag0", "default", "cosine_t"],
      "rule": "C", "rules": 15,
      "kinds": {"positive_control": 15}
    },
    "P9b": {
      "study": "A", "designs": ["D4", "D5"], "sizes": [1000], "learners": ["ridge"],
      "arms": ["F5", "P10", "R10", "T10", "N10"], "intervals": ["lag0"], "rule": "C", "rules": 10,
      "kinds": {"forecast_not_derived": 10}
    },
    "P9c": {
      "study": "A", "designs": ["D3_rho95"], "sizes": [1000], "learners": ["ridge"],
      "arms": ["F5", "P10", "R10", "T10", "N10"], "intervals": ["lag0", "default"], "rule": "U",
      "rules": 10,
      "fewer_than_of_1000": {"lag0": 500, "default": 850},
      "kinds": {"restated_from_the_archive": 10}
    },
    "P10a": {
      "study": "A", "designs": ["D3_rho80", "D3_rho95"], "sizes": [200, 500], "learners": ["ridge"],
      "arms": ["T20", "R20", "N20"],
      "rule": "mean of se(per_fold_pooled_bandwidth) - se(nw94_pooled) below -4 of its MCSE",
      "rules": 12, "reads": ["per_fold_pooled_bandwidth", "nw94_pooled"],
      "description": "the same difference for nw94_per_fold",
      "kinds": {"arithmetical_sign": 12}
    },
    "P10b": {
      "study": "A", "designs": ["D0", "D5"], "sizes": [1000], "learners": ["ridge"],
      "arms": ["T10", "R10", "N10"],
      "rule": "ratio of the two mean standard errors within per_fold_equal_tolerance of 1",
      "rules": 6,
      "kinds": {"forecast_not_derived": 6}
    }
  },
  "predicted_leak_tknn5": {
    "D1_rho00": {
      "200": {
        "F20": -0.00741, "P20": -0.01333, "R20": -0.00667, "T20": -0.01267, "Tb20": 0.0, "N20": 0.0
      },
      "500": {
        "F20": -0.0029, "P20": -0.00533, "R20": -0.00267, "T20": -0.00507, "Tb20": 0.0, "N20": 0.0
      }
    },
    "D1_rho80": {
      "200": {
        "F20": -0.02591, "P20": -0.03639, "R20": -0.02402, "T20": -0.03604, "Tb20": -0.00932,
        "N20": -0.00368
      },
      "500": {
        "F20": -0.01157, "P20": -0.02016, "R20": -0.01066, "T20": -0.0193, "Tb20": -0.00321,
        "N20": -7e-05
      }
    },
    "D1_rho95": {
      "200": {
        "F20": -0.01539, "P20": -0.01696, "R20": -0.01503, "T20": -0.01691, "Tb20": -0.0124,
        "N20": -0.00997
      },
      "500": {
        "F20": -0.01126, "P20": -0.01417, "R20": -0.0108, "T20": -0.01388, "Tb20": -0.00919,
        "N20": -0.00374
      }
    },
    "D2": "the values of D1_rho80"
  },
  "predicted_twin_bias_tknn5": {
    "D1_rho00": {
      "200": {
        "F20": 0.05333, "P20": 0.05333, "R20": 0.05333, "T20": 0.04853, "Tb20": 0.04813,
        "N20": 0.04907
      },
      "500": {
        "F20": 0.05333, "P20": 0.05333, "R20": 0.05333, "T20": 0.05141, "Tb20": 0.05141,
        "N20": 0.05163
      }
    },
    "D1_rho80": {
      "200": {
        "F20": 0.02626, "P20": 0.02626, "R20": 0.02626, "T20": 0.02251, "Tb20": 0.02181,
        "N20": 0.02253
      },
      "500": {
        "F20": 0.02626, "P20": 0.02626, "R20": 0.02626, "T20": 0.02459, "Tb20": 0.02458,
        "N20": 0.02477
      }
    },
    "D2": "the values of D1_rho80"
  },
  "working_hypothesis": {
    "pairs": "each of Tb and N against T with the same K, on the same draws",
    "difference": "the estimate under T minus the estimate under Tb or N",
    "material": "a true difference above material_sd_share of the SD of T",
    "range": "of the cross-covariance: 1 / (1 - rho) in D1 and D2; none elsewhere, D3_rho95 too",
    "read": "per learner",
    "cells_not_short": 282,
    "cells_not_short_per_learner": 94,
    "ridge": {
      "prediction": "no material difference where the block is not short", "rules": 94,
      "agrees_with": "H, and the derivation's stronger prediction of none anywhere",
      "evidence_for_the_mechanism_of_H": "none",
      "rule": "M_outcomes at material_sd_share of the SD of T",
      "outcomes": {
        "shown_immaterial": "|d_bar| + 4 MCSE <= material_sd_share * SD",
        "shown_material": "|d_bar| - 4 MCSE > material_sd_share * SD",
        "undetermined": "otherwise; counts neither way"
      },
      "printed": "4 MCSE in units of the SD of T, beside each pair",
      "kinds": {"forecast_not_derived": 94}, "restated": "in part"
    },
    "local_learners": {
      "prediction": "H is false", "rule": "registered_counterexample",
      "other_cells": "thirty, forecast above material_sd_share; description"
    },
    "unreadable_cell": "decides nothing",
    "registered_counterexample": {
      "study": "A", "design": "D1_rho80", "n": 1000, "learner": "tknn5", "pair": ["T20", "N20"],
      "predicted_difference": -0.01023,
      "rule": "difference below -4 paired MCSE and below -material_sd_share of the SD of T20",
      "kinds": {"at_risk": 1}
    }
  }
}
```

## 11. Amendments, and what binds the driver slice

None yet. An amendment is dated, gives its reason, and is appended here; the results of every
run are kept.

**Changes to the rules made before the freeze, after the files of section 2.2 were read.** They
were made on 3 December 2026, after a review of the earlier text and after those files were
read. No predicted value, cell, design, arm, learner, study size, replication count or seed
changed. The last three items were made after a second review, the same day; no prediction's
number of rules changed.

- **P9c's thresholds.** Rule U stays the definition. The sharper thresholds, `lag0` in fewer
  than 500 of 1,000 and `default` in fewer than 850, were set after the archived rows of
  `refute_f4` and `E3_incomplete_rho95` had been read (section 6.3).
- **Rule M** has three outcomes: shown immaterial, shown material and undetermined. **Rule Z**
  is named "no leak detected" and **rule C** "not shown miscalibrated"; their inequalities are
  unchanged.
- **Failures.** Rule C counts over all attempted fits, a failure counting as not covering; rule
  U counts a failure with the covering intervals; a cell over the failure limit is unreadable
  (section 1).
- **Kinds and the reading of failures** (section 6.1), and the scope in the titles of P1, P4,
  P5, P6a, P7 and P9a to P9c.
- **Section 7** is read per learner: 94 rules for `ridge` and one registered rule for the
  counterexample, where the earlier text had one rule over the 282 pairs whose block is not
  short. The registered difference is now written to five decimals, -0.01023; its value did
  not change, only the precision with which it is written.
- **P10a** reads `per_fold_pooled_bandwidth` against `nw94_pooled`, in place of `nw94_per_fold`:
  the identity behind its kind holds at a common bandwidth, and `nw94_per_fold` departs from the
  paper's single bandwidth (sections 3.2 and 5.5). The difference for `nw94_per_fold` is
  description.
- **The `ridge` rules of section 7** read rule M's three outcomes at 0.10 SD.
- **A seventh kind**, forecast, not derived, takes 94 rules of section 6 and the 94 `ridge`
  rules of section 7. P5 at `rho` = 0 moved from control of the driver to at risk, since its
  prediction holds to first order only. Support is defined both ways, and failures are grouped
  by study, design and size (section 6.1).

**What binds the driver slice.** The driver is written after the predictions (section 1), so
these five items are binding.

1. **The block stays verbatim.** The Configuration block is not replaced. The driver's `CONFIG`
   must contain it leaf by leaf, and a test checks that. Keys the driver adds are listed in the
   amendment.
2. **Every execution before the master-seed run is listed.** The amendment lists every execution
   of the driver before the run of the master seed, with its date, commit, seed, replications
   and what was read. Tests and debugging use hand-built inputs or the pilot seed, never the
   master seed, and read no mean over replications of an estimate, a leak or a coverage.
3. **Additions, and deviations.** Any change to anything section 1 calls frozen is a deviation:
   designs, arms, learners, intervals, studies, cells, rules, thresholds, kinds, the reading of
   failures, the failure definitions and limit, streams, replication counts, seeds and predicted
   values. A deviation is labelled "deviation", with its reason, and is named in the first
   paragraph of the report. The amendment may add only keys the block leaves open, each listed
   with its value. It adds no rule, cell or confirmatory statement.
4. **The pilot reads no result.** The pilot's output holds timings, memory and failure flags,
   and no estimate, standard error, coverage or leak. A test asserts its columns.
5. **An independent review of the driver.** Before the master seed runs, a reviewer who did not
   write the driver checks it against sections 1 and 4 to 7 and the block, and the review is
   recorded in the amendment.

**What the block pins for the driver** (its entries `streams`, `checks` and `runs`).

- **Draws.** Each child stream of section 5.6 drives one `numpy.random.Generator` on the `PCG64`
  bit generator and makes one call, `standard_normal((burn_in + n, 2))`, before any other use.
  The two columns are the innovations the block lists for the controls and for each design, in
  that order; every recursion starts at zero (`s^2` at one in D4), and the first 200 rows are
  discarded. D2 is drawn as D1(0.8) and then reversed, twin included.
- **Which replications a rule reads.** A rule on `D` reads the replications in which `theta_hat`
  and `theta_twin` both succeeded; a replication in which either failed counts toward the limit
  of section 1. P8 reads the successful fits of `theta_twin`. P4 compares two cells of
  independent draws, each read as a rule on `D` reads it, and is unreadable if either cell is.
  P10a and P10b read the replications in which the fit and both of their intervals succeeded. A
  pair of section 7 reads the replications in which `theta_hat` succeeded in both arms; its
  paired mean and MCSE are over those, and it is unreadable if more than 2% of its replications
  lack one of them.
- **Values and errors.** Rule V uses the block's `q` as written. Each MCSE is the sample
  standard deviation (`ddof` = 1) of what the mean averages, over the square root of the number
  of replications read; for P4 it is the root of the sum of the two squares. `SD` is defined in
  section 6.1.
- **The one-worker check** allows a difference of 1e-12 in absolute value, and a mismatch is a
  defect of the driver (section 8).
- **Rule C's band**, 922 to 973, includes both ends.
- **A pilot finding** may change the timings, the number of workers and the grouping of tasks,
  and nothing that section 1 calls frozen.

**Tests the driver slice must have**, besides those named above: on hand-built inputs, the
twin's innovations other than the controls differ from the sample's and are uncorrelated with
them, and its controls are identical; on a small D1(0) case, the driver's leak matches the exact
sum of Appendix A.

**The script of the predicted values.**
`docs/plans/active/2026-12-03_fold_geometry_predictions.py` evaluates the sums of Appendix A,
steps 2 to 4, exactly for `tknn5`. It was written by the independent check of 3 December 2026,
not by the drafter of this file; it is not the script that first produced the values, and it is
not under test. Its SHA-256 is
`bcf7bba407118bbeb33ee2fd22fd70b121ef3e071712036c3b4368f18f59f980`.
Run from the repository root, this command compares its values with this file's
Configuration block at 0.00001:

    python -I docs/plans/active/2026-12-03_fold_geometry_predictions.py --check docs/plans/active/2026-12-03_fold_geometry_protocol.md

Whatever its docstring says of the block's keys and nesting, the script prints only the entries
it evaluates: the two predicted tables and the registered difference within
`working_hypothesis`. It recomputes them from its own copy of the design (the buffer rows, `K` =
20 and `k` = 5) and does not read these from the block, so a change to the block's design
entries would still pass `--check`. The test of item 1, which compares the block with the
driver's `CONFIG`, is what binds those entries. The driver slice ports the script into a tested
function that takes the design from `CONFIG` and recomputes the values before any run; a value
that differs from the block by more than 0.00001 is a deviation (item 3), reported with its
cause.

### Amendment 1 (24 to 26 December 2026): the driver

**Additions, one changed value and one deviation.** Nothing that section 1 calls frozen has changed.
The changed value is the memory guard of section 8, which section 1 does not call frozen: 16 GiB, the
owner's limit for this machine, in place of 40. The text before and after this amendment is the frozen
text, with the words "None yet" at the head of this section. A test removes the amendment and compares
the rest with the SHA-256 that the plan record holds since the freeze.

**Deviation: 16 samples were drawn with the master seed before the run.** Section 8 and item 2 above
forbid that. On 26 December, from 10:50:44 to 10:51:06, I tried a draft of the tests that will come with
the results. One of them computes some of the archived rows again. It took the seed from the
configuration, and I ran it on an archive of made-up rows without thinking of that.

- *What was drawn:* one replication of each of the nine designs of A at 200 rows (all learners and arms),
  of the four of B at 500 rows (all arms) and of the three of F (the arm F5 only). The replications are 0,
  50, ..., 400, in the order of the nine designs. It ran once in each of the two environments.
- *What was read:* for each design the test compared the rows of A first and stopped at the first column
  that differs from the made-up rows. It printed the name of that column, for example "`theta_twin` is
  missing in other rows". No estimate, standard error, leak or coverage was printed or stored. The draft
  (SHA-256 `828485225510c16c...`), its command (`a5d203cae6881e56...`) and all that it displayed
  (`dd740165fafb3411...`) were recovered from the session's transcript and will be archived with the
  results. The command displayed the last 25 lines of each environment; the same draft with the pilot seed
  shows that the lines before them hold no estimate either.
- *The seed stays.* It has been frozen since 3 December, with the rules, the thresholds and the predicted
  values (section 1). Another seed would be a change to something frozen, and one more free choice.
- *The word.* Item 3 calls a change to something frozen a deviation, and nothing frozen has changed. The
  word is used here all the same, so that the report's first paragraph names the event.
- *After the run* every rule is computed once more without these 16 samples. They are read by 112 of the
  625 rules, among them 46 of the 106 at-risk rules of the support and no control of the driver. The
  results name each outcome that changes. Such a change only shows that the rule was at its edge, and it
  decides nothing.
- *What was settled after the draw:* the entry "What explains a failure" below; in the entry "What a failure
  touches" the sentences that begin with "The layout is", "An original that fails", "The positive controls"
  and "The replicates have no such bound", and the difference in law among the causes of a failed
  replicate; the words "Chance is not an explanation" in the report; this entry; and corrections of times
  and counts. No rule, no threshold and no line that computes a number was changed.

**The driver** is `scripts/validate_fold_geometry.py`, with the tests in
`test/validation/test_fold_geometry.py`. It reads the Configuration block from this file and
refuses a block with another hash. It adds one key, `driver`:

| Key | Value | Reason |
|---|---|---|
| `driver.deviations` | one, of sections 8 and 11: before the run, a trial of a test drew 16 samples with the master seed; it printed names of columns and no estimate (amendment 1) | the report's first paragraph prints it |
| `driver.lock_file` | `uv.lock` of `ca29bead9a72c905e6b15abae8dc72e956e77bc2`, with temporalcv 2.2.0 | the block pins the automatic bandwidths of this version |
| `driver.learner_objects` | `Ridge(alpha=1.0)`; `RandomForestRegressor(n_estimators=100, max_depth=5, min_samples_leaf=10, random_state=42, n_jobs=1)` | the block names both learners by the package's names, and #51 will change what the names mean; on 24 December the names gave these objects, with `n_jobs` 1 when `DML_N_JOBS` is 1 |
| `driver.libraries` | numpy 2.4.6, pandas 3.0.3, scipy 1.17.1, scikit-learn 1.6.1, temporalcv 2.2.0 | the versions of the lock file; the driver refuses others |
| `driver.starting_values` | in the row before the first, every recursion is at 0, and `s^2` of D4 at 1 | which row "starts at zero (`s^2` at one in D4)" is about |
| `driver.fixed_b_cubic` | 1.9600, 2.9694, 0.4160, -0.5324 | the coefficients of the recalled cubic, from `fixed_b_critical_value` of the archived `checks.py` |
| `driver.per_fold_pooled_bandwidth` | weights `1 - j/(m + 1)` with the pooled `m`; the lags end with the fold | what the pooled bandwidth does in a fold with fewer rows |
| `driver.coverage_interval` | Clopper-Pearson, from the attempted fits | the "exact binomial 95% interval" |
| `driver.failure_touches` | a control: every rule; a replicate: every rule on the same layout, whatever `K`, and every rule of D2 | which rules a failed control or replicate "touches"; see "What a failure touches" below |
| `driver.replications_per_task` | 10 in A, 100 in B, 2 in F | the grouping of tasks |
| `driver.memory_max_gib` | 16 | the changed value named above |

**What the text leaves open, and what was chosen.**

- **Environment.** `main` now pins temporalcv 2.5.0, whose automatic bandwidth at 1,000 rows is 10
  and not 9. The study therefore runs in the environment of the lock file above. The package's code
  comes from the export of the run's commit. The file with the cross-fitting function,
  `dml_ts/dml/_utils.py`, is the one of `ca29bead`.
- **Helpers** (section 9). The fold constructors, the cosine variance and the cubic are written in
  the driver. The tests compare them with the archived `checks.py` (SHA-256
  `f88b33e2d20f57b3313a94128f07dccefe93d2557bb80fe381967ee105c28e8e`).
- **Intervals.** An interval whose computation raises `ValueError` or `LinAlgError` has failed, like one
  whose standard error is not finite or not positive. Intervals include their ends, and their normal
  critical value is the exact quantile, not 1.96. The training rows of a fold are in the order of
  time, on which the forest's random draws depend.
- **Counts of failures.** The failed intervals of a cell include those of its failed fits. The coverage
  "over the successful fits" divides by the number of successful fits, so that an interval that
  failed in a successful fit counts there as one that does not cover.
- **What a failure touches** (section 6.1). A failed control or replicate "stops the interpretation of
  what it touches", and the text does not define the word.
  - *A failed control touches every rule.* Its prediction holds for any folds (Appendix A, step 5), so
    its failure does not point to the folds of its arm. It points to chance, to the draw of its design,
    or to the lines that every cell uses for the twin, the residuals and the slope. The driver cannot
    tell which.
  - *A failed replicate touches every rule on the same fold layout, whatever the number of folds, and
    every rule that reads D2.* It compares D2 with its original on one layout, so its failure points to
    chance, to that layout, to the draw of D2 or, for the local learners and the forest, to the difference
    in law that section 6.1 names. For a pair of section 7, each of its two layouts counts. The layout is
    the letter of section 5.1: T and Tb are two layouts, although one branch of the driver builds both.
  - A replicate that fails together with its original is read as the original's kind says, as section 6.1
    has it, and does not count as a failed replicate. The four replicates of P4 compare the two cells
    in one rule and have no original: a failure there is one that stands alone.
  - An original that fails while its replicate passes is read as its own kind says, so that an at-risk rule
    counts as failed, as the definition of support has it. The words beside the report then say that the
    replicate passed.
  - So each of the 255 controls and each of the 38 replicates can leave the support undecided. The
    chance that one of the controls fails although its prediction holds is at most 0.02, under the
    condition that P1 names. The replicates have no such bound: where the truth lies at the edge of a rule,
    a replicate fails alone with probability 1/4.
  - P6a, P7 and the `ridge` rules of section 7, which section 6.1 reads as a whole, are stopped in the
    same way: such a prediction holds only if none of its cells is touched, and fails only if an
    untouched cell is shown material. Otherwise it is not decided.
  - The positive controls of P9a stop no reading of the driver: section 6.1 gives that to controls of the
    driver and to replicates, and no rule of the support reads an interval. If one of the 15 fails, the
    intervals or the driver are wrong (section 6.1), and no coverage is interpreted until the cause is
    shown. A defect of the driver would end the reading of the support as well (next entry).
  - The driver takes no failure as explained. It prints every reading on that basis, names the
    unexplained failures, and prints what the reading would be if they were explained. For the
    predictions read as a whole, this second reading is the one that section 6.1 defines.
  - Until 26 December this entry let a failure touch only the at-risk rules on its own arm. 150 controls
    and nine replicates could then fail without any effect on the support. It was changed at 10:43, before
    the deviation above.
- **What explains a failure** of a control or a replicate. Section 6.1 stops a reading "until it is
  explained". An explanation names the cause and shows it by a computation. Chance is not one, as section
  6.1 has it for the at-risk rules. Two causes can be shown:
  - *A defect:* the driver or the environment does something other than this file says. The run is then
    repaired and repeated with the same seed, as an amendment, and no reading of the first run counts.
  - *The difference in law* (section 6.1), in the 11 replicates that have one: the forest, `tknn20` without
    a split, and `tknn5` at 500 rows on T20, Tb20 and N20. The cell of D2 is computed again on the same
    draws, each turned back into the order of D1(0.8), so that ties and random draws fall as in the
    original. This is done for every such failure, whichever reading it favours. The cause is shown if the
    rule then no longer fails, and if the change of its statistic, paired over the replications, exceeds
    four of its standard errors. The reading "if explained" then counts for that failure; with several
    failures the reading is computed again with those that remain.
  - Otherwise the reading as it stands counts. The ridge penalty explains no failed control: in the designs
    of P1 its term has mean zero, because it changes its sign with `X2`, while the weights and the
    treatment do not change.
- **One run, one source.** The first `run` needs an empty folder. It writes a record with the commit, the
  hashes of the driver and of this file, the configuration, the versions and the threads. From then on
  `run`, `check` and `evaluate` refuse the folder if the record is missing, or if it names another
  driver, text, configuration, version or thread setting. **A change to the driver or to this file
  therefore ends a run**, and a later amendment must not get into the export in use. The driver takes the
  commit from the caller's word, so the export is compared with that commit, file by file, before the run.
- **The one-worker check** (section 8) stores the rows that it computes again. The evaluation compares
  them with the stored rows once more. If they are missing or differ, it stops before it writes
  anything; the report of an earlier evaluation would then still lie in the folder.
- **Outputs** (section 9). `draws.csv.gz` is forecast at 178 MB, more than GitHub takes in one file. It
  is not committed: `provenance.json` holds its SHA-256, and the file is attached to the release
  1.2.0. Two files are added to those of section 9: `pairs.csv`, the 324 pairs of section 7, and
  `draws_every_50th.csv.gz`, the rows of the one-worker check. The tests that come with the results
  rebuild every rule and the report from `summary.csv` and `pairs.csv`, and compute some of the rows
  again. The one that rebuilds the two tables from all draws needs the whole file, and says so where
  it is skipped.
- **A stopped run** continues with the missing tasks. A stored part without all of its rows counts as
  missing.

**Pilot.** On 24 December, from an export of `e5e5b13`, with 15 workers: 43 seconds, no failure. A draw
takes 1.50 seconds in A, 0.31 in B and 19.35 in F. A worker used at most 157 MiB, and all of them
together 390 MiB, which the pilot prints and does not store. The forecast for the run is 26
core-hours, 1.7 hours on 15 workers, and half a core-hour for the one-worker check.

**The review of the driver** (item 5 above). A reviewer who had not written the driver wrote one
replication of the study before opening the driver, from sections 1, 4 to 7 and 11, the block, and
temporalcv 2.2.0's code of the forward folds and of the variance. The two were compared on 3,852 rows
with every design, size, learner and arm, 123,162 numbers in all: the largest difference is 1.8e-15. Both
use scikit-learn's forest class, so that for the forest the comparison checks the parameters and the
training rows and not the trees. The fold layouts, the table of section 5.5, the predicted values and
the 625 rules on made-up tables agree as well. The driver of `2f50146` and this amendment had to be
repaired in four places before the run, none of which concerns a number of a replication:

1. It left the support open whenever a control or a replicate failed. Section 6.1 reads a replicate that
   fails with its original as the original, and a failed forecast says nothing about support.
2. It accepted stored parts whose record had been removed.
3. The evaluation did not compare the one-worker check and the record with the run.
4. This amendment left out choices that are now listed above, and divided the coverage over the
   successful fits by the intervals found.

The reviewer also made 34 faulty copies of the driver that no test noticed. One of them is no fault,
since NumPy's `LinAlgError` is a `ValueError`. The tests were extended until they noticed all 113 faults
of a joint list.

On 25 December the same reviewer looked at the repaired driver, `4c78f0a`, once more. No number of a
replication had changed: 2,964 rows of the pilot seed are byte for byte the same as before. The commands
ran to the end at full size on made-up rows. Two points had to be settled before the run: what a failure
touches, and this amendment, which held a false time and sentences that said too much. Of 40 further
faults two change nothing and 16 went unnoticed by the tests; the driver is right in all 16 places.

On 26 December the meaning of "touches" was changed to the one above, and the tests were extended once
more. The four readings were also computed a second time, without the driver's code for them and from the
reviewer's own list of the rules: on 2,800 tables of random outcomes the two agree in every case.

A second reviewer, who had written none of it and had not seen it before, then looked at `c5c23fd`. This
reviewer's own list of the rules and own reading agree with the driver on 20,001 made-up tables; 513 rows of
the pilot seed are byte for byte the same as at `4c78f0a`; and a run on made-up rows that was killed at 915 of
2,700 parts resumed to the same bytes. No fault was found in the numbers, the code of the definition or the
commands. The run had to wait for this text: for the deviation, for what explains a failure, for the three
sentences named there, for three wrong numbers and for the missing executions. Of 25 further faults the tests
had missed nine, and the driver was right in all nine places. The tests now notice every fault of a joint
list of 202, in which a fault that two of us wrote counts once. The reviewer then checked the repairs in
`8ae39f2`. My first version of what explains a failure could have let a chance failure count as explained;
the entry above is the reviewer's, and my own computation finds the same 11 replicates.

**Every execution of the driver before the run of the master seed.** Times are local (UTC-5). "Main"
is the locked environment of the branch, with temporalcv 2.5.0; "freeze" is the one above. The tests
use the pilot seed with the replications 0, 1 and 7, hand-built inputs or made-up rows. The commit hook
and CI run the test file again at each commit, and nothing but pass or fail is read there. One execution
drew with the master seed, by mistake: the deviation above. None read a mean over replications of drawn
samples. After this text four things run before the master seed, and they are listed with the results: the
commit hook, CI, a rehearsal on made-up rows, and the comparison of the export with the commit.

| Time | Code | Environment | What ran | What was read |
|---|---|---|---|---|
| 24 Dec, 20:28 | not committed | main | the exact sums of the predicted values, without a draw | their largest difference from the block, 4.9e-06 |
| 20:28 | not committed | main | seed 9000: four tasks of one replication (D4 and D0 of A, D2 of B, D1(0.8) of F) | times, memory, failures |
| 20:30 to 20:36 | not committed | main, freeze | the test file, five times | pass or fail; three wrong expectations of mine were corrected, and no line of the driver |
| 20:33, 20:36 | not committed | main | the test file on 54 copies of the driver with one deliberate fault each | which test notices the fault: 52 of 54 at first, all after two tests were added |
| 20:35, 20:47 | `e5e5b13`, `2f50146` | main | the commit hook, and six tests by hand before the second commit | pass |
| 20:44 | `e5e5b13` | freeze | the pilot: seed 9000, five replications a cell | times, memory, failures |
| 20:45 | `e5e5b13` | freeze | seed 9000: three tasks at 500 rows with 2, 20 and 1 replications (A, B, F) | the size of the packed files |
| 20:54 to 20:59 | `2f50146` | freeze | the reviewer, seed 9000: all designs, learners and arms of A (replications 0 and 617, and 998 up to 500 rows), all cells of B (0, 57, 4999) and of F (0, 3); six more tasks of A at 200 rows (3) | differences of single rows from the reviewer's own computation, and from faulty copies of it |
| 21:06, 21:13 | `2f50146` | freeze | the reviewer: the test file on the driver, and on 38 faulty copies of it | pass or fail |
| 21:17, 21:45 | `2f50146` | freeze | the reviewer: `run` and `check` on B with two replications, with seed 9000 in the place of the master seed | messages, equality of files |
| 21:24 to 21:40 | `2f50146` | freeze | the reviewer, seed 9000, replication 0 at 200 to 1,000 rows (D0 of A, D2 and D1(0) of B) | bandwidths, failure messages and counts, whether another package is refused |
| 21:00 to 21:47 | `2f50146` | freeze | the reviewer: rules, readings, report and commands on made-up tables and rows, without a draw | outcomes and messages for made-up numbers |
| 23:00; 25 Dec, 08:27 to 10:00 | not committed | main, freeze | the test file after the repairs, or tests of it | pass or fail. What failed was the test of this amendment's table, which was not written yet, and wrong expectations in the tests. In the end all passed in both environments |
| 25 Dec, 08:29, 08:30, 09:37 | not committed | freeze | the test file on the joint list of faulty copies, three times | which test notices the fault. The first run was void, because this amendment did not list the new keys yet; the second left three faults unnoticed, for which tests were sharpened |
| 25 Dec, 10:04 to 10:35 | `4c78f0a` | freeze | the reviewer: the test file on the driver, on the joint list and on 40 more faulty copies | pass or fail, which test notices the fault |
| 10:05 | `2f50146`, `4c78f0a` | freeze | the reviewer, seed 9000, all cells: A (replications 0, 1), B (0, 1, 50, 9999), F (0) | whether the stored files are equal |
| 10:10 to 10:14 | `4c78f0a` | freeze | the reviewer: `run`, `check` and `evaluate` with seed 9000 in the place of the master seed, with 10, 100 and 2 replications a cell in A, B and F | messages, times, the result of the one-worker check, whether the files are equal to those of `2f50146`. The tables and the report were deleted unread |
| 10:07 to 10:41 | `4c78f0a` | freeze | the reviewer: the commands, the rules, the readings and the report on made-up rows and tables, at full size once, and with damaged, missing or changed files | messages, times, equality of files, outcomes for made-up numbers |
| 10:32, 10:38 | `4c78f0a` | freeze | the reviewer: the import, and the record in two trees | parameters of the learners, whether the records are equal |
| 10:39, 10:40 | `4c78f0a` | freeze | the reviewer: `fit_arm` on six samples of the reviewer's own, not of the study's streams, on the right and on wrong folds | single estimates |
| 26 Dec, 09:47 to 10:26 | not committed | main, freeze | the test file, seven times, and twice only its list of tests | pass or fail. In the first run, before the driver was changed, the 15 tests of the new reading failed as they should; in the end all passed in both environments |
| 09:50, 10:20 | not committed | freeze | the test file on the joint list of 182 faulty copies, twice | which test notices the fault: 179 at first, all after three tests were sharpened |
| 10:19, 10:20 | not committed | freeze | the readings on 2,800 tables of random outcomes, twice | whether they agree with the second computation. The first comparison was void, because my script looked for one prediction under a wrong name |
| 10:45 to 10:50 | `4c78f0a`; a trial merge of `c5c23fd` with `c265767` | freeze | seed 9000, all cells: A (replications 0, 1), B (0, 1, 50, 9999), F (0); the test file; `run`, `check` and `evaluate` at full size on made-up rows | whether the stored files are equal; pass or fail; messages, times, the report of made-up numbers |
| 10:50, 10:51 | the trial merge | main, freeze | **the deviation above, 16 samples of the master seed**: a draft of the archive's tests on the made-up rows | names of columns; pass or fail |
| 10:52 to 10:54 | the trial merge | main, freeze | seed 9000: the same 16 replications with this seed, and the repaired draft on their rows; the rules on made-up rows with and without the 16 samples | pass or fail; counts for made-up numbers |
| 10:56 | the trial merge, not committed | freeze | five tests of the text of this amendment and of the report, on two copies | pass or fail |
| 10:50 to 11:10 | `4c78f0a`, `c5c23fd`, `adbadc6` | freeze | the second reviewer, seed 9000: six cells of A (D4 at 1,000 rows: replication 2; D2 at 200: 3, 4; D3(0.95) at 500: 2; D5 at 1,000: 7; D0 at 200: 11; D1(0.95) at 1,000: 5), all cells of B (5, 6, 777), two cells of F (D2: 3; D1(0.95): 4) | whether the stored files are equal |
| 10:53 to 11:12 | `c5c23fd` | freeze | the second reviewer: the rules, the readings and the report on made-up tables, and on five faulty copies | outcomes and text for made-up numbers |
| 10:57 to 11:10 | `4c78f0a`, `c5c23fd`, `adbadc6` | freeze | the second reviewer: the test file on the three drivers and on 25 faulty copies | which tests fail |
| 11:01 | `c5c23fd` | freeze | the second reviewer, seed 9000: the 13 samples of A and B at the replications of the deviation, against the made-up rows | names of columns that differ |
| 11:02 to 11:12 | `c5c23fd` | freeze | the second reviewer: the commands on made-up rows at full size; runs that were killed and resumed, with parts cut short; folders and environments that must be refused; the rules without the 16 samples | messages, times, memory, whether files are equal, counts for made-up numbers |
| 11:02 to 11:06 | `adbadc6` | freeze | `run`, `check` and `evaluate` at full size on made-up rows | messages, times, whether the files are equal to those of the trial merge |
| 11:16 to 11:22 | not committed | main, freeze | the new tests, the test file three times, and the test file on the joint list of 202 faulty copies | pass or fail, which test notices the fault. Two of the new tests failed before the text and the driver were changed, as they should |
| 11:49 to 11:55, 12:00 to 12:01 | `8ae39f2` | freeze | the second reviewer: single fits on samples of the reviewer's own, not of the study's streams: D1(0.8), its reversal and the reversal turned back (up to 300 samples a cell); the designs of P1 at 1,000 rows (24 samples each), with and without outcome noise, penalty 1 and 1e-8. One start at 11:52 was void, because a helper failed on import | largest differences of single estimates; ratios of standard deviations |
| 11:55 to 11:56 | `8ae39f2` | freeze | the second reviewer, seed 9000: the cells and replications of 10:50 once more; the test file | whether the stored files are equal; pass or fail |
| 11:56 to 11:57 | `8ae39f2` | freeze | the second reviewer: the recovered draft with seed 9000 in the place of the master seed (A at 200 rows: 0, 50, ..., 400; B at 500 rows: 50 to 200; F, arm F5: 100 to 200), on made-up rows | names of columns, pass or fail |
| 11:58 | `8ae39f2` | freeze | the second reviewer: the test file on 25 faulty copies; the report for two made-up outcomes | which test notices the fault; text |
| 12:03, 12:04 | `8ae39f2` | freeze | single fits on samples of my own, D1(0.8) and the same samples reversed, for the cells of the 38 replicates (8 samples a cell, 2 for the forest) | largest differences of single estimates |

## Appendix A. The first-order boundary derivation (ours)

**This derivation is ours.** It is not taken from a paper, and it makes no claim of novelty:
the literature was not searched for it beyond section 3. Before the two sets of weights are set
equal, the score expands into the four terms of the plug-in expansion of Ciganovic and
co-authors (`ciganovic2026dmltimeseries/main.tex:336-349`, read); everything else here is ours.
It has been checked by algebra and by evaluating the sums, and not by simulation. The sums of
steps 2 to 4 for `tknn5` are evaluated independently by the script of section 11, which
reproduces the predicted values of the configuration to 0.00001.

**Assumptions.**

1. Both nuisances are fitted by the same linear smoother: the prediction for a scored row `t`
   is `sum_s w_ts y_s` over its training rows `s`, with the same weights for the outcome and
   for the treatment.
2. The weights depend on the controls and on the row indices only, not on `Y` or `T`.
3. `(v, e)` is jointly stationary with finite second moments, with `g_ve(h) = E[v_{t+h} e_t]`
   and `g_v(h) = E[v_{t+h} v_t]`, and `g_ve(0) = 0`.
4. The smoother reproduces the two regression functions, so that its error is the smoothed
   disturbance. (Here both are linear in the controls and the ridge penalty is small.)

**Step 1, the residuals.** Under 1 and 4, `Tr_t = v_t - sum_s w_ts v_s`, and
`Yr_t - theta Tr_t = e_t - sum_s w_ts e_s`. The treatment's part of the outcome cancels because
the weights are the same.

**Step 2, the numerator.** With `N = sum_t Tr_t (Yr_t - theta Tr_t)` over the scored rows,

    E[N] = sum_t [ - sum_s w_ts ( g_ve(s-t) + g_ve(t-s) )
                   + sum_s sum_r w_ts w_tr g_ve(s-r) ].

The first sum is the **leak**: scored disturbances against training disturbances. With
`c(h) = g_ve(h) + g_ve(-h)` it is `- sum_t sum_s w_ts c(s-t)`. The second is the **product
term**: the two nuisance errors against each other.

**Step 3, the twin.** Its training rows are independent of the scored rows, so the first sum
has expectation zero for it and the second is unchanged: `E[N'] = sum_t sum_s sum_r w_ts w_tr
g_ve(s-r)`.

**Step 4, the denominators and the prediction.** `E[sum Tr^2] = sum_t [ g_v(0) - 2 sum_s w_ts
g_v(s-t) + sum_s sum_r w_ts w_tr g_v(s-r) ]`; the twin's is the same without the middle term.
To first order the bias of each estimate is the ratio of the two expectations, and the
predicted leak is

    q = E[N] / E[sum Tr^2]  -  E[N'] / E[sum Tr'^2].

The twin's own bias, `E[N'] / E[sum Tr'^2]`, is the product term. For the local learner in D1
it is positive and does not shrink with `n`, because `k` is fixed: with `k` contiguous
neighbours it is `(1/k^2) sum_{h=1}^{k-1} (k-h) 0.5 (1-rho) rho^(h-1)` over the denominator,
which is +0.0263 at `k` = 5 and `rho` = 0.8. This is why the local learner is a control and
not an estimator, and why P8 is a prediction.

**Step 5, exactness without cross-covariance.** If `e` has mean zero and is independent of
`(v, X)`, then under 1 and 2 `Yr - theta Tr` is linear in `e` given `(v, X)`, and `Tr` does not
depend on `e`. Both estimates are then unbiased apart from the smoother's own bias, whatever the
serial dependence of `v` or of `e`, their marginal laws or their reversibility. This is P1. The
smoother's own bias, for these learners the term of the ridge penalty, does not involve `e`. It
enters both estimates, but not with equal expectation, because their denominators differ (step
4); it is second order (inferred), and rule Z keeps its rate only if the term is small against 4
MCSE (section 6.1).

**Step 6, what first order drops.** (a) The difference between the mean of a ratio and the ratio
of the means, which is of order `1/n_s` for each estimate. (b) For the local learner, the ridge
part: its weights are of order `p / n_train` on every training row. (c) The smoother's bias
under assumption 4. (a) and (c) were neither computed nor simulated. (b) was evaluated before
the freeze, by exact sums with the expected ridge weights of step 7, which are an approximation.
Putting the ridge part back changes the leak by 0.6% to 8.3% (the largest for F20 at 200 rows
and `rho` = 0.95), and lowers the twin's bias in the cells of P8 by 2% to 16%: by 16.0% for F20
at 200 rows in D1(0.8) and 11.9% in D1(0), and by 9% to 10% for N20, R20 and Tb20 at 200 rows.
In D1(0.95), which P8 leaves to description, it lowers the twin's bias by about 20% (20.2% for
F20 at 200 rows). **The predicted values stay those of the local learner's own weights**, and
these figures are the forecast of what (b) adds. The 20% of rule V is the allowance for all
three parts: in the worst cell of P8, (b) leaves about 4% of `q` for (a) and (c). Where the
predicted value is close to zero, the 4 MCSE of the rule is the allowance.

**Consequences, each with the step it comes from.**

1. **For a learner under assumptions 1 to 4, to first order, only the cross-covariance of the
   two disturbances leaks** (step 2). Under assumptions 1 and 2 alone, and exactly, serial
   dependence of `v` alone or of `e` alone changes the variance and not the mean, apart from the
   smoother's own bias, when `e` is independent of `v` and of the controls (step 5).
2. **For a learner under assumptions 1 to 4, to first order, the leak has no direction** (step
   2). `c(h) = c(-h)` under stationarity, so a training row at distance `h` counts the same
   before or after the scored row. In D1 a training row before the scored row leaks through the
   outcome's nuisance, and one after it through the treatment's. Forward folds are free of it
   only if a scored row's treatment disturbance is uncorrelated with earlier outcome errors, and
   its outcome error with earlier treatment disturbances.
3. **The size is the number of boundary sides, times the reach, times the learner's weight**
   (step 2, with the weights of the local learner). A run of `m` scored rows whose `k` nearest
   training rows lie beyond one boundary contributes, in D1,
   `(0.5/k) (1 - rho^k) (1 - rho^m) / (1 - rho)` to the sum, and
   `q ~ - B * that / (n_s E[Tr^2])`, with `E[Tr^2]` near `Var(v) (1 + 1/k)`. `B` is `K` for
   the forward, progressive and reverse arms and `2(K-1)` for the two-sided arm; `n_s` is the
   number of scored rows. Hence the ratios between geometries at equal `K`: reverse to forward
   `n_s(F)/n`, near `K/(K+1)`; two-sided to forward near `2(K-1)/(K+1)`; progressive to forward
   near `2K/(K+1)`, each shrunk a little where the runs are short. A learner whose weights are
   of order `p/n` on every row has a leak of order `p B L / n^2`, which is forecast to be
   immaterial at every `K` of this study (P6a gives the forecast). The closed form agrees with
   the exact sum within 3% in the two cells where I compared them (F20 at 500 rows, T20 at
   1,000 rows, `rho` = 0.8); the predictions use the exact sum.
4. **A buffer of `b` rows multiplies the leak by about `rho^b`** in D1 (step 2: every distance
   grows by `b`). In the cells of P5 the exact sums lie 0.2% to 5.8% below `rho^b`. With
   neighbours left out, `b` is a block.
5. **The no-split arm leaks at every row** (step 2 with the row's neighbours on both sides and
   the row itself): -0.075 for `tknn5` at `rho` = 0.8.

**Two remarks on scope.**

- **Unequal weights.** If the two nuisances use different weights, step 1 leaves the term
  `theta sum_s (w^T_ts - w^Y_ts) v_s` in `Yr - theta Tr`, and the bias then has a part that
  involves the autocovariance of `v` and no cross-covariance; the leak's symmetry in direction
  (consequence 2) is lost as well. Ridge and the local learner have equal weights. A forest
  does not, and its weights depend on the outcomes; it is outside the derivation (P7), and it
  is not run in the designs where this term would be the only one (section 10).
- **Step 7, the expected ridge weights.** For P6 the ridge weight of training row `s` on scored
  row `t` is replaced by its expectation for a linear fit with an intercept on `p` independent
  AR(1) controls, `(1 + p * 0.8^|s-t|) / n_train`. This is an approximation of ours and is used
  for forecasts only.

**The forecasts of noise (inferred).** Where a forecast of `|q| / MCSE` or of an `SD` is given,
the variance of `N`, and that of `N/A - N'/A'` with each estimate over its own expected
denominator of step 4, `A = E[sum Tr^2]` and `A' = E[sum Tr'^2]`, were computed from the same
weight matrices as if `v` and `e` were independent white noise. In D1 they are neither exactly;
the forecasts guided the choice of cells and of replications and gate nothing.
