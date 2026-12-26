"""Two-sided folds and the prewhitened interval of the time-series estimators (#53, #54).

The defaults do not change; the golden snapshots hold them. These tests hold the options: which
rows train the learners of a scored block, and how the standard error is computed.
"""

import math

import numpy as np
import pytest
from numpy.testing import assert_allclose
from sklearn.linear_model import LinearRegression

from dml_ts.dml import RollingWindowDML, TemporalPLRDML
from dml_ts.validation import comparison_designs as designs
from dml_ts.validation.method_comparison import compare_time_series, default_learners

pytestmark = pytest.mark.tier2

OLS = {"model_y": LinearRegression(), "model_t": LinearRegression()}


@pytest.fixture(scope="module")
def series():
    return designs.TIME_SERIES["feedback"](241, np.random.default_rng(2))


@pytest.fixture(scope="module")
def persistent():
    """Treatment and outcome errors with autocorrelation 0.9, so the scores keep 0.81."""
    rng = np.random.default_rng(5)
    u, e = np.zeros((2, 600))
    for t in range(1, 600):
        u[t], e[t] = 0.9 * np.array([u[t - 1], e[t - 1]]) + rng.normal(size=2)
    X = rng.normal(size=(600, 2))
    return 2 * (X[:, 0] + u) + X[:, 1] + e, X[:, 0] + u, X


def with_lags(X, T, n_lags):
    past = [T[n_lags - lag : len(T) - lag] for lag in range(1, n_lags + 1)]
    return np.column_stack([X[n_lags:], *past])


