# Method comparison: results

Written by `report.py` from `draws.csv.gz`. Do not edit.

## Predictions: 23 of 23 held

| No. | Prediction | Held | Numbers |
|---|---|---|---|
| 1 | Linear confounding: no DML row has an RMSE below that of linear OLS by more than two Monte Carlo standard errors. | yes | OLS 0.070, DML-PLR, lasso 0.070, DML-PLR, forest 0.115, DML-PLR, boosting 0.079, DML-PLR, ridge + boosting 0.084, DML-PLR, stack 0.070, DML-AIPW, lasso 0.072, DML-AIPW, forest 0.126, DML-AIPW, boosting 0.099, DML-AIPW, ridge + boosting 0.076, DML-AIPW, stack 0.072 |
| 2 | Smooth confounding: every method with linear terms, DML with a lasso included, covers in less than 10% of draws; OLS with spline terms covers at the nominal rate. | yes | OLS, linear terms 0.000, Lasso, double selection 0.000, Inverse propensity weighting 0.000, AIPW, linear and logit 0.000, DML-PLR, lasso 0.000, DML-AIPW, lasso 0.000, OLS, spline terms 0.948 |
| 3a | Interaction, 1,000 rows: every method without trees covers in less than 20% of draws. | yes | No controls 0.000, OLS, linear terms 0.000, OLS, spline terms 0.003, OLS, squares and products 0.000, Lasso, single selection 0.000, Lasso, double selection 0.000, Matching, 4 neighbours 0.005, Inverse propensity weighting 0.000, AIPW, linear and logit 0.000, DML-PLR, lasso 0.000, DML-AIPW, lasso 0.000 |
| 3b | Interaction, 1,000 rows: DML with a forest, with boosting and with the stack has less than a third of the bias of linear OLS. | yes | OLS, linear terms 0.542, DML-PLR, forest 0.004, DML-PLR, boosting 0.017, DML-PLR, stack 0.016, DML-AIPW, forest -0.009, DML-AIPW, boosting 0.059, DML-AIPW, stack 0.049 |
| 4 | Interaction, from 250 to 4,000 rows: the RMSE of the DML-PLR stack falls by more than a factor of three, that of OLS with spline terms by less than 1.5. | yes | DML-PLR, stack 4.820, OLS, spline terms 1.070 |
| 5 | Varying effect: DML-PLR with trees centers nearer to the variance-weighted effect of 1.40, DML-AIPW with trees nearer to the average effect of 1. | yes | DML-PLR, forest 1.450, DML-PLR, boosting 1.422, DML-PLR, stack 1.405, DML-AIPW, forest 1.054, DML-AIPW, boosting 1.081, DML-AIPW, stack 1.015 |
| 6 | Weak overlap: with every learner the standard deviation of DML-AIPW is larger than that of DML-PLR. | yes | lasso 1.531, forest 1.734, boosting 1.600, ridge + boosting 1.454, stack 1.442 |
| 7 | Cross-section with a hidden confounder: every method covers in less than 5% of draws, true nuisances given the controls included. | yes | largest: Inverse propensity weighting 0.003 |
| 8 | Many controls: double selection, DML-PLR with the lasso and OLS cover at the nominal rate, single selection in less than 10%; the standard deviation of OLS is at least 1.2 times that of double selection. | yes | Lasso, double selection 0.950, DML-PLR, lasso 0.935, OLS, linear terms 0.943, Lasso, single selection 0.000, SD ratio 1.393 |
| 9 | Interaction: DML-PLR with a forest, boosting and the stack has more bias with 2 folds than with 10, at 250 and at 1,000 rows. | yes | 250 rows, forest, 2 folds 0.074, 250 rows, forest, 10 folds 0.014, 250 rows, boosting, 2 folds 0.100, 250 rows, boosting, 10 folds 0.037, 250 rows, stack, 2 folds 0.096, 250 rows, stack, 10 folds 0.034, 1000 rows, forest, 2 folds 0.008, 1000 rows, forest, 10 folds 0.002, 1000 rows, boosting, 2 folds 0.028, 1000 rows, boosting, 10 folds 0.015, 1000 rows, stack, 2 folds 0.024, 1000 rows, stack, 10 folds 0.012 |
| 10 | Series, linear: OLS on the current controls has the smallest RMSE of all methods. | yes | OLS, current controls 0.032, Lasso, double selection 0.041, DML, shuffled folds, lasso 0.041, OLS, history 0.041 |
| 11 | Series, interaction, 600 periods: forward folds have a larger RMSE than two-sided folds with every learner but the lasso. | yes | forest, forward 0.061, forest, two-sided 0.049, boosting, forward 0.057, boosting, two-sided 0.045, ridge + boosting, forward 0.094, ridge + boosting, two-sided 0.060, stack, forward 0.064, stack, two-sided 0.042 |
| 12 | Series, persistent controls, forward folds: the forest has a bias above 0.2, ridge + boosting one below 0.1. | yes | DML, forward folds, forest 0.642, DML, forward folds, ridge + boosting -0.011 |
| 13 | Series with feedback: OLS on the current controls covers in less than 5% of draws, OLS on the history at the nominal rate. | yes | OLS, current controls 0.000, OLS, history 0.945 |
| 14 | Series with moving-sum errors, lasso: the interval for independent rows covers at least one point less than the Newey-West interval. | yes | DML, shuffled folds, lasso 0.902, DML, two-sided folds, lasso 0.935 |
| 15 | Series with a hidden confounder: every method covers in less than 10% of draws. | yes | largest: DML, forward folds, ridge + boosting 0.022 |
| 16 | Many series: DML with the lasso and two-sided folds, and double selection, have a smaller RMSE than OLS on the history. | yes | DML, two-sided folds, lasso 0.095, Lasso, double selection 0.086, OLS, history 0.097 |
| 17 | Impulse responses, linear: at horizons 4 and 8 the standard deviation of the vector autoregression is less than 0.7 times that of the local projection. | yes | horizon 4 0.671, horizon 8 0.287 |
| 18 | Impulse responses, interaction, horizon 0: the DML local projection with boosting has less than half the bias of the local projection and of the autoregression. | yes | DML local projection, boosting 0.102, Local projection 0.326, Vector autoregression 0.326 |
| 19 | Panel, square: unit effects with linear terms cover in less than 5% of draws, PanelDML at the nominal rate with both learners. | yes | Unit effects, linear terms 0.000, PanelDML, ridge 0.927, PanelDML, lasso 0.930 |
| 20 | Dynamic treatments, linear: linear g-estimation covers at the nominal rate in every period. Controls for every state fail in periods 1 and 2, controls for the first state in period 3 (less than 10%). | yes | g-estimation, 1 0.958, g-estimation, 2 0.920, g-estimation, 3 0.963, every state, 1 0.000, every state, 2 0.000, first state, 3 0.000 |
| 21 | Dynamic treatments, interaction, period 3: dynamic DML with boosting has less than half the bias of linear g-estimation. | yes | Dynamic DML, boosting 0.124, Linear g-estimation 0.293 |
| 22 | With the true nuisances every row covers at the nominal rate, where nothing is hidden and the row estimates the average effect. | yes | lowest: many series, n=200, True nuisances 0.920 |

## Added after the results were read

### Would the verdicts come out the same again?

The datasets of every cell were drawn again with replacement, 200 times, and the predictions checked on each of these archives. 16 of the 23 verdicts come out as above in at least 95% of them. The others are close to their limits, and another run of the same size could turn them:

| No. | Share of the resampled archives in which it holds |
|---|---|
| 8 | 90% |
| 9 | 78% |
| 16 | 68% |
| 17 | 84% |
| 19 | 80% |
| 20 | 67% |
| 22 | 51% |

### The weighted effect

In the design with a varying effect, a regression slope estimates the average weighted by the variance of the treatment, 1.40, and not the average effect of 1. Share of the 95% intervals that contain each number:

| Method | Contains the weighted effect | Contains the average effect |
|---|---|---|
| No controls | 0.0% | 0.0% |
| OLS, linear terms | 90.0% | 0.5% |
| OLS, spline terms | 93.2% | 2.5% |
| OLS, squares and products | 94.5% | 2.8% |
| Lasso, single selection | 90.5% | 0.5% |
| Lasso, double selection | 90.5% | 0.5% |
| Matching, 4 neighbours | 12.8% | 97.2% |
| Inverse propensity weighting | 59.0% | 86.0% |
| AIPW, linear and logit | 4.0% | 93.8% |
| Boosting, no cross-fitting | 66.0% | 22.2% |
| DML-PLR, lasso | 94.5% | 1.2% |
| DML-PLR, forest | 93.0% | 1.2% |
| DML-PLR, boosting | 94.0% | 1.5% |
| DML-PLR, ridge + boosting | 91.0% | 4.0% |
| DML-PLR, stack | 94.8% | 1.8% |
| DML-AIPW, lasso | 4.8% | 91.5% |
| DML-AIPW, forest | 64.2% | 88.5% |
| DML-AIPW, boosting | 56.5% | 87.0% |
| DML-AIPW, ridge + boosting | 11.5% | 94.5% |
| DML-AIPW, stack | 4.8% | 91.2% |
| True nuisances, PLR | 94.2% | 2.5% |
| True nuisances, AIPW | 4.5% | 94.8% |

## All cells

