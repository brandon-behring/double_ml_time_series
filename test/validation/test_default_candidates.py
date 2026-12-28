"""Check the two measurements of 2026-12-27 against the estimator, known answers and themselves.

The measurements are exploratory and fix no default. Their tables go to the owner as the ground
of two decisions (#54 and #81), so what the archive claims is checked here in five ways.

1. The intervals of both drivers are those of ``TemporalPLRDML``, and every adjusted standard
   error follows its formula, which is written out here.
2. The stored files are the ones that the runs wrote, by their hashes, and the drivers are the
   texts that made them. Fits of every cell and of every design replay. A stored fit that is
   changed together with every hash is noticed for certain only if it is one of the replayed fits.
3. ``tables.py`` computes every figure of the page from the stored fits by code of its own. Its
   figures agree with the summaries that the drivers stored at the runs.
4. Every table of the page is read back cell by cell, by the names of its columns, and compared
   with figures that this file computes itself or reads from the drivers' summaries.
5. The page is its template filled in, and the template is the reviewed text, by its hash. The
   statements of the text that the last section of this file names are checked against the
   stored figures. A sentence that is added to the text is covered by the hash alone.
"""

from __future__ import annotations

import doctest
import hashlib
import importlib
import inspect
import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scipy.stats import t as student_t
from sklearn.linear_model import Ridge
from temporalcv import newey_west_se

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
CRITICAL = 1.959963984540054  # the 97.5% point of the standard normal distribution
NEW, RIDGE, FOREST = "ridge_boosting", "ridge_1_1_4", "forest_1_1_4"

# SHA-256 of every file that a run wrote.
STORED = {
    "interval_draws.csv.gz": "07098dbbad369745e2eec2da80f9c6a582707a23fe17e6e60e400ad24859d428",
    "interval_summary.csv": "1c385ad9369fc34390ac54d95bdafd6a72dd80f44b789290b04d728cc8c89ea8",
    "interval_references.csv": "aa055bc63f4640ede360aa6ee50bc47d4b5a201be88b67afe2739da64390e06a",
    "interval_run.json": "2730811023a5b0e5f78803f3dd23314bc5441c80246a2fb8f36e600e5819db3d",
    "few_rows_draws.csv.gz": "34868ad1d0a99c8e5968d21112b5041736743687c300f1a67d7fcde76036a704",
    "few_rows_summary.csv": "39b24cbc2cc74b2f3cb6cc5bd9fcdeb17b6ea88bb5334c9c306b1866191359d8",
    "few_rows_thresholds.csv": "9c41f59efcea844dded0ce2e57760a0be536be65d757d96ff4832a7a861805c4",
    "few_rows_run.json": "d5016758cc1f56a226745bce266fbf168cc50fda20e25f452175ad91f3967064",
}
# SHA-256 of the two drivers as they were at their runs, and of the reviewed text of the page.
TEXTS = {
    "interval_candidates.py": "08a6d68285c1379e89602d01d438854309e46595dcce8bac4bba4b58780d6529",
    "few_treated_rows.py": "d0e053e6d33444d6bf3377225bb2dd3176e68cbf6c66ebf43c8cf0d481b59c72",
    "README.template.md": "000792277c5c5bac0d2583e5557f570658dfd5e59cd67f8c2c41fa469dbf5ed7",
}

# What the names of the page stand for, stated here a second time.
CELLS = {
    "white errors": "white",
    "errors at 0.8": "ar80",
    "errors at 0.95": "ar95",
    "errors and controls at 0.95": "ar95_controls95",
}
EVERY_CELL = [("white", 500), ("ar80", 500)]
EVERY_CELL += [(cell, n) for cell in ("ar95", "ar95_controls95") for n in (200, 500, 1000)]
PERSISTENT_CELLS = EVERY_CELL[2:]
CONTROLS = {"current": "current", "+ lag of T": "treatment_lag", "+ lags of Y, T, X": "all_lags"}
FOLDS = {
    "forward": "time_series_split",
    "two-sided": "two_sided",
    "two-sided, no gap": "two_sided_gap0",
}
DEFAULT_ARM = ("treatment_lag", "time_series_split", NEW, "se")
CANDIDATES = {
    "Prewhitened interval": ("treatment_lag", "time_series_split", NEW, "se_prewhitened"),
    "Two-sided folds": ("treatment_lag", "two_sided", NEW, "se"),
    "Two-sided folds, prewhitened": ("treatment_lag", "two_sided", NEW, "se_prewhitened"),
    "Lags of Y and X": ("all_lags", "time_series_split", NEW, "se"),
    "Lags of Y and X, prewhitened": ("all_lags", "time_series_split", NEW, "se_prewhitened"),
    "Lags of Y and X, two-sided folds": ("all_lags", "two_sided", NEW, "se"),
    "Lags of Y and X, two-sided folds, prewhitened": (
        "all_lags",
        "two_sided",
        NEW,
        "se_prewhitened",
    ),
}
LEARNER_ROWS = {
    "Default arm, default interval: against the forest": (
        DEFAULT_ARM,
        ("treatment_lag", "time_series_split", FOREST, "se"),
    ),
    "Default arm, prewhitened: against the forest": (
        ("treatment_lag", "time_series_split", NEW, "se_prewhitened"),
        ("treatment_lag", "time_series_split", FOREST, "se_prewhitened"),
    ),
    "Default arm, default interval: against the ridge": (
        DEFAULT_ARM,
        ("treatment_lag", "time_series_split", RIDGE, "se"),
    ),
    "Lags of Y and X, two-sided folds: against the ridge": (
        ("all_lags", "two_sided", NEW, "se"),
        ("all_lags", "two_sided", RIDGE, "se"),
    ),
}
REVIEW_DESIGNS = {
    "errors at 0.8": "A_complete_rho80",
    "errors at 0.95": "E_complete_rho95",
    "errors and controls at 0.95": "E2_complete_rho95_x95",
}
REVIEW_LAYOUTS = {
    "Forward, %": "forward_gap0",
    "Forward, first half only trains, %": "forward_second_half",
    "Two-sided, %": "two_sided_gap0",
    "Two-sided, gap 2, %": "two_sided_gap2",
    "Two-sided, gap 2, scored where forward folds score, %": "two_sided_gap2_forward_rows",
}
LEARNER_NAMES = {"default learner of 1.2.0": NEW, "ridge of 1.1.4": RIDGE}
DESIGNS = {
    "one treated row": "one_treated_row",
    "last 2 rows": "switch_at_398",
    "3 single rows": "three_treated_rows",
    "switch at row 71": "switch_at_71",
    "switch at row 200": "switch_at_200",
    "5 single rows": "pulses_5",
    "10 single rows": "pulses_10",
    "20 single rows": "pulses_20",
    "50 single rows": "pulses_50",
    "last 5 rows": "late_switch_5",
    "last 10 rows": "late_switch_10",
    "last 20 rows": "late_switch_20",
    "last 50 rows": "late_switch_50",
    "continuous treatment": "continuous",
    "last 10 rows, errors at 0.8": "late_switch_10_ar80",
    "10 single rows, errors at 0.8": "pulses_10_ar80",
    "switch at row 200, errors at 0.8": "switch_at_200_ar80",
    "continuous treatment, errors at 0.8": "continuous_ar80",
}
WHITE = list(DESIGNS.values())[:14]
PERSISTENT = list(DESIGNS.values())[14:]
ISSUE = WHITE[:5]
SIGNALS = {
    "count": "count_raw",
    "centred count": "count_centred",
    "rows off the mode": "rows_off_mode",
}
# The name of each interval on the page, and its name in the driver of measurement B.
INTERVALS = {
    "default": "default",
    "prewhitened": "prewhitened",
    "no lags": "lag0",
    "floor": "larger",
    "hc2 normal, lags": "hc2_normal",
    "hc2 t, lags": "hc2_t",
    "hc3 normal, lags": "hc3_normal",
    "hc3 t, lags": "hc3_t",
    "hc2 normal, no lags": "hc2_lag0_normal",
    "hc2 t, no lags": "hc2_lag0_t",
    "hc3 normal, no lags": "hc3_lag0_normal",
    "hc3 t, no lags": "hc3_lag0_t",
    "hc2 t, floor": "hc2_larger_t",
    "hc3 t, floor": "hc3_larger_t",
    "hc2 t, floor, prewhitened": "hc2_larger_prewhitened_t",
}


# ---------------------------------------------------------------------------------------------
# What this file computes itself
# ---------------------------------------------------------------------------------------------


def sha256(path: Path) -> str:
    """The SHA-256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exact_percent(count: float, of: int, decimals: int) -> str:
    """A count as a percentage of ``of``, by whole numbers: 311 of 400 is ``77.75``."""
    whole_count = round(count)
    assert abs(count - whole_count) < 1e-6, f"{count} is not a count"
    scaled, rest = divmod(whole_count * 100 * 10**decimals, of)
    assert rest == 0, f"{whole_count} of {of} needs more than {decimals} decimals"
    whole, part = divmod(scaled, 10**decimals)
    return f"{whole}.{part:0{decimals}d}" if decimals else str(whole)


def rows_of(block: str) -> tuple[list[str], list[list[str]]]:
    """Header and rows of a printed table."""
    lines = block.splitlines()
    assert set(lines[1]) <= set("|-:"), lines[1]
    cells = [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]
    assert len({len(row) for row in cells}) == 1, "a row with another number of cells"
    return cells[0], cells[2:]


def printed(text: str, value: float, decimals: int) -> bool:
    """Whether a printed number is ``value`` rounded to ``decimals``, a tie going either way."""
    return abs(float(text) - value) <= 0.5 * 10**-decimals + 1e-9


def span(text: str) -> tuple[str, str]:
    """Both ends of a printed range such as ``+0.4 to +4.1``."""
    low, high = text.split(" to ")
    return low.rstrip("%"), high.rstrip("%")


def said(page: str, sentence: str) -> bool:
    """Whether the page holds a sentence, whatever its line breaks."""
    return " ".join(sentence.split()) in " ".join(page.split())


def listed(names: list[str]) -> str:
    """Some names as the page writes a list of them."""
    quoted = [f'"{name}"' for name in names]
    if len(quoted) < 2:
        return quoted[0] if quoted else "none"
    return ", ".join(quoted[:-1]) + " and " + quoted[-1]


def bartlett(series: np.ndarray, lags: int) -> float:
    """Newey-West standard error of a mean: Bartlett weights on the centred series."""
    centred = series - series.mean()
    total = float(centred @ centred)
    for distance in range(1, lags + 1):
        weight = 1 - distance / (lags + 1)
        total += 2 * weight * float(centred[distance:] @ centred[:-distance])
    return math.sqrt(total) / len(series)


def sign_test(gained: int, lost: int) -> float:
    """Exact two-sided p-value: twice the chance of so few on the rarer side of fair coins."""
    tosses = gained + lost
    if tosses == 0:
        return 1.0
    tail = sum(math.comb(tosses, few) for few in range(min(gained, lost) + 1))
    return min(1.0, 2 * tail / 2**tosses)


def same_p(text: str, p: float) -> bool:
    """Whether a printed p-value is ``p`` with three decimals."""
    return p < 0.0005 if text == "<0.001" else abs(float(text) - p) <= 0.0005 + 1e-12


def rank_correlation(first: pd.Series, second: pd.Series) -> float:
    """Spearman's rank correlation: the correlation of the ranks, ties sharing a rank."""
    return float(np.corrcoef(first.rank(), second.rank())[0, 1])


def covers(fits: pd.DataFrame, column: str = "se") -> np.ndarray:
    """Whether the interval of each fit of an arm holds the slope 2, in the order of the series."""
    return (fits["theta"] - 2.0).abs().to_numpy() <= CRITICAL * fits[column].to_numpy()