def by_hand(Y, T, controls, n_folds, buffer):
    """Residuals of least squares on every row more than ``buffer`` rows away from the block."""
    n, both = len(Y), np.column_stack([Y, T])
    design, residuals = np.column_stack([np.ones(n), controls]), np.empty((n, 2))
    edges = np.append(0, np.cumsum(n // n_folds + (np.arange(n_folds) < n % n_folds)))
    row = np.arange(n)
    for start, stop in zip(edges[:-1], edges[1:]):
        train = (row < start - buffer) | (row >= stop + buffer)
        beta = np.linalg.lstsq(design[train], both[train], rcond=None)[0]
        residuals[start:stop] = both[start:stop] - design[start:stop] @ beta
    return residuals.T


def bartlett(scores, bandwidth):
    """The Newey-West variance of a mean, from its definition."""
    d, n = scores - scores.mean(), len(scores)
    lags = [(1 - k / (bandwidth + 1)) * (d[k:] @ d[:-k]) / n for k in range(1, bandwidth + 1)]
    return d @ d / n + 2 * sum(lags)


@pytest.mark.parametrize(
    "n_lags,gap,buffer", [(0, 0, 0), (1, 0, 1), (3, 2, 3), (2, 7, 7), (1, 48, 48)]
)
def test_two_sided_folds_train_on_both_sides_of_every_block(series, n_lags, gap, buffer):
    """The estimate and its standard error, from their formulas. 48 rows are one of five blocks."""
    model = TemporalPLRDML(n_lags=n_lags, gap=gap, cv_strategy="two_sided", **OLS)
    fit = model.fit(series.Y, series.T, series.X)
    Y, T = series.Y[n_lags:], series.T[n_lags:]
    y, t = by_hand(Y, T, with_lags(series.X, series.T, n_lags), 5, buffer)
    theta = t @ y / (t @ t)
    scores = (y - theta * t) * t / np.mean(t**2)
    assert_allclose([fit.theta, fit.se], [theta, np.sqrt(bartlett(scores, 6) / len(Y))], rtol=1e-9)
    assert (fit.n_periods, fit.dropped_initial_rows, fit.hac_bandwidth) == (len(Y), 0, 6)


@pytest.mark.parametrize("n_lags", [1, 2])
def test_the_option_is_the_two_sided_row_of_the_comparison(series, n_lags):
    """``compare_time_series`` computes these folds by itself, and the benchmark was run with it."""
    learners = {name: default_learners(3)[name] for name in ("lasso", "boosting")}
    options = {"n_lags": n_lags, "learners": learners, "random_state": 3}
    table = compare_time_series(series.Y, series.T, series.X, **options).table.set_index("method")
    everything = np.column_stack([series.X, series.T, series.Y])
    past = [everything[n_lags - lag : -lag] for lag in range(1, n_lags + 1)]
    history = np.column_stack([series.X[n_lags:], *past])
    for name, learner in learners.items():
        model = TemporalPLRDML(
            n_lags=0,
            model_y=learner.regressor,
            model_t=learner.regressor,
            cv_strategy="two_sided",
            gap=n_lags,
        )
        fit = model.fit(series.Y[n_lags:], series.T[n_lags:], history)
        row = table.loc[f"DML, two-sided folds, {name}"]
        assert_allclose([fit.theta, fit.se], [row["estimate"], row["se"]], rtol=1e-12)


@pytest.mark.filterwarnings("error:overflow")
@pytest.mark.parametrize("strategy", ["time_series_split", "blocked_cv", "purged_cv", "two_sided"])
def test_an_unsigned_integer_is_the_same_gap(series, strategy):
    """A splitter negates the gap, and an unsigned integer would wrap around to no gap at all."""
    folds, estimates = {"cv_strategy": strategy, **OLS}, []
    for kind in (int, np.uint8):
        lagged = TemporalPLRDML(n_lags=kind(3), gap=kind(2), **folds).fit(*series_of(series))
        apart = TemporalPLRDML(n_lags=kind(0), gap=kind(5), **folds).fit(*series_of(series))
        windows = RollingWindowDML(120, 120, gap=kind(5), **folds).fit(*series_of(series))
        estimates.append([lagged.theta, apart.theta, *windows.get_effects()[1]])
    assert estimates[0] == estimates[1]


@pytest.mark.parametrize("n", [120, 121, 123, 499])
def test_a_gap_of_a_block_rounded_up_leaves_out_the_neighbours_from_four_folds_on(n):
    """Chapter 5 gives this gap and this number of folds. Rounded down, a row or two would train."""

    def training_rows(n_folds):
        gap = math.ceil(n / n_folds)
        model = TemporalPLRDML(n_lags=0, n_splits=n_folds, gap=gap, cv_strategy="two_sided")
        return [train for train, _ in model._create_cv(n).split(np.zeros((n, 1)))]

    for n_folds in (2, 3):
        with pytest.raises(ValueError, match="emptied the train set"):
            training_rows(n_folds)
    for n_folds in range(4, 11):
        blocks = np.array_split(np.arange(n), n_folds)
        for i, rows in enumerate(training_rows(n_folds)):
            near = np.concatenate(blocks[max(i - 1, 0) : i + 2])
            assert len(rows) and not np.isin(near, rows).any()


def test_too_wide_a_gap_leaves_nothing_to_train_on(series):
    with pytest.raises(ValueError, match="emptied the train set"):
        TemporalPLRDML(gap=200, cv_strategy="two_sided", **OLS).fit(series.Y, series.T, series.X)


@pytest.mark.parametrize("bandwidth", [None, 0, 4])
def test_the_prewhitened_error_is_andrews_and_monahan(persistent, bandwidth):
    """The estimate stays. The error is that of the innovations, divided by one minus phi."""
    options = {"n_lags": 0, "hac_bandwidth": bandwidth, **OLS}
    plain = TemporalPLRDML(**options).fit(*persistent)
    fit = TemporalPLRDML(hac_prewhiten=True, **options).fit(*persistent)
    d = fit.influence_scores - fit.influence_scores.mean()
    phi = d[1:] @ d[:-1] / (d[:-1] @ d[:-1])
    used = 7 if bandwidth is None else bandwidth  # floor(499 ** (1/3))
    variance = bartlett(d[1:] - phi * d[:-1], used) / (1 - phi) ** 2 / len(d)
    assert phi > 0.6
    assert_allclose([fit.theta, fit.se], [plain.theta, np.sqrt(variance)], rtol=1e-12)
    assert fit.se > plain.se
    assert fit.hac_bandwidth == used


def test_the_result_says_how_its_error_was_computed(persistent):
    plain, whitened = (TemporalPLRDML(hac_prewhiten=on, **OLS).fit(*persistent) for on in (0, 1))
    assert not plain.hac_prewhitened and "prewhitening" not in plain.summary()
    assert whitened.hac_prewhitened and "Bandwidth:             7, after prewhitening\n" in (
        whitened.summary()
    )
    two_sided = TemporalPLRDML(cv_strategy="two_sided", **OLS).fit(*persistent)
    assert "CV Strategy:           two_sided\n" in two_sided.summary()


@pytest.mark.parametrize("gap", [0, 4])
def test_rolling_windows_take_the_same_folds(series, gap):
    """Every window is ``TemporalPLRDML`` on its rows, and with two-sided folds scores them all."""
    model = RollingWindowDML(80, 40, cv_strategy="two_sided", gap=gap, **OLS)
    centers, estimates, errors = model.fit(series.Y, series.T, series.X).get_effects()
    assert list(centers) == [40, 80, 120, 160, 200]
    for k, center in enumerate(centers):
        rows = slice(center - 40, center + 40)
        y, t = by_hand(series.Y[rows], series.T[rows], series.X[rows], 3, gap)
        theta = t @ y / (t @ t)
        scores = (y - theta * t) * t / np.mean(t**2)
        assert_allclose(
            [estimates[k], errors[k]], [theta, np.sqrt(bartlett(scores, 4) / 80)], rtol=1e-9
        )


def test_rolling_windows_pass_the_gap_on_to_forward_folds(series):
    options = {"gap": 5, **OLS}
    _, estimates, _ = RollingWindowDML(120, 120, **options).fit(*series_of(series)).get_effects()
    first = TemporalPLRDML(n_lags=0, n_splits=3, **options)
    assert estimates[0] == first.fit(*(a[:120] for a in series_of(series))).theta


def series_of(data):
    return data.Y, data.T, data.X


@pytest.mark.parametrize("estimator", [TemporalPLRDML, RollingWindowDML])
@pytest.mark.parametrize(
    "options,message",
    [
        ({"cv_strategy": "forward"}, "cv_strategy must be one of"),
        ({"gap": -1}, "gap must be a non-negative integer"),
        ({"gap": 1.5}, "gap must be a non-negative integer"),
        ({"gap": True}, "gap must be a non-negative integer"),
    ],
)
def test_a_fold_scheme_that_does_not_exist_is_refused_at_once(estimator, options, message):
    """Rolling windows would otherwise skip every window, with a warning."""
    with pytest.raises(ValueError, match=message):
        estimator(**options)
