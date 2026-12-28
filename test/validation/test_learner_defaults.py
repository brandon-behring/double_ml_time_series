"""Check the two studies behind the learner defaults of 1.2.0 against the estimators and themselves.

``rolling_default`` decides, by a rule that was fixed before its first fit, which learner
``RollingWindowDML`` fits by default. ``penalties_apart`` is the measured case that the description
of the learners quotes for two penalties chosen apart. What is checked:

1. Each stored summary, and the rule, are those of the stored fits: by the driver's function, and
   a second time by arithmetic of this file.
2. A series of the rolling study and a dataset of the penalty study replay, and the windows are
   fitted as the chapter's example fits them.
3. The reference arm of the rolling study repeats the stored table of the chapter's study.
4. The default of the estimator is what the rule decides.
5. Where the two models are the same linear map, the stored estimates rise by exactly 1 when the
   effect does: the identity on which the reading of the penalty study rests.
6. The description of the learners and the page quote the stored figures.
"""

from __future__ import annotations

import ast
import doctest
import hashlib
import importlib
import inspect
import json
import re
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from sklearn.exceptions import ConvergenceWarning

import dml_ts.dml._learners as learner_table
from dml_ts.dml import RidgeThenBoosting, RollingWindowDML

rolling = importlib.import_module("docs.audits.2026-12-27_learner_defaults.rolling_default")
penalties = importlib.import_module("docs.audits.2026-12-27_learner_defaults.penalties_apart")

ARCHIVE = Path(rolling.__file__).parent
ROOT = ARCHIVE.parents[2]
DRIVERS = {"rolling_default": rolling, "penalties_apart": penalties}
EXAMPLES = {
    f"{label}.{test.name.removeprefix(driver.__name__ + '.')}": test
    for label, driver in DRIVERS.items()
    for test in doctest.DocTestFinder().find(driver)
    if test.examples
}
STORED = {
    "rolling_default": ("rolling_default_draws.csv.gz", "rolling_default_summary.csv"),
    "penalties_apart": ("penalties_apart_draws.csv", "penalties_apart_summary.csv"),
}
CRITICAL = 1.959963984540054  # the 97.5% point of the standard normal distribution
CENTERS = [150, 350, 550, 750, 950, 1150, 1350]
NEW, FOREST, REFERENCE = "ridge_boosting", "random_forest", "chapter_boosting"
# Arms whose two models are the same linear map of the target, and arms with two given penalties.
SAME_MAP = ("ridge", "linear", "ridge_100_both")
TWO_PENALTIES = ("ridge_10_1000", "ridge_1000_10")
REPLAYED_SERIES, REPLAYED_DATASET = 57, 17


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def said(page: str, sentence: str) -> bool:
    """Whether the page holds the sentence, whatever its line breaks."""
    return " ".join(sentence.split()) in " ".join(page.split())


def signed(value: float) -> str:
    """A number with its sign and a true minus, as the prose of the page prints it."""
    return f"{value:+.2f}".replace("-", "−")


@pytest.fixture(scope="module")
def rolling_draws() -> pd.DataFrame:
    return pd.read_csv(ARCHIVE / "rolling_default_draws.csv.gz")


@pytest.fixture(scope="module")
def rolling_summary() -> pd.DataFrame:
    return pd.read_csv(ARCHIVE / "rolling_default_summary.csv")


@pytest.fixture(scope="module")
def rolling_record() -> dict[str, Any]:
    return json.loads((ARCHIVE / "rolling_default_run.json").read_text())


@pytest.fixture(scope="module")
def penalty_draws() -> pd.DataFrame:
    return pd.read_csv(ARCHIVE / "penalties_apart_draws.csv")


@pytest.fixture(scope="module")
def penalty_summary() -> pd.DataFrame:
    return pd.read_csv(ARCHIVE / "penalties_apart_summary.csv")


@pytest.fixture(scope="module")
def penalty_record() -> dict[str, Any]:
    return json.loads((ARCHIVE / "penalties_apart_run.json").read_text())


@pytest.fixture(scope="module")
def page() -> str:
    return (ARCHIVE / "README.md").read_text()


@pytest.fixture(scope="module")
def by_effect(penalty_draws: pd.DataFrame) -> pd.DataFrame:
    """The estimate of every arm and dataset at the three effects, side by side."""
    return penalty_draws.pivot(index=["arm", "dataset"], columns="effect", values="theta")


# --------------------------------------------------------------------------- both studies


