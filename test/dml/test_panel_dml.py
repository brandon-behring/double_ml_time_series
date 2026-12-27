"""The redesigned ``PanelDML`` and its three nuisance treatments (dml_ts/dml/_panel.py).

What is checked, and against what:

- the fixed-effect transforms against a dummy regression;
- ``basis_within``: a nuisance in the span of the dictionary is predicted exactly on held-out
  units, where demeaning the controls first is not; the transform commutes with a linear fit;
- ``cre``: the learners' inputs and the residual formula, with a learner whose predictions are
  known;
- ``first_difference``: the pairs, the inputs and the rows lost at a gap;
- the whole fit with linear learners against a computation written out here, and its standard
  error against statsmodels' cluster-robust covariance;
- the input boundary and the identifiers;
- recovery on the generator of the frozen protocol, at a few replications.
"""

import warnings

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
from numpy.testing import assert_allclose
from scipy import stats as scipy_stats
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import (
    LassoCV,
    LinearRegression,
    LogisticRegression,
    Ridge,
    RidgeClassifier,
    RidgeCV,
)
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import (
    MaxAbsScaler,
    MinMaxScaler,
    PolynomialFeatures,
    RobustScaler,
    StandardScaler,
)

from dml_ts.dml import PanelDML, PanelDMLResult, PanelNuisanceNotValidatedWarning
from dml_ts.dml._panel import (
    BASIS_DEGREE,
    REFUSED_BY_NAME_UNLESS_SUPPORTED,
    SUPPORTED_NUISANCE,
    absorb_twoway,
    basis_within_fold,
    cre_features,
    cre_fold,
    cross_fit_panel,
    first_difference_design,
    first_difference_fold,
    fixed_effects_transform,
    group_means,
    refuse_nonlinear_learner,
    unit_folds,
    within_transform_fold,
)


def _unbalanced_panel(seed: int, n_units: int = 14, n_dates: int = 7, drop: float = 0.2):
    """Unit and date codes of a panel with rows missing at random, sorted by unit and date."""
    rng = np.random.default_rng(seed)
    unit, date = np.indices((n_units, n_dates)).reshape(2, -1)
    keep = rng.random(unit.size) > drop
    return rng, unit[keep], date[keep]


def _protocol_panel(seed: int, n_units: int, cell: str, n_dates: int = 6):
    """The base generator of the frozen protocol (section 2): true effect 2."""
    rng = np.random.default_rng(seed)
    unit = np.repeat(np.arange(n_units), n_dates)
    date = np.tile(np.arange(n_dates), n_units)
    alpha = rng.normal(size=n_units)
    mu = 1.2 * alpha + rng.normal(scale=0.5, size=n_units)
    x = mu[unit] + rng.normal(size=unit.size)
    g = x if cell == "linear" else x**2
    t = alpha[unit] + 0.8 * g + rng.normal(size=unit.size)
    y = 2.0 * t + alpha[unit] + g + rng.normal(size=unit.size)
    return y, t, x[:, None], unit, date


class _Known(RegressorMixin, BaseEstimator):
    """A learner whose predictions are a known function of its inputs: 3 * column 0 + column 1."""

    def fit(self, X, y):
        self.n_features_in_ = X.shape[1]
        return self

    def predict(self, X):
        return 3.0 * X[:, 0] + X[:, 1]


# ----------------------------------------------------------------------- the transforms


@pytest.mark.tier1
class TestFixedEffectTransforms:
    def test_group_means_by_code(self):
        data = np.array([[1.0, 10.0], [3.0, 30.0], [8.0, 80.0]])
        means = group_means(data, np.array([2, 2, 0]))
        assert_allclose(means, [[8.0, 80.0], [0.0, 0.0], [2.0, 20.0]])

    @pytest.mark.parametrize("seed", [0, 1, 2])
    def test_two_way_absorption_is_the_residual_of_a_dummy_regression(self, seed):
        rng, unit, date = _unbalanced_panel(seed)
        data = rng.normal(size=(unit.size, 3)) + rng.normal(size=(14, 3))[unit] * 5
        residual, _ = absorb_twoway(data, unit, date)
        dummies = np.column_stack([np.eye(14)[unit], np.eye(7)[date]])
        expected = data - dummies @ np.linalg.lstsq(dummies, data, rcond=None)[0]
        assert_allclose(residual, expected, atol=1e-10)

    def test_a_rotating_panel_is_projected_exactly(self):
        """300 units, each on 3 consecutive dates of 60: connected, and far from balanced.

        Alternating unit and date means did not converge on it in 10,000 passes.
        """
        rng = np.random.default_rng(15)
        start = rng.integers(0, 58, size=300)
        unit = np.repeat(np.arange(300), 3)
        date = (start[:, None] + np.arange(3)).ravel()
        data = rng.normal(size=(900, 2)) + rng.normal(size=(60, 2))[date] * 4
        residual, _ = absorb_twoway(data, unit, date)
        dummies = np.column_stack([np.eye(300)[unit], np.eye(60)[date]])
        expected = data - dummies @ np.linalg.lstsq(dummies, data, rcond=None)[0]
        assert_allclose(residual, expected, atol=1e-9)

    def test_one_pass_of_each_mean_is_not_the_projection_when_rows_are_missing(self):
        rng, unit, date = _unbalanced_panel(3)
        data = rng.normal(size=(unit.size, 1)) + 3 * rng.normal(size=(7, 1))[date]
        once = data - group_means(data, unit)[unit]
        once = once - group_means(once, date)[date]
        exact, _ = absorb_twoway(data, unit, date)
        assert np.max(np.abs(once - exact)) > 1e-3

    @pytest.mark.parametrize("fixed_effects", ["individual", "time", "twoway"])
    def test_the_transform_removes_the_effects_it_names(self, fixed_effects):
        rng, unit, date = _unbalanced_panel(4)
        noise = rng.normal(size=(unit.size, 1))
        effects = {
            "individual": 7 * rng.normal(size=(14, 1))[unit],
            "time": 7 * rng.normal(size=(7, 1))[date],
        }
        effects["twoway"] = effects["individual"] + effects["time"]
        with_effects = fixed_effects_transform(
            noise + effects[fixed_effects], unit, date, fixed_effects
        )
        without = fixed_effects_transform(noise, unit, date, fixed_effects)
        assert_allclose(with_effects, without, atol=1e-10)

    def test_held_out_units_use_their_own_means_and_the_training_date_effects(self):
        rng, unit, date = _unbalanced_panel(5)
        data = rng.normal(size=(unit.size, 2))
        test = np.flatnonzero(unit >= 10)
        train = np.flatnonzero(unit < 10)
        _, held = within_transform_fold(data, unit, date, train, test, "individual")
        for u in np.unique(unit[test]):
            rows = unit[test] == u
            assert_allclose(held[rows], data[test][rows] - data[test][rows].mean(axis=0))
        training, held = within_transform_fold(data, unit, date, train, test, "time")
        means = group_means(data[train], date[train])
        assert_allclose(training, data[train] - means[date[train]])
        assert_allclose(held, data[test] - means[date[test]])

    def test_the_transform_commutes_with_a_linear_combination(self):
        """Q(B) @ beta is Q(B @ beta): what makes a linear fit after the transform exact."""
        rng, unit, date = _unbalanced_panel(6)
        basis = rng.normal(size=(unit.size, 4))
        beta = np.array([1.5, -2.0, 0.25, 3.0])
        test = np.flatnonzero(unit % 4 == 0)
        train = np.flatnonzero(unit % 4 != 0)
        for fixed_effects in ("individual", "time", "twoway"):
            parts = within_transform_fold(basis, unit, date, train, test, fixed_effects)
            whole = within_transform_fold(
                (basis @ beta)[:, None], unit, date, train, test, fixed_effects
            )
            for part, combined in zip(parts, whole, strict=True):
                assert_allclose(part @ beta, combined[:, 0], atol=1e-10)


