Comparing methods on the same data
==================================

``dml_ts.validation.method_comparison`` fits double machine learning (DML) and the methods a reader
would otherwise use to the same rows, and returns one table. There is one function for each kind
of data:

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Function
     - Beside DML it fits
   * - ``compare_cross_section``
     - regressions with linear, spline and product terms; lasso with single and double selection;
       matching, inverse propensity weighting and AIPW for a 0/1 treatment; boosted trees without
       an orthogonal score, and without cross-fitting
   * - ``compare_time_series``
     - a static regression; a regression on the history, plain and with spline or product terms;
       double selection; DML with shuffled, forward and two-sided folds
   * - ``compare_impulse_responses``
     - local projections and a vector autoregression, for effects some periods later
   * - ``compare_panel``
     - pooled regression, first differences, and effects of units (and periods)
   * - ``compare_dynamic_treatments``
     - regressions on all treatments at once, and linear g-estimation

.. contents:: Contents
   :local:
   :depth: 1

----

1. What a table can show
------------------------

- **Disagreement** says that the functional form matters. The methods use the same controls and
  differ in how the controls may enter. If a regression with linear terms and a flexible learner
  differ by several standard errors, the linear terms do not describe the confounding, or the
  learner does not.
- **Agreement** is no evidence that the answer is right. Every row assumes that the controls hold
  all confounders. If one is missing, all rows are wrong together.
- **Slope or average.** The column ``estimand`` says what a row estimates if the effect differs
  between units: an average weighted by the variance of the treatment (``slope``), or an average
  over units.
- **How often** a method is right, one table cannot say. That takes many datasets with a known
  effect (section 4).

----

2. Independent rows
-------------------

Two controls raise the treatment and the outcome only when both are positive. The effect is 1.
``truth`` adds the last two columns; leave it out for real data.