def compared(
    arms: dict[tuple[Any, ...], pd.DataFrame],
    first: tuple[str, str, str, str],
    second: tuple[str, str, str, str],
    cells: list[tuple[str, int]],
) -> dict[str, Any]:
    """One interval against another over some cells: what a row of a comparison table states."""
    coverage, gains, errors, ps = [], [], [], []
    for cell in cells:
        one = covers(arms[(*cell, *first[:3])], first[3])
        other = covers(arms[(*cell, *second[:3])], second[3])
        difference = one.astype(float) - other.astype(float)
        coverage.append(100 * float(one.mean()))
        gains.append(100 * float(difference.mean()))
        errors.append(100 * float(difference.std(ddof=1)) / math.sqrt(len(difference)))
        ps.append(sign_test(int((one & ~other).sum()), int((~one & other).sum())))
    pooled_error = math.sqrt(sum(error**2 for error in errors)) / len(errors)
    return {
        "coverage": coverage,
        "gains": gains,
        "mean": sum(gains) / len(gains),
        "error": pooled_error,
        "ps": ps,
    }


def halfwidths(fits: pd.DataFrame) -> dict[str, np.ndarray]:
    """Half the width of each interval of measurement B, by its name on the page.

    This is the third statement of what the names mean, beside the driver's and the tables'.
    ``lags`` means the kernel's lags, ``no lags`` none, and ``floor`` the wider of the two. The
    t value has the degrees of freedom of the adjustment, also where the error is prewhitened.
    """
    half = {
        "default": CRITICAL * fits["se"].to_numpy(),
        "prewhitened": CRITICAL * fits["se_prewhitened"].to_numpy(),
        "no lags": CRITICAL * fits["se_lag0"].to_numpy(),
    }
    half["floor"] = np.maximum(half["default"], half["no lags"])
    for label in ("hc2", "hc3"):
        t_value = student_t.ppf(0.975, fits[f"dof_{label}"].to_numpy())
        with_lags, without = fits[f"se_{label}"].to_numpy(), fits[f"se_{label}_lag0"].to_numpy()
        half[f"{label} normal, lags"] = CRITICAL * with_lags
        half[f"{label} t, lags"] = t_value * with_lags
        half[f"{label} normal, no lags"] = CRITICAL * without
        half[f"{label} t, no lags"] = t_value * without
        half[f"{label} t, floor"] = np.maximum(t_value * with_lags, t_value * without)
    t_value = student_t.ppf(0.975, fits["dof_hc2"].to_numpy())
    whitened = t_value * fits["se_hc2_prewhitened"].to_numpy()
    half["hc2 t, floor, prewhitened"] = np.maximum(whitened, half["hc2 t, no lags"])
    return half


@pytest.fixture(scope="module")
def interval_draws() -> pd.DataFrame:
    """Every fit of measurement A, as stored."""
    return pd.read_csv(ARCHIVE / "interval_draws.csv.gz")


@pytest.fixture(scope="module")
def arms(interval_draws: pd.DataFrame) -> dict[tuple[Any, ...], pd.DataFrame]:
    """The stored fits of each arm of each cell of measurement A, in the order of the series."""
    keys = ["cell", "n", "controls", "folds", "learner"]
    return {key: group.sort_values("replicate") for key, group in interval_draws.groupby(keys)}


@pytest.fixture(scope="module")
def few_rows_draws() -> pd.DataFrame:
    """Every fit of measurement B, as stored."""
    return pd.read_csv(ARCHIVE / "few_rows_draws.csv.gz")


@pytest.fixture(scope="module")
def summary_a() -> pd.DataFrame:
    """The summary of measurement A that its driver stored at the run."""
    return pd.read_csv(ARCHIVE / "interval_summary.csv")


@pytest.fixture(scope="module")
def summary_b() -> pd.DataFrame:
    """The summary of measurement B that its driver stored at the run."""
    return pd.read_csv(ARCHIVE / "few_rows_summary.csv")


@pytest.fixture(scope="module")
def thresholds_b() -> pd.DataFrame:
    """What each threshold leaves, as the driver of measurement B stored it."""
    stored = pd.read_csv(ARCHIVE / "few_rows_thresholds.csv", keep_default_na=False)
    stored["lowest_coverage"] = pd.to_numeric(stored["lowest_coverage"])
    return stored


@pytest.fixture(scope="module")
def record_a() -> dict[str, Any]:
    """The record of the run of measurement A."""
    return json.loads((ARCHIVE / "interval_run.json").read_text())


@pytest.fixture(scope="module")
def record_b() -> dict[str, Any]:
    """The record of the run of measurement B."""
    return json.loads((ARCHIVE / "few_rows_run.json").read_text())


@pytest.fixture(scope="module")
def review() -> pd.DataFrame:
    """The stored summary of the mathematical review of 2026-11-22."""
    return pd.read_csv(interval.REVIEW.parent / "summary.csv")


@pytest.fixture(scope="module")
def page() -> str:
    """The README of the archive."""
    return (ARCHIVE / "README.md").read_text()


@pytest.fixture(scope="module")
def blocks() -> dict[str, str]:
    """Every table of the page, as ``tables.py`` computes it."""
    return tables.all_tables()


def of_design(summary_b: pd.DataFrame, learner: str, seeds: str) -> pd.DataFrame:
    """The stored rows of one learner and set of seeds of measurement B, by design."""
    chosen = summary_b[(summary_b["learner"] == learner) & (summary_b["set"] == seeds)]
    return chosen.set_index("design")


def stored_coverage(rows: pd.DataFrame, name: str) -> pd.Series:
    """The coverage of one interval of the driver, in a share of 400 fits that all have it."""
    label = "" if name == "default" else f"_{name}"
    if name not in ("default", "lag0"):
        assert (rows[f"no_interval{label}"] == 0).all(), "a fit without this interval"
    return rows[f"coverage{label}"]


# ---------------------------------------------------------------------------------------------
# The files: what the runs wrote, and the texts that must not change unnoticed
# ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", STORED)
def test_a_stored_file_is_the_one_that_its_run_wrote(name: str) -> None:
    """E.g. one stored estimate changed by hand changes the hash of ``interval_draws.csv.gz``."""
    assert sha256(ARCHIVE / name) == STORED[name]


@pytest.mark.parametrize("name", TEXTS)
def test_a_driver_and_the_text_of_the_page_are_the_reviewed_ones(name: str) -> None:
    """A driver is the text that made the stored fits, and the page's text is the reviewed one.

    Whoever changes a driver runs it again. Whoever changes the text of the page reads the
    tests of its statements, at the end of this file, again. Then the hash here changes.
    """
    assert sha256(ARCHIVE / name) == TEXTS[name]


def test_the_record_of_measurement_b_names_its_driver_and_the_files_that_it_wrote(
    record_b: dict[str, Any],
) -> None:
    """The run stored the hash of its driver and of each file, e.g. of the 28,800 fits."""
    written = ("few_rows_draws.csv.gz", "few_rows_summary.csv", "few_rows_thresholds.csv")

    assert record_b["driver_sha256"] == TEXTS["few_treated_rows.py"]
    assert record_b["sha256"] == {name: STORED[name] for name in written}


def test_the_folder_holds_the_files_that_the_page_lists_and_no_other(page: str) -> None:
    """The table of files names every file of the folder but the page itself."""
    listed_files = set(re.findall(r"^\| `([^`]+)` \|", page, flags=re.MULTILINE))
    present = {path.name for path in ARCHIVE.iterdir() if path.is_file()}

    assert present == listed_files | {"README.md"}
    assert listed_files == set(STORED) | set(TEXTS) | {"tables.py"}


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
    arms_of_the_driver = interval.arms()
    crossed = {(controls, folds, name) for controls, folds, _, _, name in arms_of_the_driver}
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
    assert len(arms_of_the_driver) == len(crossed) == 14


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


def test_the_arm_called_the_default_one_keeps_every_default_of_the_estimator() -> None:
    """One lag of the treatment, forward folds, five of them, no gap, the default learner."""
    defaults = {
        name: parameter.default
        for name, parameter in inspect.signature(TemporalPLRDML).parameters.items()
    }
    controls, folds = tables.DEFAULT_ARM

    assert (controls, folds, NEW, "default") == tables.BASELINE
    assert (controls, folds) == DEFAULT_ARM[:2]
    assert interval.CONTROLS[controls][:2] == ("current", defaults["n_lags"])
    assert defaults["n_lags"] == 1
    assert folds == defaults["cv_strategy"]
    assert interval.FOLDS == defaults["n_splits"] == 5
    assert (defaults["gap"], defaults["hac_bandwidth"], defaults["hac_prewhiten"]) == (
        0,
        None,
        False,
    )
    assert defaults["model_y"] == defaults["model_t"] == tables.NEW == NEW
    assert defaults["random_state"] is None, "the page says that the fits pass 0 instead"
    gaps = {(cv, gap) for c, f, cv, gap, _ in interval.arms() if (c, f) == (controls, folds)}
    assert gaps == {("time_series_split", 0)}


# ---------------------------------------------------------------------------------------------
# Measurement B: the default interval, the signals and the adjusted intervals
# ---------------------------------------------------------------------------------------------


def direct_fit(design: str, name: str, seed: int, **options: Any) -> Any:
    """The estimator called on a draw of measurement B as the driver calls it."""
    y, t, x = few_rows.draw(design, seed)
    spec = few_rows.learner(name)
    model = TemporalPLRDML(n_lags=0, model_y=spec, model_t=spec, random_state=0, **options)
    return model.fit(y, t, x)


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


@pytest.mark.parametrize("name", few_rows.LEARNERS)
@pytest.mark.parametrize("design", ["late_switch_10", "pulses_20", "continuous_ar80"])
def test_every_standard_error_of_a_fit_follows_its_formula(design: str, name: str) -> None:
    """Each one is computed here from the estimator's residual and scores, with sums written out.

    E.g. ``se_hc2_lag0`` is the root of the sum of squares of the centred ``scores / sqrt(1 - h)``
    over the number of scored rows. The six lags are those of the estimator's own interval.
    """
    row = few_rows.fit_one(design, name, 11)
    direct = direct_fit(design, name, 11)
    v, scores = direct.T_residual, direct.influence_scores
    rest = 1.0 - v**2 / float(v @ v)

    assert direct.hac_bandwidth == 6
    by_hand = {
        "se": bartlett(scores, 6),
        "se_lag0": bartlett(scores, 0),
        "se_hc2": bartlett(scores / np.sqrt(rest), 6),
        "se_hc2_lag0": bartlett(scores / np.sqrt(rest), 0),
        "se_hc3": bartlett(scores / rest, 6),
        "se_hc3_lag0": bartlett(scores / rest, 0),
    }
    for column, value in by_hand.items():
        assert row[column] == pytest.approx(value, rel=1e-10), column
    assert row["se_prewhitened"] == pytest.approx(
        direct_fit(design, name, 11, hac_prewhiten=True).se, rel=SAME
    )
    whitened = newey_west_se(scores / np.sqrt(rest), bandwidth="auto", prewhiten=True)
    assert row["se_hc2_prewhitened"] == pytest.approx(float(whitened.se), rel=SAME)
    assert row["dof_hc2"] == pytest.approx(few_rows.degrees_of_freedom(v, 0.5), rel=SAME)
    assert row["dof_hc3"] == pytest.approx(few_rows.degrees_of_freedom(v, 1.0), rel=SAME)
    assert row["largest_leverage"] == pytest.approx(1.0 - rest.min(), rel=1e-10)
    assert row["n_scored"] == len(v) == 330


def test_the_ridge_of_1_1_4_is_the_learner_of_the_issue() -> None:
    """The object that stands for the named ridge of 1.1.4 is ``Ridge(alpha=1.0)`` as given."""
    learner = few_rows.learner("ridge_1_1_4")
    assert isinstance(learner, Ridge)
    assert learner.get_params() == Ridge(alpha=1.0).get_params()
    assert interval.learner("ridge_1_1_4").get_params() == learner.get_params()
    assert few_rows.learner("ridge_boosting") == interval.learner("ridge_boosting") == NEW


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
    """``pulses_k`` treats the ``k`` rows of ``pulse_rows`` and ``late_switch_k`` the last ``k``."""
    for k in few_rows.COUNTS:
        for layout in ("pulses", "late_switch"):
            rows = np.flatnonzero(few_rows.draw(f"{layout}_{k}", 0)[1])
            assert len(rows) == k
            assert rows.min() >= few_rows.FIRST_SCORED_ROW
        single = np.flatnonzero(few_rows.draw(f"pulses_{k}", 0)[1])
        assert single.tolist() == few_rows.pulse_rows(k).tolist()
        assert np.diff(single).min() > 1, "single rows, not neighbours"
        late = np.flatnonzero(few_rows.draw(f"late_switch_{k}", 0)[1])
        assert late.tolist() == list(range(400 - k, 400))
    assert few_rows.pulse_rows(5).tolist() == [125, 180, 234, 289, 344]


