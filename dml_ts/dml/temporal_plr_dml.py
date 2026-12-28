"""
Temporal partially linear DML for time series.

Implements scalar partially linear DML with lagged treatment controls,
time-series cross-fitting, and HAC inference. This module is not an
implementation of Lewis-Syrgkanis dynamic g-estimation.

References:

- Lewis, R. and Syrgkanis, V. (2021). Double/Debiased Machine Learning for
  Dynamic Treatment Effects. NeurIPS.
- Chernozhukov et al. (2018). Double Machine Learning for Treatment and
  Structural Parameters.

Core temporal partially linear DML classes.

Key components:
1. TemporalPLRDML - Scalar PLR DML with time-series cross-validation
2. RollingWindowDML - Local estimation for non-stationary effects
3. PanelDML - Fixed effects + DML for panel data structures

Usage:
    >>> import numpy as np
    >>> from dml_ts.dml import TemporalPLRDML
    >>> rng = np.random.default_rng(0)
    >>> n = 200
    >>> time = np.arange(n)
    >>> X = rng.standard_normal((n, 2))
    >>> T = 0.5 * X[:, 0] + rng.standard_normal(n)
    >>> Y = 2.0 * T + X[:, 1] + rng.standard_normal(n)
    >>> model = TemporalPLRDML(
    ...     n_lags=1,
    ...     model_y="ridge",
    ...     model_t="ridge",
    ...     cv_strategy="time_series_split",
    ...     n_splits=3,
    ... )
    >>> result = model.fit(Y=Y, T=T, X=X, time_index=time)
    >>> isinstance(result.theta, float)
    True
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass
from typing import Any, Literal, get_args

import numpy as np
from numpy.typing import NDArray
from scipy import stats
from sklearn.base import BaseEstimator
from temporalcv import (
    BlockedTimeSeriesCV,
    PurgedKFold,
    PurgedWalkForward,
    TimeSeriesCrossValidator,
    ci_ordered,
    coverage_in_unit,
    finite_se,
    newey_west_se,
)

from ._learners import ModelType, resolve_learner
from ._panel import (
    FIXED_EFFECTS,
    NUISANCE_TREATMENTS,
    REFUSED_BY_NAME_UNLESS_SUPPORTED,
    STUDIED_AND_REFUSED,
    STUDY,
    SUPPORTED_NUISANCE,
    FixedEffects,
    PanelInference,
    PanelNuisance,
    PanelNuisanceNotValidatedWarning,
    cross_fit_panel,
    group_codes,
    panel_standard_error,
    refuse_nonlinear_learner,
)
from ._results import ResultBase
from ._utils import (
    as_validated_arrays,
    cross_fit_predictions,
    is_numerically_constant,
    theta_via_fwl,
)
from ._utils import compute_r2 as _compute_r2
from .double_ml import _influence_function_se

# Type aliases
ArrayLike = np.ndarray | list[float]
CVStrategy = Literal["time_series_split", "blocked_cv", "purged_cv", "two_sided"]
KernelType = Literal["bartlett", "parzen", "quadratic_spectral"]


@dataclass(frozen=True, slots=True, eq=False)
class TemporalPLRDMLResult(ResultBase):
    """Result container for TemporalPLRDML estimation.

    Attributes:
        theta: Scalar treatment effect estimate
        se: Standard error (HAC-adjusted for time series)
        t_stat: t-statistic = theta / se
        ci_lower: Lower 95% confidence interval bound
        ci_upper: Upper 95% confidence interval bound
        p_value: Two-sided p-value for H0: theta = 0
        n_samples: Number of observations
        n_periods: Number of observations used after lag and temporal-CV filtering
        outcome_r2_cv: Cross-validated R² for outcome model
        treatment_r2_cv: Cross-validated R² for treatment model
        hac_bandwidth: Bandwidth used for HAC covariance
        cv_strategy: Cross-validation strategy used
        Y_residual: Outcome residuals (Ỹ = Y - m̂(X))
        T_residual: Treatment residuals (T̃ = T - ℓ̂(X))
        influence_scores: Influence function values for each observation
        dropped_initial_rows: Rows excluded because temporal CV cannot produce
            out-of-fold predictions without training on future observations. None with
            two-sided folds
        lagged_rows_dropped: Rows excluded by lag-feature construction
        hac_prewhitened: Whether the scores were prewhitened for the standard error

    Examples:
        >>> import numpy as np
        >>> from dml_ts.dml import TemporalPLRDML
        >>> np.random.seed(0)
        >>> n = 200
        >>> X = np.random.randn(n, 2)
        >>> T = 0.5 * X[:, 0] + np.random.randn(n)
        >>> Y = 2.0 * T + X[:, 1] + np.random.randn(n)
        >>> result = TemporalPLRDML(n_lags=1, model_y="ridge", model_t="ridge",
        ...                         n_splits=3).fit(Y, T, X)
        >>> isinstance(result.theta, float)
        True
        >>> bool(result.ci_lower < result.ci_upper)
        True
    """

    theta: float
    se: float
    t_stat: float
    ci_lower: float
    ci_upper: float
    p_value: float
    n_samples: int
    n_periods: int
    outcome_r2_cv: float
    treatment_r2_cv: float
    hac_bandwidth: int
    cv_strategy: str
    Y_residual: NDArray[np.float64]
    T_residual: NDArray[np.float64]
    influence_scores: NDArray[np.float64]
    dropped_initial_rows: int = 0
    lagged_rows_dropped: int = 0
    hac_prewhitened: bool = False

    def _validate(self) -> None:
        """B3 numeric hard-fails at the result boundary."""
        if not np.isfinite(self.theta):
            raise ValueError(f"TemporalPLRDMLResult.theta is not finite: {self.theta!r}")
        finite_se(self.se, name="TemporalPLRDMLResult.se")
        ci_ordered(self.ci_lower, self.ci_upper, name="TemporalPLRDMLResult.ci")
        coverage_in_unit(self.p_value, name="TemporalPLRDMLResult.p_value")

    def __repr__(self) -> str:
        return (
            f"TemporalPLRDMLResult(θ={self.theta:.4f}, SE={self.se:.4f}, "
            f"95% CI=[{self.ci_lower:.4f}, {self.ci_upper:.4f}], "
            f"p={self.p_value:.4f})"
        )

    def summary(self) -> str:
        """Return formatted summary of TemporalPLRDML results."""
        whitened = ", after prewhitening" if self.hac_prewhitened else ""
        return f"""
Temporal PLR DML Results
========================
Treatment Effect (θ):    {self.theta:.4f}
HAC Standard Error:      {self.se:.4f}
t-statistic:             {self.t_stat:.2f}
p-value:                 {self.p_value:.4f}
95% Confidence Interval: [{self.ci_lower:.4f}, {self.ci_upper:.4f}]

Sample Information:
  Observations:          {self.n_samples}
  Used observations:     {self.n_periods}
  Lag rows dropped:      {self.lagged_rows_dropped}
  CV rows dropped:       {self.dropped_initial_rows}

Nuisance Model Diagnostics:
  Outcome R² (CV):       {self.outcome_r2_cv:.3f}
  Treatment R² (CV):     {self.treatment_r2_cv:.3f}

HAC Inference:
  Bandwidth:             {self.hac_bandwidth}{whitened}
  CV Strategy:           {self.cv_strategy}

Interpretation:
  A one-unit increase in treatment is associated with a
  {self.theta:.4f} unit change in outcome (p={self.p_value:.4f}).
  Standard errors are HAC-corrected for serial correlation.
