# Chapters 6 and 8 recomputed with the redesigned PanelDML (2026-11-29)

Chapters 6 and 8 used the June `PanelDML`, which demeaned the controls before the learners saw
them (#84). Their numbers are recomputed here with the redesigned estimator, in both editions,
from runs whose configuration was fixed before they were made. `checks.py` runs every complete
listing as printed and compares, in both editions, the four output blocks, the three tables and
65 phrases that quote numbers with the runs; what it leaves out is listed under "Not checked
here".

## Files

| File | What it is |
|---|---|
| `checks.py` | Runs the listings of both chapters as printed and compares their output blocks, the tables and the checked phrases of both editions with the runs |
| `checks.txt` | Its output: 122 checks, "every check agrees" |
| `break_test_without_break.py` | Exercise 8.2's break rule on the same 200 draws with the change of the effect at month 60 removed (added after the review; not a run of the protocol) |
| `break_test_without_break.txt`, `break-test-without-break.csv` | Its output: every field of the archived tests but the warnings reproduced exactly (the windows compared, `z`, the rejection, the failure; the script writes nothing if one differs), then 44 of 200 rejections without the break, and for both sets of draws the spread of the two windows' difference against its standard error. The CSV holds each draw's two estimates, standard errors and truths |

The runs and their outputs are elsewhere:

| What | Where |
|---|---|
| The protocol, frozen before the runs of its section 7 | `docs/plans/active/2026-11-29_chapter_tables_protocol.md` (SHA-256 `e8161e06…cfb2`, commit `6142040`). Seeds 42 to 61 of the insurance panel design had been fitted before, by `validate_dgp_recovery`'s tests; Addendum 8 of the plan record gives what was seen |
| Chapter 6's table | `scripts/mc_panel_dml_table.py`; `panel-draws.csv`, `panel-summary.csv`, `panel-provenance.json` in `docs/audits/2026-11-19_time_series_dml/` |
| Chapter 8's panel table, rolling section and Exercises 8.1 and 8.2 | `scripts/mc_insurance_pricing.py`; `insurance-panel-draws.csv`, `insurance-panel-summary.csv`, `insurance-rolling-draws.csv`, `insurance-rolling-tests.csv`, `insurance-rolling-summary.csv`, `insurance-provenance.json` in the same folder |
| The tables against the draws, and the provenance against the protocol | `test/integration/test_published_results.py` (tier 2) |

Each provenance file holds its script's SHA-256, the source commit, the configuration, the
package versions and the SHA-256 of each output. Both scripts ran from a `git archive` export
of `6142040` with 14 workers and one BLAS thread each, twice; the nine output files are
byte-identical between the two runs (commit `bc27236`).

## What the runs show

Printed as they came, under the owner's decision of 2026-11-29 to fix the configuration first.

- **Chapter 6** (100 panels of 40 units and 15 dates, slope 2, `basis_within` with `RidgeCV`):
  the pooled `double_ml` fit is biased by +0.4814 and covers in 0 of 100 panels; with unit
  effects the bias is +0.0081 and 89 of 100 intervals cover (91 with `t(39)`); with two-way
  effects +0.0076 and 88 (90). The design has two controls, 15 periods and 40 units, outside the
  PanelDML study's one control, six periods and 80 or 160 units.
- **Chapter 8, panel** (200 panels of 10 products and 120 months, effect -0.8): with the lag
  alone, both treatments are biased by +0.0087, about eight Monte Carlo standard errors. With
  all ten controls (285 dictionary columns) `basis_within` is biased by +0.1503 and covers in 69
  of 200 panels; the unvalidated `cre` is biased by -0.0010 and covers in 187. In the listing's
  panel (seed 42) `basis_within` gives -0.4528 with `random_state=0` and -0.953 with
  `random_state=42`, which changes only the assignment of products to folds.
- **Chapter 8, rolling** (one product's 40-month windows over 200 draws): the intervals cover
  product 0's effect in 74.9% of the windows before the break and 73.8% after it; a break test
  between the last window before and the first after rejects in 21.5% of the draws. On the same
  draws without the break it rejects in 22.0% (Monte Carlo SE 2.9 points; the SD of its `z` is
  1.59): its size at this cutoff is about 22%, not 5%, and with the break it rejects no more
  often (draw by draw the two rates differ by 0.5 points, SE 1.9). Without the break the
  difference of the two windows' estimates has an SD of 0.83 about its truth, and the standard
  error the statistic gives it averages 0.56; the two windows' errors are correlated 0.19,
  which narrows the difference, so the shortfall lies in the windows' standard errors.
- **Chapter 8's pipeline** prints its validation values and completes; the handoff check that
  the text gives after it (`abs(val["bias_pct"]) < 10`) fails on the pipeline's synthetic panel
  (an error of 43% on that one panel). The text says so, and `checks.py` checks that the
  handoff check raises.

## How to re-run

The runs, under the memory guard of the protocol's section 7 (from a `git archive` export of
`6142040`, `PYTHONPATH` set to the export; each script refuses a `dml_ts` from elsewhere):

```bash
systemd-run --user --scope -p MemoryMax=40G -p MemorySwapMax=0 \
  env PYTHONPATH=<export> venv/bin/python -B <export>/scripts/mc_panel_dml_table.py \
  --workers 14 --output <folder> --source-commit 6142040
systemd-run --user --scope -p MemoryMax=40G -p MemorySwapMax=0 \
  env PYTHONPATH=<export> venv/bin/python -B <export>/scripts/mc_insurance_pricing.py \
  --workers 14 --output <folder> --source-commit 6142040
```

The break rule without the break (about two minutes with four workers; a multi-process run, so
under the same guard):

```bash
systemd-run --user --scope -p MemoryMax=40G -p MemorySwapMax=0 \
  env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=. \
  venv/bin/python -B docs/audits/2026-11-29_chapters_6_8/break_test_without_break.py \
  --workers 4 > docs/audits/2026-11-29_chapters_6_8/break_test_without_break.txt
```

The checks, from the repository root (about a minute; one process at a time):

```bash
venv/bin/python -B docs/audits/2026-11-29_chapters_6_8/checks.py \
    > docs/audits/2026-11-29_chapters_6_8/checks.txt
venv/bin/python -m pytest test/integration/test_published_results.py --no-cov -q
```

`checks.py` is run by hand; no test or CI job runs it.

`checks.txt` was produced under Python 3.13.17, numpy 2.4.6, scipy 1.17.1, scikit-learn 1.6.1,
one BLAS thread.

## What `checks.py` checks

1. **Listings.** Fourteen runs in fresh processes: every complete listing of both chapters, the
   two listings that continue another (the plot after the rolling fit, the validation step
   after the pipeline), and two variants of Chapter 8's panel listing with one argument changed
   (`random_state=42`; `nuisance="cre"`), which give the numbers of the remark after it. Each of
   the four output blocks equals what its listing prints, in both editions; the MDX's Python
   blocks equal the tex's, in order; the comment of Chapter 6's g-estimation listing gives the
   generator's blips; the `cre` variant scores the same rows in the same folds as the listing,
   as the remark says.
2. **Runs.** The draws are summarized again by the scripts' formulas and equal the summary files;
   the panel listing, its `cre` variant, the rolling listing and Exercise 8.1 equal, to 1e-10,
   the draws they repeat (Exercise 8.1 is the `basis_within` fits with every control for seeds
   42 to 141).
3. **Tables.** Every cell of `tab:panel_monte_carlo`, `tab:macro_monte_carlo` and
   `tab:rolling_monte_carlo`, in both editions; the dictionary's column counts come from
   scikit-learn's `PolynomialFeatures`, as in the package.
4. **Prose.** 65 phrases, each matching exactly once in each edition, against the draws, a
   listing's run, the break rule without the break (each `z` recomputed from its two windows
   and each rejection from its `z`), the moderate panels regenerated (the slope without controls), the insurance generator's source (the lag
   coefficient, the treatment's coefficient ranges), `RollingWindowDML`'s source (its smallest
   window), or the PanelDML study's README (the scope notes' quotations). Each number of each
   phrase is then changed in a copy of its edition, one at a time, and the check must fail
   there: 320 of 320 do.