400 replications a cell. The Monte Carlo standard error of a coverage is at most 2.5 points, and 1.1 points at 95%. An empty coverage means that the method has no valid standard error. `summary.csv` has the Monte Carlo errors of bias and RMSE.

### Cross-section

#### linear, n = 1,000

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +1.287 | 0.111 | 1.291 | 0.111 | 0.0% | 0 |
| OLS, linear terms | -0.005 | 0.070 | 0.070 | 0.071 | 95.2% | 0 |
| OLS, spline terms | -0.006 | 0.072 | 0.072 | 0.073 | 95.0% | 0 |
| OLS, squares and products | -0.006 | 0.072 | 0.072 | 0.073 | 96.0% | 0 |
| Lasso, single selection | -0.005 | 0.070 | 0.070 | 0.070 | 95.2% | 0 |
| Lasso, double selection | -0.005 | 0.070 | 0.070 | 0.070 | 95.2% | 0 |
| Matching, 4 neighbours | -0.005 | 0.080 | 0.080 | 0.088 | 98.0% | 0 |
| Inverse propensity weighting | -0.005 | 0.105 | 0.105 | 0.099 | 93.5% | 0 |
| AIPW, linear and logit | -0.004 | 0.074 | 0.074 | 0.074 | 95.8% | 0 |
| Boosting, plug-in | +0.054 | 0.085 | 0.101 |  |  | 0 |
| Boosting, no cross-fitting | -0.100 | 0.079 | 0.127 | 0.066 | 64.0% | 0 |
| DML-PLR, lasso | -0.004 | 0.070 | 0.070 | 0.070 | 95.0% | 0 |
| DML-PLR, forest | +0.086 | 0.076 | 0.115 | 0.080 | 82.0% | 0 |
| DML-PLR, boosting | +0.020 | 0.077 | 0.079 | 0.074 | 92.5% | 0 |
| DML-PLR, ridge + boosting | -0.046 | 0.070 | 0.084 | 0.069 | 90.2% | 0 |
| DML-PLR, stack | -0.005 | 0.070 | 0.070 | 0.070 | 95.0% | 0 |
| DML-AIPW, lasso | +0.000 | 0.072 | 0.072 | 0.074 | 96.2% | 0 |
| DML-AIPW, forest | +0.097 | 0.081 | 0.126 | 0.097 | 85.0% | 0 |
| DML-AIPW, boosting | +0.051 | 0.085 | 0.099 | 0.088 | 91.2% | 0 |
| DML-AIPW, ridge + boosting | -0.005 | 0.076 | 0.076 | 0.077 | 95.0% | 0 |
| DML-AIPW, stack | +0.001 | 0.072 | 0.072 | 0.072 | 96.0% | 0 |
| True nuisances, PLR | -0.006 | 0.070 | 0.070 | 0.070 | 95.2% | 0 |
| True nuisances, AIPW | -0.005 | 0.073 | 0.073 | 0.074 | 96.2% | 0 |

#### smooth, n = 1,000

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +1.401 | 0.123 | 1.407 | 0.119 | 0.0% | 0 |
| OLS, linear terms | +0.961 | 0.116 | 0.968 | 0.113 | 0.0% | 0 |
| OLS, spline terms | +0.001 | 0.073 | 0.073 | 0.073 | 94.8% | 0 |
| OLS, squares and products | +0.637 | 0.106 | 0.646 | 0.104 | 0.0% | 0 |
| Lasso, single selection | +0.961 | 0.116 | 0.968 | 0.113 | 0.0% | 0 |
| Lasso, double selection | +0.961 | 0.116 | 0.968 | 0.113 | 0.0% | 0 |
| Matching, 4 neighbours | +0.566 | 0.110 | 0.577 | 0.107 | 0.0% | 0 |
| Inverse propensity weighting | +0.956 | 0.121 | 0.964 | 0.117 | 0.0% | 0 |
| AIPW, linear and logit | +1.043 | 0.128 | 1.050 | 0.123 | 0.0% | 0 |
| Boosting, plug-in | +0.044 | 0.088 | 0.099 |  |  | 0 |
| Boosting, no cross-fitting | -0.064 | 0.079 | 0.102 | 0.068 | 78.2% | 0 |
| DML-PLR, lasso | +0.951 | 0.116 | 0.958 | 0.112 | 0.0% | 0 |
| DML-PLR, forest | +0.122 | 0.080 | 0.146 | 0.083 | 69.5% | 0 |
| DML-PLR, boosting | +0.061 | 0.078 | 0.099 | 0.076 | 87.5% | 0 |
| DML-PLR, ridge + boosting | +0.069 | 0.077 | 0.103 | 0.076 | 85.2% | 0 |
| DML-PLR, stack | +0.075 | 0.077 | 0.107 | 0.075 | 83.2% | 0 |
| DML-AIPW, lasso | +1.030 | 0.126 | 1.038 | 0.125 | 0.0% | 0 |
| DML-AIPW, forest | +0.153 | 0.083 | 0.174 | 0.097 | 68.0% | 0 |
| DML-AIPW, boosting | +0.126 | 0.086 | 0.152 | 0.089 | 71.5% | 0 |
| DML-AIPW, ridge + boosting | +0.134 | 0.087 | 0.160 | 0.091 | 68.8% | 0 |
| DML-AIPW, stack | +0.149 | 0.083 | 0.171 | 0.085 | 59.8% | 0 |
| True nuisances, PLR | -0.001 | 0.069 | 0.069 | 0.070 | 95.8% | 0 |
| True nuisances, AIPW | -0.002 | 0.070 | 0.070 | 0.072 | 95.2% | 0 |

#### interaction, n = 250

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.868 | 0.203 | 0.891 | 0.198 | 1.8% | 0 |
| OLS, linear terms | +0.538 | 0.173 | 0.565 | 0.175 | 11.0% | 0 |
| OLS, spline terms | +0.415 | 0.189 | 0.456 | 0.192 | 42.8% | 0 |
| OLS, squares and products | +0.426 | 0.187 | 0.465 | 0.197 | 41.0% | 0 |
| Lasso, single selection | +0.546 | 0.176 | 0.573 | 0.173 | 10.5% | 0 |
| Lasso, double selection | +0.538 | 0.170 | 0.564 | 0.173 | 10.8% | 0 |
| Matching, 4 neighbours | +0.454 | 0.198 | 0.495 | 0.201 | 37.8% | 0 |
| Inverse propensity weighting | +0.471 | 0.174 | 0.502 | 0.169 | 20.5% | 0 |
| AIPW, linear and logit | +0.520 | 0.181 | 0.550 | 0.173 | 12.2% | 0 |
| Boosting, plug-in | +0.009 | 0.188 | 0.188 |  |  | 0 |
| Boosting, no cross-fitting | -0.058 | 0.180 | 0.189 | 0.136 | 85.2% | 0 |
| DML-PLR, lasso | +0.529 | 0.176 | 0.557 | 0.172 | 11.5% | 0 |
| DML-PLR, forest | +0.023 | 0.155 | 0.157 | 0.146 | 92.0% | 0 |
| DML-PLR, boosting | +0.051 | 0.161 | 0.169 | 0.149 | 91.8% | 0 |
| DML-PLR, ridge + boosting | +0.097 | 0.161 | 0.188 | 0.154 | 88.0% | 0 |
| DML-PLR, stack | +0.045 | 0.154 | 0.160 | 0.145 | 92.2% | 0 |
| DML-AIPW, lasso | +0.542 | 0.182 | 0.571 | 0.185 | 15.0% | 0 |
| DML-AIPW, forest | +0.087 | 0.198 | 0.216 | 0.212 | 93.2% | 0 |
| DML-AIPW, boosting | +0.147 | 0.226 | 0.269 | 0.219 | 89.2% | 0 |
| DML-AIPW, ridge + boosting | +0.188 | 0.215 | 0.285 | 0.222 | 87.5% | 0 |
| DML-AIPW, stack | +0.186 | 0.178 | 0.258 | 0.184 | 80.0% | 0 |
| True nuisances, PLR | -0.010 | 0.133 | 0.133 | 0.139 | 95.0% | 0 |
| True nuisances, AIPW | -0.009 | 0.134 | 0.134 | 0.140 | 96.0% | 0 |

