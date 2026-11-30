# Chapters 6 and 8 recomputed with the redesigned PanelDML (2026-11-29)

Chapters 6 and 8 used the June `PanelDML`, which demeaned the controls before the learners saw
them (#84). Their numbers are recomputed here with the redesigned estimator, in both editions,
from runs whose configuration was fixed before they were made. Every listing is run as printed,
and every number the text quotes is compared with the runs by `checks.py`.

## Files

| File | What it is |
|---|---|
| `checks.py` | Runs the listings of both chapters as printed and compares their output blocks, the tables and the quoted numbers of both editions with the draws |
| `checks.txt` | Its output: 107 checks, "every check agrees" |

The runs and their outputs are elsewhere:

| What | Where |
|---|---|
| The protocol, frozen before any seed ran | `docs/plans/active/2026-11-29_chapter_tables_protocol.md` (SHA-256 `e8161e06…cfb2`, commit `6142040`) |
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
  between the last window before and the first after rejects in 21.5% of the draws.
- **Chapter 8's pipeline** fails its own validation step on its synthetic panel (bias 43%); the
  text says so, and `checks.py` checks that the step raises.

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

The checks, from the repository root (about a minute; one process at a time):

```bash
venv/bin/python -B docs/audits/2026-11-29_chapters_6_8/checks.py \
    > docs/audits/2026-11-29_chapters_6_8/checks.txt
venv/bin/python -m pytest test/integration/test_published_results.py --no-cov -q
```

`checks.txt` was produced under Python 3.13.17, numpy 2.4.6, scipy 1.17.1, scikit-learn 1.6.1,
one BLAS thread.

## What `checks.py` checks

1. **Listings.** Fourteen runs in fresh processes: every complete listing of both chapters, the
   two listings that continue another (the plot after the rolling fit, the validation step
   after the pipeline), and two variants of Chapter 8's panel listing with one argument changed
   (`random_state=42`; `nuisance="cre"`), which give the numbers of the remark after it. Each of
   the four output blocks equals what its listing prints, in both editions; the MDX's Python
   blocks equal the tex's, in order.
2. **Runs.** The draws are summarized again by the scripts' formulas and equal the summary files;
   the panel listing, its `cre` variant, the rolling listing and Exercise 8.1 equal, to 1e-10,
   the draws they repeat (Exercise 8.1 is the `basis_within` fits with every control for seeds
   42 to 141).
3. **Tables.** Every cell of `tab:panel_monte_carlo`, `tab:macro_monte_carlo` and
   `tab:rolling_monte_carlo`, in both editions; the dictionary's column counts come from
   scikit-learn's `PolynomialFeatures`, as in the package.
4. **Prose.** 55 phrases, each matching exactly once in each edition, against the draws, a
   listing's run, the insurance generator's source (the lag coefficient, the treatment's
   coefficient ranges), or the PanelDML study's README (the scope notes' quotations). Each
   number of each phrase is then changed in a copy of its edition, one at a time, and the check
   must fail there: 266 of 266 do.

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

## Not checked here

- The prose of both chapters outside the checked phrases.
- Three listings of Chapter 8's real-data handoff, which read a DataFrame of real data that does
  not exist here, and Chapter 6's rolling-window fragment, which this change does not touch.
- Several landed audit reports of 2026-11-19 and 2026-11-21 link
  `docs/audits/2026-11-19_time_series_dml/09-panel-retail-insurance.md`, a report of the
  November working copy that is held and that this folder supersedes; row 30 of that folder's
  README now points here.
