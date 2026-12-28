"""Replay, failure-accounting, gate and archive checks for the scheduled paired stress study."""

import hashlib
import io
import json
import platform
import re
import sys
from pathlib import Path
from statistics import NormalDist
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
import scipy
import sklearn
import temporalcv
from scipy.stats import beta
from scipy.stats import t as t_dist
from sklearn.linear_model import Ridge, RidgeCV

import dml_ts
from scripts import validate_falsification as study
from scripts.validate_falsification import (
    CONFIG,
    METHODS,
    TARGET,
    check_controls,
    compare_with_archive,
    run_study,
    summarize,
)

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "docs/audits/2026-11-19_time_series_dml"
PROTOCOL = ROOT / "docs/plans/active/2026-11-30_falsification_protocol.md"
METHODS_FLAT = [method for methods in METHODS.values() for method in methods]
N_METHODS = len(METHODS_FLAT)
LAST_PANEL = "unit_week_effects_two_way_se"
DRAW_COLUMNS = ["replication", "scenario", "method", "estimate", "se", "covered", "failure"]
OUTPUTS = ("stress-draws.csv.gz", "stress-summary.csv", "stress-provenance.json")


# --------------------------------------------------------------------------------------------
# The live study: replay, the data it feeds the estimators, and its failure paths
# --------------------------------------------------------------------------------------------


@pytest.mark.tier2
def test_replay_across_workers_and_seeds():
    """Nine replications span three chunks of the pool; one and two workers agree exactly."""
    sequential = run_study(9, 1, 20261120)
    parallel = run_study(9, 2, 20261120)
    pd.testing.assert_frame_equal(sequential, parallel, check_exact=True)
    assert N_METHODS == 9
    assert len(parallel) == 9 * N_METHODS
    assert parallel.failure.eq("").all()
    # No replication repeats another, and another master seed gives other draws.
    estimates = parallel.pivot(index="replication", columns="method", values="estimate")
    assert not estimates.duplicated().any()
    other = run_study(1, 1, 20261121).set_index("method").estimate
    assert (other != parallel.loc[parallel.replication == 0].set_index("method").estimate).all()


def _protocol_inputs(master_seed: int, rep: int) -> dict:
    """The four scenarios' data, written from the protocol's section 3.

    The order of the draws within a stream, the coding of the binary control and which stratum
    gets the high propensity are not in that section; they are the script's.
    """
    streams = np.random.SeedSequence([master_seed, rep]).spawn(4)
    data: dict = {}

    rng = np.random.default_rng(streams[0])
    x = rng.normal(size=(360, 2))
    shocks = rng.normal(size=(360, 2))
    for i in range(1, 360):
        shocks[i] = 0.8 * shocks[i - 1] + 0.6 * shocks[i]
    t = x[:, 0] + shocks[:, 0]
    data["serial"] = (2.0 * t + x[:, 1] + shocks[:, 1], t, x)

    rng = np.random.default_rng(streams[1])
    x = rng.choice([-1.0, 1.0], size=(360, 1))
    uniforms, noise = rng.random(360), rng.normal(size=360)
    for name, propensity in (
        ("balanced", np.full(360, 0.5)),
        ("weak", np.where(x[:, 0] > 0, 0.95, 0.05)),
    ):
        t = (uniforms < propensity).astype(float)
        data[name] = (2.0 * t + x[:, 0] + noise, t, x)

    rng = np.random.default_rng(streams[2])
    unit, week = np.repeat(np.arange(24), 16), np.tile(np.arange(16), 24)
    x = rng.normal(size=(384, 2))
    t = x[:, 0] + rng.normal(size=16)[week] + rng.normal(size=384)
    unit_effect = rng.normal(size=24)[unit]
    y = 2.0 * t + x[:, 1] + unit_effect + rng.normal(size=16)[week] + rng.normal(size=384)
    data["weekly_shocks"] = (y, t, x, unit, week)

    rng = np.random.default_rng(streams[3])
    x = rng.normal(size=(360, 2))
    u = rng.normal(size=360)
    t = x[:, 0] + u + rng.normal(size=360)
    y = 2.0 * t + x[:, 1] + u + rng.normal(size=360)
    data["observed_only"] = (y, t, x)
    data["include_confounder"] = (y, t, np.column_stack([x, u]))
    return data