#### interaction, n = 1,000

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.882 | 0.103 | 0.888 | 0.099 | 0.0% | 0 |
| OLS, linear terms | +0.542 | 0.090 | 0.550 | 0.086 | 0.0% | 0 |
| OLS, spline terms | +0.425 | 0.091 | 0.435 | 0.085 | 0.2% | 0 |
| OLS, squares and products | +0.428 | 0.089 | 0.437 | 0.086 | 0.0% | 0 |
| Lasso, single selection | +0.543 | 0.089 | 0.550 | 0.086 | 0.0% | 0 |
| Lasso, double selection | +0.543 | 0.089 | 0.550 | 0.086 | 0.0% | 0 |
| Matching, 4 neighbours | +0.424 | 0.095 | 0.434 | 0.096 | 0.5% | 0 |
| Inverse propensity weighting | +0.476 | 0.087 | 0.483 | 0.084 | 0.0% | 0 |
| AIPW, linear and logit | +0.529 | 0.091 | 0.537 | 0.087 | 0.0% | 0 |
| Boosting, plug-in | +0.035 | 0.085 | 0.092 |  |  | 0 |
| Boosting, no cross-fitting | -0.021 | 0.084 | 0.087 | 0.069 | 88.8% | 0 |
| DML-PLR, lasso | +0.538 | 0.090 | 0.545 | 0.086 | 0.0% | 0 |
| DML-PLR, forest | +0.004 | 0.076 | 0.076 | 0.071 | 95.0% | 0 |
| DML-PLR, boosting | +0.017 | 0.077 | 0.079 | 0.072 | 91.8% | 0 |
| DML-PLR, ridge + boosting | +0.035 | 0.078 | 0.085 | 0.073 | 91.0% | 0 |
| DML-PLR, stack | +0.016 | 0.076 | 0.078 | 0.071 | 93.2% | 0 |
| DML-AIPW, lasso | +0.529 | 0.090 | 0.536 | 0.088 | 0.0% | 0 |
| DML-AIPW, forest | -0.009 | 0.084 | 0.084 | 0.089 | 97.2% | 0 |
| DML-AIPW, boosting | +0.059 | 0.084 | 0.103 | 0.079 | 88.8% | 0 |
| DML-AIPW, ridge + boosting | +0.071 | 0.084 | 0.110 | 0.080 | 84.5% | 0 |
| DML-AIPW, stack | +0.049 | 0.079 | 0.093 | 0.077 | 89.8% | 0 |
| True nuisances, PLR | +0.002 | 0.073 | 0.073 | 0.070 | 94.5% | 0 |
| True nuisances, AIPW | +0.003 | 0.074 | 0.073 | 0.070 | 94.8% | 0 |

#### interaction, n = 4,000

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.880 | 0.047 | 0.882 | 0.049 | 0.0% | 0 |
| OLS, linear terms | +0.543 | 0.041 | 0.545 | 0.043 | 0.0% | 0 |
| OLS, spline terms | +0.425 | 0.040 | 0.427 | 0.042 | 0.0% | 0 |
| OLS, squares and products | +0.425 | 0.041 | 0.427 | 0.042 | 0.0% | 0 |
| Lasso, single selection | +0.543 | 0.041 | 0.545 | 0.043 | 0.0% | 0 |
| Lasso, double selection | +0.543 | 0.041 | 0.545 | 0.043 | 0.0% | 0 |
| Matching, 4 neighbours | +0.390 | 0.044 | 0.392 | 0.046 | 0.0% | 0 |
| Inverse propensity weighting | +0.475 | 0.040 | 0.477 | 0.042 | 0.0% | 0 |
| AIPW, linear and logit | +0.529 | 0.042 | 0.531 | 0.044 | 0.0% | 0 |
| Boosting, plug-in | +0.036 | 0.038 | 0.052 |  |  | 0 |
| Boosting, no cross-fitting | -0.010 | 0.036 | 0.037 | 0.035 | 93.0% | 0 |
| DML-PLR, lasso | +0.535 | 0.042 | 0.537 | 0.043 | 0.0% | 0 |
| DML-PLR, forest | -0.002 | 0.033 | 0.033 | 0.035 | 96.2% | 0 |
| DML-PLR, boosting | +0.004 | 0.034 | 0.034 | 0.035 | 96.0% | 0 |
| DML-PLR, ridge + boosting | +0.010 | 0.034 | 0.035 | 0.036 | 94.5% | 0 |
| DML-PLR, stack | +0.001 | 0.033 | 0.033 | 0.035 | 96.0% | 0 |
| DML-AIPW, lasso | +0.527 | 0.042 | 0.529 | 0.044 | 0.0% | 0 |
| DML-AIPW, forest | +0.003 | 0.034 | 0.034 | 0.037 | 97.0% | 0 |
| DML-AIPW, boosting | +0.022 | 0.034 | 0.040 | 0.036 | 92.0% | 0 |
| DML-AIPW, ridge + boosting | +0.024 | 0.035 | 0.042 | 0.036 | 90.5% | 0 |
| DML-AIPW, stack | +0.009 | 0.034 | 0.035 | 0.036 | 95.2% | 0 |
| True nuisances, PLR | -0.000 | 0.033 | 0.033 | 0.035 | 95.8% | 0 |
| True nuisances, AIPW | -0.000 | 0.033 | 0.033 | 0.035 | 96.5% | 0 |

#### varying effect, n = 1,000

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +1.887 | 0.169 | 1.894 | 0.164 | 0.0% | 0 |
| OLS, linear terms | +0.460 | 0.099 | 0.470 | 0.097 | 0.5% | 0 |
| OLS, spline terms | +0.406 | 0.101 | 0.419 | 0.099 | 2.5% | 0 |
| OLS, squares and products | +0.392 | 0.101 | 0.404 | 0.099 | 2.8% | 0 |
| Lasso, single selection | +0.459 | 0.099 | 0.470 | 0.097 | 0.5% | 0 |
| Lasso, double selection | +0.459 | 0.099 | 0.470 | 0.097 | 0.5% | 0 |
| Matching, 4 neighbours | +0.001 | 0.118 | 0.118 | 0.141 | 97.2% | 0 |
| Inverse propensity weighting | +0.013 | 0.267 | 0.267 | 0.218 | 86.0% | 0 |
| AIPW, linear and logit | +0.004 | 0.112 | 0.112 | 0.104 | 93.8% | 0 |
| Boosting, plug-in | +0.121 | 0.130 | 0.178 |  |  | 0 |
| Boosting, no cross-fitting | +0.263 | 0.116 | 0.287 | 0.093 | 22.2% | 0 |
| DML-PLR, lasso | +0.412 | 0.096 | 0.423 | 0.098 | 1.2% | 0 |
| DML-PLR, forest | +0.450 | 0.109 | 0.463 | 0.105 | 1.2% | 0 |
| DML-PLR, boosting | +0.422 | 0.110 | 0.436 | 0.101 | 1.5% | 0 |
| DML-PLR, ridge + boosting | +0.366 | 0.101 | 0.380 | 0.095 | 4.0% | 0 |
| DML-PLR, stack | +0.405 | 0.099 | 0.417 | 0.097 | 1.8% | 0 |
| DML-AIPW, lasso | +0.012 | 0.114 | 0.114 | 0.103 | 91.5% | 0 |
| DML-AIPW, forest | +0.054 | 0.212 | 0.219 | 0.214 | 88.5% | 0 |
| DML-AIPW, boosting | +0.081 | 0.183 | 0.200 | 0.179 | 87.0% | 0 |
| DML-AIPW, ridge + boosting | +0.007 | 0.122 | 0.122 | 0.117 | 94.5% | 0 |
| DML-AIPW, stack | +0.015 | 0.113 | 0.113 | 0.101 | 91.2% | 0 |
| True nuisances, PLR | +0.399 | 0.100 | 0.411 | 0.098 | 2.5% | 0 |
| True nuisances, AIPW | +0.002 | 0.111 | 0.111 | 0.106 | 94.8% | 0 |

#### weak overlap, n = 1,000

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +1.983 | 0.090 | 1.985 | 0.100 | 0.0% | 0 |
| OLS, linear terms | -0.009 | 0.083 | 0.083 | 0.086 | 95.2% | 0 |
| OLS, spline terms | -0.008 | 0.087 | 0.087 | 0.089 | 95.8% | 0 |
| OLS, squares and products | -0.010 | 0.086 | 0.087 | 0.088 | 94.8% | 0 |
| Lasso, single selection | -0.008 | 0.082 | 0.082 | 0.085 | 94.8% | 0 |
| Lasso, double selection | -0.008 | 0.082 | 0.082 | 0.085 | 94.8% | 0 |
| Matching, 4 neighbours | -0.006 | 0.123 | 0.123 | 0.091 | 84.5% | 0 |
| Inverse propensity weighting | +0.207 | 0.254 | 0.327 | 0.218 | 67.0% | 0 |
| AIPW, linear and logit | -0.013 | 0.144 | 0.144 | 0.126 | 91.2% | 0 |
| Boosting, plug-in | +0.562 | 0.118 | 0.575 |  |  | 0 |
| Boosting, no cross-fitting | -0.034 | 0.108 | 0.113 | 0.090 | 87.8% | 0 |
| DML-PLR, lasso | -0.006 | 0.091 | 0.091 | 0.090 | 94.2% | 0 |
| DML-PLR, forest | +0.172 | 0.100 | 0.199 | 0.099 | 57.5% | 0 |
| DML-PLR, boosting | +0.021 | 0.101 | 0.103 | 0.093 | 92.0% | 0 |
| DML-PLR, ridge + boosting | -0.074 | 0.090 | 0.116 | 0.087 | 83.5% | 0 |
| DML-PLR, stack | -0.005 | 0.092 | 0.092 | 0.090 | 94.5% | 0 |
| DML-AIPW, lasso | +0.001 | 0.140 | 0.140 | 0.123 | 92.5% | 0 |
| DML-AIPW, forest | +0.358 | 0.173 | 0.398 | 0.171 | 39.5% | 0 |
| DML-AIPW, boosting | +0.210 | 0.161 | 0.265 | 0.147 | 59.2% | 0 |
| DML-AIPW, ridge + boosting | -0.002 | 0.130 | 0.130 | 0.113 | 92.0% | 0 |
| DML-AIPW, stack | +0.009 | 0.132 | 0.133 | 0.114 | 91.8% | 0 |
| True nuisances, PLR | -0.007 | 0.090 | 0.090 | 0.090 | 94.2% | 0 |
| True nuisances, AIPW | -0.003 | 0.286 | 0.286 | 0.163 | 96.8% | 0 |

