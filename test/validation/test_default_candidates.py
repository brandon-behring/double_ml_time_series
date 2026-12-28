"""Check the two measurements of 2026-12-27 against the estimator and against known answers.

The measurements are exploratory and fix no default. Their tables go to the owner as the ground
of two decisions (#54 and #81), so what they claim to compute is checked here: the intervals are
those of ``TemporalPLRDML``, the adjusted ones follow their formulas, and the archive replays.
"""

from __future__ import annotations

import doctest
import importlib
import inspect
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import Ridge

from dml_ts.dml import TemporalPLRDML

interval = importlib.import_module("docs.audits.2026-12-27_default_candidates.interval_candidates")
few_rows = importlib.import_module("docs.audits.2026-12-27_default_candidates.few_treated_rows")
tables = importlib.import_module("docs.audits.2026-12-27_default_candidates.tables")
pytestmark = pytest.mark.tier2

ARCHIVE = Path(interval.__file__).parent
DRIVERS = {"interval_candidates": interval, "few_treated_rows": few_rows, "tables": tables}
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
    """No function escapes the previous test, except ``main``, which writes or prints."""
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


# ---------------------------------------------------------------------------------------------
# The archive: the stored figures follow from the stored draws, and the draws replay
# ---------------------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def interval_draws() -> pd.DataFrame:
    """Every fit of measurement A, as stored."""
    return pd.read_csv(ARCHIVE / "interval_draws.csv.gz")


@pytest.fixture(scope="module")
def few_rows_draws() -> pd.DataFrame:
    """Every fit of measurement B, as stored."""
    return pd.read_csv(ARCHIVE / "few_rows_draws.csv.gz")


def test_measurement_a_holds_a_thousand_series_of_every_cell_in_every_arm(
    interval_draws: pd.DataFrame,
) -> None:
    """Eight cells, 14 arms, 1,000 series each: 112,000 fits, none missing and none twice."""
    cells = [(cell, n) for cell, (_, sizes) in interval.CELLS.items() for n in sizes]
    keys = ["cell", "n", "controls", "folds", "gap", "learner"]
    counts = interval_draws.groupby(keys)["replicate"].agg(["size", "nunique", "min", "max"])

    assert len(interval_draws) == len(cells) * len(interval.arms()) * interval.SERIES == 112_000
    assert (counts == [interval.SERIES, interval.SERIES, 0, interval.SERIES - 1]).all().all()
    assert set(counts.index) == {
        (cell, n, controls, folds, gap, name)
        for cell, n in cells
        for controls, folds, _, gap, name in interval.arms()
    }


def test_the_stored_summary_of_measurement_a_is_the_summary_of_its_draws(
    interval_draws: pd.DataFrame,
) -> None:
    """E.g. the stored coverage of an arm is the share of its 1,000 stored fits that cover 2."""
    stored = pd.read_csv(ARCHIVE / "interval_summary.csv")

    pd.testing.assert_frame_equal(
        interval.summarize(interval_draws), stored, check_dtype=False, rtol=1e-5, atol=1e-9
    )


def test_the_rows_that_repeat_the_review_agree_with_it() -> None:
    """All 18 reference rows are there, as the driver computes them, and none is 3 errors off."""
    stored = pd.read_csv(ARCHIVE / "interval_references.csv")
    again = interval.compare_with_review(pd.read_csv(ARCHIVE / "interval_summary.csv"))

    pd.testing.assert_frame_equal(again, stored, check_dtype=False, rtol=1e-5)
    assert len(stored) == len(interval.REFERENCES) == 18
    assert float(stored["z"].abs().max()) < 3


def test_the_reference_figures_are_those_of_the_reviews_stored_summary() -> None:
    """E.g. 64.15% is ``coverage_nw`` of ``refute_f4`` at 0.95 with 500 rows, fitted nuisances."""
    review = pd.read_csv(interval.REVIEW.parent / "summary.csv")
    lagged = {"ar80": "A_complete_rho80", "ar95": "E_complete_rho95"}
    lagged["ar95_controls95"] = "E2_complete_rho95_x95"
    variants = {"time_series_split": "forward_gap0", "two_sided_gap0": "two_sided_gap0"}
    columns = {"default": "coverage_nw", "prewhitened": "coverage_prewhite"}

    for cell, n, controls, folds, kind, coverage, replications in interval.REFERENCES:
        rho = interval.CELLS[cell][0]
        if controls == "current":
            key = ("refute_f4", f"rho_u={rho['ru']},rho_e={rho['re']}", n, "fitted")
        else:
            key = ("refute_f3", lagged[cell], n, variants[folds])
        rows = review[
            (review["study"] == key[0])
            & (review["design"] == key[1])
            & (review["n"] == key[2])
            & (review["variant"] == key[3])
        ]
        assert len(rows) == 1, key
        assert float(rows[columns[kind]].iloc[0]) == coverage, key
        assert int(rows["replications"].iloc[0]) == replications, key


