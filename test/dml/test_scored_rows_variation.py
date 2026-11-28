"""``TemporalPLRDML`` refuses a treatment that is constant on the rows it scores (#76).

``TemporalPLRDML`` scores the rows that have an out-of-fold prediction; the first block of a
time-series split is trained on and never scored. A treatment that varies in that block alone
is constant on every scored row. Its "residual" there is the error of the nuisance prediction,
so the slope rests on how the two nuisance fits err together and not on held-out variation.
Over 400 draws of a switch at row 60 of 400, with ridge learners and ``n_lags=0``, the fit
returned estimates centered on the true slope with a standard error about 30% too small
(coverage 84.5%). With the class default ``n_lags=1`` the same design gave a mean estimate of
2.2 with a standard deviation of 3.0 and 52.8% coverage.

The check refuses numerical constancy, a spread within rounding of the level, and nothing
else. A treatment that varies on a few scored rows is fitted, and its interval can be far too
short; that is a separate defect (#81).
"""

import numpy as np
import pytest
from numpy.testing import assert_allclose

from dml_ts.dml import PanelDML, RollingWindowDML, TemporalPLRDML

LEARNERS = ["ridge", "lasso", "random_forest", "gradient_boosting"]
STRATEGIES = ["time_series_split", "blocked_cv", "purged_cv"]


def temporal_draw(treatment, seed=0):
    """Outcome with slope 2 on the given treatment and one control."""
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((len(treatment), 2))
    y = 2.0 * treatment + x[:, 1] + rng.standard_normal(len(treatment))
    return y, x


def temporal_fit(y, t, x, learner="ridge", **settings):
    settings.setdefault("n_lags", 0)
    return TemporalPLRDML(model_y=learner, model_t=learner, random_state=0, **settings).fit(y, t, x)


@pytest.mark.tier2
@pytest.mark.parametrize("learner", LEARNERS)
@pytest.mark.parametrize("levels", [(1.0, 0.0), (0.0, 1.0), (5.0, 3.0)])
def test_treatment_that_varies_only_before_the_scored_rows_is_refused(learner, levels):
    """A switch at row 60 of 400 lies inside the first block, which is trained on only."""
    before, after = levels
    treatment = np.where(np.arange(400) < 60, before, after)
    y, x = temporal_draw(treatment)
    message = rf"treatment is constant \({after:g}\) on the \d+ rows that have an out-of-fold"
    with pytest.raises(ValueError, match=message):
        temporal_fit(y, treatment, x, learner)


@pytest.mark.tier2
@pytest.mark.parametrize("strategy", STRATEGIES)
@pytest.mark.parametrize("gap", [0, 5])
@pytest.mark.parametrize("n_lags", [0, 1, 3])
def test_the_refusal_holds_for_every_split_strategy_gap_and_number_of_lags(n_lags, gap, strategy):
    """``n_lags=1`` is the class default.

    With five splits of 400 rows, ``time_series_split`` and ``purged_cv`` score rows 70 to 399
    and ``blocked_cv`` rows 66 to 395; lags move the first scored row by at most five.
    """
    treatment = (np.arange(400) < 60).astype(float)
    y, x = temporal_draw(treatment)
    with pytest.raises(ValueError, match="Treatment has no variation on the scored rows"):
        temporal_fit(y, treatment, x, n_lags=n_lags, gap=gap, cv_strategy=strategy)


@pytest.mark.tier2
@pytest.mark.parametrize(("n_lags", "scored"), [(0, 330), (1, 330), (5, 325)])
def test_the_refusal_counts_every_row_once(n_lags, scored):
    """The scored rows and "the other" rows add up to the rows that were passed."""
    treatment = (np.arange(400) < 60).astype(float)
    y, x = temporal_draw(treatment)
    counts = (
        rf"on the {scored} rows that have an out-of-fold prediction\. The other {400 - scored} rows"
    )
    with pytest.raises(ValueError, match=counts):
        temporal_fit(y, treatment, x, n_lags=n_lags)


