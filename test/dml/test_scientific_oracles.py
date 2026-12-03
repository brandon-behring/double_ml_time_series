"""Exact causal designs with known projection, assignment, and intervention targets."""

from fractions import Fraction
from itertools import product

import numpy as np
import pytest
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from dml_ts import double_ml
from dml_ts.dml import fwl_estimate, robinson_estimator
from dml_ts.production.dml_pipeline import InsuranceDMLPipeline, PipelineConfig

pytestmark = pytest.mark.tier2


class KnownLinearMean(RegressorMixin, BaseEstimator):
    """Supply a population nuisance function on the single raw covariate."""

    def __init__(self, intercept, slope):
        self.intercept = intercept
        self.slope = slope

    def fit(self, x, y):
        return self

    def predict(self, x):
        return self.intercept + self.slope * x[:, 0]


def test_heterogeneous_plr_targets_the_variance_weighted_effect():
    x = np.repeat([0.0, 1.0], 100).reshape(-1, 1)
    treatment = np.r_[np.ones(10), np.zeros(90), np.ones(50), np.zeros(50)]
    effects = 2 * x[:, 0]
    result = double_ml(
        effects * treatment,
        treatment,
        x,
        outcome_model=KnownLinearMean(0, 1),
        treatment_model=KnownLinearMean(0.1, 0.4),
    )
    expected = (0.09 * 0 + 0.25 * 2) / (0.09 + 0.25)
    assert effects.mean() == 1
    assert result.theta == pytest.approx(expected)


def test_orthogonal_score_is_quadratic_in_joint_nuisance_error():
    # Every combination of the covariate and two independent mean-zero shocks occurs.
    x, v, e = np.tile(np.array(np.meshgrid(*[[-1.0, 1.0]] * 3)).reshape(3, -1), 6)
    treatment = x + v
    outcome = 2 * treatment + 0.5 * x + e
    for delta in (0, 0.25, 0.125, -0.125):
        fit = double_ml(
            outcome,
            treatment,
            x[:, None],
            outcome_model=KnownLinearMean(0, 2.5 + delta),
            treatment_model=KnownLinearMean(0, 1 + delta),
        )
        score_at_truth = (fit.theta - 2) * np.mean(fit.T_residual**2)
        assert score_at_truth == pytest.approx(-(delta**2), abs=1e-14)


def test_observational_equivalence_cannot_identify_the_intervention():
    rng = np.random.default_rng(42)
    u, v = rng.standard_normal((2, 1000))
    noise = rng.normal(scale=0.5, size=1000)
    x = rng.standard_normal((1000, 2))
    treatment, independent_error = (u + v) / np.sqrt(2), (u - v) / np.sqrt(2)
    # In the first model T is exogenous. The second structural outcome ignores T.
    baseline = 0.5 * x[:, 0] + noise
    causal = treatment + independent_error + baseline
    confounded = np.sqrt(2) * u + baseline
    np.testing.assert_allclose(causal, confounded, atol=2e-15)
    fits = [double_ml(y, treatment, x, model="ridge") for y in (causal, confounded)]
    a, b = fits
    np.testing.assert_allclose(
        [a.theta, a.se, a.ci_lower, a.ci_upper], [b.theta, b.se, b.ci_lower, b.ci_upper], atol=1e-13
    )
    assert 0 < a.ci_lower < 1 < a.ci_upper