@pytest.mark.tier2
@pytest.mark.parametrize("key", [(1, 0), (1, 1), (20261130, 7)])
def test_each_estimator_receives_the_protocols_draws_and_arguments(monkeypatch, key):
    """Every fit gets the arrays the protocol describes, with the arguments it names."""
    calls: dict = {"temporal": [], "lag_zero": [], "plr": [], "panel": []}
    scores = np.arange(5.0)

    class Temporal:
        def __init__(self, **kwargs):
            calls["temporal"].append({"kwargs": kwargs})

        def fit(self, y, t, x):
            calls["temporal"][-1]["data"] = (y, t, x)
            return SimpleNamespace(theta=TARGET, se=1.0, influence_scores=scores)

    def lag_zero(given, **kwargs):
        calls["lag_zero"].append((given, kwargs))
        return SimpleNamespace(se=1.0)

    def plr(y, t, x, **kwargs):
        calls["plr"].append({"data": (y, t, x), "kwargs": kwargs})
        return SimpleNamespace(theta=TARGET, se=1.0)

    class Panel:
        def __init__(self, **kwargs):
            calls["panel"].append({"kwargs": kwargs})

        def fit(self, *data):
            calls["panel"][-1]["data"] = data
            return SimpleNamespace(theta=TARGET, se=1.0)

    monkeypatch.setattr(study, "TemporalPLRDML", Temporal)
    monkeypatch.setattr(study, "newey_west_se", lag_zero)
    monkeypatch.setattr(study, "double_ml", plr)
    monkeypatch.setattr(study, "PanelDML", Panel)
    rows = study.run_replication(key)
    expected = _protocol_inputs(*key)

    def same(given, wanted):
        assert len(given) == len(wanted)
        for a, b in zip(given, wanted, strict=True):
            np.testing.assert_array_equal(a, b)

    assert [(row[1], row[2]) for row in rows] == [
        (scenario, method) for scenario, methods in METHODS.items() for method in methods
    ]
    ridges = []

    def without_ridge(kwargs, names):
        """The other arguments, after noting that each named one is the ridge of 1.1.4."""
        for name in names:
            assert type(kwargs[name]) is Ridge, name
            assert kwargs[name].get_params() == Ridge(alpha=1.0).get_params(), name
            ridges.append(kwargs[name])
        return {key: value for key, value in kwargs.items() if key not in names}

    (temporal,) = calls["temporal"]
    assert without_ridge(temporal["kwargs"], ("model_y", "model_t")) == {
        "n_lags": 0,
        "n_splits": 3,
        "random_state": 42,
    }
    same(temporal["data"], expected["serial"])
    ((given, kwargs),) = calls["lag_zero"]
    assert given is scores and kwargs == {"bandwidth": 0}
    assert len(calls["plr"]) == 4
    for call, name in zip(
        calls["plr"], ["balanced", "weak", "observed_only", "include_confounder"], strict=True
    ):
        assert without_ridge(call["kwargs"], ("model",)) == {"n_folds": 3, "random_state": 42}
        same(call["data"], expected[name])
    # One unfitted object for each nuisance model of each fit: two of the series, four of the rows.
    assert len({id(ridge) for ridge in ridges}) == len(ridges) == 6
    assert [(c["kwargs"]["fixed_effects"], c["kwargs"]["inference"]) for c in calls["panel"]] == [
        ("individual", "unit_cluster"),
        ("twoway", "unit_cluster"),
        ("twoway", "two_way_cluster"),
    ]
    learners = []
    for call in calls["panel"]:
        same(call["data"], expected["weekly_shocks"])
        kwargs = call["kwargs"]
        assert set(kwargs) == {
            "nuisance",
            "model_y",
            "model_t",
            "fixed_effects",
            "inference",
            "n_folds",
            "random_state",
        }
        assert kwargs["nuisance"] == "basis_within"
        assert (kwargs["n_folds"], kwargs["random_state"]) == (3, 42)
        for name in ("model_y", "model_t"):
            assert type(kwargs[name]) is RidgeCV
            np.testing.assert_array_equal(kwargs[name].alphas, np.logspace(-3, 3, 13))
            learners.append(kwargs[name])
    assert len({id(learner) for learner in learners}) == 6


@pytest.mark.tier1
def test_the_critical_value_is_the_two_sided_95_percent_one():
    assert study.CRITICAL == NormalDist().inv_cdf(0.975)
    assert study.NOMINAL == 0.95


@pytest.mark.tier2
def test_lag_zero_failure_leaves_the_hac_row_as_it_was(monkeypatch):
    clean = study.run_study(1, 1, 123).set_index("method")

    def fail(*args, **kwargs):
        raise ValueError("deliberate lag-zero failure")

    monkeypatch.setattr(study, "newey_west_se", fail)
    draws = study.run_study(1, 1, 123).set_index("method")
    assert len(draws) == N_METHODS
    assert draws.loc["lag0", "failure"] == "ValueError: deliberate lag-zero failure"
    assert draws.loc["lag0", ["estimate", "se", "covered"]].isna().all()
    pd.testing.assert_frame_equal(
        draws.drop(index="lag0"), clean.drop(index="lag0"), check_dtype=False, check_exact=True
    )
    assert draws.loc["hac", "failure"] == "" and draws.loc["hac", "se"] > 0


@pytest.mark.tier2
@pytest.mark.parametrize("se", [0.0, -1.0, np.nan, np.inf])
def test_a_temporal_fit_without_a_valid_hac_se_fails_the_hac_row_alone(monkeypatch, se):
    class Degenerate:
        def __init__(self, **kwargs):
            pass

        def fit(self, *args):
            return SimpleNamespace(theta=TARGET, se=se, influence_scores=np.arange(5.0))

    monkeypatch.setattr(study, "TemporalPLRDML", Degenerate)
    monkeypatch.setattr(study, "newey_west_se", lambda scores, **kwargs: SimpleNamespace(se=1.0))
    draws = study.run_study(1, 1, 123).set_index("method")
    assert draws.loc["hac", "failure"] == "Non-finite estimate or nonpositive SE"
    assert draws.loc["hac", ["estimate", "se", "covered"]].isna().all()
    assert draws.loc["lag0", "failure"] == "" and draws.loc["lag0", "covered"] == 1


@pytest.mark.tier2
def test_the_study_runs_with_one_numerical_thread(monkeypatch):
    limits = []

    class Limit:
        def __init__(self, *args, **kwargs):
            limits.append((args, kwargs))

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    monkeypatch.setattr(study, "threadpool_limits", Limit)
    study.run_study(1, 1, 123)
    assert limits == [((), {"limits": 1})]


@pytest.mark.tier2
@pytest.mark.parametrize("error", [ValueError, np.linalg.LinAlgError])
def test_a_failed_temporal_fit_fails_both_serial_rows(monkeypatch, error):
    class Failing:
        def __init__(self, **kwargs):
            pass

        def fit(self, *args):
            raise error("deliberate temporal failure")

    monkeypatch.setattr(study, "TemporalPLRDML", Failing)
    draws = study.run_study(1, 1, 123).set_index("method")
    assert len(draws) == N_METHODS
    for method in ("lag0", "hac"):
        assert draws.loc[method, "failure"] == f"{error.__name__}: deliberate temporal failure"
        assert draws.loc[method, ["estimate", "se", "covered"]].isna().all()
    assert draws.drop(index=["lag0", "hac"]).failure.eq("").all()


