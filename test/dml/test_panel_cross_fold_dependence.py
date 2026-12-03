"""Period effects taken from the training units: the dependence between folds, exactly (#110).

With ``fixed_effects="time"`` or ``"twoway"`` a held-out unit cannot supply its own period
effect, so ``within_transform_fold`` estimates the effect on the training units and subtracts
it from the held-out rows (``dml_ts/dml/_panel.py``, the branch below
``_refuse_dates_without_training_rows``). Two units then share the period means that were
taken from them or from their neighbours, and their scores are correlated although the data
are independent across units. The unit-clustered variance counts every unit as independent.

The tests state what the estimator does in one stripped design, and every test uses that
design: ``fixed_effects="time"`` (``"twoway"`` is not run), a balanced panel, a control
column of zeros, and standard-normal treatment and outcome noise that are independent across
units and periods. The residuals are then known as a matrix applied to the data:

* the covariance of two held-out residuals of one period, in closed form (``n`` units, ``K``
  folds of equal size, ``m = n (K - 1) / K`` training units, ``r = K / (K - 1)``): ``1 + 1/m``
  for one unit, ``1/m`` for two units of one fold, ``-r**2 / n`` for two units of two folds;
* what this does to the scores at 24 units and 3 folds: the pairs of units add 43/289 = 0.149
  to the variance of the summed scores, and with 16 periods the root of the expected
  unit-clustered variance is 0.928 of the root mean squared error;
* that more folds reduce the shortfall and do not remove it: 0.962 at 6 folds, and 0.975 when
  every unit is its own fold, where the fit is the regression on period-demeaned data.

These figures are not the 0.86 that #110 reports for the stress study's panel of the same
size (0.867 in the stress study's own run, ``docs/CURRENT_STATUS.md``). That panel has unit
effects as well, informative controls fitted through a ridge on a polynomial dictionary, and
a figure that is the mean standard error over the sampling SD.
Nothing here tests that design; the stripped design accounts for a part of its shortfall.

The closed forms are this repository's own algebra (audit of 3 December 2026); no paper is
cited for them. ``PanelDML`` is fitted with the package's ridge on a control column of zeros.
"""

from __future__ import annotations

from fractions import Fraction

import numpy as np
import pytest
from numpy.testing import assert_allclose

from dml_ts.dml import PanelDML
from dml_ts.dml._panel import unit_folds, within_transform_fold


def _balanced_panel(n_units, n_periods):
    """Unit and period of every row, sorted by unit and then by period."""
    unit, date = np.indices((n_units, n_periods)).reshape(2, -1)
    return unit, date


def _residual_maker(unit, date, n_folds, seed):
    """The matrix that takes the data to the held-out residuals, and each row's fold.

    Built by applying ``within_transform_fold`` to the identity, so it is the function's own
    linear map and not a re-derivation of it.
    """
    n = len(unit)
    maker = np.zeros((n, n))
    fold = np.empty(n, dtype=int)
    for k, (train, test) in enumerate(unit_folds(unit, n_folds, seed)):
        _, maker[test] = within_transform_fold(np.eye(n), unit, date, train, test, "time")
        fold[test] = k
    return maker, fold


def _by_unit(pairs_of_rows, n_units):
    """Sum a rows-by-rows matrix over the periods of each pair of units."""
    n_periods = len(pairs_of_rows) // n_units
    return pairs_of_rows.reshape(n_units, n_periods, n_units, n_periods).sum(axis=(1, 3))


def _pair_shares(n_units, n_folds):
    """Covariance of the scores of two units, summed over pairs, per unit of own variance.

    A score is a unit's sum of treatment residual times outcome residual, with independent
    unit-variance treatment and outcome noise and the true slope. Its covariance for two
    units is the squared covariance of their residuals, summed over the periods.
    """
    in_fold = Fraction(n_units, n_folds)
    m, r = n_units - in_fold, Fraction(n_folds, n_folds - 1)
    own = (1 + 1 / m) ** 2
    same_fold = (in_fold - 1) / m**2 / own
    different_fold = (n_units - in_fold) * (r**2 / n_units) ** 2 / own
    return same_fold, different_fold


