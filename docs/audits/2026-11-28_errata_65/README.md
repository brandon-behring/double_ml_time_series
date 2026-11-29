# Checks behind the manuscript errata of issue #65 (2026-11-28)

These files hold what the corrected sentences of Appendix A and Chapters 1, 3 and 10 rest on.
They are checks of the manuscript, not a study of the estimators.

| File | What it shows |
|---|---|
| `run_listing.py` | Runs one Python listing of a chapter exactly as it is printed |
| `chapter_01_propensity_listing.txt` | Output of Chapter 1's propensity listing (seed 42): naive 3.565, IPW 2.828 |
| `chapter_03_experiment_3_3.txt` | Output of Chapter 3's Experiment 3.3 as printed: the table of the chapter |
| `experiment_3_3_diagnosis.py`, `.txt` | The same 100 datasets at five folds, default forest against ridge: standard error against spread |
| `checks.py`, `checks.txt` | Chapter 1's design over 500 samples; the variance theorem's two counterexamples and the restated identity; the old and the AIPW score under a propensity error |
| `chapter_10_listings.py`, `.txt` | Each printed definition of Chapter 10 against the package; which monitoring results trigger a retrain by default |

## Re-run

```bash
venv/bin/python docs/audits/2026-11-28_errata_65/run_listing.py chapters/chapter_01.tex "Generate propensity score with overlap"
DML_N_JOBS=1 venv/bin/python docs/audits/2026-11-28_errata_65/run_listing.py chapters/chapter_03.tex "fold_counts = [2, 3, 5, 10]"   # about 11 minutes
DML_N_JOBS=1 venv/bin/python docs/audits/2026-11-28_errata_65/experiment_3_3_diagnosis.py                                         # about 3 minutes
venv/bin/python docs/audits/2026-11-28_errata_65/checks.py
DML_N_JOBS=1 venv/bin/python docs/audits/2026-11-28_errata_65/chapter_10_listings.py
```

## What the checks found beyond the errata

- **Experiment 3.3.** With the default learner of `double_ml` (a random forest, trees of depth at
  most 5) the 95% interval covered the true effect in 77% to 82% of 100 linear datasets of 1,000
  rows, at every fold count. At five folds the mean standard error is 0.101 and the estimates
  spread by 0.160 (ratio 0.63). With `model="ridge"` the same datasets give a ratio of 0.96 and
  a coverage of 95%. The table the chapter printed before (93.2% to 95.2%) came from no run of
  its listing, which did not run.
- **Not checked here.** Chapter 3's Experiment 3.4 prints a table of "expected results" beside
  a listing whose body is elided, so no run produces it. Its forest row for the linear design
  (coverage 93.8%) is not what Experiment 3.3 measures for the package's default forest.
- **Appendix A's Julia listing** was translated and not run.
