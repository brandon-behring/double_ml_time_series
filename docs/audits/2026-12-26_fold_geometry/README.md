# Fold geometry: when the way the folds are cut biases an estimate from one series (2026-12-26)

**No rule failed.** Of 625 rules, 604 passed and 21 are undetermined: all 18 rules on the forest, and three
of the 64 rules that ask whether the leak of a ridge regression is immaterial. The 106 rules that could have
refuted the derivation of the leak all passed, so the derivation is *supported* as the protocol defines the
word. No control of the driver and no replicate failed, and no fit and no interval. **There is one deviation
from the protocol:** before the run, a trial of a test drew 16 samples with the master seed. It printed names
of columns and no estimate, and without these samples no outcome changes.

The *leak* is the part of the bias that comes from what the training rows know about the scored rows. In
short:

- **Training rows close to a scored row can bias an estimate, and the side on which they lie does not
  matter.** With the scored block kept out of the training, a leak above 0.05 standard deviations of the
  estimate was shown only where two things came together: a treatment whose disturbance is related to the
  outcome's errors at nearby dates, and a learner that gives weight to rows because they are near in time.
  Forward folds then leak too. The outcome and the treatment had the same learner throughout. A persistent
  treatment alone can be enough where the two models weight the neighbouring rows differently: with two
  different learners, and with one forest that also sees the date.
- **The leak of a ridge regression on two current controls was small.** At 1,000 rows it was shown to be below
  0.05 standard deviations of the estimate in 61 of 64 cells, among them all those with training rows on both
  sides. The other three are the forward folds of the design with the longest memory. At 200 rows the study does
  not settle it: 19 of 64 cells are shown to be below 0.05, and the largest estimate is 0.06.
- **Leaving out rows next to the scored block gained nothing for ridge.** It changed the estimate by less than
  0.10 standard deviations in all 94 pairs that a rule reads, and never lowered the squared error by more than
  simulation error.
- **No layout repaired an interval that is too short for persistent scores.** Where both disturbances have an
  autocorrelation of 0.95, the interval that the package uses by default covered the effect in 656 to 702 of
  1,000 series of 1,000 rows, on each of the five layouts that a rule reads.
- **The forest is not decided.** Its 500 replications were too few for its rule. Of the five layouts with ten folds
  the forward one had the smallest bias. The difference is not a leak, and progressive folds, which train on earlier
  rows only as well, had as much bias as two-sided ones.
- **This is not a study of `TemporalPLRDML` as shipped.** Its defaults are the forest and one lag of the treatment
  among the controls. No learner here sees a lag.

## The question

The nuisance models of a series should not learn from the row that they score. Its neighbours in time may
know something about it, so the place of the training rows could matter. The study asks two things about
one slope of a partially linear model, whose learners see the current controls only:

1. When does the way the folds are cut change the part of the bias that comes from dependence between
   training rows and scored rows?
2. How often do seven intervals contain the true effect on each cut?

It is a simulation: nine designs with a true effect of 1, at 200, 500 and 1,000 rows, and seventeen fold
layouts. Its 625 rules were fixed on 3 December 2026
([protocol](../../plans/active/2026-12-03_fold_geometry_protocol.md)), before the script that judges them was
written.

| Layout | Training rows of a scored block | Folds |
|---|---|---|
| F, forward | all earlier rows. With five folds this is the default layout of `TemporalPLRDML` | 5, 10, 20 |
| P, progressive | all earlier rows; only the second half of the series is scored | 5, 10, 20 |
| R, reverse | all later rows for the first half of the blocks, all earlier rows for the second | 5, 10, 20 |
| T, two-sided | all other rows | 5, 10, 20 |
| Tb, two-sided with a buffer | all other rows, less 6, 8 or 10 rows on each side of the block | 10, 20 |
| N, neighbours left out | all blocks but the scored one and its two neighbours | 10, 20 |
| IS, no split | all rows, the scored one included | |

