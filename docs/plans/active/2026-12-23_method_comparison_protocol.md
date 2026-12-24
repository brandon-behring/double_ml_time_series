# Method comparison: protocol

Date: 2026-12-23. Status: **frozen in the commit that adds this file.** A later change is an
amendment: dated, with its reason, in section 8. The run is made after the commit is pushed.

Plan: [2026-12-23_method_comparison.md](2026-12-23_method_comparison.md). Driver and report:
`docs/audits/2026-12-23_method_comparison/`.

## 1. Question

On data with a known effect, how do cross-sectional and time-series double machine learning
compare with the methods a reader would otherwise use? The designs include cases where double
machine learning should help, cases where it should not matter, and cases where it must fail with
everything else. Results are printed whatever they show.

## 2. Designs

The code is `dml_ts/validation/comparison_designs.py`; its docstring says in one line what each
design changes. `N` is a standard normal draw, `[..]` is one if the condition holds and else zero,
and every effect is 1 unless stated. Independent controls `x0, x1, ...` are standard normal.

**Cross-section.** Ten controls, `T` is 0 or 1 with log-odds `m(x)`, `Y = T + g(x) + N`.

| Design | `m(x)` | `g(x)` |
|---|---|---|
| linear | `0.8 x0 - 0.6 x1 + 0.4 x2` | `x0 - x1 + 0.5 x2 + 0.5 x3` |
| smooth | `1.2 sin(1.5 x0) + 0.8 (abs(x1) - 0.8)` | `2 sin(1.5 x0) + 1.5 (abs(x1) - 0.8) + 0.5 x2` |
| interaction | `-0.8 + 2 [x0 > 0 and x1 > 0]` | `2.5 [x0 > 0 and x1 > 0] + 0.5 x2` |
| varying effect | `-1.5 + x0 + 0.5 x1` | `x0 + x1 + 0.5 x2`; the effect is `1 + x0` |
| weak overlap | 2.5 times `m` of linear | as linear |
| hidden | as linear, plus `u` | as linear, plus `u`; `u` is `N` and not observed |
| many controls | 250 controls, `T = 0.8 (x0 + ... + x4) + N` | `0.2 (x0 + ... + x4) + x5 + ... + x9` |

The varying effect averages 1; weighted by the variance of the treatment given the controls it is
1.400.

**One series.** Four controls, each autoregressive with coefficient 0.6 and variance 1.
`T[t] = 0.5 T[t-1] + m(x[t]) + N` and `Y[t] = T[t] + g(x[t]) + N`. The first 200 periods are
dropped. Every method that uses a history gets the current controls and one lag of the controls,
the treatment and the outcome.

| Design | What differs |
|---|---|
| linear | `m = 0.6 x0 - 0.4 x1`, `g = x0 - 0.8 x1 + 0.5 x2` |
| interaction | `m = 1.5 [x0 > 0 and x1 > 0]`, `g = 2.5 [x0 > 0 and x1 > 0] + 0.5 x2` |
| persistent | linear, with controls of coefficient 0.98 and the same innovations (standard deviation 4) |
| feedback | linear, with `0.5 Y[t-1]` added to the outcome and `-0.4 Y[t-1]` to the treatment |
| moving sums | linear, with errors that are sums over four periods, scaled to variance 1 |
| hidden | linear, with 0.7 times an unobserved autoregressive confounder (coefficient 0.9) in both equations |
| many series | 40 controls: `m = 0.8 (x0 + ... + x4)`, `g = 0.2 (x0 + ... + x4) + x5 + x6 + x7` |

**Impulse responses.** Designs linear and interaction of the series, with `0.5 Y[t-1]` added to the
outcome. The effect after `h` periods is `(h + 1) / 2**h`.

**Panel.** 100 units, 6 periods, one control `x = N(unit) + N`, unit effect `a = N(unit)`:
`T = a + 0.6 s(x) + N`, `Y = T + 2 a + s(x) + N`, with `s(x) = x` (linear) or `x**2` (square).

