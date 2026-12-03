# What the literature implies, set against the code

Code references are to `main` at `5c34138`. A name in code type such as `ciganovic-larger-side`
is an entry of the [source checks](source-checks.md). "Pinned" means that a test asserts the
number; where no test asserts it, the entry says who computed it.

No statement below is a claim that the package is calibrated or that a defect is fixed. Each
either describes what the code does, reports what a source says, or names a number and the test
that pins it.

## 1. Fold schemes for one series (#52, #53, #57)

**Literature.** Six schemes were read for this audit. Each states the condition that justifies
it.

| Scheme | Trains on | Buffer | Condition the authors give | Source checks |
|---|---|---|---|---|
| Lewis and Syrgkanis, one series | earlier blocks only; the second half of the blocks is scored | none | a martingale structure | `lewis-progressive`, `lewis-second-half` |
| Semenova et al. | both sides, less the neighbouring blocks | one block on each side | beta-mixing | `semenova-neighbours`, `semenova-mixing`, `semenova-fold-count` |
| Ballinari and Wehrli | both sides, less a buffer | `k_T` rows, at least the horizon | their dependence assumptions; fixed-bandwidth critical values advised | `ballinari-two-sided`, `ballinari-buffer`, `ballinari-fixed-b` |
| Yu et al. | outside the validation fold and its buffer | grows with the sample | geometric beta-mixing | `yu-buffer`, `yu-buffer-rate`, `yu-two-sided` |
| Ciganovic, D'Amario and Tancioni | the larger side only; both sides for the central fold of an odd K | none | conditional stability; time reversibility for the reversed blocks; HAC variance | `ciganovic-larger-side`, `ciganovic-fold-rule`, `ciganovic-no-buffer`, `ciganovic-not-independent`, `ciganovic-hac` |
| Tan et al. | a rolling window that ends where the test window starts | none | negligible cross-fitted nuisance errors; classical OLS variance | `tan-forward-rolling`, `tan-no-buffer`, `tan-variance` |

Three conditions of the table are not among the source checks. They were read in the cached
sources at the lines given: geometric beta-mixing (Yu et al., `main.tex:28`), negligible
cross-fitted nuisance errors (Tan et al., `main.tex:528`) and time reversibility for the
reversed blocks (Ciganovic et al., `main.tex:382`).

**Code.** `TemporalPLRDML` by default trains on earlier rows only, in an expanding window, with
`gap=0` (`dml_ts/dml/temporal_plr_dml.py:336-338`, `:391-400`). Every row with an out-of-fold
prediction is scored, which leaves the first block unscored. The variance is one Bartlett
estimate over the pooled scores with a normal critical value (`:595-612`).

**Implication.** The default matches none of the six schemes read here exactly. Its training
rule (all earlier rows, no buffer) is that of Lewis and Syrgkanis's progressive scheme, from
which it differs in scoring every block after the first, where they score the second half, and
in stating no martingale condition. With Tan et al. it shares forward training on adjacent
windows, and it differs from them in the expanding window and the HAC variance.

