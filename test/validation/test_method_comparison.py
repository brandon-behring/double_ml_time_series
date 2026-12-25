"""Tests of the comparison tables: each row must be the method that it names.

The rows are recomputed here from the public estimators, so that a table cannot drift from them.
"""

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
from scipy.optimize import minimize
from scipy.special import expit, logit
from sklearn.linear_model import LinearRegression, LogisticRegression, RidgeCV
from sklearn.neighbors import KNeighborsRegressor
from sklearn.tree import DecisionTreeRegressor

from dml_ts.dml import (
    DynamicGEstimationDML,
    PanelDML,
    TemporalPLRDML,
    double_ml,
    double_ml_interactive,
)
from dml_ts.validation import comparison_designs as designs
from dml_ts.validation.method_comparison import (
    Learner,
    RidgeThenBoosting,
    compare_cross_section,
    compare_dynamic_treatments,
    compare_impulse_responses,
    compare_panel,
    compare_time_series,
    default_learners,
    repeat_comparison,
    stacking_weights,
)

pytestmark = pytest.mark.tier2

LINEAR = {"ols": Learner(LinearRegression(), LogisticRegression())}
TWO = {**LINEAR, "ridge": Learner(RidgeCV())}


def rows(comparison):
    return comparison.table.set_index("method")


def assert_row(row, estimate, se):
    np.testing.assert_allclose([row["estimate"], row["se"]], [estimate, se], rtol=1e-10)


# --------------------------------------------------------------------------- the stack


def test_stacking_weights_minimize_the_squared_error():
    rng = np.random.default_rng(0)
    signal = rng.normal(size=200)
    y = signal + rng.normal(size=200)
    predictions = np.column_stack([0.5 * signal, signal + 1.0, rng.normal(size=200)])
    weights = stacking_weights(y, predictions)
    assert weights.min() >= 0
    assert weights.sum() == pytest.approx(1)
    np.testing.assert_allclose(predictions @ weights, best_combination(y, predictions), atol=1e-4)


def test_a_perfect_learner_gets_all_the_weight():
    y = np.arange(10.0)
    np.testing.assert_allclose(stacking_weights(y, np.column_stack([y, -y])), [1, 0], atol=1e-12)


def test_ridge_then_boosting_continues_a_line_beyond_the_training_rows():
    X = np.linspace(-1, 1, 200)[:, None]
    model = RidgeThenBoosting(random_state=0).fit(X, 3 * X[:, 0])
    assert model.predict([[5.0]])[0] == pytest.approx(15, abs=0.5)
    trees = default_learners()["boosting"].regressor.fit(X, 3 * X[:, 0])
    assert trees.predict([[5.0]])[0] < 3.5


def test_the_logistic_lasso_is_calibrated_when_few_rows_are_treated():
    """Penalized intercepts overstate rare treatments, and accuracy cannot choose a penalty."""
    rng = np.random.default_rng(0)
    X = rng.normal(size=(3_000, 5))
    T = (rng.random(3_000) < expit(-4.5 + X[:, 0])).astype(float)
    assert 30 < T.sum() < 80
    propensity = default_learners()["lasso"].classifier.fit(X, T).predict_proba(X)[:, 1]
    assert propensity.sum() == pytest.approx(T.sum(), rel=0.02)
    assert np.corrcoef(logit(propensity), X[:, 0])[0, 1] > 0.95


# --------------------------------------------------------------------------- cross-section


@pytest.fixture(scope="module")
def cross_section():
    return designs.CROSS_SECTION["linear"](300, np.random.default_rng(1))


