"""The learners that the estimators know by name (#51).

One table gives every estimator its learners. These tests state what the table promises:

- a name stands for the same learner in every estimator;
- the linear names and the default give the same slope when the data are in other units;
- which learner an estimator uses when none is named;
- a treatment coded 0 and 1 is predicted by the boosted classifier of the method comparison;
- on a design with a persistent control the default keeps its bias small where the forest does not.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray
from scipy import sparse
from sklearn.base import is_classifier, is_regressor
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
    RandomForestRegressor,
)
from sklearn.linear_model import LassoCV, Ridge, RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from dml_ts.dml import (
    DynamicGEstimationDML,
    PanelDML,
    RollingWindowDML,
    TemporalPLRDML,
    double_ml,
    double_ml_interactive,
    robinson_estimator,
)
from dml_ts.dml import _learners as learners

pytestmark = pytest.mark.tier2

Array = NDArray[np.float64]
NAMES = ("ridge_boosting", "ridge", "lasso", "linear", "random_forest", "gradient_boosting")
LINEAR_NAMES = ("ridge", "lasso", "linear")
# The same computation gives the same number. The margin is for threads that add in another order.
SAME = 1e-12
# Largest relative change of a slope under a change of units. Measured on 20 datasets for each of
# six changes and two estimators: at most 5.4e-10 for the default, whose trees keep their
# gradients in single precision.
UNIT_TOLERANCE = 1e-7


# --------------------------------------------------------------------------------- data


def cross_section(n: int = 240, seed: int = 0) -> tuple[Array, Array, Array]:
    """Rows with a part in both equations that is not linear. The slope is 2."""
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 3))
    T = 0.6 * X[:, 0] + np.sin(2 * X[:, 1]) + rng.normal(size=n)
    Y = 2.0 * T + X[:, 0] + np.abs(X[:, 1]) + rng.normal(size=n)
    return Y, T, X


def binary_treatment(n: int = 400, seed: int = 1) -> tuple[Array, Array, Array]:
    """A treatment coded 0 and 1 that is likelier where the first control is large. The effect is 1."""
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 3))
    T = rng.binomial(1, 1 / (1 + np.exp(-X[:, 0]))).astype(float)
    Y = 1.0 * T + X[:, 0] + np.abs(X[:, 1]) + rng.normal(size=n)
    return Y, T, X


def panel(
    n_units: int = 30, n_periods: int = 8, seed: int = 2
) -> tuple[Array, Array, Array, NDArray[np.int64], NDArray[np.int64]]:
    """Units with an effect of their own in both equations. The slope is 3."""
    rng = np.random.default_rng(seed)
    unit = np.repeat(np.arange(n_units), n_periods)
    date = np.tile(np.arange(n_periods), n_units)
    effect = rng.normal(size=n_units)[unit]
    X = rng.normal(size=(n_units * n_periods, 2))
    T = 0.5 * X[:, 0] + effect + rng.normal(size=len(unit))
    Y = 3.0 * T + X[:, 0] + effect + rng.normal(size=len(unit))
    return Y, T, X, unit, date


def treated_in_two_periods(
    n_units: int = 120, seed: int = 3
) -> tuple[Array, Array, Array, NDArray[np.int64]]:
    """Units observed in two periods, one row a period."""
    rng = np.random.default_rng(seed)
    groups = np.repeat(np.arange(n_units), 2)
    period = np.tile(np.arange(2), n_units)
    X = rng.normal(size=(2 * n_units, 2))
    T = 0.5 * X[:, 0] + rng.normal(size=2 * n_units)
    Y = (1.0 + 0.5 * period) * T + X[:, 0] + 0.2 * rng.normal(size=2 * n_units)
    return Y, T, X, groups


def persistent_control(seed: int, n: int = 500, rho: float = 0.98) -> tuple[Array, Array, Array]:
    """The design of #51: T = 0.5x + noise and Y = 2T + x + noise, x an AR(1) that starts at zero."""
    rng = np.random.default_rng(seed)
    x = np.zeros(n)
    for t in range(1, n):
        x[t] = rho * x[t - 1] + rng.standard_normal()
    X = np.column_stack([x, rng.standard_normal(n)])
    T = 0.5 * x + rng.standard_normal(n)
    return 2.0 * T + x + rng.standard_normal(n), T, X