@pytest.mark.tier2
@pytest.mark.parametrize("error", [ValueError, np.linalg.LinAlgError])
@pytest.mark.parametrize("message", ["deliberate fit failure", "", "NA"])
def test_a_fit_that_raises_is_a_failed_row_and_never_a_covered_one(monkeypatch, error, message):
    """The failure cell names the exception's type, so an empty message is still a failure."""

    def fail(*args, **kwargs):
        raise error(message)

    monkeypatch.setattr(study, "double_ml", fail)
    draws = study.run_study(2, 1, 123)
    failed = draws.scenario.isin(["overlap", "hidden_confounder"])
    assert failed.sum() == 2 * 4
    assert draws.loc[failed, "failure"].eq(f"{error.__name__}: {message}").all()
    assert draws.loc[failed, ["estimate", "se", "covered"]].isna().all().all()
    assert draws.loc[~failed, "failure"].eq("").all()
    # The summary reads the same before and after the draws go through a CSV file.
    for table in (draws, pd.read_csv(io.StringIO(draws.to_csv(index=False)))):
        rows = summarize(table).set_index("method")
        for method in ("balanced", "weak", "observed_only", "include_confounder"):
            assert tuple(rows.loc[method, ["attempted", "successful", "failed", "covered"]]) == (
                2,
                0,
                2,
                0,
            )
            assert rows.loc[method, "coverage_of_attempted"] == 0
            assert not rows.loc[method, "nominal_in_interval"]
        assert rows.loc["hac", "failed"] == 0


@pytest.mark.tier2
@pytest.mark.parametrize("error", [TypeError, RuntimeError, AttributeError, KeyError])
def test_an_error_that_is_not_a_fit_failure_stops_the_study(monkeypatch, error):
    def fail(*args, **kwargs):
        raise error("a programming error, not a failed fit")

    monkeypatch.setattr(study, "double_ml", fail)
    with pytest.raises(error):
        study.run_study(1, 1, 123)


@pytest.mark.tier2
@pytest.mark.parametrize(
    ("theta", "se"),
    [
        (TARGET, 0.0),
        (TARGET, -1.0),
        (TARGET, np.inf),
        (TARGET, np.nan),
        (np.nan, 1.0),
        (np.inf, 1.0),
    ],
)
def test_a_fit_without_a_valid_interval_is_a_failed_row(monkeypatch, theta, se):
    class Degenerate:
        def __init__(self, **kwargs):
            pass

        def fit(self, *args):
            return SimpleNamespace(theta=theta, se=se)

    monkeypatch.setattr(study, "PanelDML", Degenerate)
    draws = study.run_study(1, 1, 123)
    panel = draws.loc[draws.scenario == "weekly_shocks"]
    assert len(panel) == 3
    assert panel.failure.eq("Non-finite estimate or nonpositive SE").all()
    assert panel[["estimate", "se", "covered"]].isna().all().all()
    assert draws.loc[draws.scenario != "weekly_shocks", "failure"].eq("").all()


# --------------------------------------------------------------------------------------------
# The summary: denominators, pairing and the exact interval
# --------------------------------------------------------------------------------------------


def _draws(repetitions: int, misses: dict | None = None, failures: dict | None = None):
    """Draws in which every fit covers, except the listed misses and failed fits of a method."""
    misses, failures = misses or {}, failures or {}
    rows = []
    for rep in range(repetitions):
        for scenario, methods in METHODS.items():
            for method in methods:
                if rep in failures.get(method, ()):
                    rows.append((rep, scenario, method, None, None, None, "ValueError: failed"))
                elif rep in misses.get(method, ()):
                    rows.append((rep, scenario, method, TARGET + 10.0, 1.0, 0, ""))
                else:
                    rows.append((rep, scenario, method, TARGET, 1.0, 1, ""))
    return pd.DataFrame.from_records(rows, columns=DRAW_COLUMNS)


def _exact_interval(covered: int, n: int) -> tuple[float, float]:
    """The two-sided 95% Clopper-Pearson interval, from the beta quantiles."""
    lower = 0.0 if covered == 0 else float(beta.ppf(0.025, covered, n - covered + 1))
    upper = 1.0 if covered == n else float(beta.ppf(0.975, covered + 1, n - covered))
    return lower, upper


@pytest.mark.tier1
def test_summary_says_whether_the_nominal_rate_is_inside_the_exact_interval():
    """190 of 200 covers at the nominal rate; 160 of 200 does not, whatever it gains."""
    summary = summarize(
        _draws(200, misses={"lag0": range(120), "hac": range(40), "balanced": range(10)})
    )
    rows = summary.set_index("method")
    assert tuple(rows.loc["hac", ["covered", "coverage"]]) == (160, 0.8)
    assert not rows.loc["hac", "nominal_in_interval"]
    assert rows.loc["hac", "coverage_change"] == pytest.approx(0.4)
    assert tuple(rows.loc["balanced", ["covered", "coverage"]]) == (190, 0.95)
    assert rows.loc["balanced", "nominal_in_interval"]
    assert not rows.loc["lag0", "nominal_in_interval"]
    # 200 of 200: the interval starts above 0.95, so the nominal rate is outside it too.
    assert tuple(rows.loc["weak", ["covered", "coverage"]]) == (200, 1.0)
    assert rows.loc["weak", "coverage_lower"] > 0.95
    assert not rows.loc["weak", "nominal_in_interval"]
    assert summary.nominal_in_interval.dtype == bool
    for method, covered in (("hac", 160), ("balanced", 190), ("lag0", 80), ("weak", 200)):
        lower, upper = _exact_interval(covered, 200)
        assert rows.loc[method, "coverage_lower"] == pytest.approx(lower, abs=1e-12)
        assert rows.loc[method, "coverage_upper"] == pytest.approx(upper, abs=1e-12)