def test_cross_section_rows_are_the_public_estimators(cross_section):
    d = cross_section
    table = rows(compare_cross_section(d.Y, d.T, d.X, learners=TWO, random_state=3))
    controls = sm.add_constant(np.column_stack([d.T, d.X]))
    ols = sm.OLS(d.Y, controls).fit(cov_type="HC1")
    assert_row(table.loc["OLS, linear terms"], ols.params[1], ols.bse[1])
    plr = double_ml(
        d.Y,
        d.T,
        d.X,
        outcome_model=LinearRegression(),
        treatment_model=LogisticRegression(),
        random_state=3,
    )
    assert_row(table.loc["DML-PLR, ols"], plr.theta, plr.se)
    aipw = double_ml_interactive(
        d.Y,
        d.T,
        d.X,
        outcome_model=LinearRegression(),
        propensity_model=LogisticRegression(),
        random_state=3,
    )
    assert_row(table.loc["DML-AIPW, ols"], aipw.theta, aipw.se)


def test_the_effect_on_the_treated_averages_over_them():
    """The effect is 1 + x0, and the treated have larger x0."""
    d = designs.CROSS_SECTION["varying effect"](3_000, np.random.default_rng(3))
    known = d.nuisances
    learners = {"ols": LINEAR["ols"], "boosting": default_learners()["boosting"]}
    everyone, treated = (
        rows(compare_cross_section(d.Y, d.T, d.X, nuisances=known, learners=learners, target=t))
        for t in ("ate", "att")
    )
    averages = everyone.index[everyone["estimand"] == "average effect"]
    assert list(averages) == list(treated.index[treated["estimand"] == "effect on the treated"])
    truth = np.average(1 + d.X[:, 0], weights=known.treatment)
    assert truth > 1.5
    for method in averages:
        assert abs(everyone.loc[method, "estimate"] - 1) < 0.25, method
        assert abs(treated.loc[method, "estimate"] - truth) < 0.25, method
    slopes = everyone["estimand"] == "slope"
    pd.testing.assert_series_equal(everyone["estimate"][slopes], treated["estimate"][slopes])


def test_the_effect_on_the_treated_needs_a_binary_treatment(cross_section):
    d = cross_section
    with pytest.raises(ValueError, match="needs a 0/1 treatment"):
        compare_cross_section(d.Y, d.T + d.X[:, 0], d.X, target="att", learners={})


@pytest.mark.parametrize("target", ["ate", "att"])
def test_the_stack_of_two_equal_learners_is_that_learner(cross_section, target):
    d = cross_section
    twice = {"one": LINEAR["ols"], "two": LINEAR["ols"]}
    table = rows(compare_cross_section(d.Y, d.T, d.X, learners=twice, target=target))
    for score in ("DML-PLR", "DML-AIPW"):
        one, stack = table.loc[f"{score}, one"], table.loc[f"{score}, stack"]
        assert stack["estimate"] == pytest.approx(one["estimate"], rel=1e-8)
        assert stack["se"] == pytest.approx(one["se"], rel=1e-8)


def best_combination(target, predictions):
    """The constrained minimizer again, by a general-purpose optimizer."""
    k = predictions.shape[1]
    found = minimize(
        lambda w: np.mean((target - predictions @ w) ** 2),
        np.full(k, 1 / k),
        bounds=[(0, 1)] * k,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1},
        method="SLSQP",
        options={"ftol": 1e-15},
    )
    return predictions @ found.x


