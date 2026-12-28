"""Cross-fitted AIPW: agreement with DoubleML, the two targets, and what is refused."""

import warnings

import numpy as np
import pandas as pd
import pytest
from scipy import sparse
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression, RidgeCV
from sklearn.model_selection import StratifiedKFold

from dml_ts.dml import double_ml, double_ml_interactive
from dml_ts.dml._learners import get_nuisance_model, get_propensity_model
from dml_ts.dml.interactive import interactive_estimate

pytestmark = pytest.mark.tier2


def sample(n=600, seed=0, intercept=0.0):
    """Effect 1 + X₀, with treatment likelier and the untreated outcome higher where X₀ is large."""
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 3))
    e = 1 / (1 + np.exp(-(intercept + X[:, 0])))
    T = rng.binomial(1, e).astype(float)
    Y = (1 + X[:, 0]) * T + X[:, 0] + X[:, 1] + rng.normal(size=n)
    return Y, T, X, e


LINEAR = {
    "outcome_model": LinearRegression(),
    "propensity_model": LogisticRegression(C=1e6, max_iter=1000),
}


@pytest.mark.parametrize("target,score", [("ate", "ATE"), ("att", "ATTE")])
def test_the_estimate_equals_doubleml_on_the_same_folds(target, score):
    doubleml = pytest.importorskip("doubleml")
    Y, T, X, _ = sample()
    ours = double_ml_interactive(Y, T, X, target=target, random_state=5, **LINEAR)
    folds = StratifiedKFold(5, shuffle=True, random_state=5).split(X, T)
    theirs = doubleml.DoubleMLIRM(
        doubleml.DoubleMLData.from_arrays(X, Y, T),
        LINEAR["outcome_model"],
        LINEAR["propensity_model"],
        n_folds=5,
        score=score,
        draw_sample_splitting=False,
    )
    theirs.set_sample_splitting([list(folds)])
    theirs.fit()
    assert ours.theta == pytest.approx(theirs.coef[0], abs=1e-9)
    # DoubleML divides the squared influence values by n, this package by n - 1.
    assert ours.se * np.sqrt(599 / 600) == pytest.approx(theirs.se[0], abs=1e-9)


def test_one_learner_may_be_given_and_the_other_left_to_the_default():
    """An unfitted forest has a length that raises, so it must not be tested for truth."""
    Y, T, X, _ = sample(300)
    outcome = RandomForestRegressor(n_estimators=5, random_state=0)
    propensity = RandomForestClassifier(n_estimators=5, min_samples_leaf=20, random_state=0)
    named_outcome = get_nuisance_model("ridge_boosting", 42)
    named_propensity = get_propensity_model("ridge_boosting", 42)
    for given, both in (
        ({"outcome_model": outcome}, (outcome, named_propensity)),
        ({"propensity_model": propensity}, (named_outcome, propensity)),
    ):
        one = double_ml_interactive(Y, T, X, **given)
        spelled_out = double_ml_interactive(
            Y, T, X, outcome_model=both[0], propensity_model=both[1]
        )
        assert one.theta == spelled_out.theta


@pytest.mark.tier3
def test_intervals_cover_the_average_effects_and_not_the_other_estimand():
    """With rare treatment the slope of the partially linear model is another number.

    The average effect is 1. The slope weights units by e(1 - e), which is largest where X₀ is
    above its mean, so it is larger; the effect on the treated is larger still.
    """
    rng = np.random.default_rng(0)
    x = rng.normal(size=2_000_000)
    e = 1 / (1 + np.exp(1.5 - x))
    slope = np.average(1 + x, weights=e * (1 - e))
    treated = np.average(1 + x, weights=e)
    assert 1.2 < slope < treated
    covered = np.zeros(4)
    for seed in range(200):
        Y, T, X, _ = sample(1000, seed, intercept=-1.5)
        average = double_ml_interactive(Y, T, X, model="ridge", random_state=seed)
        on_treated = double_ml_interactive(Y, T, X, model="ridge", target="att", random_state=seed)
        # With the propensity right, the slope's limit does not depend on the outcome fit.
        partial = double_ml(
            Y, T, X, model="ridge", treatment_model=LogisticRegression(), random_state=seed
        )
        for k, (result, truth) in enumerate(
            [(average, 1.0), (on_treated, treated), (partial, slope), (partial, 1.0)]
        ):
            covered[k] += result.ci_lower <= truth <= result.ci_upper
    assert (covered[:3] / 200 > 0.90).all()
    assert covered[3] / 200 < 0.80


@pytest.mark.parametrize("target", ["ate", "att"])
def test_one_wrong_nuisance_does_not_bias_the_estimate(target):
    """Double robustness, with the true functions so that only the wrong one is in play."""
    Y, T, X, e = sample(400_000, seed=1)
    right_0 = X[:, 0] + X[:, 1]
    right_1, wrong = right_0 + 1 + X[:, 0], np.full(len(Y), 0.5)
    truth = 1.0 if target == "ate" else 1 + np.average(X[:, 0], weights=e)
    for outcome_1, outcome_0, propensity in [
        (right_1, right_0, wrong),
        (0 * wrong, 0 * wrong, e),
    ]:
        theta, se, _ = interactive_estimate(Y, T, outcome_1, outcome_0, propensity, target)
        assert abs(theta - truth) < 4 * se < 0.05
    theta, se, _ = interactive_estimate(Y, T, 0 * wrong, 0 * wrong, wrong, target)
    assert abs(theta - truth) > 20 * se


