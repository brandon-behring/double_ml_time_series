"""The numbers in the README of the fold-geometry study follow from its archived tables (#116).

Each test writes sentences of the README from the tables and looks for them in the text. These
tests were written after the run, and those in ``test_fold_geometry_archive.py`` before it.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts import validate_fold_geometry as study

pytestmark = pytest.mark.tier1

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "docs/audits/2026-12-26_fold_geometry"
REVIEW = ROOT / "docs/audits/2026-11-22_mathematical_review"
WITH_A_RELATION = ["D1_rho00", "D1_rho80", "D1_rho95", "D2"]


def read(name):
    return pd.read_csv(ARCHIVE / f"{name}.csv", float_precision="round_trip")


def span(values, form):
    return f"{min(values):{form}} to {max(values):{form}}"


@pytest.fixture(scope="module")
def stated():
    """A check that the README holds each phrase, wherever its lines break."""
    text = " ".join((ARCHIVE / "README.md").read_text("utf-8").split())

    def check(*phrases):
        assert [phrase for phrase in phrases if phrase not in text] == []

    return check


@pytest.fixture(scope="module")
def rules():
    return read("predictions").set_index("prediction")


@pytest.fixture(scope="module")
def cells():
    """The cells by study and learner, with the RMSE and the leak in units of the estimate's SD."""
    table = read("summary")
    fits = table.attempted - table.failed_hat
    table["rmse"] = np.sqrt(table.bias**2 + table.sd_bias**2 * (fits - 1) / fits)
    table["leak_in_sd"] = table.leak / table.sd_over_pairs
    return table.set_index(["study", "learner", "design", "n", "arm"]).sort_index()


@pytest.fixture(scope="module")
def ridge(cells):
    return cells.loc["A", "ridge"]


def test_the_outcomes_of_the_rules(stated, rules):
    outcomes, number = rules.outcome.value_counts(), rules.index.value_counts()
    undetermined = rules[rules.outcome == study.UNDETERMINED].index.value_counts()
    assert undetermined.to_dict() == {"P7": number["P7"], "P6a": 3}
    refuting = (rules.kind == study.AT_RISK).sum() - number["H, counterexample"]
    stated(
        f"Of {len(rules)} rules, {outcomes['pass']} passed and {outcomes['undetermined']} are "
        f"undetermined: all {number['P7']} rules on the forest, and three of the {number['P6a']}",
        f"The {refuting} rules that could have refuted the derivation of the leak all passed",
        f"Its {len(rules)} rules were fixed",
        f"(P2b and P6b, {number['P2b'] + number['P6b']} rules)",
        f"(P10a, {number['P10a']} rules; P10b, {number['P10b']})",
        f"**Ridge ({number['H, ridge']} rules).** In all {number['H, ridge']} pairs",
        f"in all {number['H, ridge']} pairs that a rule reads",
        f"**Counterexample ({number['H, counterexample']} rule).**",
    )
    alone = ("P1", "P2a", "P3", "P4", "P5", "P6a", "P7", "P8", "P9a", "P9b", "P9c")
    stated(*(f"({name}, {number[name]} rules)" for name in alone))