# ----------------------------------------------------------- one fit of every estimator
# Each function fits one estimator and returns its estimates. ``learner`` holds the arguments
# that name the learner; without any, the estimator uses its default.


def fit_double_ml(data: tuple[Array, Array, Array] | None = None, **learner: Any) -> float:
    Y, T, X = cross_section() if data is None else data
    return double_ml(Y, T, X, n_folds=3, **learner).theta


def fit_robinson(**learner: Any) -> float:
    Y, T, X = cross_section()
    return robinson_estimator(Y, T, X, **learner).theta


def fit_interactive(**learner: Any) -> float:
    Y, T, X = binary_treatment()
    return double_ml_interactive(Y, T, X, n_folds=3, **learner).theta


def fit_temporal(data: tuple[Array, Array, Array] | None = None, **learner: Any) -> float:
    Y, T, X = cross_section() if data is None else data
    return TemporalPLRDML(n_splits=3, random_state=5, **learner).fit(Y, T, X).theta


def fit_rolling(**learner: Any) -> Array:
    Y, T, X = cross_section()
    model = RollingWindowDML(window_size=120, step_size=60, n_folds=3, random_state=5, **learner)
    model.fit(Y, T, X)
    return np.asarray(model.get_effects()[1], dtype=float)


def fit_dynamic(**learner: Any) -> Array:
    Y, T, X, groups = treated_in_two_periods()
    model = DynamicGEstimationDML(n_folds=3, random_state=5, **learner)
    return np.asarray(model.fit(Y, T, X, groups=groups).theta_t, dtype=float)


def fit_panel(**learner: Any) -> float:
    Y, T, X, unit, date = panel()
    model = PanelDML(nuisance="basis_within", n_folds=3, random_state=5, **learner)
    return model.fit(Y, T, X, unit, date).theta


def both(spec: Any) -> dict[str, Any]:
    """The two arguments of an estimator that takes a learner for each nuisance."""
    return {"model_y": spec, "model_t": spec}


# --------------------------------------------------------------------------- the table


def test_the_table_has_six_names() -> None:
    assert set(learners.LEARNER_NAMES) == set(NAMES)


@pytest.mark.parametrize("name", NAMES)
def test_a_name_stands_for_a_regressor_and_for_a_classifier(name: str) -> None:
    assert is_regressor(learners.get_nuisance_model(name, 0))
    assert is_classifier(learners.get_propensity_model(name, 0))


@pytest.mark.parametrize("build", ["get_nuisance_model", "get_propensity_model"])
def test_an_unknown_name_is_refused_with_the_names_that_exist(build: str) -> None:
    with pytest.raises(ValueError, match="'ridge_boosting'.*'gradient_boosting'"):
        getattr(learners, build)("forest", 0)


def test_the_forest_has_100_trees_of_depth_5_with_10_rows_a_leaf() -> None:
    forest = learners.get_nuisance_model("random_forest", 0)
    assert isinstance(forest, RandomForestRegressor)
    assert (forest.n_estimators, forest.max_depth, forest.min_samples_leaf) == (100, 5, 10)


def test_ridge_has_penalty_one_on_controls_in_units_of_their_standard_deviation() -> None:
    Y, _, X = cross_section()
    standardized = (X - X.mean(axis=0)) / X.std(axis=0)
    expected = Ridge(alpha=1.0).fit(standardized, Y).predict(standardized)
    fitted = learners.get_nuisance_model("ridge").fit(X, Y)
    np.testing.assert_allclose(fitted.predict(X), expected, rtol=1e-10)