# -------------------------------------------------------------------- basis, then within


@pytest.mark.tier1
class TestBasisWithin:
    @pytest.mark.parametrize("fixed_effects", ["individual", "twoway"])
    def test_a_polynomial_nuisance_with_unit_effects_is_predicted_exactly(self, fixed_effects):
        """With g and m in the span of the dictionary, the held-out residuals are zero."""
        rng, unit, date = _unbalanced_panel(7, n_units=30, n_dates=6, drop=0.15)
        alpha = 4 * rng.normal(size=30)[unit]
        period = 4 * rng.normal(size=6)[date] if fixed_effects == "twoway" else 0.0
        x = rng.normal(size=(unit.size, 2)) + 0.5 * alpha[:, None]
        y = x[:, 0] ** 2 - 2 * x[:, 0] * x[:, 1] + x[:, 1] ** 3 + alpha + period
        t = 0.5 * x[:, 0] ** 3 + x[:, 1] - alpha + 2 * period
        test = np.flatnonzero(unit % 3 == 0)
        train = np.flatnonzero(unit % 3 != 0)
        ols = LinearRegression()
        targets, fitted = basis_within_fold(
            y, t, x, unit, date, train, test, fixed_effects, ols, ols
        )
        assert np.std(targets, axis=0).min() > 0.5
        assert_allclose(fitted, targets, atol=1e-8)

        # Demeaning the controls before the fit, the earlier procedure, misses the same
        # nuisance by far: the square of a demeaned control is not the demeaned square.
        data = np.column_stack((y, t, x))
        training, held = within_transform_fold(data, unit, date, train, test, fixed_effects)
        early = LinearRegression().fit(training[:, 2:], training[:, 0]).predict(held[:, 2:])
        assert np.sqrt(np.mean((early - held[:, 0]) ** 2)) > 0.5

    def test_the_dictionary_is_cubic_and_standardized_on_the_training_rows(self):
        rng, unit, date = _unbalanced_panel(8)
        x = 50 + 9 * rng.normal(size=(unit.size, 2))
        y, t = rng.normal(size=(2, unit.size))
        test = np.flatnonzero(unit >= 11)
        train = np.flatnonzero(unit < 11)

        class _Record(_Known):
            seen: list = []

            def fit(self, X, y):
                type(self).seen.append(X.copy())
                return super().fit(X, y)

        _Record.seen = []
        basis_within_fold(y, t, x, unit, date, train, test, "individual", _Record(), _Record())
        z = (x - x[train].mean(axis=0)) / x[train].std(axis=0)
        dictionary = PolynomialFeatures(BASIS_DEGREE, include_bias=False).fit_transform(z)
        assert dictionary.shape[1] == 9
        expected = dictionary[train] - group_means(dictionary[train], unit[train])[unit[train]]
        assert_allclose(_Record.seen[0], expected, atol=1e-10)
        assert_allclose(_Record.seen[1], expected, atol=1e-10)

    def test_a_learner_that_is_not_linear_is_refused(self):
        refuse_nonlinear_learner("model_y", RidgeCV())
        refuse_nonlinear_learner("model_y", make_pipeline(StandardScaler(), LassoCV()))
        with pytest.raises(ValueError, match="model_t must be a linear model .* RandomForest"):
            refuse_nonlinear_learner("model_t", RandomForestRegressor())
        with pytest.raises(ValueError, match="model_y must be a linear model"):
            PanelDML(nuisance="basis_within", model_y="random_forest", model_t="ridge")
        with pytest.raises(ValueError, match="model_t must be a linear model"):
            PanelDML(
                nuisance="basis_within",
                model_y="lasso",
                model_t=make_pipeline(StandardScaler(), RandomForestRegressor()),
            )

    def test_a_classifier_and_a_pipeline_with_a_nonlinear_step_are_refused(self):
        """Squaring a within-transformed column is not the transform of its square."""
        with pytest.raises(ValueError, match="model_y must be a linear model .* RidgeClassifier"):
            refuse_nonlinear_learner("model_y", RidgeClassifier())
        squares = make_pipeline(PolynomialFeatures(2), Ridge())
        with pytest.raises(ValueError, match="step PolynomialFeatures before it is not a scaler"):
            refuse_nonlinear_learner("model_y", squares)
        with pytest.raises(ValueError, match="step PolynomialFeatures before it is not a scaler"):
            PanelDML(nuisance="basis_within", model_y=squares, model_t="ridge")
        for scaler in (StandardScaler(), MinMaxScaler(), MaxAbsScaler(), RobustScaler()):
            refuse_nonlinear_learner("model_t", make_pipeline(scaler, Ridge()))


# ------------------------------------------------------------- correlated random effects


