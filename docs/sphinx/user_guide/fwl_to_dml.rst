From FWL to double machine learning
===================================

This tutorial builds double machine learning (DML) for independent rows in steps: residualizing
by linear regression, replacing the regression by a learner, and the two properties that make the
result valid, an orthogonal score and cross-fitting. It ends with effects that differ between
units, a confounder that was not measured, and what to check on your own data. The listings run in order, and the output below
each one is what it prints.

.. contents:: Contents
   :local:
   :depth: 1

----

1. The Frisch-Waugh-Lovell theorem
----------------------------------

Regress an outcome :math:`Y` on a treatment :math:`T` and controls :math:`X`, with an intercept
among the controls:

.. math::

   Y = \theta T + X\beta + \varepsilon .

The theorem says that three smaller regressions give the coefficient :math:`\hat\theta` of this
one:

1. Regress :math:`Y` on :math:`X` and keep the residuals :math:`\tilde Y = M_X Y`.
2. Regress :math:`T` on :math:`X` and keep the residuals :math:`\tilde T = M_X T`.
3. Regress :math:`\tilde Y` on :math:`\tilde T`.

Here :math:`M_X = I - X(X'X)^{-1}X'` maps a variable to its residuals. The proof takes one line.
Multiply :math:`Y = \hat\theta T + X\hat\beta + \hat\varepsilon` by :math:`M_X`: the term with
:math:`X` vanishes and :math:`\hat\varepsilon` stays, because it is orthogonal to :math:`X`. So
:math:`\tilde Y = \hat\theta\tilde T + \hat\varepsilon` with :math:`\hat\varepsilon` orthogonal to
:math:`\tilde T`, and that is the regression of step 3.

This is an identity between two computations. It holds whether or not the linear model is true.

.. code-block:: python

   import numpy as np

   from dml_ts.dml.fwl import fwl_estimate, fwl_vs_ols_comparison

   rng = np.random.default_rng(0)
   X = rng.normal(size=(1000, 3))
   T = 0.5 * X[:, 0] + 0.3 * X[:, 1] + rng.normal(size=1000)
   Y = 1.0 * T + X @ [1.0, -0.5, 0.3] + rng.normal(size=1000)

   result = fwl_estimate(Y, T, X)
   check = fwl_vs_ols_comparison(Y, T, X)
   print(f"FWL estimate {result.theta:.3f}, standard error {result.se:.3f}")
   print(f"Equal to the coefficient of multiple regression: {check['match']}")

.. code-block:: text

   FWL estimate 1.061, standard error 0.031
   Equal to the coefficient of multiple regression: True

----

2. When linear terms are not enough
-----------------------------------

Let the controls act through unknown functions:

.. math::

   Y &= \theta T + g(X) + \varepsilon, \qquad & \E{\varepsilon \mid X, T} &= 0,\\
   T &= m(X) + \eta, & \E{\eta \mid X} &= 0.

This is the **partially linear model**. Write :math:`r_g` and :math:`r_m` for what the best linear
approximations leave out of :math:`g` and :math:`m`. In large samples the FWL coefficient is

.. math::

   \theta + \frac{\E{r_m(X)\, r_g(X)}}{\E{r_m(X)^2} + \E{\eta^2}} .

The bias needs **both** remainders, and a correlation between them. A nonlinear outcome alone adds
noise and no bias. In the listing the square of a control moves the outcome in both cases, and moves
the treatment as well in the second. There the formula gives :math:`2 / (2 + 1) = 0.67`.

.. code-block:: python

   def dataset(seed, shared, n=1000):
       rng = np.random.default_rng(seed)
       X = rng.normal(size=(n, 5))
       square = X[:, 1] ** 2
       T = 0.5 * X[:, 0] + shared * square + rng.normal(size=n)
       Y = 1.0 * T + square + rng.normal(size=n)
       return Y, T, X


   for shared in (False, True):
       estimates = [
           fwl_estimate(*dataset(seed, shared)).theta for seed in range(200)
       ]
       error = np.mean(estimates) - 1.0
       print(f"square moves the treatment too: {shared!s:5}  mean error {error:+.2f}")

.. code-block:: text

   square moves the treatment too: False  mean error -0.00
   square moves the treatment too: True   mean error +0.66

----

3. A learner in place of the regression
---------------------------------------