@pytest.mark.parametrize(
    "true_prop,true_outcome,expected",
    [(True, True, 2.5), (True, False, 2.5), (False, True, 2.5), (False, False, 4.25)],
)
def test_binary_aipw_with_one_or_two_wrong_nuisances(tmp_path, true_prop, true_outcome, expected):
    # Construct identical treatment counts in each training and scoring stratum.
    x = np.empty((32, 1))
    t = np.empty(32)
    for _, held in KFold(2, shuffle=True, random_state=42).split(x):
        x[held, 0] = np.repeat([0, 1], 8)
        t[held] = np.r_[np.ones(2), np.zeros(6), np.ones(6), np.zeros(2)]
    y = 2 * x[:, 0] + t * (1 + 3 * x[:, 0])
    config = PipelineConfig(
        n_folds=2,
        random_state=42,
        use_hac=False,
        monitoring_enabled=False,
        model_registry_path=str(tmp_path),
        propensity_model=DecisionTreeClassifier(max_depth=1, random_state=42)
        if true_prop
        else DummyClassifier(strategy="prior"),
        outcome_model=LinearRegression()
        if true_outcome
        else DummyRegressor(strategy="constant", constant=0),
    )
    assert InsuranceDMLPipeline(config).fit(x, t, y).ate == pytest.approx(expected)


# ------------------------------------------------- weights of the partially linear slope (#55)
# Three equally large strata W = 0, 1, 2. Of 50 units, 1, 45 and 49 are treated, and the
# treatment effect is 1, 1 and 5. The outcome is the effect times the treatment, so the only
# thing an estimate can differ in is how it weights the three effects. The algebra in the
# tests is this file's own, in exact fractions; Kolesar and Plagborg-Moller (2025) give the
# general statement that such weights can be negative.
STRATUM_EFFECTS = (1, 1, 5)
TREATED_OF_FIFTY = (1, 45, 49)
PROPENSITY = tuple(Fraction(k, 50) for k in TREATED_OF_FIFTY)
SLOPE_WITH_LINEAR_TREATMENT_FIT = Fraction(-1563, 1769)
SLOPE_WITH_SATURATED_TREATMENT_FIT = Fraction(519, 323)
SLOPE_WITH_A_DIRECT_EFFECT_OF_THE_MIDDLE_STRATUM = Fraction(437, 1769)
EXACT = 1e-12


def _three_strata():
    stratum = np.repeat([0.0, 1.0, 2.0], 50)
    treatment = np.concatenate([np.r_[np.ones(k), np.zeros(50 - k)] for k in TREATED_OF_FIFTY])
    return stratum, treatment


def _on_every_held_out_fold(population, n_folds):
    """Columns in which every held-out fold of ``double_ml`` is one copy of ``population``.

    ``double_ml`` splits with ``KFold(n_folds, shuffle=True, random_state=random_state)``. With
    one copy of a finite population on each held-out fold, each training set is ``n_folds - 1``
    copies of it, and a least-squares learner returns the population projection in every fold.
    """
    rows = np.empty((n_folds * len(population), population.shape[1]))
    for _, held in KFold(n_folds, shuffle=True, random_state=42).split(rows):
        rows[held] = population
    return rows.T


def _effect_times_treatment(stratum, treatment):
    return np.array(STRATUM_EFFECTS, dtype=float)[stratum.astype(int)] * treatment


def _linear_treatment_fit():
    """Population regression of the treatment on a constant and W, at W = 0, 1, 2."""
    mean = sum(PROPENSITY) / 3
    slope = sum((w - 1) * e for w, e in enumerate(PROPENSITY)) / 2
    return [mean + slope * (w - 1) for w in range(3)]


