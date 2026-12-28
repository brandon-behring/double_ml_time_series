"""Double machine learning in the interactive model (cross-fitted AIPW).

``double_ml`` estimates the slope of the partially linear model, in which the treatment
adds the same amount to every outcome. This module drops that restriction for a binary
treatment. The outcome mean may be any function of the treatment and the controls,

    Y = g(T, X) + U,   E[U | T, X] = 0,   e(X) = P(T = 1 | X),

and the target is an average over units: the average treatment effect E[g(1, X) - g(0, X)],
or the average effect on the treated E[g(1, X) - g(0, X) | T = 1].

The two estimands coincide with the partially linear slope when the effect is constant. When
it varies, the slope weights each unit by Var(T | X) = e(X)(1 - e(X)), so units whose
treatment is nearly certain count for little, while the average effect counts every unit once.

The score
---------
The average effect uses the augmented inverse-propensity-weighted (AIPW) score

    g(1, X) - g(0, X) + T (Y - g(1, X)) / e(X) - (1 - T)(Y - g(0, X)) / (1 - e(X)).

Its mean is the average effect when either g or e is right, and its derivative with respect to
each of them vanishes at the truth. The error left by estimated nuisances is a product of the
error in g and the error in e, so it is negligible at the root-n scale when both converge
faster than n to the power -1/4, or one compensates for the other. The division by e(X) and
1 - e(X) is the price: where the propensity is near 0 or 1, single rows dominate the estimate.

References
----------
Chernozhukov, V., Chetverikov, D., Demirer, M., Duflo, E., Hansen, C., Newey, W., & Robins, J.
(2018). Double/debiased machine learning for treatment and structural parameters. The
Econometrics Journal, 21(1), C1-C68. Section 5.

Robins, J. M., Rotnitzky, A., & Zhao, L. P. (1994). Estimation of regression coefficients when
some regressors are not always observed. Journal of the American Statistical Association,
89(427), 846-866.
"""

from __future__ import annotations

import warnings
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any, Literal, get_args

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import stats
from sklearn.base import BaseEstimator, clone
from sklearn.model_selection import StratifiedKFold
from temporalcv import ci_ordered, coverage_in_unit, finite_se

from ._learners import (
    LEAST_ROWS_FOR_A_TREE_TO_SPLIT,
    ModelType,
    fold_too_small_for_boosting,
    fold_too_small_for_lasso,
    get_nuisance_model,
    get_propensity_model,
)
from ._results import ResultBase
from ._utils import (
    as_validated_arrays,
    compute_r2,
    predict_conditional_mean,
    refuse_non_numeric_controls,
    take_rows,
)

InteractiveTarget = Literal["ate", "att"]
InteractiveModel = ModelType


@dataclass(frozen=True, slots=True, eq=False)
class InteractiveDMLResult(ResultBase):
    """Result of ``double_ml_interactive``.

    Attributes
    ----------
    theta : float
        Estimated average effect.
    se : float
        Standard error from independent-observation influence values.
    t_stat, p_value : float
        ``theta / se`` and the two-sided normal p-value.
    ci_lower, ci_upper : float
        Bounds of the confidence interval at the requested level.
    target : {"ate", "att"}
        Average effect over all units, or over the treated.
    propensity : NDArray[np.float64]
        Held-out P(T = 1 | X), after the scores outside the trimming bounds were set to them.
    outcome_treated, outcome_control : NDArray[np.float64]
        Held-out predictions of the outcome under T = 1 and under T = 0, for every row.
    influence_scores : NDArray[np.float64]
        Influence value of each row; their mean is zero.
    outcome_r2_cv : float
        Held-out R² of the prediction for the arm each row was in.
    treatment_r2_cv : float
        Held-out R² of the propensity.
    n_clipped : int
        Rows whose propensity was outside the trimming bounds.
    n_folds : int
        Number of cross-fitting folds.
    """

    theta: float
    se: float
    t_stat: float
    p_value: float
    ci_lower: float
    ci_upper: float
    target: InteractiveTarget
    propensity: NDArray[np.float64]
    outcome_treated: NDArray[np.float64]
    outcome_control: NDArray[np.float64]
    influence_scores: NDArray[np.float64]
    outcome_r2_cv: float
    treatment_r2_cv: float
    n_clipped: int
    n_folds: int

    def _validate(self) -> None:
        if not np.isfinite(self.theta):
            raise ValueError(f"InteractiveDMLResult.theta is not finite: {self.theta!r}")
        finite_se(self.se, name="InteractiveDMLResult.se")
        ci_ordered(self.ci_lower, self.ci_upper, name="InteractiveDMLResult.ci")
        coverage_in_unit(self.p_value, name="InteractiveDMLResult.p_value")

    def __repr__(self) -> str:
        return (
            f"InteractiveDMLResult({self.target}, θ={self.theta:.4f}, SE={self.se:.4f}, "
            f"CI=[{self.ci_lower:.4f}, {self.ci_upper:.4f}], p={self.p_value:.4f})"
        )

    def summary(self) -> str:
        """Return the estimate, its uncertainty and the overlap diagnostics."""
        name = {"ate": "Average effect", "att": "Average effect on the treated"}[self.target]
        low, high = self.propensity.min(), self.propensity.max()
        return (
            f"Interactive DML ({self.n_folds} folds)\n"
            f"{name}: {self.theta:.4f}  SE: {self.se:.4f}  "
            f"CI: [{self.ci_lower:.4f}, {self.ci_upper:.4f}]\n"
            f"Held-out R²: outcome {self.outcome_r2_cv:.3f}, treatment {self.treatment_r2_cv:.3f}\n"
            f"Propensity: {low:.3f} to {high:.3f}, {self.n_clipped} rows set to a bound"
        )


