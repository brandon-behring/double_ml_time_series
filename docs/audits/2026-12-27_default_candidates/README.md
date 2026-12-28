# Candidates for two repairs: the too-short interval (#54) and few treated rows (#81)

Two exploratory measurements of 2026-12-27, made on the branch that changes the default learner
(#51). They fix no default and no printed number. Where a default is to change, a study with a
rule fixed in advance and seeds of its own follows. The tables are the ground on which the owner
decides what the two repairs are.

On this page "the default learner of 1.2.0" is `"ridge_boosting"` as the branch builds it at the
commit that the run records name, and "of 1.1.4" names a learner as release 1.1.4 built it. The
run records give the package version as 1.1.4, because the branch has not changed it yet.

| File | What it is |
|---|---|
| `interval_candidates.py` | Driver of measurement A |
| `interval_draws.csv.gz` | Measurement A, one row for each fit (112,000 rows) |
| `interval_summary.csv` | Measurement A, one row for each cell and arm |
| `interval_references.csv` | The rows of measurement A that repeat a design of the mathematical review |
| `interval_run.json` | Commit, versions, seeds, time and warnings of the run of measurement A |
| `few_treated_rows.py` | Driver of measurement B |
| `few_rows_draws.csv.gz` | Measurement B, one row for each fit (11,200 rows) |
| `few_rows_summary.csv` | Measurement B, one row for each design and learner |
| `few_rows_thresholds.csv` | Measurement B, what each threshold of each signal would leave |
| `few_rows_run.json` | Commit, versions, time and warnings of the run of measurement B |
| `tables.py` | Prints every table and every list of findings of this page from the stored files |

`test/validation/test_default_candidates.py` checks that the intervals of both drivers are those
of `TemporalPLRDML`, that the adjusted intervals follow their formulas, that the stored summaries
follow from the stored fits, that the first fits of two cells of each measurement replay, and
that every table and every list of findings of this page is what `tables.py` prints.

## Measurement A: the interval of `TemporalPLRDML` on persistent series (#54)

### What was measured

`TemporalPLRDML` is fitted to simulated series whose slope is 2. Each fit gives two 95% intervals
from its scores. The default one uses the Newey-West standard error with Bartlett weights and
`floor(m^(1/3))` lags for `m` scored rows, and a normal critical value. The prewhitened one is
what `hac_prewhiten=True` returns. A table entry is the share of 1,000 series whose interval
covers 2. Its Monte Carlo error is 0.7 points at 95%, 0.9 points at 90% and 1.5 points at 65%.
Every arm of a cell is fitted to the same 1,000 series, so the difference of two arms has a
smaller error than two independent shares have; the findings state it.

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
  learner trained on all earlier rows, and the first sixth of the rows only trains (85 of 500).
  `two-sided` trains on the rows before and after a block and scores every row. Five folds each.
  Forward folds have no gap. Two-sided folds leave out of training, on each side of a block, as
  many rows as the longest lag among the controls: one row, or none with the current controls.
- **Learners.** The default learner of 1.2.0 in every arm. The ridge of 1.1.4,
  `Ridge(alpha=1.0)` on the controls as given, in every arm: it links this page to the stored
  figures of the review. The forest of 1.1.4, which was the default learner then, in the one arm
  that keeps every default.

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

"Default arm" is the arm of the table above. "All lags" adds one lag of the outcome and of the
controls.

| Data | Rows | Default arm: default, % | prewhitened, % | Two-sided folds: default, % | prewhitened, % | All lags: default, % | prewhitened, % | All lags, two-sided: default, % | prewhitened, % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| white errors | 500 | 92.7 | 92.7 | 92.0 | 91.9 | 92.5 | 92.5 | 91.3 | 91.2 |
| errors at 0.8 | 500 | 89.1 | 90.0 | 89.0 | 89.4 | 90.8 | 90.7 | 92.1 | 92.2 |
| errors at 0.95 | 200 | 71.3 | 72.3 | 71.6 | 72.0 | 75.5 | 76.0 | 89.6 | 89.6 |
| errors at 0.95 | 500 | 76.9 | 77.3 | 78.0 | 78.3 | 83.0 | 83.3 | 91.9 | 91.8 |
| errors at 0.95 | 1000 | 83.4 | 83.8 | 84.0 | 84.1 | 88.1 | 88.1 | 92.5 | 92.5 |
| errors and controls at 0.95 | 200 | 68.1 | 72.2 | 68.4 | 70.4 | 68.7 | 70.7 | 88.5 | 88.7 |
| errors and controls at 0.95 | 500 | 72.0 | 73.5 | 74.5 | 75.0 | 74.8 | 75.1 | 89.5 | 89.4 |
| errors and controls at 0.95 | 1000 | 78.4 | 79.4 | 80.9 | 81.4 | 88.5 | 88.5 | 92.4 | 92.5 |

What the fits show:

- **White errors.** The default interval covers 91.3% to 92.7% in the six arms.
- **Errors at 0.95, every default kept.** The default interval covers 68.1% to 83.4% in the six
  cells. Each candidate below is compared with this arm on the same series.
- **The prewhitened interval, nothing else changed.** The coverage changes by +0.4 to +4.1 points
  (Monte Carlo errors 0.2 to 0.6 points; 6 of 6 exceed two errors).
- **Two-sided folds, nothing else changed.** The coverage changes by +0.3 to +2.5 points (Monte
  Carlo errors 1.1 to 1.7 points; 0 of 6 exceed two errors).
- **One lag of the outcome and of the controls, forward folds.** The coverage changes by +0.6 to
  +10.1 points (Monte Carlo errors 1.5 to 1.9 points; 4 of 6 exceed two errors).
- **One lag of the outcome and of the controls, two-sided folds.** The coverage changes by +9.1 to
  +20.4 points (Monte Carlo errors 1.4 to 1.8 points; 6 of 6 exceed two errors). The interval
  covers 88.5% to 92.5%, and the spread of the estimates is 5.1 to 6.8 times smaller than in the
  default arm.
- **Errors at 0.8.** The default arm covers 89.1%, and one lag of the outcome and of the controls
  with two-sided folds 92.1%.
- **The current controls only, forward folds** (not the default). The prewhitened interval differs
  from the default interval of the same fits by +11.2 to +18.0 points (Monte Carlo errors 1.0 to
  1.2 points; 6 of 6 exceed two errors). The mean first-order autocorrelation of the scores is
  0.76 to 0.83 there, and 0.14 to 0.43 in the default arm.
- **The forest of 1.1.4 in the default arm.** Its coverage differs from that of the default
  learner of 1.2.0 by -6.9 to -2.6 points (Monte Carlo errors 1.1 to 2.0 points; 4 of 6 exceed two
  errors). Its bias lies between -0.053 and +0.054, and that of the default learner of 1.2.0
  between -0.031 and 0.000.
- **The ridge of 1.1.4 with the lags and two-sided folds, all eight cells.** The coverage of the
  default learner of 1.2.0 differs from the ridge's by -2.7 to -0.8 points (Monte Carlo errors 0.6
  to 1.0 points; 5 of 8 exceed two errors). Its bias lies between -0.020 and -0.008, with a Monte
  Carlo error of 0.001 to 0.003, and the ridge's between -0.003 and 0.000.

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
| errors at 0.95 | 200 | current | two-sided | -0.007 | 0.335 | 0.41 | 56.5 | 67.9 | +0.74 |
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
replications and `refute_f3` with 1,000). The last column is the difference in units of its
Monte Carlo error, which combines both studies. The driver stops if one exceeds 3.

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