@pytest.mark.tier2
@pytest.mark.parametrize("name", EXAMPLES)
def test_documented_example_runs(name: str) -> None:
    """Each example of a driver is executed, e.g. ``example().WINDOW == 300``."""
    report: list[str] = []
    result = doctest.DocTestRunner().run(EXAMPLES[name], out=report.append)
    assert result.failed == 0, "".join(report)


@pytest.mark.tier2
@pytest.mark.parametrize("label", DRIVERS)
def test_every_function_of_a_driver_has_an_executed_example(label: str) -> None:
    """No function escapes the previous test, except ``main``, which runs the study."""
    driver = DRIVERS[label]
    defined = {
        name
        for name, value in vars(driver).items()
        if inspect.isfunction(value) and value.__module__ == driver.__name__
    }
    with_example = {name.removeprefix(f"{label}.") for name in EXAMPLES if name.startswith(label)}
    assert defined - with_example == {"main"}


@pytest.mark.tier2
def test_the_folder_holds_the_files_that_the_page_lists_and_no_other(page: str) -> None:
    listed = set(re.findall(r"^\| `([^`]+\.(?:py|csv|csv\.gz|json))` \|", page, flags=re.MULTILINE))
    present = {path.name for path in ARCHIVE.iterdir() if path.is_file()}
    expected = {f"{label}.py" for label in DRIVERS} | {
        name for pair in STORED.values() for name in pair
    }
    expected |= {f"{label}_run.json" for label in DRIVERS}

    assert present == listed | {"README.md"}
    assert listed == expected


@pytest.mark.tier2
@pytest.mark.parametrize("label", DRIVERS)
def test_a_run_was_made_by_this_text_of_its_driver_at_a_clean_commit(label: str) -> None:
    """Whoever changes a driver runs it again, or this fails."""
    record = json.loads((ARCHIVE / f"{label}_run.json").read_text())

    assert record["driver_sha256"] == sha256(ARCHIVE / f"{label}.py")
    assert re.fullmatch(r"[0-9a-f]{40}", record["commit"])
    assert record["uncommitted_changes"] == ""
    assert set(record["threads"].values()) == {"1"}
    assert record["workers"] == 16
    assert record["versions"]["dml_ts"] == "1.1.4"


# --------------------------------------------------------------------------- the rolling study


@pytest.mark.tier2
def test_the_series_and_windows_are_those_that_the_rule_names(rolling_draws: pd.DataFrame) -> None:
    """100 series, seven windows of 300 periods every 200, an effect that rises from 0.5 to 2.5."""
    effect = np.linspace(0.5, 2.5, 1500)
    draws = rolling_draws

    assert sorted(set(draws["seed"])) == list(range(100))
    assert sorted(set(draws["center"])) == CENTERS
    assert sorted(set(draws["learner"])) == sorted((NEW, FOREST, REFERENCE))
    assert sorted(set(draws["layout"])) == ["forward", "two-sided"]
    assert len(draws) == 100 * 7 * 3 * 2
    assert not draws.duplicated(["seed", "learner", "layout", "center"]).any()
    assert np.allclose(draws["effect_at_center"], effect[draws["center"]], rtol=0, atol=1e-11)
    scored = [effect[center - 75 : center + 150].mean() for center in draws["center"]]
    assert np.allclose(draws["effect_of_scored_rows"], scored, rtol=0, atol=1e-11)


@pytest.mark.tier2
def test_the_reference_arm_repeats_the_stored_table_of_the_chapter(
    rolling_draws: pd.DataFrame,
) -> None:
    """Same series, same windows, same errors: 21 rows of ``rolling.csv`` to their four digits.

    The chapter's study fitted these boosted trees on 2026-12-23; this run fitted them again.
    """
    chapter = pd.read_csv(ROOT / "docs/audits/2026-12-23_method_comparison/rolling.csv")
    here = rolling.reference_rows(rolling_draws)
    columns = ["method", "center", "bias", "sd", "rmse", "coverage", "datasets"]
    stored = chapter[chapter["method"].isin(set(here["method"]))][columns]
    order = ["method", "center"]

    assert len(here) == len(stored) == 21
    left = here.sort_values(order).reset_index(drop=True)
    right = stored.sort_values(order).reset_index(drop=True)
    assert left[order].equals(right[order])
    for column in columns[2:]:
        assert np.allclose(left[column], right[column], rtol=0, atol=1e-9), column


@pytest.mark.tier2
def test_the_stored_summary_and_rule_of_the_rolling_study_are_those_of_its_fits(
    rolling_draws: pd.DataFrame, rolling_summary: pd.DataFrame, rolling_record: dict[str, Any]
) -> None:
    again = rolling.summarize(rolling_draws)

    assert list(again.columns) == list(rolling_summary.columns)
    assert again[["layout", "learner"]].equals(rolling_summary[["layout", "learner"]])
    numbers = [name for name in again if name not in ("layout", "learner")]
    assert np.allclose(again[numbers], rolling_summary[numbers], rtol=1e-12, atol=0)
    assert rolling.decide(rolling_draws) == rolling_record["rule"]