#### hidden, n = 1,000

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +1.855 | 0.127 | 1.860 | 0.121 | 0.0% | 0 |
| OLS, linear terms | +0.842 | 0.098 | 0.847 | 0.094 | 0.0% | 0 |
| OLS, spline terms | +0.844 | 0.098 | 0.849 | 0.096 | 0.0% | 0 |
| OLS, squares and products | +0.842 | 0.099 | 0.848 | 0.096 | 0.0% | 0 |
| Lasso, single selection | +0.843 | 0.097 | 0.849 | 0.093 | 0.0% | 0 |
| Lasso, double selection | +0.843 | 0.097 | 0.849 | 0.093 | 0.0% | 0 |
| Matching, 4 neighbours | +0.850 | 0.106 | 0.857 | 0.106 | 0.0% | 0 |
| Inverse propensity weighting | +0.855 | 0.112 | 0.862 | 0.105 | 0.2% | 0 |
| AIPW, linear and logit | +0.846 | 0.101 | 0.852 | 0.096 | 0.0% | 0 |
| Boosting, plug-in | +0.844 | 0.109 | 0.850 |  |  | 0 |
| Boosting, no cross-fitting | +0.705 | 0.125 | 0.716 | 0.089 | 0.0% | 0 |
| DML-PLR, lasso | +0.844 | 0.098 | 0.850 | 0.093 | 0.0% | 0 |
| DML-PLR, forest | +0.911 | 0.104 | 0.917 | 0.099 | 0.0% | 0 |
| DML-PLR, boosting | +0.862 | 0.105 | 0.868 | 0.097 | 0.0% | 0 |
| DML-PLR, ridge + boosting | +0.778 | 0.096 | 0.784 | 0.093 | 0.0% | 0 |
| DML-PLR, stack | +0.843 | 0.097 | 0.849 | 0.093 | 0.0% | 0 |
| DML-AIPW, lasso | +0.852 | 0.101 | 0.858 | 0.095 | 0.0% | 0 |
| DML-AIPW, forest | +0.924 | 0.106 | 0.930 | 0.111 | 0.0% | 0 |
| DML-AIPW, boosting | +0.901 | 0.111 | 0.908 | 0.108 | 0.0% | 0 |
| DML-AIPW, ridge + boosting | +0.849 | 0.104 | 0.855 | 0.100 | 0.0% | 0 |
| DML-AIPW, stack | +0.854 | 0.100 | 0.860 | 0.094 | 0.0% | 0 |
| True nuisances, PLR | +0.845 | 0.097 | 0.850 | 0.093 | 0.0% | 0 |
| True nuisances, AIPW | +0.848 | 0.099 | 0.853 | 0.096 | 0.0% | 0 |

#### many controls, n = 500

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.198 | 0.057 | 0.206 | 0.054 | 6.0% | 0 |
| OLS, linear terms | +0.001 | 0.064 | 0.063 | 0.064 | 94.2% | 0 |
| Lasso, single selection | +0.191 | 0.023 | 0.192 | 0.022 | 0.0% | 0 |
| Lasso, double selection | +0.001 | 0.046 | 0.046 | 0.045 | 95.0% | 0 |
| Boosting, plug-in | -0.015 | 0.041 | 0.044 |  |  | 0 |
| Boosting, no cross-fitting | -0.157 | 0.146 | 0.214 | 0.079 | 48.5% | 0 |
| DML-PLR, lasso | +0.008 | 0.050 | 0.051 | 0.047 | 93.5% | 0 |
| DML-PLR, forest | +0.234 | 0.072 | 0.244 | 0.064 | 6.5% | 0 |
| DML-PLR, boosting | +0.077 | 0.065 | 0.101 | 0.062 | 74.2% | 0 |
| DML-PLR, ridge + boosting | +0.034 | 0.066 | 0.074 | 0.047 | 78.8% | 0 |
| DML-PLR, stack | +0.008 | 0.050 | 0.051 | 0.047 | 93.5% | 0 |
| True nuisances, PLR | +0.000 | 0.045 | 0.045 | 0.045 | 95.2% | 0 |

#### interaction, n = 250, 2 folds

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| DML-PLR, lasso | +0.530 | 0.182 | 0.561 | 0.172 | 14.2% | 0 |
| DML-PLR, forest | +0.074 | 0.166 | 0.181 | 0.150 | 89.2% | 0 |
| DML-PLR, boosting | +0.100 | 0.172 | 0.198 | 0.151 | 86.0% | 0 |
| DML-PLR, ridge + boosting | +0.150 | 0.177 | 0.232 | 0.159 | 83.5% | 0 |
| DML-PLR, stack | +0.096 | 0.161 | 0.187 | 0.148 | 86.0% | 0 |
| DML-AIPW, lasso | +0.562 | 0.220 | 0.603 | 0.197 | 16.8% | 0 |
| DML-AIPW, forest | +0.208 | 0.244 | 0.320 | 0.221 | 79.2% | 0 |
| DML-AIPW, boosting | +0.209 | 0.306 | 0.370 | 0.251 | 79.8% | 0 |
| DML-AIPW, ridge + boosting | +0.245 | 0.294 | 0.383 | 0.246 | 75.0% | 0 |
| DML-AIPW, stack | +0.316 | 0.196 | 0.371 | 0.193 | 60.8% | 0 |

#### interaction, n = 250, 10 folds

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| DML-PLR, lasso | +0.530 | 0.174 | 0.558 | 0.172 | 11.2% | 0 |
| DML-PLR, forest | +0.014 | 0.152 | 0.153 | 0.146 | 93.0% | 0 |
| DML-PLR, boosting | +0.037 | 0.157 | 0.161 | 0.148 | 93.5% | 0 |
| DML-PLR, ridge + boosting | +0.082 | 0.159 | 0.179 | 0.153 | 90.2% | 0 |
| DML-PLR, stack | +0.034 | 0.151 | 0.154 | 0.145 | 92.5% | 0 |
| DML-AIPW, lasso | +0.539 | 0.179 | 0.568 | 0.183 | 14.0% | 0 |
| DML-AIPW, forest | +0.052 | 0.201 | 0.207 | 0.211 | 94.0% | 0 |
| DML-AIPW, boosting | +0.133 | 0.195 | 0.236 | 0.206 | 92.5% | 0 |
| DML-AIPW, ridge + boosting | +0.168 | 0.197 | 0.259 | 0.214 | 91.2% | 0 |
| DML-AIPW, stack | +0.155 | 0.181 | 0.238 | 0.181 | 84.2% | 0 |

#### interaction, n = 1,000, 2 folds

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| DML-PLR, lasso | +0.538 | 0.091 | 0.545 | 0.086 | 0.0% | 0 |
| DML-PLR, forest | +0.008 | 0.080 | 0.080 | 0.072 | 92.0% | 0 |
| DML-PLR, boosting | +0.028 | 0.083 | 0.087 | 0.072 | 90.5% | 0 |
| DML-PLR, ridge + boosting | +0.051 | 0.085 | 0.099 | 0.074 | 87.0% | 0 |
| DML-PLR, stack | +0.024 | 0.079 | 0.082 | 0.071 | 90.5% | 0 |
| DML-AIPW, lasso | +0.531 | 0.094 | 0.539 | 0.088 | 0.0% | 0 |
| DML-AIPW, forest | -0.020 | 0.121 | 0.123 | 0.099 | 92.8% | 0 |
| DML-AIPW, boosting | +0.082 | 0.095 | 0.125 | 0.084 | 81.0% | 0 |
| DML-AIPW, ridge + boosting | +0.098 | 0.093 | 0.135 | 0.086 | 77.0% | 0 |
| DML-AIPW, stack | +0.075 | 0.087 | 0.115 | 0.079 | 82.0% | 0 |

#### interaction, n = 1,000, 10 folds

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| DML-PLR, lasso | +0.537 | 0.090 | 0.544 | 0.086 | 0.0% | 0 |
| DML-PLR, forest | +0.002 | 0.075 | 0.075 | 0.071 | 95.0% | 0 |
| DML-PLR, boosting | +0.015 | 0.076 | 0.078 | 0.071 | 92.5% | 0 |
| DML-PLR, ridge + boosting | +0.031 | 0.077 | 0.083 | 0.073 | 92.0% | 0 |
| DML-PLR, stack | +0.012 | 0.075 | 0.076 | 0.071 | 93.8% | 0 |
| DML-AIPW, lasso | +0.528 | 0.090 | 0.536 | 0.088 | 0.0% | 0 |
| DML-AIPW, forest | -0.005 | 0.081 | 0.081 | 0.086 | 96.5% | 0 |
| DML-AIPW, boosting | +0.055 | 0.081 | 0.098 | 0.078 | 88.0% | 0 |
| DML-AIPW, ridge + boosting | +0.066 | 0.081 | 0.105 | 0.079 | 85.2% | 0 |
| DML-AIPW, stack | +0.043 | 0.079 | 0.090 | 0.076 | 90.8% | 0 |

### One series, effect within the period