def test_the_result_describes_the_held_out_predictions():
    Y, T, X, _ = sample()
    result = double_ml_interactive(Y, T, X, **LINEAR)
    assert abs(result.influence_scores.mean()) < 1e-10
    assert result.se == pytest.approx(result.influence_scores.std(ddof=1) / np.sqrt(600))
    own_arm = np.where(T == 1, result.outcome_treated, result.outcome_control)
    assert result.outcome_r2_cv == pytest.approx(1 - np.var(Y - own_arm) / np.var(Y), abs=0.01)
    assert result.n_clipped == 0
    assert "Average effect:" in result.summary()
    wide = double_ml_interactive(Y, T, X, alpha=0.01, **LINEAR)
    assert wide.ci_upper - wide.ci_lower > 1.3 * (result.ci_upper - result.ci_lower)


def test_propensities_outside_the_bounds_are_set_to_them_and_counted():
    Y, _, X, _ = sample()
    T = (X[:, 0] + 0.2 * np.random.default_rng(0).normal(size=600) > 0).astype(float)
    with pytest.warns(RuntimeWarning, match=r"of 600 propensity scores lie outside \[0.05, 0.95\]"):
        result = double_ml_interactive(Y, T, X, trim=0.05, **LINEAR)
    at_bound = np.isin(result.propensity, (0.05, 0.95)).sum()
    assert result.n_clipped == at_bound > 0
    assert f"{at_bound} rows set to a bound" in result.summary()


def test_only_the_upper_bound_applies_to_the_treated():
    """An untreated row with a propensity near zero has a weight near zero, which is right."""
    Y, _, X, _ = sample()
    T = (X[:, 0] + 0.2 * np.random.default_rng(0).normal(size=600) > 0).astype(float)
    with pytest.warns(RuntimeWarning, match=r"of 600 propensity scores lie outside \[0, 0.95\]"):
        result = double_ml_interactive(Y, T, X, trim=0.05, target="att", **LINEAR)
    assert result.propensity.min() < 0.01
    assert result.propensity.max() == 0.95
    assert result.n_clipped == np.sum(result.propensity == 0.95)


@pytest.mark.parametrize(
    "model", ["ridge_boosting", "ridge", "lasso", "linear", "random_forest", "gradient_boosting"]
)
def test_named_learners_run_and_a_learner_can_be_replaced(model):
    Y, T, X, _ = sample(300)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        named = double_ml_interactive(Y, T, X, model=model)
        mixed = double_ml_interactive(Y, T, X, model=model, outcome_model=RidgeCV())
    assert abs(named.theta - 1.0) < 6 * named.se
    assert (mixed.propensity == named.propensity).all()
    assert not np.allclose(mixed.outcome_treated, named.outcome_treated)


@pytest.mark.parametrize(
    "change,message",
    [
        ({"T": np.linspace(0, 1, 60)}, "binary treatment coded 0 and 1"),
        ({"T": np.r_[np.ones(3), np.zeros(57)]}, "smaller treatment arm has 3 rows"),
        ({"T": np.ones(60)}, "smaller treatment arm has 0 rows"),
        ({"trim": 0.5}, r"trim must be in \(0, 0.5\)"),
        ({"alpha": 0.0}, r"alpha must be in \(0, 1\)"),
        ({"target": "late"}, "Unknown target 'late'"),
        ({"model": "forest"}, "Unknown model type: 'forest'"),
        ({"X": np.full((60, 1), "a")}, "X"),
    ],
)
def test_what_the_interactive_model_cannot_use_is_refused(change, message):
    rng = np.random.default_rng(0)
    arguments = {"Y": rng.normal(size=60), "T": np.arange(60) % 2, "X": rng.normal(size=(60, 2))}
    with pytest.raises(ValueError, match=message):
        double_ml_interactive(**(arguments | change))


@pytest.mark.parametrize(
    "container",
    [
        lambda Y, T, X: (Y.tolist(), T.astype(bool).tolist(), X.tolist()),
        lambda Y, T, X: (Y, T.astype(int), sparse.csr_matrix(X)),
        lambda Y, T, X: (
            pd.Series(Y, index=pd.date_range("2020", periods=len(Y))),
            pd.Series(T, index=pd.date_range("2020", periods=len(Y))).astype("Int64"),
            pd.DataFrame(X, index=pd.date_range("2020", periods=len(Y))),
        ),
    ],
    ids=["lists", "sparse controls", "pandas with a date index"],
)
def test_the_container_of_the_data_makes_no_difference(container):
    Y, T, X, _ = sample(300)
    expected = double_ml_interactive(Y, T, X, model="ridge")
    result = double_ml_interactive(*container(Y, T, X), model="ridge")
    assert (result.theta, result.se) == pytest.approx((expected.theta, expected.se), rel=1e-6)


def test_rows_are_never_matched_by_label():
    Y, T, X, _ = sample(300)
    outcome, treatment = pd.Series(Y), pd.Series(T).sample(frac=1, random_state=0)
    with pytest.raises(ValueError, match="carry different pandas indexes"):
        double_ml_interactive(outcome, treatment, X, model="ridge")