@pytest.mark.tier2
def test_the_error_that_decides_is_computed_here_a_second_time(
    rolling_draws: pd.DataFrame, rolling_summary: pd.DataFrame, rolling_record: dict[str, Any]
) -> None:
    """The RMSE over the 700 windows under forward folds, and the rule applied to it."""
    forward = rolling_draws[rolling_draws["layout"] == "forward"]
    square = {}
    for learner in (NEW, FOREST):
        fits = forward[forward["learner"] == learner]
        assert len(fits) == 700
        error = fits["estimate"].to_numpy() - fits["effect_at_center"].to_numpy()
        square[learner] = float(np.mean(error**2))
        row = rolling_summary[
            (rolling_summary["layout"] == "forward") & (rolling_summary["learner"] == learner)
        ].iloc[0]
        assert row["rmse"] == pytest.approx(np.sqrt(square[learner]), rel=1e-12)
        assert row["bias"] == pytest.approx(float(error.mean()), rel=1e-12)
        covers = np.abs(error) < 1.96 * fits["se"].to_numpy()
        assert row["coverage"] == pytest.approx(float(covers.mean()), rel=1e-12)
    rule = rolling_record["rule"]

    assert rule["forward"]["mse_ridge_boosting"] == pytest.approx(square[NEW], rel=1e-12)
    assert rule["forward"]["mse_random_forest"] == pytest.approx(square[FOREST], rel=1e-12)
    assert rule["default_changes"] is (square[NEW] <= square[FOREST])
    assert rule["default_changes"] is False


@pytest.mark.tier2
def test_the_default_of_the_estimator_is_what_the_rule_decides(
    rolling_record: dict[str, Any],
) -> None:
    """The forest stays unless the rule says otherwise."""
    expected = NEW if rolling_record["rule"]["default_changes"] else FOREST
    arguments = inspect.signature(RollingWindowDML).parameters

    assert arguments["model_y"].default == expected
    assert arguments["model_t"].default == expected
    assert arguments["n_folds"].default == 3
    assert arguments["cv_strategy"].default == "time_series_split"


@pytest.mark.tier2
def test_a_series_of_the_rolling_study_replays(rolling_draws: pd.DataFrame) -> None:
    """All 42 fits of a window of series 57, with the three learners under both layouts."""
    keys = ["learner", "layout", "center"]
    stored = rolling_draws[rolling_draws["seed"] == REPLAYED_SERIES].set_index(keys).sort_index()
    again = rolling.one_series(REPLAYED_SERIES).set_index(keys).sort_index()

    assert len(again) == len(stored) == 42
    assert again.index.equals(stored.index)
    for column in ("estimate", "se", "effect_at_center", "effect_of_scored_rows"):
        assert np.allclose(again[column], stored[column], rtol=1e-10, atol=0), column


@pytest.mark.tier2
def test_the_windows_are_fitted_as_the_example_of_the_chapter_fits_them(
    rolling_draws: pd.DataFrame,
) -> None:
    """The example's own function gives the stored fits of the reference arm, for series 3."""
    source = rolling.example()
    table = source.windows(*source.draw(np.random.default_rng([6, 3])))
    stored = rolling_draws[(rolling_draws["seed"] == 3) & (rolling_draws["learner"] == REFERENCE)]

    assert list(table.index) == CENTERS
    for layout, name in (("forward", "DML, boosting"), ("two-sided", "DML, boosting, two-sided")):
        fits = stored[stored["layout"] == layout].set_index("center").loc[CENTERS]
        assert np.allclose(table[name], fits["estimate"], rtol=1e-10, atol=0), name
        assert np.allclose(table[f"{name}: se"], fits["se"], rtol=1e-10, atol=0), name
        assert np.allclose(table["effect"], fits["effect_at_center"], rtol=1e-10, atol=0)


# --------------------------------------------------------------------------- the penalty study


@pytest.mark.tier2
def test_the_fits_of_the_penalty_study_are_complete(penalty_draws: pd.DataFrame) -> None:
    draws = penalty_draws

    assert sorted(set(draws["dataset"])) == list(range(penalties.DATASETS))
    assert list(dict.fromkeys(draws["arm"])) == list(penalties.ARMS)
    assert sorted(set(draws["effect"])) == [-1.0, 0.0, 1.0]
    assert len(draws) == penalties.DATASETS * len(penalties.ARMS) * 3
    assert not draws.duplicated(["dataset", "arm", "effect"]).any()
    assert draws[["theta", "se"]].notna().all().all()


