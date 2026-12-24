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

Treatment and outcome jump where two controls are both positive. The effect is 1.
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

What the rows do:

- **OLS** regresses the outcome on the treatment and the controls: as they are, as cubic splines, or
  with squares and products.
- **Lasso, single selection** keeps the controls that predict the outcome, and runs OLS on them.
  **Double selection** keeps those that predict the outcome or the treatment (Belloni, Chernozhukov
  and Hansen 2014). Single selection drops a control that moves mainly the treatment, and is biased.
- **Matching** compares each row with the four rows of the other group whose controls are nearest. A
  linear regression corrects for the distance that is left (Abadie and Imbens 2011).
- **Inverse propensity weighting** divides by the probability of the treatment that a row received,
  from a logistic regression. **AIPW** corrects a linear regression for the outcome by such weights.
- **Boosting, plug-in** fits one model for the outcome and averages how its prediction changes with the
  treatment. It has no valid standard error. **No cross-fitting** residualizes as DML does, but
  predicts the rows that it was trained on.
- **DML-PLR** is ``double_ml``, and **DML-AIPW** is ``double_ml_interactive``, with the learner named. The
  rows named ``stack`` combine the held-out predictions of all learners, with weights that minimize
  the squared prediction error (Ahrens et al. 2025). They need no further fits, and they spare you
  the choice of a learner.

A learner of your own joins under the name that you give it. This one gives the trees the squares and
the products of the controls as further columns. Section 6 shows where that matters:

