# The paired stress study: its protocol (frozen)

Date: 2026-11-30. Status: **frozen, with three amendments (section 7).** Its SHA-256 as frozen is recorded in
`docs/plans/active/2026-11-24_backlog_landing.md` (Addendum 10), in the commit that holds it and
the script, which is pushed before any replication of section 5's archived run. A change after
that is an amendment, dated, with its reason, appended to section 7; the results of every run
are kept.

## 1. Source and rule

The study is `scripts/validate_falsification.py`, written in the working copy of November 2026
and held out of the landing until the panel estimator was redesigned (the plan's Part III;
Addendum 9, step C1). This protocol governs its first run on the redesigned `PanelDML`.

- The configuration is fixed here, before the run, and the results are **printed whatever they
  show**. A re-run after the results are seen is an amendment (section 7).
- A fit that raises `ValueError` or `LinAlgError`, or returns an estimate that is not finite or
  a standard error that is not positive, stays in the draws as a row with its message. Coverage
  is reported twice: over the successful fits, and over all attempted fits with a failure
  counted as an interval that does not cover. No draw is dropped, and no seed is replaced.
- The branch was built on the head of #100 (`2cae448`), not on `main`, because the script
  needs #100's estimator and #100 awaited its merge. It is merged with `main` before its pull
  request opens.

## 2. What was seen before this protocol was frozen

