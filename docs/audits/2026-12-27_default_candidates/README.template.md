# Candidates for two repairs: the too-short interval (#54) and few treated rows (#81)

Two exploratory measurements of 2026-12-27, made on the branch that changes the default learner
(#51). They fix no default and no printed number. Where a default is to change, a study with a
rule fixed in advance and seeds of its own follows. The tables are the ground on which the owner
decides what the two repairs are.

On this page "the default learner of 1.2.0" is `"ridge_boosting"` as the branch builds it at the
commits that the run records name (`[VALUE: commit_a]` for measurement A, `[VALUE: commit_b]` for
measurement B), and "of 1.1.4" names a learner as release 1.1.4 built it. The run records give the
package version as 1.1.4, because the branch has not changed it yet.

**This page is generated.** `tables.py --write` fills `README.template.md` with the tables and
the figures that it computes from the stored fits. To change the page, change the template.

| File | What it is |
|---|---|
| `interval_candidates.py` | Driver of measurement A |
| `interval_draws.csv.gz` | Measurement A, one row for each fit ([VALUE: fits_a] rows) |
| `interval_summary.csv` | Measurement A, one row for each cell and arm, as the driver summarized it |
| `interval_references.csv` | The rows of measurement A that repeat a design of the mathematical review |
| `interval_run.json` | Commit, versions, seeds, time and warnings of the run of measurement A |
| `few_treated_rows.py` | Driver of measurement B |
| `few_rows_draws.csv.gz` | Measurement B, one row for each fit ([VALUE: fits_b] rows) |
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
what `hac_prewhiten=True` returns. A table entry is the share of [VALUE: series_a] series whose
interval covers 2. Its Monte Carlo error is [VALUE: error_a_95] points at 95%,
[VALUE: error_a_90] points at 90% and [VALUE: error_a_65] points at 65%.

Every arm of a cell is fitted to the same [VALUE: series_a] series, so two intervals are compared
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

[TABLE: interval_defaults]

### The candidates, with the default learner of 1.2.0

"Default arm" is the arm of the table above. "Lags of Y and X" adds one lag of the outcome and
of both controls to it.

[TABLE: interval_digest]

### Each candidate against the default arm, on the same series

The cells are the six with errors at 0.95. Each candidate is compared with the default interval
of the default arm. "Coverage" is the range of the candidate's coverage over the six cells, and
"Gain in a cell" the range of its gain. "Mean gain" is the mean of the six gains; its Monte
Carlo error combines the six paired errors, because each cell has series of its own. "p of a
cell" is the range of the six p-values of the exact two-sided sign test. No p-value on this page
is corrected for the number of comparisons.

[TABLE: interval_candidates]

What else the arms show:

[TABLE: interval_findings]

### The default learner of 1.2.0 against the learners of 1.1.4

All eight cells, in arms that differ in the learner only. The forest of 1.1.4 was fitted in the
default arm alone. In this generator both regressions are linear in the controls, so the ridge
of 1.1.4 is the correctly specified learner here.

[TABLE: interval_learners]

### What the comparison of the fold layouts does not separate

The two layouts differ in three things at once. They score different rows:

[TABLE: scored_rows]

Forward folds predict the first scored block from the first sixth of the rows, and two-sided
folds predict every block from about four fifths of them. And only two-sided folds train on rows
that come after the block. The tables above cannot say which of the three produces the gain.

The mathematical review of 2026-11-22 measured layouts that separate them, with the ridge of
1.1.4 and one lag of every variable among the controls: study `refute_f3` in
`docs/audits/2026-11-22_mathematical_review/summary.csv`, the default interval,
[VALUE: review_replications] replications a row, with a Monte Carlo error of at most
[VALUE: review_error] points. Its figures are copied here. They were not measured again, and not
with the default learner of 1.2.0.

[TABLE: review_folds]

"Forward, first half only trains" has forward folds whose first training block is the first half
of the rows, so that the second half is scored, in five blocks. "Scored where forward folds
score" fits two-sided folds and leaves the first sixth of the rows out of the estimate. This
measurement fitted neither of the two. In these nine rows the coverage of
the forward folds less that of the two-sided folds is [VALUE: review_forward] points. That of
the forward folds whose first half only trains, less the two-sided folds, is
[VALUE: review_half] points. And two-sided folds with a gap of 2 change by [VALUE: review_rows]
points when they are scored where forward folds score.

### Every arm of the default learner of 1.2.0

"SE / spread" is the mean default standard error over the standard deviation of the estimates,
which is 1 for a standard error that is right on average. "Score autocorrelation" is the mean
first-order autocorrelation of a fit's scores.

[TABLE: interval_ridge_boosting]

### Every arm of the ridge of 1.1.4

[TABLE: interval_ridge_1_1_4]

### The link to the stored figures

The mathematical review ran the ridge of 1.1.4 on these designs with other seeds
(`docs/audits/2026-11-22_mathematical_review/summary.csv`, studies `refute_f4` with 2,000
replications and `refute_f3` with 1,000). The review's two-sided folds have no gap, so their rows
are compared with an arm that this measurement fits for this link only: the ridge of 1.1.4 with
all lags and two-sided folds without a gap. The last column is the difference in units of its
Monte Carlo error, which combines both studies. The driver writes its files and then ends with
an error if one exceeds 3.

[TABLE: interval_references]

## Measurement B: what a fit can say when few rows carry the treatment (#81)

### The two runs

The first run had the seeds 0 to 399, the [VALUE: designs_white] designs with white errors, and
four adjusted intervals. Its candidates were those that the plan of the measurement listed before
any fit, and two additions which the driver names: the signal "rows off the mode", and two
layouts for each count of treated rows. The archive cannot show when the additions were written.
A trial of 20 seeds and one full run preceded the stored run, both with the driver before it was
committed; the full run and the stored run gave the same files, byte for byte.

An independent review of the first run found that all four adjusted intervals kept the
[VALUE: lags] lags of the estimator's kernel, and that these lags shorten an interval where the
treated rows are neighbours (the section after next). The driver was then extended: by each
interval without lags, by a floor, by the prewhitened interval, by [VALUE: designs_persistent]
designs with persistent errors, and by the estimator's own warning as a signal. These additions
were chosen after the first run and two trial runs of the extended driver on the seeds 0 to 399
had been seen. So the seeds 400 to 799 were added, and the extended driver was committed before
any fit on them.

On this page the seeds 0 to 399 are the **first set** and the seeds 400 to 799 the **second
set**. For what the second run added, only the second set is a reading that the choice of the
additions cannot have shaped.

### What was measured

The data are those of the issue: 400 rows, slope 2, two white controls, white errors, and
`TemporalPLRDML` with `n_lags=0` and its default folds, which score the [VALUE: scored_b] rows
from row 70 on. A table entry is a share of [VALUE: fits_of_a_design] fits: one design, one
learner, one set of seeds. Its Monte Carlo error is [VALUE: error_b_95] points at 95%,
[VALUE: error_b_90] points at 90% and [VALUE: error_b_50] points at 50%. Coverage is printed in
percent with two decimals, which is exact for [VALUE: fits_of_a_design] fits.

- **Designs**, [VALUE: designs_b] in all. The five of the issue. Eight more with 5, 10, 20 and
  50 treated rows, each count as single rows spread over the scored rows and as the last rows of
  the series. One reference with a continuous treatment, `T = X1 + u`. And
  [VALUE: designs_persistent] with an outcome error that is an autoregression of order one with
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
  least [VALUE: criterion]% coverage in every design above it. An interval must reach
  [VALUE: criterion]% in every design.

The [VALUE: intervals_b] intervals of a fit are named by what they do:

- `default` is the estimator's interval, and `prewhitened` the one of `hac_prewhiten=True`.
- `hc2` and `hc3` adjust the scores for leverage. The estimate is the slope of a regression
  through the origin of the outcome residual on `v`, so the leverage of a row is
  `h = v^2 / sum v^2`. `hc2` divides each score by `sqrt(1 - h)` and `hc3` by `1 - h`.
- `lags` keeps the [VALUE: lags] lags of the kernel, `no lags` uses none, and `floor` takes the
  larger of the two standard errors. For the unadjusted scores these are `default`, `no lags`
  and `floor`.
- `normal` uses the critical value 1.96. `t` uses a t critical value whose degrees of freedom
  match the first two moments of the variance estimate without lags, under normal errors of
  equal variance.
- `hc2 t, floor, prewhitened` takes the larger of the prewhitened `hc2` standard error and the
  `hc2` one without lags.

[VALUE: without_interval] of the [VALUE: fits_b] fits lack an adjusted interval, which happens
when one row has all the leverage.

### The link to the issue

With the ridge of 1.1.4 and the first set of seeds, the five designs of the issue give the four
figures that the issue prints for each, to the third decimal. The driver ends with an error if
they do not. The default interval holds the truth in [VALUE: issue_counts] of the
[VALUE: fits_of_a_design] fits. The issue prints these shares as 0.075, 0.292, 0.777, 0.843 and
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
neighbours of equal weight, white errors and [VALUE: lags] lags (`expected_share` in
`tables.py`). The other columns are what the fits give: the mean squared default standard error
over the mean squared standard error without lags.

[TABLE: kernel_share]

The adjusted intervals of the first run divided every score of these rows by the same number and
kept the lags, so the same share applies to them. And the degrees of freedom of their t critical
value are those of the estimate without lags, which the estimate with lags does not have.

### The criterion applied to every interval

For each interval and set of seeds: in how many of the [VALUE: designs_white] designs with white
errors it reaches [VALUE: criterion]%, its lowest coverage among them, and its lowest coverage
among those in which the estimator gives no warning. The last column is its lowest coverage among
the [VALUE: designs_persistent] designs with persistent errors. The default learner of 1.2.0:

[TABLE: few_rows_reach_ridge_boosting]

The ridge of 1.1.4:

[TABLE: few_rows_reach_ridge_1_1_4]

Read against the criterion, in both sets of seeds and with both learners:

- Intervals that reach [VALUE: criterion]% in each of the [VALUE: designs_white] designs with
  white errors: [VALUE: reach_everywhere].
- The estimator gives its warning in every fit of
  [VALUE: warned_designs],
  which are [VALUE: warned_fits] fits, and in no fit of the other [VALUE: designs_never_warned]
  designs. Intervals that reach [VALUE: criterion]% in each of the [VALUE: quiet_designs] designs
  with white errors that have no warning:
  [VALUE: reach_without_warning].
- Intervals that reach [VALUE: criterion]% in each of the [VALUE: designs_persistent] designs with
  persistent errors: [VALUE: reach_persistent]. In "last 10 rows, errors at 0.8" no interval
  covers more than [VALUE: hardest_highest]%.

A coverage within two Monte Carlo errors of [VALUE: criterion]%, which is 3 points here, is not
told apart from [VALUE: criterion]% by [VALUE: fits_of_a_design] fits. The counts of the first
two columns turn on such designs.

### Every design

"Count" is the median of that signal over the fits, and "Warned" the share of fits with the
estimator's warning. The other columns are coverage in percent. The default learner of 1.2.0,
second set of seeds:

[TABLE: few_rows_ridge_boosting_second]

The default learner of 1.2.0, first set of seeds:

[TABLE: few_rows_ridge_boosting_first]

The ridge of 1.1.4, second set of seeds:

[TABLE: few_rows_ridge_1_1_4_second]

The ridge of 1.1.4, first set of seeds:

[TABLE: few_rows_ridge_1_1_4_first]

### Do the signals order the designs?

Spearman's rank correlation of each signal with the coverage of the default interval, across
designs. It is 1 when a signal orders the designs as the coverage does.

[TABLE: few_rows_order]

On the five designs of the issue the two counts order the designs exactly as the coverage does,
and the rows off the mode do not. On the [VALUE: designs_white] designs with white errors no
signal does. Two things break the order. First, as many treated rows cover differently as single
rows and as the last rows of the series. The single rows have the higher coverage in every row
of this table, and a count that is larger by [VALUE: count_excess]% at most:

[TABLE: few_rows_layouts]

Second, "switch at row 71" has a median count of [VALUE: count_switch_71] and its default
interval covers less than that of "10 single rows", whose count is near 10. The estimator's
warning is given there in every fit.

An exact agreement of two orders across [VALUE: designs_white] designs is more than
[VALUE: fits_of_a_design] fits can show, because several designs differ by less than their Monte
Carlo error.

### What each threshold would leave

Second set of seeds, the designs with white errors. A fit keeps its interval when its signal is
at least the threshold. A design is below a threshold when fewer than half of its fits keep
theirs. "Designs split" counts the designs in which some fits keep the interval and others lose
it. "Lowest above" is the lowest coverage among the designs that are not below, over the fits
that keep their interval, first for the default interval and then for `hc2 t, floor`. The default
learner of 1.2.0:

[TABLE: thresholds_ridge_boosting]

The ridge of 1.1.4:

[TABLE: thresholds_ridge_1_1_4]

No design is split, because the treatment patterns are fixed: a threshold acts on whole designs
here. A design with exactly 5, 10 or 20 treated rows is kept by a threshold of that number, by
the rule "at least". With the default interval the lowest coverage above a threshold is below
[VALUE: criterion]% for every signal and threshold. With `hc2 t, floor` and either count, the
lowest coverage above a threshold is that of "switch at row 71" at every threshold: its count is
far above 30, so no threshold on a count removes it. The rows off the mode put that design below
every threshold: of its scored rows, [VALUE: rows_off_mode_switch_71] is untreated in every fit.
The lowest coverage above is then that of "switch at row 200".

### What the intervals cost in width

Second set of seeds. Median half-width of four intervals, beside the spread of the estimates. An
interval that covers at its nominal level has a half-width near 1.96 times the spread when its
degrees of freedom are many. With one or two treated rows the t critical value has about one
degree of freedom, and it is 12.7 for one degree where the normal value is 1.96. The default
learner of 1.2.0:

[TABLE: widths_ridge_boosting]

The ridge of 1.1.4:

[TABLE: widths_ridge_1_1_4]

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
- Measurement B has persistent errors in [VALUE: designs_persistent] designs, at one coefficient.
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
# The fits themselves, into a folder of your own. The stored runs took [VALUE: minutes_a] minutes
# and [VALUE: seconds_b] seconds on 16 processes.
venv/bin/python docs/audits/2026-12-27_default_candidates/interval_candidates.py \
    --output /tmp/default_candidates --workers 16     # [VALUE: fits_a] fits
venv/bin/python docs/audits/2026-12-27_default_candidates/few_treated_rows.py \
    --output /tmp/default_candidates --workers 16     # [VALUE: fits_b] fits
```
