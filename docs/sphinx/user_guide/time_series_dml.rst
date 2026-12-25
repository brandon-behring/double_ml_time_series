DML for ordered data
====================

One series, panels, and treatments in several periods. The estimators are
:class:`~dml_ts.dml.temporal_plr_dml.TemporalPLRDML`,
:class:`~dml_ts.dml.temporal_plr_dml.RollingWindowDML`,
:class:`~dml_ts.dml.temporal_plr_dml.PanelDML` and
:class:`~dml_ts.dml.dynamic_g_estimation.DynamicGEstimationDML`. The listings run in order, and the
output below a listing is what it prints. :doc:`fwl_to_dml` explains the score and cross-fitting,
which are the same here.

.. contents:: Contents
   :local:
   :depth: 1

----

1. What is estimated in one series
----------------------------------

.. math::

   Y_t &= \theta T_t + g(H_t) + \varepsilon_t, \qquad & \E{\varepsilon_t \mid H_t, T_t} &= 0,\\
   T_t &= m(H_t) + \eta_t, & \E{\eta_t \mid H_t} &= 0.

The **history** :math:`H_t` holds what was known before the treatment of period :math:`t`: controls
that the treatment of the period cannot change, and earlier values of the controls, the
treatment and the outcome. :math:`\theta` is the change of the outcome in the same period per unit
of treatment, with the history held fixed. It is one number for all periods. It is not a
long-run effect, and not the effect of a policy that changes later treatments too.

----

2. The history must hold the confounders
----------------------------------------

``TemporalPLRDML(n_lags=k)`` appends ``k`` earlier **treatments** to the controls. Earlier outcomes
and earlier controls are up to you: put them into ``X``. If the treatment reacts to the last
outcome, and the outcome carries over, leaving the last outcome out is an ordinary omitted
confounder:

.. code-block:: python

   import numpy as np

   from dml_ts import TemporalPLRDML
   from dml_ts.validation.classical_estimators import lagged
   from dml_ts.validation.comparison_designs import TIME_SERIES


   def fit(Y, T, X, **options):
       options = {
           "n_lags": 1,
           "model_y": "ridge",
           "model_t": "ridge",
           **options,
       }
       return TemporalPLRDML(**options).fit(Y, T, X)


   # The effect is 1.
   d = TIME_SERIES["feedback"](1000, np.random.default_rng(0))
   history = np.column_stack([d.X[1:], lagged(np.column_stack([d.X, d.Y]), 1)])
   for name, result in {
       "current controls": fit(d.Y, d.T, d.X),
       "and the last outcome": fit(d.Y[1:], d.T[1:], history),
   }.items():
       print(
           f"{name:21s}{result.theta:.2f}, 95% interval "
           f"{result.ci_lower:.2f} to {result.ci_upper:.2f}"
       )

.. code-block:: text

   current controls     0.40, 95% interval 0.33 to 0.47
   and the last outcome 0.99, 95% interval 0.92 to 1.06

----

3. Folds
--------

``TemporalPLRDML`` uses **forward folds** by default: a block of periods is scored by learners that
were fitted on the periods before it. ``gap`` leaves out periods between the two. The first block has
nothing before it and is never scored; the result reports the number of periods lost.

.. code-block:: python

   result = fit(d.Y[1:], d.T[1:], history, n_splits=5, gap=2)
   print(f"{len(history)} periods")
   print(f"{result.lagged_rows_dropped} lost to the lag")
   print(f"{result.dropped_initial_rows} without a score")
   print(f"{result.n_periods} used")

.. code-block:: text

   999 periods
   1 lost to the lag
   168 without a score
   830 used

Forward folds have a price: the first learners see few periods, and all of them predict periods
later than any they have seen. If the controls move slowly, their values there can lie outside the
range that the learners know. Forecasting needs that. Estimating an effect does not: it needs learners
that have not adapted to the noise of the scored periods.

**Two-sided folds** can meet that too. Every block is scored by learners that were fitted on the
periods before **and** after it, less a gap on each side. No period is lost:

.. code-block:: python

   result = fit(d.Y[1:], d.T[1:], history, cv_strategy="two_sided", gap=2)
   print(f"{result.dropped_initial_rows} without a score")
   print(f"{result.n_periods} used")

.. code-block:: text

   0 without a score
   998 used

They ask for two things. The relations must be the same before and after a block. And the dependence
must fade with distance: the neighbours of a scored period may share its noise, but most of the
training periods must not. The gap leaves out the nearest ones. It is at least ``n_lags``. If ``X`` holds
lags as well, make it at least as long as the longest of them. Keep to forward folds if the result has
to reflect what was known at each period.

