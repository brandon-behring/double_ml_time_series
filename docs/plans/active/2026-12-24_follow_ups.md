# Follow-ups of the method comparison: plan

Date: 2026-12-24. The [method comparison](2026-12-23_method_comparison.md) (#127) measured faults of
the package that it did not change. The owner decided on each of them on 2026-12-24, and this plan
carries the decisions out. One pull request a step.

**Amended on 2026-12-25 by the owner:** release 1.2.0 also waits for the repair of #50, of #54 (the default
interval of one series) and of #81. Section 5 had left these out of the round. Section 10 of the
[roadmap review](2026-12-25_roadmap_review.md) proposes the order and names what is still open.

**Amended on 2026-12-27 by the owner:** five answers on the way from step 4 to the release. Section 7 has
them.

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

**Its result** is in the [audit of 2026-12-26](../../audits/2026-12-26_fold_geometry/README.md). No rule failed. Rows
after a scored date bias an estimate as rows before it do, so training on both sides is no mistake under the
condition that the book states. With ridge the two-sided option had the smaller error in 78 of 81 comparisons with
forward folds. Three results are less favourable to it:

- With the local learner, which is a control, 20 two-sided folds had more of the leak than 20 forward ones, because a
  block has neighbours on both sides. With ridge forward folds had more of it in 29 of 36 comparisons.
- With the package's forest their bias was larger by about 0.01. It was as large on folds that train on earlier rows
  only and score the second half of the series.
- In series of 200 rows whose disturbances both have an autocorrelation of 0.95 the default interval covered less
  often on them, by 4 points.

Two things are left for later steps:

- Step 4 changes Chapter 5 anyway and makes three passages exact: what whole blocks keep out of a prediction (its
  summary), when neighbouring rows bias the slope, and when a gap helps against serial correlation (both in Section
  5.2). The audit says how, under "The book".
- Step 7 attaches the table of all draws to the release.

**Step 4.**

- `RidgeThenBoosting` moves from `dml_ts/validation/method_comparison.py` into `dml_ts/dml`, named
  `"ridge_boosting"`. It becomes the default of `double_ml`, `double_ml_interactive`,
  `TemporalPLRDML`, `RollingWindowDML` and `DynamicGEstimationDML`. For a 0/1 treatment, `double_ml` and
  `double_ml_interactive` get the boosted classifier that the benchmark used in both.
- The benchmark covers neither rolling windows nor `robinson_estimator`. `RollingWindowDML` fits the model
  of `TemporalPLRDML` in every window, so it should have the same default. The study of rolling windows
  behind Chapter 6 first gets a row for the new learner and one for the forest, and the default changes
  only if the new learner's error is not the larger one. `robinson_estimator` keeps its forest.
- One table of names for all estimators. Today `"random_forest"` means another forest in
  `DynamicGEstimationDML`.
- #51 has two faults. The bias of the forest with persistent controls goes with the new default. The
  dependence on units goes with the common scale: `"ridge"` standardizes the controls and has the
  penalty 1 for both models. For `"lasso"` that scale is not enough, because a fixed penalty also depends
  on the units of the outcome, so cross-validation chooses its penalty, as in the benchmark.
- The penalty of `"ridge"` is not tuned: tuned apart for the two models, it brings the bias of #126 where
  there are many columns for few rows. `"lasso"` and the new default do tune their penalties apart. Their
  docstrings name this limit, with a measured case.
- The golden tests first pass unchanged with the old learners as objects, and then get new values for
  the names. The archived paired stress study names the old learner, and its draws stay byte-identical.
- Two chapter listings use the default learner and eight use `"ridge"`, one of them through a
  configuration field. They are measured again, except Experiment 3.3, whose subject is the forest: its
  listing will name it. README, guides and examples use the name `"ridge"` too.

**Step 4, record of 2026-12-27: the paired stress study under Amendment 3 of its protocol.**

