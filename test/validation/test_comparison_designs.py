"""Tests of the simulated designs: the stated effect and conditional means must be the true ones."""

import numpy as np
import pytest

from dml_ts.validation import comparison_designs as designs
from dml_ts.validation.classical_estimators import ols_effect

pytestmark = pytest.mark.tier2


@pytest.mark.parametrize("name", designs.CROSS_SECTION)
def test_cross_section_nuisances_are_conditional_means(name):
    """Residuals from the true means are uncorrelated with every function of the controls."""
    d = designs.CROSS_SECTION[name](40_000, np.random.default_rng(0))
    known = d.nuisances
    x = d.X[:, :3]
    tests = np.column_stack([np.ones(len(x)), x, np.abs(x), np.sin(2 * x), (x[:, 0] > 0) * x[:, 1]])
    residuals = {"outcome": d.Y - known.outcome, "treatment": d.T - known.treatment}
    if known.outcome_treated is not None:
        residuals["treated"] = np.where(d.T == 1, d.Y - known.outcome_treated, 0)
        residuals["control"] = np.where(d.T == 0, d.Y - known.outcome_control, 0)
    for part, residual in residuals.items():
        moments = tests * residual[:, None]
        z = moments.mean(axis=0) / (moments.std(axis=0) / np.sqrt(len(x)))
        assert np.abs(z).max() < 4, part


def test_the_slope_of_the_varying_effect():
    d = designs.CROSS_SECTION["varying effect"](400_000, np.random.default_rng(1))
    e = d.nuisances.treatment
    weight = e * (1 - e)
    assert np.average(1 + d.X[:, 0], weights=weight) == pytest.approx(d.slope, abs=0.01)
    assert d.truth == 1.0
    assert d.slope == pytest.approx(1.40, abs=0.005)


@pytest.mark.parametrize("name", designs.TIME_SERIES)
def test_series_nuisances_leave_unpredictable_residuals(name):
    d = designs.TIME_SERIES[name](8_000, np.random.default_rng(2))
    if name in ("moving sums", "hidden"):
        assert d.nuisances is None
        return
    history = np.column_stack([d.X[1:, :3], d.X[:-1, :3], d.T[:-1], d.Y[:-1]])
    tests = np.column_stack([np.ones(len(history)), history, np.abs(history)])
    for residual in (d.Y[1:] - d.nuisances.outcome, d.T[1:] - d.nuisances.treatment):
        moments = tests * residual[:, None]
        z = moments.mean(axis=0) / (moments.std(axis=0) / np.sqrt(len(residual)))
        assert np.abs(z).max() < 4


def test_moving_sums_overlap_for_three_periods():
    shocks = np.random.default_rng(3).normal(size=100_000)
    z = designs._moving_sum(shocks, 4)
    correlations = [np.corrcoef(z[k:], z[: len(z) - k])[0, 1] for k in (1, 2, 3, 4)]
    np.testing.assert_allclose(correlations, [0.75, 0.5, 0.25, 0], atol=0.015)
    assert z.std() == pytest.approx(1, abs=0.02)


@pytest.mark.parametrize("coefficient", [0.6, 0.98])
def test_the_controls_start_from_their_stationary_distribution(coefficient):
    shocks = np.random.default_rng(4).normal(size=(3, 20_000))
    path = designs._autoregression(shocks, coefficient)
    np.testing.assert_allclose(path.std(axis=1), 1 / np.sqrt(1 - coefficient**2), rtol=0.03)


def test_the_response_to_a_unit_of_treatment():
    """The recursion of the design, run with and without one extra unit of treatment."""
    T, Y = np.zeros((2, 9))
    for t in range(9):
        T[t] = (t == 0) + (0.5 * T[t - 1] if t else 0)
        Y[t] = T[t] + (0.5 * Y[t - 1] if t else 0)
    np.testing.assert_allclose([designs.impulse_response(h) for h in range(9)], Y)


@pytest.mark.parametrize("name", designs.DYNAMIC_TREATMENTS)
def test_the_effects_of_the_dynamic_designs(name):
    """OLS with the true surfaces of the exogenous controls recovers the effects one by one."""
    d = designs.DYNAMIC_TREATMENTS[name](30_000, np.random.default_rng(5))
    T, X = d.T.reshape(-1, 3), d.X.reshape(-1, 3, 3)
    left = d.Y.reshape(-1, 3)[:, -1].copy()
    if name == "interaction":
        surface = ((X[:, :, 1] > 0) & (X[:, :, 2] > 0)).astype(float)
    else:
        surface = X[:, :, 1] + X[:, :, 2]
    for period in (2, 1, 0):
        history = np.column_stack([X[:, : period + 1, 0], surface[:, : period + 1], T[:, :period]])
        effect = ols_effect(left, T[:, period], history)
        assert abs(effect.value - d.truth[period]) < 4 * effect.se
        left -= effect.value * T[:, period]


@pytest.mark.parametrize(
    "family",
    ["CROSS_SECTION", "TIME_SERIES", "IMPULSE_RESPONSES", "PANEL", "DYNAMIC_TREATMENTS"],
)
def test_a_seed_fixes_the_dataset(family):
    for draw in getattr(designs, family).values():
        one, two = (draw(60, np.random.default_rng(9)) for _ in range(2))
        np.testing.assert_array_equal(one.Y, two.Y)
        np.testing.assert_array_equal(one.X, two.X)
        assert np.isfinite(one.Y).all()
