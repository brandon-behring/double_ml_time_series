# Double machine learning beside other methods (2026-12-23)

On data with a known effect, how does double machine learning (DML), for independent rows and for
time series, compare with the methods a reader would otherwise use? This folder holds the scripts
and the results. The numbers are printed in all ten chapters of the book, in both editions,
and in the guide [`comparing_methods.rst`](../../sphinx/user_guide/comparing_methods.rst).

## What was found

1. **DML wins where its learner finds how the controls act, and a regression has no term for it.** In
   the design `interaction` treatment and outcome jump where two controls are both above zero. The best
   regression has a root mean squared error (RMSE) of 0.44 there with 1,000 rows and 0.43 with 4,000,
   and its interval almost never contains the effect. DML with a stack of learners has 0.08 and 0.03,
   and covers in 93% and 96%. **This is one shape of an interaction, and one that trees find.** The
   study `shapes.csv`, added later, has three others. With 4,000 rows DML with boosted trees has an
   RMSE of 0.50 for a jump where two controls have the same sign, 0.35 for a product and 1.15 for a
   jump in the signs of three controls. If the trees may go on for longer it has 0.06, 0.05 and
   1.01, and with the products of the controls as further columns 0.04, 0.04 and 0.83.
2. **A regression is as good, or better, where its terms are right.** In the linear design no method
   beats linear terms. In the smooth one spline terms have 0.07 and the best DML row 0.10.
3. **The learner decides more than the method.** DML with a lasso on the raw controls has the bias
   of a linear regression. Trees fail on persistent series. The stack is within 13% of its
   best learner in all designs with 500 or more independent rows.
4. **In a series the controls must include the history.** If the treatment reacts to the last outcome,
   a regression on the current controls is off by 0.45, and one on the history has no visible bias.
   Forward folds cost precision: where a learner fits, their RMSE is 1.1 to 2.3 times that of
   two-sided folds.
5. **Nothing repairs a hidden confounder.** Every method that uses the observed controls has an RMSE
   between 0.72 and 0.93, for an effect of 1. An instrument helps (`instrument.csv`), if there is one.

## The frozen study

- **Protocol:** [`2026-12-23_method_comparison_protocol.md`](../../plans/active/2026-12-23_method_comparison_protocol.md),
  committed and pushed before the run. It has one amendment, made before any draw was read: the
  lasso for a 0/1 treatment chose its penalty by the wrong criterion.
- **Run:** 28 cells of 400 replications, from an export of commit `da22194`, in 1,120 blocks. With
  ten processes of one thread each it took 225.5 minutes. No fit failed.
- **Repetition:** the first 40 replications of every cell were run again. All 112 files are equal
  byte for byte. The run as a whole was not repeated, as the protocol says.
- **The stopped run:** 79 blocks of an earlier start, from commit `5739b83`, were kept for the check
  that the amendment demands. Of their 15,350 rows 14,003 equal those of the new run in every
  digit. The other 1,347 are all rows of DML with the lasso or the stack and a 0/1 treatment. That
  run is not in the repository.
- **Predictions:** all 23 held. That is weaker evidence than it sounds. Seven of the verdicts (8, 9, 16,
  17, 19, 20 and 22) lie close to their limits: they turn in 10% to 50% of the archives that are drawn
  from this one again with replacement (`report.md`). And a pilot with other seeds had
  shown the results of all methods without a learner, and of `PanelDML`. Twelve predictions restate
  them in whole or in part: 2, 3a, 7, 8, 10, 13, 15, 16, 17, 19, 20 and 22.

## Added after the results were read

- **The other estimand.** Where the effect varies, a slope estimates 1.40 and not the average effect
  of 1. `report.md` adds how often each interval contains 1.40.
- **Why double selection fails with moving sums** (`quoted.csv`): it keeps the last outcome and drops
  most of the last controls.
- **Why trees fail on persistent controls** (`slow.csv`). The design has slow controls with four times
  the standard deviation of the others. The study separates the two. The wide spread
  defeats trees at any speed. Slowness hurts them where whole blocks are left out, because the
  scored dates then hold levels that the training dates lack. The first draft of Chapter 5 had named
  only the second reason. The rows with a thousand boosted trees were added when a reviewer tested the
  sentence that more trees do not help against slowness. They do where the controls are not wide as well: the
  RMSE falls from 0.25 to 0.16 with forward folds. Against wide and fast controls it falls from 0.21 to 0.12 with
  shuffled folds, and against controls that are both only from 0.68 to 0.61 with forward folds. With a
  standard deviation of 1 and shuffled folds it rises, from 0.05 to 0.07 for fast controls and to 0.06 for
  slow ones. The extra trees also follow the noise, and noise in the treatment model pulls an estimate toward 0.
  `slow_zero.csv` has the same series with an effect of 0, where nothing can be pulled: there the thousand trees
  lower the error with wide and fast controls only from 0.23 to 0.17. `quoted.csv` has other settings
  of the trees on the persistent series.
- **Why `PanelDML` is biased in Chapter 8's design** (`pricing.csv`, `pricing_checks.csv`,
  `pricing_rise.csv`). The chapter printed the bias of +0.15 in November without a reason. On the same
  200 panels a regression with product effects has an RMSE of 0.015 against 0.208. The bias arises because
  the outcome and the treatment model choose their penalties separately. In that design this pulls the
  estimate toward 0: with an effect of 0 there is no bias, and with +0.8 it is -0.13. One small penalty for
  both removes it and leaves most of the spread, which comes from learning 285 columns on eight products
  and applying them to two others. A smaller dictionary is no guarantee (`quoted.csv`): with 55 columns, 400 rows and a noisy
  outcome the bias is -0.16 for an effect of 1.
