"""Fail-loud regression tests for validation/ silent-failure paths (audit #41 PR-A).

Each test pins a path that previously fabricated a verdict-driving value (a p-value, a
normality flag) or silently dropped failures, instead of raising/warning — the repo's #1
rule ("never fail silently"; CONTRIBUTING #7/#9).
"""

from __future__ import annotations

import numpy as np
import pytest

from dml_ts.validation.bias_validation import BiasValidation
from dml_ts.validation.bootstrap_diagnostics import BootstrapDiagnostics
from dml_ts.validation.dgp_generator import DGPGenerator
from dml_ts.validation.dgp_generator_ts import TimeSeriesDGPGenerator


# ------------------------------------------------------------------- bias_validation t=0/p=1
@pytest.mark.tier1
@pytest.mark.parametrize("error", [0.0, 0.1])
def test_bias_validation_raises_on_constant_simulation_errors(error: float) -> None:
    """A constant error across simulations makes the bias t-test undefined."""
    validator = BiasValidation(n_simulations=100, random_state=42)
    ci_bounds = np.tile([1.9, 2.1], (100, 1))
    with pytest.raises(ValueError, match="[Dd]egenerate"):
        validator._determine_statistical_status(
            simulation_errors=np.full(100, error),
            coverage=1.0,
            n_simulations=100,
            ci_bounds=ci_bounds,
            true_effect=2.0,
        )


@pytest.mark.tier1
def test_bias_validation_requires_two_simulation_errors() -> None:
    validator = BiasValidation(n_simulations=2)
    with pytest.raises(ValueError, match="[Dd]egenerate|at least two"):
        validator._determine_statistical_status(
            simulation_errors=np.array([0.1]),
            coverage=1.0,
            n_simulations=1,
            ci_bounds=np.array([[1.9, 2.1]]),
            true_effect=2.0,
        )


@pytest.mark.tier1
def test_bias_validation_accepts_varied_simulation_errors() -> None:
    """Sanity: with genuine sampling variance the t-test runs and returns a finite p."""
    validator = BiasValidation(n_simulations=100, random_state=42)
    ci_bounds = np.tile([1.9, 2.1], (100, 1))
    status, p_bias, _p_cov = validator._determine_statistical_status(
        simulation_errors=-0.004 + np.linspace(-0.05, 0.05, 100),
        coverage=1.0,
        n_simulations=100,
        ci_bounds=ci_bounds,
        true_effect=2.0,
    )
    assert np.isfinite(p_bias)
    assert status in {"PASS", "WARNING", "FAIL"}


# --------------------------------------------------------------- bootstrap_diagnostics < 3 samples
@pytest.mark.tier1
def test_bootstrap_diagnose_distribution_raises_below_three() -> None:
    """< 3 bootstrap samples can't support Shapiro-Wilk → raise, not fabricate non-normal."""
    data = DGPGenerator(n=80, p=2, true_effect=1.0, random_state=0).generate()
    diag = BootstrapDiagnostics(data, estimator_type="OLS", random_state=0)
    with pytest.raises(ValueError, match="n_bootstrap >= 3"):
        diag.diagnose_distribution(n_bootstrap=2)


# ------------------------------------------------------------ insurance_dgp survivorship / narrowing
class _FakeResult:
    theta = 2.0
    se = 0.1
    ci_lower = 1.8
    ci_upper = 2.2


@pytest.mark.tier2
def test_validate_dgp_recovery_counts_failures_and_warns(monkeypatch) -> None:
    """A degenerate sim is excluded with a survivorship warning and counted in n_failed."""
    from dml_ts.validation import insurance_dgp as mod

    state = {"n": 0}

    class _FakePanel:
        def __init__(self, **kwargs) -> None:
            pass

        def fit(self, *args, **kwargs):
            state["n"] += 1
            if state["n"] == 1:
                raise ValueError("singular design")
            return _FakeResult()

    monkeypatch.setattr("dml_ts.dml.PanelDML", _FakePanel)

    with pytest.warns(RuntimeWarning, match="survivorship"):
        out = mod.validate_dgp_recovery(
            nuisance="basis_within", realism="simple", n_periods=60, n_products=5, n_sims=4, seed=0
        )
    assert out["n_failed"] == 1
    assert out["n_successful"] == 3


