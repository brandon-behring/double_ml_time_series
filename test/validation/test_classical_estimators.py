"""The classical comparators agree with implementations that this package did not write."""

import warnings
from pathlib import Path

import numpy as np
import pytest
import statsmodels.api as sm
from statsmodels.treatment.treatment_effects import TreatmentEffect
from statsmodels.tsa.api import VAR

from dml_ts.validation import classical_estimators as classical

pytestmark = pytest.mark.tier2
REFERENCES = Path(__file__).resolve().parents[1] / "fixtures" / "r_references"


@pytest.fixture(scope="module")
def reference():
    """Values printed by reference.R, which ran the R packages hdm and Matching."""
    lines = (line.split() for line in (REFERENCES / "reference.txt").read_text().splitlines())
    return {name: values for name, *values in lines}


def read(name):
    table = np.loadtxt(REFERENCES / f"{name}.csv", delimiter=",")
    return table[:, 0], table[:, 1], table[:, 2:]


@pytest.fixture(scope="module")
def binary():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(400, 3)) + 1.0
    T = rng.binomial(1, 1 / (1 + np.exp(1 - X[:, 0]))).astype(float)
    Y = 2 + T * (1 + 0.5 * X[:, 1]) + X[:, 0] + 0.3 * X[:, 2] ** 2 + rng.normal(size=400)
    return Y, T, X


@pytest.fixture(scope="module")
def series():
    rng = np.random.default_rng(1)
    path = np.zeros((600, 3))
    for i, (a, b, c) in enumerate(rng.normal(size=(599, 3)), start=1):
        x, t, y = path[i - 1]
        x = 0.5 * x + a
        t = 0.3 * t + 0.5 * x + b
        path[i] = x, t, 0.4 * y + t + 0.6 * x + c
    return path[:, 2], path[:, 1], path[:, :1]


# ------------------------------------------------------------------ regression


@pytest.mark.parametrize("hac", [False, True])
@pytest.mark.parametrize("with_controls", [False, True])
def test_ols_and_its_robust_errors_equal_statsmodels(binary, hac, with_controls):
    Y, T, X = binary
    controls = X if with_controls else X[:, :0]
    design = np.column_stack([np.ones(len(Y)), T, controls])
    covariance = (
        {"cov_type": "HAC", "cov_kwds": {"maxlags": 7, "use_correction": True}}
        if hac
        else {"cov_type": "HC1"}
    )
    expected = sm.OLS(Y, design).fit(**covariance)
    result = classical.ols_effect(Y, T, controls, hac=hac, bandwidth=7 if hac else None)
    assert (result.value, result.se) == pytest.approx(
        (expected.params[1], expected.bse[1]), rel=1e-10
    )


def test_collinear_controls_change_nothing(binary):
    Y, T, X = binary
    doubled = np.column_stack([X, X[:, 0] + X[:, 1], np.full(len(Y), 3.0)])
    once, twice = classical.ols_effect(Y, T, X), classical.ols_effect(Y, T, doubled)
    assert (twice.value, twice.se) == pytest.approx((once.value, once.se), rel=1e-9)


def test_more_coefficients_than_rows_is_refused(binary):
    Y, T, _ = binary
    wide = np.random.default_rng(0).normal(size=(20, 30))
    with pytest.raises(ValueError, match="cannot be estimated from 20 rows"):
        classical.ols_effect(Y[:20], T[:20], wide)


def test_expansions_describe_their_own_functional_form():
    """Splines fit any additive shape and no product; the product terms fit a product."""
    rng = np.random.default_rng(2)
    X = rng.normal(size=(2000, 2))
    additive, product = np.abs(X[:, 0]) + np.sin(X[:, 1]), X[:, 0] * X[:, 1]

    def unexplained(terms, target):
        design = np.column_stack([np.ones(len(target)), terms])
        return classical._least_squares(design, target)[1].var() / target.var()

    assert unexplained(classical.spline_terms(X), additive) < 0.03
    assert unexplained(classical.spline_terms(X), product) > 0.9
    assert unexplained(classical.product_terms(X), product) < 1e-20


def test_controls_with_few_values_are_not_smoothed():
    X = np.column_stack([np.arange(100) % 2, np.arange(100) % 7, np.linspace(0, 1, 100)])
    assert classical.spline_terms(X.astype(float)).shape[1] == 2 + 6


# ------------------------------------------------------------------ lasso


def test_lasso_selection_keeps_the_columns_that_hdm_keeps(reference):
    Y, T, X = read("lasso")
    for target, name in ((Y, "outcome_columns"), (T, "treatment_columns")):
        kept = np.flatnonzero(classical.plug_in_lasso_selection(target, X)) + 1
        assert [str(column) for column in kept] == reference[name]


