Quickstart
==========

A short tour of the current executable public contract.

Cross-Sectional PLR DML
-----------------------

``double_ml`` estimates one effect in a partially linear model, for independent rows. Its folds
are drawn at random, so it is not the estimator for ordered data.

.. code-block:: python

   import numpy as np

   from dml_ts import double_ml

   rng = np.random.default_rng(42)
   n = 500
   X = rng.normal(size=(n, 5))
   T = X[:, 0] + rng.normal(size=n)
   Y = 2.0 * T + X[:, 1] ** 2 + rng.normal(size=n)

   result = double_ml(Y, T, X, n_folds=5, model="ridge", random_state=42)

   print(f"theta: {result.theta:.3f}")
   print(f"95% CI: [{result.ci_lower:.3f}, {result.ci_upper:.3f}]")

Average Effect of a 0/1 Treatment
---------------------------------

``double_ml_interactive`` lets the effect differ between units and estimates its average, over
everybody or over the treated (``target="att"``).

.. code-block:: python

   from dml_ts.dml import double_ml_interactive
   from dml_ts.validation.comparison_designs import CROSS_SECTION

   # The average effect is 1.
   d = CROSS_SECTION["varying effect"](5000, np.random.default_rng(0))
   result = double_ml_interactive(d.Y, d.T, d.X, model="ridge")
   print(f"average effect {result.theta:.2f}, standard error {result.se:.2f}")

.. code-block:: text

   average effect 0.97, standard error 0.05

The Same Data, Other Methods
----------------------------

``compare_cross_section`` fits the classical methods and DML to the same rows. Two controls act as a
pair here: treatment and outcome jump where both are above zero. The effect is 1:

.. code-block:: python

   from dml_ts.validation.method_comparison import (
       compare_cross_section,
       default_learners,
   )

   d = CROSS_SECTION["interaction"](1000, np.random.default_rng(0))
   boosting = {"boosting": default_learners()["boosting"]}
   print(
       compare_cross_section(d.Y, d.T, d.X, truth=d.truth, learners=boosting)
   )

.. code-block:: text

                         method estimate    se   95% interval  error covers
                    No controls    1.806 0.098 [1.614, 1.998] +0.806     no
              OLS, linear terms    1.428 0.087 [1.257, 1.599] +0.428     no
              OLS, spline terms    1.266 0.085 [1.100, 1.432] +0.266     no
      OLS, squares and products    1.301 0.084 [1.136, 1.466] +0.301     no
        Lasso, single selection    1.422 0.086 [1.253, 1.591] +0.422     no
        Lasso, double selection    1.422 0.086 [1.253, 1.591] +0.422     no
         Matching, 4 neighbours    1.276 0.097 [1.085, 1.467] +0.276     no
   Inverse propensity weighting    1.374 0.083 [1.212, 1.537] +0.374     no
         AIPW, linear and logit    1.418 0.088 [1.246, 1.590] +0.418     no
              Boosting, plug-in    0.948                      -0.052
     Boosting, no cross-fitting    0.882 0.065 [0.756, 1.009] -0.118    yes
              DML-PLR, boosting    0.967 0.068 [0.834, 1.100] -0.033    yes
             DML-AIPW, boosting    1.004 0.072 [0.862, 1.145] +0.004    yes

:doc:`/user_guide/comparing_methods` explains the table, and shows the functions for series, panels
and treatments in several periods.

Temporal PLR DML
----------------

``TemporalPLRDML`` estimates one effect in an ordered series, with lagged treatments among the
controls, and standard errors that allow for autocorrelation. Its folds train on the past, or with
``cv_strategy="two_sided"`` on both sides of the scored periods. For the effects of several
treatments in a row use ``DynamicGEstimationDML``.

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

   print(f"theta: {result.theta:.3f}")
   print(f"HAC SE: {result.se:.3f}")
   print(f"CV rows dropped: {result.dropped_initial_rows}")

Time-Series Cross-Validation
----------------------------

Use temporal blocking and purging directly when inspecting train/test geometry.

.. code-block:: python

   import numpy as np

   from temporalcv import TimeSeriesCrossValidator

   X = np.arange(100).reshape(-1, 1)
   cv = TimeSeriesCrossValidator(n_splits=5, gap=3, purge_length=2)

   for train_idx, test_idx in cv.split(X):
       assert train_idx[-1] + 3 + 2 <= test_idx[0]

Synthetic Macro Controls
------------------------

.. code-block:: python

   from dml_ts.data import create_synthetic_fred_data

   macro = create_synthetic_fred_data(
       start_date="2018-01-01",
       end_date="2020-12-31",
       frequency="M",
       seed=42,
   )

   print(macro.data.shape)
   print(macro.data.columns.tolist())

Insurance DGP
-------------

.. code-block:: python

   from dml_ts.validation import create_insurance_dgp

   data = create_insurance_dgp(
       realism="moderate",
       n_periods=120,
       n_products=10,
       true_tau=-0.8,
       seed=42,
   )

   print(f"true effect: {data.true_params.tau}")
   print(f"observations: {len(data.Y)}")

Next Steps
----------

- :doc:`/user_guide/fwl_to_dml`: the theory in steps, from linear regression to DML
- :doc:`/user_guide/time_series_dml`: one series, panels, and treatments in several periods
- :doc:`/user_guide/comparing_methods`: DML beside other methods
- :doc:`/api/dml`: API reference