- The script passes `Ridge(alpha=1.0)` as an object in its three scenarios that fitted by the name
  `"ridge"`, and the protocol records this as Amendment 3 (`a952696`). The script after it has SHA-256
  `09a9cbf93678a76ba24265af20cb3c5dc696aae1f1bd7914f0c78969e2af7f7d`, the protocol
  `b5d0349bd7ae670a560d075fe522ae13903fb4818d1fe58c815d43f32fa92e57`.
- **The fourth run**, from a `git archive` export of `a952696`, with 12 workers (4 seconds) and with one
  (28 seconds), started at 01:30:20 UTC of 2026-12-28 with 88 GiB available: the three files of the two
  runs are byte-identical. The draws and the summary are again the first run's bytes (SHA-256
  `706e46d1c95d41e4b51ae5539b061cf0bcb161cfa195df57f9990de82299ac6f` and
  `29fc6d085cfaeeaa61de37be6324156ff22ef82075b05ecf66b656bd1c106312`), and `--check-controls` passed.
- The provenance file differs from the third run's in four things: the learner's name in the three
  scenarios, the script's hash, the source commit, and the version of `temporalcv` (2.2.0 then, 2.5.0
  now). The third run's provenance file is kept in commit `3a9288a`.

**Step 4, record of 2026-12-28: the rolling study and the measured case of two penalties**
(`docs/audits/2026-12-27_learner_defaults`).

- **`RollingWindowDML` keeps `"random_forest"`.** The rule above was written into the driver before the
  first fit of either learner: the 100 series and seven windows of the chapter's study, each learner by its
  name with the estimator's three forward folds, and the RMSE of Chapter 6's table over the 700 windows as
  the error that decides. The new learner's RMSE is 0.180 and the forest's 0.135; the difference of the
  mean squared errors is 19 times its paired Monte Carlo error, and the new learner has the smaller error
  in 1 of the 100 series. With two-sided folds, outside the rule, the order is the same (0.087 against
  0.072). A reference arm with the boosted trees of the chapter's study repeats the 21 stored rows of that
  study to their four digits. Why the new learner loses in this design was not measured.
- **The measured case for the docstrings.** 200 rows, 150 controls that all matter a little, the effects
  −1, 0 and 1, 48 datasets, `double_ml` with five folds. With one map for both models (`"ridge"`,
  `"linear"`, a ridge with the penalty 100 for both) the estimate rises by exactly 1 when the effect does.
  With penalties chosen apart the factor is 0.92 for the default and 0.89 for the lasso. The larger bias
  in this design is another one, which one penalty for both does not remove: what the penalties leave of
  the confounding (+0.26, +0.38, and +0.25 with the penalty 100 for both). `"ridge"` and `"linear"` leave
  little of it and are no remedy either: their estimates scatter about twice as widely, their standard
  error is 0.39 and 0.35 of that spread, and their 95% intervals cover in 56% and 50% of the datasets.
- Both studies were placed in a folder of their own and not in that of the two measurements for #54 and
  #81, whose page is generated and whose text is pinned by a hash.
- **Archived scripts without a replay.** Every call of an estimator in the scripts of `docs/audits` and of
  `scripts/` was read. Fourteen scripts name `"ridge"` or `"lasso"`, or no learner, and no test that runs
  here replays their fits. They were left as written and were not run again; `docs/audits/README.md` lists
  them, with the learners of 1.1.4 that their reports describe. The other choice, to pass those learners
  as objects in each of the fourteen, would have changed archived code that cannot be run here, since most
  of it needs data that are not in the repository.

**Step 5** (`dml_ts/dml/_panel.py`). The new estimate is the slope θ at which the held-out residual of
the outcome model for `Y - θT` is uncorrelated with the treatment residual. Both models keep their
own penalties. The standard error divides the score by the derivative of this equation. With today's
formula the interval of the new slope covers in only about 51% in Chapter 8.