def test_a_treatment_regression_linear_in_the_stratum_gives_one_stratum_a_negative_weight():
    """The slope is -0.8836 where every stratum effect is at least 1 and their mean is 7/3.

    The partially linear slope weights the stratum effects by ``e(W) * (1 - L(W))``, with
    ``e`` the share treated and ``L`` the fitted treatment regression. A regression linear in
    W fits 167/150 > 1 in the last stratum, so the effect 5 gets the weight -833/1769.
    """
    fitted = _linear_treatment_fit()
    weights = [e * (1 - fit) for e, fit in zip(PROPENSITY, fitted, strict=True)]
    weights = [weight / sum(weights) for weight in weights]
    assert fitted == [Fraction(23, 150), Fraction(19, 30), Fraction(167, 150)]
    assert weights == [Fraction(127, 1769), Fraction(2475, 1769), Fraction(-833, 1769)]
    slope = sum(a * b for a, b in zip(weights, STRATUM_EFFECTS, strict=True))
    assert slope == SLOPE_WITH_LINEAR_TREATMENT_FIT
    assert Fraction(sum(STRATUM_EFFECTS), 3) == Fraction(7, 3)

    expected = pytest.approx(float(SLOPE_WITH_LINEAR_TREATMENT_FIT), abs=EXACT)
    stratum, treatment = _three_strata()
    outcome = _effect_times_treatment(stratum, treatment)
    assert fwl_estimate(outcome, treatment, stratum).theta == expected
    in_sample = robinson_estimator(outcome, treatment, stratum[:, None], model=LinearRegression())
    assert in_sample.theta == expected

    stratum, treatment = _on_every_held_out_fold(np.column_stack(_three_strata()), 3)
    cross_fitted = double_ml(
        _effect_times_treatment(stratum, treatment),
        treatment,
        stratum[:, None],
        n_folds=3,
        model=LinearRegression(),
        random_state=42,
    )
    assert cross_fitted.theta == expected
    # The 95% interval lies below zero: it excludes every one of the three effects.
    assert cross_fitted.ci_upper < 0 < min(STRATUM_EFFECTS)


def test_known_linear_nuisances_give_the_same_negative_slope():
    stratum, treatment = _three_strata()
    result = double_ml(
        _effect_times_treatment(stratum, treatment),
        treatment,
        stratum[:, None],
        outcome_model=KnownLinearMean(-0.5, 2.44),
        treatment_model=KnownLinearMean(23 / 150, 0.48),
    )
    assert result.theta == pytest.approx(float(SLOPE_WITH_LINEAR_TREATMENT_FIT), abs=EXACT)


def test_a_saturated_treatment_regression_gives_the_overlap_weights():
    """One level per stratum makes the weights ``e(W) * (1 - e(W))``, and the slope 1.6068.

    The same slope comes from a tree on the single column W, which also fits each stratum.
    It is still not the average effect 7/3: the stratum treated nine times in ten carries
    0.697 of the weight, because ``e * (1 - e)`` is largest for the share nearest one half.
    """
    weights = [e * (1 - e) for e in PROPENSITY]
    slope = sum(a * b for a, b in zip(weights, STRATUM_EFFECTS, strict=True)) / sum(weights)
    assert slope == SLOPE_WITH_SATURATED_TREATMENT_FIT

    expected = pytest.approx(float(SLOPE_WITH_SATURATED_TREATMENT_FIT), abs=EXACT)
    stratum, treatment = _three_strata()
    outcome = _effect_times_treatment(stratum, treatment)
    levels = np.column_stack((stratum == 1, stratum == 2)).astype(float)
    assert fwl_estimate(outcome, treatment, levels).theta == expected
    assert robinson_estimator(outcome, treatment, levels, model=LinearRegression()).theta == (
        expected
    )

    stratum, treatment = _on_every_held_out_fold(np.column_stack(_three_strata()), 3)
    outcome = _effect_times_treatment(stratum, treatment)
    levels = np.column_stack((stratum == 1, stratum == 2)).astype(float)
    for controls, learner in (
        (levels, LinearRegression()),
        (stratum[:, None], DecisionTreeRegressor(random_state=0)),
    ):
        fit = double_ml(outcome, treatment, controls, n_folds=3, model=learner, random_state=42)
        assert fit.theta == expected
        assert fit.ci_lower > 0


