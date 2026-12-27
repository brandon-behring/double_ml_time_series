"""The numbers in the README of the fold-geometry study follow from its archived tables (#116).

Most tests write sentences of the README from the tables and look for them in the text. The last
ones compute parts of ``after_the_results.csv`` again. These tests were written after the run, and
those in ``test_fold_geometry_archive.py`` before it.
"""

import functools
import importlib.util
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts import validate_fold_geometry as study

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "docs/audits/2026-12-26_fold_geometry"
ALL_DRAWS = ARCHIVE / "draws.csv.gz"
REVIEW = ROOT / "docs/audits/2026-11-22_mathematical_review"
WITH_A_RELATION = ["D1_rho00", "D1_rho80", "D1_rho95", "D2"]


def read(name):
    return pd.read_csv(ARCHIVE / f"{name}.csv", float_precision="round_trip")


def in_one_line(path):
    return " ".join(path.read_text("utf-8").split())


def span(values, form):
    return f"{min(values):{form}} to {max(values):{form}}"


def the_row(table, **where):
    """The one row of the table with these values."""
    for column, value in where.items():
        table = table[table[column] == value]
    assert len(table) == 1, where
    return table.iloc[0]


@pytest.fixture(scope="module")
def stated():
    """A check that the README holds each phrase, wherever its lines break."""
    text = in_one_line(ARCHIVE / "README.md")

    def check(*phrases):
        assert [phrase for phrase in phrases if phrase not in text] == []

    return check


@pytest.fixture(scope="module")
def further():
    """The checks made after the results, with the leak in units of the estimate's SD."""
    table = read("after_the_results")
    table["in_sd"] = table["mean"] / table.sd_of_estimate
    table["band"] = study.MULTIPLE * table.mcse / table.sd_of_estimate
    return table.set_index("check")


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


@pytest.mark.tier1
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


@pytest.mark.tier1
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
    forward, two_sided = (local.leak.xs(arm, level="arm") for arm in ("F20", "T20"))
    assert len(forward) == 8 and (two_sided < forward).all() and (forward < 0).all()
    stated("20 forward folds leak less than 20 two-sided folds in all eight cells")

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
    assert left["D1_rho80", "statistic"] < 0.5 and 1 - left["D1_rho95", "statistic"] < 1 / 3
    stated(
        "A buffer of 8 rows removed most of the leak where the memory was 5 rows, and less than a "
        "third of it where the memory was 20"
    )


@pytest.mark.tier1
def test_the_leaks_without_a_split_and_the_sharpness_of_the_controls(stated, rules):
    assert (rules.loc[["P2b", "P6b"]].statistic < 0).all()
    largest = rules.loc["P2b"].nsmallest(1, "statistic").iloc[0]
    assert (largest.learner, largest.design) == ("tknn5", "D1_rho00")
    ridge = (rules.loc["P6b"].statistic / rules.loc["P6b"].sd).abs().max()
    stated(
        f"`tknn5` by {largest.statistic:.2f} in D1(0), and ridge by up to {ridge:.2f} SD",
        f"`tknn5` without one leaks by {largest.statistic:.2f}",
    )
    own = rules.loc["P6b"]
    above = own.statistic.abs() - study.MULTIPLE * own.mcse > 0.05 * own.sd
    stated(f"For ridge {above.sum()} of the {len(own)} cells are shown to be above 0.05 SD")

    controls = rules.loc["P1"]
    sharpness = study.MULTIPLE * controls.mcse / controls.sd
    is_ridge = controls.learner == "ridge"
    stated(
        f"In the {len(controls)} rules of P1 4 MCSE are {span(sharpness[is_ridge], '.2f')} SD for "
        f"ridge and {span(sharpness[~is_ridge], '.2f')} SD for the local learners"
    )