def interactive_estimate(
    Y: NDArray[np.float64],
    T: NDArray[np.float64],
    outcome_treated: NDArray[np.float64],
    outcome_control: NDArray[np.float64],
    propensity: NDArray[np.float64],
    target: InteractiveTarget = "ate",
) -> tuple[float, float, NDArray[np.float64]]:
    """Average effect, its standard error and the influence values for given nuisances.

    The nuisances may come from any source: cross-fitted learners, parametric regressions, or
    the true functions of a simulation.

    Examples
    --------
    >>> import numpy as np
    >>> T = np.array([1.0, 0.0, 1.0, 0.0])
    >>> Y = np.array([3.0, 1.0, 5.0, 1.0])
    >>> half = np.full(4, 0.5)
    >>> theta, se, psi = interactive_estimate(Y, T, np.full(4, 4.0), np.full(4, 1.0), half)
    >>> theta, bool(abs(psi.mean()) < 1e-12)
    (3.0, True)
    """
    if target == "ate":
        signal = (
            outcome_treated
            - outcome_control
            + T * (Y - outcome_treated) / propensity
            - (1 - T) * (Y - outcome_control) / (1 - propensity)
        )
        theta = float(np.mean(signal))
        psi = signal - theta
    else:
        # Controls are weighted by the odds of treatment, which makes their distribution of X
        # that of the treated.
        weight = T - (1 - T) * propensity / (1 - propensity)
        share_treated = np.mean(T)
        theta = float(np.mean(weight * (Y - outcome_control)) / share_treated)
        psi = (weight * (Y - outcome_control) - theta * T) / share_treated
    se = float(np.sqrt(np.var(psi, ddof=1) / len(psi)))
    return theta, se, psi


