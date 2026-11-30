# The paired stress study: its protocol (frozen)

Date: 2026-11-30. Status: **frozen.** Its SHA-256 is recorded in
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
    "learner": "ridge",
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
    "learner": "ridge",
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
    "learner": "ridge",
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
    ]
  }
}
```

## 7. Amendments

None.