@pytest.mark.tier2
def test_the_controls_carry_half_of_the_variance_of_the_treatment() -> None:
    """150 coefficients of ``1 / sqrt(150)`` on standard normal controls, beside a unit of noise."""
    X, T, confounded, _ = penalties.draw(0)
    coefficients = np.linalg.lstsq(X, confounded, rcond=None)[0]

    assert np.allclose(coefficients, 1 / np.sqrt(150), rtol=0, atol=1e-10)
    assert float(np.sum(coefficients**2)) == pytest.approx(1.0, abs=1e-9)
    # Many datasets: the two parts of the treatment have the same variance.
    parts = [penalties.draw(dataset) for dataset in range(40)]
    of_controls = np.mean([np.var(part[2]) for part in parts])
    of_noise = np.mean([np.var(part[1] - part[2]) for part in parts])
    assert of_controls == pytest.approx(1.0, abs=0.05)
    assert of_noise == pytest.approx(1.0, abs=0.05)


@pytest.mark.tier2
def test_the_stored_summary_of_the_penalty_study_is_that_of_its_fits(
    penalty_draws: pd.DataFrame, penalty_summary: pd.DataFrame, penalty_record: dict[str, Any]
) -> None:
    again = penalties.summarize(penalty_draws)

    assert list(again.columns) == list(penalty_summary.columns)
    assert list(again["arm"]) == list(penalty_summary["arm"]) == list(penalties.ARMS)
    numbers = [name for name in again if name != "arm"]
    assert np.allclose(again[numbers], penalty_summary[numbers], rtol=1e-12, atol=1e-15)
    assert penalties.chosen_penalties(penalty_draws) == penalty_record["chosen_ridge_penalties"]
    assert penalty_record["fits"] == len(penalty_draws)


@pytest.mark.tier2
@pytest.mark.parametrize("arm", penalties.ARMS)
def test_factor_shift_and_bias_are_computed_here_a_second_time(
    arm: str, penalty_draws: pd.DataFrame, penalty_summary: pd.DataFrame, by_effect: pd.DataFrame
) -> None:
    """Half the difference of the estimates at 1 and -1, the estimate at 0, and their errors."""
    wide = by_effect.loc[arm]
    row = penalty_summary.set_index("arm").loc[arm]
    count = len(wide)
    half = (wide[1.0] - wide[-1.0]).to_numpy() / 2
    at_zero = wide[0.0].to_numpy()

    assert count == penalties.DATASETS == row["datasets"]
    assert row["factor"] == pytest.approx(half.mean(), rel=1e-12)
    assert row["factor_mcse"] == pytest.approx(half.std(ddof=1) / np.sqrt(count), rel=1e-12)
    assert row["shift"] == pytest.approx(at_zero.mean(), rel=1e-12)
    assert row["shift_mcse"] == pytest.approx(at_zero.std(ddof=1) / np.sqrt(count), rel=1e-12)
    fits = penalty_draws[penalty_draws["arm"] == arm]
    for effect in (-1.0, 0.0, 1.0):
        label = f"{effect:g}"
        estimates = wide[effect].to_numpy()
        assert row[f"bias_at_{label}"] == pytest.approx((estimates - effect).mean(), abs=1e-12)
        assert row[f"sd_at_{label}"] == pytest.approx(estimates.std(ddof=1), rel=1e-12)
        covered = fits.loc[fits["effect"] == effect, "covers"]
        assert row[f"coverage_at_{label}"] == pytest.approx(covered.mean(), abs=1e-12)
    assert row["fits_that_warned"] == int(fits["warned"].sum())


@pytest.mark.tier2
def test_a_fit_covers_where_its_normal_interval_holds_the_effect(
    penalty_draws: pd.DataFrame,
) -> None:
    """The stored flag is the 95% interval of ``double_ml``: estimate ± 1.96 standard errors."""
    draws = penalty_draws
    distance = (draws["theta"] - draws["effect"]).abs() / draws["se"]
    clear = (distance - CRITICAL).abs() > 1e-6

    assert clear.sum() >= len(draws) - 2
    assert (draws["covers"] == (distance <= CRITICAL))[clear].all()


