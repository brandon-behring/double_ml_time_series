"""Robinson (1988) Semiparametric Estimator.

This module implements Robinson's semiparametric partial linear model estimator,
which extends FWL by using flexible ML models for nuisance estimation.

Mathematical Foundation
-----------------------
The partially linear model:

    Y = θ·T + g(X) + ε

where:
- θ is the treatment effect of interest
- g(X) is an unknown function (not assumed linear)

Robinson's insight: We can estimate θ without assuming the form of g(X):

    1. Estimate m(X) = E[T|X] flexibly
    2. Estimate ℓ(X) = E[Y|X] flexibly
    3. Compute residuals: T̃ = T - m̂(X), Ỹ = Y - ℓ̂(X)
    4. Estimate: θ̂ = Σ(Ỹᵢ·T̃ᵢ) / Σ(T̃ᵢ²)

This is exactly FWL, but with ML models replacing linear projection!

Why Robinson → DML
------------------
Robinson's estimator has two problems:
1. In-sample overfitting of m̂(X) and ℓ̂(X) creates bias
2. Standard errors don't account for nuisance estimation error

Double ML solves both via:
1. Cross-fitting: Out-of-sample predictions eliminate overfitting bias
2. Neyman orthogonality: Moment condition is insensitive to nuisance error

This module provides Robinson as the bridge between FWL and DML.

References
----------
Robinson, P. M. (1988). Root-N-consistent semiparametric regression.
Econometrica, 56(4), 931-954.

Chernozhukov, V., et al. (2018). Double/debiased machine learning for treatment
and structural parameters. The Econometrics Journal, 21(1), C1-C68.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import cast

import numpy as np
from numpy.typing import ArrayLike, NDArray
from sklearn.base import BaseEstimator, clone
from temporalcv import finite_se

from ._learners import ModelType, get_nuisance_model
from ._results import ResultBase
from ._utils import (
    as_validated_arrays,
    predict_conditional_mean,
    refuse_non_numeric_controls,
    theta_via_fwl,
)
from ._utils import compute_r2 as _compute_r2


@dataclass(frozen=True, slots=True, eq=False)
class RobinsonResult(ResultBase):
    """Result container for Robinson estimation.

    Attributes
    ----------
    theta : float
        Treatment effect estimate.
    se : float
        Standard error (WARNING: naive SE, doesn't account for nuisance estimation).
    Y_residual : NDArray[np.float64]
        Outcome residuals after partialling out X.
    T_residual : NDArray[np.float64]
        Treatment residuals after partialling out X.
    outcome_r2 : float
        R² of outcome model E[Y|X].
    treatment_r2 : float
        R² of treatment model E[T|X].

    Examples
    --------
    >>> import numpy as np
    >>> from dml_ts.dml.robinson import robinson_estimator
    >>> np.random.seed(0)
    >>> n = 200
    >>> X = np.random.randn(n, 2)
    >>> T = 0.5 * X[:, 0] + np.random.randn(n)
    >>> Y = 1.5 * T + X[:, 1] + np.random.randn(n)
    >>> result = robinson_estimator(Y, T, X, model="ridge")
    >>> isinstance(result.theta, float)
    True
    >>> bool(result.se > 0)
    True
    """

    theta: float
    se: float
    Y_residual: NDArray[np.float64]
    T_residual: NDArray[np.float64]
    outcome_r2: float
    treatment_r2: float

    def _validate(self) -> None:
        """B3 numeric hard-fails at the result boundary."""
        if not np.isfinite(self.theta):
            raise ValueError(f"RobinsonResult.theta is not finite: {self.theta!r}")
        finite_se(self.se, name="RobinsonResult.se")

    def __repr__(self) -> str:
        return (
            f"RobinsonResult(θ={self.theta:.4f}, naive_SE={self.se:.4f}, "
            f"outcome_R²={self.outcome_r2:.3f}, treatment_R²={self.treatment_r2:.3f})"
        )


def robinson_estimator(
    Y: ArrayLike,
    T: ArrayLike,
    X: NDArray[np.float64],
    model: BaseEstimator | ModelType | None = None,
) -> RobinsonResult:
    """Robinson (1988) semiparametric estimator.

    Estimates the partially linear model Y = θ·T + g(X) + ε using flexible
    ML models for the nuisance functions m(X) = E[T|X] and ℓ(X) = E[Y|X].

    Parameters
    ----------
    Y : array, shape (n,)
        Outcome variable.
    T : array, shape (n,)
        Treatment variable (continuous or binary).
    X : array, DataFrame or sparse matrix, shape (n, p)
        Control variables / confounders. Handed to the nuisance model as given: a
        DataFrame keeps its column names and dtypes, a sparse matrix stays sparse, and
        rows are selected by position. With one of the package's own learners (a string
        value of ``model``, or the default) every column must hold numbers; a learner
        you supply receives the controls whatever they hold. The learners of the names
        "ridge_boosting", "ridge" and "lasso" read a sparse matrix as a dense array.
    model : sklearn estimator or str, optional
        A regressor with ``predict`` or a classifier with ``predict_proba`` for
        numeric outcome and treatment classes. Supported string values are
        "ridge_boosting", "ridge", "lasso", "linear", "random_forest" and
        "gradient_boosting" (``dml_ts.dml._learners`` says what each name stands for).
        A name fits both nuisances by its regressor, also for a treatment coded 0 and 1.
        The default is "random_forest".

    Returns
    -------
    RobinsonResult
        Contains theta, SE, residuals, and R² values.

    Raises
    ------
    ValueError
        If Y or T is not one-dimensional or the lengths disagree; if Y or T holds a
        datetime, a timedelta, a complex value, text or a masked entry; if X is a masked
        array with masked entries; if ``model`` is a string or the default and X holds a
        datetime, a timedelta, a complex value or text, or has more than two dimensions
        (a learner you supply receives such controls as given); if two of Y, T and X are
        pandas objects with different
        indexes (rows are paired by position; pass ``.to_numpy()`` when they are already
        in the same order); or if the treatment has no variation left after the controls.

    Notes
    -----
    WARNING: The standard error returned is NAIVE. It does not account for
    estimation error in the nuisance functions. For valid inference, use
    Double ML with cross-fitting (see `double_ml` module).

    This estimator uses IN-SAMPLE predictions for nuisance models, which
    can cause overfitting bias. Cross-fitting (as in DML) solves this.

    The algorithm:
    1. Fit outcome_model on (X, Y), predict Ŷ = ℓ̂(X)
    2. Fit treatment_model on (X, T), predict T̂ = m̂(X)
    3. Compute residuals: Ỹ = Y - Ŷ, T̃ = T - T̂
    4. Estimate: θ̂ = Σ(Ỹ·T̃) / Σ(T̃²)

    Examples
    --------
    >>> import numpy as np
    >>> from dml_ts.dml.robinson import robinson_estimator
    >>> np.random.seed(42)
    >>> n = 600
    >>> X = np.random.randn(n, 3)
    >>> T = np.sin(X[:, 0]) + np.random.randn(n)  # Nonlinear confounding
    >>> Y = 2.0 * T + np.exp(X[:, 1]) + np.random.randn(n)  # Nonlinear outcome
    >>> result = robinson_estimator(Y, T, X, model="random_forest")
    >>> bool(abs(result.theta - 2.0) < 0.3)  # Should recover ~2.0
    True
    """
    # Read the inputs by position (a pandas Series would be indexed by label) and validate.
    Y, T, X = as_validated_arrays(Y, T, X)

    # Get nuisance model
    if model is None:
        model = "random_forest"

    if isinstance(model, str):
        # One of the package's own learners: the controls must be numbers. This only
        # checks; the learner is handed X as it was given.
        refuse_non_numeric_controls("X", X)
        model_type = cast(ModelType, model)
        # random_state=42 preserves the historical hardcoded nuisance seed.
        outcome_model = get_nuisance_model(model_type, random_state=42)
        treatment_model = get_nuisance_model(model_type, random_state=42)
    else:
        outcome_model = clone(model)
        treatment_model = clone(model)

    # Step 1: Estimate E[Y|X]
    outcome_model.fit(X, Y)
    Y_hat = predict_conditional_mean(outcome_model, X)
    outcome_r2 = _compute_r2(Y, Y_hat)

    # Step 2: Estimate E[T|X]
    treatment_model.fit(X, T)
    T_hat = predict_conditional_mean(treatment_model, X)
    treatment_r2 = _compute_r2(T, T_hat)

    # Step 3: Compute residuals
    Y_tilde = Y - Y_hat
    T_tilde = T - T_hat

    # Step 4: Robinson formula
    theta, T_tilde_sq_sum = theta_via_fwl(
        Y_tilde,
        T_tilde,
        treatment=T,
        no_variation_msg=(
            "Treatment has no variation after controlling for X. "
            "The nuisance model may have overfit or T is deterministic given X."
        ),
    )

    # Naive SE (doesn't account for nuisance estimation)
    final_residuals = Y_tilde - theta * T_tilde
    sigma_sq = np.var(final_residuals, ddof=1)
    se = np.sqrt(sigma_sq / T_tilde_sq_sum)

    return RobinsonResult(
        theta=theta,
        se=se,
        Y_residual=Y_tilde,
        T_residual=T_tilde,
        outcome_r2=outcome_r2,
        treatment_r2=treatment_r2,
    )


def compare_fwl_vs_robinson(
    Y: NDArray[np.float64],
    T: NDArray[np.float64],
    X: NDArray[np.float64],
    true_theta: float | None = None,
) -> dict:
    """Compare FWL (linear) vs Robinson (ML) on the same data.

    This demonstrates when linear FWL works vs when Robinson is needed.

    Parameters
    ----------
    Y : array, shape (n,)
        Outcome variable.
    T : array, shape (n,)
        Treatment variable.
    X : array, shape (n, p)
        Control variables.
    true_theta : float, optional
        True treatment effect (if known, e.g., from simulation).

    Returns
    -------
    dict
        Comparison results including both estimates and biases.
    """
    from .fwl import fwl_estimate

    fwl_result = fwl_estimate(Y, T, X, add_intercept=True)
    robinson_result = robinson_estimator(Y, T, X, model="random_forest")

    result = {
        "fwl_theta": fwl_result.theta,
        "fwl_se": fwl_result.se,
        "robinson_theta": robinson_result.theta,
        "robinson_se": robinson_result.se,
        "fwl_result": fwl_result,
        "robinson_result": robinson_result,
    }

    if true_theta is not None:
        fwl_bias = fwl_result.theta - true_theta
        robinson_bias = robinson_result.theta - true_theta
        result["true_theta"] = true_theta
        result["fwl_bias"] = fwl_bias
        result["robinson_bias"] = robinson_bias
        result["fwl_better"] = abs(fwl_bias) < abs(robinson_bias)

    return result


def demonstrate_when_fwl_fails(seed: int = 42) -> None:
    """Demonstrate a case where FWL fails but Robinson succeeds.

    This creates data with nonlinear confounding, showing why ML
    nuisance models are necessary.
    """
    np.random.seed(seed)

    print("=" * 70)
    print("FWL vs Robinson: When Nonlinear Confounding Breaks FWL")
    print("=" * 70)
    print()
    print("Data Generating Process:")
    print("  Y = 2.0·T + sin(2·X₁) + X₂² + ε")
    print("  T = exp(X₁/2) - 1 + X₂ + η")
    print()
    print("Note: g(X) is NONLINEAR. FWL assumes linearity and will be biased.")
    print()

    # Generate data with nonlinear confounding
    n = 2000
    X = np.random.randn(n, 2)

    # Treatment depends nonlinearly on X
    T = np.exp(X[:, 0] / 2) - 1 + X[:, 1] + 0.5 * np.random.randn(n)

    # Outcome has nonlinear dependence on X
    Y = 2.0 * T + np.sin(2 * X[:, 0]) + X[:, 1] ** 2 + np.random.randn(n)

    true_theta = 2.0

    result = compare_fwl_vs_robinson(Y, T, X, true_theta=true_theta)

    print("Results:")
    print(f"  True θ:          {true_theta:.4f}")
    print()
    print(f"  FWL θ̂:           {result['fwl_theta']:.4f}")
    print(f"  FWL Bias:        {result['fwl_bias']:.4f}")
    print(f"  FWL R²(T~X):     {result['fwl_result'].r2_T:.3f}")
    print()
    print(f"  Robinson θ̂:      {result['robinson_theta']:.4f}")
    print(f"  Robinson Bias:   {result['robinson_bias']:.4f}")
    print(f"  Robinson R²(T~X): {result['robinson_result'].treatment_r2:.3f}")
    print()
    print("★ Key Insight:")
    print("  FWL assumes E[Y|X] and E[T|X] are linear in X.")
    print("  When confounding is nonlinear, FWL is biased.")
    print("  Robinson uses ML models that can capture nonlinearity.")
    print()
    print("  BUT: Robinson still has overfitting bias from in-sample prediction.")
    print("  Double ML solves this via cross-fitting (next module).")
    print("=" * 70)


if __name__ == "__main__":
    demonstrate_when_fwl_fails()