Among the schemes without a buffer, Lewis and Syrgkanis rest on a martingale structure, Tan et
al. use a classical variance, and Ciganovic et al. pair no buffer with a HAC variance under
conditional stability (`ciganovic-hac`). The default pairs no buffer with a HAC variance as
Ciganovic et al. do, but it trains forward only, where they train on the larger side, and the
package states no stability condition. Which condition a fit rests on is not stated by the
package (#52, #57).

**A derivation of this audit, not a result.** It covers a learner whose two nuisances are the
same linear smoother, with weights that do not depend on the outcomes; ridge is one, a forest
is not. For such a learner, to first order, a fold boundary biases the estimate only through
the cross-covariance of the two residuals at the lags that its weights reach, and by the same
amount from either side. If that holds, a buffer can matter for such a learner only if it
gives weight to temporally near rows. No run in the repository has used
a learner that weights rows by closeness in time itself: the Python files of `dml_ts/`,
`scripts/`, `test/`, `examples/` and `docs/audits/` name no nearest-neighbour, kernel-ridge,
Nadaraya-Watson, lowess, support-vector or Gaussian-process regressor. Tree ensembles weight
training rows that are near in the controls, and with persistent controls such rows tend to
be near in time. The mathematical review ran boosted trees and a forest at gaps 0, 2, 5 and 10
(`docs/audits/2026-11-22_mathematical_review/summary.csv`, the 49 rows of study
`refute_f3_trees`); those cells were not examined against this derivation. The derivation and
the predictions that would refute it are in the fold-geometry protocol
(`docs/plans/active/2026-12-03_fold_geometry_protocol.md`, pull request #112; the path
resolves once that pull request has merged); nothing has been run under it.

**Yu et al.** (September 2026) is a two-sided scheme with a buffer that the table of regimes
of #57 lacks. That table in turn names a scheme that the table above lacks: Gonçalves et al.
(neighbours left out), which the mathematical review read
(`docs/audits/2026-11-22_mathematical_review/literature.md:177-183`) and which is not among
the source checks of this audit.

## 2. The long-run variance (#54, #56)

**Literature.** Lazarus et al. recommend a truncation parameter of `1.3 sqrt(T)` with fixed-b
critical values where Newey-West tests are used (`lazarus-rule`). The same abstract finds
advantages, for tests of a single restriction, in an equal-weighted cosine test whose fixed-b
critical values are t or F; that sentence is not among the source checks. Ballinari and
Wehrli advise fixed-bandwidth critical values (`ballinari-fixed-b`).

**Code.** temporalcv 2.2.0 uses the Bartlett weight `1 - k/(bandwidth + 1)` (`hac.py:214`) and
the automatic bandwidth `floor(n ** (1/3))` (`hac.py:355`); `TemporalPLRDML` applies a normal
critical value (`dml_ts/dml/temporal_plr_dml.py:607-612`).

**Implication.** Part of the shortfall of the default interval is deterministic. For AR(1)
scores with autocorrelation 0.64, the expectation of the Bartlett estimate at the automatic
bandwidth, as a fraction of the variance of the mean and expressed in standard errors, is

| Scored rows | Bandwidth | Root of the expected variance estimate, as a fraction of the true SE |
|---:|---:|---:|
| 100 | 4 | 0.7552 |
| 270 | 6 | 0.8248 |
| 500 | 7 | 0.8496 |

and 0.4351 at 100 rows for autocorrelation 0.9025. These four are pinned, to six decimals, by
`test_bartlett_expectation_on_ar1_scores_is_short_of_the_variance_of_the_mean`
(`test/dml/test_formula_contracts.py`, pull request of the oracle tests), which sums
temporalcv's own estimate over the Cholesky columns of the covariance. The test runs no
estimator. Its scores have an autocorrelation of exactly `r**k`, which the scores of a fit
only approximate, and it does not assert that `TemporalPLRDML` makes this call; that is read
from the source (`dml_ts/dml/temporal_plr_dml.py:595-599`).

Three statements of this audit's plan were wrong and are withdrawn (see
[corrections](corrections.md), part 3). The fraction 0.858 at 500 rows is the limit for a
fixed bandwidth, not the finite-sample expectation, which is 0.8496. The coverage that a
normal approximation derives from the fraction (90.7% from 0.858, 90.4% from 0.8496; computed
for this audit, not pinned) is not a ceiling. At 415 scored rows the fraction is 0.848, which
would give 90.3% (computed by the review of this record; not pinned). The archived oracle fits of 22 November for the design with both residuals AR 0.8
(study `refute_f4`, variant `oracle`, 500 rows of which 415 are scored, 2,000 fits) cover 88.4%
(`docs/audits/2026-11-22_mathematical_review/summary.csv:345`, column `coverage_nw`). In that
cell the mean standard error is 0.827 of the sampling SD, and the standard error varies from
fit to fit, with a coefficient of variation of 0.16. With every standard error replaced by
their mean the intervals would cover 90.0%. With the standard errors permuted across the fits
they cover 88.7% on average (2,000 permutations, 95% of them between 87.9% and 89.4%), which
the 88.4% of the fits as paired does not differ from. The correlation of the standard error
with the absolute error is 0.03 (0.02 by rank). A standard error that varies independently of
the error therefore reproduces the shortfall; these draws show no contribution from the
pairing of the two. These figures were computed for this audit from the archived draws
(`docs/audits/2026-11-22_mathematical_review/draws.csv.gz`, column `se_nw` against `error`,
with the normal critical value); no test pins them.