#### linear, n = 600

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.495 | 0.048 | 0.497 | 0.044 | 0.0% | 0 |
| OLS, current controls | -0.002 | 0.032 | 0.032 | 0.032 | 95.0% | 0 |
| OLS, history | -0.001 | 0.041 | 0.041 | 0.041 | 93.8% | 0 |
| OLS, spline terms of the history | -0.001 | 0.044 | 0.044 | 0.043 | 93.2% | 0 |
| OLS, squares and products of the history | -0.001 | 0.045 | 0.045 | 0.043 | 93.5% | 0 |
| Lasso, double selection | -0.001 | 0.041 | 0.041 | 0.041 | 93.2% | 0 |
| Boosting, plug-in | -0.023 | 0.044 | 0.050 |  |  | 0 |
| DML, shuffled folds, lasso | -0.001 | 0.041 | 0.041 | 0.041 | 94.0% | 0 |
| DML, shuffled folds, forest | +0.043 | 0.047 | 0.064 | 0.046 | 84.8% | 0 |
| DML, shuffled folds, boosting | +0.010 | 0.047 | 0.048 | 0.044 | 94.0% | 0 |
| DML, shuffled folds, ridge + boosting | -0.009 | 0.044 | 0.045 | 0.041 | 93.5% | 0 |
| DML, shuffled folds, stack | -0.002 | 0.042 | 0.042 | 0.041 | 93.8% | 0 |
| DML, forward folds, lasso | -0.001 | 0.048 | 0.048 | 0.045 | 93.5% | 0 |
| DML, forward folds, forest | +0.097 | 0.058 | 0.113 | 0.055 | 58.0% | 0 |
| DML, forward folds, boosting | +0.048 | 0.057 | 0.075 | 0.051 | 80.2% | 0 |
| DML, forward folds, ridge + boosting | -0.012 | 0.050 | 0.051 | 0.045 | 91.5% | 0 |
| DML, forward folds, stack | -0.001 | 0.048 | 0.048 | 0.045 | 93.5% | 0 |
| DML, two-sided folds, lasso | -0.001 | 0.042 | 0.042 | 0.040 | 93.8% | 0 |
| DML, two-sided folds, forest | +0.051 | 0.048 | 0.070 | 0.047 | 81.0% | 0 |
| DML, two-sided folds, boosting | +0.015 | 0.048 | 0.050 | 0.044 | 91.5% | 0 |
| DML, two-sided folds, ridge + boosting | -0.009 | 0.044 | 0.045 | 0.041 | 91.2% | 0 |
| DML, two-sided folds, stack | -0.002 | 0.042 | 0.042 | 0.040 | 94.2% | 0 |
| True nuisances | -0.001 | 0.041 | 0.041 | 0.040 | 93.8% | 0 |

#### interaction, n = 200

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.399 | 0.081 | 0.407 | 0.074 | 0.0% | 0 |
| OLS, current controls | +0.242 | 0.066 | 0.251 | 0.067 | 4.2% | 0 |
| OLS, history | +0.321 | 0.083 | 0.331 | 0.079 | 3.0% | 0 |
| OLS, spline terms of the history | +0.246 | 0.088 | 0.262 | 0.093 | 23.2% | 0 |
| OLS, squares and products of the history | +0.257 | 0.099 | 0.276 | 0.097 | 25.8% | 0 |
| Lasso, double selection | +0.313 | 0.085 | 0.324 | 0.081 | 3.5% | 0 |
| Boosting, plug-in | -0.046 | 0.078 | 0.091 |  |  | 0 |
| DML, shuffled folds, lasso | +0.318 | 0.085 | 0.329 | 0.078 | 4.0% | 0 |
| DML, shuffled folds, forest | +0.021 | 0.089 | 0.091 | 0.075 | 89.0% | 0 |
| DML, shuffled folds, boosting | +0.026 | 0.078 | 0.082 | 0.075 | 92.2% | 0 |
| DML, shuffled folds, ridge + boosting | +0.098 | 0.079 | 0.126 | 0.074 | 74.5% | 0 |
| DML, shuffled folds, stack | +0.046 | 0.076 | 0.089 | 0.073 | 89.2% | 0 |
| DML, forward folds, lasso | +0.318 | 0.108 | 0.335 | 0.091 | 11.5% | 0 |
| DML, forward folds, forest | +0.173 | 0.103 | 0.201 | 0.091 | 53.8% | 0 |
| DML, forward folds, boosting | +0.179 | 0.094 | 0.202 | 0.090 | 50.5% | 0 |
| DML, forward folds, ridge + boosting | +0.201 | 0.092 | 0.221 | 0.088 | 38.5% | 0 |
| DML, forward folds, stack | +0.182 | 0.091 | 0.203 | 0.087 | 44.0% | 0 |
| DML, two-sided folds, lasso | +0.326 | 0.088 | 0.337 | 0.078 | 3.5% | 0 |
| DML, two-sided folds, forest | +0.028 | 0.093 | 0.097 | 0.075 | 87.2% | 0 |
| DML, two-sided folds, boosting | +0.028 | 0.082 | 0.086 | 0.073 | 90.8% | 0 |
| DML, two-sided folds, ridge + boosting | +0.102 | 0.081 | 0.130 | 0.074 | 72.0% | 0 |
| DML, two-sided folds, stack | +0.054 | 0.078 | 0.094 | 0.072 | 85.5% | 0 |
| True nuisances | +0.002 | 0.069 | 0.069 | 0.069 | 93.0% | 0 |

#### interaction, n = 600

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.404 | 0.046 | 0.406 | 0.044 | 0.0% | 0 |
| OLS, current controls | +0.247 | 0.039 | 0.250 | 0.038 | 0.0% | 0 |
| OLS, history | +0.324 | 0.045 | 0.327 | 0.045 | 0.0% | 0 |
| OLS, spline terms of the history | +0.257 | 0.044 | 0.260 | 0.047 | 0.0% | 0 |
| OLS, squares and products of the history | +0.259 | 0.047 | 0.263 | 0.048 | 0.0% | 0 |
| Lasso, double selection | +0.324 | 0.044 | 0.327 | 0.045 | 0.0% | 0 |
| Boosting, plug-in | -0.004 | 0.044 | 0.045 |  |  | 0 |
| DML, shuffled folds, lasso | +0.324 | 0.045 | 0.327 | 0.045 | 0.0% | 0 |
| DML, shuffled folds, forest | -0.021 | 0.044 | 0.049 | 0.043 | 91.8% | 0 |
| DML, shuffled folds, boosting | -0.004 | 0.045 | 0.045 | 0.042 | 93.2% | 0 |
| DML, shuffled folds, ridge + boosting | +0.040 | 0.044 | 0.060 | 0.042 | 82.2% | 0 |
| DML, shuffled folds, stack | +0.004 | 0.042 | 0.042 | 0.041 | 95.0% | 0 |
| DML, forward folds, lasso | +0.326 | 0.052 | 0.330 | 0.050 | 0.0% | 0 |
| DML, forward folds, forest | +0.011 | 0.060 | 0.061 | 0.048 | 88.5% | 0 |
| DML, forward folds, boosting | +0.020 | 0.054 | 0.057 | 0.047 | 91.0% | 0 |
| DML, forward folds, ridge + boosting | +0.077 | 0.054 | 0.094 | 0.048 | 62.5% | 0 |
| DML, forward folds, stack | +0.038 | 0.052 | 0.064 | 0.046 | 85.0% | 0 |
| DML, two-sided folds, lasso | +0.327 | 0.046 | 0.330 | 0.045 | 0.0% | 0 |
| DML, two-sided folds, forest | -0.020 | 0.044 | 0.049 | 0.043 | 91.2% | 0 |
| DML, two-sided folds, boosting | -0.005 | 0.045 | 0.045 | 0.042 | 93.5% | 0 |
| DML, two-sided folds, ridge + boosting | +0.039 | 0.045 | 0.060 | 0.042 | 81.0% | 0 |
| DML, two-sided folds, stack | +0.005 | 0.042 | 0.042 | 0.041 | 94.8% | 0 |
| True nuisances | +0.000 | 0.041 | 0.041 | 0.041 | 96.0% | 0 |