### What was measured

The data are those of the issue: 400 rows, slope 2, two white controls, white errors, the seeds 0
to 399, and `TemporalPLRDML` with `n_lags=0` and its default folds, which score the rows 70 to
399. A table entry is a share of 400 fits; its Monte Carlo error is 1.1 points at 95%, 1.5 points
at 90% and 2.5 points at 50%. Coverage is printed as the issue prints it, as a proportion with
three decimals.

Designs, signals, responses and criteria were written in the driver before its first run:

- **Designs.** The five of the issue. Eight more with 5, 10, 20 and 50 treated rows, each count
  as single rows spread over the scored rows and as the last rows of the series. One reference
  with a continuous treatment. The plan of the measurement named the four counts and not where
  the rows lie, so each count has both layouts.
- **Signals**, each a count of rows that a fit can compute from what it has. "Count" is
  `(sum v^2)^2 / sum v^4` of the treatment residual `v` on the scored rows. "Centred count" is the
  same after subtracting the mean of `v`. "Rows off the mode" is the number of scored rows whose
  treatment is not the commonest value; the plan did not list it, and the issue names it.
- **Responses.** A notice only. No interval below a threshold of 5, 10, 20 or 30. An interval
  from scores adjusted for leverage: `hc2` divides each score by `sqrt(1 - h)` and `hc3` by
  `1 - h`, where `h = v^2 / sum v^2`; each with the normal critical value and with a t critical
  value whose degrees of freedom match the first two moments of the variance estimate without
  lags under normal errors of equal variance.