.. code-block:: python

   from sklearn.pipeline import make_pipeline
   from sklearn.preprocessing import PolynomialFeatures

   from dml_ts.validation.method_comparison import Learner


   def with_products(model):
       return make_pipeline(
           PolynomialFeatures(2, include_bias=False), model
       )


   trees = default_learners()["boosting"]
   own = {
       "boosting with products": Learner(
           with_products(trees.regressor), with_products(trees.classifier)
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
    DML-PLR, boosting with products      0.95 0.07
   DML-AIPW, boosting with products      0.97 0.07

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
``compare_dynamic_treatments`` the unit. Section 7 names a script for each of them.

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

5. Where DML wins, and where it does not
----------------------------------------

The same functions ran on 400 datasets of each design below. A design makes one thing difficult;
the docstring of ``dml_ts.validation.comparison_designs`` says what. The study and 23 predictions
about it were written down before it ran. Its files are in
``docs/audits/2026-12-23_method_comparison``, and Chapters 3 and 5 of the book hold the full tables.

Independent rows, 1,000 of them (500 with many controls). The true value is the average effect:

.. begin table: guide_cross_section

.. list-table:: RMSE (and coverage of the 95% interval), 400 datasets for each design
   :header-rows: 1

   * - Method
     - Linear
     - Smooth
     - Interaction
     - Effect varies
     - Weak overlap
     - Many controls
     - Hidden
   * - OLS, linear terms
     - 0.07 (95%)
     - 0.97 (0%)
     - 0.55 (0%)
     - 0.47 (0%)
     - 0.08 (95%)
     - 0.06 (94%)
     - 0.85 (0%)
   * - OLS, spline terms
     - 0.07 (95%)
     - 0.07 (95%)
     - 0.44 (0%)
     - 0.42 (2%)
     - 0.09 (96%)
     - —
     - 0.85 (0%)
   * - Lasso, double selection
     - 0.07 (95%)
     - 0.97 (0%)
     - 0.55 (0%)
     - 0.47 (0%)
     - 0.08 (95%)
     - 0.05 (95%)
     - 0.85 (0%)
   * - Matching
     - 0.08 (98%)
     - 0.58 (0%)
     - 0.43 (0%)
     - 0.12 (97%)
     - 0.12 (84%)
     - —
     - 0.86 (0%)
   * - Weighting
     - 0.10 (94%)
     - 0.96 (0%)
     - 0.48 (0%)
     - 0.27 (86%)
     - 0.33 (67%)
     - —
     - 0.86 (0%)
   * - DML, lasso
     - 0.07 (95%)
     - 0.96 (0%)
     - 0.55 (0%)
     - 0.42 (1%)
     - 0.09 (94%)
     - 0.05 (94%)
     - 0.85 (0%)
   * - DML, forest
     - 0.11 (82%)
     - 0.15 (70%)
     - 0.08 (95%)
     - 0.46 (1%)
     - 0.20 (57%)
     - 0.24 (6%)
     - 0.92 (0%)
   * - DML, boosting
     - 0.08 (92%)
     - 0.10 (88%)
     - 0.08 (92%)
     - 0.44 (2%)
     - 0.10 (92%)
     - 0.10 (74%)
     - 0.87 (0%)
   * - DML, stack
     - 0.07 (95%)
     - 0.11 (83%)
     - 0.08 (93%)
     - 0.42 (2%)
     - 0.09 (94%)
     - 0.05 (94%)
     - 0.85 (0%)
   * - DML, AIPW score, stack
     - 0.07 (96%)
     - 0.17 (60%)
     - 0.09 (90%)
     - 0.11 (91%)
     - 0.13 (92%)
     - —
     - 0.86 (0%)
   * - DML, true nuisances
     - 0.07 (95%)
     - 0.07 (96%)
     - 0.07 (94%)
     - 0.41 (2%)
     - 0.09 (94%)
     - 0.05 (95%)
     - 0.85 (0%)

.. end table: guide_cross_section

One series of 600 periods (200 with many series):

.. begin table: guide_time_series

.. list-table:: RMSE (and coverage of the 95% interval), 400 series for each design
   :header-rows: 1

   * - Method
     - Linear
     - Interaction
     - Persistent
     - Feedback
     - Moving sums
     - Many series
     - Hidden
   * - OLS, current controls
     - 0.03 (95%)
     - 0.25 (0%)
     - 0.03 (96%)
     - 0.45 (0%)
     - 0.04 (92%)
     - 0.06 (92%)
     - 0.24 (0%)
   * - OLS, history
     - 0.04 (94%)
     - 0.33 (0%)
     - 0.04 (95%)
     - 0.04 (94%)
     - 0.04 (94%)
     - 0.10 (93%)
     - 0.19 (1%)
   * - Lasso, double selection
     - 0.04 (93%)
     - 0.33 (0%)
     - 0.04 (95%)
     - 0.04 (95%)
     - 0.11 (53%)
     - 0.09 (90%)
     - 0.22 (0%)
   * - DML, forward folds, lasso
     - 0.05 (94%)
     - 0.33 (0%)
     - 0.08 (86%)
     - 0.05 (93%)
     - 0.05 (92%)
     - 0.19 (79%)
     - 0.20 (2%)
   * - DML, forward folds, forest
     - 0.11 (58%)
     - 0.06 (88%)
     - 0.69 (6%)
     - 0.09 (66%)
     - 0.22 (17%)
     - 0.15 (68%)
     - 0.32 (0%)
   * - DML, forward folds, boosting
     - 0.07 (80%)
     - 0.06 (91%)
     - 0.65 (3%)
     - 0.11 (51%)
     - 0.09 (85%)
     - 0.13 (75%)
     - 0.25 (1%)
   * - DML, forward folds, stack
     - 0.05 (94%)
     - 0.06 (85%)
     - 0.07 (89%)
     - 0.05 (93%)
     - 0.05 (92%)
     - 0.16 (78%)
     - 0.20 (2%)
   * - DML, two-sided folds, stack
     - 0.04 (94%)
     - 0.04 (95%)
     - 0.04 (94%)
     - 0.04 (94%)
     - 0.04 (94%)
     - 0.09 (86%)
     - 0.19 (0%)
   * - DML, true nuisances
     - 0.04 (94%)
     - 0.04 (96%)
     - 0.04 (95%)
     - 0.04 (94%)
     - —
     - 0.07 (92%)
     - —

.. end table: guide_time_series

- **A regression is enough where its terms are right.** No method beats linear terms in the linear
  designs. Spline terms beat DML in the smooth one. With 40 series and 200 periods the regressions
  cover in 92% and 93%, and DML in 68% to 86%.
- **DML wins where its learner finds how the controls act, and a regression has no term for it.** In
  the interaction designs treatment and outcome jump where two controls are both above zero. The
  interval of a regression misses the effect in at least 399 of 400 datasets, and so does that of DML
  with a lasso. Trees find the jump. As set here they miss other shapes of an interaction, as section 6
  shows.
- **No single learner is safe.** The forest fails with many controls, all trees with persistent ones,
  and the lasso with interactions. The error of the stack is at most 13% above that of its best learner,
  except with many series and forward folds.
- **A slope is not an average.** Where the effect varies, the slope estimators are precise about
  another number, 1.40. Matching and the AIPW score aim at the average effect.
- **The past belongs among the controls** if the treatment reacts to it. With feedback, a regression
  on the current controls alone is always wrong.
- **Nothing repairs a hidden confounder**, except more information, such as an instrument.

----

6. Interactions that trees can miss
-----------------------------------

A tree splits on one control at a time and takes the split that helps most at once. It finds a jump
where two controls are both above zero, because each of the two helps by itself. In three other shapes one
control alone says nothing: a jump where two controls have the same sign, their product, and a jump
where the product of three controls is above zero. A tree comes upon these only by chance, which takes
many trees. Boosting as it is set here stops after ten trees without gain, which is often too soon.
*Patient boosting* may use 1,000 trees, and stops after 100 without gain.

.. begin table: ch03_shapes

.. list-table:: RMSE (and coverage) by the shape of the interaction, 100 datasets each. The DML rows use the partially linear score
   :header-rows: 1

   * - Method
     - Corner
     - Same sign
     - Product
     - Three signs
   * - *1,000 rows*
     - 
     - 
     - 
     - 
   * - OLS, squares and products
     - 0.42 (0%)
     - 0.75 (0%)
     - 0.07 (97%)
     - 1.16 (0%)
   * - DML, boosting
     - 0.08 (90%)
     - 0.65 (0%)
     - 0.43 (0%)
     - 1.14 (0%)
   * - DML, patient boosting
     - 0.08 (91%)
     - 0.17 (58%)
     - 0.12 (72%)
     - 1.04 (0%)
   * - DML, patient boosting, best round
     - 0.08 (92%)
     - 0.22 (25%)
     - 0.18 (47%)
     - 1.11 (0%)
   * - DML, boosting with products
     - 0.07 (93%)
     - 0.07 (96%)
     - 0.07 (96%)
     - 0.90 (0%)
   * - *4,000 rows*
     - 
     - 
     - 
     - 
   * - OLS, spline terms
     - 0.43 (0%)
     - 1.16 (0%)
     - 0.62 (0%)
     - 1.16 (0%)
   * - OLS, squares and products
     - 0.43 (0%)
     - 0.75 (0%)
     - 0.04 (90%)
     - 1.16 (0%)
   * - DML, forest
     - 0.04 (93%)
     - 0.82 (0%)
     - 0.43 (0%)
     - 1.14 (0%)
   * - DML, forest of deep trees
     - 0.04 (93%)
     - 0.32 (0%)
     - 0.15 (9%)
     - 0.92 (0%)
   * - DML, boosting
     - 0.04 (93%)
     - 0.50 (0%)
     - 0.35 (0%)
     - 1.15 (0%)
   * - DML, patient boosting
     - 0.04 (96%)
     - 0.06 (74%)
     - 0.05 (83%)
     - 1.01 (0%)
   * - DML, patient boosting, best round
     - 0.04 (92%)
     - 0.08 (60%)
     - 0.06 (63%)
     - 1.04 (0%)
   * - DML, ridge + boosting
     - 0.04 (92%)
     - 0.44 (0%)
     - 0.30 (0%)
     - 1.14 (0%)
   * - DML, boosting with products
     - 0.04 (92%)
     - 0.04 (91%)
     - 0.04 (91%)
     - 0.83 (0%)
   * - DML, ridge + boosting with products
     - 0.04 (92%)
     - 0.04 (92%)
     - 0.04 (88%)
     - 0.94 (0%)
   * - DML, stack of the five learners
     - 0.04 (93%)
     - 0.04 (92%)
     - 0.04 (90%)
     - 0.82 (0%)

.. end table: ch03_shapes

- **With patience trees find two of the three.** With the AIPW score and 4,000 rows the error for the
  same sign falls from 0.56 to 0.08. Patience in one model alone brings most of it: 0.12 if only the
  propensity model is patient, and 0.20 if only the outcome model is.
- **Patience has a price, the largest where a score divides by the propensity.** On the first 100
  datasets of section 5 the error of the AIPW score rises from 0.09 to 0.22 in the linear design, and
  from 0.24 to 0.42 with weak overlap. That of the partially linear score rises from 0.065 to
  0.080 and from 0.099 to 0.124.
  Predictions from the round with the best held-out score limit the error of the AIPW score to 0.12
  and 0.24. But its interval then covers in 88% of the linear datasets, against 93% with
  boosting as set, and less of the shapes is found: 0.12 for the same sign.
- **Products of the controls repair the same two.** The learner ``boosting with products`` of
  section 2 needs one split for the same sign, and finds the product as a column.
- **The stack chooses well without being told**, if a learner that finds the shape is among its
  members.
- **A shape that no learner finds acts like a hidden confounder.** In the last column every method is
  far off, and no interval says so.

``examples/example_compare_interactions.py`` draws the four shapes, and has the patient learners.

----

7. Scripts
----------

.. list-table::
   :header-rows: 1
   :widths: 42 58

   * - Script in ``examples/``
     - Question
   * - ``example_compare_cross_section.py``
     - Which methods survive an interaction, an effect that varies, and 250 controls?
   * - ``example_compare_interactions.py``
     - Which interactions do trees find, and what helps them?
   * - ``example_compare_401k.py``
     - Does eligibility for a 401(k) plan raise financial assets, and how much does the answer
       depend on the method?
   * - ``example_compare_instrument.py``
     - What does an instrument repair that no controls can?
   * - ``example_compare_effect_functions.py``
     - How does the effect depend on the controls?
   * - ``example_compare_time_series.py``
     - What do feedback, an interaction and persistent controls do to each method?
   * - ``example_compare_impulse_responses.py``
     - How large is the effect some periods later?
   * - ``example_rolling_window_dml.py``
     - How do you follow an effect that moves over time?
   * - ``example_compare_panel.py``
     - What do unit effects remove, and what do they leave?
   * - ``example_compare_dynamic_treatments.py``
     - What did each of three treatments in a row contribute?
   * - ``example_compare_macro_data.py``
     - Which methods can be trusted with 202 quarters of macroeconomic data?
