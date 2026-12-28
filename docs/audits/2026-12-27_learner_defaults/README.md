# The learner defaults of 1.2.0: two studies (2026-12-27)

Release 1.2.0 changes which learner the estimators fit when none is named (#51). Two questions were left to
a measurement, and this folder holds both.

1. **`RollingWindowDML` keeps `"random_forest"`.** The owner's rule of 2026-12-24 gives it the new default,
   `"ridge_boosting"`, only if in the study of rolling windows behind Chapter 6 the new learner's error is
   not the larger one. It is the larger one: an RMSE of 0.180 against 0.135 over 700 windows.
2. **`"ridge_boosting"` and `"lasso"` choose two penalties apart, which biases the slope where there are
   many controls for few rows.** With 150 controls for 200 rows the default multiplies the effect by 0.92
   and the lasso by 0.89. One penalty for both models multiplies it by exactly 1, and is no remedy there.
   The description of the learners in `dml_ts/dml/_learners.py` quotes these figures.

## Files

| File | What it holds |
|---|---|
| `rolling_default.py` | The first study: its rule, fixed before the first fit, and the driver |
| `rolling_default_draws.csv.gz` | 4,200 fits of a window: series, learner, fold layout, center, estimate, standard error, the effect at the center and the mean effect of the scored rows |
| `rolling_default_summary.csv` | One row for each fold layout and learner |
| `rolling_default_run.json` | Commit, versions, times, and the rule applied |
| `penalties_apart.py` | The second study: its design, its arms and the driver |
| `penalties_apart_draws.csv` | 1,152 fits: dataset, arm, effect, estimate, standard error, whether the 95% interval covers, the ridge penalties that the two targets choose, whether a learner warned |
| `penalties_apart_summary.csv` | One row for each arm |
| `penalties_apart_run.json` | Commit, versions, times, warnings, and the chosen penalties |

## 1. The default of `RollingWindowDML`

**The rule** was fixed on 2026-12-27, before the first fit of either learner on these series, and
`rolling_default.py` states it in full. The series are the 100 of the chapter's study: 1,500 periods, an
effect that rises from 0.5 to 2.5, a confounder that is a jump where two controls are both above zero, and
seven windows of 300 periods. Each learner is fitted as the chapter's example fits its learners, with the
three forward folds of the estimator. What decides is the RMSE of Chapter 6's table: the root of the mean
squared difference between the estimate of a window and the effect at its center, over the 700 windows. The
default changes only if the RMSE of `"ridge_boosting"` is not larger than that of `"random_forest"`.

| Folds | Learner | Bias | SD | RMSE | Coverage, % | RMSE, scored rows | Coverage, scored rows, % | Windows |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| forward | `ridge_boosting` | +0.160 | 0.082 | 0.180 | 41.7 | 0.138 | 63.3 | 700 |
| two-sided | `ridge_boosting` | +0.050 | 0.072 | 0.087 | 83.1 | 0.071 | 91.6 | 700 |
| forward | `random_forest` | +0.107 | 0.083 | 0.135 | 67.1 | 0.101 | 83.6 | 700 |
| two-sided | `random_forest` | +0.018 | 0.070 | 0.072 | 91.9 | 0.076 | 89.0 | 700 |
| forward | `chapter_boosting` | +0.119 | 0.082 | 0.144 | 61.4 | 0.107 | 82.7 | 700 |
| two-sided | `chapter_boosting` | +0.023 | 0.071 | 0.075 | 90.1 | 0.076 | 89.6 | 700 |

"Scored rows" sets an estimate against the mean effect of the rows that a forward fit scores, which are all
rows of a window but its first quarter.

**The rule applied.** Under forward folds the mean squared error of `"ridge_boosting"` is 0.0323 and that of
`"random_forest"` is 0.0183. The difference of 0.0141 is 19 times its paired Monte Carlo error of 0.0007,
and the new learner has the smaller error in 1 of the 100 series. The default does not change.

**For information, outside the rule.** With two-sided folds both learners have a smaller error, and their
order is the same: an RMSE of 0.087 against 0.072. The new learner has the smaller error in 16 of the 100
series.

**The reference arm**, `chapter_boosting`, fits the boosted trees of the chapter's study. Its 21 rows by
window repeat the stored table of that study (`docs/audits/2026-12-23_method_comparison/rolling.csv`) in
bias, spread, RMSE and coverage, to the four digits that are stored there. So the series, the windows and
the errors of this study are those of the chapter. Under forward folds its RMSE of 0.144 lies between those
of the two learners of the rule.

**Two runs.** The first run, of 2026-12-27 and outside the repository, had the same rule and no reference
arm. Its 2,800 fits of the two learners equal the stored ones in all twelve digits that are stored. Its
files are not in the repository, so no test repeats this comparison.

**What the study does not say.** It does not say why the new learner has the larger error here. And it is
one design. On the design of #51, where a control is persistent, the same learner has the smaller bias
(`test_the_default_keeps_its_bias_small_where_the_forest_does_not` in `test/dml/test_learners.py`), which is
why the other estimators fit it by default.

## 2. Two penalties chosen apart

**The question.** Issue #126 showed for `PanelDML`: if the outcome model and the treatment model are the
same linear map of their targets, the part of the outcome that is effect times treatment keeps its ratio in
the residuals, and the estimate is the effect plus what the models leave of the confounding. With two
different maps the effect is multiplied by a factor that is not 1. `"ridge_boosting"` and `"lasso"` choose
their penalty by cross-validation for each target, so their two maps differ. This study measures the factor
for `double_ml`.

**Design.** 200 rows and 150 standard normal controls, each with the coefficient 1/√150 in the treatment and
in the outcome: `T = Xb + v` and `Y = effect·T + Xb + e`, with standard normal `v` and `e`. The controls
carry half of the variance of the treatment. A dataset gives three outcomes, for the effects −1, 0 and 1,
and every arm is fitted to each of them by `double_ml` with five folds. There are 48 datasets.

**Arms.** The four names that fit lines, and four ridge regressions on standardized controls, which separate
the choice of a penalty from the penalty itself: each model chooses its own (`ridge_cv_each`, as the linear
part of the default does), the penalty 100 for both models, and the penalties 10 and 1,000 for the outcome
and the treatment, in this order and in the other.

| Arm | Factor | Its error | Shift | Its error | Bias at -1 | at 0 | at 1 | SD at 0 | Mean SE at 0 | Coverage at -1, % | at 0, % | at 1, % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `lasso` | 0.892 | 0.009 | +0.384 | 0.013 | +0.497 | +0.384 | +0.282 | 0.088 | 0.066 | 0 | 0 | 19 |
| `ridge_boosting` | 0.918 | 0.004 | +0.260 | 0.013 | +0.378 | +0.260 | +0.214 | 0.093 | 0.071 | 0 | 12 | 31 |
| `ridge` | 1.000 | 0.000 | +0.052 | 0.026 | +0.052 | +0.052 | +0.052 | 0.182 | 0.072 | 56 | 56 | 56 |
| `linear` | 1.000 | 0.000 | +0.028 | 0.033 | +0.028 | +0.028 | +0.028 | 0.226 | 0.079 | 50 | 50 | 50 |
| `ridge_cv_each` | 0.921 | 0.004 | +0.276 | 0.013 | +0.391 | +0.276 | +0.233 | 0.089 | 0.070 | 0 | 6 | 19 |
| `ridge_100_both` | 1.000 | 0.000 | +0.247 | 0.013 | +0.247 | +0.247 | +0.247 | 0.089 | 0.070 | 8 | 8 | 8 |
| `ridge_10_1000` | 0.720 | 0.012 | +0.132 | 0.012 | +0.413 | +0.132 | -0.148 | 0.083 | 0.087 | 2 | 73 | 69 |
| `ridge_1000_10` | 0.506 | 0.006 | +0.095 | 0.008 | +0.589 | +0.095 | -0.399 | 0.057 | 0.061 | 0 | 69 | 2 |

"Factor" is the mean over the datasets of half the difference between the estimates at the effects 1 and −1,
and "shift" is the mean estimate at the effect 0, each with its Monte Carlo error. "Mean SE" is the mean
standard error of `double_ml`, and the coverage is that of its 95% interval.

**What the table shows.**

- **One map for both models multiplies the effect by exactly 1.** With `ridge`, `linear` and
  `ridge_100_both` the estimate rises by 1 when the effect does, in every dataset, to eight digits. Their
  bias is the same at every effect.
- **Two given penalties make the estimate a line in the effect whose slope is not 1:** 0.72 with the
  penalties 10 and 1,000, and 0.51 in the other order.
- **Penalties chosen apart:** the factor is 0.92 for `ridge_boosting`, 0.92 for `ridge_cv_each` and 0.89 for
  `lasso`. The bias then depends on the effect: for the default it is +0.38 at −1, +0.26 at 0 and +0.21 at
  1.
- **Why the effect matters.** `Y = (effect + 1)·Xb + effect·v + e`: at the effect −1 the outcome does not
  depend on the controls, at 0 it depends on them as the treatment does, and at 1 twice as strongly. On all
  rows of a dataset the treatment chooses the ridge penalty 178 in the median. The outcome chooses 10,000 at
  the effect −1, which is the largest penalty of the grid, in 31 of the 48 datasets; its median is 178 at 0
  and 56 at 1.
- **The shift is another bias, and one penalty for both models does not remove it.** It is what the
  penalties leave of the confounding: +0.26 for the default, +0.38 for the lasso, and +0.25 with the penalty
  100 for both models.
- **`ridge` and `linear` are no remedy in this design.** With the penalty 1, or none, 150 coefficients are
  fitted to the 160 rows that train a fold. The shift is small, +0.05 and +0.03, each within two of its
  Monte Carlo errors of zero. But the estimates scatter about twice as widely as those of the default (0.18
  and 0.23 against 0.09), the mean standard error is 0.39 and 0.35 of that spread, and the 95% intervals
  cover in 56% and 50% of the datasets. No arm of this study has an interval that covers in three quarters
  of the datasets, at any effect.
- **The warnings of the lasso.** Each of the 144 fits of `lasso` made scikit-learn warn that its solver did
  not converge, and no fit of another arm warned. The warnings belong to small penalties on the path of the
  lasso, which its cross-validation does not choose: on the first 160 rows of dataset 0 the treatment
  chooses the third largest of the 100 penalties, and that fit converges in two iterations. A test repeats
  this.

**Limits.** This is one design, in which every control matters a little, with 48 datasets. Its rows are
independent, and the folds are the random folds of `double_ml`: the study says nothing about a series.
`"random_forest"` and `"gradient_boosting"` were not fitted.

## To run the studies again

From the root of the checkout, with one numerical thread a process (`OMP_NUM_THREADS`,
`OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` and `DML_N_JOBS` set to 1):

```bash
venv/bin/python docs/audits/2026-12-27_learner_defaults/rolling_default.py \
    --output /tmp/learner_defaults --workers 16     # 4,200 fits of a window
venv/bin/python docs/audits/2026-12-27_learner_defaults/penalties_apart.py \
    --output /tmp/learner_defaults --workers 16     # 1,152 fits
```

The stored runs took 148 and 85 seconds on 16 processes, on a machine that other programs were loading. Each
driver computes its summary from the fits as it stored them, so a summary computed again from the stored
fits agrees to the last digit.

## What the tests check

`test/validation/test_learner_defaults.py` runs every documented example of the two drivers. It computes the
deciding error and every column of the penalty summary a second time, by arithmetic of its own. It replays
one series of the rolling study in all three arms and one dataset of the penalty study in every arm; the
lasso of that dataset replays in the nightly tier, because its three fits are slow. It compares the
reference arm with the chapter's stored table, checks that the default of `RollingWindowDML` is what the
rule decides, and checks the figures that this page, the description of the learners, the changelog and the
index of audits quote. A record names the hash of its driver, so a driver that is changed must be run again.

What the tests cannot notice. A stored fit outside the replayed series and the replayed dataset can be
changed together with the summary and the record. Such a change is noticed only if it moves a figure that
one of those four texts prints, or breaks a relation that the tests check: the slope of exactly 1 where one
map serves both models, the coverage that follows from an estimate and its standard error, the stored table
of the chapter. A small change in one such fit, of 0.001 for example, does neither. And a sentence that is
added to this page is not checked unless it quotes a figure that is.