They repair neither a learner that cannot represent the relation nor a history that lacks a lag. The
estimates can then spread less around a wrong value, and the interval can cover less often than with
forward folds.

``compare_time_series`` computes both, and shuffled folds too, so you can see how much the folds
matter for your data. Shuffled folds, as in ``double_ml``, scatter neighbours over training and
scoring rows. What that does depends on how much the errors of neighbouring periods share.

----

4. Persistent controls and learners
-----------------------------------

Prices, rates and unemployment wander slowly and far. Both are hard for trees. A tree follows a line
by steps, and the further the controls move treatment and outcome, the more the steps leave over.
And in a slow series a later period has control values that no earlier period had; a tree predicts
there what it learned at the edge. Chapter 5 of the book measures the two separately. The next design
is linear, and its controls have autoregressive coefficient 0.98:

.. code-block:: python

   from dml_ts.validation.method_comparison import (
       compare_time_series,
       default_learners,
   )

   d = TIME_SERIES["persistent"](600, np.random.default_rng(0))
   every = default_learners()
   learners = {
       name: every[name] for name in ("lasso", "boosting", "ridge + boosting")
   }
   table = compare_time_series(
       d.Y, d.T, d.X, truth=d.truth, learners=learners
   ).table
   table = table.set_index("method")
   for folds in ("forward", "two-sided"):
       for name in (*learners, "stack"):
           row = table.loc[f"DML, {folds} folds, {name}"]
           estimate, error = row["estimate"], row["se"]
           print(f"{folds:10s}{name:17s}{estimate:5.2f}  (standard error {error:.2f})")

.. code-block:: text

   forward   lasso             1.07  (standard error 0.05)
   forward   boosting          2.01  (standard error 0.09)
   forward   ridge + boosting  1.07  (standard error 0.05)
   forward   stack             1.07  (standard error 0.05)
   two-sided lasso             1.06  (standard error 0.05)
   two-sided boosting          1.75  (standard error 0.18)
   two-sided ridge + boosting  1.04  (standard error 0.04)
   two-sided stack             1.06  (standard error 0.05)

Boosted trees leave a part of the controls in both residuals, and their standard error
does not warn. The other two contain a linear fit, which also extrapolates. The stack chooses by
prediction error and avoids the trees here. More trees help only in part (Chapter 5). Differencing the
data, or adding a trend, are other ways out; each changes the model, and has to be argued for.

----

5. The standard error
---------------------

The scores :math:`\varepsilon_t \eta_t` may be correlated over time. ``TemporalPLRDML`` therefore uses
Newey and West's heteroskedasticity- and autocorrelation-consistent (HAC) variance, with a
bandwidth equal to the integer part of :math:`n^{1/3}`. That is a rule of thumb and not chosen from
the data; ``hac_bandwidth`` overrides it. If the history holds everything that makes the errors
predictable, the scores are uncorrelated and the correction only adds noise. In short series the
interval is somewhat too narrow. In the design ``interaction``, with the true nuisance functions, it
covers in 93% of 400 series of 200 periods, and in 96% of those of 600 and of 2,000 periods.

If the scores have strong positive autocorrelation, the interval is far too narrow. First ask whether a
lag is missing from the history: autocorrelation in both residuals means that the past still explains
something. ``hac_prewhiten=True`` is for the autocorrelation that remains. It takes a first-order
autoregression out of the scores before it computes the variance, and puts its effect back at the end
(Andrews and Monahan 1992). In the next table the noise of treatment and outcome is autoregressive, and
only the current covariates are in the history:

.. begin table: ch05_interval

.. list-table:: Coverage of the 95% interval by the autocorrelation of the noise in treatment and outcome, 2,000 series for each cell
   :header-rows: 1

   * - Autocorrelation
     - 100 dates: default
     - 100 dates: prewhitened
     - 200 dates: default
     - 200 dates: prewhitened
     - 500 dates: default
     - 500 dates: prewhitened
   * - 0
     - 92%
     - 92%
     - 92%
     - 92%
     - 94%
     - 94%
   * - 0.5
     - 89%
     - 90%
     - 90%
     - 92%
     - 92%
     - 94%
   * - 0.8
     - 78%
     - 85%
     - 82%
     - 89%
     - 87%
     - 92%
   * - 0.95
     - 56%
     - 73%
     - 58%
     - 76%
     - 64%
     - 85%
   * - 0.95, treatment only
     - 88%
     - 87%
     - 90%
     - 90%
     - 91%
     - 91%