def test_the_leak_of_the_local_learner(stated, cells, rules):
    local = cells.loc["B", "tknn5"]
    layouts = {
        "Forward": "F20",
        "Progressive": "P20",
        "Reverse": "R20",
        "Two-sided": "T20",
        "Two-sided with a buffer": "Tb20",
        "Neighbours left out": "N20",
    }
    shown = [("D1_rho80", 500, arm) for arm in layouts.values()]
    mirrored = [("D2", 500, arm) for arm in layouts.values()]
    for name, one, other in zip(layouts, shown, mirrored, strict=True):
        row = (study.predicted("predicted_leak_tknn5", *one), local.leak[one], local.leak[other])
        stated(f"| {name} | " + " | ".join(f"{value:+.4f}" for value in row) + " |")
    stated(
        "In D1(0.8) with 500 rows, 20 folds and `tknn5` ("
        f"{study.REPETITIONS['B']:,} replications, MCSE "
        f"{span(local.mcse_leak[shown + mirrored], '.4f')})"
    )

    size, twin = (rules.loc[name].statistic / rules.loc[name].predicted for name in ("P3", "P8"))
    stated(f"The measured leak is {span(size, '.2f')} times the predicted one")
    stated(f"The largest difference is {rules.loc['P4'].statistic.abs().max():.4f}")
    stated(
        f"Its twin has {span(twin, '.2f')} times the predicted bias of "
        f"{span(rules.loc['P8'].predicted, '+.3f')}"
    )
    assert (rules.loc["P2a"].statistic < 0).all()
    stated(f"The leak is negative in all {len(rules.loc['P2a'])} cells")
    assert (local.leak.xs("F20", level="arm") > local.leak.xs("T20", level="arm")).all()

    both = rules.loc[["P3", "P5"]].set_index(["design", "n", "arm"])[["statistic", "predicted"]]
    left = {
        (design, column): both[column][design, 500, "Tb20"] / both[column][design, 500, "T20"]
        for design in ("D1_rho80", "D1_rho95")
        for column in both
    }
    stated(
        f"a buffer of 8 rows leaves {left['D1_rho80', 'statistic']:.0%} of the leak in D1(0.8) and "
        f"{left['D1_rho95', 'statistic']:.0%} in D1(0.95), where "
        f"{left['D1_rho80', 'predicted']:.0%} and {left['D1_rho95', 'predicted']:.0%} were predicted"
    )


def test_the_leaks_without_a_split_and_the_sharpness_of_the_controls(stated, rules):
    assert (rules.loc[["P2b", "P6b"]].statistic < 0).all()
    largest = rules.loc["P2b"].nsmallest(1, "statistic").iloc[0]
    assert (largest.learner, largest.design) == ("tknn5", "D1_rho00")
    ridge = (rules.loc["P6b"].statistic / rules.loc["P6b"].sd).abs().max()
    stated(f"`tknn5` by {largest.statistic:.2f} in D1(0), and ridge by up to {ridge:.2f} SD")

    controls = rules.loc["P1"]
    sharpness = study.MULTIPLE * controls.mcse / controls.sd
    is_ridge = controls.learner == "ridge"
    stated(
        f"In the {len(controls)} rules of P1 4 MCSE are {span(sharpness[is_ridge], '.2f')} SD for "
        f"ridge and {span(sharpness[~is_ridge], '.2f')} SD for the local learners"
    )


def test_the_leak_and_the_bias_of_ridge(stated, ridge, rules):
    leak = rules.loc["P6a"].set_index(["design", "arm"])
    unsettled = leak[leak.outcome == study.UNDETERMINED]
    assert list(unsettled.index) == [("D1_rho95", arm) for arm in ("F5", "F10", "F20")]
    in_sd, band = unsettled.statistic / unsettled.sd, study.MULTIPLE * unsettled.mcse / unsettled.sd
    number = (leak.outcome == study.PASS).sum()
    stated(
        f"in {number} of {len(leak)} cells, among them all those with training rows on both sides",
        f"{number} cells are shown to be below 0.05 SD, and none is shown to be above",
        "The three forward cells of D1(0.95) are undetermined: "
        "{:.3f}, {:.3f} and {:.3f} SD with 5, 10 and 20 folds".format(*in_sd),
        f"where 4 MCSE are {span(band, '.3f')} SD. With 20 folds a leak is detected",
    )
    assert list(in_sd.abs() > band) == [False, False, True]

    split = ridge.drop(index="IS", level="arm")
    share = split.loc[WITH_A_RELATION].leak_in_sd.abs()
    _, n, arm = share.idxmax()
    stated(f"cross-fitted layout is {share.max():.2f} SD, at {n} rows with {arm[1:]} folds")

    excess = [
        ridge.bias.xs(f"T{k}", level="arm").abs() - ridge.bias.xs(f"F{k}", level="arm").abs()
        for k in (5, 10, 20)
    ]
    excess = pd.concat(excess)
    stated(f"same number by at most {excess.max():.4f}, in {len(excess)} comparisons")
    two_sided, forward = (ridge.loc["D1_rho00", 200, arm] for arm in ("T5", "F5"))
    stated(
        "In D1(0) with 200 rows and five folds it is smaller: "
        f"{two_sided.bias:+.4f} against {forward.bias:+.4f}. The twins have "
        f"{two_sided.twin_bias:+.4f} and {forward.twin_bias:+.4f}"
    )