@functools.cache
def leak_weights(rho, n):
    """What each pair of rows of D1(rho) adds to the leak, before the division by the training rows.

    It is the covariance of the pair times the numerator of the weight in the protocol's
    Appendix A, step 7. Kept for each pair of ``rho`` and ``n``: every arm of a design uses the
    same matrix.
    """
    lag = np.abs(np.subtract.outer(np.arange(n), np.arange(n)))
    covariance = np.where(lag > 0, (1 - rho) * rho ** np.maximum(lag - 1.0, 0), 0)
    return (1 + 2 * 0.8**lag) * covariance


def leak_of_ridge(rho, n, arm, training_rows):
    """The leak in D1(rho), up to a factor, with the weights of the protocol's Appendix A, step 7.

    ``training_rows`` counts the rows of a fold. None takes all rows of the series.
    """
    leak = leak_weights(rho, n)
    return sum(
        leak[np.ix_(test, train)].sum() / (training_rows(train) if training_rows else n)
        for train, test in study.folds(arm, n)
    ) / study.scored_rows(arm, n)


@pytest.mark.tier1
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

    split = ridge.drop(index="IS", level="arm").loc[WITH_A_RELATION]
    share, error = split.leak_in_sd.abs(), study.MULTIPLE * split.mcse_leak / split.sd_over_pairs
    below = (share + error <= 0.05).groupby("n").agg(["sum", "size"])
    stated(
        "below 0.05 SD in {} of {} cells at 500 rows".format(*below.loc[500]),
        "and in {} of {} at 200 rows".format(*below.loc[200]),
        "At 200 rows the study does not settle it: {} of {} cells".format(*below.loc[200]),
        f"and the largest estimate is {share.max():.2f}",
        f"and the largest is {share.max():.2f} SD",
    )
    above = share[share > 0.05].index
    assert {(n, arm[1:]) for _, n, arm in above} == {(200, "20")} and len(above) == 4
    stated("Four estimates are above 0.05 SD, all at 200 rows with 20 folds")
    protocol = in_one_line(study.PROTOCOL)
    assert "The largest forecast is 0.022 SD (F20, `rho` = 0.95" in protocol
    assert "500 rows the same forecast is 0.042 SD and at 200 rows 0.08 SD" in protocol
    stated("about twice its forecast of 0.022 SD", "The largest forecasts were 0.04 and 0.08 SD")

    leak = split.leak.abs().unstack("arm")
    more = pd.concat([leak[f"F{k}"] > leak[f"T{k}"] for k in (5, 10, 20)])
    stated(f"folds of the same number in {more.sum()} of {len(more)} comparisons. The first blocks")
    for times, count in (("is {} times that of two-sided ones", len), ("be {} times", None)):
        ratio = [
            leak_of_ridge(rho, n, f"F{k}", count) / leak_of_ridge(rho, n, f"T{k}", count)
            for rho in (0.0, 0.8, 0.95)
            for n in study.SIZES
            for k in (5, 10, 20)
        ]
        stated(times.format(span(ratio, ".2f")))

    excess = [
        ridge.bias.xs(f"T{k}", level="arm").abs() - ridge.bias.xs(f"F{k}", level="arm").abs()
        for k in (5, 10, 20)
    ]
    excess = pd.concat(excess)
    stated(
        f"same number by at most {excess.max():.4f}, in {len(excess)} comparisons",
        f"Here it is at most {excess.max():.4f}, without a gap",
    )
    two_sided, forward = (ridge.loc["D1_rho00", 200, arm] for arm in ("T5", "F5"))
    stated(
        "In D1(0) with 200 rows and five folds it is smaller: "
        f"{two_sided.bias:+.4f} against {forward.bias:+.4f}. The twins have "
        f"{two_sided.twin_bias:+.4f} and {forward.twin_bias:+.4f}"
    )