@pytest.mark.tier1
def test_failures_on_either_side_leave_only_complete_pairs_and_successful_denominators():
    """lag0 fails in two replications and hac in two others: six pairs, a change of 3/6."""
    draws = _draws(
        10,
        misses={"lag0": {4, 5, 6}},
        failures={"lag0": {0, 1}, "hac": {2, 3}, LAST_PANEL: {0}},
    )
    rows = summarize(draws).set_index("method")
    assert tuple(rows.loc["lag0", ["attempted", "successful", "failed", "covered"]]) == (
        10,
        8,
        2,
        5,
    )
    assert rows.loc["lag0", "coverage"] == 5 / 8
    assert rows.loc["lag0", "coverage_of_attempted"] == 5 / 10
    assert rows.loc["lag0", "coverage_mcse"] == pytest.approx(np.sqrt(5 / 8 * 3 / 8 / 8))
    lower, upper = _exact_interval(5, 8)
    assert rows.loc["lag0", "coverage_lower"] == pytest.approx(lower, abs=1e-12)
    assert rows.loc["lag0", "coverage_upper"] == pytest.approx(upper, abs=1e-12)
    assert tuple(rows.loc["hac", ["successful", "failed", "covered", "paired_n"]]) == (8, 2, 8, 6)
    assert rows.loc["hac", "coverage_change"] == pytest.approx(3 / 6)
    differences = np.array([1, 1, 1, 0, 0, 0])
    assert rows.loc["hac", "paired_mcse"] == pytest.approx(differences.std(ddof=1) / np.sqrt(6))
    assert rows.loc["hac", "paired_reference"] == "lag0"
    assert tuple(rows.loc[LAST_PANEL, ["attempted", "successful", "failed", "paired_n"]]) == (
        10,
        9,
        1,
        9,
    )
    assert rows.loc[LAST_PANEL, "paired_reference"] == "unit_effects"
    assert rows.loc[LAST_PANEL, "coverage"] == 1.0
    assert rows.loc[LAST_PANEL, "coverage_of_attempted"] == 9 / 10
    # The sampling SD is the sample one (n - 1).
    assert rows.loc["lag0", "empirical_sd"] == pytest.approx(
        np.std([TARGET] * 5 + [TARGET + 10.0] * 3, ddof=1)
    )


@pytest.mark.tier1
def test_summary_refuses_draws_that_do_not_form_one_complete_study():
    draws = _draws(3)
    recovered = pd.read_csv(io.StringIO(draws.to_csv(index=False)))
    report = summarize(draws).set_index("method")
    shuffled = recovered.sample(frac=1, random_state=12)
    pd.testing.assert_frame_equal(summarize(shuffled).set_index("method"), report)
    corrupt = recovered.copy()
    corrupt.loc[0, "covered"] = 1 - corrupt.loc[0, "covered"]
    with pytest.raises(ValueError, match="coverage disagrees"):
        summarize(corrupt)
    corrupt["failure"] = corrupt["failure"].astype(object)
    corrupt.loc[0, "failure"] = "failed"
    with pytest.raises(ValueError, match="failed fit"):
        summarize(corrupt)
    unfinished = recovered.copy()
    unfinished.loc[0, "se"] = -1.0
    with pytest.raises(ValueError, match="successful fit requires"):
        summarize(unfinished)
    with pytest.raises(ValueError, match="Missing, duplicate"):
        summarize(recovered.iloc[:-1])
    with pytest.raises(ValueError, match="Missing, duplicate"):
        summarize(pd.concat([recovered, recovered.iloc[:1]]))
    with pytest.raises(ValueError, match="Missing, duplicate"):
        summarize(recovered.loc[recovered.replication < 2], repetitions=3)
    two_seeds = recovered.assign(master_seed=[1] * (len(recovered) - 1) + [2])
    with pytest.raises(ValueError, match="one master seed"):
        summarize(two_seeds)
    with pytest.raises(ValueError, match="requires replication rows"):
        summarize(recovered.iloc[:0])


# --------------------------------------------------------------------------------------------
# The gate: what check_controls refuses, at which values, and what it does not read
# --------------------------------------------------------------------------------------------


def _passing_summary() -> pd.DataFrame:
    """A summary that satisfies every check of ``check_controls``, row by row."""
    rows = []
    for scenario, methods in METHODS.items():
        for method in methods:
            rows.append(
                {
                    "scenario": scenario,
                    "method": method,
                    "attempted": 500,
                    "successful": 500,
                    "failed": 0,
                    "bias": 0.5 if method == "observed_only" else 0.0,
                    "empirical_sd": 0.3 if method == "weak" else 0.1,
                    "coverage": 0.95,
                    "paired_n": 500,
                    "coverage_change": 0.0 if method == methods[0] else 0.3,
                    "paired_mcse": 0.02,
                }
            )
    return pd.DataFrame(rows)


BIAS_SE = 0.1 / np.sqrt(500)