def test_double_selection_equals_hdm(reference):
    Y, T, X = read("lasso")
    result = classical.double_selection(Y, T, X)
    value, se = map(float, reference["double_selection"])
    kept = 4  # hdm counts the kept controls and the constant, not the treatment
    n = len(Y)
    assert result.value == pytest.approx(value, abs=1e-9)
    assert result.se * np.sqrt((n - kept - 2) / (n - kept - 1)) == pytest.approx(se, abs=1e-9)


def test_selection_is_unmoved_by_units_and_shifts():
    Y, T, X = read("lasso")
    kept = classical.plug_in_lasso_selection(Y, X)
    scale = np.geomspace(1e-3, 1e3, X.shape[1])
    assert (classical.plug_in_lasso_selection(50 * Y + 7, X * scale + 5) == kept).all()


def test_selection_ignores_a_constant_column():
    Y, _, X = read("lasso")
    kept = classical.plug_in_lasso_selection(Y, np.column_stack([X, np.full(len(Y), 2.0)]))
    assert not kept[-1]
    assert (kept[:-1] == classical.plug_in_lasso_selection(Y, X)).all()


def test_single_selection_drops_a_confounder_that_double_selection_keeps():
    """It moves the treatment by 1 and the outcome by 0.15: omitted, it biases the effect."""
    rng = np.random.default_rng(4)
    X = rng.normal(size=(400, 100))
    T = X[:, 0] + rng.normal(size=400)
    Y = T + 0.15 * X[:, 0] + rng.normal(size=400)
    assert classical.plug_in_lasso_selection(T, X)[0]
    single, double = classical.single_selection(Y, T, X), classical.double_selection(Y, T, X)
    unadjusted = classical.ols_effect(Y, T, X[:, :0])
    assert single.value == pytest.approx(unadjusted.value, abs=1e-9)
    assert double.value == pytest.approx(classical.ols_effect(Y, T, X[:, :1]).value, abs=0.02)


# ------------------------------------------------------------------ propensity score