def cross_fit_interactive(
    Y: NDArray[np.float64],
    T: NDArray[np.float64],
    X: Any,
    splits: Iterable[tuple[NDArray[np.int64], NDArray[np.int64]]],
    outcome_model: BaseEstimator,
    propensity_model: BaseEstimator,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Held-out outcome predictions for both arms, and held-out propensities.

    The outcome learner is fitted separately on the treated and on the untreated training
    rows. Rows that no fold scores stay NaN.
    """
    treated_hat, control_hat, propensity = np.full((3, len(Y)), np.nan)
    for train, test in splits:
        X_test = take_rows(X, test)
        for arm, target in ((1, treated_hat), (0, control_hat)):
            rows = train[T[train] == arm]
            fitted = clone(outcome_model).fit(take_rows(X, rows), Y[rows])
            target[test] = predict_conditional_mean(fitted, X_test)
        fitted = clone(propensity_model).fit(take_rows(X, train), T[train])
        propensity[test] = predict_conditional_mean(fitted, X_test)
    return treated_hat, control_hat, propensity


def _check_the_training_folds(
    model: str,
    T: NDArray[np.float64],
    training_folds: list[NDArray[np.int64]],
    fits_the_classifier: bool,
    smaller_arm: int,
) -> None:
    """Refuse a named learner that a training fold is too small for, and warn where the
    boosted classifier could be fitted but no tree of it could split."""
    if model not in ("ridge_boosting", "lasso"):
        return
    n_folds = len(training_folds)
    instead = (
        " model='ridge' has no such need, nor have learners passed as outcome_model and "
        "propensity_model."
    )
    if model == "lasso":
        too_small, least = fold_too_small_for_lasso(T, training_folds), 5
        needs = (
            "model='lasso' chooses its penalties by five-fold cross-validation within the "
            "training rows, which takes five rows of each arm."
        )
    else:
        too_small = fold_too_small_for_boosting(T, training_folds, fits_the_classifier)
        least = 2
        needs = (
            "The learners of model='ridge_boosting' hold out a tenth of their training rows "
            "within each arm, which takes two rows of each arm, and for the classifier eleven "
            "rows in all."
        )
    if too_small is not None:
        # A training fold never holds all rows of an arm, whatever the number of folds. Where
        # a fold is short of rows in all, both arms had enough in it, so the smaller arm has
        # more rows than the least: the one condition covers both reasons.
        more_folds = " More folds leave more rows to train on." if smaller_arm > least else ""
        raise ValueError(f"With {n_folds} folds, {too_small}. {needs}{more_folds}{instead}")
    if model == "ridge_boosting" and fits_the_classifier:
        cannot_split = fold_too_small_for_boosting(
            T, training_folds, least_rows=LEAST_ROWS_FOR_A_TREE_TO_SPLIT
        )
        if cannot_split is not None:
            warnings.warn(
                f"With {n_folds} folds, {cannot_split}. The boosted classifier of "
                "model='ridge_boosting' holds out a tenth of its training rows and puts at "
                f"least 20 rows in a leaf: on fewer than {LEAST_ROWS_FOR_A_TREE_TO_SPLIT} "
                "training rows no tree splits, and the rows of such a fold all get one "
                "propensity. The estimate is then only as good as the outcome models. "
                "model='ridge' fits a logistic regression on any number of rows.",
                RuntimeWarning,
                stacklevel=3,
            )


def double_ml_interactive(
    Y: ArrayLike,
    T: ArrayLike,
    X: Any,
    n_folds: int = 5,
    model: InteractiveModel = "ridge_boosting",
    outcome_model: BaseEstimator | None = None,
    propensity_model: BaseEstimator | None = None,
    target: InteractiveTarget = "ate",
    trim: float = 0.01,
    alpha: float = 0.05,
    random_state: int = 42,
) -> InteractiveDMLResult:
    """Average effect of a binary treatment by cross-fitted AIPW.

    With no unobserved confounder and 0 < P(T = 1 | X) < 1, the target is the average causal
    effect over all units (``target="ate"``) or over the treated (``"att"``). The effect may
    differ from unit to unit; ``double_ml`` would then estimate a variance-weighted average.

    Parameters
    ----------
    Y : array, shape (n,)
        Outcome.
    T : array, shape (n,)
        Treatment, coded 0 and 1.
    X : array, DataFrame or sparse matrix, shape (n, p)
        Controls. Handed to the learners as given, as in ``double_ml``.
    n_folds : int
        Number of folds. They keep the share of treated rows (stratified folds).
    model : {"ridge_boosting", "ridge", "lasso", "linear", "random_forest", "gradient_boosting"}
        Learners for a nuisance that is not given explicitly: a regressor for the outcome and
        a classifier of the same kind for the propensity (``dml_ts.dml._learners`` says what
        each name stands for). The default pairs ridge regression followed by boosted trees
        with boosted classification trees. Both hold out a tenth of their training rows, so
        every fold must train on two rows of each arm, and the classifier on eleven rows.
        On fewer than 45 training rows no tree of the classifier splits: the rows of such a
        fold all get one propensity, and a ``RuntimeWarning`` says so. ``"lasso"`` chooses its
        penalties by five-fold cross-validation, so every fold must train on five rows of each
        arm.
    outcome_model : sklearn estimator, optional
        Learner of E[Y | T = t, X], fitted in each arm.
    propensity_model : sklearn estimator, optional
        Learner of P(T = 1 | X): a classifier with ``predict_proba``, or a regressor.
    target : {"ate", "att"}
        Average over all units, or over the treated.
    trim : float
        Propensities above ``1 - trim``, and for ``target="ate"`` also those below ``trim``, are
        set to that bound, with a ``RuntimeWarning`` that counts them. The estimate then depends
        on the bound. For the treated a low propensity is harmless: it gives an untreated row a
        weight near zero.
    alpha : float
        The interval has level ``1 - alpha``.
    random_state : int
        Seed of the folds.

    Returns
    -------
    InteractiveDMLResult

    Raises
    ------
    ValueError
        If T holds a value other than 0 and 1, or an arm has fewer rows than there are folds;
        if a fold trains on too few rows for the learners of ``"ridge_boosting"`` or of
        ``"lasso"``; for ``trim`` outside (0, 0.5), ``alpha`` outside (0, 1) or an unknown ``target`` or
        ``model``; and for the inputs that ``double_ml`` refuses.

    Notes
    -----
    The standard error treats observations as independent. It is not a serial-correlation or
    cluster-robust standard error.

    Examples
    --------
    The effect is 1 + X₀ and treatment is likelier where X₀ is large. The average effect is 1.

    >>> import numpy as np
    >>> from dml_ts.dml import double_ml_interactive
    >>> rng = np.random.default_rng(0)
    >>> X = rng.normal(size=(2000, 3))
    >>> T = rng.binomial(1, 1 / (1 + np.exp(-X[:, 0])))
    >>> Y = (1 + X[:, 0]) * T + X[:, 1] + rng.normal(size=2000)
    >>> result = double_ml_interactive(Y, T, X, model="ridge")
    >>> bool(result.ci_lower < 1.0 < result.ci_upper)
    True
    >>> treated = double_ml_interactive(Y, T, X, model="ridge", target="att")
    >>> bool(treated.theta > result.theta)  # the treated have larger X₀, hence larger effects
    True
    """
    Y, T, X = as_validated_arrays(Y, T, X)
    if target not in get_args(InteractiveTarget):
        raise ValueError(f"Unknown target {target!r}: choose 'ate' or 'att'.")
    if not 0 < trim < 0.5:
        raise ValueError(f"trim must be in (0, 0.5), got {trim!r}")
    if not 0 < alpha < 1:
        raise ValueError(f"alpha must be in (0, 1), got {alpha!r}")
    if not np.isin(T, (0.0, 1.0)).all():
        raise ValueError(
            "The interactive model is for a binary treatment coded 0 and 1; T holds other "
            "values. For any other treatment use double_ml."
        )
    smaller_arm = int(min(T.sum(), len(T) - T.sum()))
    if smaller_arm < n_folds:
        raise ValueError(
            f"The smaller treatment arm has {smaller_arm} rows, fewer than the {n_folds} folds: "
            "some fold would train without one of the arms."
        )
    folds = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=random_state)
    splits = list(folds.split(np.zeros(len(T)), T))
    if outcome_model is None or propensity_model is None:
        refuse_non_numeric_controls("X", X)
        # The learners keep the seed that double_ml gives them; random_state moves the folds.
        try:
            named_outcome = get_nuisance_model(model, random_state=42)
        except ValueError as unknown:
            raise ValueError(
                f"{unknown}; or pass learners of your own as outcome_model and propensity_model"
            ) from None
        named_propensity = get_propensity_model(model, random_state=42)
        _check_the_training_folds(
            model, T, [train for train, _ in splits], propensity_model is None, smaller_arm
        )
        outcome_model = named_outcome if outcome_model is None else outcome_model
        propensity_model = named_propensity if propensity_model is None else propensity_model

    treated_hat, control_hat, propensity = cross_fit_interactive(
        Y, T, X, splits, outcome_model, propensity_model
    )
    low, high = (trim if target == "ate" else 0.0), 1 - trim
    n_clipped = int(np.sum((propensity < low) | (propensity > high)))
    if n_clipped:
        warnings.warn(
            f"{n_clipped} of {len(T)} propensity scores lie outside [{low:g}, {high:g}] and "
            "were set to the bound: overlap is weak there, and the estimate depends on the bound.",
            RuntimeWarning,
            stacklevel=2,
        )
    treatment_r2_cv = compute_r2(T, propensity)
    propensity = np.clip(propensity, low, high)
    theta, se, psi = interactive_estimate(Y, T, treated_hat, control_hat, propensity, target)
    t_stat = theta / se
    half_width = stats.norm.ppf(1 - alpha / 2) * se
    return InteractiveDMLResult(
        theta=theta,
        se=se,
        t_stat=t_stat,
        p_value=float(2 * stats.norm.sf(abs(t_stat))),
        ci_lower=theta - half_width,
        ci_upper=theta + half_width,
        target=target,
        propensity=propensity,
        outcome_treated=treated_hat,
        outcome_control=control_hat,
        influence_scores=psi,
        outcome_r2_cv=compute_r2(Y, np.where(T == 1, treated_hat, control_hat)),
        treatment_r2_cv=treatment_r2_cv,
        n_clipped=n_clipped,
        n_folds=n_folds,
    )
