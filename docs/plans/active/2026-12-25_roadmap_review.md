# Roadmap review of 2026-12-25: what is left, and what research could follow

Date: 2026-12-25, with `main` at `8393027`. The owner asked what is left on the roadmap and what
additional research could be done. This file answers both. Sections 1 to 9 change no plan: the
[status file](../../CURRENT_STATUS.md) stays the only status source, and the plans that it names stay in
force. Section 10, added on the same day, records decisions that amend two of them. Read for the
review: the status file, the files of this folder, the 36 issues that were open, both open pull requests,
the three branches of the current round, the literature records and the backup folder. Section 9 says
what was not checked.

The owner's decisions of the same day are in section 10, which holds where it differs from what is
above it.

## 1. The answer in short

1. The repository is at step 2 of the seven steps to release 1.2.0. Also left are the last slices of
   the landing of November (128 files), its close, and about thirty methodology issues, which wait for
   the close.
2. Three pieces of the round existed on one machine only when it stopped without a shutdown sequence
   on the morning of the review. No file of the work was lost. The three are now backed up on the mirror.
3. The roadmap table omitted twelve open issues, and two measured faults had no issue. The table is
   repaired by the pull request that adds this file, and the faults are now #133 and #134.
4. One consequence of step 4 is in no plan: 13 of the unlanded Python files pass the learner name
   `"ridge"` to the package, and step 4 changes what that name means. The records differ on whether
   release 1.2.0 waits for the rest of the landing. This review recommends finishing the round first,
   and the choice is the owner's.