@pytest.mark.tier2
@pytest.mark.parametrize("arm", SAME_MAP)
def test_one_map_for_both_models_multiplies_the_effect_by_exactly_one(
    arm: str, by_effect: pd.DataFrame
) -> None:
    """Add the treatment to the outcome once, and the estimate rises by 1, in every dataset.

    This is the identity of #126: with the same linear map for the outcome and the treatment,
    the part of the outcome that is effect times treatment keeps its ratio in the residuals.
    """
    wide = by_effect.loc[arm]

    assert np.allclose(wide[0.0] - wide[-1.0], 1.0, rtol=0, atol=1e-8)
    assert np.allclose(wide[1.0] - wide[0.0], 1.0, rtol=0, atol=1e-8)


@pytest.mark.tier2
@pytest.mark.parametrize("arm", TWO_PENALTIES)
def test_two_given_penalties_make_the_estimate_a_line_whose_slope_is_not_one(
    arm: str, by_effect: pd.DataFrame
) -> None:
    """The maps do not depend on the outcome, so the two steps are equal; they are below 1."""
    wide = by_effect.loc[arm]
    first, second = wide[0.0] - wide[-1.0], wide[1.0] - wide[0.0]

    assert np.allclose(first, second, rtol=0, atol=1e-8)
    assert (first < 0.95).all()


@pytest.mark.tier2
def test_a_model_that_chooses_its_penalty_does_not_give_a_line(by_effect: pd.DataFrame) -> None:
    """With ``ridge_cv_each`` the two steps differ in most datasets, by more than rounding."""
    wide = by_effect.loc["ridge_cv_each"]
    first, second = wide[0.0] - wide[-1.0], wide[1.0] - wide[0.0]

    assert ((first - second).abs() > 1e-4).mean() > 0.8


@pytest.mark.tier2
def test_the_penalties_that_the_targets_choose_belong_to_the_data(
    penalty_draws: pd.DataFrame,
) -> None:
    """One value for every arm of a dataset and effect, from the grid of the default learner."""
    draws = penalty_draws
    by_data = draws.groupby(["dataset", "effect"])[["outcome_penalty", "treatment_penalty"]]

    assert (by_data.nunique() == 1).all().all()
    assert (draws.groupby("dataset")["treatment_penalty"].nunique() == 1).all()
    grid = penalties.PENALTIES
    for column in ("outcome_penalty", "treatment_penalty"):
        nearest = np.abs(np.log(draws[column].to_numpy()[:, None] / grid[None, :])).min(axis=1)
        assert nearest.max() < 1e-9, column
    X, T, confounded, noise = penalties.draw(REPLAYED_DATASET)
    stored = draws[draws["dataset"] == REPLAYED_DATASET].drop_duplicates("effect")
    assert stored["treatment_penalty"].iloc[0] == pytest.approx(penalties.chosen_penalty(X, T))
    for effect, chosen in zip(stored["effect"], stored["outcome_penalty"], strict=True):
        again = penalties.chosen_penalty(X, effect * T + confounded + noise)
        assert chosen == pytest.approx(again, rel=1e-10)


def replayed(arms: tuple[str, ...], draws: pd.DataFrame) -> None:
    """Fit the arms on the replayed dataset again and compare with the stored fits."""
    keys = ["arm", "effect"]
    again = pd.DataFrame(penalties.run_task((REPLAYED_DATASET, REPLAYED_DATASET + 1, arms)))
    again = again.set_index(keys).sort_index()
    stored = draws[(draws["dataset"] == REPLAYED_DATASET) & draws["arm"].isin(arms)]
    stored = stored.set_index(keys).sort_index()

    assert len(again) == len(stored) == 3 * len(arms)
    assert again.index.equals(stored.index)
    for column in ("theta", "se"):
        assert np.allclose(again[column], stored[column], rtol=1e-9, atol=0), column
    assert (again["covers"] == stored["covers"]).all()
    assert (again["warned"] == stored["warned"]).all()


@pytest.mark.tier2
def test_a_dataset_of_the_penalty_study_replays(penalty_draws: pd.DataFrame) -> None:
    """Dataset 17 with every arm but the lasso, whose fits take most of the time of a run."""
    replayed(tuple(arm for arm in penalties.ARMS if arm != "lasso"), penalty_draws)


@pytest.mark.tier3
def test_the_lasso_of_a_dataset_of_the_penalty_study_replays(penalty_draws: pd.DataFrame) -> None:
    replayed(("lasso",), penalty_draws)


# --------------------------------------------------------------------------- what quotes the figures


@pytest.mark.tier2
def test_the_warnings_of_the_lasso_belong_to_penalties_that_it_does_not_choose() -> None:
    """The treatment of dataset 0 on its first 160 rows: a warning, and a chosen fit that converges."""
    X, T, _, _ = penalties.draw(0)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        lasso = learner_table.get_nuisance_model("lasso").fit(X[:160], T[:160])[-1]
    path = np.sort(lasso.alphas_)[::-1]

    assert any(issubclass(warning.category, ConvergenceWarning) for warning in caught)
    assert len(path) == 100
    assert lasso.alpha_ == pytest.approx(path[2])  # the third largest penalty
    assert lasso.n_iter_ == 2 < lasso.max_iter


