Examples
========

Scripts that run as they are, for example ``venv/bin/python examples/example_fwl_to_dml.py``. The first
five show one estimator each. The scripts whose title starts with *Comparison* set DML beside the
other methods for the same question.

.. contents:: Example Index
   :local:
   :depth: 1

----

FWL to DML
----------

Linear residualization, a learner without cross-fitting and DML, on four designs with a known
effect. Every number is a mean over 15 datasets.

.. literalinclude:: ../../../examples/example_fwl_to_dml.py
   :language: python
   :caption: examples/example_fwl_to_dml.py

----

Time Series DML
---------------

TemporalPLRDML with temporal cross-validation and HAC standard errors
on autocorrelated data.

.. literalinclude:: ../../../examples/example_time_series_dml.py
   :language: python
   :caption: examples/example_time_series_dml.py

----

Rolling-Window DML
------------------

``RollingWindowDML`` on a series whose effect rises over time, beside a rolling regression.

.. literalinclude:: ../../../examples/example_rolling_window_dml.py
   :language: python
   :caption: examples/example_rolling_window_dml.py

----

Panel DML
---------

``PanelDML`` in its supported configuration on a synthetic panel: unit effects removed from
the outcome, the treatment and a cubic dictionary of the controls
(``nuisance="basis_within"``), cross-validated ridge learners, and unit-clustered standard
errors.

.. literalinclude:: ../../../examples/example_panel_dml.py
   :language: python
   :caption: examples/example_panel_dml.py

----

Dynamic G-Estimation
--------------------

Recursive dynamic g-estimation (``DynamicGEstimationDML``) recovering
period-specific blips ``theta_1..theta_m`` for a linear SNMM, with a gated
EconML ``DynamicDML`` cross-check.

.. literalinclude:: ../../../examples/example_dynamic_g_estimation.py
   :language: python
   :caption: examples/example_dynamic_g_estimation.py

----

Comparison: Independent Rows
----------------------------

Regressions, lasso selection, matching, weighting, plug-in learning and DML on four designs, and
on many datasets of one of them.

.. literalinclude:: ../../../examples/example_compare_cross_section.py
   :language: python
   :caption: examples/example_compare_cross_section.py

----

Comparison: Four Shapes of an Interaction
-----------------------------------------

Boosted trees as set here find a jump where two controls are both high. They miss a jump where two
controls have the same sign, a product, and a jump in the signs of three controls. They find the first
two of these if they may go on for longer, or if they get the products of the controls as further columns.

.. literalinclude:: ../../../examples/example_compare_interactions.py
   :language: python
   :caption: examples/example_compare_interactions.py

----

Comparison: 401(k) Eligibility
------------------------------

The application of Chernozhukov et al. (2018) with every method, for all households and for the
eligible ones.

.. literalinclude:: ../../../examples/example_compare_401k.py
   :language: python
   :caption: examples/example_compare_401k.py

----

Comparison: An Instrument
-------------------------

Two-stage least squares and DML with an instrument for a hidden confounder, on simulated data and
for participation in a 401(k) plan.

.. literalinclude:: ../../../examples/example_compare_instrument.py
   :language: python
   :caption: examples/example_compare_instrument.py

----

Comparison: Effect Functions
----------------------------

How the effect depends on the controls: S-, T-, X-, DR- and R-learner with the same boosted trees.

.. literalinclude:: ../../../examples/example_compare_effect_functions.py
   :language: python
   :caption: examples/example_compare_effect_functions.py

----

Comparison: One Series
----------------------

Regressions on the history, double selection and DML with three kinds of folds, for feedback, an
interaction of two controls, and persistent controls.

.. literalinclude:: ../../../examples/example_compare_time_series.py
   :language: python
   :caption: examples/example_compare_time_series.py

----

Comparison: Effects Some Periods Later
--------------------------------------

Local projections, a vector autoregression and DML local projections.

.. literalinclude:: ../../../examples/example_compare_impulse_responses.py
   :language: python
   :caption: examples/example_compare_impulse_responses.py

----

Comparison: Panel
-----------------

Pooled regression, first differences, unit effects and ``PanelDML``.

.. literalinclude:: ../../../examples/example_compare_panel.py
   :language: python
   :caption: examples/example_compare_panel.py

----

Comparison: Treatments in Several Periods
-----------------------------------------

Three regressions, linear g-estimation and ``DynamicGEstimationDML``.

.. literalinclude:: ../../../examples/example_compare_dynamic_treatments.py
   :language: python
   :caption: examples/example_compare_dynamic_treatments.py

----

Comparison: Quarterly Macroeconomic Data
----------------------------------------

An effect planted on real controls shows which methods work on 202 quarters. Then local projections,
a vector autoregression and DML estimate the response of unemployment to the Treasury bill rate.

.. literalinclude:: ../../../examples/example_compare_macro_data.py
   :language: python
   :caption: examples/example_compare_macro_data.py

----

Insurance DGP
-------------

Insurance pricing DGP at multiple realism levels — from simple linear
to fully nonlinear with temporal dynamics.

.. literalinclude:: ../../../examples/example_insurance_dgp.py
   :language: python
   :caption: examples/example_insurance_dgp.py

----

Sensitivity Analysis
--------------------

An illustrative log-gamma bias curve for a DML estimate and standard error.

.. literalinclude:: ../../../examples/example_sensitivity.py
   :language: python
   :caption: examples/example_sensitivity.py

----

Research Pipeline Utilities
---------------------------

Registry and causal-monitoring utilities used as reproducible research/demo
code. This example is not a production deployment claim.

.. literalinclude:: ../../../examples/example_production_pipeline.py
   :language: python
   :caption: examples/example_production_pipeline.py