def test_the_stack_combines_held_out_predictions():
    """An arm's regressions are weighted by their errors in that arm, where they were fitted."""
    d = designs.CROSS_SECTION["interaction"](300, np.random.default_rng(7))
    learners = {
        "tree": Learner(DecisionTreeRegressor(max_depth=3, random_state=0)),
        "knn": Learner(KNeighborsRegressor(15)),
    }
    table = rows(compare_cross_section(d.Y, d.T, d.X, learners=learners, trim=0.05))
    fits = [
        double_ml(d.Y, d.T, d.X, model=one.regressor, random_state=0) for one in learners.values()
    ]
    y = d.Y - best_combination(d.Y, np.column_stack([d.Y - f.Y_residual for f in fits]))
    t = d.T - best_combination(d.T, np.column_stack([d.T - f.T_residual for f in fits]))
    assert table.loc["DML-PLR, stack", "estimate"] == pytest.approx(y @ t / (t @ t), rel=1e-4)

    with pytest.warns(RuntimeWarning, match="overlap is weak"):
        arms = [
            double_ml_interactive(
                d.Y,
                d.T,
                d.X,
                outcome_model=one.regressor,
                propensity_model=one.regressor,
                trim=0.05,
                random_state=0,
            )
            for one in learners.values()
        ]
    treated = d.T == 1
    mu1, mu0 = np.empty(300), np.empty(300)
    for mean, rows_, part in ((mu1, treated, "treated"), (mu0, ~treated, "control")):
        columns = np.column_stack([getattr(a, f"outcome_{part}") for a in arms])
        weights = stacking_weights(d.Y[rows_], columns[rows_])
        np.testing.assert_allclose(
            columns[rows_] @ weights, best_combination(d.Y[rows_], columns[rows_]), atol=1e-3
        )
        mean[:] = columns @ weights
    e = best_combination(d.T, np.column_stack([a.propensity for a in arms])).clip(0.05, 0.95)
    score = mu1 - mu0 + d.T * (d.Y - mu1) / e - (1 - d.T) * (d.Y - mu0) / (1 - e)
    assert table.loc["DML-AIPW, stack", "estimate"] == pytest.approx(score.mean(), rel=1e-4)


def test_a_known_effect_adds_error_and_coverage(cross_section):
    d = cross_section
    result = compare_cross_section(d.Y, d.T, d.X, truth=d.truth, nuisances=d.nuisances, learners={})
    table = result.table
    np.testing.assert_allclose(table["error"], table["estimate"] - 1)
    inside = (table["ci_lower"] <= 1) & (1 <= table["ci_upper"])
    assert (table["covers"] == inside).all()
    assert {"True nuisances, PLR", "True nuisances, AIPW"} <= set(table["method"])
    assert "covers" in str(result)


def test_a_continuous_treatment_leaves_out_what_needs_two_arms():
    d = designs.CROSS_SECTION["many controls"](500, np.random.default_rng(0))
    result = compare_cross_section(d.Y, d.T, d.X, learners=LINEAR)
    for method in ("Matching, 4 neighbours", "Inverse propensity weighting", "DML-AIPW"):
        assert result.left_out[method] == "needs a 0/1 treatment"
        assert method not in set(result.table["method"])
    assert result.left_out["OLS, spline terms"] == "1,500 columns for 500 rows"


def test_a_method_that_fails_keeps_its_row_and_does_not_cover():
    """All treated units have x above every control unit: no propensity model exists."""
    x = np.linspace(-1, 1, 60)
    T = (x > 0).astype(float)
    Y = T + np.random.default_rng(0).normal(size=60)
    result = compare_cross_section(Y, T, x[:, None], truth=1.0, learners={})
    failed = rows(result).loc["Inverse propensity weighting"]
    assert np.isnan(failed["estimate"])
    assert not failed["covers"]
    assert failed["note"]
    assert f"Failed: Inverse propensity weighting: {failed['note']}" in str(result)


def test_a_learner_that_fails_is_named_as_missing_from_the_stack(cross_section):
    learners = {
        "ols": LINEAR["ols"],
        "tree": Learner(DecisionTreeRegressor(max_depth=2, random_state=0)),
        "too many neighbours": Learner(KNeighborsRegressor(5_000)),
    }
    data = cross_section.Y, cross_section.T, cross_section.X
    result = compare_cross_section(*data, learners=learners)
    without = compare_cross_section(*data, learners=dict(list(learners.items())[:2]))
    failed = rows(result).loc["DML-PLR, too many neighbours"]
    assert failed["note"] and np.isnan(failed["estimate"])
    stack = rows(without).loc["DML-PLR, stack", ["estimate", "se"]].astype(float)
    assert_row(rows(result).loc["DML-PLR, stack"], *stack)
    assert result.left_out["DML-PLR, too many neighbours, in the stack"] == "its fit failed"
    assert not [name for name in without.left_out if "stack" in name]