- **Criteria.** A signal must order the designs as the coverage does. A threshold must leave at
  least 90% coverage in every design above it. An adjusted interval must reach 90% in every
  design.

With the ridge of 1.1.4 the five designs of the issue give the four figures that the issue prints
for each, to the third decimal. The driver stops if they do not.

### The criteria applied

No candidate meets its criterion, with either learner.

The default learner of 1.2.0:

- **Order.** Spearman's rank correlation of a signal with the coverage of the default interval
  across the 14 designs is 0.76 for the count, 0.76 for the centred count, 0.74 for the rows off
  the mode. It is 1 when a signal orders the designs as the coverage does. "switch at row 71 (1
  untreated scored row)" has a count of 140.1 and covers 0.830. The designs whose treated rows are
  the last rows cover, against as many single rows: 0.562 against 0.877 with 5 rows, 0.735 against
  0.907 with 10 rows, 0.812 against 0.935 with 20 rows, 0.877 against 0.930 with 50 rows.
- **Thresholds.** 0 of 12 thresholds leave at least 0.900 in every design above them. The one that
  leaves most is 30 for the rows off the mode: 0.877, in "last 50 rows".
- **Adjusted intervals.** Designs of 14 with a coverage of at least 0.900: the default interval 5,
  hc2 normal 6, hc2 t 8, hc3 normal 7, hc3 t 8. With hc2 and the t critical value the coverage is
  0.935 to 0.970 in the 6 designs with single treated rows, 0.738 to 0.892 in the 5 designs whose
  treated rows are the last rows, and 0.833 in "switch at row 71 (1 untreated scored row)", where
  the largest leverage of a row is 0.010 and the default interval covers 0.830.

The ridge of 1.1.4:

- **Order.** Spearman's rank correlation of a signal with the coverage of the default interval
  across the 14 designs is 0.78 for the count, 0.78 for the centred count, 0.77 for the rows off
  the mode. It is 1 when a signal orders the designs as the coverage does. "switch at row 71 (1
  untreated scored row)" has a count of 137.1 and covers 0.843. The designs whose treated rows are
  the last rows cover, against as many single rows: 0.568 against 0.877 with 5 rows, 0.740 against
  0.915 with 10 rows, 0.807 against 0.935 with 20 rows, 0.880 against 0.943 with 50 rows.
- **Thresholds.** 0 of 12 thresholds leave at least 0.900 in every design above them. The one that
  leaves most is 30 for the rows off the mode: 0.880, in "last 50 rows".
- **Adjusted intervals.** Designs of 14 with a coverage of at least 0.900: the default interval 5,
  hc2 normal 5, hc2 t 8, hc3 normal 7, hc3 t 10. With hc2 and the t critical value the coverage is
  0.950 to 0.970 in the 6 designs with single treated rows, 0.743 to 0.897 in the 5 designs whose
  treated rows are the last rows, and 0.853 in "switch at row 71 (1 untreated scored row)", where
  the largest leverage of a row is 0.010 and the default interval covers 0.843.

### Every design, with the default learner of 1.2.0

"Default" and the last four columns are the coverage of the default interval and of the four
adjusted ones. The three signals are medians over the 400 fits.