.. end table: ch05_interval

The prewhitened interval helps, and it does not rescue very persistent scores. With a coefficient of
0.95 and 500 dates, adding the last outcome, treatment and covariates to the history raises the coverage
of the default interval from 63% to 90%, and two-sided folds raise it to 95%.

----

6. Effects some periods later
-----------------------------

For the effect of :math:`T_t` on :math:`Y_{t+h}`, use the later outcome with the same history. Leave a
gap of :math:`h` periods, so that no training outcome falls into the scored block. With two-sided folds
make it :math:`h` plus the longest lag in the history: the rows after a block hold its outcomes as lags. As a precaution
let the bandwidth reach :math:`h`: the outcomes overlap, so the errors are correlated over
:math:`h` periods, although the scores need not be.

.. code-block:: python

   d = TIME_SERIES["linear"](2000, np.random.default_rng(0))
   history = np.column_stack([d.X[1:], lagged(np.column_stack([d.X, d.Y]), 1)])
   Y, T = d.Y[1:], d.T[1:]
   for h in (0, 1, 2):
       later, now, before = Y[h:], T[: len(T) - h], history[: len(T) - h]
       result = fit(later, now, before, gap=h, hac_bandwidth=max(h, 12))
       print(
           f"after {h} periods: {result.theta:.2f} "
           f"(standard error {result.se:.2f}), true {0.5**h:.2f}"
       )

.. code-block:: text

   after 0 periods: 0.99 (standard error 0.02), true 1.00
   after 1 periods: 0.55 (standard error 0.05), true 0.50
   after 2 periods: 0.35 (standard error 0.07), true 0.25

The treatment keeps half of its value from one period to the next in this design, and that later
treatment is part of the effect. ``compare_impulse_responses`` sets such estimates beside local
projections and a vector autoregression.

----

7. Effects that move
--------------------

``RollingWindowDML`` fits one effect for every window of consecutive periods. It describes how
stable the effect is. Neighbouring windows share data, so their estimates are correlated. Every
window learns the nuisance functions from its own rows, by default in forward folds: the first learner
sees only a quarter of the window.

.. code-block:: python

   from dml_ts import RollingWindowDML

   rolling = RollingWindowDML(
       window_size=500, step_size=500, model_y="ridge", model_t="ridge"
   )
   centers, estimates, errors = rolling.fit(Y, T, history).get_effects()
   for center, estimate, error in zip(centers, estimates, errors):
       print(
           f"period {center:4.0f}: {estimate:.2f} (standard error {error:.2f})"
       )

.. code-block:: text

   period  250: 1.07 (standard error 0.04)
   period  750: 1.01 (standard error 0.05)
   period 1250: 0.96 (standard error 0.04)

Often only the effect moves, and the controls act in the same way throughout. Then learn the
nuisance functions **once**, from all periods, with time as one more control, and compute only the
slope of the residuals in each window. ``examples/example_rolling_window_dml.py`` does this with
``double_ml`` in a few lines. On series in which two controls act as a pair:

.. begin table: ch06_rolling

.. list-table:: An effect that rises from 0.5 to 2.5, estimated in 7 windows of 300 periods, 100 series
   :header-rows: 1

   * - Method
     - Bias
     - RMSE
     - Coverage
   * - One regression, all periods
     - +0.32
     - 0.63
     - 13%
   * - Regression by window
     - +0.33
     - 0.33
     - 0%
   * - DML by window, ridge, forward folds
     - +0.37
     - 0.38
     - 0%
   * - DML by window, boosting, forward folds
     - +0.12
     - 0.14
     - 61%
   * - DML by window, no early stop, forward folds
     - +0.06
     - 0.10
     - 84%
   * - DML by window, boosting, two-sided folds
     - +0.02
     - 0.07
     - 90%
   * - DML by window, no early stop, two-sided folds
     - +0.01
     - 0.07
     - 89%
   * - DML by window, boosting, random folds
     - +0.02
     - 0.07
     - 91%
   * - DML learned once, boosting, slope by window
     - 0.00
     - 0.06
     - 95%

.. end table: ch06_rolling

The regression has the wrong form. Boosted trees can learn the right one from 240 of the 300
periods, as random folds let them. Forward folds begin with 75 periods. A tenth of these, eight rows,
decides when the trees as set here stop, and they stop too soon. Without early stopping the bias
falls from 0.12 to 0.06. Most of the rest is a second cost of forward folds. The first 75 periods of a window
are never scored, so the estimate belongs to dates that lie on average 37 periods after the center.
The effect is 0.05 higher there, and no learner removes that.