REFUSED = [
    ("observed_only", "bias", 0.0, "observed_only: estimated bias"),
    ("include_confounder", "bias", 0.5, "include_confounder: estimated bias"),
    ("observed_only", "bias", 0.5 + 4.1 * BIAS_SE, "observed_only: estimated bias"),
    ("include_confounder", "bias", -4.1 * BIAS_SE, "include_confounder: estimated bias"),
    ("observed_only", "bias", np.nan, "observed_only: estimated bias"),
    ("observed_only", "successful", 1, "observed_only: estimated bias"),
    ("hac", "coverage_change", 3.9 * 0.02, "hac: expected a detectable paired coverage gain"),
    ("unit_week_effects", "coverage_change", 0.0, "unit_week_effects: expected a detectable"),
    ("include_confounder", "coverage_change", 4.0 * 0.02, "include_confounder: expected a"),
    ("include_confounder", "paired_n", 1, "include_confounder: expected a detectable"),
    ("hac", "coverage_change", np.nan, "hac: expected a detectable paired coverage gain"),
    ("balanced", "coverage", 455 / 500, "balanced: coverage"),
    ("balanced", "coverage", 495 / 500, "balanced: coverage"),
    ("include_confounder", "coverage", 455 / 500, "include_confounder: coverage"),
    ("include_confounder", "coverage", 495 / 500, "include_confounder: coverage"),
    ("balanced", "successful", 1, "balanced: coverage"),
    ("balanced", "coverage", np.nan, "balanced: coverage"),
    ("weak", "empirical_sd", 0.1, "Weak overlap should increase"),
    ("weak", "empirical_sd", np.nan, "Weak overlap should increase"),
    ("lag0", "failed", 11, "More failed fits than 2% of a row: lag0 11"),
    (LAST_PANEL, "failed", 500, f"More failed fits than 2% of a row: {LAST_PANEL} 500"),
]

ACCEPTED = [
    ("observed_only", "bias", 0.5 + 3.9 * BIAS_SE),
    ("include_confounder", "bias", -3.9 * BIAS_SE),
    ("hac", "coverage_change", 4.1 * 0.02),
    ("unit_week_effects", "coverage_change", 4.1 * 0.02),
    ("balanced", "coverage", 456 / 500),
    ("balanced", "coverage", 494 / 500),
    ("include_confounder", "coverage", 456 / 500),
    ("include_confounder", "coverage", 494 / 500),
    ("weak", "empirical_sd", 0.1 * (1 + 1e-12)),
    (LAST_PANEL, "failed", 10),
]


@pytest.mark.tier1
@pytest.mark.parametrize(("method", "column", "value", "message"), REFUSED)
def test_check_controls_refuses_each_violation_at_its_boundary(method, column, value, message):
    summary = _passing_summary()
    check_controls(summary)
    summary[column] = summary[column].astype(float)
    summary.loc[summary.method == method, column] = value
    with pytest.raises(ValueError, match=re.escape(message)):
        check_controls(summary)


@pytest.mark.tier1
@pytest.mark.parametrize(("method", "column", "value"), ACCEPTED)
def test_check_controls_accepts_a_value_just_inside_each_boundary(method, column, value):
    summary = _passing_summary()
    summary[column] = summary[column].astype(float)
    summary.loc[summary.method == method, column] = value
    check_controls(summary)


@pytest.mark.tier1
def test_check_controls_reads_only_the_cells_its_docstring_lists():
    """Every other cell can hold anything: no coverage of hac or of a panel row is vouched for."""
    checks = CONFIG["checks"]
    assert checks["monte_carlo_se_multiple"] == 4 and checks["max_failed_share"] == 0.02
    assert set(checks["coverage_near_nominal"]) == {"balanced", "include_confounder"}
    assert checks["paired_coverage_gain"] == ["hac", "unit_week_effects", "include_confounder"]
    read = {(method, column) for method in METHODS_FLAT for column in ("attempted", "failed")}
    for method in checks["bias"]:
        read |= {(method, "bias"), (method, "empirical_sd"), (method, "successful")}
    for method in checks["paired_coverage_gain"]:
        read |= {(method, "coverage_change"), (method, "paired_mcse"), (method, "paired_n")}
    for method in checks["coverage_near_nominal"]:
        read |= {(method, "coverage"), (method, "successful")}
    read |= {(method, "empirical_sd") for method in checks["larger_sampling_sd"]}
    summary = _passing_summary()
    numeric = [c for c in summary.columns if c not in ("scenario", "method")]
    summary[numeric] = summary[numeric].astype(float)
    for method in METHODS_FLAT:
        for column in numeric:
            if (method, column) not in read:
                summary.loc[summary.method == method, column] = np.nan
    assert summary.loc[summary.method == "hac", "coverage"].isna().all()
    assert summary.loc[summary.method == LAST_PANEL, "coverage_change"].isna().all()
    check_controls(summary)
    # A coverage of zero in every row whose coverage is not checked changes nothing either.
    summary = _passing_summary()
    summary.loc[~summary.method.isin(checks["coverage_near_nominal"]), "coverage"] = 0.0
    summary.loc[summary.method == LAST_PANEL, "coverage_change"] = -1.0
    check_controls(summary)


# --------------------------------------------------------------------------------------------
# The command line: files, provenance, the comparison with an archive
# --------------------------------------------------------------------------------------------


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _main(monkeypatch, *argv) -> None:
    monkeypatch.setattr(sys, "argv", ["validate_falsification.py", *map(str, argv)])
    study.main()


