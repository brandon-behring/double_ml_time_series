"""Replay, failure-accounting and gate checks for the scheduled paired stress study."""

import io
import re
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import RidgeCV

from scripts.validate_falsification import (
    CONFIG,
    METHODS,
    TARGET,
    check_controls,
    run_study,
    summarize,
)

N_METHODS = sum(len(methods) for methods in METHODS.values())
LAST_PANEL = "unit_week_effects_two_way_se"


@pytest.mark.tier2
def test_replay_across_workers_and_paired_failure_denominators():
    sequential = run_study(3, 1, 20261120)
    parallel = run_study(3, 2, 20261120)
    pd.testing.assert_frame_equal(sequential, parallel, check_exact=True)
    assert N_METHODS == 9
    assert len(parallel) == 3 * N_METHODS
    assert parallel.failure.eq("").all()
    # Only observations with both fits contribute to the paired difference.
    bad = (parallel.replication == 0) & (parallel.method == LAST_PANEL)
    parallel.loc[bad, ["estimate", "se", "covered"]] = float("nan")
    parallel.loc[bad, "failure"] = "deliberate failure"
    report = summarize(parallel).set_index("method")
    assert tuple(report.loc[LAST_PANEL, ["attempted", "successful", "failed", "paired_n"]]) == (
        3,
        2,
        1,
        2,
    )
    assert report.loc["unit_effects", "successful"] == 3
    # A failed fit counts as an interval that does not cover in the attempted rate only.
    covered = report.loc[LAST_PANEL, "covered"]
    assert report.loc[LAST_PANEL, "coverage"] == covered / 2
    assert report.loc[LAST_PANEL, "coverage_of_attempted"] == covered / 3
    recovered = pd.read_csv(io.StringIO(parallel.to_csv(index=False)))
    shuffled = recovered.sample(frac=1, random_state=12)
    pd.testing.assert_frame_equal(summarize(shuffled).set_index("method"), report)
    corrupt = recovered.copy()
    corrupt.loc[0, "covered"] = 1 - corrupt.loc[0, "covered"]
    with pytest.raises(ValueError, match="coverage disagrees"):
        summarize(corrupt)
    corrupt.loc[0, "failure"] = "failed"
    with pytest.raises(ValueError, match="failed fit"):
        summarize(corrupt)
    with pytest.raises(ValueError, match="Missing, duplicate"):
        summarize(recovered.iloc[:-1])
    with pytest.raises(ValueError, match="Missing, duplicate"):
        summarize(pd.concat([recovered, recovered.iloc[:1]]))
    with pytest.raises(ValueError, match="Missing, duplicate"):
        summarize(recovered.loc[recovered.replication < 2], repetitions=3)


@pytest.mark.tier2
def test_lag_zero_failure_retains_independent_hac_result(monkeypatch):
    from scripts import validate_falsification as study

    def fail(*args, **kwargs):
        raise ValueError("deliberate lag-zero failure")

    monkeypatch.setattr(study, "newey_west_se", fail)
    draws = study.run_study(1, 1, 123).set_index("method")
    assert len(draws) == N_METHODS
    assert draws.loc["lag0", "failure"] == "deliberate lag-zero failure"
    assert draws.loc["hac", "failure"] == ""
    assert pd.notna(draws.loc["hac", "covered"])


@pytest.mark.tier2
def test_panel_fits_use_the_supported_configuration(monkeypatch):
    """Each panel fit is ``basis_within`` with its own two cross-validated ridges."""
    from scripts import validate_falsification as study

    built = []

    class Recorder:
        def __init__(self, **kwargs):
            built.append(kwargs)

        def fit(self, y, t, x, unit, date):
            assert len(y) == len(t) == len(x) == len(unit) == len(date) == 24 * 16
            assert len(np.unique(unit)) == 24 and len(np.unique(date)) == 16
            return SimpleNamespace(theta=TARGET, se=1.0)

    monkeypatch.setattr(study, "PanelDML", Recorder)
    rows = study.run_replication((1, 0))
    assert [row[2] for row in rows if row[1] == "weekly_shocks"] == list(METHODS["weekly_shocks"])
    assert [(kw["fixed_effects"], kw["inference"]) for kw in built] == [
        ("individual", "unit_cluster"),
        ("twoway", "unit_cluster"),
        ("twoway", "two_way_cluster"),
    ]
    learners = []
    for kwargs in built:
        assert kwargs["nuisance"] == "basis_within"
        assert (kwargs["n_folds"], kwargs["random_state"]) == (3, 42)
        for name in ("model_y", "model_t"):
            assert type(kwargs[name]) is RidgeCV
            np.testing.assert_array_equal(kwargs[name].alphas, np.logspace(-3, 3, 13))
            learners.append(kwargs[name])
        assert set(kwargs) == {
            "nuisance",
            "model_y",
            "model_t",
            "fixed_effects",
            "inference",
            "n_folds",
            "random_state",
        }
    assert len({id(learner) for learner in learners}) == 6