- **The archived run of 2026-11-20** (master seed 20261120, 500 replications, the working
  copy's estimators): its eight rows are in the held report and are known to me. Among them:
  the HAC interval covered in 432 of 500, the lag-zero one in 310; with the common cause left
  out the bias was +0.5002 and no interval covered; the panel fit covered in 262 of 500 with
  unit clustering and in 453 with two-way clustering.
- **Three scenarios use estimators that have not changed since** (`serial`, `overlap`,
  `hidden_confounder`). On the old seed the ported script reproduces the archive's draws of
  their first 12 replications exactly (largest difference 0.0). Their rows under the new seed
  are therefore expected to be close to the archive's, and the checks of section 4 that
  concern them were first set after that archived run.
- **The panel scenario's three fits are new.** While porting I ran 12 replications of them on
  the old seed and 20 on the pilot seed, and read the method names and the count of failed
  fits only (0 of 36 and 0 of 60). I have not seen an estimate, a standard error or a coverage
  of any of the three.
- **The master seed of the archived run of this protocol, 20261130, has not been run.**

## 3. Designs

The target effect is 2 in each. Every replication takes four independent streams from
`numpy.random.SeedSequence([master_seed, replication]).spawn(4)`, one a scenario, and the
methods of a scenario share its draw.

- **`serial`** (unchanged). 360 dates, two controls. The treatment's and the outcome's
  disturbances each follow a stationary AR(1) with coefficient 0.8 and unit variance, and are
  independent of each other. One `TemporalPLRDML` fit (no lags, three splits, the `ridge`
  learner, `random_state=42`) gives both rows: `lag0` recomputes its standard error from the
  fit's scores with bandwidth zero, `hac` is the fit's own.
- **`overlap`** (unchanged). 360 rows, one binary control. `balanced` assigns the treatment
  with probability 0.5; `weak` with 0.95 or 0.05 by the control, on the same uniforms and
  noise. `double_ml`, three folds, `ridge`, `random_state=42`.
- **`weekly_shocks`** (changed, section 4). 24 units over 16 weeks, two controls. The treatment
  is the first control plus a shock shared by all units of a week plus noise. The outcome is
  twice the treatment plus the second control, a unit effect, a second and independent shared
  weekly shock, and noise. The two weekly shocks are independent, so they do not confound; they
  make the scores of a week move together. Three `PanelDML` fits, each
  `nuisance="basis_within"` with `RidgeCV(alphas=np.logspace(-3, 3, 13))` for both learners,
  three folds of whole units, `random_state=42`:
  `unit_effects` (`fixed_effects="individual"`, unit-clustered standard error),
  `unit_week_effects` (`fixed_effects="twoway"`, unit-clustered) and
  `unit_week_effects_two_way_se` (`fixed_effects="twoway"`, two-way clustered). The last two
  share their estimate.
- **`hidden_confounder`** (unchanged). 360 rows, two controls and one unobserved standard-normal
  cause that enters the treatment and the outcome with coefficient one. `observed_only` leaves
  it out, which adds exactly 0.5 to the population slope; `include_confounder` adds it to the
  controls. `double_ml` as above.

The panel design lies outside the PanelDML study (one control, six periods, 80 or 160 units):
it has two controls (nine dictionary columns), 16 periods and 24 units. Its rows are printed
as they come and validate nothing beyond this design.

## 4. What changed from the November script, and why

1. **The panel scenario has three fits where it had two.** The November script fitted one
   panel model and compared unit clustering with two-way clustering of the same scores. The
   redesigned `PanelDML` offers two-way clustering only with two-way fixed effects, and
   two-way effects absorb the weekly shocks, so that pair can no longer be written. The
   scenario's question, what shocks shared within a week do to the interval, is now asked in
   two steps: unit effects against unit and week effects (the first leaves the shocks in the
   scores, the second removes them), and then two-way clustering against unit clustering once
   the shocks are removed. The first row is the reference of both.
   The owner chose this form on 2026-11-30, among three put to them (these three fits; two
   fits that both absorb the weeks; no panel scenario), before any estimate of the fits was
   seen.
2. **A new master seed**, 20261130, so that no row of this run was seen before the protocol.
3. **Three columns join the summary:** `covered` (a count), `coverage_of_attempted` (a failed
   fit counts as a miss) and `nominal_in_interval` (whether 0.95 lies in the exact binomial 95%
   interval of the coverage).
4. **`check_controls` says what it checks, and no more** (review row S304: it passed the HAC
   row at 86.4% coverage, and "controls passed" read as if that interval were calibrated).
   Each check uses four Monte Carlo standard errors:
   - the bias of `observed_only` is 0.5 and that of `include_confounder` is 0;
   - `hac`, `unit_week_effects` and `include_confounder` each gain coverage over the reference
     of their scenario, by more than four paired standard errors;
   - the sampling SD under `weak` overlap exceeds that under `balanced`;
   - the coverage of `balanced` and of `include_confounder`, the two rows whose model holds
     with independent rows, lies within 0.0390 of 0.95, that is between 456 and 494 of 500.
   The last is a coarse guard: a method that covers in exactly 95% fails it with probability
   0.00013, and one that covers in 93% still passes it in 95 runs of 100; it refuses reliably
   only a rate of 88% or less. **Not checked:** that `hac`, `weak` or any panel row covers at
   the nominal rate. A gain over a reference is not calibration; `nominal_in_interval` states
   it row by row, and the report prints that column.
   No gain is asked of `unit_week_effects_two_way_se`: once the week effects are absorbed, no
   direction is predicted for it.
5. **A provenance file**, `stress-provenance.json`, on the pattern of the chapter tables: the
   script's hash, the configuration below, the versions, the thread settings and the hashes of
   the two outputs. `test/validation/test_paired_stress.py` compares it with this protocol.

The scenarios `serial`, `overlap` and `hidden_confounder`, the stream layout, the failure rule
of the fits and the pairing are as in the November script.

## 5. Runs

- **Pilot** (done before freezing, for time and failures only): master seed 9000, 20
  replications, four workers, output to a scratch folder: 2.1 seconds, no failed fit. Its
  estimates were not read.
- **The archived run:** from a `git archive` export of the commit that holds this protocol,
  with `PYTHONPATH` set to the export, the locked environment, one numerical thread a process
  (`OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS`, `MKL_NUM_THREADS` and `DML_N_JOBS` all 1), under
  the memory guard: `--repetitions 500 --seed 20261130 --check-controls`, once with 12 workers
  and once with one. The three output files of the two runs are compared with `cmp`.
- If `--check-controls` raises, the outputs are kept and archived all the same, the failure is
  reported in the report's first paragraph, and the nightly step is not added until the owner
  has decided what follows.

## 6. Outputs

In `docs/audits/2026-11-19_time_series_dml/`: `stress-draws.csv.gz` (one row a replication and
method), `stress-summary.csv` and `stress-provenance.json`. The report
`10-property-tests-and-falsification.md` prints one row a method: bias, empirical SD, mean SE,
intervals that cover out of the successful fits, whether 0.95 lies in the coverage's binomial
interval, and the paired change in coverage with its Monte Carlo standard error; and one
sentence with the number of failed fits. `test/validation/test_paired_stress.py` rebuilds each
of those rows from the draws.

## Configuration

As amended (section 7): `max_failed_share` joined the checks (Amendment 1), and three scenarios
name their learner as the object they fit (Amendment 3). The block as frozen is this file in
commit `7173b36`.

```json
{
  "target": 2.0,
  "nominal": 0.95,
  "master_seed": 20261130,
  "repetitions": 500,
  "streams": "numpy SeedSequence([master_seed, replication]).spawn(4), one stream a scenario",
  "serial": {
    "n": 360,
    "ar_coefficient": 0.8,
    "estimator": "TemporalPLRDML",
    "n_lags": 0,
    "n_splits": 3,
    "learner": "Ridge(alpha=1.0) for both nuisances",
    "random_state": 42,
    "methods": {
      "lag0": "newey_west_se with bandwidth 0",
      "hac": "the fit's own HAC SE"
    }
  },
  "overlap": {
    "n": 360,
    "estimator": "double_ml",
    "n_folds": 3,
    "learner": "Ridge(alpha=1.0) for both nuisances",
    "random_state": 42,
    "methods": {
      "balanced": 0.5,
      "weak": [
        0.05,
        0.95
      ]
    }
  },
  "weekly_shocks": {
    "units": 24,
    "weeks": 16,
    "estimator": "PanelDML",
    "nuisance": "basis_within",
    "learner": "RidgeCV(alphas=np.logspace(-3, 3, 13)) for both nuisances",
    "n_folds": 3,
    "random_state": 42,
    "methods": {
      "unit_effects": [
        "individual",
        "unit_cluster"
      ],
      "unit_week_effects": [
        "twoway",
        "unit_cluster"
      ],
      "unit_week_effects_two_way_se": [
        "twoway",
        "two_way_cluster"
      ]
    }
  },
  "hidden_confounder": {
    "n": 360,
    "estimator": "double_ml",
    "n_folds": 3,
    "learner": "Ridge(alpha=1.0) for both nuisances",
    "random_state": 42,
    "methods": {
      "observed_only": "controls x",
      "include_confounder": "controls x and u"
    }
  },
  "failures": "a fit that raises ValueError or LinAlgError, or returns a non-finite estimate or a standard error that is not positive, stays in the draws as a row with its message; coverage is reported over the successful fits and over all attempted fits",
  "checks": {
    "monte_carlo_se_multiple": 4,
    "bias": {
      "observed_only": 0.5,
      "include_confounder": 0.0
    },
    "paired_coverage_gain": [
      "hac",
      "unit_week_effects",
      "include_confounder"
    ],
    "coverage_near_nominal": [
      "balanced",
      "include_confounder"
    ],
    "larger_sampling_sd": [
      "weak",
      "balanced"
    ],
    "max_failed_share": 0.02
  }
}
```

## 7. Amendments

### Amendment 1, 2026-11-30: after the archived run and its review

The archived run of section 5 had been made, and its rows were known, when this amendment was
written. Three reviews followed the run: a fresh agent on the code, a fresh agent on every
claim of the report, and GPT-6.2-Astra on both. Each finding was re-run before it was taken.
Sections 1 to 6 stand as frozen; only the configuration block is replaced by the amended one.
The file as frozen is in commit `7173b36` (SHA-256
`cf30a749e872975536b056178abcce618ee0803b884ac432f687f83bc6e6116a`).

**The wording of this protocol, corrected. The code did then what it does now.**

1. Section 4, item 4, says "Each check uses four Monte Carlo standard errors". The check of
   the sampling SD under weak overlap has no margin: it asks only that this SD exceed the
   balanced one.
2. The same item calls `balanced` and `include_confounder` "the two rows whose model holds
   with independent rows". The model of `weak` holds as well. The two rows are the ones that
   carry no stress, and choosing them is this protocol's decision.
3. Section 2 says the checks of the three unchanged scenarios "were first set after that
   archived run". That holds for the two biases, the gains and the ordering. The coverage
   band of item 4 is new in this protocol. It was set knowing the two rows' coverage in the
   November run (470 and 477 of 500), on estimators whose draws under the November seed the
   script reproduces exactly, in all 500 replications.
4. Item 4 says the band "refuses reliably only a rate of 88% or less". In numbers: it refuses
   a method that truly covers in 88% of draws in 98.6% of runs, one at 89% in 93.7%, one
   at 90% in 79.2%. It also refuses over-coverage: a method at 99.5% in 95.8% of runs.
5. Section 6 speaks of "the number of failed fits". The run has 4,500 rows, one a replication
   and method, and 4,000 fits: the two rows of `serial` come from one fit.

**The script, changed** (SHA-256 of the amended script:
`1a9dd5888690fd4f9d0c807c87c211b9c302e95f70bcd7bfcd0fe7910ed8d6c7`).

6. A fit that raises is recorded with its exception's type before the message. Before, an
   exception with an empty message left an empty failure cell, which the summary reads as a
   success and then refuses, after the draws are written. No fit of the archived run raised.
7. `check_controls` refuses a run in which a row has more failed fits than 2% of its attempts
   (`max_failed_share` in the configuration). Before, it read no count of failures, and a run
   in which every fit of a row failed passed it. The bound is not zero because the design
   itself produces a few refusals: in an exploratory run made after the archived one (master
   seed 777, 2,000 replications), the estimator refused 4 of the 2,000 two-way clustered fits
   ("two_way_cluster variance contains non-positive values") and no other fit failed. The
   archived run has no failed fit.
8. A new option, `--compare`, fails unless the run's summary equals an archived one: labels
   and counts exactly, the other numbers to a relative 1e-6. The weekly job passes it, so its
   replay of this seed is compared with the archive and not only checked for directions.
9. The provenance file records the version of `temporalcv`.
10. The docstrings of `check_controls` and `summarize` say what items 1 and 2 say, and that
    `nominal_in_interval` is false when no fit of a row succeeded.

**The re-run.** The amended script is run again as section 5 prescribes, from an export of the
commit that holds this amendment. It is a run made after the results were seen. The first
run's files are kept in commit `9cf24c0` (SHA-256 of its draws
`706e46d1c95d41e4b51ae5539b061cf0bcb161cfa195df57f9990de82299ac6f`, of its summary
`29fc6d085cfaeeaa61de37be6324156ff22ef82075b05ecf66b656bd1c106312`). The data-generating code
and the fits are untouched, so the draws and the summary are expected to be the same bytes;
what the re-run gave is recorded in Addendum 10 of the plan record.