def test_lasso_chooses_its_penalty_by_five_fold_cross_validation() -> None:
    Y, _, X = cross_section()
    standardized = (X - X.mean(axis=0)) / X.std(axis=0)
    expected = LassoCV(cv=5).fit(standardized, Y).predict(standardized)
    fitted = learners.get_nuisance_model("lasso").fit(X, Y)
    np.testing.assert_allclose(fitted.predict(X), expected, rtol=1e-10)


def test_a_named_learner_gets_the_seed_and_an_object_keeps_its_own() -> None:
    assert learners.resolve_learner("model_y", "random_forest", 7).random_state == 7
    assert learners.resolve_learner("model_t", "gradient_boosting", 8).random_state == 8
    assert learners.resolve_learner("model_y", "ridge_boosting", 9).random_state == 9
    own = RandomForestRegressor(random_state=3)
    resolved = learners.resolve_learner("model_y", own, 7)
    assert resolved is not own
    assert resolved.random_state == 3


def test_what_is_neither_a_name_nor_an_estimator_is_refused_by_its_argument() -> None:
    with pytest.raises(ValueError, match="model_t must be"):
        learners.resolve_learner("model_t", 3, 0)


def test_the_class_of_the_default_is_public_and_the_method_comparison_uses_it() -> None:
    from dml_ts import dml
    from dml_ts.validation.method_comparison import default_learners

    assert dml.RidgeThenBoosting is learners.RidgeThenBoosting
    assert type(default_learners()["ridge + boosting"].regressor) is dml.RidgeThenBoosting


@pytest.mark.parametrize(
    "row, name",
    [("lasso", "lasso"), ("forest", "random_forest"), ("ridge + boosting", "ridge_boosting")],
)
def test_a_row_of_the_method_comparison_is_the_learner_of_its_name(row: str, name: str) -> None:
    from dml_ts.validation.method_comparison import default_learners

    learner = default_learners(random_state=4)[row]
    assert repr(learner.regressor) == repr(learners.get_nuisance_model(name, 4))
    if row == "lasso":
        assert repr(learner.classifier) == repr(learners.get_propensity_model(name, 4))
    if row == "ridge + boosting":
        # The comparisons hand arrays: the trees, without the step that reads a sparse matrix.
        assert repr(learner.classifier) == repr(learners.get_propensity_model(name, 4)[-1])
        assert isinstance(learner.classifier, HistGradientBoostingClassifier)


# ------------------------------------------------- a name is one learner in every estimator


@pytest.mark.parametrize("name", NAMES)
def test_double_ml_fits_the_learner_of_the_table(name: str) -> None:
    from_table = learners.get_nuisance_model(name, 42)
    assert fit_double_ml(model=name) == pytest.approx(fit_double_ml(model=from_table), rel=SAME)


@pytest.mark.parametrize("name", NAMES)
def test_robinson_estimator_fits_the_learner_of_the_table(name: str) -> None:
    from_table = learners.get_nuisance_model(name, 42)
    assert fit_robinson(model=name) == pytest.approx(fit_robinson(model=from_table), rel=SAME)


@pytest.mark.parametrize("name", NAMES)
def test_double_ml_interactive_fits_the_two_learners_of_the_table(name: str) -> None:
    from_table = {
        "outcome_model": learners.get_nuisance_model(name, 42),
        "propensity_model": learners.get_propensity_model(name, 42),
    }
    assert fit_interactive(model=name) == pytest.approx(fit_interactive(**from_table), rel=SAME)


@pytest.mark.parametrize("name", NAMES)
def test_temporal_plr_dml_fits_the_learner_of_the_table(name: str) -> None:
    from_table = both(learners.get_nuisance_model(name, 5))
    assert fit_temporal(**both(name)) == pytest.approx(fit_temporal(**from_table), rel=SAME)


@pytest.mark.parametrize("name", NAMES)
def test_rolling_window_dml_fits_the_learner_of_the_table(name: str) -> None:
    from_table = both(learners.get_nuisance_model(name, 5))
    np.testing.assert_allclose(fit_rolling(**both(name)), fit_rolling(**from_table), rtol=SAME)