- **Which interactions trees find** (`shapes.csv`), as above. A reviewer of the first draft asked.
  Its first version gave one reason, that in these shapes no control says anything by itself.
  Another reviewer found a second: boosting stops after ten trees without gain. The rows with
  patience, with predictions from the best round and with a forest of deep trees were added then.
- **What patience brings and costs with the AIPW score** (`patience.csv`), on 100 datasets of each frozen
  design for independent rows and of two of the shapes. In the linear design the RMSE rises from 0.09 to
  0.22. The harm comes from the propensity model: if only the outcome model is patient, the RMSE does not
  rise in any frozen design. For the shapes patience helps in either model, and most in both: for the same
  sign and 4,000 rows the RMSE is 0.56 without it, 0.20 with a patient outcome model alone, 0.12 with a
  patient propensity model alone and 0.08 with both. Predictions from the best round lie between: 0.12 in
  the linear design and 0.12 for the same sign. But in four of the six frozen designs with a binary
  treatment their intervals cover less often than those of boosting as set (88 against 93 of 100 in the
  linear one). The partially linear score pays less: its RMSE rises from 0.065 to 0.080 in the linear design
  and from 0.099 to 0.124 with weak overlap, where its coverage falls from 93 to 82 of 100.
- **What forward folds cost in impulse responses and in rolling windows** (`horizons.csv`, `rolling.csv`).
  The frozen study gives DML forward folds for later outcomes, and `RollingWindowDML` uses them unless it is
  told otherwise. With two-sided folds, or with random folds where the noise is independent, the same learners
  do better. The two-sided rows of `rolling.csv` came on 24 December, with the option `cv_strategy="two_sided"`
  of the package; the other rows did not change. In a
  rolling window forward folds cost two things. The first scored block is learned from 75 rows, on which
  boosting as set here stops too soon; without early stopping the bias falls from 0.12 to 0.06. And the
  first block is never scored, so the estimate belongs to dates after the center, where the effect is 0.05
  higher in this design. No learner repairs that.
- **What the regressions lack** (`quoted.csv`): the bias of a linear regression in Chapter 2's example comes
  from one term, and matching misses because it looks for neighbours in ten controls.
- **True propensities without a bound.** The row "true nuisances, AIPW" divides by the true propensities as
  they are, and every estimated propensity is kept within 0.01 and 0.99. With weak overlap that row has an
  RMSE of 0.29, and 0.14 with the same bound (`quoted.csv`). The archive is left as it was run.

## An experiment as the yardstick

`nsw.py` replaces the randomized controls of the National Supported Work experiment by men from two
surveys, as LaLonde (1986) did, and asks every method for the experiment's answer. Chapter 3 discusses
the result. The data are distributed for non-commercial use with attribution and are not in the
repository. The script downloads them and checks their digests.

## The small studies of the chapters

`chapter_studies.py` holds 28 studies, most of them for one table that the frozen study does not cover. They
were written together with the chapters and have no protocol. Their seeds are fixed, and a fit that
fails counts as an interval that does not cover.

## Files

| File | What it is |
|---|---|
| `run.py` | Driver of the frozen study; its configuration is the protocol's |
| `draws.csv.gz` | One line per estimate: 218,800 |
| `provenance.json`, `warnings.json`, `seconds.csv` | Commit, versions and digests; warnings by cell; seconds by method |
| `report.py` | Writes `summary.csv` and `report.md` from the draws, and checks the predictions. It imports nothing from `dml_ts` |
| `chapter_studies.py`, `chapter_studies.json` | The small studies; minutes and versions of each. A study writes the file with its name, and `pricing` two more |
| `nsw.py`, `nsw.csv`, `nsw.json` | The comparison with the experiment |
| `speed.py`, `speed.jl`, `speed.csv` | Python and Julia on the same work (Appendix A) |
| `tables.py` | Writes the tables of the book and the guides from these files; `--check` only compares |
| `figures.py` | Draws the figures of the book, for print and for the web |

## Run it again

```bash
# The frozen study: about four hours with ten processes. DIR is a new folder.
git archive da22194 | tar -x -C EXPORT && cd EXPORT
export DML_N_JOBS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python docs/audits/2026-12-23_method_comparison/run.py full --out DIR --jobs 10 --commit da22194

# From this folder's files, in seconds
python docs/audits/2026-12-23_method_comparison/report.py
python docs/audits/2026-12-23_method_comparison/tables.py --check

# One small study, for example the slow and the wide controls (4 minutes with ten processes)
python docs/audits/2026-12-23_method_comparison/chapter_studies.py slow --jobs 10
```

`test/validation/test_method_comparison_archive.py` checks in tier 1 that protocol, driver, draws,
summary, verdicts, printed tables and quoted numbers agree. `test_method_comparison_replay.py` writes
the report again in tier 2, and fits the first dataset of every design again.

## Limits

- The designs are simulated and ours. Each has one difficulty; real data combine them.
- The frozen study has one shape of an interaction, a corner, which suits trees.
- In the frozen study DML has forward folds for outcomes some periods later, the least precise of the
  three kinds.
- The learners are the defaults of `default_learners`. Nothing was tuned to a design. Boosting stops after ten
  trees without gain, and other settings find more shapes (`shapes.csv`) or cost precision (`patience.csv`).
- All designs for series are stationary. The study says nothing about relations that change.
- The times in `seconds.csv`, `runtime.csv`, `learner_runtime.csv` and `speed.csv` were measured on a
  machine that did other work as well. They show orders of magnitude.