@pytest.mark.parametrize(("cell", "n"), [("ar95", 500), ("ar95_controls95", 200)])
def test_the_first_series_of_a_cell_of_measurement_a_replay(
    cell: str, n: int, interval_draws: pd.DataFrame, tmp_path: Path
) -> None:
    """The driver fits the first two series of a cell again and gets the stored rows."""
    (tmp_path / "parts").mkdir()
    name = interval.run_task((cell, n, 0, 2, str(tmp_path)))
    again = pd.read_csv(tmp_path / "parts" / name)
    chosen = (interval_draws["cell"] == cell) & (interval_draws["n"] == n)
    stored = interval_draws[chosen & (interval_draws["replicate"] < 2)].reset_index(drop=True)

    assert len(again) == len(stored) == 2 * len(interval.arms())
    pd.testing.assert_frame_equal(
        again[stored.columns], stored, check_dtype=False, rtol=1e-6, atol=1e-9
    )


def test_measurement_b_holds_four_hundred_fits_of_every_design_with_both_learners(
    few_rows_draws: pd.DataFrame,
) -> None:
    """14 designs, two learners and the seeds 0 to 399: 11,200 fits."""
    counts = few_rows_draws.groupby(["design", "learner"])["seed"].agg(
        ["size", "nunique", "min", "max"]
    )

    assert len(few_rows_draws) == 14 * 2 * few_rows.DRAWS == 11_200
    assert (counts == [few_rows.DRAWS, few_rows.DRAWS, 0, few_rows.DRAWS - 1]).all().all()
    assert set(counts.index) == {
        (design, name) for design in few_rows.DESIGNS for name in few_rows.LEARNERS
    }


def test_the_stored_tables_of_measurement_b_are_those_of_its_draws(
    few_rows_draws: pd.DataFrame,
) -> None:
    """Summary, thresholds and rank correlations are computed again from the stored fits."""
    summary = pd.read_csv(ARCHIVE / "few_rows_summary.csv")
    thresholds = pd.read_csv(ARCHIVE / "few_rows_thresholds.csv", keep_default_na=False)
    thresholds["lowest_coverage"] = pd.to_numeric(thresholds["lowest_coverage"])
    record = json.loads((ARCHIVE / "few_rows_run.json").read_text())

    pd.testing.assert_frame_equal(
        few_rows.summarize(few_rows_draws), summary, check_dtype=False, rtol=1e-5, atol=1e-9
    )
    pd.testing.assert_frame_equal(
        few_rows.thresholds(few_rows_draws), thresholds, check_dtype=False, rtol=1e-5
    )
    assert (
        few_rows.order_of_the_signals(summary) == record["rank_correlation_of_signal_and_coverage"]
    )


def test_the_ridge_of_1_1_4_gives_the_figures_that_the_issue_prints() -> None:
    """All four figures of each of the issue's five designs, e.g. coverage 0.075 with one row."""
    compared = few_rows.compare_with_issue(pd.read_csv(ARCHIVE / "few_rows_summary.csv"))

    assert compared["design"].tolist() == list(few_rows.ISSUE_DESIGNS)
    assert compared["same"].all()
    assert compared["coverage"].tolist() == [0.075, 0.292, 0.777, 0.843, 0.925]


@pytest.mark.parametrize(
    ("design", "name"), [("switch_at_398", "ridge_1_1_4"), ("late_switch_10", "ridge_boosting")]
)
def test_the_first_fits_of_a_design_of_measurement_b_replay(
    design: str, name: str, few_rows_draws: pd.DataFrame
) -> None:
    """The driver fits the seeds 0 to 4 of a design again and gets the stored rows."""
    again = pd.DataFrame(few_rows.run_task((design, name, 0, 5)))
    chosen = (few_rows_draws["design"] == design) & (few_rows_draws["learner"] == name)
    stored = few_rows_draws[chosen & (few_rows_draws["seed"] < 5)].reset_index(drop=True)

    assert len(again) == len(stored) == 5
    pd.testing.assert_frame_equal(
        again[stored.columns], stored, check_dtype=False, rtol=1e-6, atol=1e-9
    )


@pytest.mark.parametrize(
    ("record", "fits"), [("interval_run.json", 112_000), ("few_rows_run.json", 11_200)]
)
def test_each_run_was_made_from_a_commit_without_uncommitted_changes(
    record: str, fits: int
) -> None:
    """The record of a run names the commit of its drivers, a clean tree and all its fits."""
    stored = json.loads((ARCHIVE / record).read_text())

    assert len(stored["commit"]) == 40 and set(stored["commit"]) <= set("0123456789abcdef")
    assert stored["uncommitted_changes"] == ""
    assert stored["fits"] == fits
    assert stored["threads"] == {"OMP_NUM_THREADS": "1", "DML_N_JOBS": "1"}


# ---------------------------------------------------------------------------------------------
# The README: every table and every figure of its findings is printed from the archive
# ---------------------------------------------------------------------------------------------


def test_the_tables_module_reads_intervals_as_the_drivers_do() -> None:
    """Same truth and same critical value, so a coverage it computes is a driver's coverage."""
    assert tables.TRUTH == interval.TRUTH == few_rows.TRUTH
    assert tables.Z == interval.Z == few_rows.Z