Take conditional expectations of the outcome equation. With :math:`\ell(X) = \E{Y \mid X} =
\theta m(X) + g(X)`,

.. math::

   Y - \ell(X) = \theta\,\bigl(T - m(X)\bigr) + \varepsilon .

This is FWL with conditional means in place of linear projections. Robinson (1988) estimated
:math:`\ell` and :math:`m` by kernel regression and showed that :math:`\hat\theta` still converges
at the rate :math:`\sqrt n`, under smoothness conditions that become harder to meet with every
further control. Any learner can take the place of the kernels. That raises two questions:

- A learner's error shrinks more slowly than :math:`1/\sqrt n`. Why does the error of
  :math:`\hat\theta` not inherit that? Because of the score (section 4).
- A learner that has seen a row fits part of its noise. What does that do to the residual?
  Cross-fitting removes the problem (section 5).

``double_ml`` has both. On five datasets of the second kind, with three learners:

.. code-block:: python

   from sklearn.linear_model import LassoCV
   from sklearn.pipeline import make_pipeline
   from sklearn.preprocessing import PolynomialFeatures, StandardScaler

   from dml_ts import double_ml
   from dml_ts.validation.method_comparison import default_learners

   boosting = default_learners()["boosting"].regressor
   squares = make_pipeline(PolynomialFeatures(2), StandardScaler(), LassoCV())
   learners = {
       "random forest (the default)": None,
       "boosted trees": boosting,
       "lasso on squares, products": squares,
   }
   datasets = [dataset(seed, shared=True) for seed in range(5)]
   linear = np.mean([fwl_estimate(*d).theta for d in datasets])
   print(f"{'FWL':29s}{linear:.2f}")
   for name, learner in learners.items():
       fits = [
           double_ml(*d, outcome_model=learner, treatment_model=learner)
           for d in datasets
       ]
       mean = np.mean([fit.theta for fit in fits])
       right = sum(fit.ci_lower < 1 < fit.ci_upper for fit in fits)
       print(
           f"{name:29s}{mean:.2f}, {right} of 5 intervals contain the true 1"
       )

.. code-block:: text

   FWL                          1.67
   random forest (the default)  1.14, 1 of 5 intervals contain the true 1
   boosted trees                1.17, 0 of 5 intervals contain the true 1
   lasso on squares, products   1.00, 4 of 5 intervals contain the true 1

All three remove most of the bias. The two tree learners keep a part of it, and most of their
intervals are wrong: trees approximate the square by steps, which at 1,000 rows are too coarse
where few rows lie. The interval accounts for sampling error, not for a learner that is not good
enough yet. Section 9 says what to do about that when the truth is unknown.

----

4. The orthogonal score
-----------------------

The estimate solves :math:`\sum_i \psi_i = 0` with

.. math::

   \psi(W; \theta, \ell, m) = \bigl(Y - \ell(X) - \theta\,(T - m(X))\bigr)\,\bigl(T - m(X)\bigr).

Put learners with errors :math:`\Delta_\ell = \hat\ell - \ell` and :math:`\Delta_m = \hat m - m`
into it. At the true :math:`\theta` its mean becomes

.. math::

   \E{\psi(W; \theta, \hat\ell, \hat m)} = \E{\Delta_m(X)\,\Delta_\ell(X)} - \theta\,\E{\Delta_m(X)^2}.

Every term is a **product of two errors**. The derivative with respect to either error, at zero
error, is zero: the score is **Neyman orthogonal**. If both errors shrink faster than
:math:`n^{-1/4}`, the products shrink faster than :math:`n^{-1/2}` and are negligible beside the
sampling error.

Residualizing only the outcome, and regressing :math:`Y - \hat g(X)` on :math:`T`, has no such
protection. Its error, :math:`-\E{m(X)\,\Delta_g(X)} / \E{T^2}`, is of first order. Learners shrink
what they estimate. The listing gives both estimators nuisance functions that are too small by
the same share:

.. code-block:: python

   rng = np.random.default_rng(1)
   x = rng.normal(size=400_000)
   T = x + rng.normal(size=x.size)              # m(x) = x
   Y = 1.0 * T + x + rng.normal(size=x.size)    # g(x) = x, so l(x) = 2 x

   print("too small by   outcome only   both residuals")
   for share in (0.4, 0.2, 0.1, 0.05):
       kept = 1 - share
       one = np.mean(T * (Y - kept * x)) / np.mean(T**2)
       T_residual, Y_residual = T - kept * x, Y - kept * 2 * x
       both = np.mean(T_residual * Y_residual) / np.mean(T_residual**2)
       print(f"{share:12.0%} {one - 1:+14.3f} {both - 1:+16.3f}")

