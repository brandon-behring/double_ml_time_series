# Roadmap review of 2026-12-25: what is left, and what research could follow

Date: 2026-12-25, with `main` at `8393027`. The owner asked what is left on the roadmap and what
additional research could be done. This file answers both. It changes no plan: the
[status file](../../CURRENT_STATUS.md) stays the only status source, and the plans that it names stay in
force. Read for the review: the status file, the files of this folder, the 36 issues that were open,
both open pull requests, the three branches of the current round, the literature records and the backup
folder. Section 9 says what was not checked.

## 1. The answer in short

1. The repository is at step 2 of the seven steps to release 1.2.0. After that round come the last
   slices of the landing of November (128 files), and then about thirty methodology issues.
2. Three pieces of the round existed on one machine only when it stopped without a shutdown sequence
   on the morning of the review. No file of the work was lost. The three are now backed up on the mirror.
3. The roadmap table omitted twelve open issues, and two measured faults had no issue. The pull request
   that adds this file repairs both.
4. One change of order needs the owner's decision: four held audit scripts pass the learner name
   `"ridge"`, and step 4 of the round changes what that name means.
5. The research with the best return is small. An outside implementation of the panel estimators is
   installed and unused (#135). Completing the dynamics with lags bears on three open issues at once.

## 2. Where the project stands

| Stage of the roadmap | State |
|---|---|
| Parts I and II of the landing; method comparison (#127) | done |
| Follow-ups of the method comparison, seven steps to 1.2.0 | step 1 merged (#128); step 2 open (#130); steps 3 and 4 begun and not pushed; 5 to 7 not begun |
| Part III of the landing: held audits and tests, end-to-end review | not begun; no branch exists |
| Close of the landing | not begun |
| Methodology stage | waits for the close |
| Deferred | untouched |

Version 1.1.4. Before this review 36 issues were open: 3 P1, 21 P2, 6 P3, 6 without a priority. On `main`
the last runs of `Tests`, `Build Book` and `Deploy web` passed, and `Nightly Tests` passed on its
schedule on 2026-12-25.

## 3. What is left

### 3.1 Begun, and on one machine only

The machine stopped at 10:51:06 on 2026-12-25 and came back at 11:46. The journal of the earlier boot
ends without a shutdown sequence and holds no out-of-memory or thermal message. The last temperature
reading, eleven seconds earlier, was 60 °C at a load of 6.8. The cause is not established. The
[landing plan](2026-11-24_backlog_landing.md) records the same kind of stop on 2026-11-24, after which a
local commit was gone. This time `git fsck --connectivity-only` passes and the three branch tips read
back in full. The session that ran the round ended with the stop.

| Work | On GitHub | On the machine only | Backup on the mirror |
|---|---|---|---|
| #130, two-sided folds and the prewhitened interval (step 2) | 9 commits, head `f394f1c`, 8 checks pass, no review recorded | Commit `4d432a5`: one sentence of Chapter 5, its web copy and a test string. The third review round ran from 09:35 to 10:02 and four repair commits followed. Nothing records that the round is closed | `backup/two-sided-folds-4d432a5` |
| Fold study (#116, step 3), branch `feat/fold-study` | nothing | 3 commits, 2,937 lines: the driver `scripts/validate_fold_geometry.py`, its tests, the protocol's first amendment. The pilot has run. A second review of the driver was running at the stop, and no report of it is on disk | `backup/fold-study-4c78f0a` |
| Learners (#51, step 4), worktree `feat/learners` | nothing | Uncommitted since 2026-12-24 21:53: 8 changed files and a new `dml_ts/dml/_learners.py` (271 lines), based 7 commits behind the local tip of #130 | `backup/learners-snapshot-2026-12-25` (`e20d260`), also the local ref `refs/snapshots/learners-2026-12-25` |

The snapshot of the learners work was written from a copy of the index, so the worktree and its index
are as the stopped session left them.

### 3.2 The follow-up round ([plan of 2026-12-24](2026-12-24_follow_ups.md))

| Step | Left to do | Stops for the owner if |
|---:|---|---|
| 2 | Push `4d432a5` with its gate, a closing review, the merge (it publishes the web edition and the docs) | |
| 3 | Finish the second review of the driver, push, run the master seed in the environment of the freeze (26 core-hours forecast), report against the frozen predictions | the study speaks against the two-sided option |
| 4 | Rebase the uncommitted work on merged step 2; a row for rolling windows; one table of learner names; golden tests in two passes; the ten chapter listings that use the default or `"ridge"` | a re-measured number overturns a conclusion of the book |
| 5 | A protocol for the corrected slope of `PanelDML` (#126), frozen before the run; the run; adoption by the stated rule | the study fails its rule |
| 6 | A run-time notice for `basis_within` (#107) from step 5's runs, or a statement that no rule met the criterion | |
| 7 | Four version sites, `uv.lock`, changelog, full gate, tag, release page. Nothing goes to PyPI | |

### 3.3 The close of the landing ([plan of 2026-11-24](2026-11-24_backlog_landing.md), Addendum 9)

Measured for this review: 128 of the 818 files of the snapshot `refs/snapshots/backlog-2026-11-24` are
absent from `main`. The ref is local, so the count cannot be repeated from GitHub:

```bash
export LC_ALL=C
comm -23 <(git ls-tree -r --name-only refs/snapshots/backlog-2026-11-24 | sort) \
         <(git ls-tree -r --name-only main | sort) | wc -l
```

| Files | Where | What the plan says |
|---:|---|---|
| 89 | `docs/audits/2026-11-22_end_to_end_review/` | lands unchanged as a dated record, with a note |
| 12 | `docs/audits/2026-11-22_model_framework_validation_and_end_to_end_audit/` | lands byte-identical |
| 16 | `docs/audits/2026-11-19_time_series_dml/` | 14 are held for the redesign of `PanelDML` (they call it or report its November numbers), with a page to come in place of `09-panel-retail-insurance.md`; `gdp-survey.csv` stays held for its licence; `insurance-rolling.csv` is superseded |
| 6 | `test/integration/` (3), `test/validation/` (3) | the held tests |
| 3 | `docs/plans/active/` | the plan of the end-to-end review, and two plans of March and June whose absence the close has to classify |
| 2 | `docs/audits/2026-11-21_evaluation_methods/reproduction/` | the two receipts held for their licence |

- Not measured: held hunks inside files that exist on `main`. The patch folder of 2026-11-27 (179
  patches) predates #100, which landed a part of it.
- Then the close itself: every snapshot path classified as landed, superseded or held, and the
  owner's decisions on 54 remote branches, the backup folder (32 folders and a bundle), the copy on the
  second disk and the mirror's backup branches, which now number seven.
- **A consequence for the order.** Four of the five held scripts pass `model_y="ridge"` by name
  (`adversarial/empirical.py`, `adversarial/failures.py`, `method_checks.py`,
  `external/turnout/replay.py`). Step 4 changes that name to standardized controls with penalty 1. If
  the held files land first, step 4's two passes over the golden tests cover them. If they land later,
  their stored results have to be produced again, or the scripts have to name the old learner as an object.

### 3.4 Methodology, by subject

| Subject | Issues | What is open |
|---|---|---|
| Identification | #50 (P1), #52, #55 | Series-mode g-estimation returns direct effects (0 of 200 intervals cover the lag-1 and lag-2 blips under feedback); the chapters state no dynamic completeness; the estimand, its horizon and the scored population are unnamed |
| Intervals, one series | #54, #81, #56, #133 | The default interval under-covers on persistent scores (64.1% at AR 0.95, n = 500); the standard error is 17 times too small with one treated row; a rolling window's standard error is about 0.6 of the spread; no gate can detect these |
| Panel | #126, #107 (steps 5, 6), #110, #134 | Two penalties bias the slope; no run-time signal; the unit-clustered SE is about 0.86 of the sampling SD with unit and period effects; no interval for few clusters |
| Folds | #53 (closes with #130), #116 (step 3), #129 | A minimum training size for forward folds |
| Learners | #51 (P1, step 4) | The default forest is biased under persistent controls; estimates depend on units |
| Sensitivity | #44 | The class named for Rosenbaum bounds is a relabelled z-statistic |
| Data and applications | #62, #104, #63, #86, #61, #49 | Two FRED cases; FRED dating of weekly and quarterly values; post-treatment wealth among the 401(k) controls; a forecast that replays only on some CPUs; a generator that redraws its coefficients; which elasticity Chapter 4 measures |
| Numerics and silent failures | #90, #95, #41, #42, #58 | R² and slopes at extreme scales; remaining fail-loud items; small verified defects |
| Tests and CI | #66, #108, #70, #71, #132, #21 | `make test` needs the network; chapter checkers run in no workflow; scikit-learn 1.10 breaks an unlocked install |

### 3.5 Manuscript and web edition

- #49 (Chapter 4's elasticity) and #103 (the web edition numbers theorems with one shared counter; the
  repair belongs in the scaffold first).
- The items of #58 in Chapters 5, 6 and 7. The comments of `main.tex` still carry the phase labels of 2025.
- 29 of the 95 chapter listings run in no test, each for a reason that
  `test/docs/test_chapter_listings.py` names.

### 3.6 Dependencies

- **temporalcv.** 2.5.0 is locked and is the latest release. The cosine interval that #54 waits for
  (`temporalcv.hac.ewc_se`, with fixed-b critical values) is under "Unreleased" in temporalcv's changelog.
  2.5.0 already warns at each call that 3.0 will break. #124 plans a test run with those warnings as
  errors and then a wider pin; it names seven imports of this repository.
- **scikit-learn 1.10** rejects an argument that the package passes (#132). The lock holds 1.6.1.

### 3.7 Deferred

EconML heterogeneity examples as tested features; opt-in blocking diagnostics built on temporalcv;
effects that vary with the controls over time; book content from a new baseline; a first PyPI release.
[`DEFERRED_IDEAS.md`](DEFERRED_IDEAS.md) was begun on 2025-11-13 and last changed on 2026-03-01, and two
of its lines name paths of the retired `src/` tree.

## 4. What the review found that no record listed

1. **Twelve open issues were missing from the roadmap table:** #62, #90, #95, #104, #108, #110, #114,
   #115, #117, #124, #129, #132. Seven of them were named nowhere in the status file: #108, #114, #115,
   #117, #124, #129, #132. The table now names all twelve.
2. **Two measured faults stood in the status file's list of limits and had no issue.** The break test
   between two rolling windows rejects in 21.5% and 22.0% of 200 draws where 5% is nominal
   (`chapters/chapter_08.tex:1147-1156`); it is now #133. `PanelDML` offers no interval for few
   clusters: Chapter 6's 40 units cover in 89 and 88 of 100 draws, and `t(39)` would make that 91 and 90;
   it is now #134.
3. **Three pieces of work were on one disk only**, and the stop of 2026-12-25 was the second without a
   shutdown sequence that the records hold.
4. **An outside implementation of the panel estimators is installed and unused.** DoubleML 0.11.3, in
   the lock under the extra `full`, has `DoubleMLPLPR` with the approaches `cre_general`, `cre_normal`,
   `fd_exact` and `wg_approx`, after Clarke and Polselli. No file of the repository named it. The
   cross-check is now #135.
5. **The literature is not searchable on the owner's machine.** Its index of papers held none of four
   works of the December corpus that were looked up (Ciganovic et al., Clarke and Polselli, Ballinari
   and Wehrli, Lazarus et al.), and none of four works of the acquisition list looked up by title. The
   two full-text caches (937 MB) are in the backup folder only.
6. **Four teaching examples that the audit of November ranked first are in no chapter:** the bike-share
   series with a planted effect, the iFlex randomized reference, HeartSteps, and California's
   Proposition 99 ([audit of 2026-11-19](../../audits/2026-11-19_time_series_dml/README.md), "Research
   priorities").
7. **The P1 label of #62 was out of date.** #99 repaired its headline, and two smaller cases remain. It
   is P2 now.

## 5. Research that could be done

Each entry gives the question, the evidence for it in the repository, and its size (S: a day or two of
one session; M: a study with a frozen protocol; L: several studies). Works marked † are named from
memory and must be checked at Crossref before anything cites them: the
[audit of 3 December](../../audits/2026-12-03_literature_audit/acquisition-list.md) found memory wrong
on three of the 33 DOIs first tried.

### A. Outside checks

- **A1. `PanelDML` beside `DoubleMLPLPR` on the same folds (#135). S.** `double_ml_interactive` already
  equals DoubleML's interactive model to 1e-9 on shared folds (`test/dml/test_interactive.py:41-53`).
  `"first_difference"` learns on `(X_it, X_i,t-1)`, as `fd_exact` does, and `"cre"` gives the learner
  `(X_it, mean_i X)` and takes within-unit residuals, as `cre_general` does. Both were read from the two
  sources and not run. The test gives the two treatments that warn "not validated" on every fit an
  independent implementation, or shows where they differ. It does not wait for step 5, which changes
  `basis_within` only.
- **A2. Clarke and Polselli's simulation table (#115). S to M.** 100 replications, 4,000 units, 10
  periods, five folds; their bias is 0.009 and 0.005. A1's fits can be a third column. temporalcv plans
  a replication suite of the same kind (temporalcv#193).
- **A3. A design with known randomization and carryover. M; a gate of the kind #56 asks for.** Does the
  slope with lagged-treatment controls recover the design-based contrast of a switchback experiment?
  Theme 7 of the [literature review](../../literature_review_2026_12/README.md) asks it and finds no
  cached paper that answers it.
- **A4. Reverse cross-fitting on the Italian series. S, after step 3.** The repository's forward fits
  give -0.018% and -0.103% where the authors' scheme gives -0.144%
  (`docs/audits/2026-11-19_time_series_dml/11-external-replication-benchmarks.md:13-15`). The forward
  intervals contain the authors' estimate, and the forward fits score 39 and 36 origins where the
  authors score 54. The fold study has a reverse arm, so its constructor can separate the scheme from
  the scored origins.

### B. Intervals that cover

- **B1. Few treated rows (#81). M.** Two parts. A diagnostic: the effective number of scored rows that
  carry the treatment residual's variation, `(Σv²)² / Σv⁴`, measured on the five designs of #81 as a
  candidate for a run-time notice in the manner of #107. It may have to be computed on residuals
  centred over the scored rows; the comment on #81 says why. And an interval that does not rest on a
  kernel estimate. To read first: Conley and Taber, Imbens and Kolesár (both in the acquisition list),
  Ferman and Pinto†, Andrews' end-of-sample tests†, conformal inference for counterfactuals†.
- **B2. Few clusters, and scores correlated across folds (#134, #110, #114). M to L.** In Chapter 6's
  design the mean standard error is 0.88 of the spread, and `t(39)` widens an interval by 3%, so the
  shortfall is mostly in the variance. Candidates: a bias-reduced cluster variance with adjusted degrees
  of freedom, a wild cluster bootstrap of the score, more folds (the exact fraction of #110 rises from
  0.877 at 3 folds to 0.952 at 24), and the folds and variance of Wu, Sun and Xiao, which are cached and
  unread. The audit found no source that gives a variance for the layout of #110, so a result there may
  be new.
- **B3. The rolling windows' standard errors (#133). M.** Which variance makes a contrast of two
  windows valid, when forward folds leave the first block of each window unscored? The answer decides
  whether Exercise 8.2's test can be repaired or must be withdrawn.
- **B4. The default interval of one series (#54).** No new study: the fold study measures seven
  intervals on seventeen fold arms. What stays open after it is the choice of a default, and the cosine
  interval needs temporalcv's next release.

### C. Estimands beyond the scalar slope

- **C1. Complete the dynamics, and the simple interval covers. M.** One change bears on #52, #54 and
  #55. #52 measured it: with lags of outcome, treatment and controls added, the bias under a treatment
  that responds to the last outcome falls from +0.451 to -0.002, and the interval without a kernel
  covers in 94.5%. The source to read is Montiel Olea and Plagborg-Møller (2021), cached, of which only
  the abstract's opening was read. Then `horizon=h` as an argument (#55), measured against
  `compare_impulse_responses` (`dml_ts/validation/method_comparison.py:792`).
- **C2. The series g-estimator as published (#50, P1). M to L.** It is already the first item of the
  methodology stage. A prototype of the recursion exists for one linear design, and the truth by
  intervention exists. The fault does not depend on the unit root of the feedback design.
- **C3. What the slope means when the effect changes over time. M.** Every series design of the
  [method comparison](../../audits/2026-12-23_method_comparison/README.md) is stationary. It goes with B3.
- **C4. An instrument for one series. L, later.** Yu et al. (2026); the Fulton fish series has no
  stormy day in the last of five blocks.

### D. Learners, tuning and sensitivity

- **D1. The score of step 5, before its protocol is frozen. S.** The corrected slope is the θ at which
  the held-out residual of the outcome model for `Y - θT` is uncorrelated with the treatment residual.
  That reads as the "IV-type" score of Chernozhukov et al. (2018) with the outcome model fitted again at
  each θ. DoubleML 0.11.3 offers `score='IV-type'` for panels, from a first estimate in one step, which
  may be the "usual one-step shortcut" that the trial of 24 December rejected. The reading is on #126
  and was not derived. The wider question, tuning by prediction loss or by the causal score, divides the
  literature (Ciganovic et al. against Ballinari and Wehrli; Bach et al. is cached and its conclusions
  unread).
- **D2. Sensitivity on the DML score in place of Rosenbaum bounds (#44). M; it reopens a decision.** In
  June the owner decided to reimplement Rosenbaum bounds, and a comment of 2026-11-22 on #44 asks
  whether that fits the estimand. Chapter 2 teaches the omitted-variable view, and Chapter 4 says that
  Rosenbaum's model concerns matched sets with a binary treatment. DoubleML 0.11.3 has
  `sensitivity_analysis` for its partially linear and panel models, which could serve as an outside
  check. The literature review lists sensitivity analysis under serial dependence among its gaps.

### E. Literature groundwork

- **E1. Read the 35 works of the acquisition list (#114).** None is read.
- **E2. Both caches into the owner's index of papers, and one registry (#117).** Passage search over
  about 300 works would serve every study above.
- **E3. Deeper reading of what is cached.** Evidence cards cover about 65 of 177 works, mostly at the
  level of abstracts and labels. First: Wu, Sun and Xiao (B2), Bach et al. (D1), Montiel Olea and
  Plagborg-Møller (C1).
- **E4. A sweep for work after 2 December.** Seven searches on 2026-12-25 found no work first posted
  since then that the records lack, and three older leads that they lack (arXiv 2604.03544, 2505.12422,
  2602.14455), none read. The searches were not a listing by date.

### F. The book

- **F1. The four teaching examples named in section 4. L, after 1.2.0.** This is the "book content
  expansion from a new baseline" of the row "Deferred".

### G. Questions of the literature review that no entry above takes up

Whether the HAC bandwidth should shrink with the buffer; which scikit-learn learners meet the stability
conditions of the theory for dependent data; misspecified later-period nuisances in recursive
estimation; automatic (Riesz) scores against hand-derived ones for three or more periods; feedback bias
in dynamic panels; whether folds should be cut by unit, by time or by both
([executive synthesis](../../literature_review_2026_12/00_executive_synthesis.md)).

## 6. Recommended order

1. Step 2: push `4d432a5` with its gate, the closing review, the merge.
2. Land the held audits and tests before step 4, for the reason given under the close of the landing.
3. Steps 3 to 7. Beside them A1 (#135) and D1: both are small, and both bear on step 5.
4. The close.
5. The methodology stage with #50 first, C1 beside it, and B1 and B2 after them.

Heavy runs keep the limits of the round (16 processes, 16 GiB). Committed work should leave the machine
within the hour, to the mirror when the public branch waits for a gate.

## 7. Decisions that are the owner's

- **The order above**, where it departs from the records: the held audits before step 4.
- **Which research is taken up.** Section 5 ranks candidates; it starts none.
- **#44.** Whether the decision of June stands (D2).
- **The priority of #62**, which this review moved from P1 to P2.
- **The mirror's three new backup branches**, which join the list that the close decides on.

## 8. What was done with this review

- **Backups.** The three pieces of section 3.1 were pushed to the mirror as `backup/*` branches. No
  worktree file changed, and #130 is as GitHub had it.
- **Issues.** #133 (rolling windows), #134 (few clusters), #135 (cross-check against DoubleML).
- **Comments.** #126 (the reading of the score), #81 (the diagnostic and the reading list), #44 (two
  facts for the decision), #62 (the label).
- **The roadmap table** of the status file names the twelve issues and has a row "Research".

## 9. Not checked

- Numbers quoted from issues and audit reports were read there, not run again.
- The count of 128 is of whole files. Held hunks inside files that exist on `main` were not derived again.
- The three review rounds of #130 and the second review of the fold study were not read.
- None of the 35 works of the acquisition list, and no cached paper, was read for this review. The
  owner's index of papers was asked about ten works, not about the whole corpus.
- A1 and D1 rest on docstrings, on DoubleML's source and on one paragraph of the plan of 2026-12-24.
  Neither was derived or run.
- The chapters' prose was searched for terms, not read.
- The cause of the stop of 2026-12-25.