def test_a_method_without_a_standard_error_has_no_coverage(cross_section):
    d = cross_section
    boosting = {"boosting": default_learners()["boosting"]}
    table = rows(compare_cross_section(d.Y, d.T, d.X, truth=1.0, learners=boosting))
    plug_in = table.loc["Boosting, plug-in"]
    assert np.isfinite(plug_in["estimate"])
    assert np.isnan(plug_in["se"])
    assert plug_in["covers"] is pd.NA


def test_a_seed_fixes_the_table():
    """Two calls agree in every digit, with all default learners."""
    d = designs.CROSS_SECTION["linear"](200, np.random.default_rng(8))
    one, two = (
        compare_cross_section(d.Y, d.T, d.X, random_state=4).table.drop(columns="seconds")
        for _ in range(2)
    )
    pd.testing.assert_frame_equal(one, two, check_exact=True)


# --------------------------------------------------------------------------- one series


@pytest.fixture(scope="module")
def series():
    return designs.TIME_SERIES["feedback"](240, np.random.default_rng(2))


def history(d, n_lags):
    frame = pd.DataFrame(np.column_stack([d.X, d.T, d.Y]))
    past = pd.concat([frame.shift(lag) for lag in range(1, n_lags + 1)], axis=1)
    return np.column_stack([d.X, past])[n_lags:], d.Y[n_lags:], d.T[n_lags:]


@pytest.mark.parametrize("n_lags", [1, 3])
def test_series_rows_are_the_public_estimators(series, n_lags):
    H, Y, T = history(series, n_lags)
    result = compare_time_series(
        series.Y, series.T, series.X, n_lags=n_lags, learners=LINEAR, random_state=3
    )
    table = rows(result)
    hac = {"maxlags": 6, "use_correction": True}  # 6 = floor(239 ** (1/3)) = floor(237 ** (1/3))
    ols = sm.OLS(Y, sm.add_constant(np.column_stack([T, H]))).fit(cov_type="HAC", cov_kwds=hac)
    assert_row(table.loc["OLS, history"], ols.params[1], ols.bse[1])
    shuffled = double_ml(Y, T, H, model=LinearRegression(), random_state=3)
    assert_row(table.loc["DML, shuffled folds, ols"], shuffled.theta, shuffled.se)
    forward = TemporalPLRDML(
        n_lags=0, model_y=LinearRegression(), model_t=LinearRegression(), n_splits=5
    ).fit(Y, T, H)
    row = table.loc["DML, forward folds, ols"]
    assert_row(row, forward.theta, forward.se)
    assert row["rows"] == forward.n_periods