@pytest.mark.tier2
def test_treatment_constant_up_to_rounding_on_the_scored_rows_is_refused():
    """0.1 + 0.2 and 0.3 differ in the last bit; a test for exact equality would fit them."""
    treatment = np.where(np.arange(400) % 2 == 0, 0.1 + 0.2, 0.3)
    treatment[:60] = np.random.default_rng(6).standard_normal(60)
    assert np.ptp(treatment[60:]) > 0
    y, x = temporal_draw(treatment)
    with pytest.raises(ValueError, match="Treatment has no variation on the scored rows"):
        temporal_fit(y, treatment, x)


@pytest.mark.tier2
def test_rare_binary_treatment_with_no_treated_scored_row_is_refused():
    treatment = np.zeros(400)
    treatment[[5, 17, 40]] = 1.0
    y, x = temporal_draw(treatment)
    with pytest.raises(ValueError, match="Treatment has no variation on the scored rows"):
        temporal_fit(y, treatment, x)


@pytest.mark.tier2
@pytest.mark.parametrize("learner", LEARNERS)
def test_treatment_that_switches_among_the_scored_rows_is_not_refused(learner):
    """The same step at row 200 is variation the scored rows see, and the slope is recovered."""
    treatment = (np.arange(400) >= 200).astype(float)
    y, x = temporal_draw(treatment)
    result = temporal_fit(y, treatment, x, learner)
    assert result.n_periods == 330
    assert_allclose(result.theta, 2.0, atol=0.5)


@pytest.mark.tier2
def test_one_treated_scored_row_is_outside_this_check():
    """The check refuses a constant treatment, and a single treated scored row is not constant.

    This marks the boundary of the check, not a design that works: over 400 draws of this
    design the estimates have a standard deviation of 0.97 against a mean reported standard
    error of 0.056, and the 95% interval covers the truth in 7.5% of them. The test passes
    when the fit returns; it says nothing about the estimate.
    """
    treatment = np.zeros(400)
    treatment[300] = 1.0
    y, x = temporal_draw(treatment)
    assert temporal_fit(y, treatment, x).n_periods == 330


@pytest.mark.tier2
def test_rolling_window_whose_treatment_varies_only_in_its_first_block_is_a_named_skip():
    """Each window is fitted by the same estimator and has its own unscored first block.

    The second window's treatment varies in its first 20 rows and is constant after them.
    It returned an estimate before; it is now skipped, and the warning names it.
    """
    rng = np.random.default_rng(2)
    treatment = rng.standard_normal(400)
    treatment[120:200] = 0.0
    y, x = temporal_draw(treatment, seed=2)
    rolling = RollingWindowDML(window_size=100, step_size=100, model_y="ridge", model_t="ridge")
    with pytest.warns(RuntimeWarning, match="center 150: Treatment has no variation on the scored"):
        rolling.fit(y, treatment, x)
    centers, slopes, _ = rolling.get_effects()
    assert list(centers) == [50, 250, 350]
    assert_allclose(slopes, 2.0, atol=0.6)


# ---------------------------------------------------------------------------- PanelDML
#
# Before its redesign PanelDML handed unit-major rows to the time-series split above, so the
# block that was trained on and never scored was the first UNITS. A treatment that varied only
# in those units gave 17.2 with a standard error of 5.7 (one unit) and 4.3 with 3.2 (five
# units) for a true slope of 2, and the refusal above reached only some of these panels. The
# redesign holds out whole units in turn, so every unit is scored and the case cannot arise.

PANEL_DESIGNS = [
    ("basis_within", "individual"),
    ("basis_within", "time"),
    ("basis_within", "twoway"),
    ("cre", "individual"),
    ("cre", "twoway"),
    ("first_difference", "individual"),
    ("first_difference", "twoway"),
]