### Amendment 2, 2026-11-30: after a second check of the corrected texts

A second fresh agent checked every claim of the documents as corrected under Amendment 1. No
number of the run and no quoted hash was wrong. Two corrections concern this file and the
script; the others are in the report and the plan record.

1. **Amendment 1, item 7, said too much.** "A run in which every fit of a row failed passed it"
   holds for one row only: with every two-way clustered fit failed, the check of the frozen
   script passed. With every fit of any other row failed, it refused, through the cells it
   reads. It also passed with a fifth of the fits of any one row failed (100 of 500, tried row
   by row on the archived draws).
2. **The script's docstrings, wording only** (SHA-256 of the script after this amendment:
   recorded in Addendum 10 of the plan record, since this file cannot hold the hash of a file
   whose text names this amendment). The module docstring called every scenario "a pair or a
   triple of fits"; `serial` is one fit with two standard errors. It called this protocol
   "frozen" where the configuration it prints is the amended one. The docstring of
   `compare_with_archive` omitted its absolute tolerance of 1e-12. No statement of the code
   changes.

Because the provenance file pins the script's hash, the study is run a third time, from an
export of the commit that holds this amendment. The first and the second run's files are kept
(commits `9cf24c0` and `960d248`). What the third run gave is recorded in Addendum 10.