#### interaction, n = 2,000

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.401 | 0.026 | 0.401 | 0.024 | 0.0% | 0 |
| OLS, current controls | +0.245 | 0.023 | 0.246 | 0.021 | 0.0% | 0 |
| OLS, history | +0.326 | 0.026 | 0.327 | 0.025 | 0.0% | 0 |
| OLS, spline terms of the history | +0.261 | 0.025 | 0.262 | 0.025 | 0.0% | 0 |
| OLS, squares and products of the history | +0.263 | 0.026 | 0.264 | 0.026 | 0.0% | 0 |
| Lasso, double selection | +0.327 | 0.026 | 0.328 | 0.025 | 0.0% | 0 |
| Boosting, plug-in | +0.006 | 0.024 | 0.025 |  |  | 0 |
| DML, shuffled folds, lasso | +0.326 | 0.026 | 0.327 | 0.024 | 0.0% | 0 |
| DML, shuffled folds, forest | -0.012 | 0.024 | 0.027 | 0.023 | 92.8% | 0 |
| DML, shuffled folds, boosting | -0.003 | 0.024 | 0.024 | 0.023 | 94.2% | 0 |
| DML, shuffled folds, ridge + boosting | +0.019 | 0.023 | 0.030 | 0.023 | 85.8% | 0 |
| DML, shuffled folds, stack | +0.002 | 0.023 | 0.023 | 0.023 | 95.5% | 0 |
| DML, forward folds, lasso | +0.327 | 0.028 | 0.328 | 0.027 | 0.0% | 0 |
| DML, forward folds, forest | -0.016 | 0.028 | 0.032 | 0.026 | 88.8% | 0 |
| DML, forward folds, boosting | -0.003 | 0.026 | 0.026 | 0.025 | 94.2% | 0 |
| DML, forward folds, ridge + boosting | +0.031 | 0.027 | 0.041 | 0.025 | 75.8% | 0 |
| DML, forward folds, stack | +0.005 | 0.026 | 0.026 | 0.025 | 94.8% | 0 |
| DML, two-sided folds, lasso | +0.327 | 0.026 | 0.328 | 0.025 | 0.0% | 0 |
| DML, two-sided folds, forest | -0.010 | 0.024 | 0.026 | 0.023 | 90.5% | 0 |
| DML, two-sided folds, boosting | -0.002 | 0.024 | 0.024 | 0.023 | 95.0% | 0 |
| DML, two-sided folds, ridge + boosting | +0.019 | 0.023 | 0.030 | 0.023 | 86.0% | 0 |
| DML, two-sided folds, stack | +0.003 | 0.023 | 0.023 | 0.023 | 94.8% | 0 |
| True nuisances | +0.002 | 0.022 | 0.022 | 0.022 | 96.2% | 0 |

#### persistent, n = 600

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.847 | 0.099 | 0.853 | 0.040 | 0.0% | 0 |
| OLS, current controls | -0.001 | 0.030 | 0.030 | 0.031 | 96.0% | 0 |
| OLS, history | -0.001 | 0.040 | 0.039 | 0.041 | 95.0% | 0 |
| OLS, spline terms of the history | -0.001 | 0.042 | 0.042 | 0.043 | 94.5% | 0 |
| OLS, squares and products of the history | -0.002 | 0.042 | 0.042 | 0.043 | 95.8% | 0 |
| Lasso, double selection | -0.001 | 0.039 | 0.039 | 0.040 | 94.8% | 0 |
| Boosting, plug-in | +0.004 | 0.105 | 0.105 |  |  | 0 |
| DML, shuffled folds, lasso | -0.001 | 0.040 | 0.040 | 0.041 | 95.5% | 0 |
| DML, shuffled folds, forest | +0.339 | 0.074 | 0.347 | 0.055 | 0.5% | 0 |
| DML, shuffled folds, boosting | +0.186 | 0.071 | 0.199 | 0.053 | 12.8% | 0 |
| DML, shuffled folds, ridge + boosting | -0.006 | 0.041 | 0.041 | 0.041 | 94.2% | 0 |
| DML, shuffled folds, stack | -0.001 | 0.040 | 0.040 | 0.041 | 95.2% | 0 |
| DML, forward folds, lasso | +0.002 | 0.080 | 0.080 | 0.048 | 86.2% | 0 |
| DML, forward folds, forest | +0.642 | 0.245 | 0.687 | 0.100 | 6.0% | 0 |
| DML, forward folds, boosting | +0.615 | 0.218 | 0.652 | 0.090 | 2.8% | 0 |
| DML, forward folds, ridge + boosting | -0.011 | 0.087 | 0.088 | 0.049 | 82.8% | 0 |
| DML, forward folds, stack | +0.001 | 0.069 | 0.069 | 0.047 | 88.8% | 0 |
| DML, two-sided folds, lasso | -0.001 | 0.041 | 0.041 | 0.040 | 94.8% | 0 |
| DML, two-sided folds, forest | +0.468 | 0.215 | 0.515 | 0.095 | 5.0% | 0 |
| DML, two-sided folds, boosting | +0.412 | 0.204 | 0.460 | 0.091 | 7.5% | 0 |
| DML, two-sided folds, ridge + boosting | -0.008 | 0.044 | 0.044 | 0.041 | 93.8% | 0 |
| DML, two-sided folds, stack | -0.001 | 0.041 | 0.041 | 0.040 | 94.5% | 0 |
| True nuisances | -0.000 | 0.039 | 0.039 | 0.040 | 95.0% | 0 |

#### feedback, n = 600

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | -0.212 | 0.059 | 0.220 | 0.064 | 7.2% | 0 |
| OLS, current controls | -0.450 | 0.036 | 0.451 | 0.038 | 0.0% | 0 |
| OLS, history | +0.000 | 0.042 | 0.042 | 0.041 | 94.5% | 0 |
| OLS, spline terms of the history | +0.000 | 0.045 | 0.045 | 0.043 | 94.2% | 0 |
| OLS, squares and products of the history | -0.000 | 0.045 | 0.045 | 0.043 | 93.8% | 0 |
| Lasso, double selection | -0.000 | 0.042 | 0.042 | 0.041 | 94.8% | 0 |
| Boosting, plug-in | -0.209 | 0.049 | 0.214 |  |  | 0 |
| DML, shuffled folds, lasso | -0.002 | 0.042 | 0.042 | 0.041 | 92.8% | 0 |
| DML, shuffled folds, forest | -0.066 | 0.050 | 0.083 | 0.048 | 70.5% | 0 |
| DML, shuffled folds, boosting | -0.060 | 0.051 | 0.078 | 0.044 | 69.8% | 0 |
| DML, shuffled folds, ridge + boosting | -0.008 | 0.044 | 0.044 | 0.041 | 92.5% | 0 |
| DML, shuffled folds, stack | -0.003 | 0.042 | 0.042 | 0.041 | 93.2% | 0 |
| DML, forward folds, lasso | -0.005 | 0.047 | 0.047 | 0.045 | 93.2% | 0 |
| DML, forward folds, forest | -0.072 | 0.059 | 0.093 | 0.050 | 66.0% | 0 |
| DML, forward folds, boosting | -0.092 | 0.058 | 0.108 | 0.050 | 50.7% | 0 |
| DML, forward folds, ridge + boosting | -0.012 | 0.049 | 0.051 | 0.045 | 91.0% | 0 |
| DML, forward folds, stack | -0.005 | 0.046 | 0.047 | 0.045 | 92.8% | 0 |
| DML, two-sided folds, lasso | -0.002 | 0.043 | 0.043 | 0.041 | 94.2% | 0 |
| DML, two-sided folds, forest | -0.065 | 0.051 | 0.082 | 0.044 | 66.0% | 0 |
| DML, two-sided folds, boosting | -0.063 | 0.049 | 0.079 | 0.043 | 67.5% | 0 |
| DML, two-sided folds, ridge + boosting | -0.008 | 0.043 | 0.043 | 0.041 | 93.5% | 0 |
| DML, two-sided folds, stack | -0.003 | 0.042 | 0.043 | 0.041 | 93.5% | 0 |
| True nuisances | -0.000 | 0.042 | 0.042 | 0.040 | 94.0% | 0 |

#### moving sums, n = 600

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.326 | 0.054 | 0.330 | 0.050 | 0.0% | 0 |
| OLS, current controls | -0.001 | 0.042 | 0.042 | 0.039 | 92.2% | 0 |
| OLS, history | +0.002 | 0.041 | 0.041 | 0.039 | 93.8% | 0 |
| OLS, spline terms of the history | +0.003 | 0.042 | 0.042 | 0.040 | 94.8% | 0 |
| OLS, squares and products of the history | +0.002 | 0.044 | 0.044 | 0.040 | 93.0% | 0 |
| Lasso, double selection | +0.092 | 0.059 | 0.110 | 0.050 | 53.2% | 0 |
| Boosting, plug-in | -0.184 | 0.056 | 0.192 |  |  | 0 |
| DML, shuffled folds, lasso | +0.001 | 0.041 | 0.041 | 0.034 | 90.2% | 0 |
| DML, shuffled folds, forest | +0.178 | 0.059 | 0.188 | 0.049 | 8.5% | 0 |
| DML, shuffled folds, boosting | +0.032 | 0.055 | 0.064 | 0.044 | 81.2% | 0 |
| DML, shuffled folds, ridge + boosting | -0.006 | 0.042 | 0.042 | 0.035 | 89.5% | 0 |
| DML, shuffled folds, stack | +0.000 | 0.042 | 0.041 | 0.034 | 90.2% | 0 |
| DML, forward folds, lasso | -0.005 | 0.047 | 0.047 | 0.043 | 92.5% | 0 |
| DML, forward folds, forest | +0.204 | 0.076 | 0.218 | 0.066 | 16.8% | 0 |
| DML, forward folds, boosting | +0.051 | 0.070 | 0.087 | 0.063 | 85.2% | 0 |
| DML, forward folds, ridge + boosting | -0.012 | 0.047 | 0.049 | 0.043 | 92.0% | 0 |
| DML, forward folds, stack | -0.004 | 0.047 | 0.047 | 0.043 | 92.2% | 0 |
| DML, two-sided folds, lasso | +0.001 | 0.041 | 0.041 | 0.039 | 93.5% | 0 |
| DML, two-sided folds, forest | +0.186 | 0.060 | 0.195 | 0.056 | 11.2% | 0 |
| DML, two-sided folds, boosting | +0.034 | 0.057 | 0.066 | 0.054 | 90.0% | 0 |
| DML, two-sided folds, ridge + boosting | -0.005 | 0.041 | 0.042 | 0.039 | 92.5% | 0 |
| DML, two-sided folds, stack | +0.000 | 0.041 | 0.041 | 0.039 | 94.0% | 0 |