A trial on 2026-12-24 with `RidgeCV`, 200 panels a design. Its scripts and output, and those of the
reviewer below, will be archived with the protocol of this step:

| Design | RMSE now → corrected | Coverage now → corrected |
|---|---:|---:|
| Chapter 8, effect -0.8 | 0.208 → 0.082 | 34% → 83% |
| Chapter 8, effect +0.8 | 0.196 → 0.092 | 46% → 84% |
| Chapter 8, effect 0 | 0.033 → 0.079 | 72% → 82% |
| 40 units, 10 periods, 55 columns, effect 1, five settings | 0.076 to 0.323 → 0.059 to 0.312 | 85-90% → 90-96% |
| One control (study of 2026-11-28), two designs | 0.054 → 0.054 | 94% → 94% |

The five settings are a confounding of 0.1 and 0.3 for each control with noise 1, and of 0, 0.5 and 1 with
noise 5. The reviewer of this plan ran the trial again with code of their own:

- On the same panels of Chapter 8 the slope of today has the same error, and the corrected one 0.085, 0.094
  and 0.081.
- On other panels of 40 units, without unit effects, they ran eight settings, two of them among the five.
  With an effect of 0, confounding 1 and noise 5 the corrected slope does worse: 0.330 against 0.275.
- Their strongest case of the fault has an effect of 1, confounding -1 and noise 1. The error falls from
  0.225 to 0.079, and the coverage rises from 4% to 85%.
- With an effect of 1, noise 1 and confounding 1 or 5 the two slopes are alike (error 0.079 to 0.080), and
  both cover in about 87%. So the corrected interval can cover less often than the table shows.

What follows from both:

- The corrected slope does not make `PanelDML` the best choice in Chapter 8: a regression with product
  effects has an error of 0.015 and covers in 93%. The chapter keeps that advice.
- Two alternatives failed in the trial and are not built: one penalty chosen by the slope's own loss
  (it covered in 4% of the panels at 40 units, confounding 0.3, noise 1), and the usual one-step shortcut
  (error 0.65 in Chapter 8 at the effect -0.8).
- The equation can have more than one solution. It had three in 1 or 2 of 200 panels, in two of the five
  settings and in two of the reviewer's eight. The protocol says which one is taken.
- The protocol is frozen before the run and discloses both trials as pilots. It covers `RidgeCV` and
  `LassoCV`, and it says whether both have to meet the rule or one is enough. The slope is adopted if all
  of these hold:
  - at least 92.5% coverage in each gating design of the study of 2026-11-28 whose model holds. The design
    with a slope of the controls for each unit is not one of them. No treatment of this model removes that
    slope, and the interval covers in under 1% of its panels with either estimate;
  - in Chapter 8 at ±0.8 a bias of at most 0.03 and a smaller error than now;
  - in the five 40-unit settings of the trial at most 1.1 times today's error, and no lower coverage beyond
    simulation error.
- Chapter 8 at effect 0 is reported and not judged: the larger spread there is a price that the owner
  accepted. A 40-unit setting with an effect of 0 and the reviewer's strongest case are reported beside it.
- The study of 2026-11-28 expected a repeat to miss 92.5% by chance in about one of ten runs, in its design
  with period effects at 80 units. The protocol says before the run how such a miss is told from a fault.

**Step 6.** The study of step 5 also varies the number of controls and of units. Its protocol lists the
candidate rules (columns against rows, columns against units, units alone) and the criterion that picks
one. If none meets it, the result states the facts and no warning is added.

**Step 7.** Four version sites and `uv.lock`, the changelog, the full gate, tag and release page. Nothing
goes to PyPI. The release page gets `draws.csv.gz` of the fold study (163 MB; SHA-256 in the `provenance.json`
of its audit), which is kept outside the repository until then. With that file in the audit's folder the
tier 3 test of the archive runs.

## 4. When the work stops for the owner's word