With the Lazarus rule at 500 rows (weights `1 - k/30`) the exact fraction is 0.932 and not
0.963, which is the limit. The figure 0.932 comes from the independent refutation pass; the
review of this record reproduced it (0.9322). No test pins it.

## 3. What the partially linear slope estimates (#55, #51)

**Literature.** In a regression that is linear in the controls (a local projection with
controls), the weights on marginal effects can be negative when the conditional mean of the
treatment is not linear in the controls, and are positive when the
controls are a saturated set of dummies (`kolesar-negative-weights`, `kolesar-dummies`). With
a quadratic dose response, the residual-on-residual slope is the average partial effect when
the treatment residual has zero mean and zero third moment (`schaper-moments`); with a cubic
term the residual must also have a kurtosis of 3 (`schaper-cubic`).

**Code.** Before this audit one exact weighting test existed (the variance-weighted 1.470588 in
`test/dml/test_scientific_oracles.py`).

**Implication, pinned by tests of the oracle pull request.** The tests run the
cross-sectional estimators; none runs `TemporalPLRDML`. Of #55 they touch only the items on
how the slope weights marginal effects; its items on the estimand, the horizon, the timing of
`X_t` and the scored population are untouched.

- On a population of three equal strata with effects 1, 1 and 5 and treatment shares 1/50,
  45/50 and 49/50, a treatment regression that is linear in the stratum gives the slope
  -1563/1769 = -0.8836 although every effect is positive; a saturated treatment regression
  gives 519/323 = 1.6068. `fwl_estimate`, `robinson_estimator` and `double_ml` return these
  to 1e-12.
- With `Y = g0(Z) + g1(Z) X + g2(Z) X^2`, `X = r(Z) + nu` and `nu` independent of `Z` with mean zero, the slope
  equals the average partial effect plus `E[g2] E[nu^3] / E[nu^2]`. The term was derived for
  this audit and is not quoted from a source. Symmetric noise is enough for a quadratic and
  not for a cubic: with a term `X^3` and noise on -1 and 1 the slope is 13.5 against an
  average partial effect of 15.5. The tests pin that two-point case only. The general
  condition for a cubic, a kurtosis of 3, is Schäper's (`schaper-cubic`), and no test asserts
  it.

## 4. The series mode of the dynamic g-estimator (#50)

**Literature.** The single-series algorithm of Lewis and Syrgkanis is block-wise and
progressive (`lewis-progressive`, `lewis-second-half`).

**Code.** The docstring of `mode="series"` still credits them for a stationary distributed-lag
fit (`dml_ts/dml/dynamic_g_estimation.py:32-34`).

**Implication.** Filed as #50 on 22 November 2026, which also specifies the feedback test and
the change to the generator. This audit adds nothing to it.

## 5. Panels with period effects (#110, #107)

**Literature.** Demeaning across units within a period correlates the data and breaks the
independence that cross-fitting relies on; Wu, Sun and Xiao change the folds, taking the
cross-section mean from a different fold (`wu-demeaning`, `wu-other-fold`). Fuhr and Papies
discourage reading the standard errors of their panel estimators and call the variance under
cluster and time dependence with cross-fitting unsettled (`fuhr-variance`). Wu, Sun and Xiao
state a valid variance estimator for their own estimators, with their changed folds
(`wu-variance`); this audit read neither that estimator nor its proof, and so does not say
whether it carries over. No passage read for this audit gives a variance estimator for the
layout below, in which the period effects of a held-out unit come from the training units.

**Code.** With `fixed_effects="time"` a held-out unit's period effects are the period means of
the training units (`dml_ts/dml/_panel.py:347-349`). With `"twoway"` they are the date effects
that the two-way absorption estimates on the training rows (`:351`), subtracted from the
held-out rows at `:359`. The variance is CR1 by unit by default (`inference="unit_cluster"`,
`dml_ts/dml/temporal_plr_dml.py:1116`; computed at `_panel.py:220-221`), with a normal critical
value (`dml_ts/dml/temporal_plr_dml.py:1271`).