.. code-block:: python

   import numpy as np

   from dml_ts.validation.comparison_designs import CROSS_SECTION
   from dml_ts.validation.method_comparison import (
       compare_cross_section,
       default_learners,
   )

   learners = {
       name: default_learners()[name] for name in ("lasso", "boosting")
   }
   d = CROSS_SECTION["interaction"](1000, np.random.default_rng(0))
   print(
       compare_cross_section(d.Y, d.T, d.X, truth=d.truth, learners=learners)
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
                 DML-PLR, lasso    1.418 0.087 [1.248, 1.588] +0.418     no
              DML-PLR, boosting    0.967 0.068 [0.834, 1.100] -0.033    yes
                 DML-PLR, stack    0.982 0.068 [0.848, 1.115] -0.018    yes
                DML-AIPW, lasso    1.427 0.089 [1.252, 1.602] +0.427     no
             DML-AIPW, boosting    1.004 0.072 [0.862, 1.145] +0.004    yes
                DML-AIPW, stack    1.018 0.071 [0.879, 1.157] +0.018    yes

The rows named ``stack`` combine the held-out predictions of all learners, with weights that
minimize the squared prediction error (Ahrens et al. 2025). They need no further fits, and
they spare you the choice of a learner.

A learner of your own joins under the name that you give it:

.. code-block:: python

   from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor

   from dml_ts.validation.method_comparison import Learner

   own = {
       "25 neighbours": Learner(
           KNeighborsRegressor(25), KNeighborsClassifier(25)
       )
   }
   table = compare_cross_section(
       d.Y, d.T, d.X, truth=d.truth, learners=own
   ).table
   print(
       table.tail(2)[["method", "estimate", "se"]]
       .round(2)
       .to_string(index=False)
   )

.. code-block:: text

                    method  estimate   se
    DML-PLR, 25 neighbours      1.35 0.08
   DML-AIPW, 25 neighbours      1.36 0.09

----

3. Ordered data
---------------

In a series the past can confound. Here the treatment leans against the last outcome, and the
outcome keeps half of its last value. ``compare_time_series`` builds the history of every period:
the current controls, and lags of the controls, the treatment and the outcome.

.. code-block:: python

   from dml_ts.validation.comparison_designs import TIME_SERIES
   from dml_ts.validation.method_comparison import compare_time_series

   d = TIME_SERIES["feedback"](600, np.random.default_rng(0))
   lasso = {"lasso": default_learners()["lasso"]}
   print(compare_time_series(d.Y, d.T, d.X, truth=d.truth, learners=lasso))

.. code-block:: text

                                     method estimate    se   95% interval  error covers
                                No controls    0.695 0.068 [0.561, 0.829] -0.305     no
                      OLS, current controls    0.598 0.039 [0.522, 0.674] -0.402     no
                               OLS, history    1.078 0.045 [0.990, 1.167] +0.078    yes
           OLS, spline terms of the history    1.073 0.047 [0.980, 1.166] +0.073    yes
   OLS, squares and products of the history    1.082 0.043 [0.998, 1.166] +0.082    yes
                    Lasso, double selection    1.070 0.045 [0.981, 1.159] +0.070    yes
                 DML, shuffled folds, lasso    1.071 0.042 [0.989, 1.154] +0.071    yes
                  DML, forward folds, lasso    1.054 0.050 [0.957, 1.152] +0.054    yes
                DML, two-sided folds, lasso    1.082 0.045 [0.994, 1.169] +0.082    yes

The first two rows do not use the history, and are wrong. ``compare_impulse_responses`` takes a
list of horizons in addition, ``compare_panel`` the unit and the period of every row, and
``compare_dynamic_treatments`` the unit. Section 5 names a script for each of them.

----

4. Many datasets
----------------

``repeat_comparison`` takes a function that draws a dataset and compares the methods on it:

.. code-block:: python

   from dml_ts.validation.method_comparison import repeat_comparison

   def once(rng):
       d = CROSS_SECTION["varying effect"](1000, rng)
       return compare_cross_section(d.Y, d.T, d.X, truth=d.truth, learners={})

   print(repeat_comparison(once, replications=100).round(2).to_string())

.. code-block:: text

                                 bias    sd  rmse  coverage  failed
   method
   No controls                   1.86  0.15  1.86       0.0       0
   OLS, linear terms             0.44  0.09  0.44       0.0       0
   OLS, spline terms             0.39  0.09  0.40      0.01       0
   OLS, squares and products     0.37  0.09  0.38      0.03       0
   Lasso, single selection       0.44  0.09  0.44       0.0       0
   Lasso, double selection       0.44  0.09  0.44       0.0       0
   Matching, 4 neighbours       -0.04  0.10  0.10       1.0       0
   Inverse propensity weighting  0.01  0.25  0.25      0.84       0
   AIPW, linear and logit       -0.03  0.10  0.11      0.99       0

The effect in this design is 1 on average and larger for units that are treated more often. The
regressions estimate a variance-weighted average, here 1.40, very precisely. It is not the
average effect, so their intervals almost never contain 1. The weighting estimate has no bias
worth mentioning, but the largest spread, and its interval is too narrow.

Such numbers have sampling errors of their own. With :math:`R` datasets the standard error of a
coverage :math:`c` is :math:`\sqrt{c(1-c)/R}`: 0.02 for a coverage of 0.95 and 100 datasets.

----

5. Scripts
----------

.. list-table::
   :header-rows: 1
   :widths: 42 58

   * - Script in ``examples/``
     - Question
   * - ``example_compare_cross_section.py``
     - Which methods survive joint confounding, an effect that varies, and 250 controls?
   * - ``example_compare_401k.py``
     - Does eligibility for a 401(k) plan raise financial assets, and how much does the answer
       depend on the method?
   * - ``example_compare_effect_functions.py``
     - How does the effect depend on the controls?
   * - ``example_compare_time_series.py``
     - What do feedback, joint confounding and slow controls do to each method?
   * - ``example_compare_impulse_responses.py``
     - How large is the effect some periods later?
   * - ``example_compare_panel.py``
     - What do unit effects remove, and what do they leave?
   * - ``example_compare_dynamic_treatments.py``
     - What did each of three treatments in a row contribute?
   * - ``example_compare_macro_data.py``
     - Which methods can be trusted with 202 quarters of macroeconomic data?