| Design | The disturbances of the treatment and of the outcome |
|---|---|
| D0 | both white |
| D1(rho) | the treatment responds to a filtered sum of past outcome shocks, which reaches back about 1, 5 or 20 rows (rho = 0, 0.8, 0.95) |
| D2 | D1(0.8) with the order of its rows reversed, so that the treatment anticipates later shocks |
| D3(rho) | independent of each other, and both persistent: AR(1) at 0.8 or 0.95 |
| D4 | independent of each other, and not reversible in time: skewed shocks of the treatment, volatile errors of the outcome |
| D5 | the treatment is assigned at random; the outcome's error is AR(1) at 0.95 |

Every design is stationary and has two controls, both AR(1) at 0.8. One moves the treatment (not in D5), the other
the outcome, and both do so linearly. No control moves both, so nothing is confounded.

**The leak is measured with a twin.** Every sample has a twin with the same controls and independent copies of
all other shocks. The slope is estimated twice from the scored rows of the sample: with nuisance models trained
on the sample, and with nuisance models trained on the twin. The mean of the difference is the leak. It is one
part of what a layout does to the bias, and not all of it: what a layout does through the controls alone is
in both estimates and cancels.

**Learners.** The outcome and the treatment always have the same one. `ridge` is the package's ridge with a penalty
of 1. `tknn5` and `tknn20` add to it the mean residual of the 5 or 20 training rows that are nearest in time. They
exist to show a leak where there is one, and are not meant for use. `forest` is the package's forest. It ran only in
D1(0.8), D1(0.95) and D2, at 500 rows, and on six layouts: F5, F10, P10, R10, T10 and N10.

**Words.** SD is the standard deviation of the estimate over the replications, and MCSE the Monte Carlo standard
error of a mean. A rule that shows something allows for 4 MCSE. "Description" marks a number that no rule reads. For
some of these the protocol has a forecast, but nothing was fixed that could fail.

## What was found

### The leak has the size that the derivation gives

In D1(0.8) with 500 rows, 20 folds and `tknn5` (10,000 replications, MCSE 0.0005 to 0.0007):

| Layout | Predicted leak | Measured | Measured in the reversed series, D2 |
|---|---:|---:|---:|
| Forward | -0.0116 | -0.0110 | -0.0105 |
| Progressive | -0.0202 | -0.0209 | -0.0200 |
| Reverse | -0.0107 | -0.0098 | -0.0106 |
| Two-sided | -0.0193 | -0.0193 | -0.0189 |
| Two-sided with a buffer | -0.0032 | -0.0041 | -0.0035 |
| Neighbours left out | -0.0001 | +0.0006 | -0.0001 |

- **Size (P3, 20 rules).** The measured leak is 0.89 to 1.28 times the predicted one.
- **Forward folds (P2a, 28 rules).** The leak is negative in all 28 cells, those with forward folds included.
  With this learner 20 forward folds leak less than 20 two-sided folds in all eight cells of the study with 10,000
  replications (description), because a forward block has earlier neighbours only.
- **Direction (P4, 8 rules).** A series read backwards leaks as the original does. The largest difference is
  0.0016.
- **Buffer (P5, 12 rules).** It lowers the leak to the predicted level, which depends on the memory. At 500 rows a
  buffer of 8 rows leaves 21% of the leak in D1(0.8) and 70% in D1(0.95), where 17% and 66% were predicted. In five
  of the twelve cells, which the protocol names, a pass says less: no leak at all, or the full one, could have
  passed there too.
- **No relation, no leak (P1, 255 rules).** Where the disturbances of treatment and outcome are unrelated (D0, D3,
  D4, D5), no leak was detected with any of three learners on any of 17 layouts, however persistent the
  disturbances are. These rules test the driver: with one such learner in both roles the prediction is exact.
- **No split (P2b and P6b, 36 rules).** Models that score their own training rows leak in every cell that these rules
  read, all of them in designs with a relation: `tknn5` by -0.17 in D1(0), and ridge by up to 0.16 SD. For ridge 7
  of the 12 cells are shown to be above 0.05 SD (description).
- **The local learner is biased without a leak as well (P8, 36 rules).** Its twin has 0.90 to 1.04 times the
  predicted bias of +0.022 to +0.053.

### Ridge

- **Leak at 1,000 rows (P6a, 64 rules).** 61 cells are shown to be below 0.05 SD, and none is shown to be above. The
  three forward cells of D1(0.95) are undetermined: -0.021, -0.028 and -0.048 SD with 5, 10 and 20 folds, where
  4 MCSE are 0.032 to 0.038 SD. With 20 folds a leak is detected, and it is about twice its forecast of 0.022
  SD. The prediction as a whole is therefore not decided.