| Design | Spread | Mean SE | Default | Count | Centred count | Rows off the mode | hc2 normal | hc2 t | hc3 normal | hc3 t |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| one treated row | 0.988 | 0.074 | 0.107 | 1.0 | 1.0 | 1 | 0.710 | 0.970 | 0.983 | 1.000 |
| switch at row 398 (2 treated rows) | 0.706 | 0.150 | 0.278 | 2.0 | 2.0 | 2 | 0.385 | 0.860 | 0.480 | 0.895 |
| three treated rows | 0.566 | 0.429 | 0.782 | 3.1 | 3.1 | 3 | 0.833 | 0.960 | 0.863 | 0.975 |
| switch at row 71 (1 untreated scored row) | 0.141 | 0.100 | 0.830 | 140.1 | 139.3 | 1 | 0.833 | 0.833 | 0.833 | 0.833 |
| switch at row 200 | 0.101 | 0.088 | 0.915 | 171.0 | 245.3 | 130 | 0.915 | 0.917 | 0.915 | 0.920 |
| 5 single rows | 0.438 | 0.393 | 0.877 | 5.1 | 5.3 | 5 | 0.900 | 0.955 | 0.925 | 0.978 |
| 10 single rows | 0.338 | 0.300 | 0.907 | 10.4 | 10.9 | 10 | 0.912 | 0.935 | 0.930 | 0.948 |
| 20 single rows | 0.227 | 0.226 | 0.935 | 21.2 | 23.3 | 20 | 0.940 | 0.958 | 0.945 | 0.958 |
| 50 single rows | 0.157 | 0.151 | 0.930 | 56.5 | 70.7 | 50 | 0.932 | 0.935 | 0.935 | 0.938 |
| last 5 rows | 0.478 | 0.198 | 0.562 | 5.0 | 5.2 | 5 | 0.595 | 0.738 | 0.650 | 0.782 |
| last 10 rows | 0.339 | 0.212 | 0.735 | 10.0 | 10.6 | 10 | 0.762 | 0.825 | 0.785 | 0.833 |
| last 20 rows | 0.250 | 0.183 | 0.812 | 20.0 | 22.7 | 20 | 0.828 | 0.843 | 0.833 | 0.858 |
| last 50 rows | 0.158 | 0.131 | 0.877 | 50.0 | 69.1 | 50 | 0.877 | 0.892 | 0.882 | 0.895 |
| continuous treatment | 0.058 | 0.055 | 0.925 | 112.4 | 112.5 | 329 | 0.925 | 0.930 | 0.927 | 0.930 |

### Every design, with the ridge of 1.1.4

| Design | Spread | Mean SE | Default | Count | Centred count | Rows off the mode | hc2 normal | hc2 t | hc3 normal | hc3 t |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| one treated row | 0.970 | 0.056 | 0.075 | 1.0 | 1.0 | 1 | 0.755 | 0.970 | 0.995 | 1.000 |
| switch at row 398 (2 treated rows) | 0.697 | 0.149 | 0.292 | 2.0 | 2.0 | 2 | 0.380 | 0.865 | 0.492 | 0.902 |
| three treated rows | 0.546 | 0.425 | 0.777 | 3.1 | 3.1 | 3 | 0.840 | 0.963 | 0.880 | 0.980 |
| switch at row 71 (1 untreated scored row) | 0.139 | 0.100 | 0.843 | 137.1 | 128.4 | 1 | 0.843 | 0.853 | 0.843 | 0.853 |
| switch at row 200 | 0.097 | 0.087 | 0.925 | 170.9 | 241.4 | 130 | 0.925 | 0.925 | 0.925 | 0.925 |
| 5 single rows | 0.434 | 0.386 | 0.877 | 5.1 | 5.2 | 5 | 0.897 | 0.955 | 0.920 | 0.965 |
| 10 single rows | 0.322 | 0.297 | 0.915 | 10.3 | 10.8 | 10 | 0.927 | 0.950 | 0.938 | 0.950 |
| 20 single rows | 0.224 | 0.223 | 0.935 | 21.0 | 23.0 | 20 | 0.938 | 0.950 | 0.945 | 0.953 |
| 50 single rows | 0.152 | 0.149 | 0.943 | 55.4 | 70.0 | 50 | 0.945 | 0.950 | 0.948 | 0.950 |
| last 5 rows | 0.473 | 0.196 | 0.568 | 5.0 | 5.2 | 5 | 0.623 | 0.743 | 0.662 | 0.775 |
| last 10 rows | 0.335 | 0.209 | 0.740 | 10.0 | 10.6 | 10 | 0.748 | 0.815 | 0.777 | 0.850 |
| last 20 rows | 0.245 | 0.181 | 0.807 | 20.0 | 22.7 | 20 | 0.810 | 0.843 | 0.820 | 0.848 |
| last 50 rows | 0.154 | 0.130 | 0.880 | 50.0 | 69.1 | 50 | 0.882 | 0.897 | 0.892 | 0.900 |
| continuous treatment | 0.056 | 0.054 | 0.935 | 112.5 | 112.4 | 329 | 0.938 | 0.943 | 0.938 | 0.943 |

