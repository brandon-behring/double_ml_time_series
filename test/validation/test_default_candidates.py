"""Check the two measurements of 2026-12-27 against the estimator and against known answers.

The measurements are exploratory and fix no default. Their tables go to the owner as the ground
of two decisions (#54 and #81), so what they claim to compute is checked here: the intervals are
those of ``TemporalPLRDML``, the adjusted ones follow their formulas, and the archive replays.
"""

from __future__ import annotations

import doctest
import importlib
import inspect

import numpy as np
import pytest
from sklearn.linear_model import Ridge

from dml_ts.dml import TemporalPLRDML

interval = importlib.import_module("docs.audits.2026-12-27_default_candidates.interval_candidates")
few_rows = importlib.import_module("docs.audits.2026-12-27_default_candidates.few_treated_rows")
pytestmark = pytest.mark.tier2

DRIVERS = {"interval_candidates": interval, "few_treated_rows": few_rows}
EXAMPLES = {
    f"{label}.{test.name.removeprefix(driver.__name__ + '.')}": test
    for label, driver in DRIVERS.items()
    for test in doctest.DocTestFinder().find(driver)
    if test.examples
}
SAME = 1e-12


@pytest.mark.parametrize("name", EXAMPLES)
def test_documented_example_runs(name: str) -> None:
    """Each example of a driver is executed, e.g. ``effective_count(np.ones(7)) == 7.0``."""
    report: list[str] = []
    result = doctest.DocTestRunner().run(EXAMPLES[name], out=report.append)
    assert result.failed == 0, "".join(report)


@pytest.mark.parametrize("label", DRIVERS)
def test_every_function_of_a_driver_has_an_executed_example(label: str) -> None:
    """No function escapes the previous test, except ``main``, which writes the archive."""
    driver = DRIVERS[label]
    defined = {
        name
        for name, value in vars(driver).items()
        if inspect.isfunction(value) and value.__module__ == driver.__name__
    }
    with_example = {name.split(".", 1)[1] for name in EXAMPLES if name.startswith(f"{label}.")}
    assert defined - with_example == {"main"}


# ---------------------------------------------------------------------------------------------
# Measurement A: both intervals are the estimator's
# ---------------------------------------------------------------------------------------------


def series_of_the_review(kind: str, n: int = 300) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """One persistent series of the review's generator with a conditioning set of its own."""
    source = interval.review()
    data = source.stress_data(np.random.default_rng(3), 1, n, ru=0.8, re=0.8)
    return source.stress_controls(data, 0, kind)


@pytest.mark.parametrize(
    ("controls", "cv_strategy", "gap", "name"),
    [
        ("current", "time_series_split", 0, "ridge_1_1_4"),
        ("treatment_lag", "two_sided", 1, "ridge_boosting"),
        ("all_lags", "two_sided", 1, "ridge_1_1_4"),
        ("treatment_lag", "time_series_split", 0, "forest_1_1_4"),
    ],
)
@pytest.mark.parametrize("prewhiten", [False, True])
def test_both_standard_errors_of_an_arm_are_those_of_the_estimator(
    controls: str, cv_strategy: str, gap: int, name: str, prewhiten: bool
) -> None:
    """``fit_arm`` reports what ``TemporalPLRDML`` returns with ``hac_prewhiten`` off and on.

    The estimator is called here with a learner object of its own for each nuisance, so the
    test also shows that one object for both, as the driver passes it, changes nothing.
    """
    kind, n_lags, _ = interval.CONTROLS[controls]
    Y, T, W = series_of_the_review(kind)
    row = interval.fit_arm(Y, T, W, n_lags, cv_strategy, gap, name)

    direct = TemporalPLRDML(
        n_lags=n_lags,
        model_y=interval.learner(name),
        model_t=interval.learner(name),
        cv_strategy=cv_strategy,
        n_splits=5,
        gap=gap,
        random_state=0,
        hac_prewhiten=prewhiten,
    ).fit(Y, T, W)

    assert row["theta"] == pytest.approx(direct.theta, rel=SAME)
    assert row["se_prewhitened" if prewhiten else "se"] == pytest.approx(direct.se, rel=SAME)
    assert row["n_scored"] == direct.n_periods
    assert direct.hac_prewhitened is prewhiten


def test_every_set_of_controls_meets_both_fold_layouts_and_both_learners() -> None:
    """The arms are the listed ones: 3 control sets x 2 layouts x 2 learners, and two more."""
    arms = interval.arms()
    crossed = {(controls, folds, name) for controls, folds, _, _, name in arms}
    for controls in interval.CONTROLS:
        for folds in ("time_series_split", "two_sided"):
            for name in ("ridge_boosting", "ridge_1_1_4"):
                assert (controls, folds, name) in crossed
    extra = crossed - {
        (controls, folds, name)
        for controls in interval.CONTROLS
        for folds in ("time_series_split", "two_sided")
        for name in ("ridge_boosting", "ridge_1_1_4")
    }
    assert extra == {
        ("treatment_lag", "time_series_split", "forest_1_1_4"),
        ("all_lags", "two_sided_gap0", "ridge_1_1_4"),
    }
    assert len(arms) == len(crossed) == 14