- **Leak in shorter series (description).** In the designs with a relation the leak of a cross-fitted layout is shown
  to be below 0.05 SD in 53 of 64 cells at 500 rows and in 19 of 64 at 200 rows. Four estimates are above 0.05
  SD, all at 200 rows with 20 folds, and the largest is 0.06 SD. The largest forecasts were 0.04 and 0.08 SD.
- **Forward against two-sided folds (description).** Where there is a relation, ridge leaks more on forward folds than
  on two-sided folds of the same number in 29 of 36 comparisons. The first blocks are predicted from few rows, and a
  row weighs on average one over their number. With the expected weights of the protocol (Appendix A, step 7) the leak
  of forward folds is 1.39 to 1.83 times that of two-sided ones. If the weight of a row did not depend on the number of
  training rows, it would be 0.55 to 0.76 times, because a forward block has earlier neighbours only.
- **Bias (description).** The absolute bias with two-sided folds exceeds that of forward folds of the same
  number by at most 0.0023, in 81 comparisons. In D1(0) with 200 rows and five folds it is smaller: +0.0056
  against +0.0140. The twins have +0.0056 and +0.0128, so this difference is not a leak.
- **Error (description).** The root mean squared error relative to five forward folds, over the 27 combinations
  of design and size, for eight cross-fitted layouts and for no split. The other seven are in `tables.txt`.

| Layout, folds | Lowest | Median | Highest | Below 1 |
|---|---:|---:|---:|---:|
| Forward, 10 | 0.88 | 0.96 | 0.99 | 27 |
| Forward, 20 | 0.78 | 0.94 | 0.96 | 27 |
| Two-sided, 5 | 0.84 | 0.90 | 1.01 | 26 |
| Two-sided, 10 | 0.77 | 0.89 | 0.94 | 27 |
| Two-sided, 20 | 0.70 | 0.88 | 0.94 | 27 |
| Neighbours left out, 10 | 0.84 | 0.92 | 1.07 | 26 |
| Reverse, 5 | 0.84 | 0.91 | 1.07 | 26 |
| Progressive, 5 | 1.12 | 1.24 | 1.33 | 0 |
| No split | 0.61 | 0.88 | 0.94 | 27 |

Five forward folds score about 83% of the rows. If only the number of scored rows counted, scoring all of them would
give a ratio of about 0.91.

Ridge without a split has the smallest error of all seventeen layouts in 21 of the 27 combinations, although it
leaks most in 11 of the 12 cells with a relation. Its error is 0.86 to 1.00 times that of the best cross-fitted
layout, with a median of 1.00. This is a result about two linear controls and no argument for leaving out the split:
`tknn5` without one leaks by -0.17.

### A buffer, and the hypothesis about it

The hypothesis was that a buffer changes an estimate materially, by more than 0.10 SD, only where the block is
short relative to the memory of the series.

- **Ridge (94 rules).** In all 94 pairs whose block is not short, the change is shown to be below 0.10 SD. The
  hypothesis predicts this, and so does the derivation, which predicts no material change for ridge anywhere. The
  result does not tell the two apart.
- **Counterexample (1 rule).** With `tknn5` in D1(0.8), at 1,000 rows and 20 folds, a block has ten times the length
  of the memory, and leaving out its neighbours still changes the estimate by 0.21 SD. So the length of the
  block does not decide. What counts is how much weight the learner gives to the rows next to a boundary, and which
  share of the scored rows lies near one: with ten folds in place of twenty the change is 0.05 SD (description).
- **Accuracy (description).** For ridge the squared error with a buffer is higher by more than 4 MCSE in 35 of
  108 pairs, and lower by as much in none. For the two local learners it is higher in 61 of 216 pairs and lower
  in 2. In the counterexample the buffer removes the leak and raises the root
  mean squared error from 0.048 to 0.051: the leak and the rest of the bias have opposite signs, and the standard
  deviation stays at 0.045.

### The forest