### What each threshold would leave

A fit loses its interval when its signal is below the threshold. A design is among the "designs
below" when more than half of its fits lose theirs. "Lowest coverage above" is the lowest
coverage of the default interval among the other designs, over the fits that keep it. The default
learner of 1.2.0:

| Signal | Threshold | Designs below | Designs above | Lowest coverage above | In the design |
|---|---:|---:|---:|---:|---:|
| count | 5 | 3 | 11 | 0.562 | last 5 rows |
| count | 10 | 5 | 9 | 0.735 | last 10 rows |
| count | 20 | 7 | 7 | 0.812 | last 20 rows |
| count | 30 | 9 | 5 | 0.830 | switch at row 71 (1 untreated scored row) |
| centred count | 5 | 3 | 11 | 0.562 | last 5 rows |
| centred count | 10 | 5 | 9 | 0.735 | last 10 rows |
| centred count | 20 | 7 | 7 | 0.812 | last 20 rows |
| centred count | 30 | 9 | 5 | 0.830 | switch at row 71 (1 untreated scored row) |
| rows off the mode | 5 | 4 | 10 | 0.562 | last 5 rows |
| rows off the mode | 10 | 6 | 8 | 0.735 | last 10 rows |
| rows off the mode | 20 | 8 | 6 | 0.812 | last 20 rows |
| rows off the mode | 30 | 10 | 4 | 0.877 | last 50 rows |

The ridge of 1.1.4:

| Signal | Threshold | Designs below | Designs above | Lowest coverage above | In the design |
|---|---:|---:|---:|---:|---:|
| count | 5 | 3 | 11 | 0.568 | last 5 rows |
| count | 10 | 5 | 9 | 0.740 | last 10 rows |
| count | 20 | 7 | 7 | 0.807 | last 20 rows |
| count | 30 | 9 | 5 | 0.843 | switch at row 71 (1 untreated scored row) |
| centred count | 5 | 3 | 11 | 0.568 | last 5 rows |
| centred count | 10 | 5 | 9 | 0.740 | last 10 rows |
| centred count | 20 | 7 | 7 | 0.807 | last 20 rows |
| centred count | 30 | 9 | 5 | 0.843 | switch at row 71 (1 untreated scored row) |
| rows off the mode | 5 | 4 | 10 | 0.568 | last 5 rows |
| rows off the mode | 10 | 6 | 8 | 0.740 | last 10 rows |
| rows off the mode | 20 | 8 | 6 | 0.807 | last 20 rows |
| rows off the mode | 30 | 10 | 4 | 0.880 | last 50 rows |

### What the adjusted intervals cost in width

Median half-width of each interval, beside the spread of the estimates. An interval that covers
at its nominal level has a half-width near twice the spread when its degrees of freedom are many.
The default learner of 1.2.0:

| Design | Spread | Default | hc2 t | hc3 t | Degrees of freedom, hc2 |
|---|---:|---:|---:|---:|---:|
| one treated row | 0.988 | 0.13 | 8.50 | 166.01 | 1.0 |
| switch at row 398 (2 treated rows) | 0.706 | 0.26 | 2.37 | 3.35 | 1.0 |
| three treated rows | 0.566 | 0.76 | 1.90 | 2.34 | 2.1 |
| switch at row 71 (1 untreated scored row) | 0.141 | 0.19 | 0.20 | 0.20 | 139.1 |
| switch at row 200 | 0.101 | 0.17 | 0.17 | 0.17 | 170.0 |
| 5 single rows | 0.438 | 0.75 | 1.16 | 1.30 | 4.1 |
| 10 single rows | 0.338 | 0.58 | 0.70 | 0.74 | 9.4 |
| 20 single rows | 0.227 | 0.44 | 0.48 | 0.49 | 20.2 |
| 50 single rows | 0.157 | 0.29 | 0.30 | 0.31 | 55.5 |
| last 5 rows | 0.478 | 0.36 | 0.58 | 0.64 | 4.0 |
| last 10 rows | 0.339 | 0.38 | 0.47 | 0.49 | 9.0 |
| last 20 rows | 0.250 | 0.34 | 0.37 | 0.38 | 19.0 |
| last 50 rows | 0.158 | 0.25 | 0.26 | 0.26 | 49.0 |
| continuous treatment | 0.058 | 0.11 | 0.11 | 0.11 | 111.4 |

The ridge of 1.1.4:

| Design | Spread | Default | hc2 t | hc3 t | Degrees of freedom, hc2 |
|---|---:|---:|---:|---:|---:|
| one treated row | 0.970 | 0.10 | 9.50 | 247.07 | 1.0 |
| switch at row 398 (2 treated rows) | 0.697 | 0.26 | 2.38 | 3.36 | 1.0 |
| three treated rows | 0.546 | 0.75 | 1.94 | 2.38 | 2.1 |
| switch at row 71 (1 untreated scored row) | 0.139 | 0.19 | 0.20 | 0.20 | 136.1 |
| switch at row 200 | 0.097 | 0.17 | 0.17 | 0.17 | 169.9 |
| 5 single rows | 0.434 | 0.74 | 1.17 | 1.30 | 4.1 |
| 10 single rows | 0.322 | 0.58 | 0.70 | 0.74 | 9.3 |
| 20 single rows | 0.224 | 0.43 | 0.47 | 0.48 | 20.0 |
| 50 single rows | 0.152 | 0.29 | 0.30 | 0.30 | 54.4 |
| last 5 rows | 0.473 | 0.36 | 0.56 | 0.63 | 4.0 |
| last 10 rows | 0.335 | 0.38 | 0.46 | 0.49 | 9.0 |
| last 20 rows | 0.245 | 0.34 | 0.38 | 0.39 | 19.0 |
| last 50 rows | 0.154 | 0.25 | 0.26 | 0.26 | 49.0 |
| continuous treatment | 0.056 | 0.11 | 0.11 | 0.11 | 111.5 |

## Limits

- Both measurements are exploratory. Arms, candidates and criteria were listed before the runs,
  but no decision rule was registered, and the seeds are not those of a confirmatory study.
- Measurement A has one generator: linear, with normal errors, and without feedback from the
  outcome to the treatment. The regressions that the learners estimate are linear in the
  controls there, so the comparison with the ridge of 1.1.4 is made where a ridge is the
  correctly specified learner. One lag of every variable makes its errors white, which no set of
  lags does in general.
- Measurement B has one generator with white errors, so the lags of the default standard error
  have nothing to estimate there. Its treatment patterns are fixed, not drawn. Nothing was
  measured for few treated rows together with persistent errors.
- Why an interval is too short in a design is not measured here. The page states what the fits
  show and no cause.

## Run again

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 DML_N_JOBS=1
venv/bin/python docs/audits/2026-12-27_default_candidates/interval_candidates.py \
    --output /tmp/default_candidates --workers 16     # 112,000 fits
venv/bin/python docs/audits/2026-12-27_default_candidates/few_treated_rows.py \
    --output /tmp/default_candidates --workers 16     # 11,200 fits
venv/bin/python docs/audits/2026-12-27_default_candidates/tables.py
venv/bin/python -m pytest test/validation/test_default_candidates.py --no-cov -q
```