def test_two_sided_folds_leave_out_the_longest_lag_and_forward_folds_nothing() -> None:
    """The gap of an arm is the one the docstring of ``TemporalPLRDML`` asks for."""
    for controls, folds, cv_strategy, gap, _ in interval.arms():
        longest_lag = interval.CONTROLS[controls][2]
        if folds == "two_sided":
            assert (cv_strategy, gap) == ("two_sided", longest_lag)
        elif folds == "time_series_split":
            assert (cv_strategy, gap) == ("time_series_split", 0)
        else:
            assert (folds, cv_strategy, gap) == ("two_sided_gap0", "two_sided", 0)


def test_the_cells_of_measurement_a_draw_from_seeds_of_their_own() -> None:
    """No two cells share a seed, and a cell's series are the same in a pilot and a full run."""
    seeds = {
        tuple(interval.cell_seed(cell, n).entropy)
        for cell, (_, sizes) in interval.CELLS.items()
        for n in sizes
    }
    assert len(seeds) == sum(len(sizes) for _, sizes in interval.CELLS.values()) == 8

    source = interval.review()
    first = source.stress_data(np.random.default_rng(interval.cell_seed("ar95", 200)), 3, 200)
    again = source.stress_data(np.random.default_rng(interval.cell_seed("ar95", 200)), 3, 200)
    np.testing.assert_array_equal(first["Y"], again["Y"])


# ---------------------------------------------------------------------------------------------
# Measurement B: the default interval, the signals and the adjusted intervals
# ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", few_rows.LEARNERS)
@pytest.mark.parametrize("design", ["three_treated_rows", "late_switch_10", "continuous"])
def test_the_default_interval_of_a_fit_is_the_estimators(design: str, name: str) -> None:
    """``fit_one`` reports the estimate and the standard error of ``TemporalPLRDML``."""
    row = few_rows.fit_one(design, name, 5)
    y, t, x = few_rows.draw(design, 5)
    direct = TemporalPLRDML(
        n_lags=0, model_y=few_rows.learner(name), model_t=few_rows.learner(name), random_state=0
    ).fit(y, t, x)

    assert row["theta"] == pytest.approx(direct.theta, rel=SAME)
    assert row["se"] == pytest.approx(direct.se, rel=SAME)
    assert few_rows.Z * row["se"] == pytest.approx((direct.ci_upper - direct.ci_lower) / 2)


def test_the_ridge_of_1_1_4_is_the_learner_of_the_issue() -> None:
    """The object that stands for the named ridge of 1.1.4 is ``Ridge(alpha=1.0)`` as given."""
    learner = few_rows.learner("ridge_1_1_4")
    assert isinstance(learner, Ridge)
    assert learner.get_params() == Ridge(alpha=1.0).get_params()
    assert interval.learner("ridge_1_1_4").get_params() == learner.get_params()


def test_the_designs_of_the_issue_are_its_patterns() -> None:
    """Treated rows of the five designs, as the script of issue #81 sets them."""
    treated = {
        design: np.flatnonzero(few_rows.draw(design, 0)[1]).tolist()
        for design in few_rows.ISSUE_DESIGNS
    }
    assert treated["one_treated_row"] == [300]
    assert treated["three_treated_rows"] == [100, 200, 300]
    assert treated["switch_at_398"] == [398, 399]
    assert treated["switch_at_71"] == list(range(71, 400))
    assert treated["switch_at_200"] == list(range(200, 400))


def test_a_draw_is_the_draw_of_the_issues_script() -> None:
    """Controls first, then the outcome's error, from ``default_rng(seed)``."""
    rng = np.random.default_rng(7)
    x = rng.standard_normal((400, 2))
    t = np.zeros(400)
    t[398:] = 1.0
    y = 2.0 * t + x[:, 1] + rng.standard_normal(400)

    drawn_y, drawn_t, drawn_x = few_rows.draw("switch_at_398", 7)

    np.testing.assert_array_equal(drawn_x, x)
    np.testing.assert_array_equal(drawn_t, t)
    np.testing.assert_array_equal(drawn_y, y)


def test_the_added_designs_have_their_counts_of_treated_rows_among_the_scored_ones() -> None:
    """``pulses_k`` and ``late_switch_k`` treat ``k`` rows, all of them scored."""
    for k in few_rows.COUNTS:
        for layout in ("pulses", "late_switch"):
            rows = np.flatnonzero(few_rows.draw(f"{layout}_{k}", 0)[1])
            assert len(rows) == k
            assert rows.min() >= few_rows.FIRST_SCORED_ROW
        assert np.diff(few_rows.pulse_rows(k)).min() > 1, "single rows, not neighbours"
        late = np.flatnonzero(few_rows.draw(f"late_switch_{k}", 0)[1])
        assert late.tolist() == list(range(400 - k, 400))