#### hidden, n = 600

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.506 | 0.038 | 0.508 | 0.037 | 0.0% | 0 |
| OLS, current controls | +0.241 | 0.036 | 0.244 | 0.030 | 0.0% | 0 |
| OLS, history | +0.182 | 0.041 | 0.186 | 0.040 | 0.8% | 0 |
| OLS, spline terms of the history | +0.181 | 0.043 | 0.186 | 0.042 | 1.5% | 0 |
| OLS, squares and products of the history | +0.181 | 0.043 | 0.186 | 0.042 | 2.0% | 0 |
| Lasso, double selection | +0.214 | 0.042 | 0.218 | 0.040 | 0.0% | 0 |
| Boosting, plug-in | +0.154 | 0.040 | 0.159 |  |  | 0 |
| DML, shuffled folds, lasso | +0.181 | 0.042 | 0.186 | 0.040 | 0.8% | 0 |
| DML, shuffled folds, forest | +0.256 | 0.047 | 0.261 | 0.045 | 0.0% | 0 |
| DML, shuffled folds, boosting | +0.199 | 0.047 | 0.205 | 0.043 | 0.2% | 0 |
| DML, shuffled folds, ridge + boosting | +0.173 | 0.042 | 0.178 | 0.040 | 1.8% | 0 |
| DML, shuffled folds, stack | +0.180 | 0.042 | 0.185 | 0.040 | 1.0% | 0 |
| DML, forward folds, lasso | +0.192 | 0.049 | 0.198 | 0.045 | 2.0% | 0 |
| DML, forward folds, forest | +0.316 | 0.056 | 0.321 | 0.053 | 0.0% | 0 |
| DML, forward folds, boosting | +0.247 | 0.058 | 0.254 | 0.050 | 0.8% | 0 |
| DML, forward folds, ridge + boosting | +0.184 | 0.048 | 0.190 | 0.045 | 2.2% | 0 |
| DML, forward folds, stack | +0.192 | 0.048 | 0.198 | 0.045 | 1.8% | 0 |
| DML, two-sided folds, lasso | +0.187 | 0.042 | 0.192 | 0.040 | 0.5% | 0 |
| DML, two-sided folds, forest | +0.275 | 0.049 | 0.279 | 0.047 | 0.0% | 0 |
| DML, two-sided folds, boosting | +0.216 | 0.051 | 0.222 | 0.044 | 0.2% | 0 |
| DML, two-sided folds, ridge + boosting | +0.180 | 0.043 | 0.185 | 0.040 | 1.5% | 0 |
| DML, two-sided folds, stack | +0.186 | 0.042 | 0.191 | 0.040 | 0.5% | 0 |

#### many series, n = 200

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| No controls | +0.123 | 0.073 | 0.142 | 0.061 | 49.2% | 0 |
| OLS, current controls | -0.002 | 0.056 | 0.056 | 0.051 | 91.8% | 0 |
| OLS, history | +0.001 | 0.097 | 0.097 | 0.092 | 93.0% | 0 |
| Lasso, double selection | -0.006 | 0.086 | 0.086 | 0.081 | 90.5% | 0 |
| Boosting, plug-in | -0.173 | 0.061 | 0.183 |  |  | 0 |
| DML, shuffled folds, lasso | +0.014 | 0.081 | 0.082 | 0.074 | 90.2% | 0 |
| DML, shuffled folds, forest | +0.089 | 0.081 | 0.120 | 0.073 | 76.2% | 0 |
| DML, shuffled folds, boosting | +0.034 | 0.093 | 0.099 | 0.081 | 87.5% | 0 |
| DML, shuffled folds, ridge + boosting | +0.035 | 0.089 | 0.096 | 0.071 | 86.2% | 0 |
| DML, shuffled folds, stack | +0.017 | 0.080 | 0.082 | 0.074 | 90.0% | 0 |
| DML, forward folds, lasso | +0.044 | 0.183 | 0.188 | 0.119 | 78.8% | 0 |
| DML, forward folds, forest | +0.111 | 0.096 | 0.147 | 0.084 | 68.2% | 0 |
| DML, forward folds, boosting | +0.093 | 0.098 | 0.135 | 0.085 | 75.2% | 0 |
| DML, forward folds, ridge + boosting | +0.054 | 0.117 | 0.128 | 0.089 | 80.0% | 0 |
| DML, forward folds, stack | +0.055 | 0.153 | 0.162 | 0.110 | 78.5% | 0 |
| DML, two-sided folds, lasso | +0.022 | 0.092 | 0.095 | 0.074 | 86.0% | 0 |
| DML, two-sided folds, forest | +0.099 | 0.087 | 0.131 | 0.077 | 73.5% | 0 |
| DML, two-sided folds, boosting | +0.057 | 0.099 | 0.114 | 0.084 | 83.8% | 0 |
| DML, two-sided folds, ridge + boosting | +0.012 | 0.109 | 0.110 | 0.072 | 79.2% | 0 |
| DML, two-sided folds, stack | +0.023 | 0.092 | 0.095 | 0.074 | 85.8% | 0 |
| True nuisances | +0.008 | 0.073 | 0.073 | 0.069 | 92.0% | 0 |

### One series, effect after several periods

#### linear, n = 600, horizon 0 (effect 1.000)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| Local projection | +0.001 | 0.041 | 0.041 | 0.041 | 94.2% | 0 |
| Vector autoregression | +0.001 | 0.041 | 0.041 | 0.041 | 94.8% | 0 |
| DML local projection, lasso | -0.001 | 0.045 | 0.045 | 0.045 | 95.0% | 0 |
| DML local projection, forest | +0.248 | 0.087 | 0.263 | 0.082 | 10.8% | 0 |
| DML local projection, boosting | +0.120 | 0.081 | 0.145 | 0.071 | 61.3% | 0 |
| DML local projection, ridge + boosting | -0.014 | 0.046 | 0.048 | 0.046 | 94.2% | 0 |

#### linear, n = 600, horizon 1 (effect 1.000)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| Local projection | -0.013 | 0.089 | 0.090 | 0.092 | 95.0% | 0 |
| Vector autoregression | -0.011 | 0.080 | 0.080 | 0.083 | 96.0% | 0 |
| DML local projection, lasso | +0.020 | 0.106 | 0.108 | 0.102 | 94.8% | 0 |
| DML local projection, forest | +0.255 | 0.129 | 0.286 | 0.122 | 42.8% | 0 |
| DML local projection, boosting | +0.148 | 0.125 | 0.193 | 0.117 | 75.5% | 0 |
| DML local projection, ridge + boosting | +0.006 | 0.104 | 0.104 | 0.102 | 93.8% | 0 |

#### linear, n = 600, horizon 4 (effect 0.312)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| Local projection | -0.023 | 0.174 | 0.175 | 0.170 | 93.8% | 0 |
| Vector autoregression | -0.017 | 0.116 | 0.118 | 0.116 | 95.5% | 0 |
| DML local projection, lasso | +0.059 | 0.212 | 0.220 | 0.203 | 94.0% | 0 |
| DML local projection, forest | +0.160 | 0.218 | 0.270 | 0.200 | 85.8% | 0 |
| DML local projection, boosting | +0.139 | 0.229 | 0.268 | 0.205 | 88.0% | 0 |
| DML local projection, ridge + boosting | +0.035 | 0.216 | 0.219 | 0.204 | 93.0% | 0 |

#### linear, n = 600, horizon 8 (effect 0.035)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| Local projection | +0.012 | 0.184 | 0.185 | 0.182 | 94.5% | 0 |
| Vector autoregression | -0.002 | 0.053 | 0.053 | 0.050 | 94.2% | 0 |
| DML local projection, lasso | +0.049 | 0.228 | 0.233 | 0.218 | 93.0% | 0 |
| DML local projection, forest | +0.101 | 0.230 | 0.251 | 0.217 | 91.2% | 0 |
| DML local projection, boosting | +0.089 | 0.235 | 0.251 | 0.220 | 91.8% | 0 |
| DML local projection, ridge + boosting | +0.043 | 0.235 | 0.238 | 0.222 | 91.8% | 0 |

#### interaction, n = 600, horizon 0 (effect 1.000)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| Local projection | +0.326 | 0.047 | 0.329 | 0.045 | 0.0% | 0 |
| Vector autoregression | +0.326 | 0.047 | 0.329 | 0.046 | 0.0% | 0 |
| DML local projection, lasso | +0.328 | 0.053 | 0.332 | 0.051 | 0.0% | 0 |
| DML local projection, forest | +0.184 | 0.076 | 0.199 | 0.067 | 23.2% | 0 |
| DML local projection, boosting | +0.102 | 0.074 | 0.126 | 0.061 | 58.5% | 0 |
| DML local projection, ridge + boosting | +0.078 | 0.057 | 0.097 | 0.050 | 64.2% | 0 |

#### interaction, n = 600, horizon 1 (effect 1.000)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| Local projection | +0.219 | 0.085 | 0.235 | 0.084 | 26.0% | 0 |
| Vector autoregression | +0.197 | 0.076 | 0.211 | 0.075 | 26.0% | 0 |
| DML local projection, lasso | +0.263 | 0.103 | 0.282 | 0.096 | 23.5% | 0 |
| DML local projection, forest | +0.129 | 0.119 | 0.176 | 0.109 | 79.0% | 0 |
| DML local projection, boosting | +0.091 | 0.119 | 0.150 | 0.108 | 85.8% | 0 |
| DML local projection, ridge + boosting | +0.114 | 0.109 | 0.157 | 0.100 | 75.5% | 0 |

