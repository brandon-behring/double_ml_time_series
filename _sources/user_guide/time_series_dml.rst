Temporal PLR DML
================

This guide describes the current implemented time-series workflow. The central
class is :class:`~dml_ts.dml.temporal_plr_dml.TemporalPLRDML`, which estimates a
scalar partially linear treatment effect using lagged treatment controls,
temporal cross-fitting, and HAC inference.

It is intentionally not documented as true Lewis-Syrgkanis dynamic g-estimation.
The current result object has a scalar ``theta`` and does not expose
period-specific ``theta_t`` effects.

Implemented Scope
-----------------

The current implementation supports:

- lagged treatment controls through ``n_lags``
- expanding-window temporal cross-fitting
- gap handling through ``gap``
- HAC/Newey-West-style inference via ``temporalcv.newey_west_se``
- explicit reporting of early rows excluded because temporal CV cannot produce
  out-of-fold predictions without training on future observations

The current implementation does not automatically enforce stationarity,
cointegration, overlap, or low-variance treatment checks. It may warn on cheap
diagnostics, but users must still justify those assumptions in the chapter or
analysis.

Temporal Cross-Validation
-------------------------

.. code-block:: python

   import numpy as np

   from temporalcv import TimeSeriesCrossValidator

   X = np.arange(120).reshape(-1, 1)
   cv = TimeSeriesCrossValidator(n_splits=4, gap=3, purge_length=2)

   for train_idx, test_idx in cv.split(X):
       assert train_idx[-1] + 3 + 2 <= test_idx[0]

Expanding-window temporal CV naturally leaves early observations without
out-of-fold predictions. ``TemporalPLRDML`` excludes those rows from the final
residual regression and reports the count as ``result.dropped_initial_rows``.

TemporalPLRDML
--------------

.. code-block:: python

   import numpy as np

   from dml_ts import TemporalPLRDML

   rng = np.random.default_rng(42)
   n = 240
   time_index = np.arange(n)
   X = np.column_stack([rng.normal(size=n), np.sin(time_index / 12)])
   T = 0.4 * X[:, 0] + rng.normal(size=n)
   Y = 1.5 * T + X[:, 1] + rng.normal(size=n)

   model = TemporalPLRDML(
       n_lags=2,
       model_y="ridge",
       model_t="ridge",
       n_splits=4,
       gap=2,
       hac_bandwidth=6,
       random_state=42,
   )
   result = model.fit(Y, T, X, time_index=time_index)

   print(result.theta)
   print(result.se)
   print(result.dropped_initial_rows)

The fitted residual regression uses only rows with valid temporal out-of-fold
predictions. ``result.n_periods`` is therefore the number of rows used after
lag construction and temporal-CV filtering, not simply ``len(Y) - n_lags``.

Rolling Windows
---------------

``RollingWindowDML`` estimates a local scalar effect per window. It is useful as
a descriptive stability diagnostic; it should not be described as a formal
period-specific dynamic treatment-effect estimator.

.. code-block:: python

   from dml_ts import RollingWindowDML

   rolling = RollingWindowDML(
       window_size=100,
       step_size=20,
       model_y="ridge",
       model_t="ridge",
       random_state=42,
   )
   rolling.fit(Y, T, X, time_index=time_index)
   centers, theta_series, se_series = rolling.get_effects()

Panel DML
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
  fit degrades;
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
   X_panel = (1.2 * unit_effect + rng.normal(size=n_units * n_periods))[:, None]
   T_panel = unit_effect + 0.8 * X_panel[:, 0] ** 2 + rng.normal(size=n_units * n_periods)
   Y_panel = 1.2 * T_panel + unit_effect + X_panel[:, 0] ** 2 + rng.normal(
       size=n_units * n_periods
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

Methodology Checklist
---------------------

Before making chapter or README claims from a temporal estimate, record:

- whether the treatment and outcome series are stationary or transformed
- whether nonstationary series are plausibly cointegrated or otherwise justified
- whether temporal CV geometry avoids look-ahead leakage for the target estimand
- whether treatment residual variation is sufficient after controls and lags
- whether nuisance diagnostics are reasonable under temporal CV
- which rows were dropped by lag construction and temporal-CV coverage

Deferred Work
-------------

The following are future work, not current implemented claims:

- recursive dynamic g-estimation
- period-specific ``theta_t`` effects from a DynamicDML class
- automatic stationarity or cointegration blocking gates
- temporal CV support inside ``double_ml``
- full optional EconML heterogeneity workflows
