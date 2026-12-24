"""Simulated designs with a known effect, for ``dml_ts.validation.method_comparison``.

Every design fixes its coefficients; only the draws are random. Most of them change one thing in
the ``linear`` design of their family, so that a difference between two tables is due to that
change:

=================  =============================================================================
Cross-section      1,000 rows, 10 independent standard normal controls, 0/1 treatment
=================  =============================================================================
linear             The controls act linearly on the outcome and on the log-odds of treatment
smooth             They act through a sine and an absolute value, one control at a time
interaction        Two of them act as a pair: a jump where both are above zero
varying effect     The effect rises with a control, and few units are treated
weak overlap       The log-odds of treatment are 2.5 times as large
hidden             A further confounder of the same strength is not among the controls
many controls      250 controls for 500 rows, a continuous treatment; five confounders move the
                   treatment strongly and the outcome weakly
=================  =============================================================================

=================  =============================================================================
One series         4 controls, autoregressive with coefficient 0.6, continuous treatment that
                   keeps half of its last value
=================  =============================================================================
linear             The current controls act linearly; nothing else confounds
interaction        Two of them act as a pair, as above
persistent         The controls have autoregressive coefficient 0.98
feedback           The outcome keeps half of its last value, and the treatment leans against it
moving sums        The errors of both equations are sums over four periods
hidden             An unobserved autoregressive confounder with coefficient 0.9
many series        40 controls for 200 periods, with five weak confounders as above
=================  =============================================================================

The impulse-response designs let the outcome keep half of its last value. The panel designs have
unit effects that move the treatment and the outcome. In the dynamic designs a treatment changes
the state on which the next treatment is decided.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.special import expit

from dml_ts.validation.method_comparison import TrueNuisances

Array = NDArray[np.float64]
Surface = Callable[[Array], Array]

EFFECT = 1.0
_BURN_IN = 200


@dataclass(frozen=True)
class ComparisonData:
    """One simulated dataset.

    Attributes:
        Y: Outcome.
        T: Treatment.
        X: Observed controls.
        truth: The average effect of the treatment.
        slope: Average effect weighted by the variance of the treatment given the controls, which
            is what a partially linear regression estimates if no confounder is hidden. It
            differs from ``truth`` if the effect varies with controls that also move that
            variance.
        nuisances: True conditional means given what is observed, where they are known. For a
            series they are given the history of one period, for the rows after the first.
    """

    Y: Array
    T: Array
    X: Array
    truth: float
    slope: float
    nuisances: TrueNuisances | None = None


@dataclass(frozen=True)
class PanelData:
    """One simulated panel; ``truth`` is the effect, or one effect for each period."""

    Y: Array
    T: Array
    X: Array
    unit: NDArray[np.int64]
    date: NDArray[np.int64]
    truth: Array


def _both_positive(X: Array) -> Array:
    """One if the first two controls are both above zero, else zero."""
    return np.asarray((X[:, 0] > 0) & (X[:, 1] > 0), dtype=float)


# --------------------------------------------------------------------------- cross-section


def _linear_index(X: Array) -> Array:
    return 0.8 * X[:, 0] - 0.6 * X[:, 1] + 0.4 * X[:, 2]


def _linear_outcome(X: Array) -> Array:
    return X[:, 0] - X[:, 1] + 0.5 * X[:, 2] + 0.5 * X[:, 3]


def _wave(X: Array) -> Array:
    return np.asarray(np.sin(1.5 * X[:, 0]))


def _binary_treatment(
    index: Surface,
    outcome: Surface,
    effect: Surface | None = None,
    slope: float = EFFECT,
    hidden: float = 0.0,
) -> Callable[[int, np.random.Generator], ComparisonData]:
    """A design with a 0/1 treatment: the log-odds, the outcome without it, and the effect."""
    nodes, weights = np.polynomial.hermite_e.hermegauss(60)
    weights = weights / weights.sum()

    def draw(n: int, rng: np.random.Generator) -> ComparisonData:
        X = rng.normal(size=(n, 10))
        confounder = rng.normal(size=n)
        T = (rng.random(n) < expit(index(X) + hidden * confounder)).astype(float)
        gain = np.full(n, EFFECT) if effect is None else effect(X)
        Y = gain * T + outcome(X) + hidden * confounder + rng.normal(size=n)
        # Given the controls alone, the hidden confounder is averaged over its distribution.
        chances = expit(index(X)[:, None] + hidden * nodes)
        propensity = chances @ weights
        level_treated = hidden * (chances * nodes) @ weights / propensity
        level_control = -hidden * (chances * nodes) @ weights / (1 - propensity)
        nuisances = TrueNuisances(
            outcome=outcome(X) + gain * propensity,
            treatment=propensity,
            outcome_treated=outcome(X) + gain + level_treated,
            outcome_control=outcome(X) + level_control,
        )
        return ComparisonData(Y, T, X, EFFECT, slope, nuisances)

    return draw


def _rare_index(X: Array) -> Array:
    return -1.5 + X[:, 0] + 0.5 * X[:, 1]


def _slope_of_varying_effect() -> float:
    """Mean of ``1 + x0`` weighted by the treatment variance, for the log-odds ``_rare_index``."""
    nodes, weights = np.polynomial.hermite_e.hermegauss(60)
    grid = np.array(np.meshgrid(nodes, nodes)).reshape(2, -1).T
    mass = np.outer(weights, weights).ravel()
    chance = expit(_rare_index(grid))
    mass = mass * chance * (1 - chance)
    return float(mass @ (EFFECT + grid[:, 0]) / mass.sum())


def _many_controls(n: int, rng: np.random.Generator) -> ComparisonData:
    X = rng.normal(size=(n, 250))
    dose = 0.8 * X[:, :5].sum(axis=1)
    outcome = 0.2 * X[:, :5].sum(axis=1) + X[:, 5:10].sum(axis=1)
    T = dose + rng.normal(size=n)
    Y = EFFECT * T + outcome + rng.normal(size=n)
    return ComparisonData(Y, T, X, EFFECT, EFFECT, TrueNuisances(EFFECT * dose + outcome, dose))


CROSS_SECTION: dict[str, Callable[[int, np.random.Generator], ComparisonData]] = {
    "linear": _binary_treatment(_linear_index, _linear_outcome),
    "smooth": _binary_treatment(
        lambda X: 1.2 * _wave(X) + 0.8 * (np.abs(X[:, 1]) - 0.8),
        lambda X: 2.0 * _wave(X) + 1.5 * (np.abs(X[:, 1]) - 0.8) + 0.5 * X[:, 2],
    ),
    "interaction": _binary_treatment(
        lambda X: -0.8 + 2.0 * _both_positive(X),
        lambda X: 2.5 * _both_positive(X) + 0.5 * X[:, 2],
    ),
    "varying effect": _binary_treatment(
        _rare_index,
        lambda X: X[:, 0] + X[:, 1] + 0.5 * X[:, 2],
        effect=lambda X: EFFECT + X[:, 0],
        slope=_slope_of_varying_effect(),
    ),
    "weak overlap": _binary_treatment(lambda X: 2.5 * _linear_index(X), _linear_outcome),
    "hidden": _binary_treatment(_linear_index, _linear_outcome, hidden=1.0),
    "many controls": _many_controls,
}


# --------------------------------------------------------------------------- one series


def _linear_dose(x: Array) -> Array:
    return 0.6 * x[:, 0] - 0.4 * x[:, 1]


def _linear_level(x: Array) -> Array:
    return x[:, 0] - 0.8 * x[:, 1] + 0.5 * x[:, 2]


def _joint_dose(x: Array) -> Array:
    return 1.5 * _both_positive(x)


def _joint_level(x: Array) -> Array:
    return 2.5 * _both_positive(x) + 0.5 * x[:, 2]


def _autoregression(shocks: Array, coefficient: float) -> Array:
    """``z[t] = coefficient * z[t-1] + shocks[t]``, started from its stationary distribution."""
    path = shocks.copy()
    path[0] /= np.sqrt(1 - coefficient**2)
    for t in range(1, len(path)):
        path[t] += coefficient * path[t - 1]
    return path


def _moving_sum(shocks: Array, periods: int) -> Array:
    """Sums of the last ``periods`` shocks, scaled to the variance of one shock."""
    return np.convolve(shocks, np.ones(periods) / np.sqrt(periods))[: len(shocks)]


def _series(
    dose: Surface,
    level: Surface,
    *,
    n_controls: int = 4,
    persistence: float = 0.6,
    outcome_carry: float = 0.0,
    reaction: float = 0.0,
    summed_periods: int = 1,
    hidden: float = 0.0,
) -> Callable[[int, np.random.Generator], ComparisonData]:
    """A series: ``T`` keeps half of its last value, ``Y`` moves one for one with ``T``.

    Args:
        dose: What the current controls add to the treatment.
        level: What they add to the outcome.
        n_controls: Number of controls.
        persistence: Autoregressive coefficient of the controls.
        outcome_carry: Share of the last outcome that the outcome keeps.
        reaction: Response of the treatment to the last outcome.
        summed_periods: Length of the moving sums that make up the errors.
        hidden: Coefficient, in both equations, of an unobserved confounder.
    """

    def draw(n: int, rng: np.random.Generator) -> ComparisonData:
        length = n + _BURN_IN
        x = _autoregression(0.8 * rng.normal(size=(length, n_controls)), persistence)
        errors = [_moving_sum(shock, summed_periods) for shock in rng.normal(size=(2, length))]
        confounder = hidden * _autoregression(0.4 * rng.normal(size=length), 0.9)
        from_x_to_T, from_x_to_Y = dose(x), level(x)
        T, Y = np.zeros(length), np.zeros(length)
        expected_T, expected_Y = np.zeros(length), np.zeros(length)
        for t in range(1, length):
            expected_T[t] = 0.5 * T[t - 1] + reaction * Y[t - 1] + from_x_to_T[t]
            T[t] = expected_T[t] + confounder[t] + errors[0][t]
            rest = outcome_carry * Y[t - 1] + from_x_to_Y[t]
            expected_Y[t] = EFFECT * expected_T[t] + rest
            Y[t] = EFFECT * T[t] + rest + confounder[t] + errors[1][t]
        # With serially correlated errors or a hidden confounder the past says more than this.
        known = summed_periods == 1 and hidden == 0
        after_first = slice(_BURN_IN + 1, None)
        nuisances = TrueNuisances(expected_Y[after_first], expected_T[after_first])
        kept = slice(_BURN_IN, None)
        return ComparisonData(
            Y[kept], T[kept], x[kept], EFFECT, EFFECT, nuisances if known else None
        )

    return draw


TIME_SERIES: dict[str, Callable[[int, np.random.Generator], ComparisonData]] = {
    "linear": _series(_linear_dose, _linear_level),
    "interaction": _series(_joint_dose, _joint_level),
    "persistent": _series(_linear_dose, _linear_level, persistence=0.98),
    "feedback": _series(_linear_dose, _linear_level, outcome_carry=0.5, reaction=-0.4),
    "moving sums": _series(_linear_dose, _linear_level, summed_periods=4),
    "hidden": _series(_linear_dose, _linear_level, hidden=0.7),
    "many series": _series(
        lambda x: 0.8 * x[:, :5].sum(axis=1),
        lambda x: 0.2 * x[:, :5].sum(axis=1) + x[:, 5:8].sum(axis=1),
        n_controls=40,
    ),
}


# --------------------------------------------------------------------------- impulse responses

IMPULSE_RESPONSES: dict[str, Callable[[int, np.random.Generator], ComparisonData]] = {
    "linear": _series(_linear_dose, _linear_level, outcome_carry=0.5),
    "interaction": _series(_joint_dose, _joint_level, outcome_carry=0.5),
}


def impulse_response(horizon: int) -> float:
    """Effect of the treatment on the outcome ``horizon`` periods later, in those designs.

    A unit of treatment leaves half a unit in the next period, and the outcome keeps half of
    what it had: the sum over the periods in which the treatment passes into the outcome.

    >>> [impulse_response(h) for h in range(4)]
    [1.0, 1.0, 0.75, 0.5]
    """
    return EFFECT * (horizon + 1) * 0.5**horizon


# --------------------------------------------------------------------------- panel


def _panel(square: bool) -> Callable[[int, np.random.Generator], PanelData]:
    def draw(n: int, rng: np.random.Generator) -> PanelData:
        periods = 6
        unit = np.repeat(np.arange(n), periods)
        date = np.tile(np.arange(periods), n)
        unit_effect = rng.normal(size=n)[unit]
        x = rng.normal(size=n)[unit] + rng.normal(size=n * periods)
        shape = x**2 if square else x
        T = unit_effect + 0.6 * shape + rng.normal(size=n * periods)
        Y = EFFECT * T + 2 * unit_effect + shape + rng.normal(size=n * periods)
        return PanelData(Y, T, x[:, None], unit, date, np.array([EFFECT]))

    return draw


PANEL: dict[str, Callable[[int, np.random.Generator], PanelData]] = {
    "linear": _panel(square=False),
    "square": _panel(square=True),
}


# --------------------------------------------------------------------------- dynamic treatments


def _dynamic(joint: bool) -> Callable[[int, np.random.Generator], PanelData]:
    """Three periods. The state keeps half of its value and gains 0.6 per unit of treatment.

    The first control is that state; the two others are redrawn every period and act on the
    treatment, on the next state and on the final outcome. Every treatment adds 0.5 to the final
    outcome directly. Through the state the second adds 0.6 and the first 0.6 * 0.5.
    """

    def draw(n: int, rng: np.random.Generator) -> PanelData:
        periods = 3
        states, treatments = np.zeros((n, periods, 3)), np.zeros((n, periods))
        state = rng.normal(size=n)
        for t in range(periods):
            other = rng.normal(size=(n, 2))
            pressure = 1.5 * _both_positive(other) if joint else 0.5 * (other[:, 0] + other[:, 1])
            treatments[:, t] = 0.5 * state + pressure + rng.normal(size=n)
            states[:, t] = np.column_stack([state, other])
            if t < periods - 1:
                shock = rng.normal(size=n)
                state = 0.5 * state + 0.6 * treatments[:, t] + 1.5 * pressure + shock
        final = 0.5 * treatments.sum(axis=1) + state + 1.5 * pressure + rng.normal(size=n)
        Y = np.zeros((n, periods))
        Y[:, -1] = final
        unit = np.repeat(np.arange(n), periods)
        date = np.tile(np.arange(periods), n)
        X = states.reshape(-1, 3)
        return PanelData(Y.ravel(), treatments.ravel(), X, unit, date, np.array([0.8, 1.1, 0.5]))

    return draw


DYNAMIC_TREATMENTS: dict[str, Callable[[int, np.random.Generator], PanelData]] = {
    "linear": _dynamic(joint=False),
    "interaction": _dynamic(joint=True),
}