- **Leak (P7, 18 rules).** All cells are undetermined, and none is shown to be above 0.05 SD. The measured leaks lie
  between -0.072 and +0.003 SD, and 4 MCSE are 0.096 to 0.122 SD. So no cell could have passed: even with a leak
  of exactly 0 that would have taken 1,800 to 3,000 replications.
- **Bias (description).** Forward folds have the smallest bias of the five layouts with ten folds: -0.0007 in D1(0.8),
  -0.0089 in D1(0.95) and +0.0004 in D2, where two-sided folds have -0.0113, -0.0153 and -0.0085. The difference is
  not a leak, because the twins show it too (+0.0002, -0.0066 and +0.0025 against -0.0093, -0.0140 and -0.0078). Nor
  does it take later training rows: progressive folds, which train on earlier rows only, have -0.0121, -0.0162 and
  -0.0069.
- **Error (description).** The root mean squared error of ten two-sided folds is 4% to 8% below that of ten forward
  folds. The three differences in squared error are 1.7 to 3.2 MCSE, less than this study asks for.

### Intervals

- **White disturbances, 1,000 rows (P9a, 15 rules).** `lag0`, `default` and `cosine_t` cover in 938 to 949 of 1,000
  series, on five layouts.
- **Uncorrelated scores, dependent data (P9b, 10 rules).** `lag0` covers in 926 to 946.
- **Persistent scores (P9c, 10 rules).** In D3(0.95) with 1,000 rows `lag0` covers in 291 to 315 series and
  `default` in 656 to 702.
- **One variance for each fold (P10a, 12 rules; P10b, 6).** Where scores persist, it gives a standard error that is
  3% to 12% below that of `nw94_pooled` at the same bandwidth (200 and 500 rows, 20 folds), because the products
  across the edges of the folds are missing. Where scores are uncorrelated, the two differ by at most 1.1%
  (1,000 rows, 10 folds, each fold with a bandwidth of its own).
- **Two-sided against forward folds (description).** With five folds the default interval covers more often on
  two-sided folds in 17 of the 27 combinations of design and size, and less often in 9. The change lies between
  -4.2 and +2.8 points. The largest loss is in D3(0.95) with 200 rows, 541 against 583 series. In 10,000 further
  series of that design it is 4.4 points, so it is no accident of the draw.

How many of 1,000 intervals cover for ridge when both disturbances persist: the lowest and the highest count over
the 16 cross-fitted layouts (description).

| Interval | D3(0.8), 200 rows | 500 | 1,000 | D3(0.95), 200 rows | 500 | 1,000 |
|---|---:|---:|---:|---:|---:|---:|
| `lag0` | 524 to 605 | 589 to 621 | 587 to 638 | 262 to 336 | 274 to 354 | 281 to 319 |
| `default` | 760 to 825 | 856 to 874 | 873 to 888 | 505 to 621 | 599 to 689 | 643 to 721 |
| `prewhitened` | 832 to 886 | 913 to 930 | 913 to 929 | 721 to 815 | 821 to 881 | 852 to 894 |
| `cosine_t` | 856 to 895 | 911 to 934 | 911 to 931 | 698 to 802 | 786 to 847 | 824 to 865 |
| `fixed_b` | 838 to 886 | 902 to 925 | 907 to 934 | 682 to 781 | 797 to 850 | 824 to 865 |
| `nw94_pooled` | 782 to 834 | 871 to 894 | 887 to 903 | 568 to 689 | 714 to 784 | 750 to 822 |
| `nw94_per_fold` | 694 to 756 | 779 to 864 | 813 to 885 | 416 to 556 | 502 to 640 | 534 to 718 |

`default` uses the variance estimate that is the default of `TemporalPLRDML`, and `prewhitened` the one behind
`hac_prewhiten=True`. Both are computed here from the study's own scores, and not with the learners and controls that
are the package's defaults. `nw94_pooled` and `nw94_per_fold` are not the procedure that Newey and West
recommend, which includes prewhitening. In the other seven designs the seven intervals cover in 854 to 962 series
at 200 rows, 894 to 962 at 500 and 922 to 965 at 1,000. No interval is ranked here, because no rule was fixed for
that.

## What follows for an estimate from one series

These statements hold for the designs above, for learners that see the current controls only, and for one learner in
both roles.

