# Checks behind the manuscript errata of issue #65 (2026-11-28)

These files hold what the corrected sentences of Appendix A and Chapters 1, 3 and 10 rest on.
They are checks of the manuscript, not a study of the estimators.

| File | What it shows |
|---|---|
| `run_listing.py` | Runs one Python listing of a chapter exactly as it is printed, with `__name__` set to `"__main__"`; a marker that matches more than one listing is refused |
| `chapter_01_propensity_listing.txt` | Output of Chapter 1's propensity listing (seed 42): naive 3.565, IPW 2.828 |
| `chapter_03_experiment_3_3.txt` | Output of Chapter 3's Experiment 3.3 as printed: the table of the chapter |
| `experiment_3_3_diagnosis.py`, `.txt` | The same 100 datasets with the estimates kept seed by seed: forest and ridge at every fold count, the six pairs of fold counts compared on the same datasets; three designs held fixed with 40 fresh datasets each (chosen by their estimate, as extremes); 20 designs taken in seed order and drawn twice each, which separate the spread between designs from the spread within one |
| `chapter_03_numbers.py`, `.txt` | What Chapter 3 says about Experiment 3.3, in 47 checks of both editions: 76 numbers and 8 words compared with the two outputs above (the forest's depth with `checks.txt`; the shares of the data, 50% and 90%, with 100(1 - 1/K)), and 12 comparisons the text states: most of the fall in spread reached by five folds (said three times), that fall mostly between designs (three times), the biases not separated, the shortfall at every fold count with the forest (twice) and not with ridge (once), no fold count reaching 95%, p above 0.05, all computed from those outputs, and "half the fits", which is the ratio of the two fold counts its sentence names. The bound of 1.7 paired standard errors must be the smallest one-decimal bound above every pair, and the pair named largest must be strictly largest. Each pattern holds the words that say what its number is (which fold count, seed, learner) and must match exactly once, after TeX and MDX comments are removed; a captured number must end at a number boundary. The script's docstring lists the sentences it does not check. Exits 1 on a difference |
| `chapter_03_mutations.py`, `.txt` | `chapter_03_numbers.py` run on changed copies of both editions, in a temporary folder: each of its captured items changed alone in each edition (192 changes), and 26 edits of the words around them (another fold count, seed or learner; a comparison reversed; the old sentence kept in a TeX or MDX comment while the visible value changes; `5` as `5,000`; a bare `%` in the tex edition). Every change must make it exit 1, and the unchanged editions must pass. The four edits that test a safeguard (comment removal, three; the number boundary, one) are run again with that safeguard disabled and must then pass. Exits 1 otherwise |
| `checks.py`, `checks.txt` | Chapter 1's estimator recomputed on the listing's own draws, and its design over 500 samples; the variance theorem's two counterexamples and the restated identity; the old score and AIPW under a propensity error in three designs, beside the formula; the default learner of `double_ml` and the 20% clause of `check_nuisance_degradation` (printed, not compared); 22 numbers that Chapter 1 quotes, read out of both editions and compared, and the listing's output block in both editions against the snapshot. Exits 1 on a difference in what it compares |
| `appendix_a_python.py`, `.txt` | Appendix A's three Python blocks, read from the .tex file and compiled; the estimator listing run as printed: the AIPW score against the old one under a wrong propensity, the clip, the inputs, a training fold without a treatment arm. The expected values are written into the script; the prose is not read. Exits 1 when a check fails |
| `appendix_a_julia.jl`, `.txt` | Appendix A's eight Julia blocks, parsed from the .tex file; the estimator listing evaluated alone and checked on an ordinary fit, a fit that only the AIPW score gets right, and a training fold without a treatment arm (the clip is checked in Python only); the PythonCall call made from Julia (Julia 1.11.7, MLJ 0.22.0, decision trees). Exits 1 when a check fails |
| `appendix_a_juliacall.py`, `.txt` | Appendix A's PythonCall listing run from Python as printed, through juliacall, in a Julia session where `DataFrame` is not yet defined, with `df` (pandas: columns `x`, `copycols` and the integer label `0`, which holds integers), `T`, `Y` (NumPy) and `dml` (decision trees with a fixed seed, from the included estimator listing) defined by the script: that the lines run; that `X` has `df`'s column names in order, its values and its element types (Float64, Float64, Int64); `res.ate` and `res.se` against the same fit made inside Julia on a DataFrame built there from copies of the three columns; and the listing's comment that a pandas DataFrame passed as it is does not reach Julia as a table. Julia's thread count is printed. Exits 1 when a check fails |
| `appendix_a_juliacall_mutations.py`, `.txt` | `appendix_a_juliacall.py` run on five changed copies of the appendix: without `using DataFrames`, without `str` around the names, with the first column only, without `res`, with keyword arguments in place of the names and columns. The unchanged copy must pass and each change must fail the check it names. Exits 1 otherwise |
| `chapter_10_listings.py`, `.txt` | Chapter 10's printed rules, names, thresholds and sentences, read out of the .tex file and compared with the package: the printed overlap, nuisance and effect-stability rules run beside the methods of `CausalMonitor` (of the treatment-shift rule, only the threshold is compared), the scheduler excerpt beside `RetrainScheduler` in 2,304 cases, the trigger options, and the retention listing beside its table. The .mdx is compared word for word in the corrected passages, the listings and the table. Exits 1 on a difference |

The Python outputs come from the locked environment of `uv.lock` (numpy 2.4.6, scikit-learn
1.6.1; `appendix_a_python.txt` prints both), except `appendix_a_juliacall.txt` and
`appendix_a_juliacall_mutations.txt`, which come from the environment described below;
`appendix_a_juliacall.txt` prints its versions.

## Re-run

Each command writes the committed output, so `git diff` shows any difference. Run them from
the repository root, in this order (`checks.py` reads the snapshot of Chapter 1's listing).

```bash
OMP_NUM_THREADS=1 venv/bin/python -B docs/audits/2026-11-28_errata_65/run_listing.py chapters/chapter_01.tex "Generate propensity score with overlap" > docs/audits/2026-11-28_errata_65/chapter_01_propensity_listing.txt
OMP_NUM_THREADS=1 venv/bin/python -B docs/audits/2026-11-28_errata_65/checks.py > docs/audits/2026-11-28_errata_65/checks.txt
DML_N_JOBS=1 OMP_NUM_THREADS=1 venv/bin/python -B docs/audits/2026-11-28_errata_65/run_listing.py chapters/chapter_03.tex "fold_counts = [2, 3, 5, 10]" > docs/audits/2026-11-28_errata_65/chapter_03_experiment_3_3.txt   # about 11 minutes
DML_N_JOBS=1 OMP_NUM_THREADS=1 venv/bin/python -B docs/audits/2026-11-28_errata_65/experiment_3_3_diagnosis.py > docs/audits/2026-11-28_errata_65/experiment_3_3_diagnosis.txt   # about 17 minutes
venv/bin/python -B docs/audits/2026-11-28_errata_65/chapter_03_numbers.py > docs/audits/2026-11-28_errata_65/chapter_03_numbers.txt
venv/bin/python -B docs/audits/2026-11-28_errata_65/chapter_03_mutations.py > docs/audits/2026-11-28_errata_65/chapter_03_mutations.txt
venv/bin/python -B docs/audits/2026-11-28_errata_65/appendix_a_python.py > docs/audits/2026-11-28_errata_65/appendix_a_python.txt
# JULIA_ENV: a Julia environment that holds MLJ, MLJDecisionTreeInterface and DataFrames
julia --project="$JULIA_ENV" docs/audits/2026-11-28_errata_65/appendix_a_julia.jl chapters/appendix_a.tex > docs/audits/2026-11-28_errata_65/appendix_a_julia.txt
# JULIACALL_ENV: a folder outside the repository with venv/ (a Python venv holding juliacall
# 0.9.30, numpy and pandas) and julia-proj/ (a Julia project holding MLJ,
# MLJDecisionTreeInterface, DataFrames and PythonCall 0.9.30) installed in depot/, its own
# Julia depot. With JULIA_DEPOT_PATH set to that depot, the project can also serve as JULIA_ENV.
# JULIA_EXE: the Julia 1.11.7 executable. Without it juliapkg takes the newest Julia it finds,
# and a project resolved under 1.11 does not load under 1.12.
JULIA_DEPOT_PATH="$JULIACALL_ENV/depot" PYTHON_JULIAPKG_PROJECT="$JULIACALL_ENV/julia-proj" PYTHON_JULIAPKG_EXE="$JULIA_EXE" PYTHON_JULIAPKG_OFFLINE=yes "$JULIACALL_ENV/venv/bin/python" -B docs/audits/2026-11-28_errata_65/appendix_a_juliacall.py > docs/audits/2026-11-28_errata_65/appendix_a_juliacall.txt
JULIA_DEPOT_PATH="$JULIACALL_ENV/depot" PYTHON_JULIAPKG_PROJECT="$JULIACALL_ENV/julia-proj" PYTHON_JULIAPKG_EXE="$JULIA_EXE" PYTHON_JULIAPKG_OFFLINE=yes "$JULIACALL_ENV/venv/bin/python" -B docs/audits/2026-11-28_errata_65/appendix_a_juliacall_mutations.py > docs/audits/2026-11-28_errata_65/appendix_a_juliacall_mutations.txt
DML_N_JOBS=1 OMP_NUM_THREADS=1 venv/bin/python -B docs/audits/2026-11-28_errata_65/chapter_10_listings.py > docs/audits/2026-11-28_errata_65/chapter_10_listings.txt
```

## What the checks found beyond the errata

- **Experiment 3.3.** With the default learner of `double_ml` (a random forest, trees of depth at
  most 5; `checks.txt`, section 4) the 95% interval covered the true effect in 77 to 82 of 100
  datasets of 1,000 rows, at every fold count. The generator draws new coefficients for each
  seed, and the forest's error is a bias that depends on them. With one seed's coefficients
  held fixed and 40 fresh datasets drawn, it averages 0.22 below the true effect (17 of 40
  covered); with another's, 0.29 above (16 of 40); with a third's, 0.05 below (37 of 40).
  These three seeds were chosen by their estimate, as extremes. Twenty designs taken in seed
  order and drawn twice each show the same without that choice: at five folds the two errors
  of a design correlate at 0.67, and the spread within a design, pooled over the designs
  (0.0817), is not larger than the mean standard error (0.1055). With `model="ridge"` the 100 datasets give a coverage of
  93 to 95 of 100. The table the chapter printed before (93.2% to 95.2%) came from no run of
  its listing, which did not run.
- **An independent check of this branch** (a fresh agent, 2026-11-29) found that a first
  version of these corrections misstated where the old score of Appendix A fails (a varying
  effect is not needed), read the forest's shortfall in Experiment 3.3 as extra spread where
  it is bias, and left two passages of Chapter 1 in contradiction with the restated theorem.
  Its findings were re-run and the text follows them.
- **A three-voice review of the pull request** (Claude, Codex and Gemini, 2026-11-29), each
  finding re-run by a fresh agent: of 74 findings, 48 were confirmed, 20 were partly true and
  6 were refuted. The third commit corrects the confirmed parts. Four of these scripts now
  exit 1 on a difference in what they compare: `checks.py` and `chapter_10_listings.py`
  compare numbers and sentences of the text with the run; the two of Appendix A compare the
  listings' behaviour with values written into them and do not read the prose. A second
  claims check of the third commit (a fresh agent and Codex) led to a last round of wording.
- **Two checks added after the merge (2026-11-29), and what writing and running them found.**
  Writing `chapter_03_numbers.py` turned up that "the table's bias of -0.04" did not hold at
  ten folds, whose bias is -0.0454; the sentence now says that the table's biases are averages
  over such designs, in both editions. The script does not read that sentence (its docstring
  lists it among those it does not check), so it would not catch the old one. In a copy of
  either edition, a change of any one of the 98 items it captures makes it exit 1 (194 of 194
  changes), and so does each of 27 edits of the words around them (another fold count, seed
  or learner named; a comparison reversed; the old sentence kept in a TeX or MDX comment
  while the visible value changes; `5` continued as `5,000`). Run from Python,
  Appendix A's PythonCall listing failed: the pandas DataFrame reached Julia as
  `PyIterable{Any}`, which is not a table, and MLJ refused it. The listing now builds a Julia
  DataFrame from the column names and the columns. Each name becomes text (the integer label
  `0` becomes `"0"`, and a name such as `copycols` stays a column), and numeric and boolean
  columns keep their element types; the script runs it and gets the same `ate` and `se` as the
  fit made inside Julia. Two limits, from a run in review and not from a committed output:
  names that coincide as text, such as `0` and `"0"`, are refused by DataFrames as duplicates,
  and a column of strings arrives with element type `Py`, one of dates with PythonCall's
  `InlineDateTime64`, not as Julia strings or dates; the appendix's controls are numeric.
  Five changed copies of the listing (without `using DataFrames`, without `str`, with the
  first column only, without `res`, with keyword arguments in place of the names and
  columns) each make it exit 1. One property of the example, not of the text: `fit_dml`'s
  `rng` fixes the folds only, and decision trees given no seed take their random choices from
  Julia's default generator, so two fits of the same data in one session can differ (in a
  run in review, two consecutive fits without a seed differed in the fourth decimal); the
  script gives its trees a seed.
- **Not checked here.** Chapter 3's Experiments 3.4, 3.5 and 3.7 print results that their
  listings do not produce (issue #97). Three other listings of Appendix A and Chapter 10 do
  not run (issue #105). No script compares Chapter 3's numbers outside Experiment 3.3 with a
  run.
- **Changed on 2026-12-24,** when the chapters were extended. The roadmap of Chapter 3 no longer
  states a range of fold counts, so `chapter_03_numbers.py` lost that check and
  `chapter_03_mutations.py` the edit that tested it; the counts in the table above are the new
  ones, those in the paragraph on the added checks are of November. Experiments 3.4, 3.5 and 3.7
  and the three listings named under "Not checked here" have since been replaced or repaired
  (`docs/audits/2026-12-23_method_comparison/`, `test/docs/test_chapter_listings.py`).