.. code-block:: text

   too small by   outcome only   both residuals
            40%         +0.200           +0.138
            20%         +0.100           +0.039
            10%         +0.050           +0.010
             5%         +0.025           +0.003

Halving the mistake halves the error in the first column and divides it by about four in the
second.

----

5. Cross-fitting
----------------

Orthogonality is a statement about the mean of the score. It does not help if the learner has
adapted to the noise of the very rows whose residuals it forms. Cross-fitting prevents that:

1. Split the rows into :math:`K` folds.
2. For every fold, fit :math:`\hat\ell` and :math:`\hat m` on the other folds and form the residuals
   of the fold with them.
3. Compute :math:`\hat\theta` from all residuals together.

Cross-fitting does not remove the bias that a learner has because it is regularized. That is the
work of the orthogonal score, and only to first order. Here the same boosted trees are used
without and with cross-fitting, on data in which the controls act linearly:

.. code-block:: python

   from dml_ts.dml.robinson import robinson_estimator
   from dml_ts.validation.comparison_designs import CROSS_SECTION

   errors = {"in sample": [], "cross-fitted": []}
   for seed in range(10):
       d = CROSS_SECTION["linear"](2000, np.random.default_rng(seed))
       seen = robinson_estimator(d.Y, d.T, d.X, model=boosting)
       held_out = double_ml(
           d.Y, d.T, d.X, outcome_model=boosting, treatment_model=boosting
       )
       errors["in sample"].append(seen.theta - d.truth)
       errors["cross-fitted"].append(held_out.theta - d.truth)
   for name, error in errors.items():
       print(f"{name:12s} mean error {np.mean(error):+.2f}")

.. code-block:: text

   in sample    mean error -0.08
   cross-fitted mean error -0.01

----

6. The standard error
---------------------

If the learners converge as section 4 demands, and :math:`\E{\eta^2} > 0`, the estimate behaves in
large samples as if :math:`\ell` and :math:`m` had been known:

.. math::

   \sqrt n\,(\hat\theta - \theta) \overset{d}{\to}
   \N\!\left(0, \frac{\E{\varepsilon^2\eta^2}}{\E{\eta^2}^2}\right).

``double_ml`` puts residuals in place of :math:`\varepsilon` and :math:`\eta`. The standard error
allows the error variance to depend on the controls and the treatment. It assumes independent
rows: for a series use ``TemporalPLRDML``, for a panel ``PanelDML``. No other regular estimator of
this model has a smaller large-sample variance if the error variance is constant; if it is not,
weighting could do better.

----

7. Effects that differ between units
------------------------------------

The partially linear model has one :math:`\theta` for everybody. If the effect of a 0/1 treatment
is :math:`\tau(X)` instead, ``double_ml`` estimates the average of :math:`\tau(X)` weighted by the
variance of the treatment, :math:`m(X)(1 - m(X))`: units whose treatment is nearly certain hardly
count. That can be far from the average effect.

``double_ml_interactive`` estimates the average effect, or the average over the treated units. It
fits the outcome in each arm, :math:`g_1(X)` and :math:`g_0(X)`, and the propensity
:math:`m(X) = P(T = 1 \mid X)`, and averages

.. math::

   g_1(X) - g_0(X) + \frac{T\,(Y - g_1(X))}{m(X)} - \frac{(1 - T)\,(Y - g_0(X))}{1 - m(X)} .

This is the augmented inverse-propensity-weighted (AIPW) score. It is orthogonal too: its error
is a product of the propensity's error and the outcome's. The price is that it divides by
:math:`m(X)` and :math:`1 - m(X)`, so it needs units of both kinds at every :math:`X`.

In the next design the effect is :math:`1 + X_0`, and units with a large :math:`X_0` are treated
more often. The average effect is 1, the variance-weighted one 1.40 and the average over the
treated larger still.