@pytest.mark.parametrize("name", NAMES)
def test_dynamic_g_estimation_fits_the_learner_of_the_table(name: str) -> None:
    from_table = both(learners.get_nuisance_model(name, 5))
    np.testing.assert_allclose(fit_dynamic(**both(name)), fit_dynamic(**from_table), rtol=SAME)


@pytest.mark.parametrize("name", LINEAR_NAMES)
def test_panel_dml_fits_the_learner_of_the_table(name: str) -> None:
    from_table = both(learners.get_nuisance_model(name, 5))
    assert fit_panel(**both(name)) == pytest.approx(fit_panel(**from_table), rel=SAME)


def test_dynamic_g_estimation_still_reads_ols_as_linear() -> None:
    np.testing.assert_allclose(fit_dynamic(**both("ols")), fit_dynamic(**both("linear")), rtol=SAME)


# ------------------------------------------------------------------ units of the data


def relative_changes(
    slope: Callable[[tuple[Array, Array, Array]], float], factor: float
) -> dict[str, float]:
    """How far a slope is from where it belongs when the values of one variable are multiplied.

    A control times ``factor`` leaves the slope where it is. The outcome times ``factor``
    multiplies the slope by the factor, and the treatment times ``factor`` divides it.
    """
    Y, T, X = cross_section()
    base = slope((Y, T, X))
    control = X.copy()
    control[:, 0] *= factor
    return {
        "a control": slope((Y, T, control)) / base - 1,
        "the outcome": slope((factor * Y, T, X)) / (factor * base) - 1,
        "the treatment": slope((Y, factor * T, X)) * factor / base - 1,
    }


@pytest.mark.parametrize("factor", [1000.0, 0.001])
@pytest.mark.parametrize("name", ["ridge", "lasso", "ridge_boosting"])
def test_double_ml_gives_the_same_slope_in_other_units(name: str, factor: float) -> None:
    changes = relative_changes(lambda data: fit_double_ml(data, model=name), factor)
    for variable, change in changes.items():
        assert abs(change) < UNIT_TOLERANCE, f"{variable} times {factor}: {change:.1e}"


@pytest.mark.parametrize("factor", [1000.0, 0.001])
@pytest.mark.parametrize("name", ["ridge", "lasso", "ridge_boosting"])
def test_temporal_plr_dml_gives_the_same_slope_in_other_units(name: str, factor: float) -> None:
    changes = relative_changes(lambda data: fit_temporal(data, **both(name)), factor)
    for variable, change in changes.items():
        assert abs(change) < UNIT_TOLERANCE, f"{variable} times {factor}: {change:.1e}"


@pytest.mark.parametrize("factor", [1000.0, 0.001])
@pytest.mark.parametrize("name", ["ridge", "lasso", "ridge_boosting"])
def test_double_ml_interactive_gives_the_same_effect_in_other_units(
    name: str, factor: float
) -> None:
    Y, T, X = binary_treatment()
    control = X.copy()
    control[:, 0] *= factor
    base = double_ml_interactive(Y, T, X, n_folds=3, model=name).theta
    with_control = double_ml_interactive(Y, T, control, n_folds=3, model=name).theta
    with_outcome = double_ml_interactive(factor * Y, T, X, n_folds=3, model=name).theta
    assert abs(with_control / base - 1) < UNIT_TOLERANCE
    assert abs(with_outcome / (factor * base) - 1) < UNIT_TOLERANCE