def test_a_persistent_design_has_the_pattern_and_the_innovations_of_its_white_twin() -> None:
    """Only the outcome's error differs: an autoregression at 0.8 of the same innovations."""
    rng = np.random.default_rng(9)
    x = rng.standard_normal((400, 2))
    innovations = rng.standard_normal(400)
    error = np.empty(400)
    error[0] = innovations[0]
    for row in range(1, 400):
        error[row] = 0.8 * error[row - 1] + 0.6 * innovations[row]

    y, t, drawn_x = few_rows.draw("late_switch_10_ar80", 9)
    white_y, white_t, _ = few_rows.draw("late_switch_10", 9)

    np.testing.assert_array_equal(t, white_t)
    np.testing.assert_array_equal(drawn_x, x)
    np.testing.assert_array_equal(white_y, 2.0 * t + x[:, 1] + innovations)
    np.testing.assert_allclose(y, 2.0 * t + x[:, 1] + error, rtol=0, atol=1e-12)
    twins = ("late_switch_10", "pulses_10", "switch_at_200", "continuous")
    assert few_rows.PERSISTENT_DESIGNS == tuple(f"{twin}_ar80" for twin in twins)
    assert few_rows.PERSISTENCE == 0.8
    for twin in twins:
        np.testing.assert_array_equal(
            few_rows.draw(f"{twin}_ar80", 9)[1], few_rows.draw(twin, 9)[1]
        )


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
    differ from the commonest value. A continuous treatment has no value twice."""
    row = few_rows.fit_one("switch_at_398", "ridge_1_1_4", 1)

    assert row["count_raw"] == pytest.approx(2.0, rel=SAME)
    assert row["count_centred"] == pytest.approx(2.0, rel=0.02)
    assert row["rows_off_mode"] == 2
    assert row["largest_leverage"] == pytest.approx(0.5, rel=SAME)
    continuous = few_rows.fit_one("continuous", "ridge_1_1_4", 1)
    assert continuous["rows_off_mode"] == continuous["n_scored"] - 1 == 329
    assert few_rows.fit_one("switch_at_71", "ridge_1_1_4", 1)["rows_off_mode"] == 1


def test_a_threshold_keeps_a_fit_at_the_threshold_and_a_design_that_is_half_above() -> None:
    """The rules of "no interval below a threshold", on fits made up for the purpose.

    At the threshold 5 two of the four fits of ``pulses_5`` keep their interval, with signals
    of exactly 5. That is at least half, so the design is not below. Of those two fits one
    covers, so its coverage is 0.5, whatever the two fits without an interval do. One of the
    four fits of ``pulses_10`` keeps its interval, so that design is below. The driver and the
    tables apply the same rules.
    """
    designs = ["pulses_5"] * 4 + ["pulses_10"] * 4 + ["continuous"] * 4
    one = {"se_lag0": 1.0, "se_hc2": 1.0, "se_hc2_lag0": 1.0, "se_hc3": 1.0, "se_hc3_lag0": 1.0}
    one |= {"dof_hc2": 5.0, "dof_hc3": 5.0, "se_prewhitened": 1.0, "se_hc2_prewhitened": 1.0}
    draws = pd.DataFrame(
        {
            "design": designs,
            "learner": "l",
            "seed": [0, 1, 2, 3] * 3,
            "theta": [2.0, 9.0, 2.0, 2.0] * 3,
            "se": [1.0] * 8 + [9.0] * 4,
            "count_raw": [5.0, 5.0, 4.0, 4.0, 5.0, 4.0, 4.0, 4.0, 50.0, 50.0, 50.0, 50.0],
            "count_centred": 50.0,
            "rows_off_mode": 50,
            **one,
        }
    )
    expected = {
        5: ("pulses_10", 2, 2, 0.5, "pulses_5"),
        10: ("pulses_5 pulses_10", 1, 0, 1.0, "continuous"),
    }
    columns = ["designs_below", "designs_above", "designs_split", "lowest_coverage"]
    columns.append("lowest_design")

    by_driver = few_rows.thresholds(draws).set_index(["signal", "threshold", "interval"])
    by_tables = tables.threshold_rows(draws, "l", "first")
    by_tables = by_tables.set_index(["signal", "threshold", "interval"])

    for threshold, answer in expected.items():
        key = ("count_raw", threshold, "default")
        assert tuple(by_driver.loc[key, columns]) == answer, threshold
        assert tuple(by_tables.loc[key, columns]) == answer, threshold
    # A signal that is above every threshold: all four fits count, and three of them cover.
    never = ("count_centred", 30, "default")
    assert tuple(by_driver.loc[never, columns]) == ("", 3, 0, 0.75, "pulses_5")
    assert tuple(by_tables.loc[never, columns]) == ("", 3, 0, 0.75, "pulses_5")


def test_the_warning_that_a_fit_records_is_the_estimators_own() -> None:
    """``warned`` is true where ``TemporalPLRDML`` says that a nuisance fit is poor."""
    y, t, x = few_rows.draw("switch_at_71", 0)

    with pytest.warns(RuntimeWarning, match=few_rows.POOR_NUISANCE) as caught:
        TemporalPLRDML(n_lags=0, model_y=Ridge(alpha=1.0), model_t=Ridge(alpha=1.0)).fit(y, t, x)

    assert any("R² is below -0.25" in str(warning.message) for warning in caught)
    assert few_rows.fit_one("switch_at_71", "ridge_1_1_4", 0)["warned"] is True
    assert few_rows.fit_one("pulses_10", "ridge_1_1_4", 0)["warned"] is False


@pytest.mark.parametrize("name", few_rows.LEARNERS)
def test_where_the_last_rows_are_treated_the_treatment_residual_is_the_treatment(
    name: str,
) -> None:
    """Every training block is untreated, so the learner of the treatment predicts 0.

    The scores are then zero off the treated rows and sum to zero, which is why their products
    at the lags are negative on average.
    """
    _, t, _ = few_rows.draw("late_switch_10", 4)
    fit = direct_fit("late_switch_10", name, 4)
    scored = t[fit.dropped_initial_rows :]

    assert fit.dropped_initial_rows == few_rows.FIRST_SCORED_ROW == 70
    np.testing.assert_allclose(fit.T_residual, scored, rtol=0, atol=1e-12)
    assert np.abs(fit.influence_scores[scored == 0]).max() < 1e-9
    assert abs(fit.influence_scores.sum()) < 1e-9
    assert np.abs(fit.influence_scores[scored == 1]).min() > 1e-3


def test_two_derivations_of_the_kernels_share_agree_and_a_simulation_gives_it() -> None:
    """The closed form of the driver, the matrix form of the tables, and 40,000 draws.

    E.g. five neighbours and six lags: the expected kernel sum is 0.286 of the one without lags.
    """
    for k in range(2, 61):
        for lags in range(11):
            closed, matrix = few_rows.kernel_share(k, lags), tables.expected_share(k, lags)
            assert closed == pytest.approx(matrix, rel=1e-12), (k, lags)

    rng = np.random.default_rng(81)
    for k in (2, 5, 10, 20, 50):
        errors = rng.standard_normal((40_000, k))
        scores = errors - errors.mean(axis=1, keepdims=True)
        without = (scores**2).sum(axis=1)
        kernel = without.copy()
        for distance in range(1, min(6, k - 1) + 1):
            products = (scores[:, distance:] * scores[:, :-distance]).sum(axis=1)
            kernel += 2 * (1 - distance / 7) * products
        assert kernel.mean() / without.mean() == pytest.approx(
            few_rows.kernel_share(k, 6), abs=0.01
        )
    assert tables.kernel_lags(330) == 6


# ---------------------------------------------------------------------------------------------
# The archive: the stored figures follow from the stored fits, and the fits replay
# ---------------------------------------------------------------------------------------------


def test_measurement_a_holds_a_thousand_series_of_every_cell_in_every_arm(
    interval_draws: pd.DataFrame,
) -> None:
    """Eight cells, 14 arms, 1,000 series each: 112,000 fits, none missing and none twice."""
    cells = [(cell, n) for cell, (_, sizes) in interval.CELLS.items() for n in sizes]
    keys = ["cell", "n", "controls", "folds", "gap", "learner"]
    counts = interval_draws.groupby(keys)["replicate"].agg(["size", "nunique", "min", "max"])

    assert cells == EVERY_CELL
    assert len(interval_draws) == len(cells) * len(interval.arms()) * interval.SERIES == 112_000
    assert (counts == [interval.SERIES, interval.SERIES, 0, interval.SERIES - 1]).all().all()
    assert set(counts.index) == {
        (cell, n, controls, folds, gap, name)
        for cell, n in cells
        for controls, folds, _, gap, name in interval.arms()
    }


def test_the_stored_summary_of_measurement_a_is_the_summary_of_its_draws(
    interval_draws: pd.DataFrame, summary_a: pd.DataFrame, page: str
) -> None:
    """E.g. the stored coverage of an arm is the share of its 1,000 stored fits that cover 2.

    The driver summarized the fits before it rounded them for storage, so the two agree to the
    rounding: the page says to five significant digits here and to eight in measurement B.
    """
    pd.testing.assert_frame_equal(
        interval.summarize(interval_draws), summary_a, check_dtype=False, rtol=1e-5, atol=1e-9
    )
    assert said(page, "Each driver summarized its fits before it stored them with ten significant")
    assert said(page, "to five significant digits in measurement A, whose summary keeps six")
    assert said(page, "and to eight in measurement B.")


def test_the_tables_compute_the_summary_of_measurement_a_as_its_driver_stored_it(
    interval_draws: pd.DataFrame, summary_a: pd.DataFrame
) -> None:
    """Two computations from the same fits: one by ``tables.py``, one by the driver at the run."""
    keys = ["cell", "n", "controls", "folds", "learner"]
    stored = summary_a.rename(columns=lambda name: name if name in keys else f"stored_{name}")
    both = tables.arm_summary(interval_draws).merge(stored, on=keys, validate="one_to_one")
    columns = ("series", "n_scored", "bias", "bias_mcse", "sd", "se_over_sd", "coverage")
    columns += ("coverage_prewhitened", "score_acf1")

    assert len(both) == len(summary_a) == 8 * 14
    for column in columns:
        np.testing.assert_allclose(
            both[column], both[f"stored_{column}"], rtol=1e-5, atol=1e-9, err_msg=column
        )


def test_the_rows_that_repeat_the_review_agree_with_it(summary_a: pd.DataFrame) -> None:
    """All 18 reference rows are there, as the driver computes them, and none is 3 errors off."""
    stored = pd.read_csv(ARCHIVE / "interval_references.csv")
    again = interval.compare_with_review(summary_a)

    pd.testing.assert_frame_equal(again, stored, check_dtype=False, rtol=1e-5)
    assert len(stored) == len(interval.REFERENCES) == 18
    assert float(stored["z"].abs().max()) < 3


def test_the_reference_figures_are_those_of_the_reviews_stored_summary(
    review: pd.DataFrame,
) -> None:
    """E.g. 64.15% is ``coverage_nw`` of ``refute_f4`` at 0.95 with 500 rows, fitted nuisances."""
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


@pytest.mark.parametrize(("cell", "n"), EVERY_CELL)
def test_a_series_of_every_cell_of_measurement_a_replays(
    cell: str, n: int, interval_draws: pd.DataFrame, tmp_path: Path
) -> None:
    """The driver fits series 517 of a cell again, in all 14 arms, and gets the stored rows."""
    (tmp_path / "parts").mkdir()
    name = interval.run_task((cell, n, 517, 518, str(tmp_path)))
    again = pd.read_csv(tmp_path / "parts" / name)
    chosen = (interval_draws["cell"] == cell) & (interval_draws["n"] == n)
    stored = interval_draws[chosen & (interval_draws["replicate"] == 517)].reset_index(drop=True)

    assert len(again) == len(stored) == len(interval.arms()) == 14
    pd.testing.assert_frame_equal(
        again[stored.columns], stored, check_dtype=False, rtol=1e-6, atol=1e-9
    )


def test_measurement_b_holds_eight_hundred_fits_of_every_design_with_both_learners(
    few_rows_draws: pd.DataFrame,
) -> None:
    """18 designs, two learners and the seeds 0 to 799: 28,800 fits, each scoring 330 rows."""
    counts = few_rows_draws.groupby(["design", "learner"])["seed"].agg(
        ["size", "nunique", "min", "max"]
    )
    seeds = 2 * few_rows.DRAWS

    assert tuple(DESIGNS.values()) == few_rows.DESIGNS
    assert (WHITE, PERSISTENT) == (list(few_rows.WHITE_DESIGNS), list(few_rows.PERSISTENT_DESIGNS))
    assert ISSUE == list(few_rows.ISSUE_DESIGNS)
    assert len(few_rows_draws) == 18 * 2 * seeds == 28_800
    assert (counts == [seeds, seeds, 0, seeds - 1]).all().all()
    assert set(counts.index) == {
        (design, name) for design in few_rows.DESIGNS for name in few_rows.LEARNERS
    }
    assert (few_rows_draws["n_scored"] == 330).all()


def test_the_stored_tables_of_measurement_b_are_those_of_its_draws(
    few_rows_draws: pd.DataFrame,
    summary_b: pd.DataFrame,
    thresholds_b: pd.DataFrame,
    record_b: dict[str, Any],
) -> None:
    """Summary, thresholds and rank correlations are computed again from the stored fits."""
    pd.testing.assert_frame_equal(
        few_rows.summarize(few_rows_draws), summary_b, check_dtype=False, rtol=1e-8, atol=1e-12
    )
    pd.testing.assert_frame_equal(
        few_rows.thresholds(few_rows_draws), thresholds_b, check_dtype=False, rtol=1e-5
    )
    assert (
        few_rows.order_of_the_signals(summary_b)
        == record_b["rank_correlation_of_signal_and_coverage"]
    )


def test_the_tables_compute_the_summary_of_measurement_b_as_its_driver_stored_it(
    few_rows_draws: pd.DataFrame, summary_b: pd.DataFrame
) -> None:
    """Every interval of every design, learner and set: coverage, width and missing intervals."""
    keys = ["design", "learner", "set"]
    stored = summary_b.rename(columns=lambda name: name if name in keys else f"stored_{name}")
    both = tables.design_summary(few_rows_draws).merge(stored, on=keys, validate="one_to_one")

    def same(column: str, stored_column: str) -> None:
        np.testing.assert_allclose(
            both[column], both[f"stored_{stored_column}"], rtol=1e-8, atol=1e-12, err_msg=column
        )

    assert len(both) == len(summary_b) == 18 * 2 * 2
    assert set(INTERVALS.values()) == set(few_rows.INTERVALS) == set(tables.INTERVAL_NAMES)
    for column in ("fits", "sd", "warned", "dof_hc2", *SIGNALS.values()):
        same(column, column)
    for name in few_rows.INTERVALS:
        label = "" if name == "default" else f"_{name}"
        same(f"coverage_{name}", f"coverage{label}")
        same(f"width_{name}", f"halfwidth{label}")
        if name in ("default", "lag0"):
            assert (both[f"none_{name}"] == 0).all()
        else:
            missing = both[f"stored_no_interval{label}"] * both["stored_fits"]
            np.testing.assert_allclose(both[f"none_{name}"], missing, atol=1e-9, err_msg=name)


def test_every_column_of_the_stored_summary_of_measurement_a_is_computed_here(
    interval_draws: pd.DataFrame, summary_a: pd.DataFrame
) -> None:
    """Each of the 12 figures of each of the 112 arms, by a formula written out here.

    E.g. ``se_over_sd`` is the mean standard error over the spread of the estimates, and
    ``coverage_mcse`` is ``sqrt(p (1 - p) / 1000)`` for a coverage ``p``.
    """
    keys = ["cell", "n", "controls", "folds", "gap", "learner"]
    stored = summary_a.set_index(keys)
    figures: set[str] = set()

    for key, fits in interval_draws.groupby(keys):
        error = fits["theta"] - 2.0
        series, spread = len(fits), float(error.std(ddof=1))
        own = {"series": series, "n_scored": fits["n_scored"].mean(), "bias": error.mean()}
        own |= {"bias_mcse": spread / math.sqrt(series), "sd": spread}
        own["score_acf1"] = fits["score_acf1"].mean()
        for label, column in (("", "se"), ("_prewhitened", "se_prewhitened")):
            share = float((error.abs() <= CRITICAL * fits[column]).mean())
            own[f"se_over_sd{label}"] = fits[column].mean() / spread
            own[f"coverage{label}"] = share
            own[f"coverage_mcse{label}"] = math.sqrt(share * (1 - share) / series)
        for column, value in own.items():
            assert stored.loc[key, column] == pytest.approx(value, rel=1e-5, abs=1e-9), (
                key,
                column,
            )
        figures |= set(own)

    assert len(stored) == 8 * 14
    assert figures == set(summary_a.columns) - set(keys)


def test_every_column_of_the_stored_summary_of_measurement_b_is_computed_here(
    few_rows_draws: pd.DataFrame, summary_b: pd.DataFrame
) -> None:
    """Each figure of each design, learner and set of seeds, with every interval written out.

    E.g. ``halfwidth_hc2_larger_t`` is the median over the fits of the larger of the ``hc2``
    standard error with the kernel's lags and without, times the t value of its degrees of
    freedom. The interval covers where the estimate is within that distance of 2.
    """
    stored = summary_b.set_index(["design", "learner", "set"])
    sets = np.where(few_rows_draws["seed"] >= 400, "second", "first")
    figures: set[str] = set()

    for key, fits in few_rows_draws.groupby(["design", "learner", sets]):
        error = (fits["theta"] - 2.0).abs().to_numpy()
        own = {"fits": len(fits), "mean": fits["theta"].mean(), "sd": fits["theta"].std(ddof=1)}
        own |= {"mean_se": fits["se"].mean(), "warned": fits["warned"].mean()}
        own["largest_leverage"] = fits["largest_leverage"].median()
        own |= {f"dof_{label}": fits[f"dof_{label}"].median() for label in ("hc2", "hc3")}
        for signal in SIGNALS.values():
            own |= {signal: fits[signal].median()}
            own |= {f"{signal}_min": fits[signal].min(), f"{signal}_max": fits[signal].max()}
        for label, half in halfwidths(fits).items():
            name = "" if label == "default" else f"_{INTERVALS[label]}"
            share = float((error <= half).mean())
            assert np.isfinite(half).all(), (key, label)
            own[f"coverage{name}"] = share
            own[f"coverage_mcse{name}"] = math.sqrt(share * (1 - share) / len(fits))
            own[f"halfwidth{name}"] = float(np.median(half))
            if label not in ("default", "no lags"):
                own[f"no_interval{name}"] = 0.0
        for column, value in own.items():
            assert stored.loc[key, column] == pytest.approx(value, rel=1e-8, abs=1e-12), (
                key,
                column,
            )
        figures |= set(own)

    assert len(stored) == 18 * 2 * 2
    assert figures == set(summary_b.columns) - {"design", "learner", "set"}


@pytest.mark.parametrize("seeds", ["first", "second"])
@pytest.mark.parametrize("name", few_rows.LEARNERS)
def test_the_tables_compute_what_a_threshold_leaves_as_the_driver_stored_it(
    name: str, seeds: str, few_rows_draws: pd.DataFrame, thresholds_b: pd.DataFrame
) -> None:
    """E.g. which designs are below a count of 10, and the lowest coverage among the others."""
    chosen = (thresholds_b["learner"] == name) & (thresholds_b["set"] == seeds)
    chosen &= thresholds_b["interval"].isin(tables.THRESHOLD_INTERVALS)
    stored = thresholds_b[chosen].reset_index(drop=True)
    again = tables.threshold_rows(few_rows_draws, name, seeds)
    columns = ["signal", "threshold", "interval", "designs_below", "designs_above"]
    columns += ["designs_split", "lowest_coverage", "lowest_design"]

    assert len(again) == len(stored) == 3 * 4 * 2
    assert tables.THRESHOLDS == few_rows.THRESHOLDS == (5, 10, 20, 30)
    assert set(tables.THRESHOLD_INTERVALS) <= set(few_rows.THRESHOLD_INTERVALS)
    pd.testing.assert_frame_equal(again[columns], stored[columns], check_dtype=False, rtol=1e-9)


def test_the_ridge_of_1_1_4_gives_the_figures_that_the_issue_prints(
    summary_b: pd.DataFrame,
) -> None:
    """All four figures of each of the issue's five designs, e.g. coverage 0.075 with one row."""
    compared_with_it = few_rows.compare_with_issue(summary_b)

    assert compared_with_it["design"].tolist() == list(few_rows.ISSUE_DESIGNS)
    assert compared_with_it["same"].all()
    assert compared_with_it["coverage"].tolist() == [0.075, 0.292, 0.777, 0.843, 0.925]
    assert [figures[3] for figures in few_rows.ISSUE_FIGURES.values()] == [
        0.075,
        0.292,
        0.777,
        0.843,
        0.925,
    ]