def test_only_a_direct_effect_linear_in_the_stratum_leaves_the_negative_slope_unchanged():
    """A direct effect 3 + 7W is removed by the linear fit; a direct effect of W = 1 is not."""
    fitted = _linear_treatment_fit()
    residual_variance = sum(e * (1 - fit) for e, fit in zip(PROPENSITY, fitted, strict=True)) / 3
    shift = (PROPENSITY[1] - fitted[1]) / 3 / residual_variance
    moved = SLOPE_WITH_LINEAR_TREATMENT_FIT + shift
    assert moved == SLOPE_WITH_A_DIRECT_EFFECT_OF_THE_MIDDLE_STRATUM

    stratum, treatment = _on_every_held_out_fold(np.column_stack(_three_strata()), 3)
    outcome = _effect_times_treatment(stratum, treatment)
    for direct_effect, slope in (
        (3 + 7 * stratum, SLOPE_WITH_LINEAR_TREATMENT_FIT),
        ((stratum == 1).astype(float), SLOPE_WITH_A_DIRECT_EFFECT_OF_THE_MIDDLE_STRATUM),
    ):
        fit = double_ml(
            outcome + direct_effect,
            treatment,
            stratum[:, None],
            n_folds=3,
            model=LinearRegression(),
            random_state=42,
        )
        assert fit.theta == pytest.approx(float(slope), abs=EXACT)


# ------------------------------------------- slope against average partial effect (#55)
# Y = g0(Z) + g1(Z) X + g2(Z) X^2 with X = r(Z) + nu, nu independent of Z with mean zero.
# The partially linear slope is E[g1] + 2 E[g2 r] + E[g2] E[nu^3] / E[nu^2]. Its first two
# terms are the average partial effect E[g1 + 2 g2 X]; the third is derived in this file and
# is not quoted from a paper.
# Schaper (2025) proves that the slope is the average partial effect under conditions on the
# moments of nu (for a quadratic, E[nu] = E[nu^3] = 0). Here Z is 0 or 1, r = 1 + Z,
# g0 = 2Z, g1 = 1 + Z and g2 = 0.5 + Z, so the average partial effect is 5.
def _dose_response(noise_support, n_folds=2):
    cells = np.array(list(product([0.0, 1.0], noise_support)))
    z, noise = _on_every_held_out_fold(cells, n_folds)
    dose = 1 + z + noise
    return z, noise, dose, 2 * z + (1 + z) * dose + (0.5 + z) * dose**2


@pytest.mark.parametrize(
    "noise_support,slope",
    [((-1.0, 1.0), 5.0), ((-1.0, -1.0, 2.0), 6.0), ((-3.0, 1.0, 1.0, 1.0), 3.0)],
)
def test_quadratic_dose_slope_is_the_average_partial_effect_plus_a_skewness_term(
    noise_support, slope
):
    """Symmetric noise gives the average partial effect 5; skewed noise gives 6 or 3."""
    z, noise, dose, outcome = _dose_response(noise_support)
    average_partial_effect = np.mean((1 + z) + 2 * (0.5 + z) * dose)
    skewness_term = np.mean(0.5 + z) * np.mean(noise**3) / np.mean(noise**2)
    assert average_partial_effect == pytest.approx(5.0, abs=EXACT)
    assert average_partial_effect + skewness_term == pytest.approx(slope, abs=EXACT)

    fit = double_ml(outcome, dose, z[:, None], n_folds=2, model=LinearRegression(), random_state=42)
    assert fit.theta == pytest.approx(slope, abs=EXACT)


def test_a_cubic_dose_response_breaks_the_equality_under_symmetric_noise():
    """With a term X^3 the slope is 13.5 and the average partial effect 15.5.

    Symmetry of the noise is enough for a quadratic and not for a cubic: the slope then also
    depends on the fourth moment of the noise, through ``E[g3] (m4 / m2 - 3 m2)`` with ``m2``
    and ``m4`` its second and fourth moments. Two-point noise on -1 and 1 has ``m2 = m4 = 1``,
    which gives -2 with ``g3 = 1``; the term is zero for noise with the kurtosis of a normal.
    """
    z, _, dose, outcome = _dose_response((-1.0, 1.0))
    average_partial_effect = np.mean((1 + z) + 2 * (0.5 + z) * dose + 3 * dose**2)
    assert average_partial_effect == pytest.approx(15.5, abs=EXACT)

    fit = double_ml(
        outcome + dose**3, dose, z[:, None], n_folds=2, model=LinearRegression(), random_state=42
    )
    assert fit.theta == pytest.approx(13.5, abs=EXACT)