## What writing the checks found

- Chapter 6's scope note said the study's interval covered "with 20 units in 89%"; the study
  reports 89.2% to 89.5% for the supported arm. Both editions and `ASSUMPTIONS.md` now give the
  range.
- An earlier version of the checker read the tex's thin spaces (`\,`) but not the MDX's, and
  found no match in the MDX for the two sentences on the insurance design; it now treats both
  editions' math alike.
- Before the chapters were rewritten, run as printed against the redesigned estimator (2026-11-29,
  step 0 of the session plan): of Chapter 6's four listings, one failed on the removed
  `cluster_se` argument and one is a rolling fragment that uses names it does not define; of
  Chapter 8's thirteen, three failed against the new API (two passed `cluster_se`, one omitted
  the now required `nuisance`), eight were such fragments, and two ran.

## What the review found

A three-voice review (a fresh Claude agent, Codex and Gemini, by topic) on 2026-11-29; each
finding was re-run before it was corrected.

- **Chapter 6.** The remark on two-way clustering gave `t(N - 1)` as "the standard refinement"
  for few clusters. Cameron and Miller (2015) give critical values of the `t` distribution with `G - 1` degrees
  of freedom (their `T(G-1)`; `G` clusters) as the minimum for
  one-way clustering (Section VI), say that the two-way variance is asymptotic in the dimension
  with fewer clusters (Section V.A), and know no ideal approach for few clusters in one of them
  (Section VI.E.3). The listing's blips were 1.96, 2.90, 1.50; the generator's are 2.2, 2.9,
  1.5 (#59). The table's footnote said the two-way row "removes no more than the individual row
  needs", and that the pooled row differs only in folds and standard error (its learner sees the
  two controls, not their dictionary). The algorithm used `psi` without defining it; the
  roadmap omitted Section 6.7; the rolling definition gave a window's estimate as the ATE in a
  closed interval (a window is `w` consecutive rows, and the estimate targets a weighted
  average of their effects).
  Exercise 6.1(c) called 2.0 the true effect of a table that states no model.