@pytest.mark.parametrize("name", few_rows.LEARNERS)
@pytest.mark.parametrize("design", few_rows.DESIGNS)
def test_fits_of_every_design_of_measurement_b_replay_in_both_sets_of_seeds(
    design: str, name: str, few_rows_draws: pd.DataFrame, page: str
) -> None:
    """The driver fits the seeds 398 to 401 of a design again and gets the stored rows."""
    assert said(page, "four seeds of each design with both learners in measurement B")
    assert said(page, "one series of each cell in every arm of measurement A")
    again = pd.DataFrame(few_rows.run_task((design, name, 398, 402)))
    chosen = (few_rows_draws["design"] == design) & (few_rows_draws["learner"] == name)
    stored = few_rows_draws[chosen & few_rows_draws["seed"].between(398, 401)]
    stored = stored.reset_index(drop=True)

    assert len(again) == len(stored) == 4
    assert few_rows.seed_set(stored["seed"]).tolist() == ["first", "first", "second", "second"]
    pd.testing.assert_frame_equal(
        again[stored.columns], stored, check_dtype=False, rtol=1e-6, atol=1e-9
    )


def test_the_record_of_each_run_names_a_clean_commit_and_all_its_fits(
    record_a: dict[str, Any],
    record_b: dict[str, Any],
    interval_draws: pd.DataFrame,
    few_rows_draws: pd.DataFrame,
) -> None:
    """Commit, a clean tree, the fits, one thread a process, 16 processes, and the warnings."""
    for record, draws in ((record_a, interval_draws), (record_b, few_rows_draws)):
        assert len(record["commit"]) == 40 and set(record["commit"]) <= set("0123456789abcdef")
        assert record["uncommitted_changes"] == ""
        assert record["fits"] == len(draws)
        assert record["threads"] == {"OMP_NUM_THREADS": "1", "DML_N_JOBS": "1"}
        assert record["workers"] == 16
        assert record["versions"]["dml_ts"] == "1.1.4", "the page says so"
    references = pd.read_csv(ARCHIVE / "interval_references.csv")
    largest = float(references["z"].abs().max())
    assert record_a["largest_z_against_the_review"] == pytest.approx(largest, rel=1e-5)
    assert (record_a["series_a_cell"], record_a["seed"][:2]) == (1000, [interval.SEED, 54])
    assert record_b["seeds"] == "0 to 799 in every design"
    assert record_b["issue_figures_reproduced"] is True
    assert all(few_rows.POOR_NUISANCE in text for text in record_b["warnings"])
    assert sum(record_b["warnings"].values()) == int(few_rows_draws["warned"].sum()) == 4800


