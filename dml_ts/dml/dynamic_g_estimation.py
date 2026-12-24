"""Recursive dynamic g-estimation (Lewis & Syrgkanis, 2021).

Implements ``DynamicGEstimationDML`` -- a Neyman-orthogonal, cross-fitted
g-estimator for *linear structural nested mean models* that recovers
**period-specific blips** ``theta = (theta_1, ..., theta_m)`` over an m-period
horizon. This is the recursive dynamic treatment-effect method that
``TemporalPLRDML`` is explicitly **not** (the latter returns a single scalar
effect after controlling for lagged treatment).

Reference:

- Lewis, G. and Syrgkanis, V. (2021). *Double/Debiased Machine Learning for
  Dynamic Treatment Effects via g-Estimation.* NeurIPS. arXiv:2002.07285.

Algorithm (panel of n i.i.d. trajectories x m periods), recursive backward
peeling -- a dynamic version of Robinson's partial linear model::

    for tau = m-1 ... 0:
        H_tau = history available before T_tau  (states X_0..tau, treatments T_0..tau-1)
        cross-fit (over units) the residual-maker M_tau, residualize on H_tau:
            R_tau = M_tau Y_final          (residualized final outcome)
            T~_s  = M_tau T_s   for all s  (residualized treatments)
        peeled residual outcome:  Y~^(tau) = R_tau - sum_{s>tau} theta_s T~_s
        orthogonal moment:        theta_tau = <T~_tau, Y~^(tau)> / <T~_tau, T~_tau>

Inference is the joint M-estimation sandwich over the stacked moments
``g_{i,tau} = T~_tau,i (R_tau,i - sum_{s>=tau} theta_s T~_s,i)``, whose Jacobian
is upper-triangular -- this correctly propagates the cross-stage coupling that
Lewis & Syrgkanis note breaks per-stage Neyman orthogonality. Clustered by unit
(panel) or HAC/Newey-West (single series).

``mode="series"`` is the single-unit, stationarity-based adaptation (also in
Lewis & Syrgkanis): a stationary distributed-lag g-estimation
``Y_t = sum_k theta_{k+1} T_{t-k} + g(X_t) + u_t`` with HAC inference.
"""

from __future__ import annotations

import os
import warnings
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal, TypeAlias

import numpy as np
from numpy.typing import NDArray
from scipy import stats
from sklearn.base import BaseEstimator, clone, is_classifier
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.model_selection import KFold
from sklearn.multioutput import MultiOutputClassifier, MultiOutputRegressor
from temporalcv import (
    TimeSeriesCrossValidator,
    ci_ordered,
    coverage_in_unit,
    finite_se,
    optimal_bandwidth,
    psd,
)

from ._results import ResultBase
from ._utils import (
    as_validated_arrays,
    is_numerically_constant,
    no_variation_tolerance,
    predict_conditional_mean,
    read_controls_as_floats,
    refuse_masked_entries,
    theta_via_fwl,
)

ArrayLike: TypeAlias = np.ndarray | list[float]
ModelSpec: TypeAlias = str | BaseEstimator
Mode = Literal["panel", "series"]

_DEFAULT_N_JOBS = int(os.environ.get("DML_N_JOBS", "-1"))

# Series lags whose residuals have a direction below sqrt(eps) of their largest one are
# linearly dependent to working precision. The normal equations square the condition
# number, so no digit of their solution is reliable beyond this point. The level term of
# ``no_variation_tolerance`` uses the same constant.
_DEPENDENT_LAGS_RATIO = float(np.sqrt(np.finfo(float).eps))


def _warn_if_ill_conditioned(matrix: NDArray[np.float64], name: str, *, tol: float = 1e12) -> None:
    """Warn loudly when a moment Jacobian to be inverted is near-singular.

    An ill-conditioned (but not exactly singular) Jacobian produces a
    finite-but-meaningless inverse and an enormous standard error that otherwise
    passes every downstream validator silently. Per the repo's no-silent-failure
    rule, surface weak identification rather than report garbage with a straight
    face.
    """
    cond = float(np.linalg.cond(matrix))
    if not np.isfinite(cond) or cond > tol:
        warnings.warn(
            f"{name} is ill-conditioned (cond={cond:.3e}): treatment residual "
            "variation is too weak to identify the period blip — the reported "
            "standard errors are unreliable.",
            RuntimeWarning,
            stacklevel=2,
        )


