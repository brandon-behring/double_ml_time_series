"""Classical estimators of a treatment effect, to set beside double machine learning.

Each function takes an outcome, a treatment and controls as float arrays with one row per
observation, and returns an :class:`Estimate`. ``dml_ts.validation.method_comparison`` runs them
on the same rows as the package's own estimators.

They are here so that a comparison is made with a correct opponent: the intercept is counted,
standard errors account for an estimated propensity, and the lasso penalty is the one its theory
is about. The tests compare every one of them with an independent implementation (statsmodels,
or the R packages ``hdm`` and ``Matching``).

References
----------
Abadie, A., & Imbens, G. W. (2006). Large sample properties of matching estimators for average
treatment effects. Econometrica, 74(1), 235-267.

Abadie, A., & Imbens, G. W. (2011). Bias-corrected matching estimators for average treatment
effects. Journal of Business & Economic Statistics, 29(1), 1-11.

Belloni, A., Chen, D., Chernozhukov, V., & Hansen, C. (2012). Sparse models and methods for
optimal instruments with an application to eminent domain. Econometrica, 80(6), 2369-2429.

Belloni, A., Chernozhukov, V., & Hansen, C. (2014). Inference on treatment effects after
selection among high-dimensional controls. Review of Economic Studies, 81(2), 608-650.

Jordà, Ò. (2005). Estimation and inference of impulse responses by local projections. American
Economic Review, 95(1), 161-182.

Lunceford, J. K., & Davidian, M. (2004). Stratification and weighting via the propensity score
in estimation of causal treatment effects. Statistics in Medicine, 23(19), 2937-2960.

Robins, J. M. (1994). Correcting for non-compliance in randomized trials using structural nested
mean models. Communications in Statistics - Theory and Methods, 23(8), 2379-2412.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray
from scipy import sparse
from scipy.spatial.distance import cdist
from scipy.special import expit
from scipy.stats import norm
from sklearn.linear_model import Lasso
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer
from temporalcv import newey_west_se

from dml_ts.dml._utils import theta_via_fwl
from dml_ts.dml.dynamic_g_estimation import _solve_panel_moments

Array = NDArray[np.float64]
Target = Literal["ate", "att"]


@dataclass(frozen=True)
class Estimate:
    """A point estimate with its standard error (NaN if the method has no valid one)."""

    value: float
    se: float


def _least_squares(design: Array, targets: Array) -> tuple[Array, Array, int]:
    """Coefficients, residuals and the rank of the design."""
    coefficients, _, rank, _ = np.linalg.lstsq(design, targets, rcond=None)
    fitted = design @ coefficients
    return np.asarray(coefficients, float), np.asarray(targets - fitted, float), int(rank)


def _standardized(X: Array) -> Array:
    """Columns with mean zero and unit variance; a constant column becomes zero."""
    spread = X.std(axis=0)
    return np.asarray((X - X.mean(axis=0)) / np.where(spread > 0, spread, 1.0))


# --------------------------------------------------------------------------- regression


def ols_effect(
    Y: Array, T: Array, controls: Array, *, hac: bool = False, bandwidth: int | None = None
) -> Estimate:
    """Coefficient of T in the least-squares regression of Y on a constant, T and the controls.

    Args:
        Y: Outcome.
        T: Treatment, of any kind.
        controls: Regressors besides T, with any number of columns, zero included. Collinear
            columns are allowed: they change neither the coefficient nor its standard error.
        hac: False for the heteroskedasticity-robust standard error (HC1). True for the
            Newey-West one, for rows in time order.
        bandwidth: Number of autocovariances with ``hac=True``. None takes the integer part of
            ``n ** (1/3)``, the rule of ``TemporalPLRDML``.

    Both standard errors carry the factor ``n / (n - k)`` for ``k`` estimated coefficients.

    Examples:
        >>> import numpy as np
        >>> T = np.array([0.0, 0.0, 1.0, 1.0])
        >>> round(ols_effect(np.array([1.0, 3.0, 4.0, 8.0]), T, np.empty((4, 0))).value, 10)
        4.0
    """
    n = len(Y)
    design = np.column_stack([np.ones(n), controls])
    _, residuals, rank = _least_squares(design, np.column_stack([Y, T]))
    spare_rows = n - rank - 1
    if spare_rows < 1:
        raise ValueError(f"{rank + 1} coefficients cannot be estimated from {n} rows")
    outcome, treatment = residuals.T
    slope, _ = theta_via_fwl(
        outcome,
        treatment,
        treatment=T,
        no_variation_msg="The controls leave the treatment no variation",
    )
    scores = (outcome - slope * treatment) * treatment / np.mean(treatment**2)
    if hac:
        se = newey_west_se(scores, bandwidth="auto" if bandwidth is None else bandwidth).se
    else:
        se = np.sqrt(np.mean(scores**2) / n)
    return Estimate(slope, float(se * np.sqrt(n / spare_rows)))


def spline_terms(X: Array) -> Array:
    """Cubic splines of each control, with five knots at its quantiles, and no interactions.

    A control with ten or fewer distinct values enters as it is.
    """
    X = _standardized(X)
    smooth = np.array([len(np.unique(column)) > 10 for column in X.T], dtype=bool)
    if not smooth.any():
        return X
    splines = SplineTransformer(n_knots=5, degree=3, knots="quantile", include_bias=False)
    return np.column_stack([X[:, ~smooth], splines.fit_transform(X[:, smooth])])


def product_terms(X: Array) -> Array:
    """The controls, their squares and all their pairwise products."""
    return np.asarray(PolynomialFeatures(2, include_bias=False).fit_transform(_standardized(X)))


# --------------------------------------------------------------------------- lasso selection


def plug_in_lasso_selection(y: Array, X: Array) -> NDArray[np.bool_]:
    """Which columns of X a lasso regression of y keeps under the plug-in penalty.

    The penalty of a column is proportional to the standard deviation of the column times the
    regression error, and its level bounds the largest score with probability
    ``1 - 0.1 / log(n)`` (Belloni, Chen, Chernozhukov and Hansen 2012). The error is unknown, so
    it is taken from a least-squares fit on the columns selected last, up to 15 times. No
    cross-validation is involved: the penalty is chosen for inference and not for prediction,
    and keeps fewer columns.
    """
    n, p = X.shape
    y, X = y - y.mean(), X - X.mean(axis=0)
    level = 1.1 * norm.ppf(1 - 0.1 / np.log(n) / (2 * p)) / np.sqrt(n)

    def error_of_refit(columns: NDArray[np.int64]) -> Array:
        return _least_squares(X[:, columns], y)[1]

    # Start from the error left by the five columns most correlated with y.
    length = np.linalg.norm(X, axis=0)
    correlation = np.abs(X.T @ y) / np.where(length > 0, length, np.inf)
    error = error_of_refit(np.argsort(-correlation, kind="stable")[:5])
    kept = np.zeros(p, dtype=bool)
    for _ in range(15):
        loadings = np.sqrt(np.mean((X * error[:, None]) ** 2, axis=0))
        scaled = X / np.where(loadings > 0, loadings, np.inf)
        fit = Lasso(alpha=level, fit_intercept=False, tol=1e-6, max_iter=20_000).fit(scaled, y)
        kept = fit.coef_ != 0
        previous, error = error, error_of_refit(np.flatnonzero(kept))
        if abs(previous.std() - error.std()) < 1e-5:
            break
    return np.asarray(kept)


def single_selection(
    Y: Array, T: Array, X: Array, *, hac: bool = False, bandwidth: int | None = None
) -> Estimate:
    """OLS on the controls that a lasso for the outcome keeps, with T never penalized.

    This is the natural use of a lasso and it is not valid: a control that moves the treatment
    strongly and the outcome weakly is dropped, although leaving it out biases the effect.
    """
    beside_treatment = np.column_stack([np.ones(len(T)), T])
    _, residuals, _ = _least_squares(beside_treatment, np.column_stack([Y, X]))
    kept = plug_in_lasso_selection(residuals[:, 0], residuals[:, 1:])
    return ols_effect(Y, T, X[:, kept], hac=hac, bandwidth=bandwidth)


def double_selection(
    Y: Array, T: Array, X: Array, *, hac: bool = False, bandwidth: int | None = None
) -> Estimate:
    """OLS on the controls that matter for the outcome or for the treatment.

    Two lasso regressions, of Y on X and of T on X, each keep a set of controls; the effect
    comes from OLS on the union (Belloni, Chernozhukov and Hansen 2014). Like double machine
    learning it tolerates mistakes in either regression, and it needs both to be well
    approximated by a few linear terms.
    """
    kept = plug_in_lasso_selection(Y, X) | plug_in_lasso_selection(T, X)
    return ols_effect(Y, T, X[:, kept], hac=hac, bandwidth=bandwidth)


# --------------------------------------------------------------------------- propensity scores


def _logit(T: Array, X: Array, trim: float, target: Target) -> tuple[Array, Array]:
    """Design matrix and fitted probabilities of a logistic regression by maximum likelihood.

    For the effect on the treated only the upper bound applies, as in ``double_ml_interactive``.
    """
    design = np.column_stack([np.ones(len(T)), _standardized(X)])
    coefficients = np.zeros(design.shape[1])
    for _ in range(50):
        probability = expit(design @ coefficients)
        information = design.T @ (design * (probability * (1 - probability))[:, None])
        step = np.linalg.lstsq(information, design.T @ (T - probability), rcond=None)[0]
        coefficients += step
        if np.abs(step).max() < 1e-8:
            low = trim if target == "ate" else 0.0
            return design, np.clip(expit(design @ coefficients), low, 1 - trim)
    raise ValueError(
        "The logistic regression for the propensity did not converge: the controls may "
        "separate the treated from the untreated rows"
    )


def _logit_influence(T: Array, design: Array, probability: Array) -> Array:
    """Influence value of every row on the coefficients of the logistic regression."""
    information = design.T @ (design * (probability * (1 - probability))[:, None]) / len(T)
    return np.asarray(design * (T - probability)[:, None] @ np.linalg.pinv(information))


def _from_influence(value: float, influence: Array) -> Estimate:
    return Estimate(value, float(np.sqrt(np.mean(influence**2) / len(influence))))


def propensity_weighting(
    Y: Array, T: Array, X: Array, *, trim: float = 0.01, target: Target = "ate"
) -> Estimate:
    """Average effect of a 0/1 treatment by normalized inverse-propensity weighting.

    The propensity is a logistic regression, and the standard error accounts for its estimation
    (Lunceford and Davidian 2004). It takes a trimmed propensity for the fitted one. Where a tenth
    of the rows was trimmed, that made it 3% smaller than the exact one. With ``target="att"`` the
    effect is averaged over the treated: their weights are one, and an untreated row is weighted by
    its odds of treatment.
    """
    design, e = _logit(T, X, trim, target)
    if target == "ate":
        weight_1, weight_0 = T / e, (1 - T) / (1 - e)
        change_1, change_0 = -(1 - e), e  # relative change of a weight with the log-odds
    else:
        weight_1, weight_0 = T, (1 - T) * e / (1 - e)
        change_1, change_0 = np.zeros(len(T)), np.ones(len(T))
    weight_1, weight_0 = weight_1 / weight_1.mean(), weight_0 / weight_0.mean()
    mean_1, mean_0 = np.mean(weight_1 * Y), np.mean(weight_0 * Y)
    error_1, error_0 = weight_1 * (Y - mean_1), weight_0 * (Y - mean_0)
    gradient = np.mean((error_1 * change_1 - error_0 * change_0)[:, None] * design, axis=0)
    influence = error_1 - error_0 + _logit_influence(T, design, e) @ gradient
    return _from_influence(float(mean_1 - mean_0), influence)


def parametric_aipw(
    Y: Array, T: Array, X: Array, *, trim: float = 0.01, target: Target = "ate"
) -> Estimate:
    """Average effect of a 0/1 treatment by AIPW with linear and logistic regressions.

    The scores are those of ``double_ml_interactive``, for all units or for the treated; the
    nuisances are a linear regression in each arm and a logistic propensity, fitted on all rows.
    The estimate is consistent if either is correctly specified, and the standard error is valid
    under the same condition.
    """
    n = len(Y)
    design, e = _logit(T, X, trim, target)
    odds = e / (1 - e)
    if target == "ate":
        # Per arm: sign, rows, their weight, its derivative in the log-odds, all fitted values.
        arms = [
            (1.0, T, T / e, -T / odds, 1.0),
            (-1.0, 1 - T, (1 - T) / (1 - e), (1 - T) * odds, 1.0),
        ]
        scale = 1.0
        signal = np.zeros(n)
    else:
        arms = [(-1.0, 1 - T, (1 - T) * odds, (1 - T) * odds, 0.0)]
        scale = float(T.mean())
        signal = T * Y
    drift_of_propensity = np.zeros(design.shape[1])
    from_outcome = np.zeros(n)
    for sign, arm, weight, change, everyone in arms:
        # The fitted values are averaged over all units, or over the treated.
        averaged = np.ones(n) if everyone else T
        rows = arm == 1
        coefficients = _least_squares(design[rows], Y[rows])[0]
        fitted = design @ coefficients
        error = arm * (Y - fitted)
        signal += sign * (averaged * fitted + weight * error)
        moment = np.linalg.pinv(design[rows].T @ design[rows] / n)
        drift = np.mean((averaged - weight)[:, None] * design, axis=0)
        from_outcome += sign * error * (design @ moment @ drift)
        drift_of_propensity += sign * np.mean((change * error)[:, None] * design, axis=0)
    effect = float(signal.mean() / scale)
    centered = signal - effect * (np.ones(n) if target == "ate" else T)
    influence = centered + from_outcome + _logit_influence(T, design, e) @ drift_of_propensity
    return _from_influence(effect, influence / scale)


# --------------------------------------------------------------------------- matching


def _nearest(
    points: Array, pool: Array, count: int, *, rows: NDArray[np.int64] | None = None
) -> sparse.csr_matrix:
    """Weights of the ``count`` nearest pool members of every point; each row sums to one.

    Members tied for the last place all count. With ``rows`` the points are those rows of the
    pool, and none is its own neighbour.
    """
    if rows is not None:
        points = pool[rows]
    blocks = []
    for start in range(0, len(points), 1000):
        distance = cdist(points[start : start + 1000], pool)
        if rows is not None:
            distance[np.arange(len(distance)), rows[start : start + 1000]] = np.inf
        reach = np.partition(distance, count - 1, axis=1)[:, [count - 1]]
        near = distance <= reach * (1 + 1e-10)
        blocks.append(sparse.csr_matrix(near / near.sum(axis=1, keepdims=True)))
    return sparse.vstack(blocks, format="csr")


def nearest_neighbour_matching(
    Y: Array,
    T: Array,
    X: Array,
    *,
    neighbours: int = 4,
    bias_adjusted: bool = True,
    target: Target = "ate",
) -> Estimate:
    """Average effect of a 0/1 treatment by matching each row to rows of the other arm.

    The missing outcome of a row is the mean outcome of its nearest neighbours in the other
    arm, with replacement, in the Euclidean distance between standardized controls. With
    ``bias_adjusted=True`` a linear regression on the matched rows removes what remains of the
    difference between a row's controls and its neighbours' (Abadie and Imbens 2011). With
    ``target="att"`` only the treated are matched. The standard error is that of Abadie and
    Imbens (2006), with the outcome variance at a row estimated from the row and as many nearest
    neighbours in its own arm.
    """
    X = _standardized(X)
    arms = [np.flatnonzero(T == arm) for arm in (0, 1)]
    if min(map(len, arms)) <= neighbours:
        raise ValueError(f"Matching on {neighbours} neighbours needs more rows in each arm")
    missing, times_used, squares_used, variance = np.zeros((4, len(Y)))
    matched = [(arms[1], arms[0])] + ([(arms[0], arms[1])] if target == "ate" else [])
    for own, other in matched:
        weights = _nearest(X[own], X[other], neighbours)
        times_used[other] = np.ravel(weights.sum(axis=0))
        squares_used[other] = np.ravel(weights.multiply(weights).sum(axis=0))
        missing[own] = weights @ Y[other]
        if bias_adjusted:
            root = np.sqrt(times_used[other])[:, None]
            design = np.column_stack([np.ones(len(other)), X[other]])
            coefficients = _least_squares(root * design, root[:, 0] * Y[other])[0]
            missing[own] += (X[own] - weights @ X[other]) @ coefficients[1:]
        # Sample variance over a used row and its nearest neighbours in the same arm.
        used = np.flatnonzero(times_used[other])
        peers = _nearest(X[other], X[other], neighbours, rows=used)
        inverse_size = np.ravel(peers.multiply(peers).sum(axis=1))
        at_row = Y[other][used]
        mean = (peers @ Y[other] + inverse_size * at_row) / (1 + inverse_size)
        square = (peers @ Y[other] ** 2 + inverse_size * at_row**2) / (1 + inverse_size)
        variance[other[used]] = (square - mean**2) * (1 + inverse_size)
    own = arms[1] if target == "att" else np.arange(len(Y))
    effects = np.where(T == 1, Y - missing, missing - Y)[own]
    effect = float(effects.mean())
    # A row that stands in for others adds its own outcome variance once for each use, and with
    # both arms matched it also enters its own effect.
    reuse = times_used**2 - squares_used + (2 * times_used if target == "ate" else 0)
    total = np.sum((effects - effect) ** 2) + np.sum(reuse * variance)
    return Estimate(effect, float(np.sqrt(total) / len(own)))


# --------------------------------------------------------------------------- vector autoregression


def lagged(values: Array, n_lags: int) -> Array:
    """Lags 1 to ``n_lags`` of the columns, for rows ``n_lags`` onwards."""
    values = values.reshape(len(values), -1)
    n = len(values)
    return np.column_stack([values[n_lags - lag : n - lag] for lag in range(1, n_lags + 1)])


def var_impulse_response(
    Y: Array, T: Array, X: Array, horizons: Sequence[int], *, n_lags: int = 1
) -> list[Estimate]:
    """Response of Y to a one-unit shock to T, from a vector autoregression of (X, T, Y).

    The shock is identified by that order: T responds to X within the period, and Y to both.
    Every equation is estimated by OLS on the variables ordered before it and ``n_lags`` lags of
    all variables, and the responses follow by iterating the system. At horizon zero the
    estimate is the coefficient of T in the last equation, that is, OLS on the same history.
    Standard errors use the delta method with homoskedastic, serially uncorrelated shocks.
    """
    series = np.column_stack([X, T, Y])
    n_variables = series.shape[1]
    past, present = lagged(series, n_lags), series[n_lags:]
    rows = len(present)
    equations: list[Array] = []
    covariances: list[Array] = []
    for j in range(n_variables):
        design = np.column_stack([np.ones(rows), present[:, :j], past])
        coefficients, error, rank = _least_squares(design, present[:, j])
        if rows <= rank:
            raise ValueError(f"{rank} coefficients cannot be estimated from {rows} rows")
        equations.append(coefficients)
        covariances.append(np.linalg.pinv(design.T @ design) * (error @ error) / (rows - rank))

    last = max(horizons)
    shocked, outcome = n_variables - 2, n_variables - 1

    def responses(system: list[Array]) -> Array:
        path = np.zeros((last + 1, n_variables))
        for h in range(last + 1):
            for j, coefficients in enumerate(system):
                now, before = coefficients[1 : 1 + j], coefficients[1 + j :]
                lags = [
                    path[h - lag] if h >= lag else np.zeros(n_variables)
                    for lag in range(1, n_lags + 1)
                ]
                path[h, j] = path[h, :j] @ now + np.concatenate(lags) @ before
                if h == 0 and j == shocked:
                    path[h, j] += 1.0
        return path[list(horizons), outcome]

    center = responses(equations)
    variance = np.zeros(len(horizons))
    for j, covariance in enumerate(covariances):
        gradient = np.empty((len(equations[j]), len(horizons)))
        for k, value in enumerate(equations[j]):
            step = 1e-5 * max(1.0, abs(value))
            moved = []
            for change in (step, -step):
                system = [b.copy() for b in equations]
                system[j][k] += change
                moved.append(responses(system))
            gradient[k] = (moved[0] - moved[1]) / (2 * step)
        variance += np.einsum("ph,pq,qh->h", gradient, covariance, gradient)
    return [Estimate(float(v), float(s)) for v, s in zip(center, np.sqrt(variance))]


# --------------------------------------------------------------------------- g-estimation


def linear_g_estimation(Y: Array, T: Array, X: Array) -> list[Estimate]:
    """Effect of each period's treatment on the final outcome, by linear g-estimation.

    The last effect comes from OLS of Y on the last treatment and everything before it. It is
    then subtracted from Y, and the effect of the treatment before follows in the same way from
    what precedes that one (Robins 1994). This is the recursion of ``DynamicGEstimationDML``
    with linear regressions that are fitted to the rows they predict.

    Args:
        Y: Final outcome, one value per unit, shape (n,).
        T: Treatments in time order, shape (n, m).
        X: States, each measured before the treatment of its period, shape (n, m, p).

    Returns:
        One estimate per period. The standard errors allow for heteroskedasticity across units
        and for the estimation of the later effects.
    """
    n, m = T.shape
    residuals = []
    for period in range(m):
        history = np.column_stack([np.ones(n), X[:, : period + 1].reshape(n, -1), T[:, :period]])
        residuals.append(_least_squares(history, np.column_stack([Y, T]))[1])
    effects, covariance = _solve_panel_moments(
        [r[:, 0] for r in residuals], [r[:, 1:] for r in residuals], T
    )
    return [Estimate(float(v), float(s)) for v, s in zip(effects, np.sqrt(np.diag(covariance)))]