def test_the_rank_correlations_of_the_record_are_correlations_of_ranks(
    record_b: dict[str, Any], summary_b: pd.DataFrame
) -> None:
    """E.g. the two counts and the default coverage have the same order in the issue's designs."""
    groups = {"first": ("first", WHITE), "issue": ("first", ISSUE), "second": ("second", WHITE)}
    stored = record_b["rank_correlation_of_signal_and_coverage"]

    assert set(stored) == set(few_rows.LEARNERS)
    for name in few_rows.LEARNERS:
        assert set(stored[name]) == set(groups)
        for group, (seeds, designs) in groups.items():
            rows = of_design(summary_b, name, seeds).loc[designs]
            for signal in few_rows.SIGNALS:
                by_ranks = rank_correlation(rows[signal], rows["coverage"])
                assert stored[name][group][signal] == pytest.approx(by_ranks, abs=5e-5)


# ---------------------------------------------------------------------------------------------
# The page: it is its template filled in, and every figure of its text is computed
# ---------------------------------------------------------------------------------------------


def test_the_tables_module_reads_intervals_as_the_drivers_do() -> None:
    """Same truth, critical value, criterion and sets of seeds as the drivers and this file."""
    assert tables.TRUTH == interval.TRUTH == few_rows.TRUTH == 2.0
    assert tables.Z == interval.Z == few_rows.Z == pytest.approx(CRITICAL, rel=1e-15)
    assert tables.CRITERION == 0.90
    assert tables.FIRST_SEED_OF_THE_SECOND_SET == few_rows.DRAWS == 400
    assert tuple(tables.SETS) == few_rows.SETS == ("first", "second")
    assert tables.DESIGN_NAMES == {design: name for name, design in DESIGNS.items()}
    assert tables.INTERVAL_NAMES == {name: label for label, name in INTERVALS.items()}
    assert tables.NEIGHBOURS == {"switch_at_398": 2} | {
        f"late_switch_{k}": k for k in (5, 10, 20, 50)
    }
    assert tables.PERSISTENT == PERSISTENT_CELLS and tables.EVERY_CELL == EVERY_CELL


def test_the_page_is_its_template_filled_in(page: str, blocks: dict[str, str]) -> None:
    """Every table and figure of the page is one that ``tables.py`` computes, and each is used."""
    template = (ARCHIVE / "README.template.md").read_text()
    values = tables.all_values()
    asked = re.findall(r"\[(TABLE|VALUE): (\w+)\]", template)

    assert page == tables.render(template, blocks, values)
    assert sorted(name for kind, name in asked if kind == "TABLE") == sorted(blocks)
    assert {name for kind, name in asked if kind == "VALUE"} == set(values)
    assert "[TABLE" not in page and "[VALUE" not in page
    assert not re.search(r"^\d+[.)] ", page, flags=re.MULTILINE), "a figure that reads as a list"


def test_every_figure_of_the_text_is_computed_here_a_second_time(
    interval_draws: pd.DataFrame,
    few_rows_draws: pd.DataFrame,
    summary_b: pd.DataFrame,
    record_a: dict[str, Any],
    record_b: dict[str, Any],
    review: pd.DataFrame,
) -> None:
    """E.g. the default interval of the issue's first design holds the truth in 30 of 400 fits."""

    def error(share: float, fits: int) -> str:
        return f"{100 * math.sqrt(share * (1 - share) / fits):.1f}"

    def signed(value: float) -> str:
        return "0.0" if round(value, 1) == 0 else f"{value:+.1f}"

    first_ridge = few_rows_draws[
        (few_rows_draws["learner"] == RIDGE) & (few_rows_draws["seed"] < 400)
    ]
    counts = [int(covers(first_ridge[first_ridge["design"] == design]).sum()) for design in ISSUE]
    warned = few_rows_draws.groupby("design", sort=False)["warned"].mean()
    always = [name for name, design in DESIGNS.items() if warned[design] == 1]
    quiet = [design for design in WHITE if warned[design] == 0]
    adjusted = ["se_hc2", "se_hc3", "se_hc2_lag0", "se_hc3_lag0", "se_hc2_prewhitened"]
    early = summary_b.loc[summary_b["design"] == "switch_at_71", "count_raw"]
    hardest = summary_b[summary_b["design"] == "late_switch_10_ar80"]
    highest = max(float(stored_coverage(hardest, name).max()) for name in INTERVALS.values())
    count = summary_b.set_index(["learner", "set", "design"])["count_raw"]
    excess = max(
        count[(name, seeds, f"pulses_{k}")] / count[(name, seeds, f"late_switch_{k}")] - 1
        for name in few_rows.LEARNERS
        for seeds in ("first", "second")
        for k in (5, 10, 20, 50)
    )

    def reach(designs: list[str]) -> list[str]:
        rows = summary_b[summary_b["design"].isin(designs)]
        return [
            label
            for label, name in INTERVALS.items()
            if (stored_coverage(rows, name) >= 0.90).all()
        ]

    shown = review[
        (review["study"] == "refute_f3") & review["design"].isin(REVIEW_DESIGNS.values())
    ]
    shown = shown[shown["variant"].isin(REVIEW_LAYOUTS.values())]
    wide = shown.pivot(index=["design", "n"], columns="variant", values="coverage_nw")
    review_error = np.sqrt(shown["coverage_nw"] * (1 - shown["coverage_nw"]) / 1000).max()

    def less(first: str, second: str) -> str:
        difference = 100 * (wide[first] - wide[second])
        return f"{signed(difference.min())} to {signed(difference.max())}"

    expected = {
        "fits_a": "112,000",
        "fits_b": "28,800",
        "series_a": "1,000",
        "fits_of_a_design": "400",
        "error_a_95": error(0.95, 1000),
        "error_a_90": error(0.90, 1000),
        "error_a_65": error(0.65, 1000),
        "error_b_95": error(0.95, 400),
        "error_b_90": error(0.90, 400),
        "error_b_50": error(0.50, 400),
        "criterion": "90",
        "lags": str(direct_fit("pulses_5", RIDGE, 0).hac_bandwidth),
        "scored_b": "330",
        "designs_b": str(len(few_rows.DESIGNS)),
        "designs_white": str(len(few_rows.WHITE_DESIGNS)),
        "designs_persistent": str(len(few_rows.PERSISTENT_DESIGNS)),
        "intervals_b": str(len(few_rows.INTERVALS)),
        "issue_counts": ", ".join(map(str, counts[:-1])) + f" and {counts[-1]}",
        "without_interval": str(int((~np.isfinite(few_rows_draws[adjusted])).any(axis=1).sum())),
        "warned_fits": f"{int(few_rows_draws['warned'].sum()):,}",
        "warned_designs": listed(always),
        "designs_never_warned": str(int((warned == 0).sum())),
        "reach_everywhere": listed(reach(WHITE)),
        "reach_without_warning": listed(reach(quiet)),
        "quiet_designs": str(len(quiet)),
        "reach_persistent": listed(reach(PERSISTENT)),
        "hardest_highest": exact_percent(400 * highest, 400, 2),
        "count_switch_71": f"{early.min():.0f} to {early.max():.0f}",
        "count_excess": f"{100 * excess:.0f}",
        "rows_off_mode_switch_71": "1",
        "review_replications": "1,000",
        "review_error": f"{100 * review_error:.1f}",
        "review_forward": less("forward_gap0", "two_sided_gap0"),
        "review_half": less("forward_second_half", "two_sided_gap0"),
        "review_rows": less("two_sided_gap2_forward_rows", "two_sided_gap2"),
        "minutes_a": f"{record_a['wall_seconds'] / 60:.0f}",
        "seconds_b": f"{record_b['wall_seconds']:.0f}",
        "commit_a": record_a["commit"][:7],
        "commit_b": record_b["commit"][:7],
    }

    assert tables.all_values() == expected
    assert counts == [30, 117, 311, 337, 370]
    assert set(warned) == {0.0, 1.0}, "the warning is given in every fit of a design or in none"
    assert set(shown["replications"]) == {1000} and len(shown) == 9 * 5
    assert set(few_rows_draws.loc[few_rows_draws["design"] == "switch_at_71", "rows_off_mode"]) == {
        1
    }
    assert (expected["minutes_a"], expected["seconds_b"], expected["lags"]) == ("17", "64", "6")
    assert (expected["commit_a"], expected["commit_b"]) == ("42ed86e", "703d334")


# ---------------------------------------------------------------------------------------------
# The page: every table, read back cell by cell
# ---------------------------------------------------------------------------------------------


def arm_of(summary_a: pd.DataFrame, cell: tuple[str, int], arm: tuple[str, str, str]) -> pd.Series:
    """The stored row of one arm of one cell of measurement A."""
    chosen = (summary_a["cell"] == cell[0]) & (summary_a["n"] == cell[1])
    chosen &= (summary_a["controls"] == arm[0]) & (summary_a["folds"] == arm[1])
    rows = summary_a[chosen & (summary_a["learner"] == arm[2])]
    assert len(rows) == 1, (cell, arm)
    return rows.iloc[0]


def share_of_a_thousand(share: float) -> str:
    """A stored share of 1,000 series, in percent with one decimal."""
    return exact_percent(1000 * share, 1000, 1)


@pytest.mark.parametrize("name", [NEW, RIDGE])
def test_the_table_of_every_arm_prints_the_summary_that_the_driver_stored(
    name: str, blocks: dict[str, str], summary_a: pd.DataFrame
) -> None:
    """Each cell under its heading, e.g. the default coverage under ``Default, %``."""
    header, rows = rows_of(blocks[f"interval_{name}"])
    chosen = (summary_a["learner"] == name) & summary_a["folds"].isin(
        ["time_series_split", "two_sided"]
    )
    stored = summary_a[chosen]

    assert len(rows) == len(stored) == 8 * 6
    for cells, (_, arm) in zip(rows, stored.iterrows(), strict=True):
        row = dict(zip(header, cells, strict=True))
        key = (CELLS[row["Data"]], int(row["Rows"]), CONTROLS[row["Controls"]], FOLDS[row["Folds"]])
        assert key == (arm["cell"], arm["n"], arm["controls"], arm["folds"])
        assert printed(row["Bias"], arm["bias"], 3), key
        assert printed(row["Spread"], arm["sd"], 3), key
        assert printed(row["SE / spread"], arm["se_over_sd"], 2), key
        assert row["Default, %"] == share_of_a_thousand(arm["coverage"]), key
        assert row["Prewhitened, %"] == share_of_a_thousand(arm["coverage_prewhitened"]), key
        assert printed(row["Score autocorrelation"], arm["score_acf1"], 2), key


def test_the_table_of_the_defaults_shows_the_forest_and_then_the_new_learner(
    blocks: dict[str, str], summary_a: pd.DataFrame
) -> None:
    """Both in the arm with one lag of the treatment and forward folds, in all eight cells."""
    header, rows = rows_of(blocks["interval_defaults"])

    assert header[2:] == ["Bias, 1.1.4", "Default, %", "Prewhitened, %"] + [
        "Bias, 1.2.0",
        "Default, %",
        "Prewhitened, %",
    ]
    assert [(CELLS[row[0]], int(row[1])) for row in rows] == EVERY_CELL
    for cell, row in zip(EVERY_CELL, rows, strict=True):
        for position, name in ((2, FOREST), (5, NEW)):
            arm = arm_of(summary_a, cell, ("treatment_lag", "time_series_split", name))
            assert printed(row[position], arm["bias"], 3), (cell, name)
            assert row[position + 1] == share_of_a_thousand(arm["coverage"]), (cell, name)
            assert row[position + 2] == share_of_a_thousand(arm["coverage_prewhitened"])


def test_the_digest_shows_four_arms_of_the_new_learner_with_both_intervals(
    blocks: dict[str, str], summary_a: pd.DataFrame
) -> None:
    """E.g. the last two columns are one lag of every variable with two-sided folds."""
    header, rows = rows_of(blocks["interval_digest"])
    shown = {
        "Default arm": ("treatment_lag", "time_series_split"),
        "Two-sided folds": ("treatment_lag", "two_sided"),
        "Lags of Y and X": ("all_lags", "time_series_split"),
        "Lags of Y and X, two-sided": ("all_lags", "two_sided"),
    }

    assert header[2::2] == [f"{label}: default, %" for label in shown]
    assert header[3::2] == ["prewhitened, %"] * 4
    assert [(CELLS[row[0]], int(row[1])) for row in rows] == EVERY_CELL
    for cell, row in zip(EVERY_CELL, rows, strict=True):
        for position, arm_key in enumerate(shown.values()):
            arm = arm_of(summary_a, cell, (*arm_key, NEW))
            assert row[2 + 2 * position] == share_of_a_thousand(arm["coverage"]), (cell, arm_key)
            assert row[3 + 2 * position] == share_of_a_thousand(arm["coverage_prewhitened"])