@pytest.mark.filterwarnings("ignore::dml_ts.dml.PanelNuisanceNotValidatedWarning")
@pytest.mark.parametrize("factor", [1000.0, 0.001])
@pytest.mark.parametrize("name", ["ridge", "lasso"])
@pytest.mark.parametrize("nuisance", ["basis_within", "cre", "first_difference"])
def test_panel_dml_gives_the_same_slope_in_other_units(
    nuisance: str, name: str, factor: float
) -> None:
    """The penalty acts on what the nuisance treatment builds from the controls.

    Under "basis_within" that is a cubic dictionary of them, under "cre" the controls with
    their unit means, and under "first_difference" the controls of two periods.
    """
    Y, T, X, unit, date = panel()

    def slope(Y: Array, T: Array, X: Array) -> float:
        model = PanelDML(nuisance=nuisance, n_folds=3, random_state=5, **both(name))
        return float(model.fit(Y, T, X, unit, date).theta)

    base = slope(Y, T, X)
    control = X.copy()
    control[:, 0] *= factor
    changes = {
        "a control": slope(Y, T, control) / base - 1,
        "the outcome": slope(factor * Y, T, X) / (factor * base) - 1,
        "the outcome and the treatment": slope(factor * Y, factor * T, X) / base - 1,
    }
    for variable, change in changes.items():
        assert abs(change) < UNIT_TOLERANCE, f"{variable} times {factor}: {change:.1e}"


class StoppedByAnAbsoluteGain(learners.RidgeThenBoosting):
    """Ridge, then boosting, with the trees stopped as scikit-learn stops them by default.

    Its tolerance is a gain of 1e-7 in the loss of the held-out rows, in the squared units of the
    target.
    """

    def fit(self, X: Any, y: Any) -> StoppedByAnAbsoluteGain:
        y = np.asarray(y, dtype=float)
        ridge = RidgeCV(np.logspace(-3, 4, 29))
        self.linear_ = make_pipeline(StandardScaler(), ridge).fit(X, y)
        trees = HistGradientBoostingRegressor(
            max_depth=3, early_stopping=True, random_state=self.random_state
        )
        self.trees_ = trees.fit(X, y - self.linear_.predict(X))
        return self


def test_the_default_differs_from_the_boosting_of_scikit_learn_only_in_how_the_trees_stop() -> None:
    """The class above repeats the default. With a tolerance of zero it is the default."""
    Y, _, X = cross_section()
    ours = learners.RidgeThenBoosting(random_state=3).fit(X, Y)
    theirs = StoppedByAnAbsoluteGain(random_state=3).fit(X, Y)
    np.testing.assert_allclose(ours.linear_.predict(X), theirs.linear_.predict(X), rtol=SAME)
    assert ours.trees_.get_params() == theirs.trees_.get_params() | {"tol": 0.0}


def test_stopped_by_an_absolute_gain_the_slope_depends_on_the_units_of_the_outcome() -> None:
    """Why the trees of the default stop at a tolerance of zero.

    An outcome a thousand times smaller has a loss a million times smaller, so no gain reaches
    1e-7 and the trees stop at once. Measured here: the slope of ``double_ml`` moves by 0.7%
    and that of ``TemporalPLRDML`` by 1.9%.
    """
    by_absolute_gain = StoppedByAnAbsoluteGain(random_state=42)
    cross_section_fit = relative_changes(lambda d: fit_double_ml(d, model=by_absolute_gain), 0.001)
    series_fit = relative_changes(lambda d: fit_temporal(d, **both(by_absolute_gain)), 0.001)
    assert abs(cross_section_fit["the outcome"]) > 1e-3
    assert abs(series_fit["the outcome"]) > 1e-3


# ------------------------------------------------------------ controls stored sparsely
# double_ml, robinson_estimator and double_ml_interactive hand a sparse matrix on as it is. The
# learners that standardize or bin the controls read it as a dense array, so that the fit does
# not depend on how the numbers are held.


@pytest.mark.parametrize("name", ["ridge_boosting", "ridge", "lasso"])
def test_a_sparse_matrix_of_controls_gives_the_dense_slope(name: str) -> None:
    Y, T, X = cross_section()
    assert fit_double_ml((Y, T, sparse.csr_matrix(X)), model=name) == fit_double_ml(
        (Y, T, X), model=name
    )
    assert robinson_estimator(Y, T, sparse.csr_matrix(X), model=name).theta == (
        robinson_estimator(Y, T, X, model=name).theta
    )