def _draws_with_misses(misses: dict[str, int], repetitions: int = 200) -> pd.DataFrame:
    """Draws in which every fit covers, except the first ``misses[method]`` of a method."""
    rows = []
    for rep in range(repetitions):
        for scenario, methods in METHODS.items():
            for method in methods:
                miss = rep < misses.get(method, 0)
                rows.append((rep, scenario, method, TARGET + (10.0 if miss else 0.0), 1.0, 0, ""))
    draws = pd.DataFrame.from_records(
        rows, columns=["replication", "scenario", "method", "estimate", "se", "covered", "failure"]
    )
    draws["covered"] = (draws.estimate == TARGET).astype(int)
    return draws


@pytest.mark.tier1
def test_summary_says_whether_the_nominal_rate_is_inside_the_interval():
    """190 of 200 covers at the nominal rate; 160 of 200 does not, whatever it gains."""
    summary = summarize(_draws_with_misses({"lag0": 120, "hac": 40, "balanced": 10}))
    rows = summary.set_index("method")
    assert tuple(rows.loc["hac", ["covered", "coverage"]]) == (160, 0.8)
    assert not rows.loc["hac", "nominal_in_interval"]
    assert rows.loc["hac", "coverage_change"] == pytest.approx(0.4)
    assert tuple(rows.loc["balanced", ["covered", "coverage"]]) == (190, 0.95)
    assert rows.loc["balanced", "nominal_in_interval"]
    assert not rows.loc["lag0", "nominal_in_interval"]
    assert summary.nominal_in_interval.dtype == bool


def _passing_summary() -> pd.DataFrame:
    """A summary that satisfies every check of ``check_controls``, row by row."""
    rows = []
    for scenario, methods in METHODS.items():
        for method in methods:
            rows.append(
                {
                    "scenario": scenario,
                    "method": method,
                    "successful": 500,
                    "bias": 0.5 if method == "observed_only" else 0.0,
                    "empirical_sd": 0.3 if method == "weak" else 0.1,
                    "coverage": 0.95,
                    "paired_n": 500,
                    "coverage_change": 0.0 if method == methods[0] else 0.3,
                    "paired_mcse": 0.02,
                }
            )
    return pd.DataFrame(rows)


@pytest.mark.tier1
@pytest.mark.parametrize(
    ("method", "column", "value", "message"),
    [
        ("observed_only", "bias", 0.0, "observed_only: estimated bias"),
        ("include_confounder", "bias", 0.5, "include_confounder: estimated bias"),
        ("hac", "coverage_change", 0.05, "hac: expected a detectable paired coverage gain"),
        (
            "unit_week_effects",
            "coverage_change",
            0.0,
            "unit_week_effects: expected a detectable paired coverage gain",
        ),
        ("include_confounder", "paired_n", 1, "include_confounder: expected a detectable"),
        ("balanced", "coverage", 0.90, "balanced: coverage"),
        ("include_confounder", "coverage", 0.999, "include_confounder: coverage"),
        ("weak", "empirical_sd", 0.1, "Weak overlap should increase"),
    ],
)
def test_check_controls_refuses_each_violated_direction(method, column, value, message):
    summary = _passing_summary()
    check_controls(summary)
    summary.loc[summary.method == method, column] = value
    with pytest.raises(ValueError, match=re.escape(message)):
        check_controls(summary)


@pytest.mark.tier1
def test_check_controls_does_not_vouch_for_hac_or_panel_coverage():
    """A gain over the reference passes whatever the coverage: the docstring says so."""
    summary = _passing_summary()
    not_checked = ["lag0", "hac", "weak", *METHODS["weekly_shocks"], "observed_only"]
    summary.loc[summary.method.isin(not_checked), "coverage"] = 0.5
    check_controls(summary)
    assert set(CONFIG["checks"]["coverage_near_nominal"]) == {"balanced", "include_confounder"}
