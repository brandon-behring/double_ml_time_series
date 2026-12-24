"""Two DML fits of an instrument are the estimators of the models with an instrument.

The package has no estimator with an instrument. Chapter 2 and examples/example_compare_instrument.py
divide the instrument's effect on the outcome by its effect on the treatment. These tests compare the
ratio and its standard error with DoubleML on the same folds, and the example's two-stage least
squares with linearmodels.
"""

import importlib.util
from pathlib import Path

import numpy as np
import pytest
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import KFold, StratifiedKFold

from dml_ts import double_ml
from dml_ts.dml import double_ml_interactive

pytestmark = pytest.mark.tier2


@pytest.fixture(scope="module")
def example():
    path = Path(__file__).resolve().parents[2] / "examples/example_compare_instrument.py"
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_two_slopes_equal_doubleml(example):
    doubleml = pytest.importorskip("doubleml")
    Y, T, Z, X = example.draw(np.random.default_rng(0), n=500)
    model = {"outcome_model": LinearRegression(), "treatment_model": LinearRegression()}
    fits = [double_ml(outcome, Z, X, random_state=5, **model) for outcome in (Y, T)]
    ours = example.with_instrument(*fits)
    data = doubleml.DoubleMLData.from_arrays(X, Y, T, z=Z)
    theirs = doubleml.DoubleMLPLIV(data, *[LinearRegression()] * 3, draw_sample_splitting=False)
    theirs.set_sample_splitting([list(KFold(5, shuffle=True, random_state=5).split(X))])
    theirs.fit()
    assert ours.value == pytest.approx(theirs.coef[0], abs=1e-9)
    assert ours.se == pytest.approx(theirs.se[0], abs=1e-9)


def test_two_average_effects_equal_doubleml():
    """A 0/1 instrument; some units take the treatment always, some never, some with it."""
    doubleml = pytest.importorskip("doubleml")
    rng, n = np.random.default_rng(1), 2000
    X = rng.normal(size=(n, 3))
    Z = rng.binomial(1, 1 / (1 + np.exp(-X[:, 0]))).astype(float)
    T = (0.8 * Z + 0.5 * X[:, 1] + rng.normal(size=n) > 0.4).astype(float)
    Y = 2 * T + X.sum(axis=1) + rng.normal(size=n)
    propensity, taking = LogisticRegression(C=1e6), LogisticRegression(C=1e6)
    models = {"propensity_model": propensity, "random_state": 5}
    on_outcome = double_ml_interactive(Y, Z, X, outcome_model=LinearRegression(), **models)
    on_treatment = double_ml_interactive(T, Z, X, outcome_model=taking, **models)
    ours = on_outcome.theta / on_treatment.theta
    scores = on_outcome.influence_scores - ours * on_treatment.influence_scores
    data = doubleml.DoubleMLData.from_arrays(X, Y, T, z=Z)
    learners = {"ml_g": LinearRegression(), "ml_m": propensity, "ml_r": taking}
    theirs = doubleml.DoubleMLIIVM(data, **learners, draw_sample_splitting=False)
    folds = StratifiedKFold(5, shuffle=True, random_state=5).split(X, Z)
    theirs.set_sample_splitting([list(folds)])
    theirs.fit()
    assert ours == pytest.approx(theirs.coef[0], abs=1e-9)
    se = scores.std() / on_treatment.theta / np.sqrt(n)
    assert se == pytest.approx(theirs.se[0], abs=1e-9)


def test_two_stage_least_squares_equals_linearmodels(example):
    iv = pytest.importorskip("linearmodels.iv")
    Y, T, Z, X = example.draw(np.random.default_rng(2), n=500)
    ours = example.two_stage(Y, T, Z, X)
    controls = np.column_stack([np.ones(500), X])
    theirs = iv.IV2SLS(Y, controls, T, Z).fit(cov_type="robust")
    assert ours.value == pytest.approx(theirs.params["endog"], abs=1e-9)
    assert ours.se == pytest.approx(theirs.std_errors["endog"], abs=1e-9)


def test_the_instrument_removes_the_hidden_confounding(example):
    """With the right terms the ratio is near the effect of 1; without the instrument it is not."""
    data = example.draw(np.random.default_rng(3), n=20_000)
    rows = example.compare(
        *data, {"squares": example.make_pipeline(example.PolynomialFeatures(2), LinearRegression())}
    )
    near = rows["DML with the instrument, squares"]
    far = rows["DML without the instrument, squares"]
    assert abs(near.value - 1) < 3 * near.se
    assert far.value - 1 > 0.25