1. **That a row lies later is no reason to leave it out of the training.** By the derivation a row leaks as much from
   the one side as from the other, and the local learner showed it. Forward folds do not protect against this leak.
   With the local learner 20 of them leaked less than 20 two-sided ones, and with ridge forward folds mostly leaked
   more.
2. **The learner decides whether the leak matters.** Ridge fits one line to all training rows, and its leak was small:
   shown to be below 0.05 SD nearly everywhere at 1,000 rows, and about that size with 200 rows and 20 folds. Where the
   treatment is related to nearby errors of the outcome, a learner that follows the residuals of its neighbours in time
   leaks on every layout without a buffer. A buffer of 8 rows removed most of the leak where the memory was 5 rows, and
   less than a third of it where the memory was 20. Such a learner is biased even without the leak.
3. **For ridge two-sided folds without a gap had the smaller error in these designs** in 78 of 81 comparisons with
   forward folds of the same number. The other three are D3(0.95) with 200 rows, where the error of forward folds
   was smaller by at most 2%. Whoever wants forward folds gains with more than five: 20 forward folds had a smaller
   error than five in all 27 combinations. These counts are description.
4. **Where scores persist, other folds do not repair the interval.** The default one was predicted to cover in
   fewer than 850 of 1,000 series on five layouts, and did. As description: none of the seven intervals reached
   900 in D3(0.95) on any cross-fitted layout, and with 200 rows the default one covered less often on five two-sided
   folds than on five forward folds.
5. **For the package's forest ten forward folds had a smaller bias than ten two-sided ones,** by 0.006 to 0.011 at
   500 rows. That is no reason to train on earlier rows only: progressive folds do so too, and had as much bias as
   two-sided ones. The smaller squared error on two-sided folds is not shown. All of this is description.

**The book.** The study supports three statements of Chapter 5 on new designs, with one learner in both roles: that
training on later dates is not in itself a mistake, that for serial correlation alone a gap has no systematic benefit,
and, for ridge regressions, that the bias of two-sided folds hardly exceeds that of forward folds. The chapter says by
at most 0.003, with a gap of two dates. Here it is at most 0.0023, without a gap.

Three passages need more exact words. They get them with step 4 of the
[plan](../../plans/active/2026-12-24_follow_ups.md), which changes the chapter anyway:

- **The summary** says that folds of whole blocks keep the noise of a scored date out of its own prediction. They keep
  the date out of its own training rows. Its neighbours stay, and where the noise of nearby dates is related they
  carry a part of it into the prediction. In D1 that is the leak.
- **Section 5.2** says that where neighbouring errors are correlated, a learner trained on the next date has seen
  something of the scored one. That alone did not bias the slope here: the outcome's errors are persistent in D3 and
  D5, and no leak was detected there. It takes a relation between the two disturbances, or a persistent treatment and
  two nuisance models that weight the neighbouring rows differently. Two different learners do that, and one forest in
  both roles can.
- **A remark in the same section** says that for serial correlation alone a gap had no systematic benefit. That holds
  where both nuisance models weight the neighbouring rows alike. With `tknn5` for the outcome and ridge for the
  treatment, leaving out the neighbouring blocks took the leak in D3(0.8) from -0.18 to 0.00, and in D3(0.95) from
  -0.55 to -0.12 (a check after the results).

The chapter also has a table of the default and the prewhitened interval, from designs with white controls. Here
the controls are persistent. With five forward folds the two intervals cover:

| Autocorrelation of both disturbances | 200 rows, here | In the chapter | 500 rows, here | In the chapter |
|---|---|---|---|---|
| 0.8 | 76% and 85% | 82% and 89% | 86% and 92% | 87% and 92% |
| 0.95 | 58% and 79% | 58% and 76% | 64% and 86% | 64% and 85% |

The largest difference, with 200 rows and 0.8, is for the most part a low draw of the study's 1,000 series: in 10,000
further series of the same design the two cover in 80% and 88%.

## What the study does not say

- **Nothing about `TemporalPLRDML` as shipped.** Its defaults are the forest for both nuisances and one lag of the
  treatment among the controls. No design has a lagged control, and the forest ran in one small study.