@pytest.mark.tier2
def test_main_writes_the_same_bytes_twice_and_marks_another_seed_a_pilot(monkeypatch, tmp_path):
    threads = {"OPENBLAS_NUM_THREADS": "3", "OMP_NUM_THREADS": "5", "MKL_NUM_THREADS": "7"}
    for name, value in threads.items():
        monkeypatch.setenv(name, value)
    monkeypatch.delenv("DML_N_JOBS", raising=False)
    for name in ("a", "b"):
        _main(monkeypatch, "--repetitions", 2, "--seed", 9000, "--output", tmp_path / name)
    for output in OUTPUTS:
        assert (tmp_path / "a" / output).read_bytes() == (tmp_path / "b" / output).read_bytes()
    provenance = json.loads((tmp_path / "a" / "stress-provenance.json").read_text())
    assert provenance["pilot"] is True
    assert (provenance["master_seed"], provenance["repetitions"]) == (9000, 2)
    assert provenance["config"] == CONFIG
    assert provenance["script"] == "scripts/validate_falsification.py"
    assert provenance["script_sha256"] == _sha(ROOT / provenance["script"])
    assert provenance["source_commit"] == ""
    assert provenance["threads"] == threads | {"DML_N_JOBS": ""}
    assert provenance["versions"] == {
        "python": platform.python_version(),
        "dml_ts": dml_ts.__version__,
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": scipy.__version__,
        "scikit-learn": sklearn.__version__,
        "temporalcv": temporalcv.__version__,
    }
    for output, digest in provenance["outputs"].items():
        assert _sha(tmp_path / "a" / output) == digest
    draws = pd.read_csv(tmp_path / "a" / "stress-draws.csv.gz")
    assert len(draws) == 2 * N_METHODS and draws.master_seed.eq(9000).all()
    # Only one repetition count of the protocol's seed is the archived run.
    commit = "0123456789abcdef0123456789abcdef01234567"
    _main(monkeypatch, "--repetitions", 2, "--source-commit", commit, "--output", tmp_path / "c")
    again = json.loads((tmp_path / "c" / "stress-provenance.json").read_text())
    assert again["pilot"] is True and again["source_commit"] == commit


@pytest.mark.tier2
def test_main_runs_the_checks_only_when_asked_and_keeps_the_outputs_when_one_fails(
    monkeypatch, tmp_path
):
    seen = []

    def failing_check(summary):
        seen.append(len(summary))
        raise ValueError("deliberate check failure")

    monkeypatch.setattr(study, "check_controls", failing_check)
    _main(monkeypatch, "--repetitions", 2, "--seed", 9000, "--output", tmp_path / "plain")
    assert seen == []
    with pytest.raises(ValueError, match="deliberate check failure"):
        _main(
            monkeypatch,
            "--repetitions",
            2,
            "--seed",
            9000,
            "--check-controls",
            "--output",
            tmp_path / "checked",
        )
    assert seen == [N_METHODS]
    for output in OUTPUTS:
        assert (tmp_path / "checked" / output).stat().st_size > 0
    for arguments in (("--workers", 0), ("--repetitions", 0)):
        with pytest.raises(SystemExit):
            _main(monkeypatch, *arguments, "--output", tmp_path / "refused")


def _archived_draws() -> pd.DataFrame:
    return pd.read_csv(AUDIT / "stress-draws.csv.gz", float_precision="round_trip")


@pytest.mark.tier2
def test_the_script_regenerates_the_archives_first_replications():
    """The archive is tied to the estimators and not only to the script's hash."""
    live = run_study(3, 1, CONFIG["master_seed"])
    stored = _archived_draws()
    stored = stored.loc[stored.replication < 3].reset_index(drop=True)
    assert len(live) == len(stored) == 3 * N_METHODS
    for column in ("replication", "scenario", "method"):
        assert live[column].tolist() == stored[column].tolist()
    assert live.failure.eq("").all() and stored.failure.isna().all()
    np.testing.assert_allclose(live.estimate.astype(float), stored.estimate, rtol=1e-9, atol=0)
    np.testing.assert_allclose(live.se.astype(float), stored.se, rtol=1e-9, atol=0)
    assert live.covered.astype(int).tolist() == stored.covered.astype(int).tolist()


@pytest.mark.tier2
def test_main_rewrites_the_archive_byte_for_byte_from_its_draws(
    monkeypatch, tmp_path, locked_version
):
    """With the archived draws in place of new fits, the writer gives the archived files.

    The summary's bytes are compared under the numpy, SciPy and pandas versions that
    ``uv.lock`` pins. Under others (the weekly unpinned job, #70) its values are compared to
    a relative 1e-9, the provenance is compared with the summary's hash replaced by that of
    the file written, and the test then skips and names the versions if the bytes differ:
    under SciPy 1.18.1 the coverage bounds move by at most 4e-13, relative.
    """
    installed = {"numpy": np.__version__, "scipy": scipy.__version__, "pandas": pd.__version__}
    drifted = {
        name: (found, locked_version(name))
        for name, found in installed.items()
        if locked_version(name) not in (None, found)
    }
    stored = _archived_draws()
    monkeypatch.setattr(
        study, "run_study", lambda repetitions, workers, seed: stored.drop(columns="master_seed")
    )
    for name in study.THREAD_VARIABLES:
        monkeypatch.setenv(name, "1")
    provenance = json.loads((AUDIT / "stress-provenance.json").read_text())
    _main(
        monkeypatch,
        "--check-controls",
        "--compare",
        AUDIT,
        "--source-commit",
        provenance["source_commit"],
        "--output",
        tmp_path,
    )
    draws_name, summary_name = "stress-draws.csv.gz", "stress-summary.csv"
    assert (tmp_path / draws_name).read_bytes() == (AUDIT / draws_name).read_bytes(), draws_name
    same_bytes = (tmp_path / summary_name).read_bytes() == (AUDIT / summary_name).read_bytes()
    if not drifted:
        assert same_bytes, summary_name
    else:
        pd.testing.assert_frame_equal(
            pd.read_csv(tmp_path / summary_name),
            pd.read_csv(AUDIT / summary_name),
            check_exact=False,
            rtol=1e-9,
            atol=0.0,
        )
    rewritten = json.loads((tmp_path / "stress-provenance.json").read_text())
    assert rewritten["pilot"] is False
    unpinned = {"versions"} if same_bytes else {"versions", "outputs"}
    assert {k: v for k, v in rewritten.items() if k not in unpinned} == {
        k: v for k, v in provenance.items() if k not in unpinned
    }
    if not same_bytes:
        # The provenance hashes the summary it wrote; the draws' hash is the archive's.
        written = hashlib.sha256((tmp_path / summary_name).read_bytes()).hexdigest()
        assert rewritten["outputs"] == {**provenance["outputs"], summary_name: written}
        versions = ", ".join(
            f"{n} {found} (uv.lock {lock})" for n, (found, lock) in drifted.items()
        )
        pytest.skip(
            f"{summary_name} equals the archive to a relative 1e-9 but not byte for byte under "
            f"{versions}; its bytes are compared under the lock (#70)"
        )