.. code-block:: python

   from dml_ts.dml import double_ml_interactive

   d = CROSS_SECTION["varying effect"](5000, np.random.default_rng(0))
   fits = {
       "partially linear": double_ml(d.Y, d.T, d.X, model="ridge"),
       "interactive, all units": double_ml_interactive(
           d.Y, d.T, d.X, model="ridge"
       ),
       "interactive, treated": double_ml_interactive(
           d.Y, d.T, d.X, model="ridge", target="att"
       ),
   }
   for name, fit in fits.items():
       interval = f"{fit.ci_lower:.2f} to {fit.ci_upper:.2f}"
       print(f"{name:23s}{fit.theta:.2f}, 95% interval {interval}")

.. code-block:: text

   partially linear       1.38, 95% interval 1.30 to 1.46
   interactive, all units 0.97, 95% interval 0.87 to 1.07
   interactive, treated   1.55, 95% interval 1.46 to 1.65

----

8. A confounder that was not measured
-------------------------------------

No score and no learner removes the influence of a variable that is missing from the data. An
**instrument** can. Given the controls, this is a variable :math:`Z` that moves the treatment, is
unrelated to what is hidden, and reaches the outcome only through the treatment. Write :math:`\tilde Y`, :math:`\tilde T` and :math:`\tilde Z` for
what is left of the three when their means given :math:`X` are subtracted. Then

.. math::

   \theta = \frac{\E{\tilde Z\,\tilde Y}}{\E{\tilde Z\,\tilde T}} .

This is the slope of the outcome on the instrument, divided by the slope of the treatment on the
instrument. Two calls of ``double_ml`` give the two slopes:

.. code-block:: python

   rng = np.random.default_rng(3)
   n = 2000
   X = rng.normal(size=(n, 5))
   hidden = rng.normal(size=n)
   Z = X[:, 0] ** 2 + rng.normal(size=n)
   T = Z + X[:, 1] + hidden + rng.normal(size=n)
   Y = 1.0 * T + 2 * X[:, 0] ** 2 + X[:, 1] + hidden + rng.normal(size=n)

   models = {"outcome_model": squares, "treatment_model": squares}
   direct = double_ml(Y, T, X, **models)
   on_outcome = double_ml(Y, Z, X, **models)
   on_treatment = double_ml(T, Z, X, **models)

   ratio = on_outcome.theta / on_treatment.theta
   scores = on_outcome.influence_scores - ratio * on_treatment.influence_scores
   se = np.std(scores / on_treatment.theta) / np.sqrt(n)
   print(f"without the instrument {direct.theta:.2f} (standard error {direct.se:.2f})")
   print(f"with the instrument    {ratio:.2f} (standard error {se:.2f})")

.. code-block:: text

   without the instrument 1.36 (standard error 0.02)
   with the instrument    1.04 (standard error 0.03)

The interval without the instrument is narrow and far from the true 1. That the instrument is
unrelated to the hidden confounder, and that it has no other path to the outcome, are assumptions,
and the data cannot test them. The ratio also needs an
instrument that moves the treatment clearly: if ``on_treatment.theta`` is only a few standard errors
from zero, its standard error means nothing. ``examples/example_compare_instrument.py`` sets
two-stage least squares beside it, and estimates the effect of taking part in a 401(k) plan.

----

9. On your own data
-------------------

- **Name the confounders first.** Without an instrument, every method on this page assumes that the
  controls hold all of them. No diagnostic can show that one is missing, and the methods do not
  disagree when it is: they all move together.
- **Leave out consequences of the treatment.** A control that the treatment changes takes part of
  the effect away.
- **Compare learners, and combine them.** You cannot see the bias of a learner, but you can see
  that two learners disagree. :doc:`comparing_methods` fits several of them, their stacked
  combination, and the classical methods to the same rows.
- **Look at the treatment's residual.** ``result.treatment_r2_cv`` near 1 means that the controls
  nearly fix the treatment. What is left to learn from is little, and the standard error is
  large. A value near 0 is no defect: it is what a randomized treatment gives.
- **Look at the propensities** of ``double_ml_interactive``. The result counts how many were set
  to a bound (``n_clipped``). If there are many, the average over all units is an extrapolation.
- **Change the seed of the folds.** If the estimate moves by more than a fraction of its standard
  error, report the median over several splits.

----

See also
--------

- :doc:`comparing_methods`: DML beside regressions, matching, weighting and lasso selection.
- :doc:`time_series_dml`: ordered data, panels and treatments in several periods.
- :doc:`/api/dml`: the estimators.
- ``examples/example_fwl_to_dml.py`` repeats sections 2, 3 and 5 over many datasets.
