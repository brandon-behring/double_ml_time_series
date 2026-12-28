# Candidates for two repairs: the too-short interval (#54) and few treated rows (#81)

Two exploratory measurements of 2026-12-27, made on the branch that changes the default learner
(#51). They fix no default and no printed number. Where a default is to change, a study with a
rule fixed in advance and seeds of its own follows. The tables are the ground on which the owner
decides what the two repairs are.

On this page "the default learner of 1.2.0" is `"ridge_boosting"` as the branch builds it at the
commits that the run records name (`42ed86e` for measurement A, `703d334` for
measurement B), and "of 1.1.4" names a learner as release 1.1.4 built it. The run records give the
package version as 1.1.4, because the branch has not changed it yet.

**This page is generated.** `tables.py --write` fills `README.template.md` with the tables and
the figures that it computes from the stored fits. To change the page, change the template.

| File | What it is |
|---|---|
| `interval_candidates.py` | Driver of measurement A |
| `interval_draws.csv.gz` | Measurement A, one row for each fit (112,000 rows) |
| `interval_summary.csv` | Measurement A, one row for each cell and arm, as the driver summarized it |
| `interval_references.csv` | The rows of measurement A that repeat a design of the mathematical review |
| `interval_run.json` | Commit, versions, seeds, time and warnings of the run of measurement A |
| `few_treated_rows.py` | Driver of measurement B |
| `few_rows_draws.csv.gz` | Measurement B, one row for each fit (28,800 rows) |
| `few_rows_summary.csv` | Measurement B, one row for each design, learner and set of seeds, as the driver summarized it |
| `few_rows_thresholds.csv` | Measurement B, what each threshold of each signal would leave |
| `few_rows_run.json` | Commit, hash of the driver, versions, time and warnings of the run of measurement B |
| `tables.py` | Computes every table and figure of this page from the stored fits, and writes the page |
| `README.template.md` | The text of this page, with a placeholder for each table and figure |

Each driver summarized its fits before it stored them with ten significant digits. A summary
computed again from the stored fits therefore agrees with the stored one to the rounding and not
to the byte: to five significant digits in measurement A, whose summary keeps six, and to eight
in measurement B.

`test/validation/test_default_candidates.py` checks that the intervals of both drivers are those
of `TemporalPLRDML`; that the adjusted intervals follow their formulas; that the stored files are
the ones that the runs wrote, and the drivers the ones that made them, by their hashes; that fits
of every cell and of every design replay; that the stored summaries follow from the stored fits,
by the drivers' code, by the code of `tables.py` and by formulas written out in the tests; that
every table of this page, read back cell by cell, holds those figures; that each statement which
this page makes about a table holds; and that this page is the template filled in. The text of
the template is pinned there by its hash, so whoever changes the text changes the tests too.

A stored fit that is changed together with every hash is noticed for certain only if it is one of
the replayed fits. Those are one series of each cell in every arm of measurement A, and four
seeds of each design with both learners in measurement B. And a sentence that is added to the
text is covered by the hash alone.

## Measurement A: the interval of `TemporalPLRDML` on persistent series (#54)

### What was measured

`TemporalPLRDML` is fitted to simulated series whose slope is 2. Each fit gives two 95% intervals
from its scores. The default one uses the Newey-West standard error with Bartlett weights and
`floor(m^(1/3))` lags for `m` scored rows, and a normal critical value. The prewhitened one is
what `hac_prewhiten=True` returns. A table entry is the share of 1,000 series whose
interval covers 2. Its Monte Carlo error is 0.7 points at 95%,
0.9 points at 90% and 1.5 points at 65%.

Every arm of a cell is fitted to the same 1,000 series, so two intervals are compared
series by series. The Monte Carlo error of their difference is that of the paired differences,
and an exact sign test counts the series that one interval covers and the other does not.

- **Data.** The generator of the mathematical review of 2026-11-22 (`stress_data` in
  `docs/audits/2026-11-22_mathematical_review/checks.py`), with seeds of this study:
  `T = X1 + u` and `Y = 2 T + X2 + e`. The controls `X1` and `X2` and the errors `u` and `e` are
  normal autoregressions of order one, and `u` and `e` have the same coefficient. The cells are
  white errors and errors at 0.8 with 500 rows, and errors at 0.95 with white controls and with
  controls at 0.95, each with 200, 500 and 1,000 rows.
- **Controls.** `current`: X1 and X2 of the same date. `+ lag of T`: these and one lag of the
  treatment, which is what the default `n_lags=1` adds. `+ lags of Y, T, X`: these and one lag of
  the outcome, the treatment and both controls. Given this last set, what is left of the
  treatment and of the outcome is white noise, because each error is an autoregression of order
  one.
- **Folds.** `forward` is the default `time_series_split`: a block of rows is predicted by a
  learner trained on all earlier rows, and the first block only trains. `two-sided` trains on
  the rows before and after a block and scores every row. Five folds each. Forward folds have no
  gap. Two-sided folds leave out of training, on each side of a block, as many rows as the
  longest lag among the controls: one row, or none with the current controls.
- **Learners.** The default learner of 1.2.0 in every arm. The ridge of 1.1.4,
  `Ridge(alpha=1.0)` on the controls as given, in every arm: it links this page to the stored
  figures of the review. The forest of 1.1.4, which was the default learner then, in the one arm
  that keeps every default. Every fit passes `random_state=0`; the estimator's own default is
  `None`.

### What a reader who keeps every default gets

Both learners have the default controls (one lag of the treatment) and forward folds. The first
three figures of a row are those of the forest of 1.1.4, the last three those of the default
learner of 1.2.0.

| Data | Rows | Bias, 1.1.4 | Default, % | Prewhitened, % | Bias, 1.2.0 | Default, % | Prewhitened, % |
|---|---:|---:|---:|---:|---:|---:|---:|
| white errors | 500 | -0.011 | 92.6 | 92.9 | -0.010 | 92.7 | 92.7 |
| errors at 0.8 | 500 | -0.014 | 89.8 | 90.2 | -0.014 | 89.1 | 90.0 |
| errors at 0.95 | 200 | -0.023 | 64.4 | 66.9 | -0.002 | 71.3 | 72.3 |
| errors at 0.95 | 500 | -0.034 | 71.6 | 73.5 | -0.011 | 76.9 | 77.3 |
| errors at 0.95 | 1000 | -0.053 | 77.5 | 78.1 | -0.031 | 83.4 | 83.8 |
| errors and controls at 0.95 | 200 | +0.008 | 63.3 | 70.8 | -0.012 | 68.1 | 72.2 |
| errors and controls at 0.95 | 500 | +0.054 | 68.4 | 72.0 | -0.010 | 72.0 | 73.5 |
| errors and controls at 0.95 | 1000 | +0.026 | 75.8 | 77.2 | 0.000 | 78.4 | 79.4 |

### The candidates, with the default learner of 1.2.0

"Default arm" is the arm of the table above. "Lags of Y and X" adds one lag of the outcome and
of both controls to it.

| Data | Rows | Default arm: default, % | prewhitened, % | Two-sided folds: default, % | prewhitened, % | Lags of Y and X: default, % | prewhitened, % | Lags of Y and X, two-sided: default, % | prewhitened, % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| white errors | 500 | 92.7 | 92.7 | 92.0 | 91.9 | 92.5 | 92.5 | 91.3 | 91.2 |
| errors at 0.8 | 500 | 89.1 | 90.0 | 89.0 | 89.4 | 90.8 | 90.7 | 92.1 | 92.2 |
| errors at 0.95 | 200 | 71.3 | 72.3 | 71.6 | 72.0 | 75.5 | 76.0 | 89.6 | 89.6 |
| errors at 0.95 | 500 | 76.9 | 77.3 | 78.0 | 78.3 | 83.0 | 83.3 | 91.9 | 91.8 |
| errors at 0.95 | 1000 | 83.4 | 83.8 | 84.0 | 84.1 | 88.1 | 88.1 | 92.5 | 92.5 |
| errors and controls at 0.95 | 200 | 68.1 | 72.2 | 68.4 | 70.4 | 68.7 | 70.7 | 88.5 | 88.7 |
| errors and controls at 0.95 | 500 | 72.0 | 73.5 | 74.5 | 75.0 | 74.8 | 75.1 | 89.5 | 89.4 |
| errors and controls at 0.95 | 1000 | 78.4 | 79.4 | 80.9 | 81.4 | 88.5 | 88.5 | 92.4 | 92.5 |

### Each candidate against the default arm, on the same series

The cells are the six with errors at 0.95. Each candidate is compared with the default interval
of the default arm. "Coverage" is the range of the candidate's coverage over the six cells, and
"Gain in a cell" the range of its gain. "Mean gain" is the mean of the six gains; its Monte
Carlo error combines the six paired errors, because each cell has series of its own. "p of a
cell" is the range of the six p-values of the exact two-sided sign test. No p-value on this page
is corrected for the number of comparisons.

| Compared | Coverage, % | Gain in a cell, points | Mean gain, points | Its Monte Carlo error | Cells with p < 0.05 | p of a cell |
|---|---:|---:|---:|---:|---:|---:|
| Prewhitened interval | 72.2 to 83.8 | +0.4 to +4.1 | +1.40 | 0.15 | 4 of 6 | <0.001 to 0.125 |
| Two-sided folds | 68.4 to 84.0 | +0.3 to +2.5 | +1.22 | 0.58 | 0 of 6 | 0.081 to 0.907 |
| Two-sided folds, prewhitened | 70.4 to 84.1 | +0.7 to +3.0 | +1.85 | 0.58 | 1 of 6 | 0.035 to 0.664 |
| Lags of Y and X | 68.7 to 88.5 | +0.6 to +10.1 | +4.75 | 0.70 | 4 of 6 | <0.001 to 0.790 |
| Lags of Y and X, prewhitened | 70.7 to 88.5 | +2.6 to +10.1 | +5.27 | 0.70 | 4 of 6 | <0.001 to 0.180 |
| Lags of Y and X, two-sided folds | 88.5 to 92.5 | +9.1 to +20.4 | +15.72 | 0.66 | 6 of 6 | <0.001 to <0.001 |
| Lags of Y and X, two-sided folds, prewhitened | 88.7 to 92.5 | +9.1 to +20.6 | +15.73 | 0.66 | 6 of 6 | <0.001 to <0.001 |

What else the arms show:

- **White errors.** The default interval covers 91.3% to 92.7% in the 6 arms.
- **Errors at 0.95, every default kept.** The default interval covers 68.1% to 83.4% in the 6
  cells, and the prewhitened one 72.2% to 83.8%.
- **Errors at 0.95, one lag of the outcome and of the controls, two-sided folds.** The default
  interval covers 88.5% to 92.5%, and the spread of the estimates is 5.1 to 6.8 times smaller than
  in the default arm.
- **Errors at 0.8.** The default arm covers 89.1%, and one lag of the outcome and of the controls
  with two-sided folds 92.1%.
- **The scores.** Their mean first-order autocorrelation with errors at 0.95 is +0.76 to +0.83
  with the current controls and forward folds, +0.14 to +0.43 in the default arm, and 0.00 to
  +0.02 with one lag of the outcome and of the controls and two-sided folds.
- **Bias.** In the default arm with errors at 0.95 the bias of the forest of 1.1.4 lies between
  -0.053 and +0.054, and that of the default learner of 1.2.0 between -0.031 and 0.000. With one
  lag of the outcome and of the controls and two-sided folds, in all 8 cells, the bias of the
  default learner of 1.2.0 lies between -0.020 and -0.008, with a Monte Carlo error of 0.001 to
  0.003, and the ridge's between -0.003 and 0.000.

### The default learner of 1.2.0 against the learners of 1.1.4

All eight cells, in arms that differ in the learner only. The forest of 1.1.4 was fitted in the
default arm alone. In this generator both regressions are linear in the controls, so the ridge
of 1.1.4 is the correctly specified learner here.

| Compared | Coverage, % | Gain in a cell, points | Mean gain, points | Its Monte Carlo error | Cells with p < 0.05 | p of a cell |
|---|---:|---:|---:|---:|---:|---:|
| Default arm, default interval: against the forest | 68.1 to 92.7 | -0.7 to +6.9 | +3.56 | 0.51 | 4 of 8 | <0.001 to 1.000 |
| Default arm, prewhitened: against the forest | 72.2 to 92.7 | -0.2 to +5.7 | +2.45 | 0.50 | 3 of 8 | <0.001 to 0.906 |
| Default arm, default interval: against the ridge | 68.1 to 92.7 | -1.5 to +1.4 | +0.15 | 0.28 | 2 of 8 | 0.020 to 1.000 |
| Lags of Y and X, two-sided folds: against the ridge | 88.5 to 92.5 | -2.7 to -0.8 | -1.76 | 0.27 | 5 of 8 | <0.001 to 0.480 |

### What the comparison of the fold layouts does not separate

The two layouts differ in three things at once. They score different rows:

| Rows | Forward folds score | and never score the first | Two-sided folds score | with one lag among the controls |
|---:|---:|---:|---:|---:|
| 200 | 165 | 35 | 200 | 199 |
| 500 | 415 | 85 | 500 | 499 |
| 1000 | 830 | 170 | 1000 | 999 |

Forward folds predict the first scored block from the first sixth of the rows, and two-sided
folds predict every block from about four fifths of them. And only two-sided folds train on rows
that come after the block. The tables above cannot say which of the three produces the gain.

The mathematical review of 2026-11-22 measured layouts that separate them, with the ridge of
1.1.4 and one lag of every variable among the controls: study `refute_f3` in
`docs/audits/2026-11-22_mathematical_review/summary.csv`, the default interval,
1,000 replications a row, with a Monte Carlo error of at most
1.5 points. Its figures are copied here. They were not measured again, and not
with the default learner of 1.2.0.

| Data | Rows | Forward, % | Forward, first half only trains, % | Two-sided, % | Two-sided, gap 2, % | Two-sided, gap 2, scored where forward folds score, % |
|---|---:|---:|---:|---:|---:|---:|
| errors at 0.8 | 120 | 87.0 | 89.2 | 90.2 | 89.4 | 89.0 |
| errors at 0.8 | 200 | 90.7 | 92.4 | 94.0 | 93.8 | 92.2 |
| errors at 0.8 | 500 | 93.1 | 93.1 | 93.9 | 94.0 | 93.4 |
| errors at 0.95 | 120 | 80.6 | 88.7 | 89.8 | 88.9 | 88.1 |
| errors at 0.95 | 200 | 79.6 | 89.8 | 92.1 | 92.2 | 90.9 |
| errors at 0.95 | 500 | 89.7 | 95.4 | 94.7 | 94.9 | 94.5 |
| errors and controls at 0.95 | 120 | 68.8 | 85.4 | 83.8 | 81.4 | 84.0 |
| errors and controls at 0.95 | 200 | 68.3 | 90.5 | 90.9 | 90.1 | 91.7 |
| errors and controls at 0.95 | 500 | 82.7 | 93.7 | 92.7 | 92.9 | 93.1 |

"Forward, first half only trains" has forward folds whose first training block is the first half
of the rows, so that the second half is scored, in five blocks. "Scored where forward folds
score" fits two-sided folds and leaves the first sixth of the rows out of the estimate. This
measurement fitted neither of the two. In these nine rows the coverage of
the forward folds less that of the two-sided folds is -22.6 to -0.8 points. That of
the forward folds whose first half only trains, less the two-sided folds, is
-2.3 to +1.6 points. And two-sided folds with a gap of 2 change by -1.6 to +2.6
points when they are scored where forward folds score.

### Every arm of the default learner of 1.2.0

"SE / spread" is the mean default standard error over the standard deviation of the estimates,
which is 1 for a standard error that is right on average. "Score autocorrelation" is the mean
first-order autocorrelation of a fit's scores.

| Data | Rows | Controls | Folds | Bias | Spread | SE / spread | Default, % | Prewhitened, % | Score autocorrelation |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| white errors | 500 | current | forward | -0.008 | 0.052 | 0.95 | 92.4 | 92.4 | 0.00 |
| white errors | 500 | current | two-sided | -0.008 | 0.047 | 0.95 | 92.6 | 92.4 | 0.00 |
| white errors | 500 | + lag of T | forward | -0.010 | 0.051 | 0.97 | 92.7 | 92.7 | 0.00 |
| white errors | 500 | + lag of T | two-sided | -0.009 | 0.048 | 0.94 | 92.0 | 91.9 | 0.00 |
| white errors | 500 | + lags of Y, T, X | forward | -0.014 | 0.052 | 0.96 | 92.5 | 92.5 | 0.00 |
| white errors | 500 | + lags of Y, T, X | two-sided | -0.013 | 0.048 | 0.94 | 91.3 | 91.2 | 0.00 |
| errors at 0.8 | 500 | current | forward | -0.010 | 0.113 | 0.76 | 85.9 | 90.1 | +0.57 |
| errors at 0.8 | 500 | current | two-sided | -0.009 | 0.101 | 0.77 | 84.6 | 89.9 | +0.58 |
| errors at 0.8 | 500 | + lag of T | forward | -0.014 | 0.104 | 0.84 | 89.1 | 90.0 | +0.18 |
| errors at 0.8 | 500 | + lag of T | two-sided | -0.012 | 0.092 | 0.86 | 89.0 | 89.4 | +0.17 |
| errors at 0.8 | 500 | + lags of Y, T, X | forward | -0.021 | 0.056 | 0.91 | 90.8 | 90.7 | +0.01 |
| errors at 0.8 | 500 | + lags of Y, T, X | two-sided | -0.012 | 0.046 | 0.97 | 92.1 | 92.2 | 0.00 |
| errors at 0.95 | 200 | current | forward | -0.004 | 0.345 | 0.43 | 59.0 | 71.1 | +0.76 |
| errors at 0.95 | 200 | current | two-sided | -0.007 | 0.334 | 0.41 | 56.5 | 67.9 | +0.74 |
| errors at 0.95 | 200 | + lag of T | forward | -0.002 | 0.446 | 0.54 | 71.3 | 72.3 | +0.25 |
| errors at 0.95 | 200 | + lag of T | two-sided | -0.016 | 0.365 | 0.57 | 71.6 | 72.0 | +0.15 |
| errors at 0.95 | 200 | + lags of Y, T, X | forward | -0.068 | 0.219 | 0.51 | 75.5 | 76.0 | +0.13 |
| errors at 0.95 | 200 | + lags of Y, T, X | two-sided | -0.020 | 0.085 | 0.87 | 89.6 | 89.6 | +0.01 |
| errors at 0.95 | 500 | current | forward | -0.010 | 0.236 | 0.47 | 63.8 | 76.2 | +0.81 |
| errors at 0.95 | 500 | current | two-sided | -0.009 | 0.224 | 0.45 | 63.2 | 75.2 | +0.82 |
| errors at 0.95 | 500 | + lag of T | forward | -0.011 | 0.286 | 0.59 | 76.9 | 77.3 | +0.18 |
| errors at 0.95 | 500 | + lag of T | two-sided | -0.008 | 0.229 | 0.61 | 78.0 | 78.3 | +0.12 |
| errors at 0.95 | 500 | + lags of Y, T, X | forward | -0.025 | 0.084 | 0.66 | 83.0 | 83.3 | +0.03 |
| errors at 0.95 | 500 | + lags of Y, T, X | two-sided | -0.012 | 0.050 | 0.91 | 91.9 | 91.8 | 0.00 |
| errors at 0.95 | 1000 | current | forward | -0.019 | 0.161 | 0.55 | 72.7 | 83.9 | +0.83 |
| errors at 0.95 | 1000 | current | two-sided | -0.016 | 0.147 | 0.57 | 74.4 | 85.0 | +0.85 |
| errors at 0.95 | 1000 | + lag of T | forward | -0.031 | 0.178 | 0.67 | 83.4 | 83.8 | +0.14 |
| errors at 0.95 | 1000 | + lag of T | two-sided | -0.020 | 0.140 | 0.72 | 84.0 | 84.1 | +0.11 |
| errors at 0.95 | 1000 | + lags of Y, T, X | forward | -0.014 | 0.043 | 0.84 | 88.1 | 88.1 | 0.00 |
| errors at 0.95 | 1000 | + lags of Y, T, X | two-sided | -0.008 | 0.034 | 0.94 | 92.5 | 92.5 | 0.00 |
| errors and controls at 0.95 | 200 | current | forward | -0.005 | 0.349 | 0.44 | 58.2 | 75.6 | +0.80 |
| errors and controls at 0.95 | 200 | current | two-sided | -0.007 | 0.371 | 0.37 | 51.3 | 66.2 | +0.75 |
| errors and controls at 0.95 | 200 | + lag of T | forward | -0.012 | 0.494 | 0.54 | 68.1 | 72.2 | +0.43 |
| errors and controls at 0.95 | 200 | + lag of T | two-sided | -0.006 | 0.453 | 0.51 | 68.4 | 70.4 | +0.26 |
| errors and controls at 0.95 | 200 | + lags of Y, T, X | forward | -0.071 | 0.281 | 0.47 | 68.7 | 70.7 | +0.26 |
| errors and controls at 0.95 | 200 | + lags of Y, T, X | two-sided | -0.020 | 0.096 | 0.80 | 88.5 | 88.7 | +0.02 |
| errors and controls at 0.95 | 500 | current | forward | -0.013 | 0.256 | 0.44 | 58.8 | 76.8 | +0.82 |
| errors and controls at 0.95 | 500 | current | two-sided | -0.015 | 0.245 | 0.41 | 56.7 | 71.3 | +0.80 |
| errors and controls at 0.95 | 500 | + lag of T | forward | -0.010 | 0.359 | 0.55 | 72.0 | 73.5 | +0.30 |
| errors and controls at 0.95 | 500 | + lag of T | two-sided | -0.007 | 0.273 | 0.58 | 74.5 | 75.0 | +0.19 |
| errors and controls at 0.95 | 500 | + lags of Y, T, X | forward | -0.027 | 0.111 | 0.55 | 74.8 | 75.1 | +0.07 |
| errors and controls at 0.95 | 500 | + lags of Y, T, X | two-sided | -0.013 | 0.054 | 0.86 | 89.5 | 89.4 | 0.00 |
| errors and controls at 0.95 | 1000 | current | forward | -0.009 | 0.171 | 0.53 | 68.8 | 80.5 | +0.83 |
| errors and controls at 0.95 | 1000 | current | two-sided | -0.011 | 0.160 | 0.53 | 69.8 | 78.8 | +0.83 |
| errors and controls at 0.95 | 1000 | + lag of T | forward | 0.000 | 0.224 | 0.61 | 78.4 | 79.4 | +0.21 |
| errors and controls at 0.95 | 1000 | + lag of T | two-sided | +0.002 | 0.165 | 0.67 | 80.9 | 81.4 | +0.14 |
| errors and controls at 0.95 | 1000 | + lags of Y, T, X | forward | -0.010 | 0.045 | 0.82 | 88.5 | 88.5 | +0.01 |
| errors and controls at 0.95 | 1000 | + lags of Y, T, X | two-sided | -0.008 | 0.033 | 0.97 | 92.4 | 92.5 | 0.00 |

### Every arm of the ridge of 1.1.4

| Data | Rows | Controls | Folds | Bias | Spread | SE / spread | Default, % | Prewhitened, % | Score autocorrelation |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| white errors | 500 | current | forward | -0.001 | 0.049 | 0.99 | 93.2 | 93.3 | 0.00 |
| white errors | 500 | current | two-sided | -0.001 | 0.045 | 0.99 | 93.9 | 93.9 | 0.00 |
| white errors | 500 | + lag of T | forward | -0.001 | 0.049 | 0.99 | 93.8 | 93.8 | 0.00 |
| white errors | 500 | + lag of T | two-sided | -0.001 | 0.045 | 0.98 | 93.8 | 93.7 | 0.00 |
| white errors | 500 | + lags of Y, T, X | forward | -0.001 | 0.049 | 0.99 | 93.8 | 93.4 | 0.00 |
| white errors | 500 | + lags of Y, T, X | two-sided | -0.001 | 0.045 | 0.98 | 93.5 | 93.4 | 0.00 |
| errors at 0.8 | 500 | current | forward | -0.003 | 0.113 | 0.76 | 86.4 | 92.0 | +0.61 |
| errors at 0.8 | 500 | current | two-sided | -0.003 | 0.100 | 0.79 | 85.8 | 91.3 | +0.62 |
| errors at 0.8 | 500 | + lag of T | forward | -0.004 | 0.103 | 0.85 | 90.6 | 91.4 | +0.19 |
| errors at 0.8 | 500 | + lag of T | two-sided | -0.002 | 0.089 | 0.89 | 90.3 | 90.7 | +0.18 |
| errors at 0.8 | 500 | + lags of Y, T, X | forward | -0.003 | 0.052 | 0.94 | 94.0 | 93.9 | 0.00 |
| errors at 0.8 | 500 | + lags of Y, T, X | two-sided | 0.000 | 0.045 | 0.99 | 94.8 | 94.7 | 0.00 |
| errors at 0.95 | 200 | current | forward | +0.002 | 0.347 | 0.44 | 59.7 | 76.4 | +0.81 |
| errors at 0.95 | 200 | current | two-sided | 0.000 | 0.336 | 0.41 | 56.5 | 75.7 | +0.82 |
| errors at 0.95 | 200 | + lag of T | forward | +0.003 | 0.438 | 0.56 | 71.2 | 73.1 | +0.25 |
| errors at 0.95 | 200 | + lag of T | two-sided | -0.002 | 0.364 | 0.57 | 72.1 | 73.2 | +0.16 |
| errors at 0.95 | 200 | + lags of Y, T, X | forward | -0.022 | 0.163 | 0.57 | 79.9 | 80.8 | +0.08 |
| errors at 0.95 | 200 | + lags of Y, T, X | two-sided | -0.003 | 0.080 | 0.89 | 91.1 | 91.2 | 0.00 |
| errors at 0.95 | 500 | current | forward | -0.005 | 0.239 | 0.47 | 64.3 | 82.9 | +0.87 |
| errors at 0.95 | 500 | current | two-sided | -0.002 | 0.224 | 0.46 | 63.6 | 82.2 | +0.87 |
| errors at 0.95 | 500 | + lag of T | forward | -0.001 | 0.287 | 0.59 | 75.5 | 76.6 | +0.19 |
| errors at 0.95 | 500 | + lag of T | two-sided | +0.003 | 0.225 | 0.62 | 79.1 | 79.8 | +0.12 |
| errors at 0.95 | 500 | + lags of Y, T, X | forward | -0.005 | 0.068 | 0.75 | 89.0 | 89.1 | +0.02 |
| errors at 0.95 | 500 | + lags of Y, T, X | two-sided | 0.000 | 0.046 | 0.96 | 93.5 | 93.5 | 0.00 |
| errors at 0.95 | 1000 | current | forward | -0.014 | 0.163 | 0.55 | 73.0 | 89.6 | +0.89 |
| errors at 0.95 | 1000 | current | two-sided | -0.011 | 0.147 | 0.58 | 74.8 | 90.5 | +0.89 |
| errors at 0.95 | 1000 | + lag of T | forward | -0.017 | 0.179 | 0.66 | 82.0 | 82.3 | +0.14 |
| errors at 0.95 | 1000 | + lag of T | two-sided | -0.009 | 0.138 | 0.72 | 85.0 | 85.2 | +0.11 |
| errors at 0.95 | 1000 | + lags of Y, T, X | forward | -0.002 | 0.039 | 0.90 | 92.8 | 92.8 | 0.00 |
| errors at 0.95 | 1000 | + lags of Y, T, X | two-sided | 0.000 | 0.033 | 0.95 | 93.7 | 93.7 | 0.00 |
| errors and controls at 0.95 | 200 | current | forward | +0.007 | 0.347 | 0.45 | 58.0 | 81.0 | +0.84 |
| errors and controls at 0.95 | 200 | current | two-sided | +0.005 | 0.372 | 0.37 | 50.3 | 73.6 | +0.82 |
| errors and controls at 0.95 | 200 | + lag of T | forward | -0.004 | 0.488 | 0.55 | 69.2 | 72.8 | +0.42 |
| errors and controls at 0.95 | 200 | + lag of T | two-sided | +0.005 | 0.444 | 0.51 | 67.6 | 69.4 | +0.24 |
| errors and controls at 0.95 | 200 | + lags of Y, T, X | forward | -0.034 | 0.241 | 0.48 | 70.9 | 72.7 | +0.22 |
| errors and controls at 0.95 | 200 | + lags of Y, T, X | two-sided | -0.003 | 0.087 | 0.83 | 89.3 | 89.0 | +0.01 |
| errors and controls at 0.95 | 500 | current | forward | -0.003 | 0.252 | 0.45 | 61.2 | 85.3 | +0.88 |
| errors and controls at 0.95 | 500 | current | two-sided | -0.004 | 0.242 | 0.43 | 57.3 | 81.3 | +0.88 |
| errors and controls at 0.95 | 500 | + lag of T | forward | -0.004 | 0.354 | 0.55 | 70.7 | 72.1 | +0.28 |
| errors and controls at 0.95 | 500 | + lag of T | two-sided | -0.003 | 0.259 | 0.58 | 74.7 | 75.8 | +0.16 |
| errors and controls at 0.95 | 500 | + lags of Y, T, X | forward | -0.008 | 0.092 | 0.61 | 79.7 | 80.3 | +0.05 |
| errors and controls at 0.95 | 500 | + lags of Y, T, X | two-sided | -0.003 | 0.048 | 0.92 | 92.2 | 92.2 | 0.00 |
| errors and controls at 0.95 | 1000 | current | forward | +0.003 | 0.171 | 0.53 | 68.5 | 90.1 | +0.89 |
| errors and controls at 0.95 | 1000 | current | two-sided | +0.002 | 0.155 | 0.55 | 71.1 | 88.0 | +0.89 |
| errors and controls at 0.95 | 1000 | + lag of T | forward | +0.004 | 0.218 | 0.60 | 77.7 | 78.6 | +0.19 |
| errors and controls at 0.95 | 1000 | + lag of T | two-sided | +0.002 | 0.153 | 0.69 | 81.8 | 82.1 | +0.12 |
| errors and controls at 0.95 | 1000 | + lags of Y, T, X | forward | 0.000 | 0.040 | 0.87 | 91.6 | 91.6 | +0.01 |
| errors and controls at 0.95 | 1000 | + lags of Y, T, X | two-sided | -0.001 | 0.032 | 0.99 | 93.8 | 93.7 | 0.00 |

### The link to the stored figures

The mathematical review ran the ridge of 1.1.4 on these designs with other seeds
(`docs/audits/2026-11-22_mathematical_review/summary.csv`, studies `refute_f4` with 2,000
replications and `refute_f3` with 1,000). The review's two-sided folds have no gap, so their rows
are compared with an arm that this measurement fits for this link only: the ridge of 1.1.4 with
all lags and two-sided folds without a gap. The last column is the difference in units of its
Monte Carlo error, which combines both studies. The driver writes its files and then ends with
an error if one exceeds 3.

| Data | Rows | Controls | Folds | Interval | Here, % | Review, % | Difference in Monte Carlo errors |
|---|---|---|---|---|---:|---:|---:|
| white errors | 500 | current | forward | default | 93.20 | 94.25 | -1.1 |
| white errors | 500 | current | forward | prewhitened | 93.30 | 94.15 | -0.9 |
| errors at 0.8 | 500 | current | forward | default | 86.40 | 87.30 | -0.7 |
| errors at 0.8 | 500 | current | forward | prewhitened | 92.00 | 92.35 | -0.3 |
| errors at 0.8 | 500 | + lags of Y, T, X | forward | default | 94.00 | 93.10 | +0.8 |
| errors at 0.8 | 500 | + lags of Y, T, X | two-sided, no gap | default | 94.80 | 93.90 | +0.9 |
| errors at 0.95 | 200 | current | forward | default | 59.70 | 57.85 | +1.0 |
| errors at 0.95 | 200 | current | forward | prewhitened | 76.40 | 76.00 | +0.2 |
| errors at 0.95 | 500 | current | forward | default | 64.30 | 64.15 | +0.1 |
| errors at 0.95 | 500 | current | forward | prewhitened | 82.90 | 84.95 | -1.4 |
| errors at 0.95 | 200 | + lags of Y, T, X | forward | default | 79.90 | 79.60 | +0.2 |
| errors at 0.95 | 200 | + lags of Y, T, X | two-sided, no gap | default | 91.60 | 92.10 | -0.4 |
| errors at 0.95 | 500 | + lags of Y, T, X | forward | default | 89.00 | 89.70 | -0.5 |
| errors at 0.95 | 500 | + lags of Y, T, X | two-sided, no gap | default | 93.60 | 94.70 | -1.0 |
| errors and controls at 0.95 | 200 | + lags of Y, T, X | forward | default | 70.90 | 68.30 | +1.3 |
| errors and controls at 0.95 | 200 | + lags of Y, T, X | two-sided, no gap | default | 89.30 | 90.90 | -1.2 |
| errors and controls at 0.95 | 500 | + lags of Y, T, X | forward | default | 79.70 | 82.70 | -1.7 |
| errors and controls at 0.95 | 500 | + lags of Y, T, X | two-sided, no gap | default | 92.50 | 92.70 | -0.2 |

## Measurement B: what a fit can say when few rows carry the treatment (#81)

### The two runs

The first run had the seeds 0 to 399, the 14 designs with white errors, and
four adjusted intervals. Its candidates were those that the plan of the measurement listed before
any fit, and two additions which the driver names: the signal "rows off the mode", and two
layouts for each count of treated rows. The archive cannot show when the additions were written.
A trial of 20 seeds and one full run preceded the stored run, both with the driver before it was
committed; the full run and the stored run gave the same files, byte for byte.

An independent review of the first run found that all four adjusted intervals kept the
6 lags of the estimator's kernel, and that these lags shorten an interval where the
treated rows are neighbours (the section after next). The driver was then extended: by each
interval without lags, by a floor, by the prewhitened interval, by 4
designs with persistent errors, and by the estimator's own warning as a signal. These additions
were chosen after the first run and two trial runs of the extended driver on the seeds 0 to 399
had been seen. So the seeds 400 to 799 were added, and the extended driver was committed before
any fit on them.

On this page the seeds 0 to 399 are the **first set** and the seeds 400 to 799 the **second
set**. For what the second run added, only the second set is a reading that the choice of the
additions cannot have shaped.

### What was measured

The data are those of the issue: 400 rows, slope 2, two white controls, white errors, and
`TemporalPLRDML` with `n_lags=0` and its default folds, which score the 330 rows
from row 70 on. A table entry is a share of 400 fits: one design, one
learner, one set of seeds. Its Monte Carlo error is 1.1 points at 95%,
1.5 points at 90% and 2.5 points at 50%. Coverage is printed in
percent with two decimals, which is exact for 400 fits.

- **Designs**, 18 in all. The five of the issue. Eight more with 5, 10, 20 and
  50 treated rows, each count as single rows spread over the scored rows and as the last rows of
  the series. One reference with a continuous treatment, `T = X1 + u`. And
  4 with an outcome error that is an autoregression of order one with
  coefficient 0.8 and variance 1: the last 10 rows, 10 single rows, the switch at row 200 and
  the continuous treatment.
- **Learners.** The ridge of 1.1.4, with which the issue was measured, and the default learner
  of 1.2.0.
- **Signals**, each of which a fit can compute from what it has. "Count" is
  `(sum v^2)^2 / sum v^4` of the treatment residual `v` on the scored rows: 1 when one row
  carries all of `sum v^2`, and the number of rows when all carry the same. "Centred count" is
  the same after subtracting the mean of `v`. "Rows off the mode" is the number of scored rows
  whose treatment is not the commonest value. And the warning that the estimator gives today
  when a cross-validated R² of a nuisance is below -0.25.
- **Responses.** A notice only. No interval below a threshold of 5, 10, 20 or 30. Another
  interval.
- **Criteria.** A signal must order the designs as the coverage does. A threshold must leave at
  least 90% coverage in every design above it. An interval must reach
  90% in every design.

The 15 intervals of a fit are named by what they do:

- `default` is the estimator's interval, and `prewhitened` the one of `hac_prewhiten=True`.
- `hc2` and `hc3` adjust the scores for leverage. The estimate is the slope of a regression
  through the origin of the outcome residual on `v`, so the leverage of a row is
  `h = v^2 / sum v^2`. `hc2` divides each score by `sqrt(1 - h)` and `hc3` by `1 - h`.
- `lags` keeps the 6 lags of the kernel, `no lags` uses none, and `floor` takes the
  larger of the two standard errors. For the unadjusted scores these are `default`, `no lags`
  and `floor`.
- `normal` uses the critical value 1.96. `t` uses a t critical value whose degrees of freedom
  match the first two moments of the variance estimate without lags, under normal errors of
  equal variance.
- `hc2 t, floor, prewhitened` takes the larger of the prewhitened `hc2` standard error and the
  `hc2` one without lags.

0 of the 28,800 fits lack an adjusted interval, which happens
when one row has all the leverage.

### The link to the issue

With the ridge of 1.1.4 and the first set of seeds, the five designs of the issue give the four
figures that the issue prints for each, to the third decimal. The driver ends with an error if
they do not. The default interval holds the truth in 30, 117, 311, 337 and 370 of the
400 fits. The issue prints these shares as 0.075, 0.292, 0.777, 0.843 and
0.925.

### What the kernel's lags do when the treated rows are neighbours

Forward folds train the learner of the treatment on earlier rows only. Where the treated rows are
the last rows of the series, every training block holds untreated rows alone, the prediction is
0, and the treatment residual is the treatment itself. The estimate is then the mean of the
outcome residuals of the treated rows, and each score is one of those residuals less their mean.
Such scores sum to zero, so their products at the lags are negative on average, and a kernel that
adds those products makes the variance estimate smaller. With two treated rows the scores are
`+r` and `-r`, and with `L` lags the kernel estimate is the estimate without lags divided by
`L + 1`, in every fit.

"Expected" is the expected kernel estimate over the expected estimate without lags, for that many
neighbours of equal weight, white errors and 6 lags (`expected_share` in
`tables.py`). The other columns are what the fits give: the mean squared default standard error
over the mean squared standard error without lags.

| Design | Treated rows | Expected | Default learner: first set | second set | Ridge of 1.1.4: first set | second set |
|---|---:|---:|---:|---:|---:|---:|
| last 2 rows | 2 | 0.143 | 0.143 | 0.143 | 0.143 | 0.143 |
| last 5 rows | 5 | 0.286 | 0.294 | 0.283 | 0.294 | 0.287 |
| last 10 rows | 10 | 0.511 | 0.552 | 0.520 | 0.554 | 0.525 |
| last 20 rows | 20 | 0.726 | 0.738 | 0.732 | 0.744 | 0.733 |
| last 50 rows | 50 | 0.884 | 0.875 | 0.890 | 0.880 | 0.891 |

The adjusted intervals of the first run divided every score of these rows by the same number and
kept the lags, so the same share applies to them. And the degrees of freedom of their t critical
value are those of the estimate without lags, which the estimate with lags does not have.

### The criterion applied to every interval

For each interval and set of seeds: in how many of the 14 designs with white
errors it reaches 90%, its lowest coverage among them, and its lowest coverage
among those in which the estimator gives no warning. The last column is its lowest coverage among
the 4 designs with persistent errors. The default learner of 1.2.0:

| Interval | Reach 90%, first set | second set | Lowest, first set, % | second set, % | Lowest without a warning, first set, % | second set, % | Persistent errors: lowest, second set, % |
|---|---:|---:|---:|---:|---:|---:|---:|
| default | 5 | 4 | 10.75 (one treated row) | 11.00 (one treated row) | 10.75 (one treated row) | 11.00 (one treated row) | 44.75 (last 10 rows, errors at 0.8) |
| prewhitened | 5 | 4 | 10.75 (one treated row) | 10.75 (one treated row) | 10.75 (one treated row) | 10.75 (one treated row) | 55.75 (last 10 rows, errors at 0.8) |
| no lags | 6 | 6 | 10.25 (one treated row) | 11.00 (one treated row) | 10.25 (one treated row) | 11.00 (one treated row) | 40.00 (last 10 rows, errors at 0.8) |
| floor | 7 | 7 | 10.75 (one treated row) | 11.50 (one treated row) | 10.75 (one treated row) | 11.50 (one treated row) | 47.50 (last 10 rows, errors at 0.8) |
| hc2 normal, lags | 6 | 4 | 38.50 (last 2 rows) | 39.25 (last 2 rows) | 38.50 (last 2 rows) | 39.25 (last 2 rows) | 45.75 (last 10 rows, errors at 0.8) |
| hc2 t, lags | 8 | 8 | 73.75 (last 5 rows) | 73.00 (last 5 rows) | 73.75 (last 5 rows) | 73.00 (last 5 rows) | 49.00 (last 10 rows, errors at 0.8) |
| hc3 normal, lags | 7 | 6 | 48.00 (last 2 rows) | 50.00 (last 2 rows) | 48.00 (last 2 rows) | 50.00 (last 2 rows) | 46.75 (last 10 rows, errors at 0.8) |
| hc3 t, lags | 8 | 9 | 78.25 (last 5 rows) | 77.25 (last 5 rows) | 78.25 (last 5 rows) | 77.25 (last 5 rows) | 51.75 (last 10 rows, errors at 0.8) |
| hc2 normal, no lags | 8 | 6 | 69.50 (last 2 rows) | 70.50 (last 2 rows) | 69.50 (last 2 rows) | 70.50 (last 2 rows) | 42.25 (last 10 rows, errors at 0.8) |
| hc2 t, no lags | 13 | 12 | 83.50 (switch at row 71) | 87.25 (switch at row 71) | 92.50 (last 20 rows) | 92.25 (last 10 rows) | 45.50 (switch at row 200, errors at 0.8) |
| hc3 normal, no lags | 10 | 8 | 77.25 (last 2 rows) | 78.75 (last 2 rows) | 77.25 (last 2 rows) | 78.75 (last 2 rows) | 43.75 (last 10 rows, errors at 0.8) |
| hc3 t, no lags | 13 | 12 | 83.75 (switch at row 71) | 87.25 (switch at row 71) | 93.00 (last 20 rows) | 93.75 (continuous treatment) | 45.50 (switch at row 200, errors at 0.8) |
| hc2 t, floor | 13 | 13 | 84.00 (switch at row 71) | 88.25 (switch at row 71) | 93.00 (last 5 rows) | 92.50 (last 10 rows) | 52.75 (last 10 rows, errors at 0.8) |
| hc3 t, floor | 13 | 13 | 84.00 (switch at row 71) | 88.25 (switch at row 71) | 94.25 (50 single rows) | 94.00 (last 10 rows) | 56.25 (last 10 rows, errors at 0.8) |
| hc2 t, floor, prewhitened | 13 | 13 | 84.00 (switch at row 71) | 88.50 (switch at row 71) | 93.25 (last 2 rows) | 93.00 (last 10 rows) | 64.50 (last 10 rows, errors at 0.8) |

The ridge of 1.1.4:

| Interval | Reach 90%, first set | second set | Lowest, first set, % | second set, % | Lowest without a warning, first set, % | second set, % | Persistent errors: lowest, second set, % |
|---|---:|---:|---:|---:|---:|---:|---:|
| default | 5 | 5 | 7.50 (one treated row) | 9.75 (one treated row) | 7.50 (one treated row) | 9.75 (one treated row) | 45.50 (last 10 rows, errors at 0.8) |
| prewhitened | 5 | 5 | 7.50 (one treated row) | 9.50 (one treated row) | 7.50 (one treated row) | 9.50 (one treated row) | 56.25 (last 10 rows, errors at 0.8) |
| no lags | 7 | 7 | 7.50 (one treated row) | 9.75 (one treated row) | 7.50 (one treated row) | 9.75 (one treated row) | 40.25 (last 10 rows, errors at 0.8) |
| floor | 8 | 7 | 7.50 (one treated row) | 10.25 (one treated row) | 7.50 (one treated row) | 10.25 (one treated row) | 47.50 (last 10 rows, errors at 0.8) |
| hc2 normal, lags | 5 | 5 | 38.00 (last 2 rows) | 39.75 (last 2 rows) | 38.00 (last 2 rows) | 39.75 (last 2 rows) | 46.50 (last 10 rows, errors at 0.8) |
| hc2 t, lags | 8 | 8 | 74.25 (last 5 rows) | 74.75 (last 5 rows) | 74.25 (last 5 rows) | 74.75 (last 5 rows) | 49.00 (last 10 rows, errors at 0.8) |
| hc3 normal, lags | 7 | 7 | 49.25 (last 2 rows) | 51.75 (last 2 rows) | 49.25 (last 2 rows) | 51.75 (last 2 rows) | 47.75 (last 10 rows, errors at 0.8) |
| hc3 t, lags | 10 | 9 | 77.50 (last 5 rows) | 77.50 (last 5 rows) | 77.50 (last 5 rows) | 77.50 (last 5 rows) | 51.25 (last 10 rows, errors at 0.8) |
| hc2 normal, no lags | 8 | 7 | 71.25 (last 2 rows) | 71.75 (last 2 rows) | 71.25 (last 2 rows) | 71.75 (last 2 rows) | 42.75 (last 10 rows, errors at 0.8) |
| hc2 t, no lags | 13 | 13 | 85.75 (switch at row 71) | 88.00 (switch at row 71) | 92.25 (last 5 rows) | 93.25 (last 10 rows) | 46.75 (switch at row 200, errors at 0.8) |
| hc3 normal, no lags | 10 | 11 | 77.25 (last 2 rows) | 79.50 (last 2 rows) | 77.25 (last 2 rows) | 79.50 (last 2 rows) | 44.25 (last 10 rows, errors at 0.8) |
| hc3 t, no lags | 13 | 13 | 86.00 (switch at row 71) | 88.00 (switch at row 71) | 93.50 (last 50 rows) | 94.25 (20 single rows) | 46.75 (switch at row 200, errors at 0.8) |
| hc2 t, floor | 13 | 13 | 86.75 (switch at row 71) | 88.50 (switch at row 71) | 92.25 (last 5 rows) | 93.50 (last 5 rows) | 54.00 (last 10 rows, errors at 0.8) |
| hc3 t, floor | 13 | 13 | 86.75 (switch at row 71) | 88.75 (switch at row 71) | 94.00 (last 50 rows) | 94.50 (20 single rows) | 56.75 (last 10 rows, errors at 0.8) |
| hc2 t, floor, prewhitened | 13 | 13 | 86.75 (switch at row 71) | 88.75 (switch at row 71) | 92.75 (last 5 rows) | 93.50 (last 5 rows) | 64.50 (last 10 rows, errors at 0.8) |

Read against the criterion, in both sets of seeds and with both learners:

- Intervals that reach 90% in each of the 14 designs with
  white errors: none.
- The estimator gives its warning in every fit of
  "switch at row 71", "switch at row 200" and "switch at row 200, errors at 0.8",
  which are 4,800 fits, and in no fit of the other 15
  designs. Intervals that reach 90% in each of the 12 designs
  with white errors that have no warning:
  "hc2 t, no lags", "hc3 t, no lags", "hc2 t, floor", "hc3 t, floor" and "hc2 t, floor, prewhitened".
- Intervals that reach 90% in each of the 4 designs with
  persistent errors: none. In "last 10 rows, errors at 0.8" no interval
  covers more than 64.75%.

A coverage within two Monte Carlo errors of 90%, which is 3 points here, is not
told apart from 90% by 400 fits. The counts of the first
two columns turn on such designs.

### Every design

"Count" is the median of that signal over the fits, and "Warned" the share of fits with the
estimator's warning. The other columns are coverage in percent. The default learner of 1.2.0,
second set of seeds:

| Design | Count | Warned, % | Default | Prewhitened | Floor | hc2 t, lags | hc2 t, no lags | hc2 t, floor | hc3 t, floor | hc2 t, floor, prewhitened |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| one treated row | 1.0 | 0 | 11.00 | 10.75 | 11.50 | 96.25 | 96.75 | 96.75 | 100.00 | 96.75 |
| last 2 rows | 2.0 | 0 | 27.50 | 26.50 | 60.75 | 85.75 | 95.00 | 95.00 | 96.00 | 95.00 |
| 3 single rows | 3.1 | 0 | 76.50 | 76.50 | 76.75 | 96.75 | 96.75 | 97.00 | 98.75 | 97.00 |
| switch at row 71 | 139.9 | 100 | 85.25 | 84.75 | 88.00 | 85.25 | 87.25 | 88.25 | 88.25 | 88.50 |
| switch at row 200 | 171.1 | 100 | 88.75 | 89.00 | 91.00 | 89.25 | 89.25 | 91.25 | 91.25 | 91.50 |
| 5 single rows | 5.1 | 0 | 84.50 | 84.50 | 84.50 | 96.00 | 96.00 | 96.00 | 97.25 | 96.00 |
| 10 single rows | 10.4 | 0 | 91.00 | 91.00 | 91.00 | 96.00 | 96.25 | 96.25 | 96.50 | 96.25 |
| 20 single rows | 21.2 | 0 | 92.00 | 92.00 | 92.00 | 95.00 | 95.25 | 95.25 | 95.25 | 95.25 |
| 50 single rows | 56.6 | 0 | 95.25 | 95.25 | 95.50 | 96.25 | 96.25 | 96.50 | 96.75 | 96.50 |
| last 5 rows | 5.0 | 0 | 59.00 | 55.25 | 83.00 | 73.00 | 94.00 | 94.00 | 95.25 | 94.25 |
| last 10 rows | 10.0 | 0 | 74.50 | 73.25 | 85.75 | 80.25 | 92.25 | 92.50 | 94.00 | 93.00 |
| last 20 rows | 20.0 | 0 | 83.50 | 82.75 | 92.75 | 86.00 | 94.25 | 94.75 | 94.75 | 94.75 |
| last 50 rows | 50.0 | 0 | 89.00 | 89.25 | 94.50 | 90.50 | 93.75 | 94.75 | 95.50 | 94.50 |
| continuous treatment | 112.0 | 0 | 92.25 | 92.50 | 93.25 | 93.25 | 93.75 | 93.75 | 94.00 | 93.75 |
| last 10 rows, errors at 0.8 | 10.0 | 0 | 44.75 | 55.75 | 47.50 | 49.00 | 47.50 | 52.75 | 56.25 | 64.50 |
| 10 single rows, errors at 0.8 | 10.4 | 0 | 92.75 | 92.75 | 93.00 | 96.00 | 95.75 | 96.00 | 96.25 | 96.00 |
| switch at row 200, errors at 0.8 | 171.1 | 100 | 73.25 | 85.00 | 73.25 | 74.50 | 45.50 | 74.50 | 74.50 | 85.25 |
| continuous treatment, errors at 0.8 | 112.0 | 0 | 94.00 | 93.50 | 94.75 | 94.00 | 94.50 | 95.00 | 95.00 | 95.00 |

The default learner of 1.2.0, first set of seeds:

| Design | Count | Warned, % | Default | Prewhitened | Floor | hc2 t, lags | hc2 t, no lags | hc2 t, floor | hc3 t, floor | hc2 t, floor, prewhitened |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| one treated row | 1.0 | 0 | 10.75 | 10.75 | 10.75 | 97.00 | 97.00 | 97.00 | 100.00 | 97.00 |
| last 2 rows | 2.0 | 0 | 27.75 | 26.50 | 56.50 | 86.00 | 93.25 | 93.25 | 95.00 | 93.25 |
| 3 single rows | 3.1 | 0 | 78.25 | 78.50 | 78.75 | 96.00 | 96.25 | 96.25 | 97.50 | 96.25 |
| switch at row 71 | 140.1 | 100 | 83.00 | 83.00 | 84.00 | 83.25 | 83.50 | 84.00 | 84.00 | 84.00 |
| switch at row 200 | 171.0 | 100 | 91.50 | 91.75 | 93.25 | 91.75 | 92.75 | 93.25 | 93.50 | 93.50 |
| 5 single rows | 5.1 | 0 | 87.75 | 87.75 | 88.25 | 95.50 | 95.75 | 96.00 | 97.75 | 96.00 |
| 10 single rows | 10.4 | 0 | 90.75 | 90.75 | 91.00 | 93.50 | 93.75 | 93.75 | 95.50 | 93.75 |
| 20 single rows | 21.2 | 0 | 93.50 | 93.50 | 93.50 | 95.75 | 95.75 | 95.75 | 95.75 | 95.75 |
| 50 single rows | 56.5 | 0 | 93.00 | 93.00 | 93.50 | 93.50 | 94.00 | 94.00 | 94.25 | 94.00 |
| last 5 rows | 5.0 | 0 | 56.25 | 52.50 | 82.50 | 73.75 | 93.00 | 93.00 | 94.50 | 94.00 |
| last 10 rows | 10.0 | 0 | 73.50 | 71.75 | 89.75 | 82.50 | 95.25 | 95.25 | 96.50 | 95.25 |
| last 20 rows | 20.0 | 0 | 81.25 | 81.00 | 90.50 | 84.25 | 92.50 | 94.50 | 94.50 | 94.50 |
| last 50 rows | 50.0 | 0 | 87.75 | 87.25 | 92.00 | 89.25 | 93.50 | 94.50 | 94.50 | 94.50 |
| continuous treatment | 112.4 | 0 | 92.50 | 92.50 | 94.25 | 93.00 | 94.50 | 94.75 | 94.75 | 94.75 |
| last 10 rows, errors at 0.8 | 10.0 | 0 | 41.75 | 55.25 | 45.00 | 48.50 | 48.00 | 52.50 | 54.25 | 64.75 |
| 10 single rows, errors at 0.8 | 10.4 | 0 | 93.50 | 93.50 | 94.00 | 96.75 | 96.75 | 96.75 | 97.75 | 96.75 |
| switch at row 200, errors at 0.8 | 171.0 | 100 | 76.50 | 89.25 | 76.50 | 76.75 | 44.50 | 76.75 | 77.25 | 89.75 |
| continuous treatment, errors at 0.8 | 112.4 | 0 | 93.25 | 93.50 | 94.25 | 93.75 | 93.75 | 95.00 | 95.00 | 95.00 |

The ridge of 1.1.4, second set of seeds:

| Design | Count | Warned, % | Default | Prewhitened | Floor | hc2 t, lags | hc2 t, no lags | hc2 t, floor | hc3 t, floor | hc2 t, floor, prewhitened |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| one treated row | 1.0 | 0 | 9.75 | 9.50 | 10.25 | 94.50 | 94.75 | 94.75 | 99.50 | 94.75 |
| last 2 rows | 2.0 | 0 | 28.50 | 26.00 | 63.75 | 87.50 | 96.25 | 96.25 | 97.25 | 96.25 |
| 3 single rows | 3.1 | 0 | 74.75 | 75.00 | 75.00 | 96.00 | 95.75 | 96.25 | 98.00 | 96.25 |
| switch at row 71 | 137.0 | 100 | 85.75 | 85.25 | 88.00 | 86.50 | 88.00 | 88.50 | 88.75 | 88.75 |
| switch at row 200 | 171.0 | 100 | 89.00 | 88.75 | 91.50 | 89.25 | 90.75 | 91.75 | 91.75 | 91.50 |
| 5 single rows | 5.1 | 0 | 84.75 | 84.75 | 85.25 | 95.00 | 95.00 | 95.25 | 97.00 | 95.25 |
| 10 single rows | 10.3 | 0 | 92.00 | 92.25 | 92.75 | 95.50 | 95.75 | 95.75 | 96.25 | 95.75 |
| 20 single rows | 21.0 | 0 | 92.25 | 92.25 | 92.25 | 93.50 | 93.75 | 93.75 | 94.50 | 93.75 |
| 50 single rows | 55.4 | 0 | 94.50 | 94.50 | 95.00 | 94.75 | 95.25 | 95.50 | 96.25 | 95.50 |
| last 5 rows | 5.0 | 0 | 57.75 | 54.75 | 83.75 | 74.75 | 93.50 | 93.50 | 94.75 | 93.50 |
| last 10 rows | 10.0 | 0 | 73.50 | 72.25 | 87.00 | 79.00 | 93.25 | 93.50 | 95.00 | 94.00 |
| last 20 rows | 20.0 | 0 | 85.00 | 84.25 | 92.25 | 87.00 | 94.75 | 95.25 | 95.25 | 95.25 |
| last 50 rows | 50.0 | 0 | 91.00 | 90.00 | 94.50 | 91.75 | 94.25 | 95.25 | 95.25 | 95.25 |
| continuous treatment | 111.5 | 0 | 94.50 | 94.50 | 95.25 | 94.75 | 94.75 | 95.50 | 95.75 | 95.50 |
| last 10 rows, errors at 0.8 | 10.0 | 0 | 45.50 | 56.25 | 47.50 | 49.00 | 48.50 | 54.00 | 56.75 | 64.50 |
| 10 single rows, errors at 0.8 | 10.3 | 0 | 91.00 | 91.00 | 92.00 | 95.50 | 95.75 | 95.75 | 96.50 | 95.75 |
| switch at row 200, errors at 0.8 | 171.0 | 100 | 75.00 | 87.00 | 75.00 | 75.25 | 46.75 | 75.25 | 75.25 | 87.75 |
| continuous treatment, errors at 0.8 | 111.5 | 0 | 92.75 | 92.75 | 94.25 | 93.50 | 94.00 | 95.00 | 95.25 | 95.00 |

The ridge of 1.1.4, first set of seeds:

| Design | Count | Warned, % | Default | Prewhitened | Floor | hc2 t, lags | hc2 t, no lags | hc2 t, floor | hc3 t, floor | hc2 t, floor, prewhitened |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| one treated row | 1.0 | 0 | 7.50 | 7.50 | 7.50 | 97.00 | 97.00 | 97.00 | 100.00 | 97.00 |
| last 2 rows | 2.0 | 0 | 29.25 | 27.00 | 57.00 | 86.50 | 95.00 | 95.00 | 96.00 | 95.00 |
| 3 single rows | 3.1 | 0 | 77.75 | 77.75 | 78.00 | 96.25 | 96.50 | 96.50 | 98.00 | 96.50 |
| switch at row 71 | 137.1 | 100 | 84.25 | 84.25 | 86.25 | 85.25 | 85.75 | 86.75 | 86.75 | 86.75 |
| switch at row 200 | 170.9 | 100 | 92.50 | 92.25 | 94.50 | 92.50 | 94.50 | 95.00 | 95.00 | 95.00 |
| 5 single rows | 5.1 | 0 | 87.75 | 87.75 | 88.00 | 95.50 | 95.50 | 95.50 | 96.50 | 95.50 |
| 10 single rows | 10.3 | 0 | 91.50 | 91.50 | 91.75 | 95.00 | 94.50 | 95.00 | 95.00 | 95.00 |
| 20 single rows | 21.0 | 0 | 93.50 | 93.50 | 93.75 | 95.00 | 95.00 | 95.00 | 95.50 | 95.00 |
| 50 single rows | 55.4 | 0 | 94.25 | 94.25 | 94.75 | 95.00 | 95.00 | 95.00 | 95.00 | 95.00 |
| last 5 rows | 5.0 | 0 | 56.75 | 56.50 | 80.75 | 74.25 | 92.25 | 92.25 | 95.00 | 92.75 |
| last 10 rows | 10.0 | 0 | 74.00 | 72.00 | 90.00 | 81.50 | 95.25 | 95.25 | 95.50 | 95.25 |
| last 20 rows | 20.0 | 0 | 80.75 | 81.25 | 92.25 | 84.25 | 94.00 | 95.00 | 95.50 | 95.00 |
| last 50 rows | 50.0 | 0 | 88.00 | 87.75 | 93.00 | 89.75 | 93.50 | 94.00 | 94.00 | 94.00 |
| continuous treatment | 112.5 | 0 | 93.50 | 93.25 | 95.25 | 94.25 | 95.25 | 95.25 | 95.50 | 95.25 |
| last 10 rows, errors at 0.8 | 10.0 | 0 | 42.00 | 55.25 | 45.50 | 49.25 | 46.75 | 51.25 | 53.75 | 62.25 |
| 10 single rows, errors at 0.8 | 10.3 | 0 | 93.50 | 93.50 | 93.75 | 96.75 | 97.75 | 97.75 | 98.50 | 97.75 |
| switch at row 200, errors at 0.8 | 170.9 | 100 | 76.75 | 90.50 | 76.75 | 77.00 | 43.25 | 77.00 | 77.25 | 91.00 |
| continuous treatment, errors at 0.8 | 112.5 | 0 | 95.00 | 95.25 | 95.75 | 95.50 | 95.50 | 96.00 | 96.00 | 96.00 |

### Do the signals order the designs?

Spearman's rank correlation of each signal with the coverage of the default interval, across
designs. It is 1 when a signal orders the designs as the coverage does.

| Learner | Designs | Count | Centred count | Rows off the mode |
|---|---|---:|---:|---:|
| default learner of 1.2.0 | the 5 designs of the issue, first set | 1.000 | 1.000 | 0.564 |
| default learner of 1.2.0 | the 5 designs of the issue, second set | 1.000 | 1.000 | 0.564 |
| default learner of 1.2.0 | the 14 designs with white errors, first set | 0.757 | 0.757 | 0.739 |
| default learner of 1.2.0 | the 14 designs with white errors, second set | 0.776 | 0.776 | 0.732 |
| ridge of 1.1.4 | the 5 designs of the issue, first set | 1.000 | 1.000 | 0.564 |
| ridge of 1.1.4 | the 5 designs of the issue, second set | 1.000 | 1.000 | 0.564 |
| ridge of 1.1.4 | the 14 designs with white errors, first set | 0.783 | 0.783 | 0.771 |
| ridge of 1.1.4 | the 14 designs with white errors, second set | 0.792 | 0.792 | 0.756 |

On the five designs of the issue the two counts order the designs exactly as the coverage does,
and the rows off the mode do not. On the 14 designs with white errors no
signal does. Two things break the order. First, as many treated rows cover differently as single
rows and as the last rows of the series. The single rows have the higher coverage in every row
of this table, and a count that is larger by 13% at most:

| Learner | Treated rows | Single rows: first set, % | second set, % | Last rows: first set, % | second set, % |
|---|---:|---:|---:|---:|---:|
| default learner of 1.2.0 | 5 | 87.75 | 84.50 | 56.25 | 59.00 |
| default learner of 1.2.0 | 10 | 90.75 | 91.00 | 73.50 | 74.50 |
| default learner of 1.2.0 | 20 | 93.50 | 92.00 | 81.25 | 83.50 |
| default learner of 1.2.0 | 50 | 93.00 | 95.25 | 87.75 | 89.00 |
| ridge of 1.1.4 | 5 | 87.75 | 84.75 | 56.75 | 57.75 |
| ridge of 1.1.4 | 10 | 91.50 | 92.00 | 74.00 | 73.50 |
| ridge of 1.1.4 | 20 | 93.50 | 92.25 | 80.75 | 85.00 |
| ridge of 1.1.4 | 50 | 94.25 | 94.50 | 88.00 | 91.00 |

Second, "switch at row 71" has a median count of 137 to 140 and its default
interval covers less than that of "10 single rows", whose count is near 10. The estimator's
warning is given there in every fit.

An exact agreement of two orders across 14 designs is more than
400 fits can show, because several designs differ by less than their Monte
Carlo error.

### What each threshold would leave

Second set of seeds, the designs with white errors. A fit keeps its interval when its signal is
at least the threshold. A design is below a threshold when fewer than half of its fits keep
theirs. "Designs split" counts the designs in which some fits keep the interval and others lose
it. "Lowest above" is the lowest coverage among the designs that are not below, over the fits
that keep their interval, first for the default interval and then for `hc2 t, floor`. The default
learner of 1.2.0:

| Signal | Threshold | Designs below | Designs split | Lowest above, default, % | Lowest above, hc2 t, floor, % |
|---|---:|---:|---:|---:|---:|
| count | 5 | 3 | 0 | 59.00 (last 5 rows) | 88.25 (switch at row 71) |
| count | 10 | 5 | 0 | 74.50 (last 10 rows) | 88.25 (switch at row 71) |
| count | 20 | 7 | 0 | 83.50 (last 20 rows) | 88.25 (switch at row 71) |
| count | 30 | 9 | 0 | 85.25 (switch at row 71) | 88.25 (switch at row 71) |
| centred count | 5 | 3 | 0 | 59.00 (last 5 rows) | 88.25 (switch at row 71) |
| centred count | 10 | 5 | 0 | 74.50 (last 10 rows) | 88.25 (switch at row 71) |
| centred count | 20 | 7 | 0 | 83.50 (last 20 rows) | 88.25 (switch at row 71) |
| centred count | 30 | 9 | 0 | 85.25 (switch at row 71) | 88.25 (switch at row 71) |
| rows off the mode | 5 | 4 | 0 | 59.00 (last 5 rows) | 91.25 (switch at row 200) |
| rows off the mode | 10 | 6 | 0 | 74.50 (last 10 rows) | 91.25 (switch at row 200) |
| rows off the mode | 20 | 8 | 0 | 83.50 (last 20 rows) | 91.25 (switch at row 200) |
| rows off the mode | 30 | 10 | 0 | 88.75 (switch at row 200) | 91.25 (switch at row 200) |

The ridge of 1.1.4:

| Signal | Threshold | Designs below | Designs split | Lowest above, default, % | Lowest above, hc2 t, floor, % |
|---|---:|---:|---:|---:|---:|
| count | 5 | 3 | 0 | 57.75 (last 5 rows) | 88.50 (switch at row 71) |
| count | 10 | 5 | 0 | 73.50 (last 10 rows) | 88.50 (switch at row 71) |
| count | 20 | 7 | 0 | 85.00 (last 20 rows) | 88.50 (switch at row 71) |
| count | 30 | 9 | 0 | 85.75 (switch at row 71) | 88.50 (switch at row 71) |
| centred count | 5 | 3 | 0 | 57.75 (last 5 rows) | 88.50 (switch at row 71) |
| centred count | 10 | 5 | 0 | 73.50 (last 10 rows) | 88.50 (switch at row 71) |
| centred count | 20 | 7 | 0 | 85.00 (last 20 rows) | 88.50 (switch at row 71) |
| centred count | 30 | 9 | 0 | 85.75 (switch at row 71) | 88.50 (switch at row 71) |
| rows off the mode | 5 | 4 | 0 | 57.75 (last 5 rows) | 91.75 (switch at row 200) |
| rows off the mode | 10 | 6 | 0 | 73.50 (last 10 rows) | 91.75 (switch at row 200) |
| rows off the mode | 20 | 8 | 0 | 85.00 (last 20 rows) | 91.75 (switch at row 200) |
| rows off the mode | 30 | 10 | 0 | 89.00 (switch at row 200) | 91.75 (switch at row 200) |

No design is split, because the treatment patterns are fixed: a threshold acts on whole designs
here. A design with exactly 5, 10 or 20 treated rows is kept by a threshold of that number, by
the rule "at least". With the default interval the lowest coverage above a threshold is below
90% for every signal and threshold. With `hc2 t, floor` and either count, the
lowest coverage above a threshold is that of "switch at row 71" at every threshold: its count is
far above 30, so no threshold on a count removes it. The rows off the mode put that design below
every threshold: of its scored rows, 1 is untreated in every fit.
The lowest coverage above is then that of "switch at row 200".

### What the intervals cost in width

Second set of seeds. Median half-width of four intervals, beside the spread of the estimates. An
interval that covers at its nominal level has a half-width near 1.96 times the spread when its
degrees of freedom are many. With one or two treated rows the t critical value has about one
degree of freedom, and it is 12.7 for one degree where the normal value is 1.96. The default
learner of 1.2.0:

| Design | Spread | 1.96 x spread | Default | Floor | hc2 t, no lags | hc2 t, floor | Degrees of freedom, hc2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| one treated row | 0.934 | 1.831 | 0.133 | 0.137 | 8.489 | 8.489 | 1.0 |
| last 2 rows | 0.736 | 1.442 | 0.246 | 0.651 | 5.972 | 5.972 | 1.0 |
| 3 single rows | 0.583 | 1.142 | 0.784 | 0.787 | 1.964 | 1.973 | 2.1 |
| switch at row 71 | 0.140 | 0.275 | 0.193 | 0.202 | 0.201 | 0.205 | 138.9 |
| switch at row 200 | 0.107 | 0.210 | 0.174 | 0.181 | 0.177 | 0.182 | 170.1 |
| 5 single rows | 0.469 | 0.920 | 0.752 | 0.755 | 1.171 | 1.175 | 4.1 |
| 10 single rows | 0.322 | 0.632 | 0.565 | 0.570 | 0.686 | 0.688 | 9.4 |
| 20 single rows | 0.231 | 0.452 | 0.434 | 0.438 | 0.475 | 0.476 | 20.2 |
| 50 single rows | 0.153 | 0.300 | 0.291 | 0.297 | 0.303 | 0.307 | 55.6 |
| last 5 rows | 0.472 | 0.926 | 0.357 | 0.750 | 1.188 | 1.188 | 4.0 |
| last 10 rows | 0.335 | 0.656 | 0.387 | 0.589 | 0.711 | 0.716 | 9.0 |
| last 20 rows | 0.237 | 0.465 | 0.337 | 0.443 | 0.467 | 0.486 | 19.0 |
| last 50 rows | 0.145 | 0.285 | 0.252 | 0.281 | 0.286 | 0.292 | 49.0 |
| continuous treatment | 0.059 | 0.115 | 0.108 | 0.111 | 0.110 | 0.113 | 111.0 |
| last 10 rows, errors at 0.8 | 0.751 | 1.472 | 0.409 | 0.445 | 0.488 | 0.542 | 9.0 |
| 10 single rows, errors at 0.8 | 0.316 | 0.618 | 0.580 | 0.602 | 0.726 | 0.726 | 9.4 |
| switch at row 200, errors at 0.8 | 0.308 | 0.603 | 0.358 | 0.358 | 0.175 | 0.362 | 170.1 |
| continuous treatment, errors at 0.8 | 0.061 | 0.120 | 0.110 | 0.115 | 0.113 | 0.117 | 111.0 |

The ridge of 1.1.4:

| Design | Spread | 1.96 x spread | Default | Floor | hc2 t, no lags | hc2 t, floor | Degrees of freedom, hc2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| one treated row | 0.927 | 1.817 | 0.092 | 0.096 | 8.344 | 8.344 | 1.0 |
| last 2 rows | 0.738 | 1.447 | 0.250 | 0.661 | 6.063 | 6.063 | 1.0 |
| 3 single rows | 0.577 | 1.131 | 0.762 | 0.766 | 1.955 | 1.960 | 2.1 |
| switch at row 71 | 0.137 | 0.268 | 0.192 | 0.202 | 0.200 | 0.204 | 136.0 |
| switch at row 200 | 0.104 | 0.203 | 0.173 | 0.179 | 0.175 | 0.180 | 170.0 |
| 5 single rows | 0.463 | 0.908 | 0.740 | 0.747 | 1.167 | 1.170 | 4.1 |
| 10 single rows | 0.316 | 0.620 | 0.558 | 0.563 | 0.675 | 0.680 | 9.3 |
| 20 single rows | 0.227 | 0.445 | 0.431 | 0.436 | 0.474 | 0.475 | 20.0 |
| 50 single rows | 0.153 | 0.300 | 0.290 | 0.294 | 0.302 | 0.303 | 54.4 |
| last 5 rows | 0.467 | 0.915 | 0.354 | 0.750 | 1.188 | 1.188 | 4.0 |
| last 10 rows | 0.330 | 0.647 | 0.380 | 0.587 | 0.708 | 0.714 | 9.0 |
| last 20 rows | 0.234 | 0.458 | 0.337 | 0.436 | 0.467 | 0.478 | 19.0 |
| last 50 rows | 0.142 | 0.278 | 0.251 | 0.279 | 0.283 | 0.289 | 49.0 |
| continuous treatment | 0.057 | 0.111 | 0.106 | 0.110 | 0.109 | 0.111 | 110.5 |
| last 10 rows, errors at 0.8 | 0.749 | 1.468 | 0.401 | 0.431 | 0.483 | 0.525 | 9.0 |
| 10 single rows, errors at 0.8 | 0.309 | 0.606 | 0.568 | 0.596 | 0.720 | 0.720 | 9.3 |
| switch at row 200, errors at 0.8 | 0.304 | 0.597 | 0.361 | 0.361 | 0.173 | 0.364 | 170.0 |
| continuous treatment, errors at 0.8 | 0.059 | 0.116 | 0.108 | 0.113 | 0.111 | 0.115 | 110.5 |

## Limits

- Both measurements are exploratory, and no decision rule was registered. In measurement A the
  arms were listed before the run. In measurement B what the second run added was chosen after
  the first run had been seen; only its second set of seeds was untouched by that choice.
- Measurement A has one generator: linear, with normal errors, and without feedback from the
  outcome to the treatment. Both regressions are linear in the controls there, so the comparison
  with the ridge of 1.1.4 is made where a ridge is the correctly specified learner. One lag of
  every variable makes its errors white, which no set of lags does in general.
- In measurement A two learners meet in arms that differ in nothing else, but a learner is
  several things at once. The ridge of 1.1.4 does not standardize the controls and has a fixed
  penalty. The default learner of 1.2.0 standardizes them, chooses its penalty and adds boosted
  trees. The forest of 1.1.4 was fitted in one arm.
- In measurement A white errors and errors at 0.8 have 500 rows only, and the fold layouts
  differ in three things at once, which the section on the layouts names.
- The treatment patterns of measurement B are fixed, not drawn. Its designs share their seeds:
  one seed gives the same controls and the same innovations of the error in every design. And
  the designs whose last 2, 5, 10, 20 and 50 rows are treated lie inside one another. So the
  designs are not independent readings, and a count of designs says less than the same count of
  independent designs would.
- Measurement B has persistent errors in 4 designs, at one coefficient.
- The degrees of freedom of the t critical values assume normal errors of equal variance that
  do not depend on one another.
- Why an interval is too short is measured in one case only: the kernel's lags where the treated
  rows are neighbours. For "switch at row 71" the page states what the fits show and no cause.

## Run again

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 DML_N_JOBS=1
# From the stored fits: print the tables, write this page, run the checks.
venv/bin/python docs/audits/2026-12-27_default_candidates/tables.py
venv/bin/python docs/audits/2026-12-27_default_candidates/tables.py --write
venv/bin/python -m pytest test/validation/test_default_candidates.py --no-cov -q
# The fits themselves, into a folder of your own. The stored runs took 17 minutes
# and 64 seconds on 16 processes.
venv/bin/python docs/audits/2026-12-27_default_candidates/interval_candidates.py \
    --output /tmp/default_candidates --workers 16     # 112,000 fits
venv/bin/python docs/audits/2026-12-27_default_candidates/few_treated_rows.py \
    --output /tmp/default_candidates --workers 16     # 28,800 fits
```