@pytest.mark.parametrize("name", ["ridge_boosting", "ridge", "lasso"])
def test_a_sparse_matrix_of_controls_gives_the_dense_effect_of_a_binary_treatment(
    name: str,
) -> None:
    Y, T, X = binary_treatment()
    dense = double_ml_interactive(Y, T, X, n_folds=3, model=name).theta
    assert double_ml_interactive(Y, T, sparse.csr_matrix(X), n_folds=3, model=name).theta == dense


def test_double_ml_predicts_a_binary_treatment_from_sparse_controls_as_from_dense_ones() -> None:
    Y, T, X = binary_treatment()
    assert fit_double_ml((Y, T, sparse.csr_matrix(X))) == fit_double_ml((Y, T, X))


@pytest.mark.parametrize(
    "name,agreement", [("linear", 1e-6), ("random_forest", 1e-6), ("gradient_boosting", 0.1)]
)
def test_the_other_names_are_handed_a_sparse_matrix_and_fit_it(name: str, agreement: float) -> None:
    """These learners of scikit-learn take a sparse matrix, and the package hands it to them.

    The boosting of ``"gradient_boosting"`` may split a node of two rows on any feature that
    separates them, and scikit-learn chooses another one for a sparse matrix than for an array.
    The training rows are fitted alike and other rows are not: the effect of the binary
    treatment differs by 6% here, the slope by 0.1% (#141).
    """
    Y, T, X = cross_section()
    held_sparsely = fit_double_ml((Y, T, sparse.csr_matrix(X)), model=name)
    np.testing.assert_allclose(held_sparsely, fit_double_ml((Y, T, X), model=name), rtol=agreement)
    Y, T, X = binary_treatment()
    dense = double_ml_interactive(Y, T, X, n_folds=3, model=name).theta
    held_sparsely = double_ml_interactive(Y, T, sparse.csr_matrix(X), n_folds=3, model=name).theta
    np.testing.assert_allclose(held_sparsely, dense, rtol=agreement)


# ------------------------------------------------------- the learner when none is named


@pytest.mark.parametrize(
    "fit, named",
    [
        (fit_double_ml, {"model": "ridge_boosting"}),
        (fit_interactive, {"model": "ridge_boosting"}),
        (fit_temporal, both("ridge_boosting")),
        (fit_dynamic, both("ridge_boosting")),
        # The method comparison that chose the default does not cover this estimator.
        (fit_robinson, {"model": "random_forest"}),
    ],
    ids=[
        "double_ml",
        "double_ml_interactive",
        "TemporalPLRDML",
        "DynamicGEstimationDML",
        "robinson",
    ],
)
def test_the_learner_of_an_estimator_that_is_given_none(
    fit: Callable[..., Any], named: dict[str, Any]
) -> None:
    np.testing.assert_allclose(fit(), fit(**named), rtol=SAME)


# ------------------------------------------------------------ a treatment coded 0 and 1


def boosted_classifier(random_state: int) -> HistGradientBoostingClassifier:
    """The classifier of the method comparison, written out."""
    return HistGradientBoostingClassifier(
        max_depth=3, early_stopping=True, random_state=random_state
    )


@pytest.mark.parametrize("learner", [{}, {"model": "ridge_boosting"}], ids=["default", "by name"])
def test_double_ml_predicts_a_binary_treatment_by_the_boosted_classifier(
    learner: dict[str, Any],
) -> None:
    written_out = {
        "outcome_model": learners.RidgeThenBoosting(random_state=42),
        "treatment_model": boosted_classifier(42),
    }
    data = binary_treatment()
    assert fit_double_ml(data, **learner) == pytest.approx(
        fit_double_ml(data, **written_out), rel=SAME
    )


def test_double_ml_interactive_predicts_the_propensity_by_the_boosted_classifier() -> None:
    written_out = {
        "outcome_model": learners.RidgeThenBoosting(random_state=42),
        "propensity_model": boosted_classifier(42),
    }
    assert fit_interactive() == pytest.approx(fit_interactive(**written_out), rel=SAME)