def _panel_treated_in_the_first_units(treated_units, elsewhere=0.0):
    """30 units of 10 periods; the treatment varies in the first units and is fixed elsewhere."""
    rng = np.random.default_rng(0)
    units, periods = 30, 10
    individual = np.repeat(np.arange(units), periods)
    period = np.tile(np.arange(periods), units)
    x = rng.standard_normal((units * periods, 2))
    varying = rng.standard_normal(units * periods)
    treatment = np.where(individual < treated_units, varying, elsewhere)
    y = 2.0 * treatment + x[:, 1] + rng.standard_normal(units * periods)
    return y, treatment, x, individual, period


def _panel_fit(panel, nuisance, fixed_effects="individual"):
    model = PanelDML(
        nuisance=nuisance,
        fixed_effects=fixed_effects,
        model_y="ridge",
        model_t="ridge",
        random_state=0,
    )
    return model.fit(*panel)


@pytest.mark.tier2
@pytest.mark.parametrize(("nuisance", "fixed_effects"), PANEL_DESIGNS)
@pytest.mark.parametrize(("treated_units", "bound"), [(1, 1.4), (5, 0.6)])
def test_panel_whose_treatment_varies_in_a_few_units_scores_those_units(
    treated_units, bound, nuisance, fixed_effects
):
    """Every unit is scored, and the estimate comes from the units whose treatment varies.

    Over 200 seeds of this panel with unit effects the estimate has a mean of 2.00 to 2.03
    under each nuisance treatment, and a standard deviation of 0.38 to 0.47 with one such unit
    and 0.15 to 0.19 with five; the bounds are three of those.

    The interval is another matter, and this test does not pin it: clustered by unit it
    covered the slope in 13 to 34% of the 200 seeds with one such unit and in 80 to 85% with
    five (90 to 92.5% when all thirty vary;
    ``docs/audits/2026-11-28_paneldml_study/few_treated_units.py``). A cluster-robust standard error needs many units
    that carry treatment variation.
    """
    fit = _panel_fit(_panel_treated_in_the_first_units(treated_units), nuisance, fixed_effects)
    assert fit.n_units == 30
    assert fit.n_periods == (270 if nuisance == "first_difference" else 300)
    assert abs(fit.theta - 2.0) < bound


@pytest.mark.tier2
@pytest.mark.parametrize("nuisance", ["basis_within", "first_difference"])
@pytest.mark.parametrize("dose", [0.1, 1.7, "own"])
def test_a_fixed_dose_in_the_other_units_is_removed_with_the_unit_effects(dose, nuisance):
    """A treatment level that is constant within a unit carries no within-unit contrast.

    Before the redesign such a panel was refused for one shared dose in a balanced panel and
    fitted on rounding residue for a dose of its own in every unit. Here the dose is removed
    exactly: the fit is the one with zero in those units.
    """
    zero = _panel_treated_in_the_first_units(1)
    individual = zero[3]
    doses = np.round(np.random.default_rng(1).uniform(0.1, 3.0, 30), 2)[individual]
    elsewhere = doses if dose == "own" else dose
    panel = _panel_treated_in_the_first_units(1, elsewhere)
    y = zero[0] + 2.0 * (panel[1] - zero[1])  # the same noise, the other treatment
    assert_allclose(panel[0], y)
    base = _panel_fit(zero, nuisance)
    shifted = _panel_fit(panel, nuisance)
    # The outcome moves by a unit constant as well, and that is removed too.
    assert_allclose([shifted.theta, shifted.se], [base.theta, base.se], rtol=1e-8)


@pytest.mark.tier2
@pytest.mark.parametrize("nuisance", ["basis_within", "cre", "first_difference"])
def test_panel_with_every_unit_treated_keeps_its_estimate(nuisance):
    fit = _panel_fit(_panel_treated_in_the_first_units(30), nuisance)
    assert_allclose(fit.theta, 2.0, atol=0.2)