@pytest.mark.tier2
def test_main_fails_when_asked_to_compare_with_a_run_it_does_not_equal(monkeypatch, tmp_path):
    """Two replications of another seed are not the archived run; the files are kept."""
    with pytest.raises(ValueError, match="this run gives"):
        _main(
            monkeypatch,
            "--repetitions",
            2,
            "--seed",
            9000,
            "--compare",
            AUDIT,
            "--output",
            tmp_path,
        )
    for output in OUTPUTS:
        assert (tmp_path / output).stat().st_size > 0


@pytest.mark.tier2
def test_comparison_with_the_archive_refuses_a_changed_count_or_number():
    summary = summarize(_archived_draws(), repetitions=CONFIG["repetitions"])
    compare_with_archive(summary, AUDIT)
    close = summary.copy()
    close["bias"] = close["bias"] * (1 + 1e-9)
    compare_with_archive(close, AUDIT)
    for column, change, message in (
        ("covered", lambda v: v + 1, "lag0, covered"),
        ("failed", lambda v: v + 1, "lag0, failed"),
        ("mean_se", lambda v: v * (1 + 1e-4), "lag0, mean_se"),
        ("nominal_in_interval", lambda v: not v, "lag0, nominal_in_interval"),
        ("paired_reference", lambda v: "hac", "lag0, paired_reference"),
    ):
        changed = summary.copy()
        changed[column] = changed[column].astype(object)
        changed.loc[0, column] = change(summary.loc[0, column])
        changed[column] = changed[column].astype(summary[column].dtype)
        with pytest.raises(ValueError, match=re.escape(message)):
            compare_with_archive(changed, AUDIT)
    last = summary.copy()
    last.loc[len(last) - 1, "coverage"] = 0.5
    with pytest.raises(ValueError, match="include_confounder, coverage"):
        compare_with_archive(last, AUDIT)
    with pytest.raises(ValueError, match="other rows or columns"):
        compare_with_archive(summary.drop(columns="covered"), AUDIT)
    with pytest.raises(ValueError, match="other rows or columns"):
        compare_with_archive(summary.iloc[:-1], AUDIT)


# --------------------------------------------------------------------------------------------
# The archived run: its summary, the report written from it, and its provenance
# --------------------------------------------------------------------------------------------

LABELS = {
    "lag0": "Persistent scores, lag zero",
    "hac": "Same forward fit, Bartlett HAC",
    "balanced": "Balanced binary assignment",
    "weak": "Weak overlap",
    "unit_effects": "Shared weekly shocks, unit effects",
    "unit_week_effects": "Same panel, unit and week effects",
    "unit_week_effects_two_way_se": "Same fit, unit and week clustering",
    "observed_only": "Hidden common cause, observed controls",
    "include_confounder": "Same data, common cause included",
}


def _report() -> str:
    text = (AUDIT / "10-property-tests-and-falsification.md").read_text().replace("−", "-")
    return " ".join(text.split())


@pytest.mark.tier2
def test_archived_stress_summary_and_report_reproduce_from_draws():
    draws = _archived_draws()
    assert draws.master_seed.unique().tolist() == [CONFIG["master_seed"]]
    summary = summarize(draws, repetitions=CONFIG["repetitions"])
    expected = pd.read_csv(AUDIT / "stress-summary.csv", float_precision="round_trip")
    pd.testing.assert_frame_equal(summary, expected, rtol=1e-12, atol=1e-14)
    check_controls(summary)
    assert set(LABELS) == set(summary.method)
    text = _report()
    for row in summary.itertuples():
        paired = (
            "Reference"
            if row.method == row.paired_reference
            else f"{100 * row.coverage_change:+.1f} pp ({100 * row.paired_mcse:.2f})"
        )
        nominal = "yes" if row.nominal_in_interval else "no"
        reference = (
            f"| {LABELS[row.method]} | {row.bias:+.4f} | {row.empirical_sd:.4f} | "
            f"{row.mean_se:.4f} | {row.covered}/{row.successful} ({row.coverage:.1%}) | "
            f"{nominal} | {paired} |"
        )
        assert reference in text, reference
    attempted, failed = int(summary.attempted.sum()), int(summary.failed.sum())
    assert f"{failed} of the {attempted:,} rows record a failed fit" in text