@pytest.mark.tier1
def test_validate_dgp_recovery_metrics_from_the_fits(monkeypatch) -> None:
    """Each returned metric is computed from the fits: coverage counts the intervals that
    contain the true -0.8 among the fits that succeeded (a failed fit is counted in n_failed,
    not as a miss), and avg_se is the mean of their standard errors.

    The fixture tells the plausible wrong versions apart: one interval misses above the truth
    and one below it, the first interval is not theta +/- 1.96 SE (rebuilt, it would miss),
    and the mean SE differs from the first and from the median."""
    import types

    from dml_ts.validation import insurance_dgp as mod

    fits = [
        types.SimpleNamespace(theta=-0.7, se=0.01, ci_lower=-0.9, ci_upper=-0.5),  # covers
        None,  # raises
        types.SimpleNamespace(theta=-0.5, se=0.05, ci_lower=-0.6, ci_upper=-0.4),  # misses above
        types.SimpleNamespace(theta=-1.2, se=0.05, ci_lower=-1.3, ci_upper=-1.0),  # misses below
        types.SimpleNamespace(theta=-0.9, se=0.10, ci_lower=-1.1, ci_upper=-0.7),  # covers
    ]

    class _FakePanel:
        def __init__(self, **kwargs) -> None:
            pass

        def fit(self, *args, **kwargs):
            fit = fits.pop(0)
            if fit is None:
                raise ValueError("singular design")
            return fit

    monkeypatch.setattr("dml_ts.dml.PanelDML", _FakePanel)
    with pytest.warns(RuntimeWarning, match="survivorship"):
        out = mod.validate_dgp_recovery(
            nuisance="basis_within", realism="simple", n_periods=24, n_products=3, n_sims=5, seed=0
        )
    errors = np.array([0.1, 0.3, -0.4, -0.1])
    assert out["n_successful"] == 4 and out["n_failed"] == 1
    assert out["coverage"] == pytest.approx(2 / 4)
    assert out["avg_se"] == pytest.approx(0.0525)
    assert out["bias"] == pytest.approx(errors.mean())
    assert out["rmse"] == pytest.approx(np.sqrt(np.mean(errors**2)))
    assert out["empirical_se"] == pytest.approx(errors.std(ddof=1))


@pytest.mark.tier2
def test_validate_dgp_recovery_propagates_unexpected_errors(monkeypatch) -> None:
    """A non-(LinAlgError/ValueError) is a genuine bug and must surface, not be swallowed."""
    from dml_ts.validation import insurance_dgp as mod

    class _FakePanel:
        def __init__(self, **kwargs) -> None:
            pass

        def fit(self, *args, **kwargs):
            raise KeyError("genuine bug")

    monkeypatch.setattr("dml_ts.dml.PanelDML", _FakePanel)

    with pytest.raises(KeyError):
        mod.validate_dgp_recovery(
            nuisance="basis_within", realism="simple", n_periods=60, n_products=5, n_sims=2, seed=0
        )


@pytest.mark.tier1
def test_validate_dgp_recovery_rejects_nonpositive_nsims() -> None:
    """n_sims <= 0 must raise, not return NaN metrics from empty arrays."""
    from dml_ts.validation import insurance_dgp as mod

    with pytest.raises(ValueError, match="n_sims must be positive"):
        mod.validate_dgp_recovery(nuisance="basis_within", n_sims=0)


@pytest.mark.tier1
def test_validate_dgp_recovery_requires_nuisance() -> None:
    """The nuisance treatment decides what the estimate assumes: no default, as in PanelDML."""
    from dml_ts.validation import insurance_dgp as mod

    with pytest.raises(TypeError, match="nuisance"):
        mod.validate_dgp_recovery(realism="simple", n_sims=1)  # type: ignore[call-arg]


def _no_dgp(**kwargs):
    raise AssertionError("no panel may be drawn before the configuration is checked")


@pytest.mark.tier1
def test_validate_dgp_recovery_refuses_full_realism(monkeypatch) -> None:
    """The full design has no single constant effect; it is refused before any draw."""
    from dml_ts.validation import insurance_dgp as mod

    monkeypatch.setattr(mod, "create_insurance_dgp", _no_dgp)
    with pytest.raises(ValueError, match="realism='full'"):
        mod.validate_dgp_recovery(nuisance="basis_within", realism="full", n_sims=2)


@pytest.mark.tier1
def test_validate_dgp_recovery_checks_configuration_before_any_draw(monkeypatch) -> None:
    """A configuration PanelDML refuses raises at once, not as n_sims failed simulations."""
    from dml_ts.validation import insurance_dgp as mod

    monkeypatch.setattr(mod, "create_insurance_dgp", _no_dgp)
    with pytest.raises(ValueError, match="Unknown nuisance treatment"):
        mod.validate_dgp_recovery(nuisance="within", realism="simple", n_sims=2)  # type: ignore[arg-type]


class _Forbidden:
    def __getattr__(self, name: str):
        raise AssertionError(f"validate_dgp_recovery read true_params.{name}")