**Implication.** The mechanism that #110 calls plausible is in the code. Whether it accounts
for the whole shortfall that #110 reports is not established here. For period effects alone
and uninformative controls, with `n` units, `K` folds of equal size,
`m = n (K - 1) / K` training units and `r = K / (K - 1)`, two held-out residuals of one period
have covariance `1 + 1/m` (one unit), `1/m` (two units of one fold) and `-r^2 / n` (two units
of two folds). At 24 units and 3 folds the pairs of units add 7/289 and 36/289, relative to
the sum of the units' own score variances, to the variance of the summed scores. With 16 periods and standard-normal treatment and noise, the root of the
expected unit-clustered variance is 0.928 of the root mean squared error; 0.962 at 6 folds and
0.975 at 24 folds, where the fit is the regression on period-demeaned data. These are pinned
by `test/dml/test_panel_cross_fold_dependence.py` (oracle pull request); each of the three
fractions is the root of a ratio of two expectations, each averaged over 2,000 treatment paths,
and is asserted to within 0.002. More folds reduce
the shortfall and do not remove it.

These fractions are not the 0.86 that #110 reports (0.867 in the stress study's own run:
`docs/audits/2026-11-19_time_series_dml/10-property-tests-and-falsification.md:27`, and
`docs/CURRENT_STATUS.md:59` at `5c34138`, line 60 once this pull request has merged). They are
for a stripped design (`fixed_effects="time"`, a control column of zeros), and they are ratios
of root mean squares, where #110 reports the mean standard error over the sampling SD. The
review of the tests reports that the fractions depend little on the number of periods (0.923
at 4, 0.930 at 64), fall with heavier tails of the treatment (0.915 for t(3)), and are the
same with unit and period effects when the controls carry no information. The author did not
re-run those. A review of this record recomputed them with the helpers of the test file, at
24 units and 3 folds over 2,000 treatment paths: 0.9232 at 4 periods, 0.9295 at 64, 0.9153 for
a t(3) treatment at 16 periods, and 0.9282 with unit and period effects against 0.9284 with
period effects alone. No test pins these.

For the configuration of #110 itself (unit and period effects, ridge on the nine-column
dictionary, 24 units by 16 periods) the independent refutation pass computed, exactly at the
true slope: a same-fold share of 0.062 to 0.065 and a different-fold share of 0.230 at 3 folds,
and standard-error fractions of 0.877, 0.925, 0.946 and 0.952 at 3, 6, 12 and 24 folds. No
test in the repository pins these. Two figures of this audit's first derivation, which the
refutation pass was asked to break, are withdrawn: the fraction 0.933 for period effects
alone, and the rule `4qr/(np)` for the addition from the dictionary. One difference from #110
is unresolved: the issue reports a same-fold share of 0.013 to 0.054.

## 6. Learner selection (#51)

**Literature.** Contested: selection by predictive loss (`ballinari-loss`) against a
stability rule (`ciganovic-tuning`).

**Code.** Fixed learners, not standardized.

**Implication.** The literature read here supports nothing beyond what #51 already asks:
standardize and tune inside the training folds.

## 7. A randomized null for one series (#56)

**Literature.** In a time-series experiment the HAC variance is conservative for the
design-based variance, and consistent when the treatment probability is constant and the
effect homogeneous over time (`lin-conservative`, `lin-consistent`).

**Code.** The repository already fits `TemporalPLRDML` under a randomized treatment on a real
series. The bike-share pilot assigns simulated treatments with known probabilities to the
observed dates and plants effects of 0 and 200
(`docs/audits/2026-11-19_time_series_dml/pilots/bike.py:40-51`, `:97-173`); the audit of 19
November reports that 1,600 such fits covered the planted effect in 64.5% to 72.0%
(`docs/audits/2026-11-19_time_series_dml/README.md:55`). The London replay re-randomizes price
by date and plants shifts of 0 and 0.18, with a difference in means and no estimator of the
package (`docs/audits/2026-11-19_time_series_dml/field/london/replay.py:225-305`); a tier 2
test runs both shifts (`test/validation/test_london_field_benchmark.py:43-56`). This audit did
not establish whether either states a pass rule for the size of an interval under the null.