@pytest.mark.tier1
class TestCorrelatedRandomEffects:
    def test_the_learners_see_the_controls_and_their_unit_means(self):
        unit = np.array([0, 0, 0, 1, 1])
        x = np.array([[1.0, 10], [2, 20], [6, 30], [5, 50], [7, 70]])
        features = cre_features(x, unit)
        assert_allclose(features[:, :2], x)
        assert_allclose(features[:, 2:], [[3, 20], [3, 20], [3, 20], [6, 60], [6, 60]])

    def test_with_two_way_effects_the_period_means_come_from_the_training_rows(self):
        """A held-out control must not enter a fit, through a period mean or otherwise."""
        unit = np.repeat(np.arange(4), 3)
        date = np.tile(np.arange(3), 4)
        rng = np.random.default_rng(14)
        x = rng.normal(size=(12, 1))
        y, t = rng.normal(size=(2, 12))
        train, test = np.arange(9), np.arange(9, 12)

        class _Record(_Known):
            seen: list = []

            def fit(self, X, y):
                type(self).seen.append(X.copy())
                return super().fit(X, y)

        def training_inputs(controls):
            _Record.seen = []
            cre_fold(y, t, controls, unit, date, train, test, "twoway", _Record(), _Record())
            return _Record.seen[0]

        seen = training_inputs(x)
        # The control, its unit mean, and the period means of the control and the treatment.
        assert seen.shape == (9, 4)
        for column, values in ((2, x[:, 0]), (3, t)):
            period_means = np.array([values[train][date[train] == d].mean() for d in range(3)])
            assert_allclose(seen[:, column], period_means[date[train]])
        moved = x.copy()
        moved[test] += 100.0
        assert_allclose(training_inputs(moved), seen)

    def test_a_held_out_date_without_a_training_row_is_refused_with_two_way_effects(self):
        unit = np.array([0, 0, 1, 1, 2, 2])
        date = np.array([0, 1, 0, 1, 1, 2])  # date 2 occurs in unit 2 alone
        values = np.arange(6.0)
        train, test = np.arange(4), np.arange(4, 6)
        ols = LinearRegression()
        with pytest.raises(ValueError, match="held-out date has no training observations"):
            cre_fold(values, values, values[:, None], unit, date, train, test, "twoway", ols, ols)
        targets, _ = cre_fold(
            values, values, values[:, None], unit, date, train, test, "individual", ols, ols
        )
        assert targets.shape == (2, 2)

    def test_the_residual_is_the_within_unit_part_of_the_prediction_error(self):
        rng, unit, date = _unbalanced_panel(9)
        x = rng.normal(size=(unit.size, 2))
        y, t = rng.normal(size=(2, unit.size))
        test = np.flatnonzero(unit >= 9)
        train = np.flatnonzero(unit < 9)
        targets, fitted = cre_fold(
            y, t, x, unit, date, train, test, "individual", _Known(), _Known()
        )
        prediction = 3.0 * x[test, 0] + x[test, 1]
        for column, values in enumerate((y, t)):
            for u in np.unique(unit[test]):
                rows = unit[test] == u
                error = values[test][rows] - prediction[rows]
                assert_allclose((targets - fitted)[rows, column], error - error.mean(), atol=1e-12)
                assert_allclose(targets[rows, column].mean(), 0.0, atol=1e-12)

    def test_demeaning_the_outcome_residual_changes_neither_the_estimate_nor_its_error(self):
        """The treatment residual sums to zero within a unit, so unit constants drop out."""
        y, t, x, unit, date = _protocol_panel(11, 40, "quadratic")
        cross = cross_fit_panel(
            y,
            t,
            x,
            unit,
            date,
            nuisance="cre",
            fixed_effects="individual",
            model_y=LinearRegression(),
            model_t=LinearRegression(),
            n_folds=4,
            random_state=3,
        )
        yr, tr = (cross.targets - cross.fitted).T
        assert_allclose(np.bincount(unit, weights=tr), 0.0, atol=1e-10)
        # The outcome residual with any constant added back to each unit: what a fit on
        # levels without the demeaning step would leave.
        on_levels = yr + 5.0 * np.random.default_rng(0).normal(size=40)[unit]
        theta = tr @ yr / (tr @ tr)
        assert_allclose(tr @ on_levels / (tr @ tr), theta, rtol=1e-10)

        def standard_error(residual):
            return _unit_cluster_se(tr * (residual - theta * tr) / np.mean(tr**2), unit)

        assert_allclose(standard_error(on_levels), standard_error(yr), rtol=1e-10)


# ------------------------------------------------------------------------ first difference


@pytest.mark.tier1
class TestFirstDifference:
    def test_only_consecutive_periods_of_one_unit_are_differenced(self):
        # unit 0: dates 0, 1, 3 (a gap); unit 1: dates 1, 2; unit 2: dates 3, 5 (a gap).
        # Unit 1 ends at date 2 and unit 2 starts at date 3: consecutive dates, two units.
        unit = np.array([0, 0, 0, 1, 1, 2, 2])
        date = np.array([0, 1, 3, 1, 2, 3, 5])
        y = np.array([1.0, 4, 9, 20, 26, 7, 8])
        t = np.array([0.5, 1.5, 9.0, 2.0, 2.5, 1.0, 4.0])
        x = np.arange(14.0).reshape(7, 2)
        later, dy, dt, features = first_difference_design(y, t, x, unit, date, "individual")
        assert later.tolist() == [1, 4]
        assert_allclose(dy, [3.0, 6.0])
        assert_allclose(dt, [1.0, 0.5])
        assert_allclose(features, [[2, 3, 0, 1], [8, 9, 6, 7]])

    def test_a_fit_scores_the_later_row_of_each_pair_and_no_pair_across_units(self):
        """Staggered entry: every unit starts where the unit before it ends."""
        rng = np.random.default_rng(13)
        unit = np.repeat(np.arange(12), 3)
        date = (unit + np.tile(np.arange(3), 12)) + np.repeat(2 * np.arange(12), 3)
        assert (date[3::3] == date[2:-1:3] + 1).all()  # first date of a unit = last date + 1
        x = rng.normal(size=(36, 1))
        t = x[:, 0] + rng.normal(size=36)
        y = 2 * t + rng.normal(size=36)
        fit = PanelDML(
            nuisance="first_difference", model_y="ridge", model_t="ridge", n_folds=3, random_state=0
        ).fit(y, t, x, unit, date)
        first_rows = np.arange(0, 36, 3)
        assert fit.n_periods == 24 and fit.dropped_initial_rows == 12
        assert not set(fit.scored_row_indices) & set(first_rows)

    def test_two_way_effects_add_a_dummy_for_the_date_of_the_later_row(self):
        unit = np.repeat(np.arange(3), 4)
        date = np.tile(np.arange(4), 3)
        values = np.arange(12.0)
        later, _, _, features = first_difference_design(
            values, values, values[:, None], unit, date, "twoway"
        )
        assert later.tolist() == [1, 2, 3, 5, 6, 7, 9, 10, 11]
        assert features.shape == (9, 2 + 3)
        assert_allclose(features[:, 2:], np.tile(np.eye(3), (3, 1)))

    def test_a_held_out_date_without_a_training_pair_is_refused_with_two_way_effects(self):
        features = np.zeros((4, 2))
        dy = np.array([0.0, 0.0, 10.0, 10.0])
        dt = np.array([0.0, 2.0, 10.0, 12.0])
        period = np.array([1, 1, 2, 2])  # the date of each pair's later row
        ols = LinearRegression()
        train, test = np.array([0, 1]), np.array([2, 3])
        with pytest.raises(ValueError, match="held-out date has no training observations"):
            first_difference_fold(dy, dt, features, train, test, ols, ols, period=period)
        # Without period effects the same pairs are scored.
        assert first_difference_fold(dy, dt, features, train, test, ols, ols)[0].shape == (2, 2)
        # Through the estimator: each fold trains on the other ending date only.
        unit = np.repeat(np.arange(4), 2)
        date = np.array([0, 1, 0, 1, 1, 2, 1, 2])
        t = np.array([0, 0, 0, 2, 0, 10, 0, 12.0])
        y = np.array([0, 0, 0, 0, 0, 10, 0, 10.0])
        model = PanelDML(
            nuisance="first_difference", fixed_effects="twoway", model_y=ols, model_t=ols,
            n_folds=2, random_state=0,
        )  # fmt: skip
        with pytest.raises(ValueError, match="held-out date has no training observations"):
            model.fit(y, t, np.zeros((8, 1)), unit, date)

    def test_the_learners_are_fitted_on_the_training_pairs(self):
        rng = np.random.default_rng(12)
        features = rng.normal(size=(40, 4))
        dy = features @ np.array([1.0, -1.0, 0.5, 2.0])
        dt = features @ np.array([0.0, 3.0, 1.0, -1.0])
        train, test = np.arange(30), np.arange(30, 40)
        ols = LinearRegression()
        targets, fitted = first_difference_fold(dy, dt, features, train, test, ols, ols)
        assert_allclose(targets, np.column_stack((dy, dt))[test])
        assert_allclose(fitted, targets, atol=1e-10)