def _expected_squares(maker, treatment, n_units, gram=None):
    """``E[se**2]`` and ``E[(estimate - slope)**2]`` given the treatment, for unit-variance noise.

    The estimate's error is ``sum_i s_i / D`` with ``s_i`` the score of unit ``i`` and ``D``
    the sum of squared treatment residuals. The clustered variance is ``n / (n - 1)`` times
    the sum of squared scores at the estimate, ``s_i - q_i * sum_j s_j`` with ``q_i`` the
    unit's share of ``D``, over ``D**2``. ``gram`` is ``maker @ maker.T``, for a caller that
    has it already.
    """
    residual = maker @ treatment
    total = residual @ residual
    if gram is None:
        gram = maker @ maker.T
    score_covariance = _by_unit(residual[:, None] * gram * residual[None, :], n_units)
    share = _by_unit(np.diag(residual**2), n_units).diagonal() / total
    at_the_estimate = (
        score_covariance.diagonal()
        - 2 * share * score_covariance.sum(axis=1)
        + share**2 * score_covariance.sum()
    )
    clustered = n_units / (n_units - 1) * at_the_estimate.sum() / total**2
    return clustered, score_covariance.sum() / total**2


def _fit(outcome, treatment, unit, date, n_folds, seed):
    model = PanelDML(
        nuisance="basis_within",
        fixed_effects="time",
        model_y="ridge",
        model_t="ridge",
        n_folds=n_folds,
        random_state=seed,
    )
    return model.fit(outcome, treatment, np.zeros((len(unit), 1)), unit, date)


@pytest.mark.tier1
@pytest.mark.parametrize(("n_units", "n_folds"), [(24, 3), (24, 6), (30, 5), (24, 24)])
def test_period_means_of_the_training_units_leave_a_known_covariance(n_units, n_folds):
    unit, date = _balanced_panel(n_units, 4)
    maker, fold = _residual_maker(unit, date, n_folds, seed=0)
    m = n_units * (n_folds - 1) // n_folds
    r = n_folds / (n_folds - 1)
    one_unit = unit[:, None] == unit[None, :]
    one_fold = fold[:, None] == fold[None, :]
    one_period = date[:, None] == date[None, :]
    expected = np.where(one_unit, 1 + 1 / m, np.where(one_fold, 1 / m, -(r**2) / n_units))
    assert_allclose(maker @ maker.T, expected * one_period, atol=1e-12)

    # The covariance of two scores is the squared covariance of the residuals, period by period.
    score_covariance = _by_unit((maker @ maker.T) ** 2, n_units)
    units_in_one_fold = _by_unit(one_fold.astype(float), n_units) > 0
    own = score_covariance.diagonal().sum()
    same = score_covariance[units_in_one_fold].sum() - own
    different = score_covariance[~units_in_one_fold].sum()
    same_fold, different_fold = _pair_shares(n_units, n_folds)
    expected_shares = [float(same_fold), float(different_fold)]
    assert_allclose([same / own, different / own], expected_shares, atol=1e-12)


@pytest.mark.tier1
def test_one_unit_per_fold_is_the_regression_on_period_demeaned_data():
    """Leaving one unit out rescales the period-demeaned data by ``n / (n - 1)``, no more."""
    unit, date = _balanced_panel(24, 4)
    maker, _ = _residual_maker(unit, date, n_folds=24, seed=0)
    period_mean = (date[:, None] == date[None, :]) / 24
    assert_allclose(maker, 24 / 23 * (np.eye(len(unit)) - period_mean), atol=1e-12)


@pytest.mark.tier1
def test_pairs_of_units_add_43_of_289_to_the_score_variance_at_24_units_and_3_folds():
    assert _pair_shares(24, 3) == (Fraction(7, 289), Fraction(36, 289))
    assert _pair_shares(24, 6) == (Fraction(1, 147), Fraction(16, 245))
    assert _pair_shares(24, 24) == (0, Fraction(1, 23))
    # More units at 3 folds halve the total with each doubling, to first order.
    totals = [float(sum(_pair_shares(n_units, 3))) for n_units in (24, 48, 96)]
    assert totals == pytest.approx([0.1488, 0.0799, 0.0414], abs=5e-5)