@pytest.mark.tier2
def test_the_page_prints_the_tables_of_the_stored_summaries(
    page: str, rolling_summary: pd.DataFrame, penalty_summary: pd.DataFrame
) -> None:
    assert rolling.table(rolling_summary) in page
    assert penalties.table(penalty_summary) in page


@pytest.mark.tier2
def test_the_page_says_of_the_rolling_study_what_its_fits_say(
    page: str,
    rolling_draws: pd.DataFrame,
    rolling_summary: pd.DataFrame,
    rolling_record: dict[str, Any],
) -> None:
    rmse = rolling_summary.set_index(["layout", "learner"])["rmse"]
    forward, two_sided = rolling_record["rule"]["forward"], rolling_record["rule"]["two-sided"]
    new, forest = rmse["forward", NEW], rmse["forward", FOREST]
    times = forward["difference"] / forward["mcse_of_difference"]

    assert said(page, f"an RMSE of {new:.3f} against {forest:.3f} over 700 windows")
    assert said(page, f"| `rolling_default_draws.csv.gz` | {len(rolling_draws):,} fits of a window")
    assert said(page, f"# {len(rolling_draws):,} fits of a window")
    assert said(
        page,
        f'the mean squared error of `"ridge_boosting"` is {forward["mse_ridge_boosting"]:.4f} and '
        f'that of `"random_forest"` is {forward["mse_random_forest"]:.4f}. The difference of '
        f"{forward['difference']:.4f} is {times:.0f} times its paired Monte Carlo error of "
        f"{forward['mcse_of_difference']:.4f}, and the new learner has the smaller error in "
        f"{forward['series_where_ridge_boosting_is_smaller']} of the {forward['series']} series. "
        "The default does not change.",
    )
    assert said(
        page,
        f"an RMSE of {rmse['two-sided', NEW]:.3f} against {rmse['two-sided', FOREST]:.3f}. The "
        f"new learner has the smaller error in "
        f"{two_sided['series_where_ridge_boosting_is_smaller']} of the {two_sided['series']} series.",
    )
    reference = rmse["forward", REFERENCE]
    assert forest < reference < new
    assert said(page, f"Under forward folds its RMSE of {reference:.3f} lies between")
    of_the_rule = rolling_draws["learner"].isin([NEW, FOREST]).sum()
    assert said(page, f"Its {of_the_rule:,} fits of the two learners equal the stored ones")
    assert said(page, f"The stored runs took {rolling_record['wall_seconds']:.0f} and")