# --------------------------------------------------------- the whole fit, written out here


def _unit_cluster_se(psi, unit):
    sums = np.bincount(unit, weights=psi)
    sums = sums[np.bincount(unit) > 0]
    g = len(sums)
    return float(np.sqrt(g / (g - 1) * sums @ sums / len(psi) ** 2))


def _by_hand(nuisance, y, t, x, unit, date, n_folds, random_state):
    """theta, residuals and scored rows of a fit with OLS learners, for sorted balanced rows."""
    units = np.unique(unit)
    if nuisance == "first_difference":
        later = np.flatnonzero((unit[1:] == unit[:-1]) & (date[1:] == date[:-1] + 1)) + 1
        rows, row_unit = later, unit[later]
        targets = np.column_stack((y[later] - y[later - 1], t[later] - t[later - 1]))
        inputs = np.column_stack((x[later], x[later - 1]))
    else:
        rows, row_unit = np.arange(len(y)), unit
        targets = np.column_stack((y, t))
        unit_mean = np.array([x[unit == u].mean(axis=0) for u in units])[unit]
        inputs = np.column_stack((x, unit_mean))
    residual = np.full_like(targets, np.nan)
    for train_units, test_units in KFold(n_folds, shuffle=True, random_state=random_state).split(
        units
    ):
        train = np.isin(row_unit, units[train_units])
        test = np.isin(row_unit, units[test_units])
        design = np.column_stack((np.ones(train.sum()), inputs[train]))
        beta = np.linalg.lstsq(design, targets[train], rcond=None)[0]
        residual[test] = targets[test] - np.column_stack((np.ones(test.sum()), inputs[test])) @ beta
    if nuisance == "cre":
        for u in units:
            residual[row_unit == u] -= residual[row_unit == u].mean(axis=0)
    yr, tr = residual.T
    theta = float(tr @ yr / (tr @ tr))
    psi = tr * (yr - theta * tr) / np.mean(tr**2)
    return theta, _unit_cluster_se(psi, row_unit), yr, tr, rows


def _by_hand_targets(nuisance, y, t, unit, date):
    """What each nuisance treatment predicts, on the scored rows: differences or demeaned levels."""
    if nuisance == "first_difference":
        later = np.flatnonzero((unit[1:] == unit[:-1]) & (date[1:] == date[:-1] + 1)) + 1
        return np.column_stack((y[later] - y[later - 1], t[later] - t[later - 1]))
    levels = np.column_stack((y, t))
    return levels - group_means(levels, unit)[unit]