5. The research with the best return is small. An outside implementation of the panel estimators is
   installed and unused (#135). Completing the dynamics with lags bears on three open issues at once.

## 2. Where the project stands

| Stage of the roadmap | State |
|---|---|
| Parts I and II of the landing; method comparison (#127) | done |
| Follow-ups of the method comparison, seven steps to 1.2.0 | step 1 merged (#128); step 2 open (#130); steps 3 and 4 begun and not pushed; 5 to 7 not begun |
| Part III of the landing | begun in #100 and continued in #109; its remaining slices, the held audits and tests and the end-to-end review, have no branch |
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
| #130, two-sided folds and the prewhitened interval (step 2) | 9 commits, head `f394f1c`, 8 checks pass, no review recorded | Commit `4d432a5`: one sentence of Chapter 5, its web copy and a test string. The folder of the third review round holds scripts and outputs written from 09:35 to 10:02. Two repair commits were made inside that span (09:58, 09:59) and two after it (10:14); the later of these is the one not pushed. Nothing records that the round is closed | `backup/two-sided-folds-4d432a5` |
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
- **A consequence of step 4 that no plan names.** Step 4 changes the name `"ridge"` to standardized
  controls with penalty 1. 14 of the 38 unlanded Python files contain that name, and 13 of them pass it
  to one of the package's estimators:
  - four of the five scripts of the folder of 2026-11-19 (`adversarial/empirical.py`,
    `adversarial/failures.py`, `method_checks.py`, `external/turnout/replay.py`);
  - seven files of the end-to-end review, one of them (`second_audit_checks/earlier_audits.py`) through
    a tuple of learner names; an eighth, `second_audit_checks/area0.py`, has the name only as a search
    pattern;
  - `reproduce_audit_probes.py` of the second audit;
  - the held test `test/validation/test_end_to_end_review.py`, in a program that it runs.
- **What follows from it.**
  - Such a call, where `main` accepts it, gives other numbers after step 4 wherever the scale of the
    controls matters. Whether a held test would detect that was not established. The one pinned number that was read,
    `historical_native_ridge_39_rows` in `test/integration/test_adversarial_empirical.py`, comes from
    scikit-learn's `Ridge(alpha=1)` built in the script itself, which step 4 does not touch, and two of
    that file's three tests are skipped unless `DML_TS_EXTERNAL_REPLAY=1`.
  - The four scripts of the folder of 2026-11-19 have to be rewritten when they land, in any order:
    they call `PanelDML` with `fold_design` and without `nuisance`, which `main` refuses. Two of them
    pass `fixed_effects="time"`, which `main` offers only with `basis_within`, the treatment whose slope
    step 5 may change. None of the 12 calls of `PanelDML` in the unlanded Python files passes `nuisance`.
    Besides the four scripts they are in three files of the end-to-end review (`area1.py`, `area2.py`
    and `area3_tasks.py` under `second_audit_checks/`), in `reproduce_audit_probes.py` of the second
    audit, and in the held test's program.
  - The plan of 2026-12-24 has the remedy for one archived study: it "names the old learner, and its
    draws stay byte-identical". The rewritten scripts can do the same. Step 4's first pass over the
    golden tests is what shows that the old learners as objects reproduce the names.
  - The end-to-end review and the second audit land unchanged by the decisions of 2026-11-30, so their
    scripts cannot be edited. For the end-to-end review, the note that lands with it has to say what
    the name meant when it ran, and its test keeps only the checks that hold on `main`. For the second
    audit, the audit index has that role.
  - Neither order avoids this work. Section 6 says which order this review recommends, and why.
  - Not checked: which scripts of the two record folders a test runs.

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

- #49 (Chapter 4's elasticity) and #103 (the web edition numbers theorems with one shared counter).
  For #103 the scaffold has the repair: 4.31.0 with `numberStyle: 'per-kind'` validated and built in a
  scratch copy. What is left is this book's migration from `~4.26.2`. What else changed between the two
  versions was not read (`web/UPSTREAM_ISSUES.md`, the consumer note).
- The items of #58 in Chapters 5, 6 and 7. The comments of `main.tex` still carry the phase labels of 2025.
- 29 of the 95 chapter listings run in no test, each for a reason that
  `test/docs/test_chapter_listings.py` names.

### 3.6 Dependencies

- **temporalcv.** 2.5.0 is locked and is the latest release. The cosine interval that #54 waits for
  (`temporalcv.hac.ewc_se`, with fixed-b critical values) is under "Unreleased" in temporalcv's changelog.
  2.5.0 already warns of removals in 3.0 that the package's calls do not reach: the two
  `FutureWarning`s in its code are for `compute_hac_variance` and for `PurgedKFold` with `shuffle=True`.
  For the names and call shapes used here the warnings start with 2.6.0, which is not released (#124,
  comment of 2026-12-22). #124 plans a test run against 2.6.0 with those warnings as errors, and then a
  wider pin. The comment lists the 12 names that this repository imports and what becomes of each.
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
   between two rolling windows rejects in 22.0% of 200 draws without a break, where 5% is nominal, and
   in 21.5% of the same draws with the break (`chapters/chapter_08.tex:1147-1156`); it is now #133. `PanelDML` offers no interval for few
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

Each entry gives the question and the evidence for it in the repository. Most give a size (S: a day or
two of one session; M: a study with a frozen protocol; L: several studies). Works marked † are named from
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
  Theme 7 of the literature review asks it and says that no cached paper answers it for the partially
  linear slope ([its open questions](../../literature_review_2026_12/themes/07_bridges_experiments_did_drl.md)).
- **A4. Reverse cross-fitting on the Italian series. M, with a protocol of its own.** The repository's
  forward fits give -0.018% and -0.103% where the authors' scheme gives -0.144%
  (`docs/audits/2026-11-19_time_series_dml/11-external-replication-benchmarks.md:13-15`). The forward
  intervals contain the authors' estimate and zero, and the forward fits score 39 and 36 origins where
  the authors score 54. The audit says that the comparison changes training information, nuisance
  fitting and scored dates together. The fold study does not answer the question: its protocol leaves
  the re-estimation out, because "it would be a new empirical claim", and its reverse arm is the reverse
  fold layout and not the authors' estimator. A study of its own could reuse that arm's fold constructor.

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
  unread. No passage read for the audit gives a variance for the layout of #110, and the audit did not
  search for one specifically (#114). Whether the literature has one is open.
- **B3. The rolling windows' standard errors (#133). M.** Which variance makes a contrast of two
  windows valid, when forward folds leave the first block of each window unscored? The answer decides
  whether Exercise 8.2's test can be repaired or must be withdrawn.
- **B4. The default interval of one series (#54).** (Corrected in section 10.1: a study is needed.) No
  new study: the fold study measures seven intervals on seventeen fold arms. What stays open after it is
  the choice of a default, and the cosine interval needs temporalcv's next release.

### C. Estimands beyond the scalar slope

- **C1. Complete the dynamics with lags. M.** One change bears on #52, #54 and #55. #52 measured it in
  five designs. With lags of outcome, treatment and controls added, the bias under a treatment that
  responds to the last outcome falls from +0.451 to -0.002, and the interval without a kernel covers
  in 94.5%. It is not a general repair. With both residuals persistent the same interval covers in
  92.6%. A latent persistent confounder keeps a bias of +0.284 and a coverage of 0% with four lags. The
  lags can also raise the spread, by 66% in one design. The source to read is Montiel Olea and
  Plagborg-Møller (2021), cached, of which only the abstract's opening was read. Then `horizon=h` as an
  argument (#55), measured against `compare_impulse_responses`
  (`dml_ts/validation/method_comparison.py:792`).
- **C2. The series g-estimator as published (#50, P1). M to L.** (Since then the owner has put it before
  release 1.2.0: section 10.) It is already the first item of the methodology stage. A prototype of the
  recursion exists for one linear design, and the truth by intervention exists. The fault does not depend
  on the unit root of the feedback design.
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
  `sensitivity_analysis` for its partially linear model `DoubleMLPLR`, which could serve as an outside
  check on independent rows. Its panel class `DoubleMLPLPR` inherits the method and does not implement
  it: a call raises `NotImplementedError`. The literature review lists sensitivity analysis under serial
  dependence among its gaps.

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

- **F1. The four teaching examples named in section 4. L, after 1.2.0.** (Since then the owner has
  placed new examples in the research after the close: section 10.) This was the "book content
  expansion from a new baseline" of the row "Deferred".

### G. Questions of the literature review that no entry above takes up

Whether the HAC bandwidth should shrink with the buffer; which scikit-learn learners meet the stability
conditions of the theory for dependent data; misspecified later-period nuisances in recursive
estimation; automatic (Riesz) scores against hand-derived ones for three or more periods; feedback bias
in dynamic panels; whether folds should be cut by unit, by time or by both. They are among the open
questions of themes 2, 3, 5 and 6 ([`themes/`](../../literature_review_2026_12/themes/)).

## 6. Recommended order

Section 10.2 replaces this order.

The records differ on where release 1.2.0 stands relative to the rest of Part III.

- The landing plan says in its table of decisions that "1.2.0 is decided after Part III", and gives the
  reason: "The breaking PanelDML change is in Part III". Its Addendum 9 moved that decision to the close.
- The owner's decisions of 2026-12-24 put release 1.2.0 inside the round, as its last step. That plan
  does not name Part III, so it does not say that it replaces the earlier rule.
- The roadmap table lists Part III above the follow-ups.

This review recommends finishing the round first, release included, for three reasons. The round is
under way: step 2 is open, and steps 3 and 4 are begun. The four held scripts have to be rewritten for
the redesigned `PanelDML` in any case; after steps 4 and 5 they are written once, against the learner
names and the slope that the round leaves. And the reason that the landing plan gave for waiting is
met: the breaking change of `PanelDML` is on `main` since #100. The recommendation goes against the
letter of the landing plan, so the choice is the owner's. An order that keeps the earlier rule is
steps 2 to 6, then the rest of Part III, and step 7 at the close.

1. Step 2: push `4d432a5` with its gate, the closing review, the merge.
2. Steps 3 to 7. D1 is small and bears on step 5, so it comes before that step's protocol is frozen.
   A1 (#135) is small and waits for nothing.
3. The rest of Part III, with the rule for the learner name that section 7 puts to the owner.
4. The close.
5. The methodology stage with #50 first, C1 beside it, and B1 and B2 after them.

Heavy runs keep the limits of the round (16 processes, 16 GiB). Committed work should leave the machine
within the hour, to the mirror when the public branch waits for a gate.

## 7. Decisions that are the owner's

Section 10 holds the answers, and section 10.4 what is still open.

- **The order of the round and the rest of Part III, and with it the place of release 1.2.0.** The
  landing plan decides 1.2.0 after Part III, and the plan of 2026-12-24 puts it inside the round.
  Section 6 recommends the round first and names the order that keeps the earlier rule.
- **How the held files name their learner** once step 4 has changed `"ridge"`: the old learner as an
  object in the scripts that are rewritten, and a statement of what the name meant for the two folders
  that land unchanged. This is a proposal of this review. No plan has it yet.
- **Which research is taken up.** Section 5 lists candidates by subject and starts none. Section 6
  places six of them in the order of the work.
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
- **Review.** A reviewer that did not write this file checked it against GitHub, git and the tree in
  rounds: 14 faults in the first version, of about 110 statements checked by its own estimate, then
  five in the first repairs, one in the second and one in the fourth. All are repaired above. The
  first version recommended landing the held audits before step 4, and its ground did not hold: it
  counted the scripts of one folder, and it relied on golden tests that do not run them. One fault was
  also in the comment on #44, which is corrected, as is one argument value in #135.

## 9. Not checked

- Numbers quoted from issues and audit reports were read there, not run again.
- The count of 128 is of whole files. Held hunks inside files that exist on `main` were not derived again.
- The three review rounds of #130 and the second review of the fold study were not read.
- None of the 35 works of the acquisition list, and no cached paper, was read for this review. The
  owner's index of papers was asked about ten works, not about the whole corpus.
- A1 and D1 rest on docstrings, on DoubleML's source and on one paragraph of the plan of 2026-12-24.
  Neither was derived or run. What D2 says of DoubleML was run once, on one simulated panel:
  `sensitivity_analysis` ran on `DoubleMLPLR` and raised `NotImplementedError` on `DoubleMLPLPR`.
- Which scripts of the end-to-end review and of the second audit a test runs, and whether any held
  test would fail when step 4 changes the name.
- The times given for the review rounds are the file times of the backup folder.
- The chapters' prose was searched for terms, not read.
- The cause of the stop of 2026-12-25.

## 10. Addendum of 2026-12-25: the owner's goals and decisions

After this review was merged (#136) the owner answered eight questions about the goals, each by choosing
among written options. Where this section differs from sections 1 to 8, this section holds.

| Question | Answer |
|---|---|
| What the project should mainly do in the next months | be a finished book: work toward 1.2.0, then repair faults, and add little that is new |
| Its reader | working data scientists, who know regression and Python and little econometrics |
| When it is done | 1.2.0 is out, the 128 files of November have landed or are dropped, and old branches and backups are cleaned up; the other methodology issues stay open |
| Known faults in 1.2.0 | #50, #54 and #81 are repaired first, and the release waits for them |
| The 128 files | after the release the two dated reviews (101 files) land unchanged; the 14 files written for the old panel estimator and their tests stay on the private mirror, with a public note that says why |
| Research | all four directions: intervals, effects over several periods, checks against other software, examples with real data |
| When the research happens | the comparison with DoubleML (#135) runs beside the release; once the project is done, intervals come first, then effects over several periods and new examples |
| How much review | code, printed numbers and claims about methods: until nothing is open; plans and records: one round and one check of the repairs |

These answers settle the first question of section 7: release 1.2.0 comes before the rest of Part III.

### 10.1 What the records say about the three repairs

The owner decided that the three faults are repaired, not how.

- **#50 has a repair that was tried.** A recursion that residualizes each treatment on the state at its
  own date covered the three blips in 92.0% to 95.5% of 200 replications, on one linear design. The
  issue recommends building it as `mode="series"` and keeping today's behaviour under another name. No
  chapter uses that mode; one example script does, and the user guide describes it.
- **#54 has a partial one, and it is more than a new variance estimate.** At AR 0.95 with 500 rows the
  best interval in the issue's table covers 85.0%, where today's covers 64.1%. The issue says that a
  better interval "helps and does not rescue" there, and that completing the lags "was the only tested
  remedy". The archive of the mathematical review shows what lags achieve, for the package's default
  interval at AR 0.95
  (`docs/audits/2026-11-22_mathematical_review/summary.csv`, study `refute_f3`, ridge, 1,000 replications):

  | Controls | Rows | Forward folds, as today | Forward folds, second half scored | Two-sided folds |
  |---|---:|---:|---:|---:|
  | the current controls only (`n_lags=0`) | 120 | 57.2% | 50.8% | 53.1% |
  | the same | 500 | 62.7% | 60.1% | 60.6% |
  | the current controls, and one lag of the outcome, the treatment and the controls | 120 | 80.6% | 88.7% | 89.8% |
  | the same | 500 | 89.7% | 95.4% | 94.7% |
  | the same, with controls as persistent as the errors | 120 | 68.8% | 85.4% | 83.8% |
  | the same, with controls as persistent as the errors | 500 | 82.7% | 93.7% | 92.7% |

  - Most of the gain comes from the lags. The rest comes from folds that do not predict from a few first
    rows: two-sided folds, or forward folds with a larger first training block (#129). The middle column
    is such a case, since each of its folds trains on at least half of the rows. Two-sided folds have the
    smaller spread: with the lags and 500 rows the SD is 0.044 against 0.061.
  - The learner matters more than the folds. With the package's boosting, the same lags and 200 rows, the
    interval covers 52.3% with forward and 35.7% with two-sided folds, where ridge covers 79.6% and 92.1%
    (studies `refute_f3_trees`, 384 replications, and `refute_f3`). The design is linear, which suits ridge.
  - The errors of these designs are AR(1), so one lag is exactly what they need. At this persistence
    nothing was tested where the number of lags is unknown, nor the package's default controls, which
    add a lag of the treatment only. Lags did not remove a persistent hidden confounder (#52).
  - So the repair takes in parts of #52 and #129, and it needs a study of its own. Entry B4 above said that
    no new study is needed. That is true of the choice among variance estimates only: the protocol of the
    fold study leaves the designs with added lags out.
- **#81 has none.** With one treated row the reported standard error is 17 times smaller than the spread
  of the estimates. The issue names three responses, a refusal, a warning and another variance estimate,
  and tests none of them.

### 10.2 The order that follows

The owner fixed three things: the release waits for the three repairs, the files of November land after
it, and #135 runs beside it. The rest of this order is a proposal of this review.

**Two corrections to section 3.1.** It was written without the transcripts of the stopped session. They
hold both reports that it calls missing.

- The last review of #130 ended at 10:03 on 2026-12-25. It left one sentence to correct, in the text of the
  pull request, and that was done by 10:14. Step 2 still needs the push of `4d432a5`, a look at what
  changed since the commit that was reviewed (`75474ab`), and the merge.
- The second review of the fold study's driver ended at 10:42, before the stop. It found that the driver
  computes, compares and judges as the protocol's amendment says. Two points have to be settled before the
  study runs: which rules a failed control stops, and errors in the text of the amendment.

1. Step 2 (#130): push `4d432a5` with its gate, the closing review, the merge.
2. Step 3, the fold study (#116). Its frozen protocol uses today's `"ridge"`, so it runs before step 4.
3. The code of step 4 (#51), on its branch. Its listings wait for item 5.
4. A study for #54 with the learner of step 4, under a protocol frozen before it. It compares the
   controls (#52), the folds (two-sided, or a larger first training block, #129) and the intervals. The
   protocol needs the owner's answer to two points of section 10.4 first: what counts as the repair of
   #54, and whether two-sided folds may become the default. **On 2026-12-27 the owner chose another
   order for this item:** first an exploratory measurement of the candidates, with forward and two-sided
   folds as the two layouts, then the owner's answer, and a study under a frozen protocol where a default
   is to change (section 7 of the [follow-ups plan](2026-12-24_follow_ups.md)).
5. The change for #54 and the listings of the book, in one pull request with step 4. That is an exception
   to the plan's rule of one pull request a step. Tests hold the listings to their printed output, so a
   page with the numbers of both changes fails on a branch that has only one of them.
6. The series g-estimator (#50) and the response to few treated rows (#81), in either order. They come
   after step 4 because it changes the same two files (`dynamic_g_estimation.py`, `temporal_plr_dml.py`).
7. Steps 5 and 6: the slope of `PanelDML` (#126) and its notice (#107). The reading of the score (D1)
   comes before the protocol of step 5 is frozen.
8. Step 7, release 1.2.0.
9. The files that land, the note on the archive, and the close.

### 10.3 What lands and what is archived

**A correction.** The question put to the owner said that all 14 held files were written for the old
panel estimator, that is, the `PanelDML` of the November working copy, which never landed because #100
brought another design. Four were not. Three of these stand on their own: `classical/replay.py`,
`classical/results.json` and `questions/minimum-wage.md`. This review proposes to land the three, with the
two tests that need only the first of them. That departs from the answer, so it stands in section 10.4 as
well. The fourth, `external/turnout/household_counts.csv`, is a table of counts that only the archived
turnout script and its test read, so it stays with them.

| Files | Which | What happens |
|---:|---|---|
| 103 | the two dated reviews (101), the plan and the test of the end-to-end review | land after the release; the test keeps the checks that hold on `main` |
| 14 | the other 11 held files of the folder of 2026-11-19, and the three tests that load them | archived, not rewritten |
| 5 | the three files named above, `test_classical_benchmarks.py`, `test_matched_temporal_experiments.py` | proposed: land unchanged, with the 103 |
| 2 | the plans of March and June | classified at the close |
| 4 | `gdp-survey.csv` and the two receipts, held for their licence; `insurance-rolling.csv`, superseded | do not land |

- **Why the five can land.** Checked on a copy of `main` at `295beef`:
  - The two test files pass (3 and 9 tests).
  - `classical/replay.py`, run as it documents itself, gives 517 of the 524 stored numbers bit for bit
    and the other seven to rounding. The landing plan had expected to produce the file again; that is not
    needed. The script uses helpers of `dml_ts/dml/_panel.py` that came with #93 and #100, after the list
    of held files was made. `external/run.py` on `main` already names the script.
  - The report on the minimum wage does not use the panel estimator. Its script is on `main` since #93,
    and its output, produced again, agrees with the report's tables.
- **The archive** is the mirror branch `backup/backlog-2026-11-24-snapshot` (`024708c`). The mirror is
  private. The branch stays; the landing plan had it deleted at the final check.
- **What the pull request with the note has to do:**
  - Put the note in the README of two folders. 16 pages on `main` link to one of the 11 archived files,
    eight in the folder of 2026-11-19 and eight in the folder of 2026-11-21.
  - Mark what still calls an archived script: the study `turnout` in `external/run.py`, on which the
    runner fails today; the commands in `02-code-and-methodology.md`, `08-bias-test-correction.md` and
    `11-external-replication-benchmarks.md`; and three jobs of `reproduction/standalone.py` in the folder
    of 2026-11-21. The entry `turnout` is marked and not removed, because a test counts the 40 studies of
    the runner.
  - Say that one test of the minimum-wage case is archived too. It expects a standard error of zero,
    which `main` refuses. The last paragraph of the report on the minimum wage still lists what it checked.
  - Give one test a file of its own: that `external/benchmark_io.py` refuses changed bytes. It is part of
    the archived turnout test, no test on `main` covers this, and 33 scripts import that helper.
- **The pull request that lands the two reviews** says what `"ridge"` meant when they ran, in the two
  places that section 3.3 names, because scripts of both pass it by name. No archived script is rewritten,
  so nothing else is left of the question on learner names in section 7.

### 10.4 Still open for the owner

On 2026-12-27 the owner answered two of these points. Section 7 of the
[follow-ups plan](2026-12-24_follow_ups.md) has all answers of that day.

- **How #50 is repaired.** The issue names three ways: build the recursion, only describe the mode as
  what it is, or remove the mode. Proposed: the first. **Answered on 2026-12-27: the first,** before the
  release and after the repair of #54, with tests and a study under a rule fixed in advance. Before
  the recursion is built, today's computation gets a name that says what it is.
- **What counts as the repair of #54 for a reader who keeps the defaults.** The gain in the table needs
  lags that the default does not add. Either lags and better folds become the default; or only the
  interval changes; or the fit gives a notice when the scores stay autocorrelated. The prewhitened
  interval, which the locked temporalcv has, covers 92.3% at AR 0.8 and 85.0% at AR 0.95 (500 rows, the
  issue's table). The two other intervals of that table wait for temporalcv's next release, and at AR 0.95
  with 500 rows they do no better. Proposed: lags and better folds, if the study supports them, with the
  notice for what remains. **Still open on 2026-12-27:** the owner decides with a measurement of the
  candidates.
- **What counts as the repair of #81.** Either a refusal or a warning, by a rule that is measured on the
  five designs of the issue; or an interval that covers, for which the release would wait. Proposed: the
  first, and the interval as the first research question after the close. **Still open on 2026-12-27:**
  the owner decides with a measurement. Its candidates differ from the ones above in two places: an
  estimate without an interval below a threshold is added, and a refusal to fit is left out, by a
  choice of the plan approved that day which the owner can overturn. The other two are a notice and
  an interval from scores adjusted for leverage.
- **Whether two-sided folds become the default**, if the study prefers them. By the decision of
  2026-12-24 forward folds are the default. **Answered on 2026-12-27:** the evidence may decide. A change
  of the default needs a study with a rule fixed in advance, and the owner's word after it.
- **The five files** that the answer would archive and this review would land.
- **#44, the label of #62, and the mirror's three new backup branches**, as in section 7 of this review.