@pytest.mark.tier1
def test_the_errors_of_ridge(stated, ridge):
    error = ridge.rmse.unstack("arm")
    names = {"F": "Forward", "T": "Two-sided", "N": "Neighbours left out"}
    names |= {"R": "Reverse", "P": "Progressive"}
    shown = ("F10", "F20", "T5", "T10", "T20", "N10", "R5", "P5", "IS")
    assert len(error.columns.difference(["F5", *shown])) == 7
    stated("for eight cross-fitted layouts and for no split. The other seven are in `tables.txt`")
    for arm in shown:
        ratio = error[arm] / error.F5
        numbers = [f"{x:.2f}" for x in (ratio.min(), ratio.median(), ratio.max())]
        below = str((ratio < 1).sum())
        name = "No split" if arm == "IS" else f"{names[arm[0]]}, {arm[1:]}"
        stated(f"| {name} | {' | '.join([*numbers, below])} |")
    others = error.drop(columns="IS").min(axis=1)
    beside = error.IS / others
    stated(
        f"of all seventeen layouts in {(beside < 1).sum()} of the {len(beside)} combinations",
        f"Its error is {span(beside, '.2f')} times that of the best cross-fitted layout, with a "
        f"median of {beside.median():.2f}",
    )
    most = ridge.leak.loc[WITH_A_RELATION].abs().unstack("arm").idxmax(axis=1)
    stated(f"leaks most in {(most == 'IS').sum()} of the {len(most)} cells with a relation")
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


@pytest.mark.tier1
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
    ten = pairs.set_index(["learner", "design", "n", "two_sided", "buffered"]).sort_index()
    ten = ten.loc["tknn5", "D1_rho80", 1000, "T10", "N10"]
    stated(f"ten folds in place of twenty the change is {abs(ten.difference / ten.sd):.2f} SD")
    without, buffered = (cells.loc["A", "tknn5", "D1_rho80", 1000, arm] for arm in ("T20", "N20"))
    assert f"{without.sd_bias:.3f}" == f"{buffered.sd_bias:.3f}"
    assert without.leak < 0 < without.twin_bias
    stated(
        f"mean squared error from {without.rmse:.3f} to {buffered.rmse:.3f}: the leak and",
        f"the standard deviation stays at {without.sd_bias:.3f}",
    )


@pytest.mark.tier1
def test_the_forest(stated, cells, rules, further):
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
    layouts = [arm for arm in study.study_cells("F")[3] if arm.endswith("10")]
    assert len(layouts) == 5
    stated("on six layouts: F5, F10, P10, R10, T10 and N10")
    bias, twin = (forest[x].droplevel("n").unstack("arm") for x in ("bias", "twin_bias"))
    for estimate in (bias, twin):
        assert (estimate[layouts].abs().idxmin(axis=1) == "F10").all()
    stated(
        "{:+.4f} in D1(0.8), {:+.4f} in D1(0.95) and {:+.4f} in D2".format(*bias.F10),
        "two-sided folds have {:+.4f}, {:+.4f} and {:+.4f}".format(*bias.T10),
        "({:+.4f}, {:+.4f} and {:+.4f} against ".format(*twin.F10)
        + "{:+.4f}, {:+.4f} and {:+.4f})".format(*twin.T10),
        "on earlier rows only, have {:+.4f}, {:+.4f} and {:+.4f}".format(*bias.P10),
    )
    rmse = forest.rmse.droplevel("n").unstack("arm")
    paired = further.loc["paired"].set_index("quantity")
    error = paired.loc["squared_error"]
    stated(
        f"two-sided folds is {span(1 - rmse.T10 / rmse.F10, '.0%')} below",
        f"in squared error are {span((error['mean'] / error.mcse).abs(), '.1f')} MCSE",
        "ten forward folds had a smaller bias than ten two-sided ones,** by "
        f"{span(bias.T10.abs() - bias.F10.abs(), '.3f')} at 500 rows",
    )
    beside = (bias.P10 - bias.T10).abs()
    assert (beside < 0.2 * bias.T10.abs()).all() and (bias.P10.abs() > bias.F10.abs()).all()
    stated("had as much bias as two-sided ones", "had as much bias as two-sided ones. The smaller")
    assert np.allclose(paired.loc["estimate", "mean"], bias.T10 - bias.F10)