def test_the_errors_of_ridge(stated, ridge):
    error = ridge.rmse.unstack("arm")
    names = {"F": "Forward", "T": "Two-sided", "N": "Neighbours left out"}
    names |= {"R": "Reverse", "P": "Progressive"}
    for arm in ("F10", "F20", "T5", "T10", "T20", "N10", "R5", "P5"):
        ratio = error[arm] / error.F5
        numbers = [f"{x:.2f}" for x in (ratio.min(), ratio.median(), ratio.max())]
        below = str((ratio < 1).sum())
        stated(f"| {names[arm[0]]}, {arm[1:]} | {' | '.join([*numbers, below])} |")
    assert len(error) == 27 and (error.F20 < error.F5).all()
    ratio = pd.concat({k: error[f"T{k}"] / error[f"F{k}"] for k in (5, 10, 20)})
    larger = ratio[ratio > 1]
    assert list(larger.index) == [(k, "D3_rho95", 200) for k in (5, 10, 20)]
    stated(
        f"in {(ratio < 1).sum()} of {len(ratio)} comparisons with forward folds of the same number",
        "The other three are D3(0.95) with 200 rows, where the error of forward folds was smaller "
        f"by at most {1 - 1 / larger.max():.0%}",
    )

    scored = ridge.scored_rows.xs("F5", level="arm") / error.index.get_level_values("n")
    assert set(scored.round(2)) <= {0.82, 0.83}
    stated("score about 83% of the rows", f"a ratio of about {np.sqrt(0.83):.2f}")


def test_the_buffers(stated, cells, rules):
    pairs = read("pairs")
    change = pairs.squared_error_difference / pairs.mcse_squared_error_difference
    is_ridge = pairs.learner == "ridge"
    higher, lower = change < -study.MULTIPLE, change > study.MULTIPLE
    assert lower[is_ridge].sum() == 0
    stated(
        f"more than 4 MCSE in {higher[is_ridge].sum()} of {is_ridge.sum()} pairs, and lower by as "
        "much in none",
        f"it is higher in {higher[~is_ridge].sum()} of {(~is_ridge).sum()} pairs and lower in "
        f"{lower[~is_ridge].sum()}",
    )

    rule = rules.loc["H, counterexample"]
    assert (rule.learner, rule.design, rule.n, rule.arm) == ("tknn5", "D1_rho80", 1000, "T20 - N20")
    stated(
        "With `tknn5` in D1(0.8), at 1,000 rows and 20 folds, a block has ten times the length",
        f"changes the estimate by {abs(rule.statistic / rule.sd):.2f} SD",
    )
    without, buffered = (cells.loc["A", "tknn5", "D1_rho80", 1000, arm] for arm in ("T20", "N20"))
    assert f"{without.sd_bias:.3f}" == f"{buffered.sd_bias:.3f}"
    assert without.leak < 0 < without.twin_bias
    stated(
        f"mean squared error from {without.rmse:.3f} to {buffered.rmse:.3f}: the leak and",
        f"the standard deviation stays at {without.sd_bias:.3f}",
    )


def test_the_forest(stated, cells, rules):
    rule = rules.loc["P7"]
    band = study.MULTIPLE * rule.mcse / rule.sd
    needed = study.REPETITIONS["F"] * (band / study.CHECKS["immaterial_sd_share"]) ** 2
    lowest, highest = (rule.statistic / rule.sd).agg(["min", "max"])
    stated(
        f"between {lowest:.3f} and {highest:+.3f} SD, and 4 MCSE are {span(band, '.3f')} SD",
        f"would have taken {span(needed.round(-2), ',.0f')} replications",
        f"Its {study.REPETITIONS['F']} replications were too few",
    )
    forest = cells.loc["F", "forest"]
    two_sided, forward = (forest.xs(arm, level="arm").droplevel("n") for arm in ("T10", "F10"))
    bias, twin = (
        [f"{two_sided[x][d]:+.4f} against {forward[x][d]:+.4f}" for d in WITH_A_RELATION[1:]]
        for x in ("bias", "twin_bias")
    )
    stated("{} in D1(0.8), {} in D1(0.95), and {} in D2".format(*bias), f"({', '.join(twin)})")
    stated(f"by {span(1 - two_sided.rmse / forward.rmse, '.0%')}")