"""


def _create_lagged_features(
    X: NDArray[np.float64],
    T: NDArray[np.float64],
    n_lags: int,
) -> tuple[NDArray[np.float64], int]:
    """Create lagged controls for temporal partially linear DML.

    Constructs a feature matrix with current controls and lagged treatment
    values. The resulting estimator remains scalar PLR DML, not a recursive
    dynamic treatment-effect estimator.

    Args:
        X: Covariates (n_samples, n_features)
        T: Treatment (n_samples,)
        n_lags: Number of lags to include

    Returns:
        Tuple of (augmented feature matrix, number of rows lost to lags)
    """
    n_samples = X.shape[0]

    if X.ndim == 1:
        X = X.reshape(-1, 1)

    # Build lagged features: [X_t, T_{t-1}, T_{t-2}, ..., T_{t-n_lags}]
    # Also include lagged X if desired: [X_t, X_{t-1}, ..., T_{t-1}, ...]
    lagged_cols: list[NDArray[np.float64]] = []

    # Current X
    lagged_cols.append(X[n_lags:])

    # Lagged treatments
    for lag in range(1, n_lags + 1):
        T_lagged = T[n_lags - lag : n_samples - lag].reshape(-1, 1)
        lagged_cols.append(T_lagged)

    X_augmented = np.hstack(lagged_cols)
    return X_augmented, n_lags


def _cross_fit_nuisance_time_series(
    X: NDArray[np.float64],
    Y: NDArray[np.float64],
    T: NDArray[np.float64],
    cv: TimeSeriesCrossValidator | BlockedTimeSeriesCV | PurgedWalkForward | PurgedKFold,
    outcome_model: BaseEstimator,
    treatment_model: BaseEstimator,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Generate cross-fitted predictions for nuisance models using time series CV.

    Each fold trains its nuisance models on earlier observations (with ``PurgedKFold``
    also on later ones) and predicts the outcomes and treatments for its held-out rows.

    Args:
        X: Covariates (n, p)
        Y: Outcome (n,)
        T: Treatment (n,)
        cv: Time series cross-validator
        outcome_model: Model for E[Y|X]
        treatment_model: Model for E[T|X]

    Returns:
        Tuple of (Y_hat, T_hat) cross-fitted predictions
    """
    # temporalcv splitters share split(X, y=None, groups=None) — splitting
    # is positional. Materialize the folds to detect silent shortfall.
    # temporalcv>=2.1.0 raises natively on under-provisioned configs across
    # the whole purged family (PurgedWalkForward since #32, its fixed-window
    # and embargo guards since #35/#36, the forward-only siblings since
    # v2.0), so this is splitter-agnostic defense-in-depth for any conforming
    # splitter that under-yields rather than raising.
    splits = list(cv.split(X, Y))
    if len(splits) < cv.get_n_splits():
        warnings.warn(
            f"CV yielded {len(splits)} of {cv.get_n_splits()} requested folds; "
            "the configuration is under-provisioned for this sample size. "
            "Uncovered rows are excluded via dropped_initial_rows.",
            RuntimeWarning,
            stacklevel=2,
        )

    # Early observations may be uncovered by expanding-window temporal CV;
    # cross_fit_predictions leaves them NaN so the estimator excludes them
    # rather than training on future observations to fill the gaps.
    return cross_fit_predictions(X, Y, T, splits, outcome_model, treatment_model)


def _check_folds(cv_strategy: str, gap: int) -> None:
    """Refuse a fold scheme that does not exist, e.g. "forward", before any row is read."""
    strategies = get_args(CVStrategy)
    if cv_strategy not in strategies:
        raise ValueError(f"cv_strategy must be one of {strategies}, got {cv_strategy!r}")
    if isinstance(gap, bool) or not isinstance(gap, (int, np.integer)) or gap < 0:
        raise ValueError(f"gap must be a non-negative integer, got {gap!r}")