@dataclass(frozen=True, slots=True, eq=False)
class DynamicGEstimationResult(ResultBase):
    """Result of recursive dynamic g-estimation.

    Attributes:
        theta_t: Per-period blips ``(m,)`` -- ``theta_t[k]`` is the effect of a
            unit blip in the period-``k`` treatment on the final-period outcome
            (panel) or the lag-``k`` distributed-lag effect (series).
        se_t: Standard errors ``(m,)`` from the joint sandwich (panel) or HAC
            (series).
        ci_lower_t: Lower confidence bounds ``(m,)``.
        ci_upper_t: Upper confidence bounds ``(m,)``.
        p_value_t: Two-sided p-values ``(m,)`` for ``H0: theta_k = 0``.
        cumulative_effect: ``sum(theta_t)``.
        cumulative_se: Standard error of the cumulative effect.
        n_units: Number of trajectories (1 for the series).
        n_periods: Horizon m.
        alpha: Significance level used for the intervals.
        cov: Joint covariance matrix ``(m, m)`` of ``theta_t``.
        nuisance_r2_t: Out-of-fold R^2 of the outcome nuisance at each stage.
        backend: ``"custom"`` (this estimator) or ``"econml"`` (reference).
        mode: ``"panel"`` or ``"series"``.

    Examples:
        >>> import numpy as np
        >>> from dml_ts.dml.dynamic_g_estimation import DynamicGEstimationDML
        >>> rng = np.random.default_rng(0)
        >>> L = 400
        >>> X = rng.standard_normal((L, 1))
        >>> T = 0.5 * X[:, 0] + rng.standard_normal(L)
        >>> Y = np.zeros(L)
        >>> Y[1:] = 1.0 * T[1:] + 0.5 * T[:-1] + X[1:, 0] + rng.standard_normal(L - 1)
        >>> est = DynamicGEstimationDML(n_periods=2, model_y="ridge", model_t="ridge",
        ...                             n_folds=3, random_state=0)
        >>> result = est.fit(Y, T, X, mode="series")
        >>> result.theta_t.shape
        (2,)
        >>> isinstance(result.cumulative_effect, float)
        True
    """

    theta_t: NDArray[np.float64]
    se_t: NDArray[np.float64]
    ci_lower_t: NDArray[np.float64]
    ci_upper_t: NDArray[np.float64]
    p_value_t: NDArray[np.float64]
    cumulative_effect: float
    cumulative_se: float
    n_units: int
    n_periods: int
    alpha: float
    cov: NDArray[np.float64]
    nuisance_r2_t: NDArray[np.float64]
    backend: str = "custom"
    mode: str = "panel"

    def _validate(self) -> None:
        """B3 numeric hard-fails at the result boundary."""
        if not np.all(np.isfinite(self.theta_t)):
            raise ValueError("DynamicGEstimationResult.theta_t contains non-finite values")
        finite_se(self.se_t, name="DynamicGEstimationResult.se_t")
        finite_se(self.cumulative_se, name="DynamicGEstimationResult.cumulative_se")
        ci_ordered(self.ci_lower_t, self.ci_upper_t, name="DynamicGEstimationResult.ci_t")
        coverage_in_unit(self.p_value_t, name="DynamicGEstimationResult.p_value_t")
        if self.cov is not None:
            psd(self.cov, name="DynamicGEstimationResult.cov")

    def __repr__(self) -> str:
        blips = ", ".join(f"{v:.3f}" for v in self.theta_t)
        return (
            f"DynamicGEstimationResult(theta_t=[{blips}], "
            f"cumulative={self.cumulative_effect:.3f}, backend={self.backend!r})"
        )

    def summary(self) -> str:
        """Return a formatted per-period results table."""
        lines = [
            "Recursive Dynamic G-Estimation (Lewis-Syrgkanis)",
            "=" * 56,
            f"Backend: {self.backend}   Mode: {self.mode}   Units: {self.n_units}   "
            f"Periods (m): {self.n_periods}",
            "",
            f"{'period':>6} {'theta_t':>10} {'se':>9} "
            f"{'[' + str(int((1 - self.alpha) * 100)) + '% CI]':>20} {'p':>8}",
        ]
        for k in range(self.n_periods):
            ci = f"[{self.ci_lower_t[k]:.3f}, {self.ci_upper_t[k]:.3f}]"
            lines.append(
                f"{k:>6} {self.theta_t[k]:>10.4f} {self.se_t[k]:>9.4f} {ci:>20} "
                f"{self.p_value_t[k]:>8.4f}"
            )
        lines.append("-" * 56)
        lines.append(
            f"Cumulative effect: {self.cumulative_effect:.4f} (se {self.cumulative_se:.4f})"
        )
        return "\n".join(lines)