@pytest.mark.parametrize("name", ["ridge", "lasso", "random_forest"])
def test_another_name_keeps_its_regressor_for_a_binary_treatment_in_double_ml(name: str) -> None:
    data = binary_treatment()
    from_table = learners.get_nuisance_model(name, 42)
    assert fit_double_ml(data, model=name) == pytest.approx(
        fit_double_ml(data, model=from_table), rel=SAME
    )


def test_a_treatment_model_that_is_given_takes_the_place_of_the_classifier() -> None:
    data = binary_treatment()
    own = Ridge(alpha=2.0)
    written_out = {
        "outcome_model": learners.RidgeThenBoosting(random_state=42),
        "treatment_model": own,
    }
    assert fit_double_ml(data, treatment_model=own) == pytest.approx(
        fit_double_ml(data, **written_out), rel=SAME
    )


def few_treated_rows(*treated: int) -> tuple[Array, Array, Array]:
    """Sixty rows, of which the named ones are treated."""
    Y, T, X = binary_treatment(n=60)
    T[:] = 0.0
    T[list(treated)] = 1.0
    return Y, T, X


def test_double_ml_predicts_a_rare_treatment_by_the_regressor_and_says_so() -> None:
    """The boosted classifier holds out a tenth of each arm, which one treated row does not allow.

    The estimate is still computed, as the project's rule on weak variation of the treatment asks.
    """
    data = few_treated_rows(7)
    with pytest.warns(RuntimeWarning, match=r"[01] rows? with T = 1.* regressor"):
        estimate = fit_double_ml(data)
    regressor = learners.RidgeThenBoosting(random_state=42)
    assert estimate == pytest.approx(fit_double_ml(data, model=regressor), rel=SAME)


def test_double_ml_interactive_refuses_the_default_where_an_arm_trains_on_one_row() -> None:
    """Two treated rows in two folds: each fold trains on one of them."""
    Y, T, X = few_treated_rows(7, 30)
    with pytest.raises(ValueError, match="1 row with T = 1.*'ridge_boosting'"):
        double_ml_interactive(Y, T, X, n_folds=2)


def test_double_ml_interactive_fits_another_learner_where_an_arm_trains_on_one_row() -> None:
    Y, T, X = few_treated_rows(7, 30)
    with pytest.warns(RuntimeWarning, match="propensity scores"):
        assert np.isfinite(double_ml_interactive(Y, T, X, n_folds=2, model="ridge").theta)


# ------------------------------------------------------------------------------ PanelDML


@pytest.mark.parametrize("nuisance", ["cre", "first_difference"])
def test_panel_dml_refuses_the_default_learner_by_name_like_the_trees(nuisance: str) -> None:
    with pytest.raises(ValueError, match="'ridge_boosting' is refused with nuisance"):
        PanelDML(nuisance=nuisance, model_y="ridge_boosting", model_t="ridge")


def test_panel_dml_refuses_the_default_learner_as_not_linear() -> None:
    with pytest.raises(ValueError, match="must be a linear model"):
        PanelDML(nuisance="basis_within", model_y="ridge", model_t="ridge_boosting")


# ----------------------------------------------------------- the first fault of #51


def test_the_default_keeps_its_bias_small_where_the_forest_does_not() -> None:
    """On the design of #51, with the settings of its study: no lag, five forward folds.

    The errors of the default on these six series average +0.026, those of the forest on three
    series +0.709.
    """

    def bias(seed: int, **learner: Any) -> float:
        fit = TemporalPLRDML(n_lags=0, n_splits=5, random_state=0, **learner)
        return fit.fit(*persistent_control(seed)).theta - 2.0

    default = np.mean([bias(seed) for seed in range(6)])
    forest = np.mean([bias(seed, **both("random_forest")) for seed in range(3)])
    assert abs(default) < 0.1
    assert forest > 0.3
