# Causal & Statistical Assumptions

What each estimator assumes, where the manuscript develops it, and what the
code does (warn vs raise) when an assumption is at risk. Runtime behavior,
tests, and primary literature outrank this file if they ever disagree.

## Shared (all PLR-style estimators)

| Assumption | Meaning here | On violation |
|---|---|---|
| Partially linear outcome | `Y = theta*T + g(X) + e`, scalar constant `theta` | Not testable; chapter 3 discusses misspecification |
| Unconfoundedness given controls | `E[e | T, X] = 0` (with lags where applicable) | Not testable; sensitivity tools in `dml_ts/sensitivity/` |
| Overlap / treatment variation | residualized T retains variation | ALL estimators RAISE when residual variation ~0; TemporalPLRDML additionally WARNS when weak (the others stay silent today) |
| Nuisance learnability | `m(X)`, `l(X)` estimable at adequate rates | TemporalPLRDML WARNS on poor cross-validated nuisance R² (threshold -0.25); `double_ml`/FWL/Robinson compute R² but do not warn |

## `double_ml` (cross-sectional / i.i.d.-style)

- I.i.d. sampling; K-fold cross-fitting valid. Influence-function variance
  `Var(psi)/n` assumes no serial correlation — do not use on time series
  (that is `TemporalPLRDML`'s job).

For binary treatment with covariate-specific effects, the PLR coefficient weights
each effect by the conditional treatment variance. With two equally populated
groups, propensities 0.1 and 0.5, and effects 0 and 2, the coefficient is
1.470588 even with the population nuisance functions. The population ATE is
1. The binary AIPW score in the insurance pipeline targets the population mean
contrast under exchangeability and overlap. [Executable comparisons](test/dml/test_scientific_oracles.py)

## `TemporalPLRDML` (+ `RollingWindowDML`)

- **Sequential exogeneity** with lagged treatment controls (chapter 5). This is
  scalar PLR DML with lags as controls — NOT recursive dynamic g-estimation and
  it does not estimate period-specific effects.
- **Temporal cross-fitting**: by default the nuisances are trained strictly on the past, and
  early rows without out-of-fold predictions are excluded (counts reported on the result).
  With `cv_strategy="two_sided"` they are trained on both sides of the scored block, less a
  gap. That needs relations that stay the same over time, and dependence that dies out with
  distance (chapter 5).
- **HAC inference**: influence scores may be serially correlated; Newey-West
  long-run variance with data-driven bandwidth. SE = sqrt(Omega_hat / n)
  (issue #7 fixed the sqrt(n) understatement).
- **Stationarity, cointegration**: documented risks — diagnostics may WARN but
  do not block estimation at this milestone.
- `RollingWindowDML` additionally assumes effects vary slowly relative to the
  window; windows that fail to fit are skipped WITH a RuntimeWarning naming
  each skipped center, and reported estimates keep their correct time centers
  (the silent skip-and-misalign hazard was fixed in 1.1.0, issue #10).

## `PanelDML`

- A static partially linear panel model with additive unit effects and one effect for every
  unit and period: no feedback from past outcomes to the treatment or the controls, no
  lagged outcome or treatment in the equations (Clarke and Polselli 2026, Assumptions 3.1 to
  3.5). Period effects are additive when `fixed_effects="twoway"`.
- The **nuisance treatment is a required argument**, and each one adds its own condition:
  `basis_within` needs the nuisance functions in the span of a cubic polynomial dictionary
  of the controls, and few enough controls for a linear learner to fit that dictionary (219
  columns for nine controls); `cre` needs the unit effects to depend on the controls through
  their unit means (Mundlak); `first_difference` needs only the model above, uses
  consecutive periods and drops a row after a gap.
- **Supported is `basis_within` with a cross-validated linear learner** (`RidgeCV`,
  `LassoCV`), by the owner's decision of 2026-11-29 after the study in
  `docs/audits/2026-11-28_paneldml_study`: with one control, six periods and 80 or 160
  units its interval covered in 93 to 96% of 1,000 panels in each gating cell whose model
  holds (all but the cell with a unit-specific slope, below). The study draws no verdict
  by its own validity rule, so these are measurements and not a pass. `cre` and
  `first_difference` are **not validated**: every fit with them warns, and the package's
  forest and boosting are refused by name under them.
- **No slope of the controls that differs from unit to unit.** It is outside the model, and
  no treatment removes it: an effect of 2 was estimated 0.26 too high, with intervals that
  covered in fewer than 1% of the panels. With feedback the interval covered in 86%, with 20
  units in 89.2 to 89.5%.
- Period effects are projected out exactly only under `basis_within`. Under `cre` (period
  means of the controls and the treatment among the learners' inputs) and
  `first_difference` (a dummy for each date) the learners have to model them.
- Folds hold out whole units. **Unit-clustered inference** (CR1 over unit sums of the
  influence values, normal critical values) needs many units whose treatment varies: with
  one such unit of 30 the interval covered in 13 to 34% of 200 replications, with five in 80
  to 85%, with all thirty in 90 to 92.5%
  (`docs/audits/2026-11-28_paneldml_study/few_treated_units.py`).
- A treatment that the fixed effects absorb RAISES. Identifiers are compared as given and
  never cast; a repeated (unit, date) pair RAISES.

## `DynamicGEstimationDML`

- **Linear SNMM with constant (non-heterogeneous) period-specific blips**
  `theta_1..theta_m` (chapter 6); recursive Lewis-Syrgkanis g-estimation.
- Sequential conditional exogeneity at every period; joint sandwich variance
  (panel mode; the single-series mode uses a per-stack HAC sandwich); optional
  EconML `DynamicDML` cross-check is gated (tier3, nightly lane).
- Heterogeneous `theta_t(X)` is explicitly future work — do not claim it.

## Data layer

- FRED/OJ loaders document their transformations; synthetic DGPs carry known
  ground-truth effects *for validation only* — generic series simulation is
  temporalcv's domain (mechanism universal, interpretation unique).