def _resolve_model(spec: ModelSpec, random_state: int | None) -> BaseEstimator:
    """Resolve a model spec (string alias or estimator) into a regressor.

    Conditional means ``E[Y|H]`` and ``E[T|H]`` are both estimated by
    regression (valid for continuous and binary treatment alike, where the
    treatment mean is the propensity).
    """
    if isinstance(spec, BaseEstimator):
        return clone(spec)
    if spec == "random_forest":
        return RandomForestRegressor(
            n_estimators=100, random_state=random_state, n_jobs=_DEFAULT_N_JOBS
        )
    if spec == "gradient_boosting":
        return GradientBoostingRegressor(random_state=random_state)
    if spec in ("linear", "ols"):
        return LinearRegression()
    if spec == "ridge":
        return Ridge(alpha=1.0)
    raise ValueError(
        f"Unknown model spec {spec!r}. Use an sklearn estimator or one of "
        "'random_forest', 'gradient_boosting', 'linear', 'ridge'."
    )


def _crossfit_residualize(
    H: NDArray[np.float64],
    targets: NDArray[np.float64],
    model: BaseEstimator,
    splits: Sequence[tuple[NDArray[np.int64], NDArray[np.int64]]],
) -> NDArray[np.float64]:
    """Fit on the supplied folds and return residuals, with NaN on unscored rows."""
    if hasattr(model, "__sklearn_tags__"):
        target_tags = model.__sklearn_tags__().target_tags
        multi_output, single_output = target_tags.multi_output, target_tags.single_output
    else:  # scikit-learn 1.3–1.5
        tags = model._get_tags()
        multi_output, single_output = tags["multioutput"], not tags["multioutput_only"]
    if targets.shape[1] > 1 and not multi_output:
        wrapper = MultiOutputClassifier if is_classifier(model) else MultiOutputRegressor
        model = wrapper(model, n_jobs=1)
    fit_targets = targets.ravel() if targets.shape[1] == 1 and single_output else targets

    preds = np.full_like(targets, np.nan, dtype=float)
    for train, test in splits:
        fitted = clone(model).fit(H[train], fit_targets[train])
        preds[test] = predict_conditional_mean(fitted, H[test]).reshape(len(test), targets.shape[1])
    return np.asarray(targets - preds, dtype=np.float64)