#### interaction, n = 600, horizon 4 (effect 0.312)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| Local projection | +0.038 | 0.135 | 0.140 | 0.129 | 91.5% | 0 |
| Vector autoregression | +0.070 | 0.088 | 0.112 | 0.090 | 90.2% | 0 |
| DML local projection, lasso | +0.117 | 0.171 | 0.207 | 0.156 | 87.0% | 0 |
| DML local projection, forest | +0.083 | 0.179 | 0.197 | 0.165 | 91.8% | 0 |
| DML local projection, boosting | +0.077 | 0.179 | 0.195 | 0.168 | 93.2% | 0 |
| DML local projection, ridge + boosting | +0.072 | 0.177 | 0.191 | 0.163 | 92.2% | 0 |

#### interaction, n = 600, horizon 8 (effect 0.035)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| Local projection | -0.007 | 0.135 | 0.135 | 0.134 | 94.2% | 0 |
| Vector autoregression | +0.019 | 0.041 | 0.045 | 0.043 | 96.8% | 0 |
| DML local projection, lasso | +0.047 | 0.171 | 0.177 | 0.159 | 93.2% | 0 |
| DML local projection, forest | +0.041 | 0.188 | 0.192 | 0.173 | 92.2% | 0 |
| DML local projection, boosting | +0.034 | 0.189 | 0.192 | 0.176 | 92.8% | 0 |
| DML local projection, ridge + boosting | +0.020 | 0.178 | 0.179 | 0.171 | 94.2% | 0 |

### Panel with unit effects

#### linear, n = 100

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| Pooled OLS, linear terms | +0.988 | 0.081 | 0.992 | 0.080 | 0.0% | 0 |
| First differences, linear terms | +0.001 | 0.053 | 0.053 | 0.052 | 95.0% | 0 |
| Unit effects, linear terms | -0.000 | 0.044 | 0.044 | 0.044 | 94.0% | 0 |
| Unit effects, cubic terms | -0.001 | 0.044 | 0.044 | 0.044 | 93.8% | 0 |
| PanelDML, ridge | -0.001 | 0.045 | 0.045 | 0.044 | 93.5% | 0 |
| PanelDML, lasso | -0.001 | 0.044 | 0.044 | 0.044 | 93.2% | 0 |

#### square, n = 100

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| Pooled OLS, linear terms | +1.379 | 0.052 | 1.380 | 0.049 | 0.0% | 0 |
| First differences, linear terms | +1.129 | 0.076 | 1.132 | 0.074 | 0.0% | 0 |
| Unit effects, linear terms | +1.128 | 0.070 | 1.130 | 0.068 | 0.0% | 0 |
| Unit effects, cubic terms | -0.003 | 0.047 | 0.047 | 0.044 | 93.8% | 0 |
| PanelDML, ridge | -0.003 | 0.047 | 0.047 | 0.044 | 92.8% | 0 |
| PanelDML, lasso | -0.003 | 0.048 | 0.048 | 0.045 | 93.0% | 0 |

### Treatments over three periods

#### linear, n = 500, period 1 (effect 0.800)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| All treatments, no controls | -0.168 | 0.060 | 0.178 | 0.062 | 21.8% | 0 |
| All treatments, first state | -0.223 | 0.072 | 0.234 | 0.073 | 13.0% | 0 |
| All treatments, every state | -0.300 | 0.055 | 0.305 | 0.053 | 0.0% | 0 |
| Linear g-estimation | +0.008 | 0.096 | 0.096 | 0.098 | 95.8% | 0 |
| Dynamic DML, lasso | +0.008 | 0.096 | 0.096 | 0.098 | 95.8% | 0 |
| Dynamic DML, forest | -0.017 | 0.088 | 0.090 | 0.089 | 94.8% | 0 |
| Dynamic DML, boosting | -0.023 | 0.101 | 0.103 | 0.094 | 92.8% | 0 |
| Dynamic DML, ridge + boosting | +0.005 | 0.100 | 0.100 | 0.100 | 95.5% | 0 |

#### linear, n = 500, period 2 (effect 1.100)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| All treatments, no controls | +0.095 | 0.064 | 0.115 | 0.060 | 61.8% | 0 |
| All treatments, first state | +0.073 | 0.068 | 0.099 | 0.062 | 77.2% | 0 |
| All treatments, every state | -0.602 | 0.055 | 0.604 | 0.053 | 0.0% | 0 |
| Linear g-estimation | -0.003 | 0.087 | 0.087 | 0.080 | 92.0% | 0 |
| Dynamic DML, lasso | -0.003 | 0.088 | 0.088 | 0.080 | 91.8% | 0 |
| Dynamic DML, forest | +0.006 | 0.082 | 0.082 | 0.076 | 92.2% | 0 |
| Dynamic DML, boosting | +0.007 | 0.092 | 0.092 | 0.079 | 90.2% | 0 |
| Dynamic DML, ridge + boosting | -0.012 | 0.089 | 0.090 | 0.081 | 91.0% | 0 |

#### linear, n = 500, period 3 (effect 0.500)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| All treatments, no controls | +0.853 | 0.050 | 0.855 | 0.051 | 0.0% | 0 |
| All treatments, first state | +0.849 | 0.050 | 0.850 | 0.051 | 0.0% | 0 |
| All treatments, every state | -0.001 | 0.044 | 0.044 | 0.045 | 96.2% | 0 |
| Linear g-estimation | -0.001 | 0.044 | 0.044 | 0.045 | 96.2% | 0 |
| Dynamic DML, lasso | -0.000 | 0.044 | 0.044 | 0.045 | 96.2% | 0 |
| Dynamic DML, forest | +0.163 | 0.053 | 0.171 | 0.056 | 15.0% | 0 |
| Dynamic DML, boosting | +0.100 | 0.056 | 0.115 | 0.055 | 54.0% | 0 |
| Dynamic DML, ridge + boosting | -0.006 | 0.044 | 0.045 | 0.045 | 95.8% | 0 |

#### interaction, n = 500, period 1 (effect 0.800)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| All treatments, no controls | -0.164 | 0.059 | 0.174 | 0.062 | 24.0% | 0 |
| All treatments, first state | -0.189 | 0.063 | 0.199 | 0.068 | 21.0% | 0 |
| All treatments, every state | -0.308 | 0.059 | 0.314 | 0.063 | 0.0% | 0 |
| Linear g-estimation | -0.037 | 0.074 | 0.082 | 0.076 | 93.2% | 0 |
| Dynamic DML, lasso | -0.036 | 0.073 | 0.082 | 0.076 | 93.5% | 0 |
| Dynamic DML, forest | +0.003 | 0.089 | 0.088 | 0.088 | 93.5% | 0 |
| Dynamic DML, boosting | -0.040 | 0.094 | 0.102 | 0.088 | 90.8% | 0 |
| Dynamic DML, ridge + boosting | -0.015 | 0.094 | 0.095 | 0.091 | 93.5% | 0 |

#### interaction, n = 500, period 2 (effect 1.100)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| All treatments, no controls | +0.096 | 0.058 | 0.112 | 0.060 | 64.8% | 0 |
| All treatments, first state | +0.087 | 0.059 | 0.105 | 0.061 | 70.0% | 0 |
| All treatments, every state | -0.598 | 0.058 | 0.601 | 0.063 | 0.0% | 0 |
| Linear g-estimation | +0.159 | 0.068 | 0.173 | 0.069 | 35.5% | 0 |
| Dynamic DML, lasso | +0.158 | 0.069 | 0.172 | 0.069 | 37.0% | 0 |
| Dynamic DML, forest | -0.056 | 0.074 | 0.093 | 0.074 | 88.2% | 0 |
| Dynamic DML, boosting | +0.018 | 0.084 | 0.086 | 0.076 | 91.5% | 0 |
| Dynamic DML, ridge + boosting | +0.022 | 0.081 | 0.084 | 0.076 | 92.0% | 0 |

#### interaction, n = 500, period 3 (effect 0.500)

| Method | Bias | SD | RMSE | Mean SE | Coverage | Failed |
|---|---|---|---|---|---|---|
| All treatments, no controls | +0.814 | 0.050 | 0.815 | 0.052 | 0.0% | 0 |
| All treatments, first state | +0.812 | 0.050 | 0.813 | 0.052 | 0.0% | 0 |
| All treatments, every state | +0.293 | 0.045 | 0.297 | 0.048 | 0.0% | 0 |
| Linear g-estimation | +0.293 | 0.045 | 0.297 | 0.047 | 0.0% | 0 |
| Dynamic DML, lasso | +0.294 | 0.045 | 0.298 | 0.047 | 0.0% | 0 |
| Dynamic DML, forest | +0.149 | 0.052 | 0.158 | 0.053 | 19.2% | 0 |
| Dynamic DML, boosting | +0.124 | 0.057 | 0.137 | 0.052 | 35.2% | 0 |
| Dynamic DML, ridge + boosting | +0.058 | 0.048 | 0.075 | 0.045 | 73.8% | 0 |