@pytest.mark.tier2
class TestTheWholeFit:
    @pytest.mark.parametrize("nuisance", ["cre", "first_difference"])
    def test_linear_learners_against_a_computation_written_out(self, nuisance):
        y, t, x, unit, date = _protocol_panel(21, 30, "linear")
        ols = LinearRegression()
        fit = PanelDML(nuisance=nuisance, model_y=ols, model_t=ols, n_folds=3, random_state=5).fit(
            y, t, x, unit, date
        )
        theta, se, yr, tr, rows = _by_hand(nuisance, y, t, x, unit, date, 3, 5)
        assert_allclose(fit.theta, theta, rtol=1e-10)
        assert_allclose(fit.se, se, rtol=1e-10)
        assert_allclose(fit.Y_residual, yr, atol=1e-10)
        assert_allclose(fit.T_residual, tr, atol=1e-10)
        np.testing.assert_array_equal(fit.scored_row_indices, rows)
        critical = 1.959963984540054
        assert_allclose(
            [fit.ci_lower, fit.ci_upper], [theta - critical * se, theta + critical * se]
        )
        assert_allclose(fit.t_stat, theta / se, rtol=1e-10)
        assert type(fit.ci_lower) is float and type(fit.ci_upper) is float
        assert fit.n_samples == len(y)
        # The R-squared of each nuisance is that of its own targets and residuals.
        targets = {"outcome": fit.Y_residual, "treatment": fit.T_residual}
        raw = _by_hand_targets(nuisance, y, t, unit, date)
        for name, column in (("outcome", 0), ("treatment", 1)):
            centred = raw[:, column] - raw[:, column].mean()
            expected = 1 - np.sum(targets[name] ** 2) / np.sum(centred**2)
            assert_allclose(getattr(fit, f"{name}_r2_cv"), expected, rtol=1e-9)
        assert abs(fit.outcome_r2_cv - fit.treatment_r2_cv) > 0.01

    @pytest.mark.parametrize(
        ("nuisance", "fixed_effects", "inference"),
        [
            ("basis_within", "individual", "unit_cluster"),
            ("basis_within", "twoway", "two_way_cluster"),
            ("cre", "individual", "unit_cluster"),
            ("first_difference", "individual", "unit_cluster"),
        ],
    )
    def test_the_result_does_not_depend_on_the_order_of_the_rows(
        self, nuisance, fixed_effects, inference
    ):
        """Rows in any order give the same fit, row for row.

        ``test_temporal_plr_dml.py`` pins this with one-way effects on a small unbalanced panel;
        this test adds two-way effects with two-way clustering, on the study's quadratic panel.
        """
        y, t, x, unit, date = _protocol_panel(8, 30, "quadratic")
        fits = []
        for order in (
            np.arange(len(y)),
            np.random.default_rng(1).permutation(len(y)),
            np.arange(len(y))[::-1],
        ):
            model = PanelDML(
                nuisance=nuisance,
                fixed_effects=fixed_effects,
                inference=inference,
                model_y=RidgeCV(),
                model_t=RidgeCV(),
                n_folds=3,
                random_state=4,
            )
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", PanelNuisanceNotValidatedWarning)
                fit = model.fit(y[order], t[order], x[order], unit[order], date[order])
            fits.append((fit, order))
        (first, identity), *others = fits
        for fit, order in others:
            assert_allclose([fit.theta, fit.se], [first.theta, first.se], rtol=1e-12)
            # The same rows are scored, in the same order, with the same scores.
            np.testing.assert_array_equal(
                order[fit.scored_row_indices], identity[first.scored_row_indices]
            )
            assert_allclose(fit.influence_scores, first.influence_scores, rtol=1e-12)
            assert_allclose(fit.Y_residual, first.Y_residual, rtol=1e-12, atol=1e-12)
            assert_allclose(fit.T_residual, first.T_residual, rtol=1e-12, atol=1e-12)
            np.testing.assert_array_equal(fit.fold_ids, first.fold_ids)

    @pytest.mark.parametrize("nuisance", ["cre", "first_difference"])
    def test_the_residuals_belong_to_the_rows_the_indices_name(self, nuisance):
        """With learners that predict zero, each residual is known from its own input row.

        Under ``cre`` the residual of a scored row is its value less its unit's mean; under
        ``first_difference`` it is its value less the unit's value one date earlier. The rows
        are given out of order, on an unbalanced panel, so a residual returned in another
        order, or an index into the sorted rows, fails. The folds hold whole units.
        """
        rng = np.random.default_rng(3)
        sizes = rng.integers(3, 7, 9)
        unit = np.repeat(np.arange(9), sizes)
        date = np.concatenate([np.arange(size) for size in sizes])
        x = rng.normal(size=(len(unit), 2))
        t = x[:, 0] + rng.normal(size=len(unit))
        y = 2 * t + rng.normal(size=len(unit))
        order = rng.permutation(len(unit))
        y, t, x, unit, date = (v[order] for v in (y, t, x, unit, date))
        zero = DummyRegressor(strategy="constant", constant=0.0)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", PanelNuisanceNotValidatedWarning)
            fit = PanelDML(
                nuisance=nuisance, model_y=zero, model_t=zero, n_folds=3, random_state=0
            ).fit(y, t, x, unit, date)
        rows = fit.scored_row_indices
        if nuisance == "cre":
            means = {u: (y[unit == u].mean(), t[unit == u].mean()) for u in np.unique(unit)}
            expected_y = y[rows] - [means[u][0] for u in unit[rows]]
            expected_t = t[rows] - [means[u][1] for u in unit[rows]]
            assert len(rows) == len(y)
        else:
            position = {(u, d): i for i, (u, d) in enumerate(zip(unit, date, strict=True))}
            before = np.array([position[(unit[i], date[i] - 1)] for i in rows])
            expected_y, expected_t = y[rows] - y[before], t[rows] - t[before]
            assert len(rows) == len(y) - 9
        assert_allclose(fit.Y_residual, expected_y, rtol=1e-12, atol=1e-12)
        assert_allclose(fit.T_residual, expected_t, rtol=1e-12, atol=1e-12)
        folds = {}
        for fold, row in zip(fit.fold_ids, rows, strict=True):
            folds.setdefault(unit[row], set()).add(int(fold))
        assert all(len(f) == 1 for f in folds.values())
        assert {f for (f,) in folds.values()} == {0, 1, 2}

    def test_the_p_value_is_two_sided_and_the_summary_counts_the_rows(self):
        """No effect in the data, so the p-value is not zero and its two sides can be told."""
        rng = np.random.default_rng(24)
        unit = np.repeat(np.arange(30), 4)
        date = np.tile(np.arange(4), 30)
        x = rng.normal(size=(120, 1))
        t = x[:, 0] + rng.normal(size=120)
        y = x[:, 0] + rng.normal(size=120)
        keep = np.r_[np.arange(119), 119][np.arange(120) != 5]  # unit 1 loses a middle row
        y, t, x, unit, date = (v[keep] for v in (y, t, x, unit, date))
        fit = PanelDML(
            nuisance="first_difference", model_y="ridge", model_t="ridge", n_folds=3, random_state=0
        ).fit(y, t, x, unit, date)
        z = fit.theta / fit.se
        assert_allclose(fit.p_value, 2 * scipy_stats.norm.sf(abs(z)), rtol=1e-12)
        assert 0.01 < fit.p_value < 1.0
        # 119 rows; 30 first rows and the row after the gap have no difference.
        assert (fit.n_samples, fit.n_periods, fit.dropped_initial_rows) == (119, 88, 31)
        text = fit.summary()
        assert "Panel DML (first_difference, whole_unit folds, unit_cluster)" in text
        assert "Scored 88/119 observations from 30 units and 3 dates" in text
        assert "0 of units with one row, 31 without a preceding period" in text
        assert repr(fit).startswith("PanelDMLResult(first_difference, θ=")
        assert "scored 88/119 rows of 30 units" in repr(fit) and len(repr(fit)) < 200

    def test_basis_within_with_ols_is_a_regression_on_the_dictionary_and_unit_dummies(self):
        """Frisch-Waugh-Lovell: a fit on within-transformed columns is a fit with dummies."""
        y, t, x, unit, date = _protocol_panel(22, 24, "quadratic")
        train = np.flatnonzero(unit % 4 != 0)
        test = np.flatnonzero(unit % 4 == 0)
        ols = LinearRegression()
        targets, fitted = basis_within_fold(
            y, t, x, unit, date, train, test, "individual", ols, ols
        )
        z = (x - x[train].mean(axis=0)) / x[train].std(axis=0)
        dictionary = np.column_stack([z, z**2, z**3])
        train_units = np.unique(unit[train])
        dummies = (unit[train][:, None] == train_units[None, :]).astype(float)
        beta = np.linalg.lstsq(
            np.column_stack((dictionary[train], dummies)),
            np.column_stack((y, t))[train],
            rcond=None,
        )[0][:3]
        held = dictionary[test] - group_means(dictionary[test], unit[test])[unit[test]]
        assert_allclose(fitted, held @ beta, atol=1e-9)
        demeaned = np.column_stack((y, t))[test]
        demeaned = demeaned - group_means(demeaned, unit[test])[unit[test]]
        assert_allclose(targets, demeaned, atol=1e-12)

    @pytest.mark.parametrize(
        ("nuisance", "fixed_effects", "inference"),
        [
            ("basis_within", "individual", "unit_cluster"),
            ("cre", "individual", "unit_cluster"),
            ("first_difference", "individual", "unit_cluster"),
            ("cre", "twoway", "two_way_cluster"),
        ],
    )
    def test_the_standard_error_is_statsmodels_cluster_robust_one(
        self, nuisance, fixed_effects, inference
    ):
        y, t, x, unit, date = _protocol_panel(23, 40, "quadratic")
        fit = PanelDML(
            nuisance=nuisance,
            fixed_effects=fixed_effects,
            inference=inference,
            model_y="ridge",
            model_t="ridge",
            n_folds=4,
            random_state=1,
        ).fit(y, t, x, unit, date)
        rows = fit.scored_row_indices
        groups = (
            unit[rows] if inference == "unit_cluster" else np.column_stack((unit[rows], date[rows]))
        )
        final = sm.OLS(fit.Y_residual, fit.T_residual[:, None]).fit(
            cov_type="cluster", cov_kwds={"groups": groups}
        )
        assert_allclose(fit.theta, final.params[0], rtol=1e-10)
        assert_allclose(fit.se, np.sqrt(final.cov_params()[0, 0]), rtol=1e-10)

    def test_unit_folds_hold_out_every_unit_once_and_never_split_one(self):
        unit = np.repeat(np.arange(11), 3)
        seen = []
        for train, test in unit_folds(unit, 4, random_state=0):
            assert not set(unit[train]) & set(unit[test])
            assert sorted(np.r_[train, test]) == list(range(33))
            seen.extend(np.unique(unit[test]).tolist())
        assert sorted(seen) == list(range(11))