@pytest.mark.parametrize("power", [0.5, 1.0])
def test_the_degrees_of_freedom_are_those_of_the_two_traces(power: float) -> None:
    """``tr(AM)^2 / tr(AMAM)`` computed from the matrices equals the closed form.

    ``M = I - v v' / v'v`` is the residual maker of the regression through the origin, and ``A``
    holds the weights ``v^2 / ((1 - h)^(2 power) (v'v)^2)`` of the variance estimate.
    """
    rng = np.random.default_rng(11)
    v = rng.standard_normal(40) * rng.uniform(0.1, 3.0, 40)
    total = float(v @ v)
    leverage = v**2 / total
    maker = np.eye(40) - np.outer(v, v) / total
    weights = np.diag(v**2 / ((1 - leverage) ** (2 * power) * total**2))
    product = weights @ maker

    by_matrices = np.trace(product) ** 2 / np.trace(product @ product)

    assert few_rows.degrees_of_freedom(v, power) == pytest.approx(by_matrices, rel=1e-10)


def test_the_degrees_of_freedom_match_the_moments_of_the_variance_estimate() -> None:
    """Under equal-variance normal errors the estimate has mean ``tr(AM)`` and variance
    ``2 tr(AMAM)``, which is what a multiple of a chi-square with those degrees has.

    The rows have unequal weight, the largest about half of it: with equal rows every weighting
    gives the same degrees of freedom and the test could not tell them apart.
    """
    rng = np.random.default_rng(13)
    v = np.concatenate([[3.0, 2.0, 1.5, 1.0, 1.0, 0.5], 0.05 * rng.standard_normal(30)])
    total = float(v @ v)
    leverage = v**2 / total
    errors = rng.standard_normal((200_000, len(v)))
    slope = errors @ v / total
    residual = errors - np.outer(slope, v)
    estimate = (residual**2 / (1 - leverage)) @ (v**2) / total**2

    dof = few_rows.degrees_of_freedom(v, 0.5)

    assert estimate.mean() == pytest.approx(1 / total, rel=0.01), "hc2 is unbiased here"
    assert 2 * estimate.mean() ** 2 / estimate.var() == pytest.approx(dof, rel=0.03)
    assert 2.0 < dof < 2.5, "fewer degrees than the six rows that carry the weight"


@pytest.mark.parametrize("k", [2, 5, 20])
def test_rows_of_equal_weight_get_the_interval_of_a_mean(k: int) -> None:
    """With ``k`` rows of weight 1 and no lag, ``hc2`` is ``s / sqrt(k)`` with ``k - 1`` degrees.

    That is the t interval of the mean of ``k`` numbers. ``hc3`` is ``s / sqrt(k - 1)``.
    """
    rng = np.random.default_rng(k)
    n = 60
    v = np.zeros(n)
    v[rng.choice(n, k, replace=False)] = 1.0
    outcome = 2.0 * v + rng.standard_normal(n)
    slope = float(outcome @ v / (v @ v))
    scores = (outcome - slope * v) * v / np.mean(v**2)
    s = float(np.std(outcome[v == 1.0], ddof=1))

    se_hc2, dof_hc2 = few_rows.adjusted_for_leverage(v, scores, 0.5, bandwidth=0)
    se_hc3, _ = few_rows.adjusted_for_leverage(v, scores, 1.0, bandwidth=0)

    assert se_hc2 == pytest.approx(s / np.sqrt(k), rel=1e-10)
    assert dof_hc2 == pytest.approx(k - 1, rel=1e-10)
    assert se_hc3 == pytest.approx(s / np.sqrt(k - 1), rel=1e-10)


def test_without_leverage_the_adjusted_standard_error_is_the_default_one() -> None:
    """Dividing by ``(1 - h) ** 0`` changes no score: the default standard error comes back."""
    y, t, x = few_rows.draw("continuous", 2)
    fit = TemporalPLRDML(n_lags=0, model_y=Ridge(alpha=1.0), model_t=Ridge(alpha=1.0)).fit(y, t, x)

    se, _ = few_rows.adjusted_for_leverage(fit.T_residual, fit.influence_scores, 0.0)

    assert se == pytest.approx(fit.se, rel=SAME)


def test_a_row_that_carries_everything_leaves_no_adjusted_interval() -> None:
    """With leverage 1 the residual of the row is 0 by construction, and nothing can be said."""
    v = np.array([0.0, 0.0, 1.0, 0.0])

    se, dof = few_rows.adjusted_for_leverage(v, np.zeros(4), 0.5)

    assert se == float("inf")
    assert np.isnan(dof)


def test_the_signals_count_the_rows_that_carry_the_treatment() -> None:
    """Two treated rows at the end: both counts of the residual are near 2, and two scored rows
    differ from the commonest value."""
    row = few_rows.fit_one("switch_at_398", "ridge_1_1_4", 1)

    assert row["count_raw"] == pytest.approx(2.0, rel=SAME)
    assert row["count_centred"] == pytest.approx(2.0, rel=0.02)
    assert row["rows_off_mode"] == 2
    assert row["largest_leverage"] == pytest.approx(0.5, rel=SAME)
