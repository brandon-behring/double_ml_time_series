# Checks behind the manuscript errata of issue #65 (2026-11-28)

These files hold what the corrected sentences of Appendix A and Chapters 1, 3 and 10 rest on.
They are checks of the manuscript, not a study of the estimators.

| File | What it shows |
|---|---|
| `run_listing.py` | Runs one Python listing of a chapter exactly as it is printed |
| `chapter_01_propensity_listing.txt` | Output of Chapter 1's propensity listing (seed 42): naive 3.565, IPW 2.828 |
| `chapter_03_experiment_3_3.txt` | Output of Chapter 3's Experiment 3.3 as printed: the table of the chapter |
| `experiment_3_3_diagnosis.py`, `.txt` | The same 100 datasets with the estimates kept seed by seed: forest and ridge at every fold count, the fold counts compared on the same datasets, and three designs held fixed with 40 fresh datasets each |
| `checks.py`, `checks.txt` | Chapter 1's design over 500 samples; the variance theorem's two counterexamples and the restated identity; the old score and AIPW under a propensity error in three designs, beside the formula |
| `appendix_a_python.py`, `.txt` | Appendix A's Python listing, read from the .tex file and run |
| `appendix_a_julia.jl`, `.txt` | Appendix A's Julia listing, read from the .tex file and run (Julia 1.11.7, MLJ 0.22.0, decision trees) |
| `chapter_10_listings.py`, `.txt` | The parameters and default thresholds of Chapter 10's printed definitions against the package; the chapter's sentences on triggers and on two monitoring rules, checked by calling the package with its default configuration; the retention-study listing run as printed. The bodies of the printed rules are not compared line by line |

## Re-run

```bash
venv/bin/python docs/audits/2026-11-28_errata_65/run_listing.py chapters/chapter_01.tex "Generate propensity score with overlap"
DML_N_JOBS=1 venv/bin/python docs/audits/2026-11-28_errata_65/run_listing.py chapters/chapter_03.tex "fold_counts = [2, 3, 5, 10]"   # about 11 minutes
DML_N_JOBS=1 venv/bin/python docs/audits/2026-11-28_errata_65/experiment_3_3_diagnosis.py                                         # about 15 minutes
venv/bin/python docs/audits/2026-11-28_errata_65/checks.py
venv/bin/python docs/audits/2026-11-28_errata_65/appendix_a_python.py
julia --project=<an environment with MLJ, MLJDecisionTreeInterface, DataFrames> docs/audits/2026-11-28_errata_65/appendix_a_julia.jl chapters/appendix_a.tex
DML_N_JOBS=1 venv/bin/python docs/audits/2026-11-28_errata_65/chapter_10_listings.py
```

## What the checks found beyond the errata

- **Experiment 3.3.** With the default learner of `double_ml` (a random forest, trees of depth at
  most 5) the 95% interval covered the true effect in 77% to 82% of 100 datasets of 1,000 rows, at
  every fold count. The generator draws new coefficients for each seed, and the forest's error
  is a bias that depends on them: with one seed's coefficients held fixed and 40 fresh datasets
  drawn, it averages 0.22 below the true effect (coverage 42%); with another's, 0.29 above
  (40%); with a third's, 0.05 below (92%). Within a design its standard error is close to the
  spread of its estimates. With `model="ridge"` the 100 datasets give a coverage of 93% to
  95%. The table the chapter printed before (93.2% to 95.2%) came from no run of its listing,
  which did not run.
- **An independent check of this branch** (a fresh agent, 2026-11-29) found that a first
  version of these corrections misstated where the old score of Appendix A fails (a varying
  effect is not needed), read the forest's shortfall in Experiment 3.3 as extra spread where
  it is bias, and left two passages of Chapter 1 in contradiction with the restated theorem.
  Its findings were re-run and the text follows them.
- **Not checked here.** Chapter 3's Experiments 3.4, 3.5 and 3.7 print results that their
  listings do not produce (issue #97).