With ``cv_strategy="two_sided"`` every period of a window is scored, and predicted from the 200 periods of
the other two blocks. The bias is then 0.02, and 0.01 without early stopping. Random folds do as well
here, because the noise is independent from period to period. With correlated noise use two-sided
folds, with a ``gap`` beside the scored block.

----

8. Panels
---------

``PanelDML`` estimates one effect in a partially linear panel model with unit effects
(and period effects with ``fixed_effects="twoway"``). Folds hold out whole units, and the
standard error is clustered by unit. How the learners see the controls is a required
argument, ``nuisance``:

- ``"basis_within"``: a cubic polynomial dictionary of the controls is built on levels and
  transformed together with the outcome and the treatment; the learners must be linear
  models.
- ``"cre"``: correlated random effects. The learners see the controls and their unit means,
  and within-unit residuals are taken.
- ``"first_difference"``: the learners predict the differenced outcome and treatment from
  the controls of both periods.

Demeaning the controls before a learner sees them, which ``PanelDML`` did before, is not
offered: it is biased when the confounding is not linear in the controls.

**What is supported** is ``"basis_within"`` with a cross-validated linear learner
(``RidgeCV`` or ``LassoCV``), by a decision of 2026-11-29 that rests on the simulation study
in ``docs/audits/2026-11-28_paneldml_study``. On 1,000 panels a cell with one control, six
periods and 80 or 160 units, its 95% interval covered the effect in 93 to 96% of the panels
with linear and with quadratic confounding, with unit effects correlated with the control or
not, with period effects, and with a fifth of the rows missing at random. The study draws no
verdict by its own validity rule (one of thirty checks of its true-nuisance arms missed by
one panel in a thousand), so these are its measurements and not a pass. Outside what it ran:

- a slope of the controls that differs from unit to unit is outside the model (an effect
  of 2 was estimated 0.26 too high, and the interval covered in fewer than 1% of the panels);
- with feedback from past outcomes to the treatment the interval covered in 86%;
- with 20 units it covered in 89%;
- with period effects the margin was thin, and two-way clustered intervals covered in 88
  to 90% with six periods;
- with many controls the cubic dictionary grows (219 columns for nine controls) and the
  fit degrades. The text below the example gives one reason;
- the names ``"ridge"`` and ``"lasso"`` are learners with a fixed penalty, which the study
  did not run.

``"cre"`` and ``"first_difference"`` are not validated. Every fit with them emits a
``PanelNuisanceNotValidatedWarning``, and the package's forest and boosting, which failed
every cell of the study under them, are refused by name (``ValueError``); an estimator
object is taken as it is given.

.. code-block:: python

   import numpy as np
   from sklearn.linear_model import RidgeCV

   from dml_ts import PanelDML

   rng = np.random.default_rng(42)
   n_units, n_periods = 80, 6
   unit_id = np.repeat(np.arange(n_units), n_periods)
   time_id = np.tile(np.arange(n_periods), n_units)
   unit_effect = np.repeat(rng.normal(size=n_units), n_periods)
   X_panel = (1.2 * unit_effect + rng.normal(size=n_units * n_periods))[
       :, None
   ]
   T_panel = (
       unit_effect
       + 0.8 * X_panel[:, 0] ** 2
       + rng.normal(size=n_units * n_periods)
   )
   Y_panel = (
       1.2 * T_panel
       + unit_effect
       + X_panel[:, 0] ** 2
       + rng.normal(size=n_units * n_periods)
   )

   learner = RidgeCV(alphas=np.logspace(-3, 3, 13))
   panel = PanelDML(
       nuisance="basis_within",
       fixed_effects="individual",
       inference="unit_cluster",
       model_y=learner,
       model_t=learner,
       n_folds=4,
       random_state=42,
   )
   result = panel.fit(Y_panel, T_panel, X_panel, unit_id, time_id)
   interval = f"{result.ci_lower:.2f} to {result.ci_upper:.2f}"
   print(f"{result.theta:.2f}, 95% interval {interval}")

.. code-block:: text

   1.17, 95% interval 1.05 to 1.28

The true effect is 1.2.

**Look at it beside other fits.** Cross-validation chooses one penalty for the outcome and another
for the treatment. The two learners then remove different parts of the treatment from the two sides,
and that can bias the estimate. In Chapter 8's design with ten controls and ten units the dictionary
has 285 columns. There the bias was +0.15 for an effect of -0.8, and -0.13 for an effect of +0.8. A
smaller dictionary is no guarantee: with 55 columns, 400 rows and a noisy outcome an effect of 1 came
out 0.16 too low. One fixed penalty for both learners removed the bias in both cases. In Chapter 8's
design an ordinary regression with unit effects had the smallest error. ``compare_panel`` fits such
rows beside each other:

