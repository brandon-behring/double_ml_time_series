# The PanelDML study (2026-11-28)

Status: **harness and pilot only. No full run is recorded here yet.** This file states what
the study is and how it is run. The results section is empty until both full runs exist.

The study answers the question of the frozen protocol
([`docs/plans/active/2026-11-27_paneldml_protocol.md`](../../plans/active/2026-11-27_paneldml_protocol.md),
SHA-256 `bd5bf7407ef92cac706569eff9fd1cdaf54411d36c3c9b7fb32b6f939ad00bd2`): which nuisance
treatment lets `PanelDML` recover a constant effect of 2 with intervals that cover. The
decision that follows is the owner's (design gate, section 6.5).

## Files

| File | What it is |
|---|---|
| `run.py` | The harness: the generator of the protocol's section 2, the arms of section 3, the seeds of section 5, the workers and the draws file |
| `report.py` | Tables and verdicts of section 4 from a draws file. It imports neither `dml_ts` nor `run.py` |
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
   of each fold, so that nothing of a held-out unit enters a fit.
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

## Results

None yet.