### Amendment 3, 2026-12-27: the name `ridge` builds another learner from release 1.2.0 on

Release 1.2.0 gives the package one table of learner names (#51). Under it the name `"ridge"`
builds a ridge on standardized controls. Until release 1.1.4 it built `Ridge(alpha=1.0)` on the
controls as given, and `serial`, `overlap` and `hidden_confounder` fitted by that name. The
unchanged script would therefore give other draws under 1.2.0. By the owner's decision of
2026-12-24 the study names the learner it was run with, and its draws stay the same bytes.
Sections 1 to 6 stand as frozen; where sections 3 and 4 say `ridge`, they mean the learner named
here.

**The script, changed** (SHA-256 of the amended script:
`09a9cbf93678a76ba24265af20cb3c5dc696aae1f1bd7914f0c78969e2af7f7d`).

1. The three scenarios pass `Ridge(alpha=1.0)` as an object, a new one for each nuisance model
   of each fit, where they passed the name `"ridge"`. It is the learner that the name built when
   the three earlier runs were made. No draw, fold, seed or check changes.
2. The configuration names the learner of the three scenarios as
   `Ridge(alpha=1.0) for both nuisances`, as it already named the panel's learner. The block
   above is replaced by the amended one.
3. The module docstring says what item 1 says.

**The re-run.** Because the provenance file pins the script's hash, the study is run a fourth
time as section 5 prescribes, from an export of the commit that holds this amendment. It is a
run made after the results were seen. The data-generating code is untouched and each fit gets
the learner it got before, so the draws and the summary are expected to be the first run's
bytes (SHA-256 of the draws `706e46d1c95d41e4b51ae5539b061cf0bcb161cfa195df57f9990de82299ac6f`,
of the summary `29fc6d085cfaeeaa61de37be6324156ff22ef82075b05ecf66b656bd1c106312`). The third
run's provenance file is kept in commit `3a9288a`. What the fourth run gave is recorded in
`docs/plans/active/2026-12-24_follow_ups.md`, under step 4.