- **Nothing about controls that include lags** of the outcome or of the treatment. The folds can matter more there. In
  the mathematical review of 22 November two-sided folds with a gap of two dates raised the coverage of ridge by 5 to 22
  points where complete lags met an autocorrelation of 0.95. Elsewhere the change was between -6 and +3 points, and
  downward in 13 of 18 cells.
- **Nothing about relations that change over time.** Every design is stationary, and stable relations are the first
  condition that Chapter 5 sets for two-sided folds.
- **Nothing about confounding, relations that are not linear, or controls that persist more.** In the review of
  22 November the package's forest covered in 5.8% of the series with forward folds, and in 35.0% with two-sided folds
  and a gap of five dates, where a confounder had an autocorrelation of 0.98.
- **Nothing about rows that span several dates,** for example an outcome several periods ahead. Chapter 5 asks for
  a gap in that case, and the study does not test it.
- **Nothing about a learner that it did not run**, and nothing about the forest outside D1(0.8), D1(0.95) and D2. No
  learner was tuned.
- **Nothing about nuisance models that weight the training rows differently,** apart from the undecided rules on the
  forest. One linear smoother in both roles gives the rows the same weights, and then the treatment's part of the outcome
  cancels from the residuals. With other weights it does not, and the persistence of the treatment can be enough for a
  leak. The checks after the results, with 500 rows:
  - *Two different learners,* which `TemporalPLRDML` accepts. With `tknn5` for the outcome, ridge for the treatment and 20
    two-sided folds the leak was -0.18 in D3(0.8) and -0.55 in D3(0.95), although the two disturbances are unrelated
    there. With forward folds it was -0.10 and -0.37. In D5, whose treatment is white, none was detected. Nor was one
    with the package's forest and ridge in D3(0.95) with ten folds, where 4 MCSE are 0.18 to 0.24 SD.
  - *One forest in both roles.* Its weights depend on the outcome that it learns. The treatment's disturbance was AR(1)
    at 0.95, and the outcome's error white and unrelated. With the date as a third control it leaked by +0.03, or
    0.4 SD, on ten two-sided folds. No leak was detected without the date, on ten forward folds, or with `tknn5`, where
    4 MCSE are 0.17 to 0.31 SD.
- **Nothing about many controls.** In a check after the results, ridge in D1(0.8) with 200 rows and 20 two-sided folds
  leaked by 0.05 SD with two controls, 0.09 with ten and 0.14 with twenty. With 20 forward folds it was 0.06, 0.08 and
  0.06, where 4 MCSE are 0.03 to 0.07.
- **Nothing against the argument of Lewis and Syrgkanis for forward folds.** The treatment of D1 responds to past
  errors of the outcome that the learners do not see, and that lies outside the setting in which they argue.
- **The local learners are controls.** Their numbers show how a leak behaves, and not how large it is for a learner
  that somebody would use. They are no upper limit either.
- **No interval is ranked.** Except for the rules P9a to P10b, the coverages are description.
- **The derivation behind the predicted values is our own** (Appendix A of the protocol). It holds to first order, for
  stationary disturbances and for one linear smoother in both roles, whose weights do not depend on the outcomes and
  which reproduces the two regression functions.
- **"No leak detected" has the sharpness of its cell.** In the 255 rules of P1 4 MCSE are 0.01 to 0.10 SD for ridge
  and 0.05 to 0.79 SD for the local learners. A smaller leak would have gone unnoticed.

## How it was run

- **Code:** an export of commit `bb15fabb22a626ffcb9b44ed9e91c0a1641ff41a`, compared with the commit file by file. The
  commit, with the protocol's amendment, was public in pull request #138 before the run.
- **Environment:** Python 3.13.17 and the lock file of `ca29bead9a72c905e6b15abae8dc72e956e77bc2`, with temporalcv 2.2.0,
  numpy 2.4.6, pandas 3.0.3, scipy 1.17.1 and scikit-learn 1.6.1. The version of temporalcv matters in one place:
  for exactly 1,000 scores its automatic bandwidth is 9 lags in 2.2.0 and 10 in 2.5.0.
- **Run:** 26 December 2026, 17:50:59 to 19:28:33 UTC, in one start. Fifteen workers with one thread each, under a
  memory limit of 16 GiB, of which at most 1.1 GiB were used. Study A took 43 minutes, B 24 and F 29.