def test_the_intervals(stated, ridge, rules):
    counts = {name: rules.loc[name].groupby("interval").statistic for name in ("P9b", "P9c")}
    persistent = {name: span(values, ".0f") for name, values in counts["P9c"]}
    bounds = rules.loc["P9c"].groupby("interval").bound.first()
    stated(
        f"cover in {span(rules.loc['P9a'].statistic, '.0f')} of 1,000 series",
        f"`lag0` covers in {span(counts['P9b'].get_group('lag0'), '.0f')}",
        "In D3(0.95) with 1,000 rows "
        f"`lag0` covers in {persistent['lag0']} series and `default` in {persistent['default']}",
        f"covered the effect in {persistent['default']} of 1,000 series of 1,000 rows",
        f"fewer than {bounds['default']:.0f} of 1,000 series on five layouts",
    )
    where = rules.loc["P10a"][["design", "n", "arm"]].itertuples(index=False, name=None)
    shortfall = 1 - ridge.ratio_per_fold_pooled_bandwidth[list(where)]
    stated(f"{span(shortfall, '.0%')} below that of `nw94_pooled` at the same bandwidth")
    stated(f"the two differ by at most {rules.loc['P10b'].statistic.abs().max():.1%}")

    default = ridge.covered_default.unstack("arm")
    change = (default.T5 - default.F5) / 10
    stated(
        f"in {(change > 0).sum()} of the {len(change)} combinations of design and size, and less "
        f"often in {(change < 0).sum()}. The change lies between {change.min():.1f} and "
        f"{change.max():+.1f} points"
    )

    split = ridge.drop(index="IS", level="arm")
    covered = split[[f"covered_{name}" for name in study.INTERVALS]]
    designs = ("D3_rho80", "D3_rho95")
    stated("| D3(0.8), 200 rows | 500 | 1,000 | D3(0.95), 200 rows | 500 | 1,000 |")
    for name in study.INTERVALS:
        values = covered[f"covered_{name}"]
        row = [span(values[design, n], ".0f") for design in designs for n in study.SIZES]
        stated(f"| `{name}` | {' | '.join(row)} |")
    assert covered.loc["D3_rho95"].max().max() < 900
    other = covered.drop(index=list(designs), level="design").stack().groupby("n")
    small, middle, large = (span(values, ".0f") for _, values in other)
    stated(f"in {small} series at 200 rows, {middle} at 500 and {large} at 1,000")


def test_the_comparison_with_the_table_of_chapter_5(stated, ridge):
    """The chapter's table is the review's study ``refute_f4``."""
    table = pd.read_csv(REVIEW / "summary.csv").set_index(["study", "variant", "design", "n"])
    table = table.sort_index().loc["refute_f4", "fitted"]

    def here(rho, n):
        cell = ridge.loc[f"D3_rho{100 * rho:.0f}", n, "F5"]
        return f"{cell.coverage_default:.0%} and {cell.coverage_prewhitened:.0%}"

    def there(rho, n):
        cell = table.loc[f"rho_u={rho},rho_e={rho}", n]
        return f"{cell.coverage_nw:.0%} and {cell.coverage_prewhite:.0%}"

    stated(
        f"{here(0.8, 500)} at an autocorrelation of 0.8 in both disturbances (there "
        f"{there(0.8, 500)}), and {here(0.95, 500)} at 0.95 (there {there(0.95, 500)})",
        f"they cover less often than there: {here(0.8, 200)} against {there(0.8, 200)}",
    )


def test_the_run(stated, cells):
    record = json.loads((ARCHIVE / "provenance.json").read_text())
    source, versions = record["source"], record["source"]["versions"]
    peak = max(int(run["memory_peak"].split()[0]) for run in record["runs"].values())
    checked = sum(study["rows"] for study in record["one_worker_check"].values())
    stated(
        f"an export of commit `{source['source_commit']}`",
        f"of which at most {peak / 1024:.1f} GiB were used",
        f"with one worker, {checked:,} rows in all",
        f"`draws.csv.gz` holds all {cells.attempted.sum():,.0f} rows",
        f"with temporalcv {versions['temporalcv']}, numpy {versions['numpy']}, pandas "
        f"{versions['pandas']}, scipy {versions['scipy']} and scikit-learn "
        f"{versions['scikit-learn']}",
    )
