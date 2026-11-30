# The PanelDML study (2026-11-28)

Status: **both full runs are done and byte-identical. By the protocol's own rule the study is
not valid, by one replication, and it draws no verdict; its draws show that no candidate would
pass in any case. The decision is the owner's.** The results are at the end of this file.

The study answers the question of the frozen protocol
([`docs/plans/active/2026-11-27_paneldml_protocol.md`](../../plans/active/2026-11-27_paneldml_protocol.md),
SHA-256 `bd5bf7407ef92cac706569eff9fd1cdaf54411d36c3c9b7fb32b6f939ad00bd2`): which nuisance
treatment lets `PanelDML` recover a constant effect of 2 with intervals that cover. The
decision that follows is the owner's (design gate, section 6.5).

## Files

| File | What it is |
|---|---|
| `run.py` | The harness: the generator of the protocol's section 2, the arms of section 3, the seeds of section 5, the workers and the draws file |
| `report.py` | Tables and verdicts of section 4 from a draws file. It imports neither `dml_ts` nor `run.py`. Amended after run 1 (see "Changes to the report script") |
| `results/` | `draws.csv.gz` (identical in both runs), `report.md` (every cell, size, arm and learner), the two runs' `summary` files and `provenance.txt` |
| `challenge/` | The independent challenger's scripts and outputs: its own verdict code, its checks of the data, seeds, arms and true-nuisance arms, and its large simulations |
| `few_treated_units.py`, `few_treated_units.txt` | Not a cell of the protocol: the coverage of the unit-clustered interval when few units carry treatment variation |
| `supplementary_checks.py`, `supplementary_checks.txt` | Not cells of the protocol: a period effect that is not in the control, the cubic dictionary with many controls, and the named lasso under rescaling |

## How it is run

Three packages are needed, one for each group of arms:

```bash
# arm Z: main, the estimator that demeans the controls (55073a7)
git archive 55073a7 dml_ts | tar -x -C <main-export>
# arm S: the snapshot of the uncommitted redesign
git archive refs/snapshots/backlog-2026-11-24 dml_ts | tar -x -C <snapshot-export>
# arms A, B, C and T: an export of the commit under study, which holds this folder
git archive <commit> | tar -x -C <branch-export>
```

The runs of this report used `fdae411`. The harness gives arms A, B and C their learners
as objects, so the refusal by name that followed the decision below does not stop a re-run
from a later commit; the fits of B and C then emit the warning of that decision.

The harness is started from the branch export, so that the tree under study cannot change
during a run, under the memory guard of the landing (at most 16 Python processes, one thread
each, in a 40 GiB scope):

```bash
systemd-run --user --scope -p MemoryMax=40G -p MemorySwapMax=0 \
  venv/bin/python -B <branch-export>/docs/audits/2026-11-28_paneldml_study/run.py full \
  --out <run-dir> --main-export <main-export> --snapshot-export <snapshot-export> --jobs 14
venv/bin/python -B docs/audits/2026-11-28_paneldml_study/report.py <run-dir>/draws.csv.gz \
  --markdown <run-dir>/report.md
```

`pilot` in place of `full` runs 20 replications a cell and prints the projected time. Each
worker checks that the package it imported is the one its group was given.

## What the harness decides that the protocol leaves open [H]

1. **Two-way cell.** The period effect is added to the control first, and the quadratic term
   is the square of that control: `X = mu_i + lambda_t + noise`, `g = X**2`,
   `T = alpha_i + 0.8 g + lambda_t + e_T`, `Y = 2 T + alpha_i + g + lambda_t + e_Y`.
2. **The order of the random draws** in a replication: `alpha`; `z` or the noise of `mu`;
   `lambda` (two-way only); the noise of `X`; `e_T`; `e_Y`; then the cell's own draws (the
   dropped rows of the unbalanced cell, the unit-level treatment noise of the absorbed cell).
3. **The learners' seed** is the first 32-bit word of the replication's second child seed.
   It seeds the fold shuffle, the forest, boosting and `LassoCV` (which does not use it with
   its cyclic coordinate descent); `RidgeCV` has no seed.
4. **Arm T** uses the package's own transforms, folds and score with the generator's
   conditional means in place of the learners' predictions. Units with one row are left out,
   as the candidates leave them out. In the feedback cell the conditional means also
   condition on the lagged outcome, which the generator uses there.