@pytest.mark.parametrize(
    ("block", "comparisons", "cells"),
    [
        (
            "interval_candidates",
            {k: (v, DEFAULT_ARM) for k, v in CANDIDATES.items()},
            PERSISTENT_CELLS,
        ),
        ("interval_learners", LEARNER_ROWS, EVERY_CELL),
    ],
)
def test_a_comparison_of_two_intervals_is_made_on_the_same_series(
    block: str,
    comparisons: dict[str, tuple[tuple[str, str, str, str], tuple[str, str, str, str]]],
    cells: list[tuple[str, int]],
    blocks: dict[str, str],
    arms: dict[tuple[Any, ...], pd.DataFrame],
) -> None:
    """Each row is computed here from the stored fits: paired errors and exact sign tests.

    E.g. the prewhitened interval of the default arm gains 0.4 to 4.1 points in the six cells
    at 0.95, 1.40 on average with a Monte Carlo error of 0.15, and four cells have p < 0.05.
    """
    header, rows = rows_of(blocks[block])

    assert header == [
        "Compared",
        "Coverage, %",
        "Gain in a cell, points",
        "Mean gain, points",
        "Its Monte Carlo error",
        "Cells with p < 0.05",
        "p of a cell",
    ]
    assert [row[0] for row in rows] == list(comparisons)
    for row, (first, second) in zip(rows, comparisons.values(), strict=True):
        own = compared(arms, first, second, cells)
        for text, value in zip(
            span(row[1]), (min(own["coverage"]), max(own["coverage"])), strict=True
        ):
            assert printed(text, value, 1), row
        for text, value in zip(span(row[2]), (min(own["gains"]), max(own["gains"])), strict=True):
            assert printed(text, value, 1), row
        assert printed(row[3], own["mean"], 2), row
        assert printed(row[4], own["error"], 2), row
        assert row[5] == f"{sum(p < 0.05 for p in own['ps'])} of {len(cells)}", row
        for text, value in zip(span(row[6]), (min(own["ps"]), max(own["ps"])), strict=True):
            assert same_p(text, value), row


def test_the_findings_of_measurement_a_state_figures_of_the_stored_fits(
    blocks: dict[str, str], arms: dict[tuple[Any, ...], pd.DataFrame]
) -> None:
    """Every number of the six findings, in its order, computed here from the stored fits.

    E.g. with errors at 0.95 the default arm covers 68.1% to 83.4%, and one lag of every
    variable with two-sided folds makes the spread 5.1 to 6.8 times smaller.
    """

    def arm(cell: tuple[str, int], controls: str, folds: str, name: str = NEW) -> pd.DataFrame:
        return arms[(*cell, controls, folds, name)]

    def ends(values: list[float]) -> list[float]:
        return [min(values), max(values)]

    default = [arm(cell, "treatment_lag", "time_series_split") for cell in PERSISTENT_CELLS]
    best = [arm(cell, "all_lags", "two_sided") for cell in PERSISTENT_CELLS]
    current = [arm(cell, "current", "time_series_split") for cell in PERSISTENT_CELLS]
    forest = [arm(cell, "treatment_lag", "time_series_split", FOREST) for cell in PERSISTENT_CELLS]
    everywhere = [arm(cell, "all_lags", "two_sided") for cell in EVERY_CELL]
    ridge = [arm(cell, "all_lags", "two_sided", RIDGE) for cell in EVERY_CELL]
    white = [
        arm(("white", 500), controls, folds)
        for controls in interval.CONTROLS
        for folds in ("time_series_split", "two_sided")
    ]

    def coverage(fits: list[pd.DataFrame], column: str = "se") -> list[float]:
        return ends([100 * float(covers(one, column).mean()) for one in fits])

    def bias(fits: list[pd.DataFrame]) -> list[float]:
        return ends([float(one["theta"].mean()) - 2.0 for one in fits])

    def autocorrelation(fits: list[pd.DataFrame]) -> list[float]:
        return ends([float(one["score_acf1"].mean()) for one in fits])

    shrink = [
        float(a["theta"].std() / b["theta"].std()) for a, b in zip(default, best, strict=True)
    ]
    errors = [float(one["theta"].std()) / math.sqrt(len(one)) for one in everywhere]
    at_80 = ("ar80", 500)
    expected = [
        (*coverage(white), 6.0),
        (0.95, *coverage(default), 6.0, *coverage(default, "se_prewhitened")),
        (0.95, *coverage(best), *ends(shrink)),
        (
            0.8,
            100 * float(covers(arm(at_80, "treatment_lag", "time_series_split")).mean()),
            100 * float(covers(arm(at_80, "all_lags", "two_sided")).mean()),
        ),
        (0.95, *autocorrelation(current), *autocorrelation(default), *autocorrelation(best)),
        (0.95, *bias(forest), *bias(default), 8.0)
        + (*bias(everywhere), *ends(errors), *bias(ridge)),
    ]
    decimals = [(1, 1, 0), (2, 1, 1, 0, 1, 1), (2, 1, 1, 1, 1), (1, 1, 1), (2,) + (2,) * 6]
    decimals.append((2, 3, 3, 3, 3, 0, 3, 3, 3, 3, 3, 3))
    bullets = re.split(r"\n(?=- \*\*)", blocks["interval_findings"])

    assert len(bullets) == len(expected) == 6
    for bullet, values, places in zip(bullets, expected, decimals, strict=True):
        words = " ".join(bullet.split()).replace("of 1.1.4", "").replace("of 1.2.0", "")
        numbers = re.findall(r"[-+]?\d+(?:\.\d+)?", words)
        assert len(numbers) == len(values) == len(places), (bullet, numbers)
        for number, value, place in zip(numbers, values, places, strict=True):
            assert printed(number, value, place), (bullet, number, value)
    assert len(white) == 6 and len(everywhere) == 8


def test_the_table_of_the_references_prints_the_figures_of_both_studies(
    blocks: dict[str, str],
) -> None:
    """Coverage here and in the review, and their difference in Monte Carlo errors."""
    header, rows = rows_of(blocks["interval_references"])
    stored = pd.read_csv(ARCHIVE / "interval_references.csv")

    assert header[4:] == ["Interval", "Here, %", "Review, %", "Difference in Monte Carlo errors"]
    assert len(rows) == len(stored) == 18
    for cells, (_, reference) in zip(rows, stored.iterrows(), strict=True):
        key = (CELLS[cells[0]], int(cells[1]), CONTROLS[cells[2]], FOLDS[cells[3]], cells[4])
        assert key == tuple(reference[["cell", "n", "controls", "folds", "interval"]])
        here = exact_percent(reference["coverage"] * reference["series"], reference["series"], 2)
        there = reference["stored"] * reference["stored_replications"]
        assert cells[5] == here, key
        assert cells[6] == exact_percent(there, reference["stored_replications"], 2), key
        assert printed(cells[7], reference["z"], 1), key


def test_the_table_of_the_scored_rows_counts_them_in_the_stored_fits(
    blocks: dict[str, str], interval_draws: pd.DataFrame
) -> None:
    """Forward folds never score the first 35, 85 or 170 rows; two-sided folds score all."""
    _, rows = rows_of(blocks["scored_rows"])
    scored = interval_draws.groupby(["n", "controls", "folds"])["n_scored"].agg(["min", "max"])

    assert (scored["min"] == scored["max"]).all(), "every fit of a layout scores as many rows"
    assert [int(row[0]) for row in rows] == [200, 500, 1000]
    for row in rows:
        n = int(row[0])
        forward = {
            int(scored.loc[(n, controls, "time_series_split"), "min"])
            for controls in CONTROLS.values()
        }
        assert forward == {int(row[1])}, "the same rows with every set of controls"
        assert int(row[2]) == n - int(row[1])
        assert int(row[3]) == scored.loc[(n, "current", "two_sided"), "min"] == n
        lagged = {
            int(scored.loc[(n, controls, "two_sided"), "min"])
            for controls in ("treatment_lag", "all_lags")
        }
        assert lagged == {int(row[4])} == {n - 1}
    assert [int(row[2]) for row in rows] == [35, 85, 170]


def test_the_table_of_the_reviews_layouts_prints_its_stored_coverage(
    blocks: dict[str, str], review: pd.DataFrame
) -> None:
    """E.g. errors at 0.95 with 200 rows: 79.6% forward and 89.8% if the first half only trains."""
    header, rows = rows_of(blocks["review_folds"])
    study = review[review["study"] == "refute_f3"].set_index(["design", "n", "variant"])

    assert header == ["Data", "Rows", *REVIEW_LAYOUTS]
    assert [(row[0], int(row[1])) for row in rows] == [
        (name, n) for name in REVIEW_DESIGNS for n in (120, 200, 500)
    ]
    for row in rows:
        for text, variant in zip(row[2:], REVIEW_LAYOUTS.values(), strict=True):
            stored = study.loc[(REVIEW_DESIGNS[row[0]], int(row[1]), variant)]
            assert stored["replications"] == 1000
            assert text == share_of_a_thousand(stored["coverage_nw"]), (row[:2], variant)


@pytest.mark.parametrize("seeds", ["first", "second"])
@pytest.mark.parametrize("name", few_rows.LEARNERS)
def test_the_table_of_every_design_prints_the_summary_that_the_driver_stored(
    name: str, seeds: str, blocks: dict[str, str], summary_b: pd.DataFrame
) -> None:
    """Each coverage under the name of its interval, e.g. ``hc2 t, floor`` is ``hc2_larger_t``."""
    header, rows = rows_of(blocks[f"few_rows_{name}_{seeds}"])
    stored = of_design(summary_b, name, seeds)
    shown = [head if head.startswith("hc") else head[0].lower() + head[1:] for head in header[3:]]

    assert header[:3] == ["Design", "Count", "Warned, %"]
    assert shown == ["default", "prewhitened", "floor", "hc2 t, lags", "hc2 t, no lags"] + [
        "hc2 t, floor",
        "hc3 t, floor",
        "hc2 t, floor, prewhitened",
    ]
    assert [DESIGNS[row[0]] for row in rows] == list(few_rows.DESIGNS) == list(stored.index)
    assert (stored["fits"] == 400).all()
    for row in rows:
        design = stored.loc[DESIGNS[row[0]]]
        assert printed(row[1], design["count_raw"], 1), row[0]
        assert row[2] == exact_percent(400 * design["warned"], 400, 0), row[0]
        for text, label in zip(row[3:], shown, strict=True):
            coverage = stored_coverage(stored, INTERVALS[label])[DESIGNS[row[0]]]
            assert text == exact_percent(400 * coverage, 400, 2), (row[0], label)


def lowest_cell(text: str, coverage: pd.Series) -> bool:
    """Whether ``84.00 (switch at row 71)`` names the lowest coverage and a design that has it."""
    match = re.fullmatch(r"([\d.]+) \((.+)\)", text)
    assert match, text
    lowest = float(coverage.min())
    return (
        match.group(1) == exact_percent(400 * lowest, 400, 2)
        and float(coverage[DESIGNS[match.group(2)]]) == lowest
    )