def test_a_difference_of_two_arms_has_the_error_of_a_paired_difference(
    interval_draws: pd.DataFrame,
) -> None:
    """Two arms see the same series: the error of their difference uses that.

    Checked on the default arm of one cell against its prewhitened interval, whose coverages
    the stored summary holds: the difference is theirs, and the error is far below that of two
    independent shares.
    """
    arm = ("ar95_controls95", 200, "treatment_lag", "time_series_split", "ridge_boosting")
    default = tables.covered(interval_draws, *arm, "default")
    prewhitened = tables.covered(interval_draws, *arm, "prewhitened")
    points, error = tables.gain(prewhitened, default)
    summary = pd.read_csv(ARCHIVE / "interval_summary.csv").set_index(
        ["cell", "n", "controls", "folds", "learner"]
    )
    row = summary.loc[arm]

    assert default.mean() == pytest.approx(row["coverage"], abs=1e-12)
    assert points == pytest.approx(100 * (row["coverage_prewhitened"] - row["coverage"]), abs=1e-9)
    changed = prewhitened != default
    by_hand = 100 * np.sqrt((changed.mean() - (points / 100) ** 2) * 1000 / 999 / 1000)
    assert error == pytest.approx(by_hand, rel=1e-12)
    independent = 100 * np.hypot(row["coverage_mcse"], row["coverage_mcse_prewhitened"])
    assert error < independent / 2


def test_the_findings_of_measurement_a_state_the_ranges_of_the_stored_summary() -> None:
    """Three sentences of the findings, computed here from the stored summary a second way.

    E.g. the default interval of the default arm covers 68.1% to 83.4% with errors at 0.95, and
    one lag of the outcome and of the controls with two-sided folds adds 9.1 to 20.4 points.
    """
    summary = pd.read_csv(ARCHIVE / "interval_summary.csv")
    persistent = summary[
        (summary["learner"] == "ridge_boosting") & summary["cell"].isin(["ar95", "ar95_controls95"])
    ]
    arm = persistent["controls"] + " / " + persistent["folds"]
    default = persistent[arm == "treatment_lag / time_series_split"]
    lagged = persistent[arm == "all_lags / two_sided"]
    assert default[["cell", "n"]].to_numpy().tolist() == lagged[["cell", "n"]].to_numpy().tolist()
    added = 100 * (lagged["coverage"].to_numpy() - default["coverage"].to_numpy())
    shrink = default["sd"].to_numpy() / lagged["sd"].to_numpy()
    text = " ".join(tables.all_tables()["interval_findings"].split())

    low, high = 100 * default["coverage"].min(), 100 * default["coverage"].max()
    assert f"The default interval covers {low:.1f}% to {high:.1f}% in the six cells." in text
    assert f"The coverage changes by +{added.min():.1f} to +{added.max():.1f} points" in text
    low, high = 100 * lagged["coverage"].min(), 100 * lagged["coverage"].max()
    assert f"The interval covers {low:.1f}% to {high:.1f}%" in text
    assert f"is {shrink.min():.1f} to {shrink.max():.1f} times smaller" in text
    assert (low, high, len(default)) == (88.5, 92.5, 6)


@pytest.mark.parametrize("name", few_rows.LEARNERS)
def test_the_findings_of_measurement_b_apply_the_criteria_to_the_stored_tables(name: str) -> None:
    """The counts of the findings, computed here from the stored tables a second way.

    E.g. no threshold leaves 90% in every design above it, and hc2 with the t critical value
    reaches 90% in 8 of the 14 designs.
    """
    summary = pd.read_csv(ARCHIVE / "few_rows_summary.csv")
    summary = summary[summary["learner"] == name]
    thresholds = pd.read_csv(ARCHIVE / "few_rows_thresholds.csv", keep_default_na=False)
    lowest = pd.to_numeric(thresholds.loc[thresholds["learner"] == name, "lowest_coverage"])
    text = " ".join(tables.all_tables()[f"few_rows_findings_{name}"].split())
    reach = {kind: int((summary[f"coverage_{kind}"] >= 0.9).sum()) for kind in ("hc2_t", "hc3_t")}

    assert f"{int((lowest >= 0.9).sum())} of 12 thresholds leave at least 0.900" in text
    assert f"hc2 t {reach['hc2_t']}, hc3 normal" in text and f"hc3 t {reach['hc3_t']}." in text
    assert int((lowest >= 0.9).sum()) == 0 and reach["hc2_t"] == 8 and len(summary) == 14
    assert max(reach.values()) < 14, "an adjusted interval reaches 90% in every design"


def test_every_table_and_finding_of_the_readme_is_printed_from_the_archive() -> None:
    """A figure in the README is a figure that ``tables.py`` prints from the stored files."""
    readme = (ARCHIVE / "README.md").read_text()
    blocks = tables.all_tables()

    assert len(blocks) == 14
    for name, block in blocks.items():
        assert block in readme, f"the README does not hold what tables.py prints as {name}"
    # The list of files is the one table that is written by hand.
    assert readme.count("\n|---") == 11 + 1