- The study of step 5 fails its rule. The estimator then stays as it is, and the result is recorded.
- The fold study speaks against the two-sided option under the condition that the book states for it.
- A number that is measured again overturns a conclusion of the book, and not only a digit.

## 5. Not in this round

The other open issues, among them #50 (g-estimation under feedback), #62 (two remaining FRED cases) and
#81 (intervals with few treated rows). Also not: the cosine interval, a new default interval, and
two-sided folds as the default.

## 6. State

| Step | State |
|---:|---|
| 1 | merged (#128) |
| 2 | merged (#130) |
| 3 | done (#138) |
| 4 to 7 | open |

## 7. The owner's answers of 2026-12-27

The owner answered five questions, one at a time, each by choosing among written options. Afterwards the
owner approved a plan that carries the answers out. Where this section differs from what stands above it,
this section holds.

| Question | Answer |
|---|---|
| In which order the work goes on | The learner change of step 4 comes first. With it comes a measurement of what each candidate repair of #54 achieves with the new learner. The owner decides the repairs afterwards, with those numbers |
| Whether the evidence may decide the default fold layout | Yes. The measurement for #54 treats the layout, forward or two-sided folds, as one of the choices. A change of the default still needs a study with a rule fixed in advance, and the owner's word after it |
| How #50 is repaired | Before the release, in two parts. Today's computation moves to a name that says what it is. After that, `mode="series"` becomes the recursion on the state at each treatment's own date, with tests and with a study under a rule fixed in advance. The recursion comes after the repair of #54 and uses the interval which that repair selects |
| Whether the book's numbers change once or twice | Once. The learner change stays a draft pull request until the repair of #54 is ready. Listings, stored studies and prose are measured and reviewed once. `main` gets the learner change later, and that one pull request is large and is reviewed in stages |
| Two waiting items | Both are allowed. The rehearsal output of the fold study, kept outside the repository, may be deleted. Pull request #131, on the guidance for coding agents, may be merged after it is brought up to date with `main`, its checks pass and an independent review has nothing open |

**Carried out on 2026-12-27.** The rehearsal output was deleted (about 2.9 GB). Twelve small logs of checks
in one of its folders are no rehearsal output and were kept. The table of all draws of the fold study
(`draws.csv.gz`, step 7) was not part of it and stays outside the repository until the release.

**The plan approved after the answers** is not in the repository. Three things in it belong to this record.

- A second measurement, for #81: what each candidate response achieves when few rows carry the treatment's
  variation. The candidates are a notice, an estimate without an interval below a threshold, and an interval
  from scores adjusted for leverage. A refusal to fit is not among them, because by the project's rule a
  diagnostic may warn and should not block estimation. The owner can overturn that choice.
- Both measurements are exploratory. They fix no default and no printed number. Where a default is to change,
  a study with a rule fixed in advance and new seeds follows. The default learner is not meant here: the
  owner decided it on 2026-12-24.
- The two questions that are still open are asked again, one at a time, each with the table of its
  measurement.

**Still open for the owner.** What counts as the repair of #54 for a reader who keeps the defaults, and what
the fit does when few rows carry the treatment's variation (#81).

**What this changes above.**

- The first paragraph, "One pull request a step", gets one exception: the learner change of step 4 and the
  repair of #54 share one pull request, as section 10.2 of the [roadmap review](2026-12-25_roadmap_review.md)
  proposed.
- Section 1, "forward stays the default": forward folds are the default. Another layout can replace them only
  after a study with a rule fixed in advance and the owner's word.
- Section 2 and section 3, step 4: the listings are not measured again in step 4 alone. Listings, stored
  studies and prose are measured once, when the repair of #54 is ready.
- Section 4: the work also stops for the owner's two open answers, and for the owner's word on a change of the
  default fold layout.
- Section 5: a new default interval and two-sided folds as the default are now candidates for the repair of
  #54. The cosine interval stays out, because the locked temporalcv does not have it.
