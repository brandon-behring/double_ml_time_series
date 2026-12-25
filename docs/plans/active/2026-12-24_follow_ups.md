# Follow-ups of the method comparison: plan

Date: 2026-12-24. The [method comparison](2026-12-23_method_comparison.md) (#127) measured faults of
the package that it did not change. The owner decided on each of them on 2026-12-24, and this plan
carries the decisions out. One pull request a step.

## 1. The owner's decisions

| Question | Decision |
|---|---|
| `PanelDML` is pulled toward 0 (#126) | Correct the slope, after a study whose rules are fixed in advance |
| Default learner (#51) | Ridge, then boosting, in every estimator that the benchmark covers |
| Names `"ridge"` and `"lasso"` (#51) | They put the controls on a common scale |
| Two-sided folds (#53) | An option; forward stays the default |
| Subtitle | "Theory, Code, and Measured Comparisons", on the cover and in the web sidebar |
| Also in this round | A better interval (#54), the fold study (#116), a notice in `PanelDML` (#107), release 1.2.0 |
| Package documentation | Published at <https://brandon-behring.github.io/double_ml_time_series/> |
| Merges | After all checks pass and an independent reviewer has nothing open |

## 2. Order of work

| Step | Content | Issues | Why at this place |
|---:|---|---|---|
| 1 | Subtitle, records | #65 | repairs sentences that the merge of #127 made false |
| 2 | Two-sided folds and the prewhitened interval, both as options | #53, part of #54 | changes no printed number |
| 3 | Fold study | #116 | its frozen protocol uses today's `"ridge"`, so it runs before step 4 |
| 4 | Learners | #51 | measures the listings again |
| 5 | Slope of `PanelDML` | #126 | needs a frozen protocol of its own |
| 6 | Notice in `PanelDML` | #107 | uses the runs of step 5 |
| 7 | Release 1.2.0 | | last |

## 3. The steps

**Step 2** (`dml_ts/dml/temporal_plr_dml.py`).

- `cv_strategy="two_sided"` in `TemporalPLRDML`, built on `temporalcv.PurgedKFold` as
  `compare_time_series` already does. It leaves out `max(gap, n_lags)` dates on each side of a scored
  block. `RollingWindowDML` gets the same choice, and then every row of a window is scored.
- `hac_prewhiten=False`, passed to `newey_west_se`. The default interval stays, and #54 stays open for
  the cosine interval and for a change of the default.
- A test compares the option with the two-sided rows of `compare_time_series` on the same data. The
  chapters state the condition under which training on both sides is valid: dependence that dies out
  with distance.

**Step 3.** As #116 and section 11 of the [frozen protocol](2026-12-03_fold_geometry_protocol.md) say:
driver and test, dated amendment, a pilot that reads only times, memory and failures, an independent
review of the driver, then the run.

**Step 4.**

- `RidgeThenBoosting` moves from `dml_ts/validation/method_comparison.py` into `dml_ts/dml`, named
  `"ridge_boosting"`. It becomes the default of `double_ml`, `double_ml_interactive`,
  `TemporalPLRDML`, `RollingWindowDML` and `DynamicGEstimationDML`. `robinson_estimator` keeps its
  forest, because the benchmark does not cover it.
- One table of names for all estimators. Today `"random_forest"` means another forest in
  `DynamicGEstimationDML`.
- `"ridge"` standardizes the controls and has the penalty 1 for both models. It is not tuned: two
  penalties that are tuned apart are the fault of #126. `"lasso"` standardizes the controls and chooses
  its penalty by cross-validation, as in the benchmark.
- The golden tests first pass unchanged with the old learners as objects, and then get new values for
  the names. The archived paired stress study names the old learner, and its draws stay byte-identical.
- Two chapter listings use the default learner and seven use `"ridge"`. They are measured again, except
  Experiment 3.3, whose subject is the forest: its listing will name it.

**Step 5** (`dml_ts/dml/_panel.py`). The new estimate is the slope θ at which the held-out residual of
the outcome model for `Y - θT` is uncorrelated with the treatment residual. Both models keep their
own penalties. A trial on 2026-12-24 with `RidgeCV`, 200 panels a design:

| Design | RMSE now → corrected | Coverage now → corrected |
|---|---:|---:|
| Chapter 8, effect -0.8 | 0.208 → 0.082 | 34% → 83% |
| Chapter 8, effect +0.8 | 0.196 → 0.092 | 46% → 84% |
| Chapter 8, effect 0 | 0.033 → 0.079 | 72% → 82% |
| 40 units, 10 periods, 55 columns, five settings | 0.076 to 0.323 → 0.059 to 0.312 | 85-90% → 90-96% |
| One control (study of 2026-11-28), two designs | 0.054 → 0.054 | 94% → 94% |

- It does not make `PanelDML` the best choice in Chapter 8: a regression with product effects has an
  error of 0.015 and covers in 93%. The chapter keeps that advice.
- Two alternatives failed in the trial and are not built: one penalty chosen by the slope's own loss
  (it covered in 4% of the panels of one design), and the usual one-step shortcut (error 0.65 in
  Chapter 8).
- The protocol is frozen before the run and discloses the trial as a pilot. It covers `RidgeCV` and
  `LassoCV`. The slope is adopted if all of these hold: at least 92.5% coverage in each gating design of
  the study of 2026-11-28; a bias of at most 0.03 and a smaller error than now in Chapter 8 at ±0.8; in the
  40-unit designs at most 1.1 times today's error, and no lower coverage beyond simulation error.
  Chapter 8 at effect 0 is reported and not judged: the larger spread there is a price that the owner
  accepted.

**Step 6.** The study of step 5 also varies the number of controls and of units. Its protocol lists the
candidate rules (columns against rows, columns against units, units alone) and the criterion that picks
one. If none meets it, the result states the facts and no warning is added.

**Step 7.** Four version sites and `uv.lock`, the changelog, the full gate, tag and release page. Nothing
goes to PyPI.

## 4. When the work stops for the owner's word

- The study of step 5 fails its rule. The estimator then stays as it is, and the result is recorded.
- The fold study speaks against the two-sided option under the condition that the book states for it.
- A number that is measured again overturns a conclusion of the book, and not only a digit.

## 5. Not in this round

The other open issues, among them #50 (g-estimation under feedback), #62 (the remaining FRED case) and
#81 (intervals with few treated rows). Also not: the cosine interval, a new default interval, and
two-sided folds as the default.

## 6. State

| Step | State |
|---:|---|
| 1 | this pull request |
| 2 to 7 | open |