class TemporalPLRDML:
    """Temporal partially linear DML for scalar treatment effects.

    Implements scalar PLR DML for ordered data, handling:
    - Lagged treatment controls
    - Time-indexed confounders
    - Autocorrelation in residuals (HAC standard errors)
    - Cross-fitting by blocks of consecutive rows (``cv_strategy`` says which rows train)

    The algorithm:
    1. Create lagged controls
    2. Use time series cross-validation to generate out-of-sample predictions
    3. Compute residuals: Ỹ = Y - m̂(X), T̃ = T - ℓ̂(X)
    4. Estimate θ via FWL: θ̂ = Σ(Ỹ·T̃) / Σ(T̃²)
    5. Compute HAC standard errors (Newey-West) for autocorrelation

    Args:
        n_lags: Past treatment values to append to the supplied controls. Supply
            any lagged outcomes or lagged confounders as columns of X.
        model_y: Learner of the outcome nuisance: one of the names "ridge_boosting" (the
            default: ridge regression, then boosted trees on what it leaves), "ridge",
            "lasso", "linear", "random_forest" and "gradient_boosting", or a scikit-learn
            estimator, which is cloned for every fold and keeps its own seed. A name stands
            for a regressor, also for a treatment coded 0 and 1; ``dml_ts.dml._learners``
            says what each name stands for, and how "ridge_boosting" and "lasso" choose
            their penalty within the training rows of a fold. A classifier contributes its
            predicted mean.
        model_t: Learner of the treatment nuisance, likewise
        cv_strategy: Which rows train the learners that score a block of rows.
            "time_series_split" (an expanding window), "blocked_cv" and "purged_cv" train on
            earlier rows only, so the first rows are never scored. "two_sided" trains on the
            rows before and after the block, and scores every row. It is meant for relations
            that are stable over time and for dependence that dies out with distance. Keep to
            earlier rows if the result has to reflect what was known at each date, or if the
            argument for the interval is that the scores are martingale differences
        n_splits: Number of CV splits
        gap: Rows left out between the training rows and the scored block. "blocked_cv" leaves
            out whole blocks instead: one, or ``gap // 10`` if that is more. "two_sided"
            leaves rows out on both sides, and at least ``n_lags`` of them, because the
            rows just after the block hold its treatments among their controls. If X holds
            lags itself, use a gap no shorter than the longest of them. If the outcome lies
            ``h`` periods ahead, use ``h``, and with "two_sided" ``h`` plus the longest lag
        hac_bandwidth: Bandwidth for HAC covariance (None = automatic; 0 = no lags)
        hac_kernel: Kernel for HAC estimation
        random_state: Random seed for reproducibility
        hac_prewhiten: Fit a first-order autoregression to the scores, estimate the
            long-run variance of its errors, and scale it back (Andrews and Monahan 1992).
            With persistent scores the interval is wider and covers more often, though still
            less often than its nominal level

    Examples:
        >>> import numpy as np
        >>> from dml_ts.dml import TemporalPLRDML
        >>> np.random.seed(42)
        >>> n = 300
        >>> time = np.arange(n)
        >>> X = np.random.randn(n, 3)
        >>> T = 0.5 * X[:, 0] + 0.3 * np.sin(time / 50) + np.random.randn(n)
        >>> Y = 2.0 * T + np.exp(X[:, 1] / 2) + np.random.randn(n)
        >>> model = TemporalPLRDML(n_lags=3, model_y="ridge", model_t="ridge", n_splits=3)
        >>> result = model.fit(Y, T, X, time_index=time)
        >>> bool(abs(result.theta - 2.0) < 0.3)  # Should be close to 2.0
        True
        >>> model = TemporalPLRDML(n_lags=3, model_y="ridge", model_t="ridge", n_splits=3,
        ...                        cv_strategy="two_sided", hac_prewhiten=True)
        >>> model.fit(Y, T, X).n_periods, result.n_periods  # rows that are scored
        (297, 222)
    """

    def __init__(
        self,
        n_lags: int = 1,
        model_y: ModelType | BaseEstimator = "ridge_boosting",
        model_t: ModelType | BaseEstimator = "ridge_boosting",
        cv_strategy: CVStrategy = "time_series_split",
        n_splits: int = 5,
        gap: int = 0,
        hac_bandwidth: int | None = None,
        hac_kernel: KernelType = "bartlett",
        random_state: int | None = None,
        hac_prewhiten: bool = False,
    ):
        """Initialize TemporalPLRDML.

        Args:
            n_lags: Number of past treatments to append to X
            model_y: Learner of the outcome nuisance, by name or as an estimator
            model_t: Learner of the treatment nuisance, by name or as an estimator
            cv_strategy: Which rows train the learners of a scored block
            n_splits: Number of cross-validation splits
            gap: Rows left out next to the scored block, as described above
            hac_bandwidth: HAC bandwidth (None = automatic floor(n^(1/3))
                selection; 0 = no lags, i.e. heteroskedasticity-only SEs)
            hac_kernel: Kernel function for HAC estimation
            random_state: Random seed
            hac_prewhiten: Whether to prewhiten the scores for the standard error

        Raises:
            ValueError: If hac_bandwidth is not None or a non-negative int, if n_lags or
                gap is not a non-negative int, or if cv_strategy is unknown.
        """
        if hac_bandwidth is not None and (
            isinstance(hac_bandwidth, bool)
            or not isinstance(hac_bandwidth, (int, np.integer))
            or hac_bandwidth < 0
        ):
            raise ValueError(
                f"hac_bandwidth must be None or a non-negative int, got {hac_bandwidth!r}"
            )
        if isinstance(n_lags, bool) or not isinstance(n_lags, (int, np.integer)) or n_lags < 0:
            raise ValueError(f"n_lags must be a non-negative integer, got {n_lags!r}")
        _check_folds(cv_strategy, gap)
        self.n_lags = int(n_lags)  # as Python integers: a splitter negates the gap
        self.model_y = model_y
        self.model_t = model_t
        self.cv_strategy = cv_strategy
        self.n_splits = n_splits
        self.gap = int(gap)
        self.hac_bandwidth = hac_bandwidth
        self.hac_kernel = hac_kernel
        self.random_state = random_state
        self.hac_prewhiten = hac_prewhiten

        # Fitted state
        self._outcome_model: BaseEstimator | None = None
        self._treatment_model: BaseEstimator | None = None
        self._is_fitted = False
        self._result: TemporalPLRDMLResult | None = None

        # Data state
        self._Y_residual: NDArray[np.float64] | None = None
        self._T_residual: NDArray[np.float64] | None = None
        self._X_augmented: NDArray[np.float64] | None = None

    def _create_cv(
        self, n_samples: int
    ) -> TimeSeriesCrossValidator | BlockedTimeSeriesCV | PurgedWalkForward | PurgedKFold:
        """Create the appropriate cross-validator based on strategy."""
        if self.cv_strategy == "time_series_split":
            return TimeSeriesCrossValidator(
                n_splits=self.n_splits,
                gap=self.gap,
                expanding=True,
            )
        elif self.cv_strategy == "blocked_cv":
            # BlockedTimeSeriesCV uses gap_blocks instead of gap
            # Convert gap (observations) to gap_blocks (number of blocks)
            return BlockedTimeSeriesCV(
                n_splits=self.n_splits,
                gap_blocks=max(1, self.gap // 10) if self.gap > 0 else 1,
            )
        elif self.cv_strategy == "purged_cv":
            # Forward-only purged walk (temporalcv): it leaves out `gap` observations
            # before each test window and never trains on later ones. Folds that train
            # on both sides are the strategy "two_sided". gap maps directly to the
            # absolute purge_gap.
            return PurgedWalkForward(
                n_splits=self.n_splits,
                purge_gap=self.gap,
                # Explicit: gap maps EXACTLY to the purge distance; without
                # this, PurgedWalkForward's default 1%-of-test embargo would
                # add undisclosed extra separation.
                embargo_pct=0.0,
            )
        elif self.cv_strategy == "two_sided":
            return PurgedKFold(
                n_splits=self.n_splits,
                purge_gap=max(self.gap, self.n_lags),
                embargo_pct=0.0,  # the same distance before and after the block
            )
        else:
            raise ValueError(f"Unknown CV strategy: {self.cv_strategy}")

    def fit(
        self,
        Y: ArrayLike,
        T: ArrayLike,
        X: ArrayLike,
        time_index: ArrayLike | None = None,
        alpha: float = 0.05,
    ) -> TemporalPLRDMLResult:
        """Fit the TemporalPLRDML model.

        Estimates the common slope θ in the partially linear model:
            Y_t = θ·T_t + g(X_t, T_{t-1}, ..., T_{t-L}) + ε_t

        using Neyman-orthogonal moment conditions, time series cross-fitting,
        and HAC standard errors.

        Rows are paired by position and must be in time order; labels are never used
        to reorder them. Y, T and X are read by value as floats.

        Args:
            Y: Outcome variable (n_samples,)
            T: Treatment variable (n_samples,)
            X: Confounders (n_samples, n_features). Converted to a float array.
            time_index: Accepted for API compatibility and length-validated;
                splitting is positional (row order), so the values are not used.
                A labelled time_index takes part in the index comparison
            alpha: Significance level for confidence intervals (default 0.05)

        Returns:
            TemporalPLRDMLResult with treatment effect, HAC SE, and diagnostics

        Raises:
            ValueError: If the inputs have incompatible shapes; if Y or T is not
                one-dimensional; if Y, T or X holds a datetime, a timedelta, a complex
                value, text or a masked entry, or X is a sparse matrix; if two of Y, T,
                X and time_index are pandas objects with different indexes (pass
                ``.to_numpy()`` when the rows are already in the same order); or if the
                treatment has no variation on the scored rows.
        """
        # The one input boundary: Y and T by value, X as a float array, rows by position.
        Y, T, X = as_validated_arrays(
            Y, T, X, numeric_controls=True, also_labelled={"time_index": time_index}
        )
        n_samples = len(Y)
        if not 0 < alpha < 1:
            raise ValueError(f"alpha must be in (0, 1), got {alpha!r}")

        # Create time index if not provided
        if time_index is not None and len(np.asarray(time_index)) != n_samples:
            raise ValueError(
                f"time_index length ({len(np.asarray(time_index))}) must match "
                f"Y length ({n_samples})"
            )

        # Create lagged features
        if self.n_lags > 0:
            X_augmented, n_dropped = _create_lagged_features(X, T, self.n_lags)
            Y_eff = Y[self.n_lags :]
            T_eff = T[self.n_lags :]
        else:
            X_augmented = X
            Y_eff = Y
            T_eff = T
            n_dropped = 0

        n_effective = len(Y_eff)

        # Set up nuisance models
        outcome_model = resolve_learner("model_y", self.model_y, self.random_state)
        treatment_model = resolve_learner("model_t", self.model_t, self.random_state)

        # Create time series cross-validator
        cv = self._create_cv(n_effective)

        # Cross-fit nuisance models
        Y_hat, T_hat = _cross_fit_nuisance_time_series(
            X=X_augmented,
            Y=Y_eff,
            T=T_eff,
            cv=cv,
            outcome_model=outcome_model,
            treatment_model=treatment_model,
        )

        # Expanding-window temporal CV cannot predict the earliest rows without
        # using future observations. Exclude rows without true out-of-fold
        # predictions from all downstream residual and inference calculations.
        valid_oof_mask = np.isfinite(Y_hat) & np.isfinite(T_hat)
        dropped_initial_rows = int(np.sum(~valid_oof_mask))
        if not valid_oof_mask.any():
            raise ValueError(
                "Temporal cross-fitting produced no out-of-fold predictions. "
                "Use more observations, fewer splits, or a smaller gap/purge setting."
            )

        Y_used = Y_eff[valid_oof_mask]
        T_used = T_eff[valid_oof_mask]
        X_used = X_augmented[valid_oof_mask]
        Y_hat_used = Y_hat[valid_oof_mask]
        T_hat_used = T_hat[valid_oof_mask]
        n_used = len(Y_used)

        # Only scored rows carry out-of-fold treatment variation. If the treatment is
        # constant on all of them, its "residual" there is the error of the nuisance
        # prediction alone: the slope then rests on how the two nuisance fits err together
        # and not on any held-out variation, and its standard error is too small (#76).
        # This refuses numerical constancy only (a spread within rounding of the level); a
        # treatment that varies on a few scored rows is fitted, and its interval can be far
        # too short (#81).
        if is_numerically_constant(T_used):
            raise ValueError(
                f"Treatment has no variation on the scored rows: the treatment is constant "
                f"({T_used[0]:.6g}) on the {n_used} rows that have an out-of-fold prediction. "
                f"The other {n_samples - n_used} rows have none and are not scored, so "
                "variation there does not identify the effect"
            )

        # Compute cross-validated R² on rows with valid OOF predictions.
        outcome_r2_cv = _compute_r2(Y_used, Y_hat_used)
        treatment_r2_cv = _compute_r2(T_used, T_hat_used)
        if outcome_r2_cv < -0.25 or treatment_r2_cv < -0.25:
            warnings.warn(
                "Nuisance model diagnostics are poor: at least one temporal "
                "cross-validated R² is below -0.25. Check controls, stationarity, "
                "overlap, and nuisance model specification.",
                RuntimeWarning,
                stacklevel=2,
            )

        # Compute residuals
        Y_tilde = Y_used - Y_hat_used
        T_tilde = T_used - T_hat_used

        # Store for later use
        self._Y_residual = Y_tilde
        self._T_residual = T_tilde
        self._X_augmented = X_used

        # Estimate theta via FWL
        theta, _ = theta_via_fwl(
            Y_tilde,
            T_tilde,
            treatment=T_used,
            no_variation_msg=(
                "Treatment has no variation after controlling for X and lags. "
                "This may indicate perfect prediction of T by X."
            ),
        )
        T_tilde_sq_mean = np.mean(T_tilde**2)

        if T_tilde_sq_mean < 1e-6 * np.var(T_used):
            warnings.warn(
                "Treatment residual variation is very low after controlling for "
                "X and lags. Overlap may be weak and inference may be unstable.",
                RuntimeWarning,
                stacklevel=2,
            )

        # Compute influence scores
        influence_scores = (Y_tilde - theta * T_tilde) * T_tilde / T_tilde_sq_mean

        # Compute HAC standard errors via temporalcv. The "residuals" for
        # HAC are the influence scores; HACResult.se is sqrt(long-run
        # variance / n) — the variance of the MEAN — so no further scaling
        # (issue #7 was a second division by n at exactly this point).
        if not np.all(np.isfinite(influence_scores)):
            raise ValueError(
                "Influence scores contain non-finite values; check the "
                "nuisance model predictions and input data for NaN/inf."
            )
        hac_res = newey_west_se(
            influence_scores,
            bandwidth=self.hac_bandwidth if self.hac_bandwidth is not None else "auto",
            kernel=self.hac_kernel,
            prewhiten=self.hac_prewhiten,
        )
        hac_se = float(hac_res.se)
        bandwidth_used = int(hac_res.bandwidth)

        # Compute inference statistics
        # Degenerate SEs must raise, never fabricate t=0/p=1 (issue #11).
        finite_se(hac_se, name="HAC standard error")
        t_stat = theta / hac_se
        p_value = float(2 * (1 - stats.norm.cdf(abs(t_stat))))

        # Confidence interval
        z_crit = stats.norm.ppf(1 - alpha / 2)
        ci_lower = theta - z_crit * hac_se
        ci_upper = theta + z_crit * hac_se

        # Store fitted models
        self._outcome_model = outcome_model
        self._treatment_model = treatment_model
        self._is_fitted = True

        # Create result
        result = TemporalPLRDMLResult(
            theta=theta,
            se=hac_se,
            t_stat=t_stat,
            ci_lower=ci_lower,
            ci_upper=ci_upper,
            p_value=p_value,
            n_samples=n_samples,
            n_periods=n_used,
            outcome_r2_cv=outcome_r2_cv,
            treatment_r2_cv=treatment_r2_cv,
            hac_bandwidth=bandwidth_used,
            cv_strategy=self.cv_strategy,
            Y_residual=Y_tilde,
            T_residual=T_tilde,
            influence_scores=influence_scores,
            dropped_initial_rows=dropped_initial_rows,
            lagged_rows_dropped=n_dropped,
            hac_prewhitened=self.hac_prewhiten,
        )

        self._result = result
        return result

    def effect(
        self,
        X: ArrayLike | None = None,
        T0: float = 0.0,
        T1: float = 1.0,
    ) -> np.ndarray:
        """Estimate treatment effect.

        For the partially linear model, the treatment effect is constant
        (homogeneous), so this returns the estimated θ for all observations.

        Args:
            X: Covariate values used only to set output length; unused by PLR
            T0: Baseline treatment value (default 0)
            T1: Counterfactual treatment value (default 1)

        Returns:
            Array of treatment effects (θ × (T1 - T0) for each observation)

        Raises:
            ValueError: If model not fitted
        """
        if not self._is_fitted or self._result is None:
            raise ValueError("Model must be fitted before calling effect(). Call fit() first.")

        # For partially linear model, effect is homogeneous
        theta = self._result.theta
        effect_size = theta * (T1 - T0)

        if X is not None:
            n = len(np.asarray(X))
            return np.full(n, effect_size)
        elif self._T_residual is not None:
            return np.full(len(self._T_residual), effect_size)
        else:
            return np.array([effect_size])

    def effect_interval(
        self,
        X: ArrayLike | None = None,
        alpha: float = 0.05,
        T0: float = 0.0,
        T1: float = 1.0,
    ) -> tuple[np.ndarray, np.ndarray]:
        """Compute confidence interval for treatment effect.

        Returns HAC-adjusted confidence intervals for the treatment effect.

        Args:
            X: Covariate values used only to set output length; unused by PLR
            alpha: Significance level (default 0.05 for 95% CI)
            T0: Baseline treatment value
            T1: Counterfactual treatment value

        Returns:
            Tuple of (lower_bound, upper_bound) arrays

        Raises:
            ValueError: If model not fitted
        """
        if not self._is_fitted or self._result is None:
            raise ValueError(
                "Model must be fitted before calling effect_interval(). Call fit() first."
            )

        if not 0 < alpha < 1:
            raise ValueError(f"alpha must be in (0, 1), got {alpha!r}")
        scale = T1 - T0
        estimate = self._result.theta * scale
        margin = stats.norm.ppf(1 - alpha / 2) * self._result.se * abs(scale)
        lower, upper = estimate - margin, estimate + margin

        if X is not None:
            n = len(np.asarray(X))
            return np.full(n, lower), np.full(n, upper)
        elif self._T_residual is not None:
            n = len(self._T_residual)
            return np.full(n, lower), np.full(n, upper)
        else:
            return np.array([lower]), np.array([upper])


class RollingWindowDML:
    """Rolling-window DML for non-stationary treatment effects.

    Estimates local treatment effects using a moving window approach,
    useful when treatment effects vary over time.

    Each complete window contains exactly `window_size` consecutive rows.
    Window starts advance by `step_size` from zero. The center is the row at
    `start + window_size // 2`, the later middle row for an even-sized window.
    Returns local effects and HAC standard errors at those row positions.

    By default the folds of a window go forward, so its first block only trains and is never scored.
    If the effect moves, the estimate therefore belongs to later dates than the center: with three
    folds by an eighth of a window, on average. With ``cv_strategy="two_sided"`` every row of a
    window is scored, by learners trained on both sides of its block.

    Args:
        window_size: Size of rolling window
        step_size: Step between window centers
        model_y: Learner of the outcome nuisance, by name or as a scikit-learn estimator,
            as in ``TemporalPLRDML``. The default here is "random_forest".
        model_t: Learner of the treatment nuisance, likewise
        n_folds: Number of CV folds within each window
        hac_bandwidth: HAC bandwidth (None = auto)
        random_state: Random seed
        cv_strategy: Which rows of the window train the learners of a scored block, as in
            ``TemporalPLRDML``
        gap: Rows left out next to a scored block, as in ``TemporalPLRDML``. No lags are added
            here, so with "two_sided" the gap is what you ask for: make it no shorter than the
            longest lag that X holds

    Examples:
        >>> import numpy as np
        >>> from dml_ts.dml import RollingWindowDML
        >>> np.random.seed(0)
        >>> n = 200
        >>> X = np.random.randn(n, 2)
        >>> T = 0.5 * X[:, 0] + np.random.randn(n)
        >>> Y = 1.5 * T + X[:, 1] + np.random.randn(n)
        >>> model = RollingWindowDML(window_size=80, step_size=40, model_y="ridge",
        ...                          model_t="ridge", n_folds=3)
        >>> _ = model.fit(Y, T, X)
        >>> centers, thetas, ses = model.get_effects()
        >>> bool(len(centers) == len(thetas) == len(ses))
        True
    """

    def __init__(
        self,
        window_size: int = 100,
        step_size: int = 10,
        model_y: ModelType | BaseEstimator = "random_forest",
        model_t: ModelType | BaseEstimator = "random_forest",
        n_folds: int = 3,
        hac_bandwidth: int | None = None,
        random_state: int | None = None,
        cv_strategy: CVStrategy = "time_series_split",
        gap: int = 0,
    ):
        """Initialize RollingWindowDML."""
        for name, value in (("window_size", window_size), ("step_size", step_size)):
            if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or value < 1:
                raise ValueError(f"{name} must be a positive integer, got {value!r}")
        _check_folds(cv_strategy, gap)
        self.window_size = window_size
        self.step_size = step_size
        self.model_y = model_y
        self.model_t = model_t
        self.n_folds = n_folds
        self.hac_bandwidth = hac_bandwidth
        self.random_state = random_state
        self.cv_strategy: CVStrategy = cv_strategy
        self.gap = int(gap)

        self._theta_series: NDArray[np.float64] | None = None
        self._se_series: NDArray[np.float64] | None = None
        self._time_centers: NDArray[np.float64] | None = None
        self._is_fitted = False

    def fit(
        self,
        Y: ArrayLike,
        T: ArrayLike,
        X: ArrayLike,
        time_index: ArrayLike | None = None,
    ) -> RollingWindowDML:
        """Fit rolling-window DML model.

        Rows are paired by position and must be in time order; labels are never used
        to reorder them. Y, T and X are read by value as floats.

        Args:
            Y: Outcome variable (n_samples,)
            T: Treatment variable (n_samples,)
            X: Confounders (n_samples, n_features). Converted to a float array.
            time_index: Optional row labels, length-validated. Returned centers
                are positions in the input, including when labels are supplied.

        Returns:
            self: Fitted model

        Raises:
            ValueError: If the inputs have incompatible shapes; if Y or T is not
                one-dimensional; if Y, T or X holds a datetime, a timedelta, a complex
                value, text or a masked entry, or X is a sparse matrix; or if two of Y,
                T, X and time_index are pandas objects with different indexes (pass
                ``.to_numpy()`` when the rows are already in the same order).
        """
        # The one input boundary: Y and T by value, X as a float array, rows by position.
        Y, T, X = as_validated_arrays(
            Y, T, X, numeric_controls=True, also_labelled={"time_index": time_index}
        )
        n_samples = len(Y)
        if time_index is not None and len(time_index) != n_samples:
            raise ValueError("time_index length must match Y length")
        starts = range(0, n_samples - self.window_size + 1, self.step_size)
        if not starts:
            # window_size too large for the series produces an empty center list,
            # which would otherwise bypass the skip-warning loop and silently
            # return empty estimate arrays from get_effects().
            raise ValueError(
                f"window_size={self.window_size} is too large for n={n_samples}: "
                "no valid rolling-window centers. Reduce window_size or use a "
                "longer series."
            )
        # What is no learner is refused here. Each window would refuse it too, and a window
        # that refuses is skipped: the fit would return without an estimate.
        resolve_learner("model_y", self.model_y, self.random_state)
        resolve_learner("model_t", self.model_t, self.random_state)

        theta_list: list[float] = []
        se_list: list[float] = []
        kept_centers: list[int] = []
        skipped: list[tuple[int, str]] = []

        for start_idx in starts:
            center = start_idx + self.window_size // 2
            end_idx = start_idx + self.window_size

            Y_window = Y[start_idx:end_idx]
            T_window = T[start_idx:end_idx]
            X_window = X[start_idx:end_idx]

            if len(Y_window) < 30:
                skipped.append((center, f"window too small (n={len(Y_window)} < 30)"))
                continue

            # Fit TemporalPLRDML on window
            try:
                dml = TemporalPLRDML(
                    n_lags=0,  # No lags for rolling window
                    model_y=self.model_y,
                    model_t=self.model_t,
                    cv_strategy=self.cv_strategy,
                    n_splits=min(self.n_folds, len(Y_window) // 10),
                    gap=self.gap,
                    hac_bandwidth=self.hac_bandwidth,
                    random_state=self.random_state,
                )
                result = dml.fit(Y_window, T_window, X_window)
            except ValueError as e:
                skipped.append((center, str(e)))
                continue
            # Centers are appended ONLY on success: truncating the center
            # list to len(theta_list) silently relabeled every estimate after
            # a skipped middle window with the wrong timestamp (issue #10).
            theta_list.append(result.theta)
            se_list.append(result.se)
            kept_centers.append(center)

        if skipped:
            details = "; ".join(f"center {c}: {msg}" for c, msg in skipped[:5])
            more = f" (+{len(skipped) - 5} more)" if len(skipped) > 5 else ""
            warnings.warn(
                f"RollingWindowDML skipped {len(skipped)} of {len(starts)} "
                f"windows — {details}{more}. Reported estimates cover only "
                "the successful windows at their correct centers.",
                RuntimeWarning,
                stacklevel=2,
            )

        self._theta_series = np.array(theta_list)
        self._se_series = np.array(se_list)
        self._time_centers = np.asarray(kept_centers, dtype=np.int64)
        self._is_fitted = True

        return self

    def get_effects(self) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
        """Get time series of local treatment effects.

        Returns:
            Tuple of (time_centers, theta_series, se_series)

        Raises:
            ValueError: If model not fitted
        """
        if not self._is_fitted:
            raise ValueError("Model must be fitted first. Call fit().")

        assert self._time_centers is not None
        assert self._theta_series is not None
        assert self._se_series is not None

        return self._time_centers, self._theta_series, self._se_series


@dataclass(frozen=True, slots=True, eq=False, kw_only=True, repr=False)
class PanelDMLResult(TemporalPLRDMLResult):
    """Result of a ``PanelDML`` fit, with the identity of every scored row.

    ``Y_residual``, ``T_residual``, ``influence_scores``, ``scored_row_indices`` and
    ``fold_ids`` are aligned: entry ``k`` of each belongs to input row
    ``scored_row_indices[k]``. Under ``nuisance="first_difference"`` a scored row is the later
    row of a pair of consecutive periods, and the residuals are residuals of differences.

    Attributes:
        nuisance: The nuisance treatment that was fitted.
        inference: The inference method of the standard error.
        scored_row_indices: Positions, in the input, of the scored rows.
        fold_ids: The fold in which each scored row was held out.
        n_units: Number of units with a scored row.
        n_dates: Number of distinct dates among the scored rows.
        unseen_unit_rows: Always 0: the folds hold out whole units, and no row is dropped
            for belonging to a unit the training rows lack.
        singleton_rows: Rows of units that have one row, which unit effects leave without a
            contrast. They are neither scored nor used to train a learner. With
            ``fixed_effects="time"`` there are no unit effects: such rows are used like any
            other, and this count is 0.

    ``n_periods`` keeps the meaning it has in the parent class: the number of scored rows.
    ``dropped_initial_rows`` counts the other rows that are not scored: under
    ``first_difference``, a unit's first row and every row after a gap.
    """

    nuisance: PanelNuisance
    inference: PanelInference
    scored_row_indices: NDArray[np.int64]
    fold_ids: NDArray[np.int64]
    n_units: int
    n_dates: int
    unseen_unit_rows: int
    singleton_rows: int

    def __repr__(self) -> str:
        return (
            f"PanelDMLResult({self.nuisance}, θ={self.theta:.4f}, SE={self.se:.4f}, "
            f"95% CI=[{self.ci_lower:.4f}, {self.ci_upper:.4f}], p={self.p_value:.4f}, "
            f"scored {self.n_periods}/{self.n_samples} rows of {self.n_units} units)"
        )

    def summary(self) -> str:
        """Return the fold design, the nuisance treatment, the inference and the sample."""
        return (
            f"Panel DML ({self.nuisance}, {self.cv_strategy} folds, {self.inference})\n"
            f"Effect: {self.theta:.4f}  SE: {self.se:.4f}  "
            f"95% CI: [{self.ci_lower:.4f}, {self.ci_upper:.4f}]\n"
            f"Scored {self.n_periods}/{self.n_samples} observations from "
            f"{self.n_units} units and {self.n_dates} dates\n"
            f"Rows not scored: {self.singleton_rows} of units with one row, "
            f"{self.dropped_initial_rows} without a preceding period"
        )


class PanelDML:
    """Scalar partially linear DML for a panel with fixed effects.

    The model is ``Y = theta * T + g(X) + alpha_i + U`` and ``T = m(X) + gamma_i + V``, with
    unit effects that may be correlated with the controls (and period effects with
    ``fixed_effects="twoway"``). It is static: no feedback from past outcomes to the treatment
    or the controls, and one effect ``theta`` for every unit and period.

    ``nuisance`` says how the learners see the controls, and it has no default, because the
    choice decides what the estimate assumes:

    - ``"basis_within"``: a cubic polynomial dictionary of the controls is built on levels,
      and the fixed-effect transform is applied to ``Y``, ``T`` and the dictionary. The
      learners must be linear regressors (the names ``"ridge"``, ``"lasso"`` and
      ``"linear"``, or a scikit-learn one such as ``RidgeCV`` or ``LassoCV``). The transform
      is exact when ``g`` and ``m`` lie in the
      span of the dictionary; the estimate then still depends on the fit. For ``p`` controls
      the dictionary has ``C(p + 3, 3) - 1`` columns, 3 for one control and 219 for nine,
      and with many controls the fit degrades: with nine controls and 480 rows the interval
      covered in 73% of 30 simulated panels, where ``"cre"`` kept 97%.
    - ``"cre"``: correlated random effects. Any learner sees ``(X_it, mean_i X)`` on levels,
      and within-unit residuals are taken. Needs the unit effects to depend on the controls
      through their unit means.
    - ``"first_difference"``: any learner predicts the differenced outcome and treatment
      from ``(X_it, X_i,t-1)``. Uses consecutive periods only: a unit's first row and a row
      after a gap are not scored.

    Period effects (``fixed_effects="twoway"``) are projected out exactly only under
    ``"basis_within"``. Under ``"cre"`` the learners are given the period means of the
    controls and of the treatment, taken over the training units, and under
    ``"first_difference"`` a dummy for each date: the period effects are then something the
    learners have to model. Linear learners and boosting did so in simulation (a slope of 2
    came back as 1.97 to 2.03 where leaving the period effect in gave 3.6 to 3.7); the package's
    forest did less well (2.08 and 2.15 in 12 panels). In every case a held-out date without
    a training row is refused, and which dates those are depends on the fold assignment.

    The names ``"ridge"`` and ``"lasso"`` put every column that they are given in units of
    its standard deviation before the penalty acts, and ``"lasso"`` chooses its penalty by
    cross-validation. Their slope then does not depend on the units of the outcome, the
    treatment and the controls (``test/dml/test_learners.py``). Up to 1.1.4 ``"lasso"`` stood
    for a penalty of 0.1 in the units of its target, and its fit changed when the outcome and
    the treatment were rescaled: under ``"basis_within"`` a slope of 2 came back as 1.96, as
    1.47 with both multiplied by 0.1, and as 3.07 with both multiplied by 0.01
    (``docs/audits/2026-11-28_paneldml_study/supplementary_checks.py`` and its output hold
    these figures).

    Demeaning the controls before the learners see them, which this class did before, is not
    offered: it is biased when ``g`` or ``m`` is not linear in the controls.

    Folds hold out whole units, so a unit's rows are never split between training and
    scoring; the units are shuffled with ``random_state``. For a given ``random_state`` the
    estimate does not depend on the order of the input rows; with ``random_state=None`` the
    folds, and with them the estimate, differ from call to call. Standard errors are
    clustered by unit, or by unit and date.
    A clustered interval needs many units whose treatment varies: with one such unit of
    thirty it covered the effect in 13 to 34% of 200 simulated panels, although the estimate
    was unbiased.

    What is supported, by the owner's decision of 2026-11-29: ``"basis_within"`` with a
    cross-validated linear learner (``RidgeCV`` or ``LassoCV``). The study in
    ``docs/audits/2026-11-28_paneldml_study`` ran it on 1,000 simulated panels a cell, with
    one control, six periods and 80 or 160 units. With linear and with quadratic
    confounding, unit effects correlated with the control or not, period effects, and a
    fifth of the rows missing at random, its 95% interval covered the effect in 93 to 96%
    of the panels, and its bias stayed below 0.05 standard deviations of the estimate. By
    its own rule the study draws no verdict (one of thirty checks of its true-nuisance arms
    missed by one panel in a thousand), so these figures are what it measured and not a
    pass. They do not reach beyond what it ran:

    - A slope of the controls that differs from unit to unit is outside the model. There
      the estimate of an effect of 2 was too high by 0.26 and the interval covered in
      fewer than 1% of the panels, at 80 and at 160 units.
    - With feedback from past outcomes to the treatment the interval covered in 86%.
    - With 20 units it covered in 89%.
    - With period effects the margin was thin (929 to 933 panels of 1,000, where the
      study asked for 925), and two-way clustered intervals covered in 88 to 90%: six
      periods are six clusters.
    - With many controls the dictionary grows and the fit degrades (above). One reason is that
      cross-validation chooses a penalty for each of the two learners. Different penalties
      remove different parts of the treatment from the two sides, which can bias the estimate.
      On 200 panels of Chapter 8's design with ten controls, 285 columns, the bias was +0.15 for
      an effect of -0.8, 0.00 for 0 and -0.13 for +0.8. With 55 columns, 400 rows and a noisy
      outcome it was -0.16 for an effect of 1. ``Ridge`` with one small fixed penalty for both
      removed the bias and left most of the spread between panels. A regression with unit
      effects had no visible bias in either design, and the smallest error in Chapter 8's. Fit
      it beside this one (``docs/audits/2026-12-23_method_comparison``, studies ``pricing``
      and ``quoted``).
    - The names of the package are not the learners of the study. ``"ridge"`` has a fixed
      penalty, which the study did not run. ``"lasso"`` chooses its penalty by
      cross-validation as the study's lasso did, on columns in units of their standard
      deviation and with other settings (``run.py`` of the study builds its learners).

    ``"cre"`` and ``"first_difference"`` are not validated, and every fit with them emits a
    ``PanelNuisanceNotValidatedWarning``. With a cross-validated lasso on a cubic
    dictionary they came close and did not make it: with period effects their intervals
    covered in 90.2 to 92.1% of the panels in three of four cells, where 92.5% was asked.
    The package's forest and boosting failed every cell under them, mostly through bias,
    and are refused by name. ``"ridge_boosting"`` fits boosted trees too, was not in the
    study, and is refused by name with them. An estimator object is taken as it is given.

    Args:
        nuisance: ``"basis_within"``, ``"cre"`` or ``"first_difference"``. Required.
        fixed_effects: ``"individual"`` (unit effects), ``"twoway"`` (unit and period
            effects) or ``"time"`` (period effects only, with ``"basis_within"``).
        inference: ``"unit_cluster"``, or ``"two_way_cluster"`` with
            ``fixed_effects="twoway"``.
        model_y: Learner of the outcome nuisance: one of the package's names or a
            scikit-learn estimator, which is cloned. Required. The names are those of
            ``dml_ts.dml._learners``. ``"ridge"`` (penalty 1), ``"lasso"`` (penalty chosen
            by cross-validation) and ``"linear"`` (least squares) are linear, the first two
            on columns in units of their standard deviation. ``"random_forest"``,
            ``"gradient_boosting"`` and ``"ridge_boosting"`` fit trees. The learners of the
            study are other objects: ridge and lasso with penalties chosen by
            cross-validation, and under ``"cre"`` and ``"first_difference"`` on a
            standardized cubic dictionary of their inputs.
        model_t: Learner of the treatment nuisance, likewise. Required.
        n_folds: Number of whole-unit folds.
        random_state: Seed of the fold shuffle and of a learner given by name. A learner
            given as an object keeps its own seed.

    Raises:
        ValueError: For an unknown option, a combination that is not offered, a learner that
            is not linear under ``"basis_within"``, the name ``"random_forest"``,
            ``"gradient_boosting"`` or ``"ridge_boosting"`` under ``"cre"`` or
            ``"first_difference"``, or fewer than two folds.

    Examples:
        >>> import numpy as np
        >>> from dml_ts.dml import PanelDML
        >>> rng = np.random.default_rng(0)
        >>> unit, date = np.indices((40, 5)).reshape(2, -1)
        >>> X = rng.normal(size=(len(unit), 2))
        >>> T = X[:, 0] + rng.normal(size=len(unit))
        >>> Y = 2 * T + X[:, 1] + rng.normal(size=len(unit))
        >>> from sklearn.linear_model import RidgeCV
        >>> learner = RidgeCV(alphas=np.logspace(-3, 3, 13))
        >>> result = PanelDML(nuisance="basis_within", model_y=learner, model_t=learner,
        ...                   n_folds=4, random_state=0).fit(Y, T, X, unit, date)
        >>> (result.n_units, result.n_dates, result.n_periods)
        (40, 5, 200)
        >>> PanelDML(model_y="ridge", model_t="ridge")
        Traceback (most recent call last):
            ...
        TypeError: PanelDML.__init__() missing 1 required keyword-only argument: 'nuisance'
    """

    def __init__(
        self,
        *,
        nuisance: PanelNuisance,
        model_y: ModelType | BaseEstimator,
        model_t: ModelType | BaseEstimator,
        fixed_effects: FixedEffects = "individual",
        inference: Literal["unit_cluster", "two_way_cluster"] = "unit_cluster",
        n_folds: int = 5,
        random_state: int | None = None,
    ):
        if nuisance not in NUISANCE_TREATMENTS:
            raise ValueError(
                f"Unknown nuisance treatment {nuisance!r}: choose 'basis_within', 'cre' or "
                "'first_difference'"
            )
        if fixed_effects not in FIXED_EFFECTS:
            raise ValueError(f"Unknown fixed effects {fixed_effects!r}")
        if nuisance != "basis_within" and fixed_effects == "time":
            raise ValueError(
                f"nuisance={nuisance!r} removes unit effects; with fixed_effects='time' use "
                "nuisance='basis_within'"
            )
        if inference not in ("unit_cluster", "two_way_cluster"):
            raise ValueError(
                f"Unknown panel inference method {inference!r}: choose 'unit_cluster' or "
                "'two_way_cluster'"
            )
        if inference == "two_way_cluster" and fixed_effects != "twoway":
            raise ValueError("inference='two_way_cluster' is offered with fixed_effects='twoway'")
        if n_folds < 2:
            raise ValueError("PanelDML requires at least 2 folds")
        for name, spec in (("model_y", model_y), ("model_t", model_t)):
            learner = resolve_learner(name, spec, random_state)
            if nuisance == "basis_within":
                refuse_nonlinear_learner(name, learner)
            elif isinstance(spec, str) and spec in REFUSED_BY_NAME_UNLESS_SUPPORTED:
                not_studied = (
                    ""
                    if spec in STUDIED_AND_REFUSED
                    else f"{spec!r} fits boosted trees too and was not in that study. "
                )
                raise ValueError(
                    f"{name}={spec!r} is refused with nuisance={nuisance!r}. In the PanelDML "
                    f"study ({STUDY}) the package's forest and boosting failed every gating "
                    f"cell under 'cre' and 'first_difference', mostly through bias. {not_studied}Use "
                    f"nuisance={SUPPORTED_NUISANCE!r} with a cross-validated linear learner "
                    "(RidgeCV or LassoCV), which is the supported configuration, or pass a "
                    "scikit-learn estimator object to answer for the learner yourself."
                )
        self.nuisance = nuisance
        self.fixed_effects = fixed_effects
        self.inference = inference
        self.model_y = model_y
        self.model_t = model_t
        self.n_folds = n_folds
        self.random_state = random_state

    def fit(
        self,
        Y: object,
        T: object,
        X: Any,
        individual_id: Any,
        time_id: Any,
    ) -> PanelDMLResult:
        """Fit the effect on a panel given as stacked rows.

        The inputs go through the input boundary of the other estimators
        (``as_validated_arrays``): ``Y`` and ``T`` are read by value as floats, ``X`` is
        converted to floats, rows are paired by position, and pandas inputs with different
        indexes are refused, the two identifiers included. Identifiers are compared as given
        and never cast (``group_codes``): the units 1.00 to 1.29 are thirty units. The rows
        may be in any order.

        Args:
            Y: Outcome, one value per row.
            T: Treatment, one value per row.
            X: Controls, one row per observation.
            individual_id: Unit identifier per row.
            time_id: Date identifier per row. Its sorted distinct values are the periods:
                two dates are consecutive when no other date of the panel lies between them.
                A period that no unit has is therefore not known to be missing, and
                ``"first_difference"`` differences across it.

        Returns:
            The estimate with its standard error, and the identity of every scored row.

        Warns:
            PanelNuisanceNotValidatedWarning: With ``nuisance="cre"`` or
                ``"first_difference"``, which are outside the supported scope.

        Raises:
            ValueError: If an input is refused by the boundary; if ``Y``, ``T`` or ``X``
                holds a NaN or an infinity; if a (unit, date) pair occurs twice; if no unit
                has two rows, or, under ``"first_difference"``, two consecutive periods; if
                the fixed effects absorb the treatment, or the learners leave it no residual
                variation; if fewer units than folds have rows to score; with period
                effects, if a held-out date has no training row, if a held-out unit's dates
                lie in parts of the training panel that share no unit, or if the two-way
                effects cannot be removed to rounding; or if the standard error is not
                finite and positive.
        """
        if self.nuisance != SUPPORTED_NUISANCE:
            warnings.warn(
                f"nuisance={self.nuisance!r} is not validated: in the PanelDML study "
                f"({STUDY}) it came close with a cross-validated lasso and did not pass. "
                f"The supported treatment is nuisance={SUPPORTED_NUISANCE!r} with a "
                "cross-validated linear learner.",
                PanelNuisanceNotValidatedWarning,
                stacklevel=2,
            )
        y, t, x = as_validated_arrays(
            Y,
            T,
            X,
            numeric_controls=True,
            also_labelled={"individual_id": individual_id, "time_id": time_id},
        )
        n = len(y)
        for name, values in (("Y", y), ("T", t), ("X", x)):
            if not np.isfinite(values).all():
                raise ValueError(
                    f"Panel Y, T and X must be finite: {name} holds a NaN or an infinity"
                )
        unit = group_codes(individual_id, n, "individual_id")
        date = group_codes(time_id, n, "time_id")
        # Sorting makes the fit independent of the input order: folds are drawn over sorted
        # unit codes, and a forest's bootstrap sees the rows in one order.
        order = np.lexsort((date, unit))
        y, t, x, unit, date = y[order], t[order], x[order], unit[order], date[order]
        repeated = (unit[1:] == unit[:-1]) & (date[1:] == date[:-1])
        if repeated.any():
            raise ValueError(
                f"{int(repeated.sum())} rows repeat an (individual_id, time_id) pair: a panel "
                "holds one row per unit and date"
            )
        cross_fit = cross_fit_panel(
            y,
            t,
            x,
            unit,
            date,
            nuisance=self.nuisance,
            fixed_effects=self.fixed_effects,
            model_y=resolve_learner("model_y", self.model_y, self.random_state),
            model_t=resolve_learner("model_t", self.model_t, self.random_state),
            n_folds=self.n_folds,
            random_state=self.random_state,
        )
        rows = cross_fit.rows
        yr, tr = (cross_fit.targets - cross_fit.fitted).T
        no_variation = "No residual treatment variation on scored rows"
        # A difference carries the rounding of the two levels it is taken from. Residuals
        # below that rounding are not variation, however small the differences themselves.
        rounding = float(np.sqrt(np.finfo(float).eps)) * cross_fit.level_norm
        residual_norm = float(np.linalg.norm(tr))
        if residual_norm <= rounding:
            raise ValueError(
                f"{no_variation} (norm of the treatment residuals {residual_norm:.3g} <= "
                f"bound {rounding:.3g}, the rounding of the treatment's level)"
            )
        theta, _ = theta_via_fwl(
            yr, tr, treatment=cross_fit.reference, no_variation_msg=no_variation
        )
        _, psi = _influence_function_se(yr, tr, theta)
        se, bandwidth = panel_standard_error(psi, unit[rows], date[rows], self.inference)
        critical = stats.norm.ppf(0.975)
        return PanelDMLResult(
            theta=theta,
            se=se,
            t_stat=theta / se,
            p_value=float(2 * stats.norm.sf(abs(theta / se))),
            ci_lower=float(theta - critical * se),
            ci_upper=float(theta + critical * se),
            n_samples=n,
            n_periods=len(rows),
            n_units=int(np.unique(unit[rows]).size),
            n_dates=int(np.unique(date[rows]).size),
            scored_row_indices=order[rows],
            fold_ids=cross_fit.fold_ids,
            outcome_r2_cv=_compute_r2(cross_fit.targets[:, 0], cross_fit.fitted[:, 0]),
            treatment_r2_cv=_compute_r2(cross_fit.targets[:, 1], cross_fit.fitted[:, 1]),
            Y_residual=yr,
            T_residual=tr,
            influence_scores=psi,
            hac_bandwidth=bandwidth,
            cv_strategy="whole_unit",
            nuisance=self.nuisance,
            inference=self.inference,
            dropped_initial_rows=n - len(rows) - cross_fit.singleton_rows,
            unseen_unit_rows=0,
            singleton_rows=cross_fit.singleton_rows,
        )


def demonstrate_temporal_plr_dml(seed: int = 42) -> None:
    """Demonstrate TemporalPLRDML on synthetic time series data.

    Generates a DGP with:
    - Autocorrelated treatment
    - Time-varying confounders
    - True treatment effect θ = 2.0
    """
    np.random.seed(seed)

    print("=" * 70)
    print("TemporalPLRDML: Time Series Double Machine Learning")
    print("=" * 70)
    print()

    # Generate synthetic time series
    n = 500
    time = np.arange(n)

    # Confounders with time trends
    X = np.column_stack(
        [
            np.random.randn(n),  # Random confounder
            np.sin(2 * np.pi * time / 100),  # Seasonal confounder
            np.cumsum(np.random.randn(n) * 0.1),  # Random walk
        ]
    )

    # Treatment with confounding and autocorrelation
    T = np.zeros(n)
    T[0] = np.random.randn()
    for t in range(1, n):
        T[t] = 0.3 * T[t - 1] + 0.5 * X[t, 0] + 0.3 * X[t, 1] + np.random.randn()

    # Outcome with true effect θ = 2.0
    true_theta = 2.0
    Y = true_theta * T + 1.5 * X[:, 0] ** 2 + 2.0 * X[:, 1] + 0.5 * X[:, 2] + np.random.randn(n)

    print(f"DGP: Y = {true_theta}·T + f(X) + ε")
    print(f"     T_t = 0.3·T_{'{t-1}'} + g(X) + η  (autocorrelated)")
    print(f"     n = {n} observations")
    print()

    # Fit TemporalPLRDML
    print("Fitting TemporalPLRDML with HAC standard errors...")
    model = TemporalPLRDML(
        n_lags=3,
        model_y="random_forest",
        model_t="random_forest",
        cv_strategy="time_series_split",
        n_splits=5,
        gap=0,
        hac_kernel="bartlett",
        random_state=seed,
    )

    result = model.fit(Y, T, X, time_index=time)

    print(result.summary())

    # Compare with true effect
    print("Comparison with True Effect:")
    print(f"  True θ:       {true_theta:.4f}")
    print(f"  Estimated θ:  {result.theta:.4f}")
    print(f"  Bias:         {result.theta - true_theta:.4f}")
    print(f"  Coverage:     {'✓' if result.ci_lower <= true_theta <= result.ci_upper else '✗'}")
    print("=" * 70)


if __name__ == "__main__":
    demonstrate_temporal_plr_dml()