@pytest.mark.tier1
@pytest.mark.parametrize("realism", ["simple", "moderate"])
def test_validate_dgp_recovery_fit_inputs(monkeypatch, realism: str) -> None:
    """What the fit is given: the previous month's treatment in the moderate design (whose
    outcome depends on it), rows with that lag only, the cross-validated ridge learners, and
    nothing of the simulated truth (true_params is never read)."""
    import dataclasses

    from sklearn.linear_model import RidgeCV

    from dml_ts.validation import insurance_dgp as mod

    real_dgp = mod.create_insurance_dgp
    drawn: list = []

    def spied_dgp(**kwargs):
        dgp = dataclasses.replace(real_dgp(**kwargs), true_params=_Forbidden())
        drawn.append(dgp)
        return dgp

    calls: list = []

    class _SpyPanel:
        def __init__(self, **kwargs) -> None:
            calls.append(("init", kwargs))

        def fit(self, Y, T, X, unit, month):
            calls.append(("fit", (Y, T, X, unit, month)))
            return _FakeResult()

    monkeypatch.setattr(mod, "create_insurance_dgp", spied_dgp)
    monkeypatch.setattr("dml_ts.dml.PanelDML", _SpyPanel)
    out = mod.validate_dgp_recovery(
        nuisance="basis_within", realism=realism, n_periods=24, n_products=3, n_sims=2, seed=7
    )

    assert [kind for kind, _ in calls] == ["init", "fit", "fit"]
    init = calls[0][1]
    assert init["nuisance"] == "basis_within"
    assert (init["fixed_effects"], init["inference"], init["n_folds"]) == (
        "individual",
        "unit_cluster",
        3,
    )
    for learner in (init["model_y"], init["model_t"]):
        assert isinstance(learner, RidgeCV)
        np.testing.assert_array_equal(learner.alphas, np.logspace(-3, 3, 13))

    for dgp, (_, (Y, T, X, unit, month)) in zip(drawn, calls[1:], strict=True):
        if realism == "simple":
            assert X.shape == (72, 9) and month.min() == 0
            np.testing.assert_array_equal(X, dgp.X)
        else:
            # The first month of each product has no previous month and is not used.
            assert X.shape == (69, 10) and month.min() == 1
            previous = {
                (p, m): t for p, m, t in zip(dgp.product_index, dgp.time_index, dgp.T, strict=True)
            }
            expected = [previous[(p, m - 1)] for p, m in zip(unit, month, strict=True)]
            np.testing.assert_array_equal(X[:, -1], expected)
        rows = [
            int(np.flatnonzero((dgp.product_index == p) & (dgp.time_index == m))[0])
            for p, m in zip(unit, month, strict=True)
        ]
        np.testing.assert_array_equal(Y, dgp.Y[rows])
        np.testing.assert_array_equal(T, dgp.T[rows])
        np.testing.assert_array_equal(X[:, :9], dgp.X[rows])
    assert out["n_successful"] == 2 and out["bias"] == pytest.approx(2.0 - (-0.8))


# ----------------------------------------------------------------- dgp_generator_ts AR / floor
@pytest.mark.tier1
def test_timeseries_dgp_rejects_explosive_user_ar() -> None:
    """An explosive user AR ([0.6, 0.6]) must raise — a length check alone would accept it."""
    with pytest.raises(ValueError, match="non-stationary"):
        TimeSeriesDGPGenerator(
            n_periods=50,
            p=2,
            true_effect=1.0,
            treatment_ar_order=2,
            treatment_ar_coefs=np.array([0.6, 0.6]),
        )


@pytest.mark.tier1
def test_timeseries_dgp_accepts_stationary_user_ar() -> None:
    """A stationary user AR ([0.5]) constructs without raising or warning about the floor."""
    gen = TimeSeriesDGPGenerator(
        n_periods=50,
        p=2,
        true_effect=1.0,
        treatment_ar_order=1,
        treatment_ar_coefs=np.array([0.5]),
    )
    assert gen.treatment_ar_coefs.shape == (1,)


@pytest.mark.tier1
def test_timeseries_dgp_warns_on_near_unit_root_confounder() -> None:
    """A near-unit-root confounder triggers the variance floor → must warn, not silently fabricate."""
    with pytest.warns(RuntimeWarning, match="near unit-root"):
        TimeSeriesDGPGenerator(n_periods=50, p=2, true_effect=1.0, confounder_var_coef=0.999)


@pytest.mark.tier1
def test_timeseries_dgp_warns_on_floored_error_variance() -> None:
    """The AR(1) error innovation-variance floor is the same bug class → must also warn."""
    with pytest.warns(RuntimeWarning, match="error AR"):
        TimeSeriesDGPGenerator(n_periods=50, p=2, true_effect=1.0, error_ar_coef=0.999)


# --------------------------------------------------- review-driven extensions (adversarial pass)
@pytest.mark.tier1
def test_bias_validation_raises_on_nonfinite_se() -> None:
    """A non-finite simulation error makes the bias t-test undefined."""
    validator = BiasValidation(n_simulations=100, random_state=42)
    ci_bounds = np.tile([1.9, 2.1], (100, 1))
    with pytest.raises(ValueError, match="[Dd]egenerate"):
        validator._determine_statistical_status(
            simulation_errors=np.full(100, np.inf),
            coverage=1.0,
            n_simulations=100,
            ci_bounds=ci_bounds,
            true_effect=2.0,
        )


@pytest.mark.tier1
def test_bootstrap_diagnose_distribution_raises_on_point_mass(monkeypatch) -> None:
    """An all-identical (point-mass) bootstrap distribution must raise, not fabricate normality."""
    data = DGPGenerator(n=80, p=2, true_effect=1.0, random_state=0).generate()
    diag = BootstrapDiagnostics(data, estimator_type="OLS", random_state=0)
    monkeypatch.setattr(diag, "_bootstrap_estimates", lambda n_bootstrap: np.ones(n_bootstrap))
    with pytest.raises(ValueError, match="[Dd]egenerate|point mass"):
        diag.diagnose_distribution(n_bootstrap=10)