@pytest.mark.tier1
def test_the_intervals(stated, ridge, rules, further):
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
    design, n = change.idxmin()
    assert (design, n) == ("D3_rho95", 200)
    here = default.loc[design, n]
    again = the_row(further.loc["further series"], design=design, layout="T5 - F5")
    assert again["mean"] < -study.MULTIPLE * again.mcse
    stated(
        f"The largest loss is in D3(0.95) with {n} rows, {here.T5:.0f} against {here.F5:.0f} series",
        f"In {again.series:,} further series of that design it is {-100 * again['mean']:.1f} points",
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
    stated("none of the seven intervals reached 900 in D3(0.95) on any cross-fitted layout")
    other = covered.drop(index=list(designs), level="design").stack().groupby("n")
    small, middle, large = (span(values, ".0f") for _, values in other)
    stated(f"in {small} series at 200 rows, {middle} at 500 and {large} at 1,000")


@pytest.mark.tier1
def test_the_comparison_with_chapter_5(stated, ridge, further):
    """The chapter's table is the review's study ``refute_f4``."""
    table = pd.read_csv(REVIEW / "summary.csv")
    for rho in (0.8, 0.95):
        row = []
        for n in (200, 500):
            here = ridge.loc[f"D3_rho{100 * rho:.0f}", n, "F5"]
            design = f"rho_u={rho},rho_e={rho}"
            there = the_row(table, study="refute_f4", variant="fitted", design=design, n=n)
            row.append(f"{here.coverage_default:.0%} and {here.coverage_prewhitened:.0%}")
            row.append(f"{there.coverage_nw:.0%} and {there.coverage_prewhite:.0%}")
        stated(f"| {rho} | {' | '.join(row)} |")
    again = [
        the_row(further, design="D3_rho80", layout="F5", quantity=f"covered_{name}")
        for name in ("default", "prewhitened")
    ]
    stated(
        f"in {again[0].series:,} further series of the same design the two cover in "
        "{:.0%} and {:.0%}".format(*(row["mean"] for row in again))
    )

    chapter = in_one_line(ROOT / "chapters/chapter_05.tex")
    bound = (
        "with ridge regressions and a gap of two dates, the bias exceeded that of forward folds by "
    )
    assert bound + "at most 0.003 in 24 settings" in chapter
    stated("The chapter says by at most 0.003, with a gap of two dates")

    lags = table[table.study == "refute_f3"]
    lags = lags.set_index(["design", "n", "variant"]).coverage_nw.unstack("variant")
    gain = 100 * (lags.two_sided_gap2 - lags.forward_gap0)
    persistent = gain.index.get_level_values("design").isin(
        ["E_complete_rho95", "E2_complete_rho95_x95"]
    )
    stated(
        f"by {span(gain[persistent], '.0f')} points where complete lags met an autocorrelation of "
        f"0.95. Elsewhere the change was between {gain[~persistent].min():.0f} and "
        f"{gain[~persistent].max():+.0f} points, and downward in {(gain[~persistent] < 0).sum()} of "
        f"{(~persistent).sum()} cells"
    )
    review = in_one_line(REVIEW / "README.md")
    assert "| | x AR 0.98: bias | Default coverage |" in review
    assert "| Default forest, forward | **+0.746** | **5.8%** |" in review
    assert "| Forest, two-sided, gap 5 | +0.369 | 35.0% |" in review
    stated(
        "covered in 5.8% of the series with forward folds, and in 35.0% with two-sided folds and a "
        "gap of five dates, where a confounder had an autocorrelation of 0.98"
    )


@pytest.mark.tier1
def test_the_checks_after_the_results(stated, further):
    leak = further.loc["two learners"].set_index(
        ["design", "layout", "outcome_learner", "treatment_learner"]
    )
    detected = leak["mean"].abs() > study.MULTIPLE * leak.mcse
    same = leak.index.get_level_values(2) == leak.index.get_level_values(3)
    assert not detected[same].any() and not detected.loc["D5"].any()
    local = leak["mean"].xs(("tknn5", "ridge"), level=(2, 3))
    of_layout = {
        arm: [local[design, arm] for design in ("D3_rho80", "D3_rho95")]
        for arm in ("T20", "F20", "N20")
    }
    assert not detected["D3_rho80", "N20", "tknn5", "ridge"]
    stated(
        "the leak was {:.2f} in D3(0.8) and {:.2f} in D3(0.95)".format(*of_layout["T20"]),
        "With forward folds it was {:.2f} and {:.2f}".format(*of_layout["F20"]),
        "took the leak in D3(0.8) from {:.2f} to {:.2f}, and in D3(0.95) from {:.2f} to {:.2f}".format(
            *itertools.chain(*zip(of_layout["T20"], of_layout["N20"], strict=True))
        ),
    )
    forest = leak[leak.index.isin(["F10", "T10"], level="layout")]
    mixed = forest[forest.index.get_level_values(2) != forest.index.get_level_values(3)]
    assert len(mixed) == 4 and not detected[mixed.index].any()
    stated(f"where 4 MCSE are {span(mixed.band, '.2f')} SD")

    one = further.loc["one learner"].set_index(["outcome_learner", "layout", "controls"])
    found = one["mean"].abs() > study.MULTIPLE * one.mcse
    assert list(one.index[found]) == [("forest", "T10", 3)] and len(one) == 6
    dated = one.loc["forest", "T10", 3]
    stated(
        f"it leaked by {dated['mean']:+.2f}, or {dated.in_sd:.1f} SD, on ten two-sided folds",
        f"or with `tknn5`, where 4 MCSE are {span(one.band[~found], '.2f')} SD",
    )

    ridge = further.loc["more controls"].set_index(["layout", "controls"])
    assert (ridge["mean"] < 0).all()
    two_sided, forward = (ridge.loc[arm] for arm in ("T20", "F20"))
    assert list(two_sided.index) == [2, 10, 20]
    stated(
        "leaked by {:.2f} SD with two controls, {:.2f} with ten and {:.2f} with twenty".format(
            *two_sided.in_sd.abs()
        ),
        "With 20 forward folds it was {:.2f}, {:.2f} and {:.2f}".format(*forward.in_sd.abs()),
        f"where 4 MCSE are {span(forward.band, '.2f')}.",
    )


@pytest.mark.tier1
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
        "Its samples have a seed of their own, 20261226",
        f"with temporalcv {versions['temporalcv']}, numpy {versions['numpy']}, pandas "
        f"{versions['pandas']}, scipy {versions['scipy']} and scikit-learn "
        f"{versions['scikit-learn']}",
    )