@pytest.mark.tier2
def test_the_page_says_of_the_penalty_study_what_its_fits_say(
    page: str,
    penalty_draws: pd.DataFrame,
    penalty_summary: pd.DataFrame,
    penalty_record: dict[str, Any],
) -> None:
    row = penalty_summary.set_index("arm")
    chosen = penalty_record["chosen_ridge_penalties"]
    count = penalties.DATASETS

    assert said(
        page,
        f"the default multiplies the effect by {row.loc[NEW, 'factor']:.2f} and the lasso by "
        f"{row.loc['lasso', 'factor']:.2f}",
    )
    assert said(page, f"| `penalties_apart_draws.csv` | {len(penalty_draws):,} fits:")
    assert said(page, f"# {len(penalty_draws):,} fits")
    assert said(page, f"{penalties.ROWS} rows and {penalties.CONTROLS} standard normal controls")
    assert said(page, f"There are {count} datasets.")
    assert said(
        page,
        f"slope is not 1:** {row.loc['ridge_10_1000', 'factor']:.2f} with the penalties 10 and "
        f"1,000, and {row.loc['ridge_1000_10', 'factor']:.2f} in the other order.",
    )
    assert said(
        page,
        f"the factor is {row.loc[NEW, 'factor']:.2f} for `ridge_boosting`, "
        f"{row.loc['ridge_cv_each', 'factor']:.2f} for `ridge_cv_each` and "
        f"{row.loc['lasso', 'factor']:.2f} for `lasso`.",
    )
    bias = [signed(row.loc[NEW, f"bias_at_{label}"]) for label in ("-1", "0", "1")]
    assert said(page, f"for the default it is {bias[0]} at −1, {bias[1]} at 0 and {bias[2]} at 1.")
    assert chosen["outcome_at_-1"] == penalties.PENALTIES.max()
    assert said(
        page,
        f"the treatment chooses the ridge penalty {chosen['treatment']:.0f} in the median. The "
        f"outcome chooses {chosen['outcome_at_-1']:,.0f} at the effect −1, which is the largest "
        f"penalty of the grid, in {chosen['datasets_with_the_largest_penalty_at_-1']} of the "
        f"{count} datasets; its median is {chosen['outcome_at_0']:.0f} at 0 and "
        f"{chosen['outcome_at_1']:.0f} at 1.",
    )
    assert said(
        page,
        f"{signed(row.loc[NEW, 'shift'])} for the default, {signed(row.loc['lasso', 'shift'])} "
        f"for the lasso, and {signed(row.loc['ridge_100_both', 'shift'])} with the penalty 100 "
        "for both models.",
    )
    plain = row.loc[["ridge", "linear"]]
    assert (plain["shift"].abs() < 2 * plain["shift_mcse"]).all()
    assert said(
        page,
        f"The shift is small, {signed(plain['shift'].iloc[0])} and "
        f"{signed(plain['shift'].iloc[1])}, each within two of its Monte Carlo errors of zero.",
    )
    wider = plain["sd_at_0"] / row.loc[NEW, "sd_at_0"]
    of_spread = plain["mean_se_at_0"] / plain["sd_at_0"]
    assert ((wider > 1.8) & (wider < 2.6)).all()  # "about twice as widely"
    assert said(
        page,
        f"({plain['sd_at_0'].iloc[0]:.2f} and {plain['sd_at_0'].iloc[1]:.2f} against "
        f"{row.loc[NEW, 'sd_at_0']:.2f}), the mean standard error is {of_spread.iloc[0]:.2f} and "
        f"{of_spread.iloc[1]:.2f} of that spread, and the 95% intervals cover in "
        f"{100 * plain['coverage_at_0'].iloc[0]:.0f}% and "
        f"{100 * plain['coverage_at_0'].iloc[1]:.0f}% of the datasets.",
    )
    coverage = row[[f"coverage_at_{label}" for label in ("-1", "0", "1")]]
    assert coverage.to_numpy().max() < 0.75
    assert said(page, "No arm of this study has an interval that covers in three quarters of")
    warned = penalty_draws.groupby("arm")["warned"].sum()
    assert warned["lasso"] == 3 * count == row.loc["lasso", "fits_that_warned"]
    assert warned.drop("lasso").sum() == 0
    assert said(page, f"Each of the {warned['lasso']} fits of `lasso` made scikit-learn warn")
    assert said(page, f"and {penalty_record['wall_seconds']:.0f} seconds on 16 processes")


@pytest.mark.tier2
def test_the_description_of_the_learners_quotes_the_penalty_study(
    penalty_summary: pd.DataFrame,
) -> None:
    """The limit that the decision of 2026-12-24 asks the docstrings to name, with its figures."""
    row = penalty_summary.set_index("arm")
    of_module = inspect.getdoc(learner_table) or ""
    of_class = inspect.getdoc(RidgeThenBoosting) or ""
    plain = row.loc[["ridge", "linear"]]

    assert said(
        of_module,
        f"Measured on {penalties.DATASETS} datasets of {penalties.ROWS} rows and "
        f"{penalties.CONTROLS} controls that all matter a little",
    )
    assert said(
        of_module,
        f"the factor is {row.loc[NEW, 'factor']:.2f} for the default and "
        f"{row.loc['lasso', 'factor']:.2f} for the lasso, and at the effect 0 they leave a bias of "
        f"{row.loc[NEW, 'shift']:.2f} and {row.loc['lasso', 'shift']:.2f}.",
    )
    assert said(
        of_module,
        f"the penalty 100 for both leaves {row.loc['ridge_100_both', 'shift']:.2f}.",
    )
    assert said(
        of_module,
        f'``"ridge"`` and ``"linear"``, which leave {plain["shift"].iloc[0]:.2f} and '
        f"{plain['shift'].iloc[1]:.2f}, are no remedy there: their estimates scatter about twice "
        f"as widely, and their 95% intervals cover in {100 * plain['coverage_at_0'].iloc[0]:.0f}% "
        f"and {100 * plain['coverage_at_0'].iloc[1]:.0f}% of the datasets.",
    )
    assert said(
        of_class,
        f"by {row.loc[NEW, 'factor']:.2f} with {penalties.CONTROLS} controls for "
        f"{penalties.ROWS} rows",
    )