@pytest.mark.tier2
@pytest.mark.parametrize(("n_folds", "seed"), [(3, 0), (6, 1), (24, 2)])
def test_residuals_of_a_fit_are_the_data_less_the_training_units_period_means(n_folds, seed):
    unit, date = _balanced_panel(24, 16)
    treatment, outcome = np.random.default_rng(seed).standard_normal((2, len(unit)))
    fit = _fit(outcome, treatment, unit, date, n_folds, seed)
    maker, fold = _residual_maker(unit, date, n_folds, seed)
    rows = fit.scored_row_indices
    assert len(rows) == len(unit)
    assert_allclose(fit.fold_ids, fold[rows])
    assert_allclose(fit.T_residual, (maker @ treatment)[rows], atol=1e-12)
    assert_allclose(fit.Y_residual, (maker @ outcome)[rows], atol=1e-12)


@pytest.mark.tier2
@pytest.mark.parametrize(
    ("n_units", "n_periods", "n_folds", "seed"), [(12, 4, 3, 0), (12, 4, 12, 1), (24, 16, 3, 2)]
)
def test_expected_clustered_variance_and_squared_error_follow_from_the_covariance(
    n_units, n_periods, n_folds, seed
):
    """Both expectations, taken through ``PanelDML`` itself, equal the closed-form algebra.

    The estimate is linear in the outcome and the squared standard error is a quadratic form in
    it. For unit-variance outcome noise their expectations given the treatment are therefore
    the sums, over the unit vectors as outcomes, of ``theta**2`` and of ``se**2``.
    """
    unit, date = _balanced_panel(n_units, n_periods)
    treatment = np.random.default_rng(seed).standard_normal(len(unit))
    fits = [_fit(row, treatment, unit, date, n_folds, seed) for row in np.eye(len(unit))]
    maker, _ = _residual_maker(unit, date, n_folds, seed)
    clustered, squared_error = _expected_squares(maker, treatment, n_units)
    assert_allclose(sum(fit.se**2 for fit in fits), clustered, rtol=1e-9)
    assert_allclose(sum(fit.theta**2 for fit in fits), squared_error, rtol=1e-9)
    assert clustered < squared_error


@pytest.mark.tier2
def test_the_unit_clustered_se_is_short_at_24_units_and_less_short_with_more_folds():
    """0.928 of the root mean squared error at 3 folds, 0.962 at 6, 0.975 at 24 (24 by 16).

    Each figure is a ratio of root mean squares, not the mean standard error over the sampling
    SD: the root of the ratio of the two expectations of the test above, each summed over the
    standard-normal treatment paths of seeds 0 to 1999. The ratio varies by path (its standard
    deviation is 0.019 at 3 folds), so the figure carries a Monte Carlo error of about 0.0005;
    over the fold seeds 0 to 5 it ranged from 0.9278 to 0.9289 at 3 folds. No fit is run here;
    the test above ties the algebra to the fit. The plug-in
    ``sqrt(n / (n - 1) * (1 / (1 + shares) - 1 / n))`` gives 0.930, 0.964 and 0.978: the squared
    scores at the estimate lose one part in ``n``, which the plain ``1 / sqrt(1 + shares)`` =
    0.933 at 3 folds leaves out.
    """
    unit, date = _balanced_panel(24, 16)
    fractions = {}
    for n_folds in (3, 6, 24):
        maker, _ = _residual_maker(unit, date, n_folds, seed=0)
        gram = maker @ maker.T
        paths = (np.random.default_rng(seed).standard_normal(len(unit)) for seed in range(2000))
        clustered, squared_error = np.sum(
            [_expected_squares(maker, t, 24, gram) for t in paths], axis=0
        )
        fractions[n_folds] = np.sqrt(clustered / squared_error)
        shares = float(sum(_pair_shares(24, n_folds)))
        plug_in = np.sqrt(24 / 23 * (1 / (1 + shares) - 1 / 24))
        assert fractions[n_folds] == pytest.approx(plug_in, abs=4e-3)
    assert fractions[3] == pytest.approx(0.928, abs=2e-3)
    assert fractions[6] == pytest.approx(0.962, abs=2e-3)
    assert fractions[24] == pytest.approx(0.975, abs=2e-3)
    # The plain formula, without the centring at the estimate, is too high at 3 folds.
    assert fractions[3] < 1 / np.sqrt(1 + float(sum(_pair_shares(24, 3)))) - 3e-3