**Dynamic treatments.** 500 units, 3 periods, a state `s` and two controls `w` that are drawn anew
every period: `T[t] = 0.5 s[t] + p(w[t]) + N`, `s[t+1] = 0.5 s[t] + 0.6 T[t] + 1.5 p(w[t]) + N`,
final outcome `0.5 (T[1] + T[2] + T[3]) + s[3] + 1.5 p(w[3]) + N`, with `p(w) = 0.5 (w0 + w1)`
(linear) or `1.5 [w0 > 0 and w1 > 0]` (interaction). The effects of the three treatments, with
later treatments held fixed, are 0.8, 1.1 and 0.5.

## 3. Methods

Those of `dml_ts.validation.method_comparison` at the frozen commit, with its default learners.
The two-sided folds are a computation of the comparison and not an option of `TemporalPLRDML`.

## 4. Configuration

The driver refuses to deviate from it. A cell is `[family, design, n, folds]`. Cells that differ in
the number of folds have the same data, and only their DML rows are kept.

```json
{
  "master_seed": 20261223,
  "pilot_seed": 902,
  "replications": 400,
  "repeated_replications": 40,
  "block": 10,
  "level": 0.95,
  "folds": 5,
  "horizons": [
    0,
    1,
    4,
    8
  ],
  "cells": [
    ["cross_section", "linear", 1000, 5],
    ["cross_section", "smooth", 1000, 5],
    ["cross_section", "interaction", 250, 5],
    ["cross_section", "interaction", 1000, 5],
    ["cross_section", "interaction", 4000, 5],
    ["cross_section", "varying effect", 1000, 5],
    ["cross_section", "weak overlap", 1000, 5],
    ["cross_section", "hidden", 1000, 5],
    ["cross_section", "many controls", 500, 5],
    ["cross_section", "interaction", 250, 2],
    ["cross_section", "interaction", 250, 10],
    ["cross_section", "interaction", 1000, 2],
    ["cross_section", "interaction", 1000, 10],
    ["time_series", "linear", 600, 5],
    ["time_series", "interaction", 200, 5],
    ["time_series", "interaction", 600, 5],
    ["time_series", "interaction", 2000, 5],
    ["time_series", "persistent", 600, 5],
    ["time_series", "feedback", 600, 5],
    ["time_series", "moving sums", 600, 5],
    ["time_series", "hidden", 600, 5],
    ["time_series", "many series", 200, 5],
    ["impulse_responses", "linear", 600, 5],
    ["impulse_responses", "interaction", 600, 5],
    ["panel", "linear", 100, 5],
    ["panel", "square", 100, 5],
    ["dynamic_treatments", "linear", 500, 5],
    ["dynamic_treatments", "interaction", 500, 5]
  ]
}
```

The data of replication `r` come from `numpy.random.default_rng([master_seed, family, design, n, r])`,
with the positions of family and design in the module, and `r` is also the seed of folds and
learners.

## 5. Measures

For every method and cell: bias, standard deviation and RMSE of the estimate, mean standard error,
and coverage of the 95% interval with normal critical values, each with its Monte Carlo error. All
are measured against the average effect. A method that raises an error keeps its row and counts as
an interval that does not cover; no draw is dropped or replaced. "At the nominal rate" means a
coverage of at least 91.7%, that is, 95% less three Monte Carlo standard errors.

## 6. How it is run

From an export of the pushed commit (`git archive`), one thread a process, under a memory limit. The
first 40 replications of every cell are run a second time, and their files must equal those of the
first run byte for byte. The whole run is not repeated, unlike earlier studies here: a difference
between two runs comes from unseeded randomness or threading, which 1,120 datasets would show.

## 7. Predictions

`report.py` checks them; the report says which held.