@pytest.mark.tier2
class TestRefusalsOfTheCrossFit:
    def test_options_are_checked_where_the_cross_fit_is_called_directly(self):
        y, t, x, unit, date = _protocol_panel(41, 12, "linear")
        ols = LinearRegression()
        options = {"model_y": ols, "model_t": ols, "n_folds": 3, "random_state": 0}

        def cross(nuisance, fixed_effects):
            return cross_fit_panel(
                y, t, x, unit, date, nuisance=nuisance, fixed_effects=fixed_effects, **options
            )

        with pytest.raises(ValueError, match="Unknown nuisance treatment 'hybrid'"):
            cross("hybrid", "individual")
        with pytest.raises(ValueError, match="Unknown fixed effects 'unit'"):
            cross("cre", "unit")
        for nuisance in ("cre", "first_difference"):
            with pytest.raises(ValueError, match="with fixed_effects='time' use"):
                cross(nuisance, "time")
        assert cross("basis_within", "time").targets.shape == (72, 2)

    @pytest.mark.parametrize("nuisance", ["basis_within", "cre", "first_difference"])
    def test_a_treatment_that_the_learners_explain_exactly_is_refused(self, nuisance):
        """Not absorbed by the unit effects, but a linear function of the controls."""
        y, _, x, unit, date = _protocol_panel(42, 20, "linear")
        t = 3.0 * x[:, 0] + np.random.default_rng(1).normal(size=20)[unit]
        ols = LinearRegression()
        model = PanelDML(nuisance=nuisance, model_y=ols, model_t=ols, n_folds=4, random_state=0)
        with pytest.raises(ValueError, match="No residual treatment variation on scored rows"):
            model.fit(y, t, x, unit, date)

    def test_first_differences_are_judged_against_the_differences_not_the_later_levels(self):
        """The later level of every unit is zero here, and the differences are not.

        Judged against those levels the bound was zero: residuals of order 1e-15 passed, and
        the fit returned a slope of 3.5e14.
        """
        unit = np.repeat(np.arange(4), 2)
        date = np.tile(np.arange(2), 4)
        x = np.array([[i + 1.0, 0.0] for i in range(4)]).ravel()
        y = np.array([[0.0, i**2] for i in range(4)], dtype=float).ravel()
        ols = LinearRegression()
        model = PanelDML(
            nuisance="first_difference", model_y=ols, model_t=ols, n_folds=2, random_state=0
        )
        with pytest.raises(ValueError, match="No residual treatment variation on scored rows"):
            model.fit(y, x.copy(), x[:, None], unit, date)

    def test_a_unit_with_one_row_does_not_set_the_scale_of_the_differences(self):
        """Its treatment enters no difference, whatever its size."""
        unit = np.repeat(np.arange(4), 2)
        date = np.tile(np.arange(2), 4)
        t = np.tile([-1.0, 1.0], 4)
        y = np.repeat(np.arange(4) + 1.0, 2) * t
        zero = _Known()  # with zero controls it predicts zero
        model = PanelDML(
            nuisance="first_difference", model_y=zero, model_t=zero, n_folds=2, random_state=0
        )
        base = model.fit(y, t, np.zeros((8, 2)), unit, date)
        assert_allclose(base.theta, 2.5)  # sum(dY * dT) / sum(dT**2) = 40 / 16
        more = model.fit(
            np.r_[y, 0.0], np.r_[t, 1e10], np.zeros((9, 2)), np.r_[unit, 4], np.r_[date, 0]
        )
        assert_allclose([more.theta, more.se], [base.theta, base.se], rtol=1e-12)
        assert (more.singleton_rows, more.n_units, more.n_periods) == (1, 4, 4)

    def test_residuals_below_the_rounding_of_the_levels_are_refused(self):
        """The level term of the bound, which a difference does not carry in its own size.

        The differences vary (3 times the differenced control), so the treatment is not
        absorbed; the learners explain them to about 1e-13, and beside a level of 1,000 that
        is rounding.
        """
        y, _, x, unit, date = _protocol_panel(43, 20, "linear")
        ols = LinearRegression()
        model = PanelDML(
            nuisance="first_difference", model_y=ols, model_t=ols, n_folds=4, random_state=0
        )
        with pytest.raises(ValueError, match="the rounding of the treatment's level"):
            model.fit(y, 1000.0 + 3.0 * x[:, 0], x, unit, date)
        noisy = 1000.0 + 3.0 * x[:, 0] + np.random.default_rng(2).normal(size=len(y))
        assert np.isfinite(model.fit(y, noisy, x, unit, date).theta)


def _period_effect_panel(seed, unit_effect=True, n_units=60, n_dates=6, scale=3.0):
    """Slope 2, with a period effect in the treatment and the outcome that is not in X."""
    rng = np.random.default_rng(seed)
    unit = np.repeat(np.arange(n_units), n_dates)
    date = np.tile(np.arange(n_dates), n_units)
    alpha = rng.normal(size=n_units)[unit] if unit_effect else 0.0
    period = scale * rng.normal(size=n_dates)[date]
    x = rng.normal(size=(unit.size, 1))
    t = alpha + period + 0.5 * x[:, 0] + rng.normal(size=unit.size)
    y = 2.0 * t + alpha + 2.0 * period + x[:, 0] + rng.normal(size=unit.size)
    return y, t, x, unit, date