5. **The dictionary.** For arm A the estimator builds it, so the learner is `RidgeCV` or
   `LassoCV` alone. For arms B and C "lasso on the dictionary" is a pipeline of
   `StandardScaler`, `PolynomialFeatures(3, include_bias=False)` and `LassoCV`.
6. **Arm B with two-way effects** gives the learners the period means of the control and of
   the treatment (Fuhr and Papies, Section 4.5.4, add both), taken over the training units
   of each fold, so that nothing of a held-out unit enters a fit. This is a behaviour of the
   package at the commit the runs used (`fdae411`), not a choice of the harness; it differs
   from the package the pilot ran (see the pilot's section).
7. **Two-way clustered errors** in the two-way cell are computed from the same fits for arms
   A, B, C and T. They are not computed for Z and S.
8. **Arm Z runs `main` at `55073a7`,** the head when the study ran. Its `PanelDML` class is
   byte-identical to the one at `c84ce72`, the commit the session plan named.
9. **A raise of any exception type** counts as a non-covering replication and is stored with
   its type and message. The verdict for the absorbed cell asks for a raise in all 20
   replications of an arm.
10. **Workers** run with one BLAS thread and `DML_N_JOBS=1` (a forest uses one core), so that
    a second run can give the same bytes.

## Pilot (2026-11-28, commit `5d7b79c`)

20 replications in each of the 13 cell-sizes, 14 workers: 39 tasks in 122 s; the tasks took
1,166 s in all. A full run of 1,000 replications a cell is projected at **1.16 hours** with
14 workers (16.2 CPU hours), under the protocol's limit of four hours. Fit seconds by arm, in
the pilot: forests 138 to 167 s an arm, boosting 72 to 104 s, lasso 30 to 41 s, ridge 3 s,
the true-nuisance arms under 1 s.

The pilot's rows were used to test the harness and the report script, not to judge an arm:
at 20 replications a coverage has a Monte Carlo standard error of about 5 points.

The package changed between the pilot and the full runs. Two reviews of the branch came in
after the pilot, and their repairs (`ecf397b`, `fdae411`) changed what arm B gives its
learners in the two-way cell: period means over the training units, of the control and of
the treatment, where the pilot's package took the control's period means over all rows. The
full runs used `fdae411`. On the pilot's 20 panels of the two-way cell all 120 rows of arm B
differ between the two packages (the largest change of an estimate is 0.039, and three
coverage flags change). No other estimate of the pilot differs by more than 1e-9; the
messages of the refusals in the absorbed cell were reworded.

## Results (two full runs, 2026-11-28 and 2026-11-29)

**By the protocol's own rule the study is not valid, by one replication, so it draws no
verdict. What the draws show is that no candidate would pass in any case.** Both statements
were recomputed from the draws alone by an independent challenger (a fresh agent with the
protocol, the harness and the draws, and none of the author's conclusions); its code and
`report.py` agree on every row.

| | run 1 | run 2 |
|---|---|---|
| started, finished (UTC) | 2026-11-28 23:15:39, 2026-11-29 00:23:58 | 2026-11-29 00:24:12, 2026-11-29 01:32:27 |
| tasks, workers, wall time | 723, 14, 4,096 s | 723, 14, 4,093 s |
| rows of the draws file | 180,300 | 180,300 |
| SHA-256 of `draws.csv.gz` | `acf36630c9c4d01eab70e623a43a7cafd71098de418fbb95a54b87a5f6e6eff7` | `acf36630c9c4d01eab70e623a43a7cafd71098de418fbb95a54b87a5f6e6eff7` |

The two files are byte-identical (`cmp`). `results/` holds the draws, the full table (`report.md`),
both runs' summaries and a provenance record written after run 1 (the harness stores no paths
or commits; each export was checked against a fresh `git archive` of its revision).

### Validity (protocol, section 4)

| Check | Result |
|---|---|
| The three true-nuisance arms cover and meet the bias rule in each of the 10 gating cell-sizes | **29 of 30.** `within` in the two-way cell at 160 units covers in **924 of 1,000** replications; the rule asks for 925. Its bias rule is met (bias/SD -0.036) |
| Arm Z fails the quadratic cell with both learners | Yes: 0 of 1,000 at both sizes, with both learners (bias +1.04 to +1.06) |
| Every arm raises `ValueError` in the absorbed cell | Yes: 300 of 300 rows, 20 for each of the 15 arm-learner pairs |

What the one miss is, from the challenge (its finding 1, re-run with another seed):

- **Not a harness error.** With the generator's conditional means as nuisances, the residuals
  are noise in every cell, and a noise-only regression that never sees the data reproduces
  the stored rows of the true-nuisance arms to 1e-15.
- **A small real shortfall of the standard error.** When the period effects are estimated on
  the training folds, the unit-clustered standard error is a little short. On 1,000,000
  replications: coverage 94.52% and mean SE over SD 0.987 at 160 units (94.55% and 0.988 with
  another seed), against 94.72% and 0.996 for the same statistic with unit effects only. At
  80 units: 94.03% and 0.976 (94.06% and 0.976), against 94.44% and 0.992.
- **The rest is a tail event.** At a true coverage of 94.5%, 924 or fewer of 1,000 has
  probability 0.003; 2 of 1,000 blocks of 1,000 replications fall below 925.

The challenge also found that the validity rule is weaker and more fragile than the protocol
assumed (its finding 3). The true-nuisance arms are the same noise regression in every cell,
so the 30 checks are 22 distinct statistics, they cannot detect a faulty cell, and with true
coverages of 94.0% to 94.7% they fail a correct study about 8% of the time.

### What the candidates' draws show (for information; not a verdict)

Coverage of the unit-clustered 95% interval, in percent, by gating cell and number of units.
A flag marks a cell that is not passed: `F` coverage below 90%, `m` marginal (90% to 92.5%),
`b` covers but misses the bias rule.

| arm, learner | linear 80 | linear 160 | quadratic 80 | quadratic 160 | interactive 80 | interactive 160 | uncorrelated 160 | twoway 80 | twoway 160 | unbalanced 160 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| T within | 94.3 | 95.1 | 94.6 | 95.5 | 93.8 | 94.7 | 94.2 | 92.8 | 92.4 m | 96.0 |
| T cre | 94.3 | 95.1 | 94.6 | 95.5 | 93.8 | 94.7 | 94.2 | 93.8 | 93.2 | 96.0 |
| T fd | 95.1 | 95.6 | 94.9 | 97.0 | 93.0 | 94.0 | 94.7 | 94.0 | 94.1 | 94.1 |
| A ridge | 94.2 | 95.1 | 95.2 | 95.3 | 0.3 F | 0.0 F | 93.6 | 93.3 | 93.1 | 95.7 |
| A lasso | 94.1 | 94.9 | 95.1 | 94.9 | 0.5 F | 0.0 F | 93.7 | 92.9 | 93.0 | 95.4 |
| B lasso | 93.9 | 94.9 | 95.4 | 95.1 | 9.4 F | 0.4 F | 93.6 b | 92.0 m | 92.1 m | 95.6 |
| B boosting | 91.1 m | 92.0 m | 71.2 F | 78.1 F | 11.8 F | 0.7 F | 59.2 F | 38.1 F | 44.0 F | 75.1 F |
| B forest | 84.1 F | 85.5 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F |
| C lasso | 94.5 | 95.1 | 94.4 | 96.7 | 3.5 F | 0.1 F | 93.6 | 90.2 m | 93.2 | 93.9 |
| C boosting | 88.2 F | 90.0 m | 28.3 F | 28.1 F | 8.0 F | 0.3 F | 29.1 F | 4.8 F | 3.1 F | 24.1 F |
| C forest | 73.6 F | 77.8 F | 0.0 F | 0.0 F | 0.1 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F |
| S forest | 91.9 m | 94.1 | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F |
| S boosting | 87.5 F | 90.6 m | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F |
| Z forest | 92.8 b | 93.4 b | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F |
| Z boosting | 88.7 F | 90.9 m | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F | 0.0 F |

Bias over SD (the bias rule is |bias| <= 0.2 SD):

| arm, learner | linear 80 | linear 160 | quadratic 80 | quadratic 160 | interactive 80 | interactive 160 | uncorrelated 160 | twoway 80 | twoway 160 | unbalanced 160 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| T within | -0.034 | +0.028 | -0.005 | +0.017 | -0.004 | -0.017 | +0.028 | -0.024 | -0.036 | -0.023 |
| T cre | -0.034 | +0.028 | -0.005 | +0.017 | -0.004 | -0.017 | +0.028 | -0.016 | -0.034 | -0.023 |
| T fd | -0.049 | +0.001 | -0.002 | +0.003 | +0.002 | +0.001 | +0.034 | -0.025 | -0.036 | -0.052 |
| A ridge | -0.042 | +0.029 | -0.008 | +0.018 | +4.233 | +6.079 | +0.035 | -0.030 | -0.041 | -0.027 |
| A lasso | -0.050 | +0.024 | -0.022 | +0.008 | +4.228 | +6.036 | +0.027 | -0.039 | -0.043 | -0.034 |
| B lasso | -0.050 | +0.027 | +0.025 | +0.037 | +3.140 | +4.451 | +0.203 | +0.091 | +0.062 | -0.006 |
| B boosting | -0.237 | -0.151 | +1.231 | +1.179 | +2.745 | +4.006 | +1.377 | +1.613 | +1.558 | +1.204 |
| B forest | +0.892 | +0.798 | +5.601 | +4.942 | +4.853 | +5.708 | +4.011 | +7.616 | +6.241 | +4.977 |
| C lasso | -0.079 | -0.012 | -0.013 | -0.005 | +3.522 | +5.161 | +0.030 | -0.015 | -0.049 | -0.069 |
| C boosting | -0.364 | -0.292 | +2.021 | +2.130 | +2.977 | +4.456 | +2.034 | +2.779 | +2.718 | +2.189 |
| C forest | +1.333 | +1.140 | +8.356 | +9.643 | +4.769 | +6.191 | +9.455 | +11.503 | +10.942 | +9.421 |
| S forest | +0.152 | +0.188 | +22.765 | +33.423 | +7.872 | +10.947 | +32.282 | +26.133 | +29.548 | +30.112 |
| S boosting | -0.377 | -0.353 | +18.793 | +28.226 | +6.745 | +9.524 | +26.838 | +23.733 | +28.670 | +25.481 |
| Z forest | +0.344 | +0.272 | +21.548 | +32.121 | +7.079 | +9.633 | +29.595 | +25.341 | +28.296 | +27.264 |
| Z boosting | -0.328 | -0.405 | +19.391 | +28.174 | +6.529 | +9.044 | +26.571 | +24.177 | +27.881 | +24.462 |

1. **The interactive cell decides everything, and no candidate can pass it.** Its confounder
   is `alpha_i * X_it`, a slope that differs from unit to unit. A partially linear model with
   an additive unit effect removes a unit constant and a function of `X_it`; it cannot remove
   a unit-specific slope. The bias does not go away with more units or another learner
   (challenge finding 2, re-run): its limit is +0.183 under `cre` and +0.255 under
   `first_difference` by formula (+0.184 and +0.256 on 400,000 units), and +0.256 under the
   cubic dictionary. The package's candidates at 16,000 units give +0.257 (A, ridge), +0.186
   (B, lasso) and +0.259 (C, lasso). The true-nuisance arms cover there only because they are
   handed `alpha_i * X_it`. The cell is a violation of the model, like the feedback cell, and
   the protocol gates on it.
2. **Outside that cell, `basis_within` covers and meets the bias rule in all eight other
   gating cell-sizes, with ridge and with lasso.** Its margins in the two-way cell are thin
   (929 to 933 of 1,000). On 20,000 fresh panels each, A with ridge covers in 93.75% at 80
   units and 94.21% at 160 (mean SE over SD 0.962 and 0.982); with another seed, 93.46% and
   94.36%. At 80 units 2 of 20 blocks of 1,000 fall below 925 in each of the two
   simulations, so a repeat of this study would call that cell marginal about one time
   in ten.
3. **`cre` and `first_difference` with the lasso on the dictionary come close and do not
   make it.** B misses the two-way cell (920 and 921: marginal) and the bias rule in the
   uncorrelated cell by 0.003 SD. C misses the two-way cell at 80 units (902: marginal). Their
   standard errors are short there (SE over SD 0.88 to 0.95) while the bias is small.
4. **The package's named forest and boosting fail every gating cell under `cre` and
   `first_difference`**, mostly through bias: in the quadratic cell +0.53 to +0.82 with the
   forest (coverage 0%) and +0.12 to +0.33 with boosting.
5. **Arms Z and S fail as expected**: +1.04 in the quadratic cell, +1.14 in the two-way cell.
   In the linear cell they come near to covering (87.5% to 94.1%).

### The cells that do not gate

- **Few units (20):** the true-nuisance arms cover in 92.4% to 92.6%, A in 89.2% to 89.5%, B
  with the lasso in 86.0%, C with the lasso in 83.3%. The bias is small in all of them; the
  standard errors are short (SE over SD 0.62 to 0.84 for the candidates).
- **Feedback (a violation):** A and B with linear learners are biased by -0.008 to -0.009 on a
  spread of 0.011 and cover in 86%; C with the lasso is biased by -0.086 and covers in 10%.
- **Two-way clustered errors** in the two-way cell cover in 88% to 90% for the true-nuisance
  arms and for the candidates with linear learners: six periods are six clusters. Four replications at 80 units
  have no two-way error, because that variance estimate was not positive (B lasso 1, C
  boosting 2, T fd 1).

### What the challenge found about the study itself

Its report had eleven findings; each was re-run or re-read before it was used. Those not
already stated above:

- **The package changed between the pilot and the runs** in arm B's two-way inputs (the
  period means are taken over training units, and the treatment's is added). The pilot ran
  `5d7b79c`; the runs ran `fdae411`. On the pilot's 20 panels all 120 rows of B in the two-way
  cell differ (the largest change of an estimate is 0.039). It changes no verdict: B fails the
  interactive cell either way.
- **The protocol's sentence on the two-way cell has a second reading** (add the period effect
  to X, T and Y after generating the quadratic cell). Under it 48% of the demeaned confounder
  lies outside the cubic dictionary and the exact within estimate is 2.88. The harness's
  reading ([H1]) is the only one under which the cell is a two-way fixed-effects model.