- **1.** Linear confounding: no DML row has an RMSE below that of linear OLS by more than two Monte Carlo standard errors.
- **2.** Smooth confounding: every method with linear terms, DML with a lasso included, covers in less than 10% of draws; OLS with spline terms covers at the nominal rate.
- **3a.** Interaction, 1,000 rows: every method without trees covers in less than 20% of draws.
- **3b.** Interaction, 1,000 rows: DML with a forest, with boosting and with the stack has less than a third of the bias of linear OLS.
- **4.** Interaction, from 250 to 4,000 rows: the RMSE of the DML-PLR stack falls by more than a factor of three, that of OLS with spline terms by less than 1.5.
- **5.** Varying effect: DML-PLR with trees centers nearer to the variance-weighted effect of 1.40, DML-AIPW with trees nearer to the average effect of 1.
- **6.** Weak overlap: with every learner the standard deviation of DML-AIPW is larger than that of DML-PLR.
- **7.** Cross-section with a hidden confounder: every method covers in less than 5% of draws, true nuisances given the controls included.
- **8.** Many controls: double selection, DML-PLR with the lasso and OLS cover at the nominal rate, single selection in less than 10%; the standard deviation of OLS is at least 1.2 times that of double selection.
- **9.** Interaction: DML-PLR with a forest, boosting and the stack has more bias with 2 folds than with 10, at 250 and at 1,000 rows.
- **10.** Series, linear: OLS on the current controls has the smallest RMSE of all methods.
- **11.** Series, interaction, 600 periods: forward folds have a larger RMSE than two-sided folds with every learner but the lasso.
- **12.** Series, persistent controls, forward folds: the forest has a bias above 0.2, ridge + boosting one below 0.1.
- **13.** Series with feedback: OLS on the current controls covers in less than 5% of draws, OLS on the history at the nominal rate.
- **14.** Series with moving-sum errors, lasso: the interval for independent rows covers at least one point less than the Newey-West interval.
- **15.** Series with a hidden confounder: every method covers in less than 10% of draws.
- **16.** Many series: DML with the lasso and two-sided folds, and double selection, have a smaller RMSE than OLS on the history.
- **17.** Impulse responses, linear: at horizons 4 and 8 the standard deviation of the vector autoregression is less than 0.7 times that of the local projection.
- **18.** Impulse responses, interaction, horizon 0: the DML local projection with boosting has less than half the bias of the local projection and of the autoregression.
- **19.** Panel, square: unit effects with linear terms cover in less than 5% of draws, PanelDML at the nominal rate with both learners.
- **20.** Dynamic treatments, linear: linear g-estimation covers at the nominal rate in every period. Controls for every state fail in periods 1 and 2, controls for the first state in period 3 (less than 10%).
- **21.** Dynamic treatments, interaction, period 3: dynamic DML with boosting has less than half the bias of linear g-estimation.
- **22.** With the true nuisances every row covers at the nominal rate, where nothing is hidden and the row estimates the average effect.

**What I had seen when I wrote them.** A pilot with other seeds (200 to 400 draws a design) of all
methods without a learner, and of `PanelDML` (100 draws). So the parts of predictions 2, 3a, 7, 8, 10,
13, 15 to 17, 19, 20 and 22 about those methods restate what the pilot showed. Of the methods with
learners I had seen one dataset of an earlier form of four designs, and 8 draws a cell for their
timing and failures only. The coefficients of the designs were set before any pilot and not
changed after it.

## 8. Amendments

**1. The logistic lasso (2026-12-23, before any draw was read).** The default learners fitted a
0/1 treatment with `LogisticRegressionCV`, which chooses its penalty by the share of rows
classified correctly unless told otherwise, and whose solver also penalizes the intercept. On the
National Supported Work data (`nsw.py` in the audit folder), where 1% of the rows are treated, the
propensities came out nearly constant and summed to 18 times the number of treated. In the designs
of this study the same fault made the propensities of the lasso worse than those of an unpenalized
logistic regression (root mean squared error 0.053 against 0.051 in the linear design, other
seeds). The penalty is now chosen by the log loss of held-out rows, from 13 values, and the penalty
on the intercept is divided by 100. A test requires calibrated propensities.

The run from commit `5739b83` was stopped after 79 of its 1,120 blocks. They had not been read. The
run starts again from the beginning, with the same seeds, from the commit that adds this
amendment. That commit also holds what the package gained in between: effects on the treated, which
no cell asks for. Designs, cells, measures and predictions are unchanged. The 79 blocks are kept
for a check: their rows must equal those of the new run for every method that uses neither the
logistic lasso nor the stack.

Before the restart the held-out predictions of all learners were compared with the true
conditional means, on other seeds (77 and 78). No further fault was found.