.. code-block:: python

   from sklearn.linear_model import Ridge

   from dml_ts.validation.method_comparison import compare_panel

   learners = {
       "own penalties": learner,
       "penalty 10 for both": Ridge(alpha=10),
       "penalty 1000 for both": Ridge(alpha=1000),
   }
   table = compare_panel(
       Y_panel, T_panel, X_panel, unit_id, time_id, learners=learners
   ).table
   print(
       table[["method", "estimate", "se"]].round(2).to_string(index=False)
   )

.. code-block:: text

                            method  estimate   se
          Pooled OLS, linear terms      2.20 0.04
   First differences, linear terms      2.17 0.06
        Unit effects, linear terms      2.18 0.06
         Unit effects, cubic terms      1.17 0.06
           PanelDML, own penalties      1.15 0.06
     PanelDML, penalty 10 for both      1.16 0.06
   PanelDML, penalty 1000 for both      2.00 0.08

The control acts through its square, so the regressions with linear terms are wrong. Those with cubic
terms and the first two fits of ``PanelDML`` agree. The last fit shows what a large common penalty
does: with 1,000 the learners hardly use the control, and its confounding stays in. A small one avoids
that. It does not help where the columns are many for the units: in Chapter 8's design ``PanelDML``
with a common penalty of 1 has a root mean squared error of 0.13, and least squares on the same columns
0.02.

----

9. Treatments in several periods
--------------------------------

Let each unit be treated in several periods, let a treatment change the state on which the next
one is decided, and ask for the effect of **each** treatment on the final outcome. No single
regression answers that. Without the later states the later treatments are confounded; with
them, the part of an early effect that runs through those states is taken out.

``DynamicGEstimationDML`` implements the recursive g-estimation of Lewis and Syrgkanis (2021) for
a constant effect per period. It estimates the effect of the last treatment, subtracts it from
the outcome, and goes back one period at a time, with cross-fitted learners in every step:

.. code-block:: python

   from dml_ts import DynamicGEstimationDML
   from dml_ts.validation.comparison_designs import DYNAMIC_TREATMENTS

   d = DYNAMIC_TREATMENTS["linear"](1000, np.random.default_rng(0))
   estimator = DynamicGEstimationDML(
       model_y="ridge", model_t="ridge", random_state=0
   )
   result = estimator.fit(d.Y, d.T, d.X, groups=d.unit)
   rows = zip((1, 2, 3), result.theta_t, result.se_t, d.truth)
   for period, estimate, error, true in rows:
       print(
           f"treatment {period}: {estimate:.2f} "
           f"(standard error {error:.2f}), true {true:.2f}"
       )

.. code-block:: text

   treatment 1: 0.95 (standard error 0.07), true 0.80
   treatment 2: 1.17 (standard error 0.06), true 1.10
   treatment 3: 0.50 (standard error 0.03), true 0.50

It also takes one long series (``mode="series"``) and then estimates the effects of the last few
treatments. ``TemporalPLRDML`` is not this estimator: it returns one effect, of the treatment of
the same period.

----

10. Before you report an estimate
---------------------------------

- Say which effect it is: of the same period, of a later one, or of one treatment among several.
- List what is in the history, and why nothing else moved the treatment and the outcome.
- Plot the controls. If they wander, compare a learner with a linear part against a tree learner.
- Compare fold schemes and learners with ``compare_time_series``, beside a plain regression on the
  same history. Explain large differences before choosing a row.
- Report the periods lost to lags and folds, the kind of folds and their gap, the bandwidth, and the
  held-out R² of both nuisance functions.

Not implemented
---------------

- Checks that stop an analysis of nonstationary or cointegrated series. ``TemporalPLRDML`` warns
  about a poor held-out fit and about a treatment that the history almost determines. It does not
  test for either property, and it always returns an estimate.
- Forward or two-sided folds in ``double_ml``.
- Effects of a period that differ between units, in ``DynamicGEstimationDML``.
- Estimators of effect functions, such as causal forests.

See also
--------

- :doc:`comparing_methods`
- ``examples/example_compare_time_series.py``, ``example_compare_impulse_responses.py``,
  ``example_compare_panel.py``, ``example_compare_dynamic_treatments.py`` and
  ``example_compare_macro_data.py``