@pytest.mark.tier2
class TestPeriodEffectsInTheData:
    """The effects the option names are in the data, so that leaving them in shows."""

    @pytest.mark.parametrize("nuisance", ["basis_within", "cre", "first_difference"])
    def test_two_way_effects_are_removed_and_unit_effects_alone_are_not_enough(self, nuisance):
        y, t, x, unit, date = _period_effect_panel(51)
        ols = LinearRegression()

        def fit(effects):
            model = PanelDML(
                nuisance=nuisance, fixed_effects=effects, model_y=ols, model_t=ols,
                n_folds=4, random_state=0,
            )  # fmt: skip
            return model.fit(y, t, x, unit, date).theta

        assert abs(fit("twoway") - 2.0) < 0.15
        assert abs(fit("individual") - 2.0) > 0.5

    def test_period_effects_alone_are_removed_by_the_time_transform(self):
        y, t, x, unit, date = _period_effect_panel(52, unit_effect=False)

        def fit(effects):
            model = PanelDML(
                nuisance="basis_within", fixed_effects=effects, model_y="ridge",
                model_t="ridge", n_folds=4, random_state=0,
            )  # fmt: skip
            return model.fit(y, t, x, unit, date)

        assert abs(fit("time").theta - 2.0) < 0.15
        assert abs(fit("individual").theta - 2.0) > 0.5

    def test_without_unit_effects_a_unit_with_one_row_is_scored(self):
        y, t, x, unit, date = _period_effect_panel(53, unit_effect=False, n_units=20)
        keep = (unit > 1) | (date == 2)  # units 0 and 1 keep one row each
        y, t, x, unit, date = (v[keep] for v in (y, t, x, unit, date))
        options = {"model_y": "ridge", "model_t": "ridge", "n_folds": 4, "random_state": 0}
        timed = PanelDML(nuisance="basis_within", fixed_effects="time", **options).fit(
            y, t, x, unit, date
        )
        assert (timed.n_periods, timed.n_units, timed.singleton_rows) == (len(y), 20, 0)
        within = PanelDML(nuisance="basis_within", **options).fit(y, t, x, unit, date)
        assert (within.n_periods, within.n_units, within.singleton_rows) == (len(y) - 2, 18, 2)


@pytest.mark.tier2
class TestLearners:
    def test_a_classifier_is_read_through_its_probabilities(self):
        """Its predict returns labels: read that way, a slope of 2 came back as 1.25."""
        rng = np.random.default_rng(54)
        unit = np.repeat(np.arange(100), 6)
        date = np.tile(np.arange(6), 100)
        x = rng.normal(size=(600, 1))
        t = (x[:, 0] + rng.normal(size=600) > 0).astype(float)
        y = 2.0 * t + x[:, 0] + rng.normal(size=600)
        fit = PanelDML(
            nuisance="cre", model_y=LinearRegression(), model_t=LogisticRegression(),
            n_folds=4, random_state=0,
        ).fit(y, t, x, unit, date)  # fmt: skip
        assert abs(fit.theta - 2.0) < 0.25
        # Labels would predict 0 or 1 and leave a residual that is worse than the mean's.
        assert fit.treatment_r2_cv > 0.1

    def test_the_seed_reaches_a_learner_given_by_name(self):
        """The resolver that PanelDML shares with the other estimators (test_learners.py)."""
        from dml_ts.dml._learners import resolve_learner

        assert resolve_learner("model_y", "random_forest", 7).random_state == 7
        assert resolve_learner("model_t", "gradient_boosting", 8).random_state == 8
        own = RandomForestRegressor(random_state=3)
        resolved = resolve_learner("model_y", own, 7)
        assert resolved is not own and resolved.random_state == 3

    @pytest.mark.parametrize("nuisance", ["basis_within", "cre", "first_difference"])
    def test_a_variation_below_the_rounding_of_a_large_level_is_refused_and_says_so(self, nuisance):
        """The rule of the other estimators: below 1.5e-8 of the level there is no variation."""
        y, t, x, unit, date = _protocol_panel(55, 20, "linear")
        model = PanelDML(
            nuisance=nuisance, model_y="ridge", model_t="ridge", n_folds=4, random_state=0
        )
        with pytest.raises(ValueError, match="varies by less than 1.5e-08 of its level") as info:
            model.fit(y, 1e9 + t, x, unit, date)
        assert "subtract the level first" in str(info.value)
        assert np.isfinite(model.fit(y, 1e3 + t, x, unit, date).theta)

    @pytest.mark.parametrize(("name", "column"), [("Y", 0), ("T", 1), ("X", 2)])
    @pytest.mark.parametrize("bad", [np.nan, np.inf])
    def test_a_value_that_is_not_finite_is_refused_with_the_name_of_its_input(
        self, bad, name, column
    ):
        y, t, x, unit, date = _protocol_panel(56, 12, "linear")
        inputs = [y.copy(), t.copy(), x.copy()]
        inputs[column][7] = bad
        model = PanelDML(nuisance="cre", model_y="ridge", model_t="ridge", n_folds=3)
        with pytest.raises(ValueError, match=f"must be finite: {name} holds a NaN or an infinity"):
            model.fit(*inputs, unit, date)

    def test_a_held_out_date_names_the_fold_assignment(self):
        unit = np.array([0, 0, 1, 1, 2, 2, 3, 3])
        date = np.array([0, 1, 0, 1, 0, 1, 1, 2])  # date 2 occurs in unit 3 alone
        rng = np.random.default_rng(57)
        y, t = rng.normal(size=(2, 8))
        model = PanelDML(
            nuisance="basis_within", fixed_effects="twoway", model_y="ridge", model_t="ridge",
            n_folds=2, random_state=0,
        )  # fmt: skip
        with pytest.raises(ValueError, match="1 of the held-out dates .* random_state and n_folds"):
            model.fit(y, t, rng.normal(size=(8, 1)), unit, date)


# --------------------------------------------------------------- inputs and identifiers