@pytest.mark.parametrize("name", few_rows.LEARNERS)
def test_the_criterion_is_applied_to_every_interval_as_the_page_says(
    name: str, blocks: dict[str, str], summary_b: pd.DataFrame
) -> None:
    """Designs that reach 90%, and the lowest coverage, counted here in the driver's summary.

    E.g. ``hc2 t, floor`` reaches 90% in 13 of the 14 designs with white errors in both sets.
    """
    header, rows = rows_of(blocks[f"few_rows_reach_{name}"])
    sets = {seeds: of_design(summary_b, name, seeds) for seeds in ("first", "second")}

    assert header[0] == "Interval" and len(header) == 8
    assert [row[0] for row in rows] == list(INTERVALS)
    for row in rows:
        driver_name = INTERVALS[row[0]]
        for position, seeds in enumerate(("first", "second")):
            white = stored_coverage(sets[seeds].loc[WHITE], driver_name)
            quiet = white[sets[seeds].loc[WHITE, "warned"] < 0.5]
            assert int(row[1 + position]) == int((white >= 0.90).sum()), (row[0], seeds)
            assert lowest_cell(row[3 + position], white), (row[0], seeds)
            assert lowest_cell(row[5 + position], quiet), (row[0], seeds)
        persistent = stored_coverage(sets["second"].loc[PERSISTENT], driver_name)
        assert lowest_cell(row[7], persistent), row[0]
    assert rows_of(blocks[f"few_rows_reach_{NEW}"])[1][12][:3] == ["hc2 t, floor", "13", "13"]


def test_the_table_of_the_order_prints_correlations_of_ranks(
    blocks: dict[str, str], summary_b: pd.DataFrame
) -> None:
    """Each signal against the default coverage, across the designs that the row names."""
    header, rows = rows_of(blocks["few_rows_order"])
    groups = {
        "the 5 designs of the issue, first set": ("first", ISSUE),
        "the 5 designs of the issue, second set": ("second", ISSUE),
        "the 14 designs with white errors, first set": ("first", WHITE),
        "the 14 designs with white errors, second set": ("second", WHITE),
    }

    assert [head[0].lower() + head[1:] for head in header[2:]] == list(SIGNALS)
    assert [(row[0], row[1]) for row in rows] == [
        (name, group) for name in LEARNER_NAMES for group in groups
    ]
    for row in rows:
        seeds, designs = groups[row[1]]
        of = of_design(summary_b, LEARNER_NAMES[row[0]], seeds).loc[designs]
        for text, signal in zip(row[2:], SIGNALS.values(), strict=True):
            assert printed(text, rank_correlation(of[signal], of["coverage"]), 3), row


def test_the_table_of_the_two_layouts_prints_the_default_coverage_of_each(
    blocks: dict[str, str], summary_b: pd.DataFrame
) -> None:
    """Single rows first, then as many last rows, each in both sets of seeds."""
    header, rows = rows_of(blocks["few_rows_layouts"])

    assert header[2:] == ["Single rows: first set, %", "second set, %"] + [
        "Last rows: first set, %",
        "second set, %",
    ]
    assert [(row[0], int(row[1])) for row in rows] == [
        (name, k) for name in LEARNER_NAMES for k in (5, 10, 20, 50)
    ]
    for row in rows:
        cells = iter(row[2:])
        for layout in ("pulses", "late_switch"):
            for seeds in ("first", "second"):
                of = of_design(summary_b, LEARNER_NAMES[row[0]], seeds)
                coverage = of.loc[f"{layout}_{row[1]}", "coverage"]
                assert next(cells) == exact_percent(400 * coverage, 400, 2), (row[:2], layout)


@pytest.mark.parametrize("name", few_rows.LEARNERS)
def test_the_table_of_the_thresholds_prints_what_the_driver_stored(
    name: str, blocks: dict[str, str], thresholds_b: pd.DataFrame
) -> None:
    """Second set of seeds: designs below, designs split and the lowest coverage above."""
    header, rows = rows_of(blocks[f"thresholds_{name}"])
    chosen = (thresholds_b["learner"] == name) & (thresholds_b["set"] == "second")
    stored = thresholds_b[chosen].set_index(["signal", "threshold", "interval"])

    assert header == ["Signal", "Threshold", "Designs below", "Designs split"] + [
        "Lowest above, default, %",
        "Lowest above, hc2 t, floor, %",
    ]
    assert [(SIGNALS[row[0]], int(row[1])) for row in rows] == [
        (signal, threshold) for signal in SIGNALS.values() for threshold in (5, 10, 20, 30)
    ]
    for row in rows:
        for position, driver_name in ((4, "default"), (5, "hc2_larger_t")):
            kept = stored.loc[(SIGNALS[row[0]], int(row[1]), driver_name)]
            assert int(row[2]) == len(kept["designs_below"].split()), row
            assert int(row[2]) + kept["designs_above"] == 14, row
            assert int(row[3]) == kept["designs_split"], row
            lowest = exact_percent(400 * kept["lowest_coverage"], 400, 2)
            design = {design: label for label, design in DESIGNS.items()}[kept["lowest_design"]]
            assert row[position] == f"{lowest} ({design})", row


@pytest.mark.parametrize("name", few_rows.LEARNERS)
def test_the_table_of_the_widths_prints_the_medians_that_the_driver_stored(
    name: str, blocks: dict[str, str], summary_b: pd.DataFrame
) -> None:
    """Second set of seeds: the spread and the median half-width of four intervals."""
    header, rows = rows_of(blocks[f"widths_{name}"])
    stored = of_design(summary_b, name, "second")
    columns = ["halfwidth", "halfwidth_larger", "halfwidth_hc2_lag0_t", "halfwidth_hc2_larger_t"]

    assert header == ["Design", "Spread", "1.96 x spread", "Default", "Floor"] + [
        "hc2 t, no lags",
        "hc2 t, floor",
        "Degrees of freedom, hc2",
    ]
    assert [DESIGNS[row[0]] for row in rows] == list(few_rows.DESIGNS)
    for row in rows:
        design = stored.loc[DESIGNS[row[0]]]
        assert printed(row[1], design["sd"], 3), row[0]
        assert printed(row[2], CRITICAL * design["sd"], 3), row[0]
        for text, column in zip(row[3:7], columns, strict=True):
            assert printed(text, design[column], 3), (row[0], column)
        assert printed(row[7], design["dof_hc2"], 1), row[0]


def test_the_table_of_the_kernels_share_prints_the_expected_and_the_measured_one(
    blocks: dict[str, str], few_rows_draws: pd.DataFrame
) -> None:
    """Expected by the driver's closed form; measured here as a ratio of mean squares.

    The fits give the expected share within 0.06 in each design, learner and set of seeds.
    """
    header, rows = rows_of(blocks["kernel_share"])
    neighbours = {"switch_at_398": 2, "late_switch_5": 5, "late_switch_10": 10}
    neighbours |= {"late_switch_20": 20, "late_switch_50": 50}

    assert header == ["Design", "Treated rows", "Expected", "Default learner: first set"] + [
        "second set",
        "Ridge of 1.1.4: first set",
        "second set",
    ]
    assert [(DESIGNS[row[0]], int(row[1])) for row in rows] == list(neighbours.items())
    for row in rows:
        expected = few_rows.kernel_share(int(row[1]), 6)
        assert printed(row[2], expected, 3), row[0]
        cells = iter(row[3:])
        for name in (NEW, RIDGE):
            for second in (False, True):
                fits = few_rows_draws[
                    (few_rows_draws["design"] == DESIGNS[row[0]])
                    & (few_rows_draws["learner"] == name)
                    & ((few_rows_draws["seed"] >= 400) == second)
                ]
                measured = float((fits["se"] ** 2).mean() / (fits["se_lag0"] ** 2).mean())
                assert len(fits) == 400
                assert printed(next(cells), measured, 3), (row[0], name, second)
                assert abs(measured - expected) < 0.06, (row[0], name, second)


# ---------------------------------------------------------------------------------------------
# The page: what its text says about the tables
# ---------------------------------------------------------------------------------------------


# Each table of the page: its name, the heading that it stands under, and the words before it.
PLACES = [
    (
        "interval_defaults",
        "What a reader who keeps every default gets",
        "three those of the default learner of 1.2.0.",
    ),
    (
        "interval_digest",
        "The candidates, with the default learner of 1.2.0",
        "the outcome and of both controls to it.",
    ),
    (
        "interval_candidates",
        "Each candidate against the default arm, on the same series",
        "page is corrected for the number of comparisons.",
    ),
    (
        "interval_findings",
        "Each candidate against the default arm, on the same series",
        "What else the arms show:",
    ),
    (
        "interval_learners",
        "The default learner of 1.2.0 against the learners of 1.1.4",
        "of 1.1.4 is the correctly specified learner here.",
    ),
    (
        "scored_rows",
        "What the comparison of the fold layouts does not separate",
        "three things at once. They score different rows:",
    ),
    (
        "review_folds",
        "What the comparison of the fold layouts does not separate",
        "and not with the default learner of 1.2.0.",
    ),
    (
        "interval_ridge_boosting",
        "Every arm of the default learner of 1.2.0",
        "the mean first-order autocorrelation of a fit's scores.",
    ),
    (
        "interval_ridge_1_1_4",
        "Every arm of the ridge of 1.1.4",
        "the mean first-order autocorrelation of a fit's scores.",
    ),
    (
        "interval_references",
        "The link to the stored figures",
        "ends with an error if one exceeds 3.",
    ),
    (
        "kernel_share",
        "What the kernel's lags do when the treated rows are neighbours",
        "over the mean squared standard error without lags.",
    ),
    (
        "few_rows_reach_ridge_boosting",
        "The criterion applied to every interval",
        "with persistent errors. The default learner of 1.2.0:",
    ),
    (
        "few_rows_reach_ridge_1_1_4",
        "The criterion applied to every interval",
        "The ridge of 1.1.4:",
    ),
    (
        "few_rows_ridge_boosting_second",
        "Every design",
        "default learner of 1.2.0, second set of seeds:",
    ),
    (
        "few_rows_ridge_boosting_first",
        "Every design",
        "default learner of 1.2.0, first set of seeds:",
    ),
    ("few_rows_ridge_1_1_4_second", "Every design", "The ridge of 1.1.4, second set of seeds:"),
    ("few_rows_ridge_1_1_4_first", "Every design", "The ridge of 1.1.4, first set of seeds:"),
    (
        "few_rows_order",
        "Do the signals order the designs?",
        "signal orders the designs as the coverage does.",
    ),
    (
        "few_rows_layouts",
        "Do the signals order the designs?",
        "that is larger by [VALUE: count_excess]% at most:",
    ),
    (
        "thresholds_ridge_boosting",
        "What each threshold would leave",
        "`hc2 t, floor`. The default learner of 1.2.0:",
    ),
    ("thresholds_ridge_1_1_4", "What each threshold would leave", "The ridge of 1.1.4:"),
    (
        "widths_ridge_boosting",
        "What the intervals cost in width",
        "value is 1.96. The default learner of 1.2.0:",
    ),
    ("widths_ridge_1_1_4", "What the intervals cost in width", "The ridge of 1.1.4:"),
]


def places(template: str) -> list[tuple[str, str, str]]:
    """Each table of the template with its heading and the last eight words before it."""
    heading, paragraph, found = "", "", []
    for block in template.split("\n\n"):
        block = block.strip()
        if block.startswith("#"):
            heading = block.lstrip("# ")
            continue
        match = re.fullmatch(r"\[TABLE: (\w+)\]", block)
        if match:
            found.append((match.group(1), heading, " ".join(paragraph.split()[-8:])))
        else:
            paragraph = block
    return found


def test_each_table_stands_under_its_own_heading_and_words() -> None:
    """E.g. the arms of the ridge of 1.1.4 stand under "Every arm of the ridge of 1.1.4"."""
    assert places((ARCHIVE / "README.template.md").read_text()) == PLACES


def test_the_page_states_the_criteria_that_the_tables_apply(page: str) -> None:
    """Ninety percent in every design, for a threshold and for an interval."""
    assert tables.CRITERION == 0.90
    assert said(page, "A signal must order the designs as the coverage does.")
    assert said(page, "A threshold must leave at least 90% coverage in every design above it.")
    assert said(page, "An interval must reach 90% in every design.")
    assert said(page, "A fit keeps its interval when its signal is at least the threshold.")
    assert said(page, "A design is below a threshold when fewer than half of its fits keep theirs.")