@pytest.mark.parametrize(
    "ours,theirs", [(classical.propensity_weighting, "ipw"), (classical.parametric_aipw, "aipw")]
)
def test_weighting_estimates_and_errors_equal_the_joint_moment_estimates(binary, ours, theirs):
    """statsmodels solves for the effect and the nuisance coefficients in one GMM system."""
    Y, T, X = binary
    design = sm.add_constant(X)
    effects = TreatmentEffect(
        sm.OLS(Y, design), T, results_select=sm.Logit(T, design).fit(disp=False)
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        expected = getattr(effects, theirs)()
    result = ours(Y, T, X, trim=1e-9)
    assert result.value == pytest.approx(expected.effect[0], rel=1e-8)
    assert result.se == pytest.approx(expected.results_gmm.bse[0], rel=1e-7)


def test_weighting_for_the_treated_equals_the_joint_moment_estimate(binary):
    Y, T, X = binary
    design = sm.add_constant(X)
    effects = TreatmentEffect(
        sm.OLS(Y, design), T, results_select=sm.Logit(T, design).fit(disp=False)
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        expected = effects.ipw(effect_group=1)
    result = classical.propensity_weighting(Y, T, X, trim=1e-9, target="att")
    assert result.value == pytest.approx(expected.effect[0], rel=1e-8)
    assert result.se == pytest.approx(expected.results_gmm.bse[0], rel=1e-6)


def test_aipw_for_the_treated_solves_its_stacked_moments(binary):
    """statsmodels has no AIPW for the treated: solve and differentiate the moments here."""
    Y, T, X = binary
    design = sm.add_constant(X)
    result = classical.parametric_aipw(Y, T, X, trim=1e-9, target="att")
    start = np.concatenate(
        [
            [result.value],
            sm.OLS(Y[T == 0], design[T == 0]).fit().params,
            sm.Logit(T, design).fit(disp=False).params,
        ]
    )

    def moments(parameters):
        effect, outcome, propensity = parameters[0], parameters[1:5], parameters[5:]
        error = Y - design @ outcome
        odds = np.exp(design @ propensity)
        return np.column_stack(
            [
                T * (error - effect) - (1 - T) * odds * error,
                ((1 - T) * error)[:, None] * design,
                (T - odds / (1 + odds))[:, None] * design,
            ]
        )

    at_solution = moments(start)
    np.testing.assert_allclose(at_solution.mean(axis=0), 0, atol=1e-7)
    jacobian = np.column_stack(
        [
            (moments(start + step).mean(axis=0) - moments(start - step).mean(axis=0)) / 2e-5
            for step in 1e-5 * np.eye(len(start))
        ]
    )
    influence = at_solution @ np.linalg.inv(jacobian).T
    assert result.se == pytest.approx(np.sqrt(np.mean(influence[:, 0] ** 2) / len(Y)), rel=1e-6)


def test_a_low_propensity_is_not_raised_for_the_treated():
    """Untreated units far from every treated one must not enter the comparison."""
    rng = np.random.default_rng(3)
    near, far = rng.normal(size=(300, 1)), rng.normal(12, 1, size=(5_000, 1))
    X = np.vstack([near, far])
    T = np.append(rng.binomial(1, 0.5, 300), np.zeros(5_000))
    Y = T + np.where(X[:, 0] > 6, 50.0, X[:, 0]) + rng.normal(size=len(T))
    result = classical.propensity_weighting(Y, T, X, target="att")
    assert abs(result.value - 1) < 4 * result.se
    assert result.se < 0.3


def test_arms_separated_by_the_controls_are_refused():
    X = np.linspace(-1, 1, 60)[:, None]
    T = (X[:, 0] > 0).astype(float)
    with pytest.raises(ValueError, match="did not converge"):
        classical.propensity_weighting(T, T, X)


# ------------------------------------------------------------------ matching


@pytest.mark.parametrize("target", ["ate", "att"])
@pytest.mark.parametrize("neighbours", [1, 4])
@pytest.mark.parametrize("adjusted", [False, True])
def test_matching_equals_the_r_package(reference, target, neighbours, adjusted):
    """The data have a rounded and two discrete controls, so distances tie."""
    Y, T, X = read("matching")
    result = classical.nearest_neighbour_matching(
        Y, T, X, neighbours=neighbours, bias_adjusted=adjusted, target=target
    )
    label = f"matching_{target.upper()}_{neighbours}_{str(adjusted).upper()}"
    expected = map(float, reference[label])
    assert (result.value, result.se) == pytest.approx(tuple(expected), abs=1e-9)


def test_matching_does_not_depend_on_how_distances_are_batched(monkeypatch):
    rng = np.random.default_rng(5)
    X = rng.normal(size=(2300, 2))
    T = (rng.random(2300) < 0.5).astype(float)
    Y = T + X[:, 0] + rng.normal(size=2300)
    together = classical.nearest_neighbour_matching(Y, T, X)
    order = rng.permutation(2300)
    shuffled = classical.nearest_neighbour_matching(Y[order], T[order], X[order])
    assert (shuffled.value, shuffled.se) == pytest.approx((together.value, together.se), rel=1e-9)


# ------------------------------------------------------------------ vector autoregression


@pytest.mark.parametrize("n_lags", [1, 2])
def test_var_responses_equal_statsmodels(series, n_lags):
    """statsmodels reports the response to a shock of one standard deviation, s.

    A response per unit is that response over s, so its variance follows from
    Var(s r) = s² Var(r) + r² Var(s) with Var(s) = s² / (2 n); the estimates of r and s are
    independent in large samples. The standard errors agree up to the correction for degrees of
    freedom.
    """
    Y, T, X = series
    horizons = [0, 1, 2, 5]
    results = classical.var_impulse_response(Y, T, X, horizons, n_lags=n_lags)
    fit = VAR(np.column_stack([X, T, Y])).fit(n_lags, trend="c")
    responses = fit.irf(max(horizons))
    s = responses.orth_irfs[0, 1, 1]
    for h, result in zip(horizons, results):
        assert result.value == pytest.approx(responses.orth_irfs[h, 2, 1] / s, abs=1e-10)
        implied = s * np.sqrt(result.se**2 + result.value**2 / (2 * fit.nobs))
        assert implied == pytest.approx(responses.stderr(orth=True)[h, 2, 1], rel=0.006)


@pytest.mark.parametrize("n_lags", [1, 3])
def test_the_impact_response_is_ols_on_the_same_history(series, n_lags):
    """At horizon zero a vector autoregression adds nothing to a regression with the lags."""
    Y, T, X = series
    history = classical.lagged(np.column_stack([X, T, Y]), n_lags)
    regression = classical.ols_effect(
        Y[n_lags:], T[n_lags:], np.column_stack([X[n_lags:], history])
    )
    impact = classical.var_impulse_response(Y, T, X, [0], n_lags=n_lags)[0]
    assert impact.value == pytest.approx(regression.value, abs=1e-10)


def test_lags_are_ordered_by_distance():
    values = np.arange(10.0).reshape(5, 2)
    assert classical.lagged(values, 2).tolist() == [[2, 3, 0, 1], [4, 5, 2, 3], [6, 7, 4, 5]]