@pytest.mark.tier2
def test_the_changelog_quotes_both_studies(
    rolling_summary: pd.DataFrame, rolling_record: dict[str, Any], penalty_summary: pd.DataFrame
) -> None:
    changelog = (ROOT / "CHANGELOG.md").read_text()
    rmse = rolling_summary.set_index(["layout", "learner"])["rmse"]
    forward = rolling_record["rule"]["forward"]
    row = penalty_summary.set_index("arm")

    assert said(
        changelog,
        f"over 700 windows of 100 series an RMSE of {rmse['forward', NEW]:.3f} against "
        f"{rmse['forward', FOREST]:.3f} for the forest, and the smaller error in "
        f"{forward['series_where_ridge_boosting_is_smaller']} of the {forward['series']} series",
    )
    assert said(
        changelog,
        f"On {penalties.DATASETS} datasets of {penalties.ROWS} rows and {penalties.CONTROLS} "
        f"controls the factor is {row.loc[NEW, 'factor']:.2f} for the default and "
        f"{row.loc['lasso', 'factor']:.2f} for the lasso",
    )
    assert said(
        changelog,
        f"their 95% intervals cover in {100 * row.loc['ridge', 'coverage_at_0']:.0f}% and "
        f"{100 * row.loc['linear', 'coverage_at_0']:.0f}% of the datasets",
    )


@pytest.mark.tier2
def test_the_index_of_audits_quotes_both_studies(
    rolling_summary: pd.DataFrame, rolling_record: dict[str, Any], penalty_summary: pd.DataFrame
) -> None:
    index = (ROOT / "docs/audits/README.md").read_text()
    forward = rolling_summary.set_index(["layout", "learner"]).loc["forward"]
    row = penalty_summary.set_index("arm")

    assert f"({ARCHIVE.name}/README.md)" in index
    assert said(
        index,
        f"on the {rolling_record['rule']['forward']['series']} series of Chapter 6's study of "
        f"rolling windows, the new learner has the larger error (an RMSE of "
        f"{forward.loc[NEW, 'rmse']:.3f} against {forward.loc[FOREST, 'rmse']:.3f} over "
        f"{forward.loc[NEW, 'windows']} windows)",
    )
    assert said(
        index,
        f"with {penalties.CONTROLS} controls for {penalties.ROWS} rows the two penalties that "
        f"they choose apart multiply the effect by {row.loc[NEW, 'factor']:.2f} and "
        f"{row.loc['lasso', 'factor']:.2f}",
    )
    assert said(
        index,
        f"their intervals cover in {100 * row.loc['ridge', 'coverage_at_0']:.0f}% and "
        f"{100 * row.loc['linear', 'coverage_at_0']:.0f}% of the {penalties.DATASETS} datasets",
    )


DEFAULT_CHANGED = {"double_ml", "double_ml_interactive", "TemporalPLRDML", "DynamicGEstimationDML"}
LEARNER_ARGUMENTS = {"model", "model_y", "model_t", "outcome_model", "treatment_model"}


def names_a_changed_learner(source: str) -> bool:
    """Whether a script names "ridge" or "lasso", or calls an estimator without a learner."""
    if re.search(r"""["'](ridge|lasso)["']""", source):
        return True
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            given = {keyword.arg for keyword in node.keywords}
            if node.func.id in DEFAULT_CHANGED and not given & (LEARNER_ARGUMENTS | {None}):
                return True
    return False


@pytest.mark.tier2
def test_the_scripts_that_the_index_leaves_to_the_learners_of_1_1_4_are_there() -> None:
    """The note lists fourteen scripts; each exists and names a learner that 1.2.0 changes."""
    index = (ROOT / "docs/audits/README.md").read_text()
    note = index.split("\n## Scripts written for the learners of 1.1.4\n")[1].split("\n## ")[0]
    listed = []
    for bullet in re.split(r"\n(?=- )", note)[1:]:
        bullet = bullet.split("\n\n")[0]
        folder = re.match(r"- `([^`]+/)`: ", bullet)
        for name in re.findall(r"`([^`]+\.py)`", bullet):
            if name.startswith("scripts/"):
                listed.append(ROOT / name)
            else:
                listed.append(ROOT / "docs/audits" / (folder[1] if folder else "") / name)

    assert said(note, "Fourteen scripts were left as they were written") and len(listed) == 14
    assert len(set(listed)) == 14
    for script in listed:
        assert script.is_file(), script
        assert names_a_changed_learner(script.read_text()), script
    assert not names_a_changed_learner("fit = double_ml(Y, T, X, model='random_forest')")
    assert names_a_changed_learner("fit = TemporalPLRDML(random_state=42).fit(Y, T, X)")
    assert not names_a_changed_learner("fit = double_ml(Y, T, X, **options)")