@pytest.fixture(scope="module")
def after():
    """The script behind ``after_the_results.csv``."""
    path = ARCHIVE / "after_the_results.py"
    spec = importlib.util.spec_from_file_location("after_the_results", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FOREST = (3, 4)  # the places of the checks with a forest, half a minute each
CHECKS = [
    pytest.param(check, marks=pytest.mark.tier3 if check in FOREST else pytest.mark.tier2)
    for check in range(9)
]


@pytest.mark.parametrize("check", CHECKS)
def test_the_first_series_of_each_check_are_computed_again(after, check):
    assert len(after.CHECKS) == len(CHECKS)
    assert ("forest" in str(after.CHECKS[check])) == (check in FOREST)
    found = [after.one((check, series)) for series in range(after.FIRST)]
    again = {key: np.mean([series[key][0] for series in found]) for key in found[0]}
    stored = read("after_the_results").set_index(after.KEYS)["first"]
    assert {key: stored[key] for key in again} == pytest.approx(again, rel=1e-9)


@pytest.mark.tier3
@pytest.mark.skipif(
    not ALL_DRAWS.exists(),
    reason="needs draws.csv.gz, which is attached to the release 1.2.0, in the archive's folder",
)
def test_the_paired_differences_follow_from_all_draws(after):
    again = pd.DataFrame(after.paired(study.read_draws(ALL_DRAWS)))
    stored = read("after_the_results")
    stored = stored[stored.check == "paired"].reset_index(drop=True)
    pd.testing.assert_frame_equal(again, stored, rtol=1e-12)