def _solve_panel_moments(
    R: Sequence[NDArray[np.float64]],
    Ttil: Sequence[NDArray[np.float64]],
    treatments: NDArray[np.float64],
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Blips and their joint covariance from the residuals of every period.

    Args:
        R: ``R[tau]`` is the final outcome residualized on the history of period ``tau``, (n,).
        Ttil: ``Ttil[tau]`` holds all treatments residualized on that history, (n, m).
        treatments: The treatments themselves, (n, m).
    """
    n, m = treatments.shape
    # Backward recursion for point estimates.
    theta = np.zeros(m)
    for tau in range(m - 1, -1, -1):
        y_peeled = R[tau].copy()
        for s in range(tau + 1, m):
            y_peeled -= theta[s] * Ttil[tau][:, s]
        t_tau = Ttil[tau][:, tau]
        theta[tau], _ = theta_via_fwl(
            y_peeled,
            t_tau,
            treatment=treatments[:, tau],
            no_variation_msg=(
                f"No residual treatment variation at period {tau} (weak/colinear treatment)."
            ),
        )

    # Joint sandwich variance over the stacked moments (upper-triangular Jacobian).
    g = np.zeros((n, m))
    G = np.zeros((m, m))
    for tau in range(m):
        t_tau = Ttil[tau][:, tau]
        resid_full = R[tau] - Ttil[tau][:, tau:] @ theta[tau:]
        g[:, tau] = t_tau * resid_full
        for s in range(tau, m):
            G[tau, s] = -float(np.mean(t_tau * Ttil[tau][:, s]))
    meat = (g.T @ g) / n
    _warn_if_ill_conditioned(G, "panel moment Jacobian G")
    G_inv = np.linalg.inv(G)
    cov = (G_inv @ meat @ G_inv.T) / n
    return theta, cov


def _are_dependent(columns: NDArray[np.float64]) -> tuple[bool, float]:
    """Whether columns of non-zero norm are linearly dependent to working precision.

    The columns are scaled to unit norm, so the test measures directions and not sizes.
    Returns the verdict and the ratio of the smallest to the largest singular value.

    Examples:
        >>> import numpy as np
        >>> a = np.array([1.0, -1.0, 1.0, -1.0])
        >>> _are_dependent(np.column_stack([a, -a]))[0]
        True
        >>> _are_dependent(np.column_stack([a, np.array([1.0, 2.0, 3.0, 5.0])]))[0]
        False
    """
    spectrum = np.linalg.svd(columns / np.linalg.norm(columns, axis=0), compute_uv=False)
    ratio = float(spectrum[-1] / spectrum[0])
    return ratio <= _DEPENDENT_LAGS_RATIO, ratio


def _refuse_unidentified_lags(lags: NDArray[np.float64], residuals: NDArray[np.float64]) -> None:
    """Raise when the lag effects of the series fit are not identified on the scored rows.

    The checks on the lags themselves hold for every nuisance learner. Those on the
    residuals depend on how well the learner reproduces the treatment: a learner that
    fits a lag exactly leaves rounding residue, one that only approximates it does not.

    Args:
        lags: Treatment lags on the scored rows, ``(rows, m)``; column ``k`` is ``T_{t-k}``.
        residuals: The same lags after cross-fitted residualization on the controls.

    Raises:
        ValueError: If there are no more scored rows than lags; if a lag is constant on
            the scored rows; if a lag's residuals are within ``no_variation_tolerance``;
            or if the lags, or their residuals, are linearly dependent.

    Examples:
        >>> import numpy as np
        >>> t = np.tile([1.0, -1.0], 20)
        >>> lags = np.column_stack([t[1:], t[:-1]])  # lag 1 is minus lag 0
        >>> _refuse_unidentified_lags(lags, lags)  # doctest: +ELLIPSIS
        Traceback (most recent call last):
            ...
        ValueError: The series treatment Gram matrix is singular to working precision: ...
    """
    rows, m = residuals.shape
    if rows <= m:
        raise ValueError(
            f"Series mode scored {rows} rows for {m} lags: the lag effects are not identified "
            "without more scored rows than lags. Use a longer series or fewer lags."
        )
    for k in range(m):
        if is_numerically_constant(lags[:, k]):
            # Its "residual" is then only the error of the nuisance prediction.
            raise ValueError(
                f"No treatment variation at period {k}: the treatment is constant "
                f"({lags[0, k]:.6g}) on the {rows} scored rows."
            )
        # A lag whose residuals are rounding residue leaves the Gram system solvable
        # with a slope of order 1/eps.
        residual_norm = float(np.linalg.norm(residuals[:, k]))
        tolerance = no_variation_tolerance(lags[:, k])
        if residual_norm <= tolerance:
            raise ValueError(
                f"No residual treatment variation at period {k} (weak/colinear treatment). "
                f"(norm of the treatment residuals {residual_norm:.3g} "
                f"<= bound {tolerance:.3g})"
            )
    # Lags that each vary can still be linearly dependent: lag 1 of an alternating
    # treatment is minus lag 0. The tests are made on the lags and their residuals and
    # not on the Gram matrix. The computed condition number of the Gram matrix saturates
    # near 1/eps, so whether the solver meets a zero pivot there, returns numbers, or
    # fails later in the inversion depends on the machine.
    for columns, what, scaled in (
        (lags - lags.mean(axis=0), "treatment lags", "centered, scaled lags"),
        (residuals, "residualized treatment lags", "scaled lag residuals"),
    ):
        dependent, ratio = _are_dependent(columns)
        if dependent:
            raise ValueError(
                "The series treatment Gram matrix is singular to working precision: the "
                f"{what} are linearly dependent on the scored rows, so the {m} lag effects "
                "are not separately identified (smallest over largest singular value of the "
                f"{scaled} {ratio:.3g} <= {_DEPENDENT_LAGS_RATIO:.3g})."
            )


def _r2(y: NDArray[np.float64], resid: NDArray[np.float64]) -> float:
    if is_numerically_constant(y):
        return 0.0
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    return float(1.0 - np.sum(resid**2) / ss_tot)


class DynamicGEstimationDML:
    """Recursive dynamic g-estimation for period-specific treatment blips.

    Args:
        n_periods: Horizon ``m`` for the series mode (number of distributed
            lags). For the panel mode ``m`` is inferred from ``groups`` and this
            may be left ``None``.
        model_y: Outcome nuisance ``E[Y|H]`` -- sklearn estimator or alias
            (``"random_forest"`` default, ``"linear"``, ``"ridge"``,
            ``"gradient_boosting"``).
        model_t: Treatment nuisance ``E[T|H]`` (same options). With the native
            backend, classifiers must provide probabilities for numeric classes.
        n_folds: Cross-fitting folds (panel KFold over units / series temporal CV).
        gap: Temporal-CV gap (series mode only).
        random_state: Seed for cross-fitting and nuisance models.

    The estimator is honest about its scope: it recovers a *constant* per-period
    blip (linear SNMM). Heterogeneous blips ``theta_tau(X)`` (the paper's Dynamic
    RLearner) are out of scope.

    Examples:
        Panel mode (n i.i.d. unit trajectories, unit-major rows):

        >>> import numpy as np
        >>> from dml_ts.dml.dynamic_g_estimation import DynamicGEstimationDML
        >>> rng = np.random.default_rng(0)
        >>> n_units, m = 150, 2
        >>> groups = np.repeat(np.arange(n_units), m)
        >>> X = rng.standard_normal((n_units * m, 1))
        >>> T = 0.5 * X[:, 0] + rng.standard_normal(n_units * m)
        >>> Y = 1.0 * T + X[:, 0] + rng.standard_normal(n_units * m)
        >>> est = DynamicGEstimationDML(model_y="ridge", model_t="ridge",
        ...                             n_folds=3, random_state=0)
        >>> result = est.fit(Y, T, X, groups=groups)
        >>> result.theta_t.shape
        (2,)
        >>> bool(est.cumulative_effect() == result.cumulative_effect)
        True
    """

    def __init__(
        self,
        n_periods: int | None = None,
        model_y: ModelSpec = "random_forest",
        model_t: ModelSpec = "random_forest",
        n_folds: int = 5,
        gap: int = 0,
        random_state: int | None = None,
    ):
        if n_folds < 2:
            raise ValueError(f"n_folds must be >= 2, got {n_folds}.")
        self.n_periods = n_periods
        self.model_y = model_y
        self.model_t = model_t
        self.n_folds = int(n_folds)
        self.gap = int(gap)
        self.random_state = random_state
        self.result_: DynamicGEstimationResult | None = None

    def fit(
        self,
        Y: ArrayLike,
        T: ArrayLike,
        X: ArrayLike,
        W: ArrayLike | None = None,
        groups: ArrayLike | None = None,
        mode: Mode | None = None,
        alpha: float = 0.05,
    ) -> DynamicGEstimationResult:
        """Estimate the per-period blips.

        Args:
            Y: Outcome, stacked ``(n_rows,)``. Panel: per-period rows
                (unit-major). Series: the single series.
            T: Treatment, same stacking.
            X: Confounders/state, ``(n_rows, p)``.
            W: Optional extra controls appended to ``X`` (same stacking).
            groups: Unit id per row (panel). Required for ``mode="panel"``. Rows must
                be unit-major: each unit's ``m`` periods form one contiguous,
                time-ordered block (the layout from ``np.repeat(unit_ids, m)``, as
                EconML expects). Non-contiguous groups raise ``ValueError``.
            mode: ``"panel"`` (default when ``groups`` is given) or ``"series"``.
            alpha: Significance level for confidence intervals.

        Returns:
            A :class:`DynamicGEstimationResult` (also stored on ``self.result_``).

        Rows are paired by position; labels are never used to reorder them. Y, T, X
        and W are read by value as floats, and ``groups`` is compared as given.

        Raises:
            ValueError: On inconsistent shapes, ragged or non-contiguous panels, or
                missing ``groups`` for the panel mode; when a treatment (a panel
                period or a series lag) has no residual variation; and in series
                mode when the residualized lags are linearly dependent. Also if Y or
                T is not one-dimensional (a column vector or a matrix is refused, not
                flattened); if Y, T, X or W holds a datetime, a timedelta, a complex
                value, text or a masked entry, or X or W is a sparse matrix; if
                ``groups`` has masked entries or not one id per row; or if two of Y, T,
                X, W and ``groups`` are pandas objects with different indexes (pass
                ``.to_numpy()`` when the rows are already in the same order).
        """
        # The one input boundary: Y and T by value, X and W as float arrays, rows by
        # position. An outcome or a treatment that is not one-dimensional is refused: a
        # flattened (n, k) matrix would be read as one series k times as long (#77).
        Y, T, X = as_validated_arrays(
            Y, T, X, numeric_controls=True, also_labelled={"W": W, "groups": groups}
        )
        if W is not None:
            W = read_controls_as_floats("W", W)
            if W.shape[0] != len(Y):
                raise ValueError(f"W rows ({W.shape[0]}) must match Y length ({len(Y)})")
            X = np.hstack([X, W])

        resolved_mode: Mode = (
            mode if mode is not None else ("panel" if groups is not None else "series")
        )
        if resolved_mode == "panel":
            if groups is None:
                raise ValueError("mode='panel' requires groups (unit ids per row).")
            # Identifiers are compared as given, never cast; a masked one is not read.
            refuse_masked_entries("groups", groups)
            unit_ids = np.asarray(groups)
            if unit_ids.shape != (len(Y),):
                raise ValueError(
                    f"groups must hold one unit id per row: got shape {unit_ids.shape} "
                    f"for {len(Y)} rows."
                )
            result = self._fit_panel(Y, T, X, unit_ids, alpha)
        else:
            result = self._fit_series(Y, T, X, alpha)
        self.result_ = result
        return result

    def effect_by_period(self) -> NDArray[np.float64]:
        """Return the fitted per-period blips ``theta_t`` (call ``fit`` first)."""
        return self._fitted().theta_t

    def cumulative_effect(self) -> float:
        """Return the fitted cumulative effect ``sum(theta_t)`` (call ``fit`` first)."""
        return self._fitted().cumulative_effect

    def _fitted(self) -> DynamicGEstimationResult:
        """Return the stored fit result, or raise if ``fit`` has not been called."""
        if self.result_ is None:
            raise ValueError("This estimator is not fitted yet; call fit() first.")
        return self.result_

    # ------------------------------------------------------------------ panel
    def _reshape_panel(
        self, Y: NDArray, T: NDArray, X: NDArray, groups: NDArray
    ) -> tuple[NDArray, NDArray, NDArray]:
        """Reshape stacked rows into (n_units, m) / (n_units, m, p), validating layout.

        Rows must be unit-major: each unit's m periods form one contiguous,
        time-ordered block. Non-contiguous groups would reshape into the wrong
        trajectories, so they are rejected rather than silently mis-handled.
        """
        uniq, counts = np.unique(groups, return_counts=True)
        m = int(counts[0])
        if not np.all(counts == m):
            raise ValueError("Panel is ragged: every group must have the same number of periods.")
        if m < 2:
            raise ValueError(f"Need m >= 2 periods per unit, got {m}.")
        # Each unit must be a single contiguous block (one run in row order); otherwise
        # reshape(n, m) would silently mix periods across units.
        n_runs = 1 + int(np.count_nonzero(groups[1:] != groups[:-1]))
        if n_runs != len(uniq):
            raise ValueError(
                "Panel rows are not unit-major contiguous: each unit's periods must form one "
                "contiguous, time-ordered block (the layout from np.repeat(unit_ids, m), as "
                "EconML expects). Sort rows by unit (stably, preserving time order) first."
            )
        n = len(uniq)
        p = X.shape[1]
        Yp = Y.reshape(n, m)
        Tp = T.reshape(n, m)
        Xp = X.reshape(n, m, p)
        return Yp, Tp, Xp

    def _fit_panel(
        self, Y: NDArray, T: NDArray, X: NDArray, groups: NDArray, alpha: float
    ) -> DynamicGEstimationResult:
        Yp, Tp, Xp = self._reshape_panel(Y, T, X, groups)
        n, m, p = Xp.shape
        Y_final = Yp[:, -1]

        model_y = _resolve_model(self.model_y, self.random_state)
        model_t = _resolve_model(self.model_t, self.random_state)

        splitter = KFold(min(self.n_folds, n), shuffle=True, random_state=self.random_state)
        splits = list(splitter.split(Xp))

        # Per stage tau: residualize [Y_final, T_0..T_{m-1}] on history H_tau.
        R: list[NDArray] = [np.empty(0)] * m
        Ttil: list[NDArray] = [np.empty(0)] * m  # Ttil[tau] is (n, m): col s = M_tau T_s
        nuis_r2 = np.zeros(m)
        for tau in range(m):
            cols = [Xp[:, k, :] for k in range(tau + 1)]  # states through tau
            if tau > 0:
                cols.append(Tp[:, :tau])  # past treatments
            H = np.hstack(cols)
            y_resid = _crossfit_residualize(H, Y_final.reshape(-1, 1), model_y, splits).ravel()
            t_resid = _crossfit_residualize(H, Tp, model_t, splits)
            R[tau] = y_resid
            Ttil[tau] = t_resid
            nuis_r2[tau] = _r2(Y_final, y_resid)

        theta, cov = _solve_panel_moments(R, Ttil, Tp)
        return self._package(theta, cov, alpha, n_units=n, m=m, nuis_r2=nuis_r2, mode="panel")

    # ----------------------------------------------------------------- series
    def _fit_series(
        self, Y: NDArray, T: NDArray, X: NDArray, alpha: float
    ) -> DynamicGEstimationResult:
        if self.n_periods is None:
            raise ValueError("mode='series' requires n_periods (number of distributed lags).")
        m = int(self.n_periods)
        L = len(Y)
        if L <= m + self.n_folds + 10:
            raise ValueError(f"series too short ({L}) for m={m} and n_folds={self.n_folds}.")

        # Distributed-lag design: Y_t on [T_t, T_{t-1}, ..., T_{t-m+1}], controls X_t.
        Tlag = np.column_stack(
            [T[(m - 1 - k) : (L - k)] for k in range(m)]
        )  # (Lv, m), col k = T_{t-k}
        Yv = Y[m - 1 :]
        Xv = X[m - 1 :]
        splits = list(TimeSeriesCrossValidator(n_splits=self.n_folds, gap=self.gap).split(Xv))
        Ytil = _crossfit_residualize(
            Xv, Yv[:, None], _resolve_model(self.model_y, self.random_state), splits
        ).ravel()
        Ttil = _crossfit_residualize(
            Xv, Tlag, _resolve_model(self.model_t, self.random_state), splits
        )
        keep = np.zeros(len(Yv), dtype=bool)
        for _, test in splits:
            keep[test] = True
        Ytil, Ttil = Ytil[keep], Ttil[keep]
        if not (np.isfinite(Ytil).all() and np.isfinite(Ttil).all()):
            raise ValueError("Non-finite nuisance residuals on scored series rows.")
        lk = Ttil.shape[0]

        _refuse_unidentified_lags(Tlag[keep], Ttil)

        gram = Ttil.T @ Ttil
        _warn_if_ill_conditioned(gram, "series treatment Gram")
        theta = np.linalg.solve(gram, Ttil.T @ Ytil)

        # HAC sandwich: scores s_t = Ttil_t (Ytil_t - Ttil_t . theta); bread = (gram/Lk)^{-1}.
        resid_full = Ytil - Ttil @ theta
        scores = Ttil * resid_full[:, None]  # (Lk, m)
        bw = optimal_bandwidth(resid_full, method="newey_west")
        s_hac = _bartlett_long_run_cov(scores, bw)
        bread = np.linalg.inv(gram / lk)
        cov = (bread @ s_hac @ bread.T) / lk

        nuis_r2 = np.full(m, _r2(Yv[keep], Ytil))
        return self._package(theta, cov, alpha, n_units=1, m=m, nuis_r2=nuis_r2, mode="series")

    # ---------------------------------------------------------------- shared
    def _package(
        self,
        theta: NDArray,
        cov: NDArray,
        alpha: float,
        n_units: int,
        m: int,
        nuis_r2: NDArray,
        mode: str,
    ) -> DynamicGEstimationResult:
        # Degenerate variances must raise, never be clipped to 0 and then
        # silently reported as t=0/p=1 (issue #11). max(0.0, nan) == 0.0
        # would additionally have laundered NaN into a zero cumulative SE.
        # The sandwich G_inv @ meat @ G_inv.T is symmetric by construction;
        # float roundoff breaks exact symmetry at large covariance scales.
        # temporalcv>=2.1.0 psd() is scale-aware (rtol) and would no longer
        # false-positive here, but we symmetrize anyway: it is mathematically
        # exact at this scale and keeps the guarantee independent of the
        # validator's tolerance policy. Symmetrizing launders nothing.
        cov = (cov + cov.T) / 2.0
        diag = np.asarray(np.diag(cov), dtype=float)
        finite_se(diag, name="blip variance diagonal")
        se = np.sqrt(diag)
        z = stats.norm.ppf(1 - alpha / 2)
        tstat = theta / se
        pvals = 2 * (1 - stats.norm.cdf(np.abs(tstat)))
        cum = float(theta.sum())
        cum_var = float(np.ones(m) @ cov @ np.ones(m))
        finite_se(cum_var, name="cumulative-effect variance")
        cum_se = float(np.sqrt(cum_var))
        return DynamicGEstimationResult(
            theta_t=theta,
            se_t=se,
            ci_lower_t=theta - z * se,
            ci_upper_t=theta + z * se,
            p_value_t=pvals,
            cumulative_effect=cum,
            cumulative_se=cum_se,
            n_units=n_units,
            n_periods=m,
            alpha=alpha,
            cov=cov,
            nuisance_r2_t=nuis_r2,
            backend="custom",
            mode=mode,
        )


def _bartlett_long_run_cov(scores: NDArray[np.float64], bandwidth: int) -> NDArray[np.float64]:
    """Newey-West (Bartlett) long-run covariance of a multivariate score series.

    ``S = Gamma_0 + sum_{j=1}^{bw} w_j (Gamma_j + Gamma_j^T)``, with Bartlett
    weights ``w_j = 1 - j/(bw+1)`` and ``Gamma_j = (1/T) sum_t s_t s_{t-j}^T``.
    """
    t, k = scores.shape
    s = scores - scores.mean(axis=0, keepdims=True)
    cov = (s.T @ s) / t
    bw = max(0, min(int(bandwidth), t - 1))
    for j in range(1, bw + 1):
        gamma_j = (s[j:].T @ s[:-j]) / t
        weight = 1.0 - j / (bw + 1)
        cov += weight * (gamma_j + gamma_j.T)
    return np.asarray(cov, dtype=np.float64)