@pytest.mark.parametrize("n_lags", [1, 3])
def test_two_sided_folds_score_every_row_from_both_sides(series, n_lags):
    """Each block is predicted by rows more than ``n_lags`` periods away, before and after it."""
    H, Y, T = history(series, n_lags)
    n = len(Y)
    residuals = np.empty((n, 2))
    sizes = np.full(5, n // 5) + (np.arange(5) < n % 5)
    edges = np.append(0, np.cumsum(sizes))
    for start, stop in zip(edges[:-1], edges[1:]):
        rows_ = np.arange(n)
        train = (rows_ < start - n_lags) | (rows_ >= stop + n_lags)
        fit = LinearRegression().fit(H[train], np.column_stack([Y, T])[train])
        residuals[start:stop] = np.column_stack([Y, T])[start:stop] - fit.predict(H[start:stop])
    hac = {"maxlags": 6, "use_correction": False}
    slope = sm.OLS(residuals[:, 0], residuals[:, 1]).fit(cov_type="HAC", cov_kwds=hac)
    table = rows(compare_time_series(series.Y, series.T, series.X, n_lags=n_lags, learners=LINEAR))
    row = table.loc["DML, two-sided folds, ols"]
    assert_row(row, slope.params[0], slope.bse[0])
    assert row["rows"] == n
    options = {"n_lags": np.uint8(n_lags), "learners": LINEAR}
    unsigned = rows(compare_time_series(series.Y, series.T, series.X, **options))
    pd.testing.assert_frame_equal(unsigned.drop(columns="seconds"), table.drop(columns="seconds"))


def test_the_stack_of_equal_learners_is_that_learner_for_every_fold_scheme(series):
    twice = {"one": LINEAR["ols"], "two": LINEAR["ols"]}
    table = rows(compare_time_series(series.Y, series.T, series.X, learners=twice))
    for scheme in ("shuffled", "forward", "two-sided"):
        one = table.loc[f"DML, {scheme} folds, one"]
        stack = table.loc[f"DML, {scheme} folds, stack"]
        assert_row(stack, *one[["estimate", "se"]].astype(float))


def test_a_history_needs_a_lag(series):
    with pytest.raises(ValueError, match="n_lags must be at least 1"):
        compare_time_series(series.Y, series.T, series.X, n_lags=0)


# --------------------------------------------------------------------------- impulse responses


def test_impulse_rows_are_the_public_estimators(series):
    result = compare_impulse_responses(series.Y, series.T, series.X, (0, 3, 9), learners=LINEAR)
    table = result.table.set_index(["horizon", "method"])
    H, Y, T = history(series, 1)
    for h, bandwidth in ((0, 6), (3, 6), (9, 9)):
        later, now, x = Y[h:], T[: len(T) - h], H[: len(T) - h]
        hac = {"maxlags": bandwidth, "use_correction": True}
        design = sm.add_constant(np.column_stack([now, x]))
        ols = sm.OLS(later, design).fit(cov_type="HAC", cov_kwds=hac)
        assert_row(table.loc[(h, "Local projection")], ols.params[1], ols.bse[1])
        learned = TemporalPLRDML(
            n_lags=0,
            model_y=LinearRegression(),
            model_t=LinearRegression(),
            gap=h,
            hac_bandwidth=max(5, h),
        ).fit(later, now, x)
        row = table.loc[(h, "DML local projection, ols")]
        assert_row(row, learned.theta, learned.se)
        assert row["rows"] == learned.n_periods
    # Without a lag of the response the two classical methods are the same regression.
    impact = table.loc[0]["estimate"]
    assert impact["Vector autoregression"] == pytest.approx(impact["Local projection"], rel=1e-10)


@pytest.mark.parametrize("horizons", [(), (-1, 2)])
def test_horizons_must_be_counts_of_periods(series, horizons):
    with pytest.raises(ValueError, match="horizons"):
        compare_impulse_responses(series.Y, series.T, series.X, horizons)


def test_one_true_response_per_horizon(series):
    with pytest.raises(ValueError, match="1 values for 2 horizons"):
        compare_impulse_responses(series.Y, series.T, series.X, (0, 1), truth=[1.0])


# --------------------------------------------------------------------------- panel


@pytest.fixture(scope="module")
def panel():
    return designs.PANEL["linear"](40, np.random.default_rng(4))


def clustered_ols(y, regressors, unit):
    fit = sm.OLS(y, regressors).fit(cov_type="cluster", cov_kwds={"groups": unit})
    # statsmodels multiplies by (n - 1) / (n - k); the package's cluster variance does not.
    n, k = regressors.shape
    return fit.params[0], fit.bse[0] * np.sqrt((n - k) / (n - 1))


@pytest.mark.parametrize("fixed_effects", ["individual", "twoway"])
def test_panel_rows_are_dummy_variable_regressions(panel, fixed_effects):
    d = panel
    shuffled = np.random.default_rng(0).permutation(len(d.Y))  # the order of rows is irrelevant
    result = compare_panel(
        d.Y[shuffled],
        d.T[shuffled],
        d.X[shuffled],
        d.unit[shuffled],
        d.date[shuffled],
        fixed_effects=fixed_effects,
        learners={"ridge": RidgeCV()},
        random_state=5,
    )
    table = rows(result)
    x = d.X[:, 0]
    pooled = np.column_stack([d.T, x, np.ones(len(x))])
    assert_row(table.loc["Pooled OLS, linear terms"], *clustered_ols(d.Y, pooled, d.unit))

    dummies = np.eye(40)[d.unit]
    if fixed_effects == "twoway":
        dummies = np.column_stack([dummies, np.eye(6)[d.date][:, 1:]])
    label = "Unit effects" if fixed_effects == "individual" else "Unit and period effects"
    for name, controls in {
        "linear terms": x[:, None],
        "cubic terms": x[:, None] ** [1, 2, 3],
    }.items():
        expected = clustered_ols(d.Y, np.column_stack([d.T, controls, dummies]), d.unit)
        assert_row(table.loc[f"{label}, {name}"], *expected)

    change = {
        name: np.diff(v.reshape(40, 6), axis=1).ravel()
        for name, v in {"Y": d.Y, "T": d.T, "x": x}.items()
    }
    later = d.date.reshape(40, 6)[:, 1:].ravel()
    intercepts = np.ones((200, 1)) if fixed_effects == "individual" else np.eye(6)[later][:, 1:]
    expected = clustered_ols(
        change["Y"],
        np.column_stack([change["T"], change["x"], intercepts]),
        d.unit.reshape(40, 6)[:, 1:].ravel(),
    )
    assert_row(table.loc["First differences, linear terms"], *expected)

    dml = PanelDML(
        nuisance="basis_within",
        fixed_effects=fixed_effects,
        model_y=RidgeCV(),
        model_t=RidgeCV(),
        random_state=5,
    ).fit(d.Y, d.T, d.X, d.unit, d.date)
    assert_row(table.loc["PanelDML, ridge"], dml.theta, dml.se)


def test_first_differences_skip_a_missing_period(panel):
    """A unit without period 2 gives no difference for periods 2 and 3."""
    d = panel
    kept = ~((d.unit == 0) & (d.date == 2))
    full = rows(compare_panel(d.Y, d.T, d.X, d.unit, d.date, learners={}))
    gap = rows(
        compare_panel(d.Y[kept], d.T[kept], d.X[kept], d.unit[kept], d.date[kept], learners={})
    )
    method = "First differences, linear terms"
    assert full.loc[method, "rows"] - gap.loc[method, "rows"] == 2


# --------------------------------------------------------------------------- dynamic treatments


@pytest.fixture(scope="module")
def dynamic():
    return designs.DYNAMIC_TREATMENTS["linear"](200, np.random.default_rng(6))


def test_dynamic_rows_are_the_public_estimators(dynamic):
    d = dynamic
    result = compare_dynamic_treatments(
        d.Y, d.T, d.X, d.unit, truth=d.truth, learners=LINEAR, random_state=2
    )
    table = result.table.set_index(["method", "period"])
    T, X = d.T.reshape(200, 3), d.X.reshape(200, 9)
    final = d.Y.reshape(200, 3)[:, -1]
    for method, controls in {
        "All treatments, no controls": X[:, :0],
        "All treatments, first state": X[:, :3],
        "All treatments, every state": X,
    }.items():
        design = np.column_stack([np.ones(200), T, controls])
        ols = sm.OLS(final, design).fit(cov_type="HC1")
        for period in (1, 2, 3):
            assert_row(table.loc[(method, period)], ols.params[period], ols.bse[period])
    learned = DynamicGEstimationDML(
        model_y=LinearRegression(), model_t=LinearRegression(), random_state=2
    ).fit(d.Y, d.T, d.X, groups=d.unit)
    for k in range(3):
        row = table.loc[("Dynamic DML, ols", k + 1)]
        assert_row(row, learned.theta_t[k], learned.se_t[k])
        assert row["error"] == pytest.approx(learned.theta_t[k] - d.truth[k])


def test_linear_g_estimation_repeats_ols_backwards(dynamic):
    d = dynamic
    table = compare_dynamic_treatments(d.Y, d.T, d.X, d.unit, learners={}).table
    found = table[table["method"] == "Linear g-estimation"]["estimate"].to_numpy()
    T, X = d.T.reshape(200, 3), d.X.reshape(200, 3, 3)
    left = d.Y.reshape(200, 3)[:, -1].copy()
    for period in (2, 1, 0):
        history_ = np.column_stack([X[:, : period + 1].reshape(200, -1), T[:, :period]])
        fit = sm.OLS(left, sm.add_constant(np.column_stack([T[:, period], history_]))).fit()
        assert found[period] == pytest.approx(fit.params[1], rel=1e-8)
        left -= fit.params[1] * T[:, period]


def test_linear_g_estimation_standard_errors_agree_with_a_bootstrap(dynamic):
    """The joint variance counts the estimation of the later effects."""
    from dml_ts.validation.classical_estimators import linear_g_estimation

    d = dynamic
    final, T, X = d.Y.reshape(200, 3)[:, -1], d.T.reshape(200, 3), d.X.reshape(200, 3, 3)
    rng = np.random.default_rng(0)
    draws = []
    for _ in range(600):
        sample = rng.integers(200, size=200)
        draws.append([e.value for e in linear_g_estimation(final[sample], T[sample], X[sample])])
    reported = [e.se for e in linear_g_estimation(final, T, X)]
    np.testing.assert_allclose(reported, np.std(draws, axis=0), rtol=0.12)


# --------------------------------------------------------------------------- repeated datasets


def test_repeated_comparisons_summarize_the_errors_of_every_method():
    tables = []

    def once(rng):
        d = designs.CROSS_SECTION["linear"](200, rng)
        comparison = compare_cross_section(d.Y, d.T, d.X, truth=d.truth, learners={})
        tables.append(rows(comparison))
        return comparison

    summary = repeat_comparison(once, replications=6, seed=4)
    assert list(summary.index) == list(tables[0].index)
    errors = np.array([t.loc["OLS, linear terms", "error"] for t in tables])
    assert len(set(errors)) == 6
    row = summary.loc["OLS, linear terms"]
    assert row["bias"] == pytest.approx(errors.mean())
    assert row["sd"] == pytest.approx(errors.std(ddof=1))
    assert row["rmse"] == pytest.approx(np.sqrt(np.mean(errors**2)))
    assert row["coverage"] == np.mean([t.loc["OLS, linear terms", "covers"] for t in tables])
    again = repeat_comparison(once, replications=6, seed=4)
    pd.testing.assert_frame_equal(again, summary)


def test_a_failed_fit_counts_as_not_covered():
    """Every second dataset has arms that the first control separates."""
    calls = iter(range(4))

    def once(rng):
        X = rng.normal(size=(80, 2))
        chance = (X[:, 0] > 0) if next(calls) % 2 else np.full(80, 0.5)
        T = (rng.random(80) < chance).astype(float)
        return compare_cross_section(T + rng.normal(size=80), T, X, truth=1.0, learners={})

    row = repeat_comparison(once, replications=4).loc["Inverse propensity weighting"]
    assert row["failed"] == 2
    assert row["coverage"] <= 0.5
    assert np.isfinite(row["bias"])


def test_repeated_comparisons_keep_horizons_apart():
    def once(rng):
        d = designs.IMPULSE_RESPONSES["linear"](200, rng)
        truth = [designs.impulse_response(h) for h in (0, 2)]
        return compare_impulse_responses(d.Y, d.T, d.X, (0, 2), truth=truth, learners={})

    summary = repeat_comparison(once, replications=3)
    assert summary.index.names == ["horizon", "method"]
    assert len(summary) == 4


def test_repeating_needs_the_known_effect(cross_section):
    d = cross_section
    with pytest.raises(ValueError, match="as truth"):
        repeat_comparison(lambda rng: compare_cross_section(d.Y, d.T, d.X, learners={}), 2)