- **Check:** every 50th replication was computed again with one worker, 37,320 rows in all. Every number is the
  same.
- **After the results** nothing in the driver or the protocol was changed. In the tests of the archive, which were
  written before the run, one mistake was corrected: a forest row was computed again without its intervals. The
  tests of the numbers in this file were written after the run. So was `after_the_results.py`, for limits that the
  review of this archive found. Its samples have a seed of their own, 20261226, and decide no rule.

## Executions between the amendment and the results

The amendment lists every execution of the driver up to its last change. These followed. Times are local
(UTC-5); "main" and "freeze" are the environments that the amendment names.

| 26 December | Code | Environment | What ran | What was read |
|---|---|---|---|---|
| 12:18, 12:19 | `bb15fab` before its commit | main, freeze | the commit hook, and the test file | pass |
| 12:47 to 13:06 | `bb15fab` | GitHub | the test file in the jobs of tiers 1 and 2. Tier 1 started twice, because a download for other tests had failed | pass |
| 12:47 to 12:49 | export | freeze | `run`, `check` and `evaluate` at full size on made-up rows | messages, times, and whether the files are those of the rehearsal on `adbadc6`: only the two sentences that the amendment had changed differ |
| 12:49 to 12:50 | export | freeze | the start of `run` as a service, on the finished rehearsal | messages, and that the draws are unchanged |
| 12:50 | export | | the comparison of the export with the commit | equal, 1,138 files |
| 12:50:59 to 14:28:33 | export | freeze | **the run** | messages, times, hashes |
| 14:28:53 to 14:41:08 | export | freeze | the check with one worker | the largest difference, 0 |
| 14:41:16 to 14:42:29 | export | freeze | the evaluation | the results |

## Files

| File | Content |
|---|---|
| `report.md` | every rule and every cell, written by the script; failures first. P8 reads the twin's estimate, and `SD` is that estimate's SD in its rows |
| `summary.csv` | one row a cell: biases, leak, standard errors and coverages |
| `pairs.csv` | one row a pair of a two-sided layout and the same folds with a buffer |
| `predictions.csv` | one row a rule: what it read, its bound, its outcome. P8 reads the twin's estimate, and `sd` is that estimate's SD in its rows |
| `provenance.json` | commit, configuration, versions, threads, memory, the start of the run, the check with one worker, the readings, and the SHA-256 of each output |
| `draws_every_50th.csv.gz` | the rows of every 50th replication, which were also computed with one worker |
| `tables_for_readme.py`, `tables.txt` | the outcomes by prediction and nine short tables; the script was fixed before the run |
| `without_the_16_samples.py`, `without_the_16_samples.txt` | every rule once more without the samples of the deviation; the script was fixed before the run |
| `after_the_results.py`, `after_the_results.csv` | the checks with further samples (two learners, one forest in both roles, more controls, two cells again), and differences of two layouts in the study's own draws |
| `deviation/` | the test that drew before the run, its command, and what it displayed |

`draws.csv.gz` holds all 1,866,000 rows (163 MB). It is too large for the repository and will be attached to
release 1.2.0; `provenance.json` has its SHA-256.

## How to compute it again

In an export of the commit above, with the environment above (`uv sync --locked --extra dev` in an export of
`ca29bead`):

```bash
export PYTHONPATH=$PWD OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 DML_N_JOBS=1
commit=bb15fabb22a626ffcb9b44ed9e91c0a1641ff41a
for study in A B F; do
  python scripts/validate_fold_geometry.py run --study $study --workers 15 --output out --source-commit $commit
done
for study in A B F; do python scripts/validate_fold_geometry.py check --study $study --output out; done
python scripts/validate_fold_geometry.py evaluate --output out
```

In the repository, tests rebuild the rules, the readings, the report and the results that this file quotes from the
archived tables, and compute some of the draws again. With `draws.csv.gz` in this folder, two more tests rebuild
`summary.csv`, `pairs.csv` and the last ten rows of `after_the_results.csv` from all draws:

```bash
venv/bin/python -m pytest test/validation/test_fold_geometry_archive.py test/validation/test_fold_geometry_readme.py --no-cov -q
```