@pytest.mark.tier2
def test_the_reports_sentences_quote_the_archived_run():
    """Each number of the lead and of the four bullets is rebuilt from the draws."""
    draws = _archived_draws()
    rows = summarize(draws, repetitions=CONFIG["repetitions"]).set_index("method")
    text = _report()
    n = CONFIG["repetitions"]

    def covered(method):
        return f"{int(rows.loc[method, 'covered'])}/{n}"

    def interval(method):
        low, high = rows.loc[method, "coverage_lower"], rows.loc[method, "coverage_upper"]
        return f"{low:.1%} to {high:.1%}"

    panel = draws.loc[draws.scenario == "weekly_shocks"].pivot(
        index="replication", columns="method", values="covered"
    )
    unit, two_way = panel["unit_week_effects"], panel[LAST_PANEL]
    change = two_way - unit
    yes = ["no", "one", "two", "three"][int(rows.nominal_in_interval.sum())]

    def t_covered(method, degrees):
        """Intervals that would cover with a t critical value on the stored estimate and SE."""
        fits = draws.loc[draws.method == method]
        return int((abs(fits.estimate - TARGET) <= t_dist.ppf(0.975, degrees) * fits.se).sum())

    mean_se_to_sd = (
        rows.loc["unit_week_effects", "mean_se"] / rows.loc["unit_week_effects", "empirical_sd"]
    )
    phrases = [
        f"covered the true slope in **{covered('unit_effects')}** replications with unit effects "
        f"alone and in **{covered('unit_week_effects')}** once week effects were absorbed",
        f"two-way clustering of that second fit covered in **{covered(LAST_PANEL)}**",
        f"mean bias **{rows.loc['observed_only', 'bias']:+.4f}** and coverage "
        f"**{covered('observed_only')}**",
        f"the master seed is {CONFIG['master_seed']}",
        f'It is "yes" in {yes} rows only.',
        f"from a mean of {rows.loc['lag0', 'mean_se']:.4f} to {rows.loc['hac', 'mean_se']:.4f}, "
        f"and the interval gains {100 * rows.loc['hac', 'coverage_change']:.1f} points",
        f"covers in {rows.loc['hac', 'coverage']:.1%} of the draws (binomial interval "
        f"{interval('hac')})",
        f"the empirical SD of the estimates, {rows.loc['hac', 'empirical_sd']:.4f}",
        f"({rows.loc['balanced', 'empirical_sd']:.4f} to {rows.loc['weak', 'empirical_sd']:.4f})",
        f"Coverage fell by {-100 * rows.loc['weak', 'coverage_change']:.1f} points, which is "
        f"{-rows.loc['weak', 'coverage_change'] / rows.loc['weak', 'paired_mcse']:.1f} of its "
        "paired Monte Carlo standard errors",
        f"covered in {rows.loc['weak', 'coverage']:.1%} ({interval('weak')})",
        f"the unit-clustered SE averages {rows.loc['unit_effects', 'mean_se']:.4f} against an "
        f"empirical SD of {rows.loc['unit_effects', 'empirical_sd']:.4f}, and "
        f"{int(rows.loc['unit_effects', 'covered'])} intervals cover",
        f"the empirical SD falls to {rows.loc['unit_week_effects', 'empirical_sd']:.4f}, the mean "
        f"SE is {rows.loc['unit_week_effects', 'mean_se']:.4f}, and "
        f"{int(rows.loc['unit_week_effects', 'covered'])} intervals cover",
        f"raises the mean SE to {rows.loc[LAST_PANEL, 'mean_se']:.4f}",
        f"both intervals cover in {int(((unit == 1) & (two_way == 1)).sum())} draws, the "
        f"unit-clustered one alone in {int(((unit == 1) & (two_way == 0)).sum())} and the two-way "
        f"one alone in {int(((unit == 0) & (two_way == 1)).sum())}",
        f"a paired change of {100 * change.mean():+.1f} points (Monte Carlo SE "
        f"{100 * change.std() / np.sqrt(len(change)):.2f})",
        f"(upper limits {rows.loc['unit_week_effects', 'coverage_upper']:.1%} and "
        f"{rows.loc[LAST_PANEL, 'coverage_upper']:.1%})",
        f"the unit-clustered interval would cover in {t_covered('unit_week_effects', 23)} of {n} "
        f"and the two-way one in {t_covered(LAST_PANEL, 15)}, where "
        f"{int(np.ceil(study.NOMINAL * n))} would be 95%",
        f"the unit-clustered SE averages {mean_se_to_sd:.3f} of the empirical SD",
        f"upper limit on coverage is {100 * rows.loc['observed_only', 'coverage_upper']:.3f}%",
    ]
    for phrase in phrases:
        assert text.count(phrase) == 1, phrase
    # The two-way rows share their estimate, as the table's equal bias and SD say.
    estimates = draws.loc[draws.scenario == "weekly_shocks"].pivot(
        index="replication", columns="method", values="estimate"
    )
    assert (estimates["unit_week_effects"] == estimates[LAST_PANEL]).all()


@pytest.mark.tier2
def test_stress_provenance_matches_the_frozen_protocol():
    """The archived run's configuration is the protocol's; its script and outputs are hashed."""
    (block,) = re.findall(r"```json\n(.*?)```", PROTOCOL.read_text(), re.S)
    assert json.loads(block) == CONFIG
    provenance = json.loads((AUDIT / "stress-provenance.json").read_text())
    assert provenance["config"] == CONFIG
    assert provenance["pilot"] is False
    assert (provenance["master_seed"], provenance["repetitions"]) == (
        CONFIG["master_seed"],
        CONFIG["repetitions"],
    )
    assert _sha(ROOT / provenance["script"]) == provenance["script_sha256"]
    assert re.fullmatch(r"[0-9a-f]{40}", provenance["source_commit"])
    assert set(provenance["outputs"]) == {"stress-draws.csv.gz", "stress-summary.csv"}
    for output, digest in provenance["outputs"].items():
        assert _sha(AUDIT / output) == digest, output
    assert provenance["threads"] == dict.fromkeys(study.THREAD_VARIABLES, "1")
    assert set(provenance["versions"]) == {
        "python",
        "dml_ts",
        "numpy",
        "pandas",
        "scipy",
        "scikit-learn",
        "temporalcv",
    }