- **Chapter 8.** The rate-confounding example had the treatment's response and the bias's sign
  reversed (the generator raises the competitor's rate with the Fed's; the bias is positive).
  The insight said the intervals are too narrow "with ten clusters"; with `t(9)` values every
  row covers in 89.5 to 96.5% except `basis_within` with all ten controls, whose bias is 2.6
  mean SEs (87 of 200). The remark said the dictionary
  was fitted on 1,190 rows (each fold fits on eight products). Exercise 8.2 called the break
  test low-powered (its size is about 22%, above) and recommended windows of 20 to 25 months, which
  the estimator skips (fewer than 30 rows). The pipeline listing returned row positions as
  months and built an unused synthetic macro frame. "Leaving them out biases nothing" holds in
  expectation only.
- **Library.** `validate_dgp_recovery`'s docstring said the supported configuration "was
  validated" and that "full" is refused because no window can be chosen without the break date
  (the rolling estimator chooses windows by position; the reason is that the design has no
  single effect). The refusal messages recommended configurations outside the supported scope.
- **Tests.** The row-order test compared the scored rows as sorted sets, so a fit that returned
  its indices sorted passed; it now compares them in order with the scores and residuals. No
  test checked `validate_dgp_recovery`'s coverage or mean SE; one now does. Both new assertions
  fail under the mutation they target.
- **Documents.** This README said the protocol was frozen "before any seed ran" (above) and that
  every number is checked. An earlier entry of the plan record and the commit `7e8b937` said no
  test pinned the row order; `test_temporal_plr_dml.py` has pinned it since `eaa2a06`.

A second check of the corrections (Codex on the claims, Gemini on the documents) found the
following; each was re-run before it was corrected.

- **Chapter 8, the confounding example.** "Naive slope > τ" holds only with the lag among the
  controls, as in the table. With no control the mean slope over the 200 moderate panels is
  -0.859 (196 of 200 below -0.8): the outcome also falls with the previous month's treatment.
  The example now says which fit it means, and `checks.py` regenerates the panels to check
  both signs.
- **Chapters 6 and 8, the rolling windows.** A window's estimate "is" a weighted average of its
  effects: it targets one, and two mixed windows of the listing's draw lie outside the range of
  the effects (+0.404 and -2.917 against -1.026 and -0.821). The plots' label "Local ATE" is now
  "Window estimate". Mixed windows have intervals; they are not scored. Chapter 6's windows now
  start at row `a` with center `a + floor(w/2)`, as the code does.
- **Chapter 6.** The expansion of the estimate's error used the scores at the estimate, which
  sum to zero; it now uses them at the true effect, and the variance the scores at the
  estimate. The break definition compared centers `t* - s` and `t* + s`, which need not lie on
  the grid; it now names two windows on either side, and the remark the pair Exercise 8.2
  uses. The two-way coverage figure now names the cell and the candidates it is for, and "too
  narrow" became "can be too narrow" (Cameron and Miller: how much depends on the data and the
  model).
- **Exercise 8.2.** "No measure of power" overstated the runs: 43 of 200 rejections estimate the
  power of this cutoff against the simulated break. The text now gives the size (about 22%),
  the paired difference of the two rates (0.5 points, SE 1.9) and, without the break, the SD of
  the windows' difference about its truth (0.83) against the standard error the statistic gives
  it (0.56), with the two windows' errors correlated 0.19.
- **Chapter 8, elsewhere.** The scope note said the fits have ten controls (the panel fits have
  up to ten, the rolling fits 23), that the lag enters every design (not the simple one), and
  attributed every number to the protocol (the no-break run is not one of its runs). Exercise
  8.1(d) pointed to the 200-panel row; the same 100 panels under `cre` give a bias of -0.0021
  and 95 of 100 intervals cover. The summary's Panel DML item now names `basis_within`.