def test_the_two_fold_layouts_differ_in_the_rows_that_they_score(
    page: str, interval_draws: pd.DataFrame
) -> None:
    """Forward folds leave the first sixth unscored, and this measurement has two layouts only."""
    forward = interval_draws[interval_draws["folds"] == "time_series_split"]
    unscored = 1 - forward["n_scored"] / forward["n"]

    assert said(
        page, "Forward folds predict the first scored block from the first sixth of the rows"
    )
    assert 0.16 < unscored.min() <= unscored.max() < 0.18
    assert said(page, "This measurement fitted neither of the two.")
    assert {cv for _, _, cv, _, _ in interval.arms()} == {"time_series_split", "two_sided"}
    assert said(page, "because each cell has series of its own")


def test_two_neighbours_divide_the_kernels_estimate_by_seven_in_every_fit(
    page: str, few_rows_draws: pd.DataFrame
) -> None:
    """The last two rows treated: the estimate with six lags is a seventh of the one without."""
    two = few_rows_draws[few_rows_draws["design"] == "switch_at_398"]
    ratio = (two["se_lag0"] / two["se"]) ** 2

    assert said(
        page, "the kernel estimate is the estimate without lags divided by `L + 1`, in every fit"
    )
    assert len(two) == 1600
    np.testing.assert_allclose(ratio, 7.0, rtol=1e-6)
    assert said(page, "the treatment residual is the treatment itself")
    for design, k in tables.NEIGHBOURS.items():
        fits = few_rows_draws[few_rows_draws["design"] == design]
        np.testing.assert_allclose(fits["count_raw"], k, rtol=1e-9, err_msg=design)
        np.testing.assert_allclose(fits["largest_leverage"], 1 / k, rtol=1e-9, err_msg=design)


def test_the_five_intervals_of_the_first_run_are_those_with_the_kernels_lags(page: str) -> None:
    """The default one and four adjusted ones, which is what the history of the page says."""
    assert said(page, "and four adjusted intervals. Its candidates were those")
    assert few_rows.INTERVALS[:5] == ("default", "hc2_normal", "hc2_t", "hc3_normal", "hc3_t")
    assert said(page, "So the seeds 400 to 799 were added, and the extended driver was committed")


def test_the_issues_five_shares_are_counts_of_four_hundred_fits(page: str) -> None:
    """30, 117, 311, 337 and 370 of 400 are the shares that the issue prints with three decimals.

    311 of 400 is 0.7775, which the issue's script printed as 0.777.
    """
    counts = [30, 117, 311, 337, 370]
    shares = [figures[3] for figures in few_rows.ISSUE_FIGURES.values()]

    assert said(page, "The issue prints these shares as 0.075, 0.292, 0.777, 0.843 and 0.925.")
    assert [float(f"{count / 400:.3f}") for count in counts] == shares
    assert list(few_rows.ISSUE_FIGURES) == ISSUE


@pytest.mark.parametrize("name", few_rows.LEARNERS)
@pytest.mark.parametrize("seeds", ["first", "second"])
def test_the_counts_order_the_issues_designs_and_no_signal_orders_all_fourteen(
    name: str, seeds: str, page: str, summary_b: pd.DataFrame
) -> None:
    """What breaks the order: the layout of the treated rows, and the switch at row 71."""
    of = of_design(summary_b, name, seeds)
    issue, white = of.loc[ISSUE], of.loc[WHITE]

    assert said(
        page, "On the five designs of the issue the two counts order the designs exactly as"
    )
    for signal in ("count_raw", "count_centred"):
        assert rank_correlation(issue[signal], issue["coverage"]) == pytest.approx(1.0)
    assert rank_correlation(issue["rows_off_mode"], issue["coverage"]) < 0.9
    assert said(page, "designs with white errors no signal does")
    for signal in SIGNALS.values():
        assert rank_correlation(white[signal], white["coverage"]) < 0.9

    assert said(page, "The single rows have the higher coverage in every row of this table")
    for k in (5, 10, 20, 50):
        assert of.loc[f"pulses_{k}", "coverage"] > of.loc[f"late_switch_{k}", "coverage"]
        assert of.loc[f"pulses_{k}", "count_raw"] > of.loc[f"late_switch_{k}", "count_raw"]

    assert said(page, 'covers less than that of "10 single rows", whose count is near 10')
    assert of.loc["switch_at_71", "coverage"] < of.loc["pulses_10", "coverage"]
    assert 10 < of.loc["pulses_10", "count_raw"] < 11
    assert of.loc["switch_at_71", "count_raw"] > 130
    assert of.loc["switch_at_71", "warned"] == 1


@pytest.mark.parametrize("name", few_rows.LEARNERS)
def test_what_the_page_says_of_the_thresholds_holds_in_the_drivers_table(
    name: str, page: str, thresholds_b: pd.DataFrame
) -> None:
    """Second set of seeds, as the page's table: four statements of the text."""
    of_learner = thresholds_b[thresholds_b["learner"] == name]
    second = of_learner[of_learner["set"] == "second"].set_index(
        ["signal", "threshold", "interval"]
    )

    assert said(page, "No design is split, because the treatment patterns are fixed")
    assert (of_learner["designs_split"] == 0).all()

    assert said(
        page, "A design with exactly 5, 10 or 20 treated rows is kept by a threshold of that number"
    )
    for k in (5, 10, 20):
        below = second.loc[("count_raw", k, "default"), "designs_below"].split()
        assert f"late_switch_{k}" not in below and f"pulses_{k}" not in below
        if k > 5:
            assert {"late_switch_5", "pulses_5"} <= set(below)

    assert said(page, "With the default interval the lowest coverage above a threshold is below")
    default = second.xs("default", level="interval")
    assert len(default) == 12 and (default["lowest_coverage"] < 0.90).all()

    assert said(
        page, 'lowest coverage above a threshold is that of "switch at row 71" at every threshold'
    )
    assert said(page, 'The lowest coverage above is then that of "switch at row 200".')
    floor = second.xs("hc2_larger_t", level="interval")
    for (signal, _), row in floor.iterrows():
        expected = "switch_at_200" if signal == "rows_off_mode" else "switch_at_71"
        assert row["lowest_design"] == expected, signal
        assert ("switch_at_71" in row["designs_below"].split()) == (signal == "rows_off_mode")


def test_one_degree_of_freedom_gives_the_critical_value_that_the_page_names(
    page: str, summary_b: pd.DataFrame
) -> None:
    """12.7 where the normal value is 1.96, for one or two treated rows."""
    few = summary_b[summary_b["design"].isin(["one_treated_row", "switch_at_398"])]

    assert said(page, "it is 12.7 for one degree where the normal value is 1.96")
    assert f"{student_t.ppf(0.975, 1):.1f}" == "12.7" and f"{CRITICAL:.2f}" == "1.96"
    assert len(few) == 8 and (few["dof_hc2"] - 1).abs().max() < 0.05
    assert said(page, "A coverage within two Monte Carlo errors of 90%, which is 3 points here")
    assert 2 * 100 * math.sqrt(0.9 * 0.1 / 400) == pytest.approx(3.0)


def test_the_designs_of_measurement_b_share_their_seeds_and_lie_inside_one_another(
    page: str,
) -> None:
    """One seed gives the same controls and error innovations in every design."""
    draws = {design: few_rows.draw(design, 21) for design in WHITE}
    y, t, x = draws["one_treated_row"]
    innovations = y - 2.0 * t - x[:, 1]

    assert said(
        page,
        "one seed gives the same controls and the same innovations of the error in every design",
    )
    for design, (other_y, other_t, other_x) in draws.items():
        np.testing.assert_array_equal(other_x, x, err_msg=design)
        np.testing.assert_allclose(
            other_y - 2.0 * other_t - other_x[:, 1], innovations, atol=1e-12, err_msg=design
        )
    assert said(
        page, "the designs whose last 2, 5, 10, 20 and 50 rows are treated lie inside one another"
    )
    treated = [set(np.flatnonzero(draws[design][1])) for design in tables.NEIGHBOURS]
    assert all(small < large for small, large in zip(treated, treated[1:], strict=False))
    assert [len(rows) for rows in treated] == [2, 5, 10, 20, 50]


HEADINGS = [
    "# Candidates for two repairs: the too-short interval (#54) and few treated rows (#81)",
    "## Measurement A: the interval of `TemporalPLRDML` on persistent series (#54)",
    "### What was measured",
    "### What a reader who keeps every default gets",
    "### The candidates, with the default learner of 1.2.0",
    "### Each candidate against the default arm, on the same series",
    "### The default learner of 1.2.0 against the learners of 1.1.4",
    "### What the comparison of the fold layouts does not separate",
    "### Every arm of the default learner of 1.2.0",
    "### Every arm of the ridge of 1.1.4",
    "### The link to the stored figures",
    "## Measurement B: what a fit can say when few rows carry the treatment (#81)",
    "### The two runs",
    "### What was measured",
    "### The link to the issue",
    "### What the kernel's lags do when the treated rows are neighbours",
    "### The criterion applied to every interval",
    "### Every design",
    "### Do the signals order the designs?",
    "### What each threshold would leave",
    "### What the intervals cost in width",
    "## Limits",
    "## Run again",
]
LIMITS = [
    "Both measurements are exploratory, and no decision rule was registered.",
    "what the second run added was chosen after the first run had been seen",
    "Measurement A has one generator: linear, with normal errors, and without feedback",
    "where a ridge is the correctly specified learner",
    "The forest of 1.1.4 was fitted in one arm.",
    "white errors and errors at 0.8 have 500 rows only",
    "the fold layouts differ in three things at once",
    "The treatment patterns of measurement B are fixed, not drawn.",
    "So the designs are not independent readings",
    "Measurement B has persistent errors in 4 designs, at one coefficient.",
    "assume normal errors of equal variance that do not depend on one another",
    "Why an interval is too short is measured in one case only",
    'For "switch at row 71" the page states what the fits show and no cause.',
]


def test_the_page_keeps_its_sections_and_names_its_limits(page: str) -> None:
    """The headings in their order, and the eight limits with the facts behind three of them."""
    outside_code = re.sub(r"```.*?```", "", page, flags=re.DOTALL)
    headings = [line for line in outside_code.splitlines() if line.startswith("#")]
    limits = page.split("\n## Limits\n")[1].split("\n## Run again\n")[0]

    assert headings == HEADINGS
    assert len(re.findall(r"^- ", limits, flags=re.MULTILINE)) == 8
    for sentence in LIMITS:
        assert said(limits, sentence), sentence
    forests = [arm for arm in interval.arms() if arm[4] == FOREST]
    assert forests == [("treatment_lag", "time_series_split", "time_series_split", 0, FOREST)]
    assert [interval.CELLS[cell][1] for cell in ("white", "ar80")] == [(500,), (500,)]
    assert len(few_rows.PERSISTENT_DESIGNS) == 4 and isinstance(few_rows.PERSISTENCE, float)


def test_the_index_of_audits_says_what_this_page_says(blocks: dict[str, str]) -> None:
    """The entry of this archive in ``docs/audits/README.md`` quotes figures that are computed here."""
    index = (ARCHIVE.parent / "README.md").read_text()
    values = tables.all_values()
    findings = " ".join(blocks["interval_findings"].split())
    kept = re.search(
        r"every default kept\.\*\* The default interval covers (\S+ to \S+) in", findings
    )
    best = re.search(r"two-sided folds\.\*\* The default interval covers (\S+ to \S+),", findings)
    reach = {
        name: len(re.findall(r'"[^"]+"', values[name]))
        for name in ("reach_everywhere", "reach_without_warning", "reach_persistent")
    }

    assert f"({ARCHIVE.name}/README.md)" in index
    assert kept and best and reach["reach_everywhere"] == reach["reach_persistent"] == 0
    assert said(
        index,
        f"covers in {kept[1]} of {values['series_a']} series when every default is kept. With "
        f"one lag of the outcome and of the controls and two-sided folds it covers in {best[1]}.",
    )
    assert said(
        index,
        f"none of {values['intervals_b']} intervals reaches {values['criterion']}% in each of "
        f"the {values['designs_white']} designs with white errors, "
        f"{reach['reach_without_warning']} reach it in each of the {values['quiet_designs']} "
        f"designs in which the estimator gives no warning, and none reaches it in each of the "
        f"{values['designs_persistent']} designs with persistent errors",
    )