- **The harness is silent in two places.** It ignores all warnings in the workers, and it
  leaves the two-way columns empty when the two-way variance is not positive (the four rows
  above). Neither touches a gating number.
- **The stored true-nuisance rows hold two tail events in opposite directions**: 970 of 1,000
  for `fd` in the quadratic cell at 160 units, and the 924 above. No mechanism was found.

The challenger's scripts and outputs are in `challenge/`, with the study folder read from the
environment variable `PANELDML_STUDY_DIR`.

### Changes to the report script

`report.py` was amended after run 1, on the challenge's finding 7. The harness and the draws
were not touched. A raise of another type than `ValueError` no longer counts in the absorbed
cell (all 300 are `ValueError`). The two-way coverage is taken over the replications that
have a two-way error, and the number without one is printed. The cells that do not gate are
printed apart. When the study is not valid, the candidates' rows are printed as information
and not as verdicts. No number of a gating cell changed.

### The decision is the owner's (protocol, section 8)

The protocol says that if no candidate passes, the result is reported and the owner chooses
between a restricted, documented scope and holding `PanelDML`. Two questions stand before
that choice, and both are the owner's:

1. **Whether the study counts.** By its letter it does not. The evidence that the miss is a
   tail event of a check that fails a correct study about one time in twelve is above.
2. **Whether the interactive cell is a gate or a violation.** The protocol made it a gate. No
   estimator of this model can pass it.

### The decision (2026-11-29)

The owner chose the **restricted, documented scope with `basis_within`**, and for the two
other treatments: they stay selectable, every fit with them warns
(`PanelNuisanceNotValidatedWarning`), and the package's forest and boosting are refused by
name under them. `PanelDML` is not held.

The owner did not answer the two questions above in words. The choice implies an answer to
each, and these two readings are the writer's:

1. The study is used as information and not as a verdict. Every document that cites its
   numbers says that it is not valid by its own rule.
2. The interactive cell is treated as a violation of the model, like the feedback cell. The
   documents name it as an assumption: no slope of the controls that differs from unit to
   unit.

What is supported is therefore what the study ran for arm A: `nuisance="basis_within"` with
`RidgeCV(alphas=np.logspace(-3, 3, 13))` or `LassoCV(cv=5, n_alphas=50, max_iter=10_000)`
given as objects, one control, six periods, 80 or 160 units. The names `"ridge"` and
`"lasso"` are fixed-penalty learners, which the study did not run.