**Implication.** A null design with a pass rule is in the fold-geometry protocol. This audit
did not compare that design with the two studies above.

## 8. The Italian bank-capital series (#53)

**Literature and code.** The authors' reverse cross-fitting gives −0.14381% for the two-quarter
response of real GDP; the repository's replay runs the authors' own scripts
(`docs/audits/2026-11-19_time_series_dml/external/sequential/italy.py:133-148`). The
repository's forward fits on the same series give −0.01787% on the authors' rows (39 of 54
origins scored) and −0.10276% on contiguous calendar windows (36 of 51 origins scored;
`docs/audits/2026-11-19_time_series_dml/11-external-replication-benchmarks.md:13-15`). The
repository holds no reverse cross-fitting code of its own (searched: `dml_ts/`, `scripts/` and
the audit scripts).

**Implication.** A reverse cross-fitting arm of any study needs a new, study-local fold
constructor, checked against the authors' fold rule (`ciganovic-fold-rule`).

## 9. A published target for `PanelDML` (#107, #84)

**Literature.** Clarke and Polselli's simulation table (100 replications, `theta = 0.5`,
N = 4000, T = 10, five folds; `clarke-design`, `clarke-folds`): correlated random effects with
lasso, bias 0.009 and SE/SD 1.235 (`clarke-cre`); exact first differences with lasso, 0.005 and
1.050 (`clarke-fd`); the approximate within-group transform with lasso, bias 0.977
(`clarke-wg`).

**Code.** `PanelDML` offers `cre` and `first_difference` after their Sections 5.1.1 and 5.1.2
(`dml_ts/dml/_panel.py:21-25`) and no longer offers the approximate transform (#84). The design
gate of 27 November quotes the within-group biases of the table
(`docs/plans/active/2026-11-27_paneldml_design_gate.md:14-17`) and ran the repository's own
designs only.

**Implication.** The table is a published target for `PanelDML`, and its within-group rows are
the published counterpart of #84. No script in the repository replays it (searched the Python
files of `scripts/`, `dml_ts/`, `test/`, `docs/audits/` and `docs/plans/` for the authors'
name: only docstrings of `_panel.py` name them, at lines 22, 505 and 611). A replay is a small
external benchmark.

## 10. Missing literature (#110, #81)

By title, neither December corpus holds a work on inference with few clusters, on cluster
variance beyond Chiang et al. (`chiang-k2`), or on the block bootstrap. The titles of the
registry of 177 works and of the catalogue of 161 were searched for "cluster", "bootstrap",
"few", "small sample", "finite sample", "wild", "jackknife", "degrees of freedom" and
"resampl". Besides Chiang et al. the search matches two titles of the catalogue of 161: one
that contains "wildfire", and "Small Samples and Short Panels: Evaluating Policy Evaluation
Methods with Realistic Data", which was not read for this audit.
A search of titles does not find a work that treats a variance within another subject: Wu, Sun
and Xiao state a variance estimator for their panel estimators (`wu-variance`), and it was not
read.

The PanelDML study has a cell of 20 units
(`docs/audits/2026-11-28_paneldml_study/README.md:227`) and the stress study's panel has 24
(`scripts/validate_falsification.py:73`); `PanelDML` applies a normal critical value. The
[acquisition list](acquisition-list.md) names 35 works, each checked against Crossref and
none read. No text on #110 or #81 should cite that literature before it is read.

## 11. An upstream defect that the kernel test avoids

temporalcv 2.2.0 computes the automatic bandwidth as `floor(n ** (1/3))` in floating point
(`hac.py:355`). At every perfect cube checked from 64 upward the result is one too small (64
gives 3, 125 gives 4, 1000 gives 9). The installed function was run at the cubes of 2 to 40:
it is right at 8 and 27 and one too small from 64 to 64,000. The expression of `hac.py:355`
was evaluated at the cubes of 4 to 199 and is one too small at each. It is recorded upstream
as temporalcv#59, which is open. These results were computed for this audit; no test pins
them. The kernel test of section 2 uses sample sizes that are not perfect cubes.