@pytest.mark.tier2
class TestInputs:
    def _fit(self, y, t, x, unit, date, **options):
        options = {"nuisance": "cre", "model_y": "ridge", "model_t": "ridge", **options}
        return PanelDML(n_folds=3, random_state=0, **options).fit(y, t, x, unit, date)

    def test_identifiers_are_compared_as_given_and_never_cast(self):
        y, t, x, unit, date = _protocol_panel(31, 30, "linear")
        base = self._fit(y, t, x, unit, date)
        fractions = 1.0 + unit / 100.0  # 1.00, 1.01, ..., 1.29: one unit when cast to int
        assert self._fit(y, t, x, fractions, date).n_units == 30
        names = np.array([f"u{u:02d}" for u in unit], dtype=object)
        days = pd.Timestamp("2020-01-06") + pd.to_timedelta(7 * date, unit="D")
        labelled = self._fit(y, t, x, names, days)
        assert isinstance(labelled, PanelDMLResult)
        assert_allclose([labelled.theta, labelled.se], [base.theta, base.se], rtol=1e-12)
        mixed = [1 if u == 0 else "1" if u == 1 else int(u) for u in unit]
        assert self._fit(y, t, x, mixed, date).n_units == 30

    def test_pandas_inputs_with_different_indexes_are_refused_identifiers_included(self):
        y, t, x, unit, date = _protocol_panel(32, 12, "linear")
        index = pd.RangeIndex(len(y))
        frame = pd.DataFrame(
            {"y": y, "t": t, "x": x[:, 0], "unit": unit, "date": date}, index=index
        )
        whole = self._fit(frame["y"], frame["t"], frame[["x"]], frame["unit"], frame["date"])
        assert_allclose(whole.theta, self._fit(y, t, x, unit, date).theta, rtol=1e-12)
        shuffled = frame.sample(frac=1.0, random_state=0)
        with pytest.raises(ValueError, match="Y and individual_id carry different pandas indexes"):
            self._fit(frame["y"], t, x, shuffled["unit"], date)
        with pytest.raises(ValueError, match="Y and time_id carry different pandas indexes"):
            self._fit(frame["y"], t, x, unit, shuffled["date"])
        with pytest.raises(ValueError, match="Y and T carry different pandas indexes"):
            self._fit(frame["y"], shuffled["t"], x, unit, date)

    def test_inputs_that_the_boundary_refuses(self):
        y, t, x, unit, date = _protocol_panel(33, 12, "linear")
        with pytest.raises(ValueError, match="Y must be one-dimensional"):
            self._fit(y[:, None], t, x, unit, date)
        with pytest.raises(ValueError, match="T has dtype timedelta64"):
            self._fit(y, (1000 * t).astype("timedelta64[ms]"), x, unit, date)
        with pytest.raises(ValueError, match="X holds text"):
            self._fit(y, t, x.astype(str).astype(object), unit, date)
        masked = np.ma.masked_array(y, mask=np.arange(len(y)) == 3)
        with pytest.raises(ValueError, match="Y is a masked array with masked entries"):
            self._fit(masked, t, x, unit, date)
        with pytest.raises(ValueError, match="individual_id must contain one identifier"):
            self._fit(y, t, x, unit[:-1], date)
        with pytest.raises(ValueError, match="T length"):
            self._fit(y, t[:-1], x, unit, date)

    def test_lists_and_a_one_dimensional_control_are_read_by_value(self):
        y, t, x, unit, date = _protocol_panel(34, 12, "linear")
        base = self._fit(y, t, x, unit, date)
        listed = self._fit(y.tolist(), t.tolist(), x[:, 0].tolist(), unit.tolist(), date.tolist())
        assert_allclose([listed.theta, listed.se], [base.theta, base.se], rtol=1e-12)


# --------------------------------------------------------------------------- recovery


@pytest.mark.tier2
class TestRecoveryOnTheProtocolGenerator:
    """A few replications of the frozen protocol's cells: a smoke test, not the study.

    The study (1,000 replications a cell, with its pass rule) decides which treatment and
    learner are released. These bounds are several times wider than the sampling error of
    the mean over the replications; the procedure that demeaned the controls first is off by
    about +1 on the quadratic cell.
    """

    @staticmethod
    def _dictionary(final):
        return make_pipeline(StandardScaler(), PolynomialFeatures(3, include_bias=False), final)

    def _mean_estimate(self, cell, nuisance, model, replications=12, n_units=80):
        estimates = []
        for r in range(replications):
            y, t, x, unit, date = _protocol_panel(1000 + r, n_units, cell)
            fit = PanelDML(
                nuisance=nuisance, model_y=model, model_t=model, n_folds=4, random_state=r
            ).fit(y, t, x, unit, date)
            estimates.append(fit.theta)
        return float(np.mean(estimates))

    @pytest.mark.parametrize("nuisance", ["basis_within", "cre", "first_difference"])
    def test_linear_cell(self, nuisance):
        ridge = RidgeCV(alphas=np.logspace(-3, 3, 13))
        model = ridge if nuisance == "basis_within" else self._dictionary(ridge)
        assert abs(self._mean_estimate("linear", nuisance, model) - 2.0) < 0.1

    def test_quadratic_cell_with_the_dictionary_first(self):
        ridge = RidgeCV(alphas=np.logspace(-3, 3, 13))
        assert abs(self._mean_estimate("quadratic", "basis_within", ridge) - 2.0) < 0.1


@pytest.mark.tier1
class TestTheSupportedScope:
    """The owner's decision of 2026-11-29 after the study: ``basis_within`` is supported.

    ``cre`` and ``first_difference`` stay selectable and every fit with them warns; the
    package's forest and boosting, which failed every gating cell of the study under them,
    are refused by name.
    """

    @staticmethod
    def _panel(seed=5, units=30, periods=5):
        rng = np.random.default_rng(seed)
        unit, date = np.indices((units, periods)).reshape(2, -1)
        x = rng.normal(size=(len(unit), 1))
        t = x[:, 0] + rng.normal(size=len(unit))
        y = 2 * t + x[:, 0] ** 2 + rng.normal(size=len(unit))
        return y, t, x, unit, date

    @pytest.mark.parametrize("nuisance", ["cre", "first_difference"])
    def test_every_fit_with_a_treatment_that_is_not_validated_warns(self, nuisance):
        model = PanelDML(nuisance=nuisance, model_y="ridge", model_t="ridge", random_state=0)
        for _ in range(2):
            with pytest.warns(PanelNuisanceNotValidatedWarning, match=f"nuisance='{nuisance}'"):
                model.fit(*self._panel())

    def test_the_supported_treatment_does_not_warn(self):
        learner = RidgeCV(alphas=np.logspace(-3, 3, 13))
        model = PanelDML(
            nuisance="basis_within", model_y=learner, model_t=learner, n_folds=4, random_state=0
        )
        with warnings.catch_warnings():
            warnings.simplefilter("error", PanelNuisanceNotValidatedWarning)
            result = model.fit(*self._panel())
        assert abs(result.theta - 2) < 5 * result.se

    @pytest.mark.parametrize("nuisance", ["cre", "first_difference"])
    @pytest.mark.parametrize("name", ["random_forest", "gradient_boosting"])
    @pytest.mark.parametrize("argument", ["model_y", "model_t"])
    def test_the_package_forest_and_boosting_are_refused_by_name(self, nuisance, name, argument):
        learners = {"model_y": "ridge", "model_t": "ridge", argument: name}
        with pytest.raises(
            ValueError,
            match=rf"{argument}='{name}' is refused with nuisance='{nuisance}'.*estimator object",
        ):
            PanelDML(nuisance=nuisance, **learners)

    @pytest.mark.parametrize("nuisance", ["cre", "first_difference"])
    def test_a_forest_given_as_an_object_runs_and_warns(self, nuisance):
        forest = RandomForestRegressor(n_estimators=10, max_depth=3, random_state=0)
        model = PanelDML(nuisance=nuisance, model_y=forest, model_t=forest, random_state=0)
        with pytest.warns(PanelNuisanceNotValidatedWarning):
            result = model.fit(*self._panel())
        assert np.isfinite(result.theta)

    def test_the_names_that_are_refused_are_the_package_tree_learners(self):
        """The two of the study, and the default of the other estimators, which fits trees too."""
        assert REFUSED_BY_NAME_UNLESS_SUPPORTED == (
            "random_forest",
            "gradient_boosting",
            "ridge_boosting",
        )
        assert SUPPORTED_NUISANCE == "basis_within"
        for name in ("ridge", "lasso"):
            PanelDML(nuisance="cre", model_y=name, model_t=name)