- **Library.** The refusal message said a nonlinear learner object is accepted "only" with
  `cre` or `first_difference`. The `basis_within` guard checks types, so a subclass of an
  allowed scaler with a non-affine `transform` passes it; the message now advises, and the
  docstring says what the check does.
- **Tests.** The metrics fixture let a first or median SE, a one-sided interval check and
  intervals rebuilt from `theta +/- 1.96 SE` pass; the new fixture fails under all seven
  mutations tried. The row-order test compares the fits with one another, so residuals or folds
  reversed in every fit passed it; a new test, with learners that predict zero, checks each
  residual against its own row and that the folds hold whole units (it fails under both
  reversals and under sorted indices). The permutation test now compares the folds as well.
- **The diagnostic.** `break_test_without_break.py` compared only `z` and the rejection with
  the archive, and wrote its CSV before reporting a difference. It now compares every field but
  the warnings and writes nothing on a difference; `checks.py` recomputes each `z` and each
  rejection.
- **Documents.** The pipeline completes; the handoff check given after it fails. The row-order
  statements now say "for a fixed `random_state`" and that the two-way case is `basis_within`'s.
  The status document's check count was stale. `T(G - 1)` is the paper's notation and is now
  spelled out. A finding on "0.40 of the spread" concerned a sentence already removed (the
  ratio is 0.40 for `basis_within`'s firm rows, 0.91 and 0.95 for `cre`'s).
- **Mine.** Writing these corrections I rounded the SD 0.8349 to 0.84; `checks.py` caught it.

A read of both editions side by side on 2026-11-30 (one fresh agent a chapter: every listing,
output block, table cell and display equation compared after stripping markup, and the prose
word by word) found the editions of Chapter 6 saying the same thing, and one sentence of
Chapter 8 that the corrections above had changed in the LaTeX alone. The web edition still
introduced the rolling windows with "estimates local treatment effects", which the next
paragraph qualifies, and never defined the `w` of its formula; it now reads as the LaTeX
does ("fits the model on each window of `w` months"). Exercise 8.2(c) of the web edition
pointed to "Chapter 6" where the LaTeX points to Section 6.5, and the web chapter's
description listed "rolling-window regime detection", which the chapter shows these windows
do not do reliably; both are corrected. The remaining differences are of wording (articles,
list layout, `E` against a blackboard `E` in one line) and are left. The drift guard was
green throughout: it compares a recorded hash and does not read the two texts.

## Limits of the checks

- The provenance test shows that the draws, the summaries and the protocol's JSON agree with
  each other and with the scripts' hashes. It cannot show that the draws came from those
  scripts; a reviewer's re-run of sampled seeds did (differences of 0.0).
- The protocol's prose says every fit that raises stays in the draws; its JSON, and the scripts,
  keep `ValueError` and `LinAlgError` only. No fit raised, and no window was skipped, so the two
  rules give the same draws.
- `validate_dgp_recovery` computes coverage over the fits that succeed, where the protocol
  counts a failed fit as a miss; Exercise 8.1's numbers equal the draws because none failed.
- The rolling script gives every skipped window of a draw the same failure message: the fit's
  exception, or else every distinct `RuntimeWarning` of the draw, the skip warnings among them
  (the estimator details at most five). No window was skipped.
- The protocol says `|z| > 1.96`; the script uses `norm.ppf(0.975)` = 1.959964. No `z` of either
  CSV lies between them (the closest is 0.005 from 1.96).
- The protocol's section 4 lists each window's SE for the listing's draw; the listing prints the
  interval (`theta` plus and minus 1.96 SE). Exercise 8.2's SEs are read from the draws.
- Choices the protocol leaves open, made by the scripts: the rolling summary's error SD pools
  the windows of all draws (`ddof=1`), while its coverage SE is taken over draws; its
  `break_test` row reuses the window columns (`coverage` holds the share of draws that reject,
  `mean_estimate` the mean `z`, `error_sd` the SD of `z`); and "the configuration equals the
  block below" (section 8) means each provenance equals its chapter's entry of the block.
- `test_published_results.py` checks the cells it enumerates; the insurance table has no failure
  column (no fit failed), and the break test's rejection rate is checked by `checks.py`, not by
  the test.

## Not checked here

- The prose of both chapters outside the checked phrases.
- Three listings of Chapter 8's real-data handoff, which read a DataFrame of real data that does
  not exist here, and Chapter 6's rolling-window fragment, which this change does not touch.
- Several landed audit reports of 2026-11-19 and 2026-11-21 link
  `docs/audits/2026-11-19_time_series_dml/09-panel-retail-insurance.md`, a report of the
  November working copy that is held and that this folder supersedes; row 30 of that folder's
  README now points here.
