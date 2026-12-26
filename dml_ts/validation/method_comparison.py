"""Double machine learning beside other methods, fitted to the same rows.

Five functions fit every method that applies to a dataset and return one table:

- :func:`compare_cross_section`: independent rows.
- :func:`compare_time_series`: one ordered series, effect within the period.
- :func:`compare_impulse_responses`: one ordered series, effect after several periods.
- :func:`compare_panel`: units observed over time, with fixed effects.
- :func:`compare_dynamic_treatments`: units treated in several periods, one effect per period.

:func:`repeat_comparison` runs one of them on many datasets with a known effect. Every method is given the same controls. The classical ones come from
``dml_ts.validation.classical_estimators``, the others are the estimators of ``dml_ts.dml``.

What a table can show
---------------------
On one dataset, agreement between methods is not evidence that they are right. All of them
assume that the controls hold every confounder, and an omitted one moves them together. What
disagreement shows is that the functional form matters: with the same controls, OLS on linear
terms and a flexible learner differ when the linear terms do not describe the confounding. How
often a method is right needs many datasets with a known effect
(``dml_ts.validation.comparison_designs`` and ``docs/audits/2026-12-23_method_comparison``).

The stack
---------
Which learner predicts best is not known beforehand. The rows named "stack" combine the
held-out predictions of all learners with non-negative weights that sum to one and minimize the
squared error, one set of weights for each nuisance. This is the short-stacking of Ahrens, Hansen,
Schaffer and Wiemann (2025), and it needs no further fits.

References
----------
Ahrens, A., Hansen, C. B., Schaffer, M. E., & Wiemann, T. (2025). Model averaging and double
machine learning. Journal of Applied Econometrics, 40(3), 249-269.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from functools import partial
from typing import Any, Literal

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike, NDArray
from scipy.optimize import nnls
from scipy.stats import norm
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LassoCV, LogisticRegression, RidgeCV
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from temporalcv import PurgedKFold, newey_west_se

from dml_ts.dml import (
    DynamicGEstimationDML,
    PanelDML,
    TemporalPLRDML,
    double_ml,
    double_ml_interactive,
)
from dml_ts.dml._panel import fixed_effects_transform, group_codes, panel_standard_error
from dml_ts.dml._utils import (
    as_validated_arrays,
    cross_fit_predictions,
    get_nuisance_model,
    predict_conditional_mean,
    theta_via_fwl,
)
from dml_ts.dml.double_ml import _influence_function_se
from dml_ts.dml.interactive import InteractiveTarget, interactive_estimate
from dml_ts.validation import classical_estimators as classical
from dml_ts.validation.classical_estimators import Estimate

Array = NDArray[np.float64]
_RIDGE_PENALTIES = np.logspace(-3, 4, 29)
# More columns than this share of the rows, and a regression is left out as too large.
_LARGEST_COLUMN_SHARE = 0.6


# --------------------------------------------------------------------------- learners


class RidgeThenBoosting(RegressorMixin, BaseEstimator):
    """Cross-validated ridge regression, then boosted trees on what it leaves.

    Trees predict a constant beyond the range of the training rows and approximate a line by
    steps. The ridge fit carries the linear part, extrapolation included, and the trees the
    rest. With a persistent control this matters: the series wanders into values that the
    training rows do not have.

    Args:
        random_state: Seed of the boosting.
    """

    def __init__(self, random_state: int | None = None):
        self.random_state = random_state

    def fit(self, X: Any, y: ArrayLike) -> RidgeThenBoosting:
        """Fit the ridge regression, then the trees on its residuals."""
        y = np.asarray(y, dtype=float)
        self.linear_ = make_pipeline(StandardScaler(), RidgeCV(_RIDGE_PENALTIES)).fit(X, y)
        trees = HistGradientBoostingRegressor(
            max_depth=3, early_stopping=True, random_state=self.random_state
        )
        self.trees_ = trees.fit(X, y - self.linear_.predict(X))
        return self

    def predict(self, X: Any) -> Array:
        """Sum of the two predictions."""
        return np.asarray(self.linear_.predict(X) + self.trees_.predict(X), dtype=float)


@dataclass(frozen=True)
class Learner:
    """A regressor, and the classifier that takes its place for a 0/1 treatment.

    Without a classifier the regressor also fits a 0/1 treatment.
    """

    regressor: BaseEstimator
    classifier: BaseEstimator | None = None

    def for_treatment(self, binary: bool) -> BaseEstimator:
        """The learner of the treatment nuisance."""
        return self.classifier if binary and self.classifier is not None else self.regressor


def default_learners(random_state: int = 0) -> dict[str, Learner]:
    """The learners of the comparisons.

    - ``lasso``: penalty chosen by five-fold cross-validation, on standardized controls; for a 0/1
      treatment a logistic lasso, its penalty chosen by the likelihood of the held-out rows.
    - ``forest``: the default learner of ``double_ml`` and ``TemporalPLRDML``, 100 trees of depth
      at most 5.
    - ``boosting``: trees of depth at most 3. A tenth of the training rows, drawn at random, decides
      how many trees are used, up to 100: the fit stops after ten trees without gain. That can be
      too soon for an interaction of controls that say nothing one by one
      (``examples/example_compare_interactions.py``).
    - ``ridge + boosting``: :class:`RidgeThenBoosting`; for a 0/1 treatment the boosted classifier.
    """
    boosting = {"max_depth": 3, "early_stopping": True, "random_state": random_state}
    classifier = HistGradientBoostingClassifier(**boosting)
    # LogisticRegressionCV would choose the penalty by the share of rows classified correctly,
    # which says little about probabilities and nothing when few rows are treated. The solver
    # penalizes the intercept too; the scaling divides that penalty by 100.
    logistic = LogisticRegression(
        penalty="l1",
        solver="liblinear",
        intercept_scaling=100.0,
        max_iter=1000,
        random_state=random_state,  # the solver visits the coefficients in random order
    )
    penalties = {"C": np.logspace(-4, 2, 13)}
    return {
        "lasso": Learner(
            make_pipeline(StandardScaler(), LassoCV(cv=5)),
            make_pipeline(
                StandardScaler(),
                GridSearchCV(logistic, penalties, scoring="neg_log_loss", cv=5),
            ),
        ),
        "forest": Learner(get_nuisance_model("random_forest", random_state)),
        "boosting": Learner(HistGradientBoostingRegressor(**boosting), classifier),
        "ridge + boosting": Learner(RidgeThenBoosting(random_state), classifier),
    }


def stacking_weights(target: Array, predictions: Array) -> Array:
    """Non-negative weights with sum one that minimize the squared error of the combination.

    Args:
        target: The values predicted, shape (n,).
        predictions: One column per learner, shape (n, k). Held-out predictions.

    Examples:
        >>> import numpy as np
        >>> y = np.array([0.0, 1.0, 2.0, 3.0])
        >>> weights = stacking_weights(y, np.column_stack([y + 1.0, y - 1.0, np.full(4, 9.0)]))
        >>> [round(float(w), 6) for w in weights]
        [0.5, 0.5, 0.0]
    """
    errors = predictions - target[:, None]
    scale = np.linalg.norm(errors) or 1.0
    # Non-negative least squares with one added row for the sum: the solution is proportional
    # to the constrained minimizer (their optimality conditions agree after rescaling).
    k = predictions.shape[1]
    weights, _ = nnls(np.vstack([errors / scale, np.ones(k)]), np.append(np.zeros(len(target)), 1))
    return np.asarray(weights / weights.sum())


# --------------------------------------------------------------------------- the table


@dataclass(frozen=True)
class TrueNuisances:
    """Conditional means of a simulated design, for the rows of one dataset.

    The rows that use them show how far each score gets when nothing has to be learned. They are
    not a bound for the other rows: the augmented score divides by these propensities as they are,
    and with weak overlap an estimate that trims its propensities can have the smaller error.
    """

    outcome: Array
    treatment: Array
    outcome_treated: Array | None = None
    outcome_control: Array | None = None


@dataclass(frozen=True)
class MethodComparison:
    """One row per method.

    Attributes:
        table: Columns ``horizon`` or ``period`` where effects differ by one, ``method``,
            ``family``, ``estimand``, ``estimate``, ``se``, ``ci_lower``, ``ci_upper``, ``rows``
            (used by the final estimate), ``seconds`` and ``note``. With a known effect also
            ``error`` and ``covers``. A method that raised an error keeps its row: its numbers
            are NaN, ``covers`` is False, and ``note`` holds the message. A method without a
            valid standard error has a NaN there, and no ``covers``.
        left_out: Methods that do not apply to the dataset, with the reason, and learners that a
            stack had to do without.
        level: Level of the intervals.
    """

    table: pd.DataFrame
    left_out: dict[str, str]
    level: float

    def __str__(self) -> str:
        shown = self.table.loc[:, :"method"].copy()
        shown["estimate"] = self.table["estimate"].map("{:.3f}".format)
        shown["se"] = self.table["se"].map(lambda v: "" if np.isnan(v) else f"{v:.3f}")
        shown[f"{self.level:.0%} interval"] = [
            "" if np.isnan(low) else f"[{low:.3f}, {high:.3f}]"
            for low, high in zip(self.table["ci_lower"], self.table["ci_upper"])
        ]
        if "error" in self.table:
            shown["error"] = self.table["error"].map("{:+.3f}".format)
            shown["covers"] = self.table["covers"].map(
                lambda v: "" if pd.isna(v) else "yes" if v else "no"
            )
        lines = [shown.to_string(index=False)]
        failed = self.table[self.table["note"] != ""]
        lines += [f"Failed: {row.method}: {row.note}" for row in failed.itertuples()]
        lines += [f"Left out: {method}: {reason}" for method, reason in self.left_out.items()]
        return "\n".join(lines)


def repeat_comparison(
    compare_once: Callable[[np.random.Generator], MethodComparison],
    replications: int,
    seed: int = 0,
) -> pd.DataFrame:
    """Bias, spread and coverage of every method over independent datasets with a known effect.

    One table shows how far a method was from the effect once. Repeated datasets show how far it
    is on average, and how often its interval is right.

    Args:
        compare_once: Draws a dataset from the generator that it is given and returns the
            comparison for it, made with ``truth``.
        replications: Number of datasets.
        seed: Every dataset has its own random stream, spawned from this seed.

    Returns:
        One row per method, and per ``horizon`` or ``period`` where there are several. ``bias``,
        ``sd`` and ``rmse`` are the mean, the standard deviation and the root mean square of the
        errors, and ``coverage`` is the share of intervals that contain the effect. ``failed``
        counts the datasets on which the method raised an error. They have no error to average,
        and they count as not covered.

    Examples:
        >>> from dml_ts.validation.comparison_designs import CROSS_SECTION
        >>> def compare_once(rng):
        ...     d = CROSS_SECTION["varying effect"](500, rng)
        ...     return compare_cross_section(d.Y, d.T, d.X, truth=d.truth, learners={})
        >>> summary = repeat_comparison(compare_once, replications=40)
        >>> bool(summary.loc["OLS, linear terms", "coverage"] < 0.6)
        True
        >>> bool(summary.loc["AIPW, linear and logit", "coverage"] > 0.8)
        True
    """
    streams = np.random.SeedSequence(seed).spawn(replications)
    tables = [compare_once(np.random.default_rng(stream)).table for stream in streams]
    draws = pd.concat(tables, ignore_index=True)
    if "error" not in draws:
        raise ValueError("compare_once must hand the known effect to the comparison, as truth")
    keys = [key for key in ("horizon", "period", "method") if key in draws]
    draws["failed"] = draws["note"] != ""
    draws["square"] = draws["error"] ** 2
    groups = draws.groupby(keys, sort=False)
    return pd.DataFrame(
        {
            "bias": groups["error"].mean(),
            "sd": groups["error"].std(),
            "rmse": np.sqrt(groups["square"].mean()),
            "coverage": groups["covers"].mean(),
            "failed": groups["failed"].sum(),
        }
    )


@dataclass
class _Rows:
    """Collects the fits of one comparison."""

    alpha: float
    records: list[dict[str, Any]] = field(default_factory=list)
    left_out: dict[str, str] = field(default_factory=dict)

    def add(
        self,
        method: str,
        family: str,
        estimand: str,
        rows: int,
        fit: Callable[[], Estimate],
        truth: float | None = None,
        **labels: Any,
    ) -> None:
        """Run one method. An error of the method becomes the note of its row."""
        start = time.perf_counter()
        note = ""
        try:
            estimate = fit()
        except (ValueError, np.linalg.LinAlgError) as error:
            estimate, note = Estimate(np.nan, np.nan), str(error) or type(error).__name__
        half_width = norm.ppf(1 - self.alpha / 2) * estimate.se
        record = {
            **labels,
            "method": method,
            "family": family,
            "estimand": estimand,
            "estimate": estimate.value,
            "se": estimate.se,
            "ci_lower": estimate.value - half_width,
            "ci_upper": estimate.value + half_width,
            "rows": rows,
            "seconds": time.perf_counter() - start,
            "note": note,
        }
        if truth is not None:
            record["error"] = estimate.value - truth
            record["covers"] = (
                pd.NA
                if np.isnan(estimate.se) and not note
                else bool(abs(estimate.value - truth) <= half_width)
            )
        self.records.append(record)

    def add_learners(
        self,
        label: str,
        estimand: str,
        rows: int,
        learners: Mapping[str, Learner],
        fit: Callable[[Learner], tuple[Estimate, tuple[Array, ...]]],
        stack: Callable[[list[tuple[Array, ...]]], Estimate],
        truth: float | None,
    ) -> None:
        """One row per learner, and one for the stack of their held-out predictions."""
        held_out: list[tuple[Array, ...]] = []

        def keep_predictions(learner: Learner) -> Estimate:
            estimate, predictions = fit(learner)
            held_out.append(predictions)
            return estimate

        for name, learner in learners.items():
            fitted = len(held_out)
            one = partial(keep_predictions, learner)
            self.add(f"{label}, {name}", "DML", estimand, rows, one, truth)
            if len(held_out) == fitted and len(learners) > 1:
                self.left_out[f"{label}, {name}, in the stack"] = "its fit failed"
        if len(learners) > 1:
            self.add(f"{label}, stack", "DML", estimand, rows, lambda: stack(held_out), truth)

    def finish(self) -> MethodComparison:
        table = pd.DataFrame(self.records)
        if "covers" in table:
            table["covers"] = table["covers"].astype("boolean")
        return MethodComparison(table, self.left_out, 1 - self.alpha)


def _regression_controls(X: Array, spare: int, kept: _Rows) -> dict[str, Array]:
    """The controls of the OLS rows, by name; an expansion that is too large is left out."""
    n, p = X.shape
    expansions: list[tuple[str, int, Callable[[Array], Array]]] = [
        ("OLS, linear terms", p, lambda x: x),
        ("OLS, spline terms", 6 * p, classical.spline_terms),
        ("OLS, squares and products", p * (p + 3) // 2, classical.product_terms),
    ]
    chosen = {}
    for name, columns, expand in expansions:
        if columns + spare > _LARGEST_COLUMN_SHARE * n:
            kept.left_out[name] = f"{columns:,} columns for {n:,} rows"
        else:
            chosen[name] = expand(X)
    return chosen


def _slope(Y_residual: Array, T_residual: Array, T: Array, hac: bool = False) -> Estimate:
    """The partialling-out estimate from residuals, with an i.i.d. or a Newey-West error."""
    theta, _ = theta_via_fwl(
        Y_residual,
        T_residual,
        treatment=T,
        no_variation_msg="The nuisance predictions leave the treatment no variation",
    )
    se, scores = _influence_function_se(Y_residual, T_residual, theta)
    if hac:
        se = newey_west_se(scores, bandwidth="auto").se
    return Estimate(theta, float(se))


def _stacked(target: Array, predictions: Sequence[Array]) -> Array:
    """The learners' held-out predictions, combined with the weights that fit the target best."""
    columns = np.column_stack(predictions)
    return np.asarray(columns @ stacking_weights(target, columns))


def _plug_in(
    Y: Array,
    T: Array,
    X: Array,
    model: BaseEstimator,
    binary: bool,
    counted: NDArray[np.bool_],
) -> Estimate:
    """Change of a fitted outcome surface when only the treatment moves, averaged over rows.

    The treatment goes from 0 to 1 if it is binary, and by one standard deviation around its
    observed value if not. There is no valid standard error: the fit is regularized, and its
    bias does not vanish faster than the sampling error.
    """
    fitted = clone(model).fit(np.column_stack([T, X]), Y)

    def at(dose: Array) -> Array:
        return predict_conditional_mean(fitted, np.column_stack([dose, X]))

    if binary:
        change = at(np.ones(len(T))) - at(np.zeros(len(T)))
    else:
        step = T.std()
        change = (at(T + step / 2) - at(T - step / 2)) / step
    return Estimate(float(np.mean(change[counted])), np.nan)


# --------------------------------------------------------------------------- cross-section


def compare_cross_section(
    Y: ArrayLike,
    T: ArrayLike,
    X: ArrayLike,
    *,
    truth: float | None = None,
    nuisances: TrueNuisances | None = None,
    learners: Mapping[str, Learner] | None = None,
    target: InteractiveTarget = "ate",
    n_folds: int = 5,
    trim: float = 0.01,
    alpha: float = 0.05,
    random_state: int = 0,
) -> MethodComparison:
    """Fit the methods for independent rows.

    The rows of the table:

    - No controls: difference in means, or the slope of Y on T.
    - OLS with linear terms, with spline terms (any additive shape), and with squares and
      pairwise products. HC1 standard errors.
    - Lasso with single selection (invalid, and common) and with double selection.
    - Matching on four neighbours with bias adjustment, inverse-propensity weighting, and AIPW with
      linear and logistic regressions. These need a 0/1 treatment.
    - Boosting, plug-in: fit the outcome on treatment and controls, then move the treatment. It has
      no standard error.
    - Boosting, no cross-fitting: the partialling-out score with predictions for the rows that
      trained them.
    - DML-PLR (``double_ml``) with every learner and with their stack.
    - DML-AIPW (``double_ml_interactive``), likewise, for a 0/1 treatment.

    Column ``estimand`` says what a method estimates when the effect varies across units:
    ``slope`` is an average weighted by the variance of the treatment given the controls,
    ``average effect`` counts every unit once, and ``effect on the treated`` every treated unit.

    Args:
        Y: Outcome.
        T: Treatment. Coded 0 and 1 it is treated as binary.
        X: Controls, numeric, one row per observation.
        truth: The effect, if it is known. Adds the columns ``error`` and ``covers``.
        nuisances: The true conditional means of a simulation. Adds rows that use them.
        learners: By name, instead of :func:`default_learners`. An empty mapping leaves out every
            method that uses a learner.
        n_folds: Folds of the cross-fitting.
        target: Matching, weighting, AIPW and the plug-in average the effect over all units
            (``"ate"``) or over the treated (``"att"``). The slopes do not change.
        trim: Propensities are kept within ``[trim, 1 - trim]`` by every method that estimates
            one; for the treated only the upper bound applies. The row with the true nuisances
            divides by the true propensities as they are.
        alpha: The intervals have level ``1 - alpha``.
        random_state: Seed of the folds and of the default learners.

    Examples:
        The confounder acts through its square, which linear terms do not see.

        >>> import numpy as np
        >>> rng = np.random.default_rng(0)
        >>> X = rng.normal(size=(500, 2))
        >>> T = rng.binomial(1, 1 / (1 + np.exp(1 - X[:, 0] ** 2)))
        >>> Y = 1.0 * T + 2 * X[:, 0] ** 2 + rng.normal(size=500)
        >>> result = compare_cross_section(Y, T, X, truth=1.0, learners={})
        >>> table = result.table.set_index("method")
        >>> bool(table.loc["OLS, linear terms", "covers"])
        False
        >>> bool(table.loc["OLS, squares and products", "covers"])
        True
    """
    Y, T, X = as_validated_arrays(Y, T, X, numeric_controls=True)
    learners = default_learners(random_state) if learners is None else dict(learners)
    n, binary = len(Y), set(np.unique(T)) == {0.0, 1.0}
    if target == "att" and not binary:
        raise ValueError("The effect on the treated needs a 0/1 treatment")
    average = "average effect" if target == "ate" else "effect on the treated"
    counted = np.ones(n, dtype=bool) if target == "ate" else T == 1
    fits = _Rows(alpha)

    def add(method: str, family: str, estimand: str, fit: Callable[[], Estimate]) -> None:
        fits.add(method, family, estimand, n, fit, truth)

    add("No controls", "unadjusted", "slope", lambda: classical.ols_effect(Y, T, X[:, :0]))
    for name, controls in _regression_controls(X, 2, fits).items():
        add(name, "classical", "slope", partial(classical.ols_effect, Y, T, controls))
    add("Lasso, single selection", "lasso", "slope", partial(classical.single_selection, Y, T, X))
    add("Lasso, double selection", "lasso", "slope", partial(classical.double_selection, Y, T, X))
    for name, fit in {
        "Matching, 4 neighbours": partial(
            classical.nearest_neighbour_matching, Y, T, X, target=target
        ),
        "Inverse propensity weighting": partial(
            classical.propensity_weighting, Y, T, X, trim=trim, target=target
        ),
        "AIPW, linear and logit": partial(
            classical.parametric_aipw, Y, T, X, trim=trim, target=target
        ),
    }.items():
        if binary:
            add(name, "classical", average, fit)
        else:
            fits.left_out[name] = "needs a 0/1 treatment"

    if "boosting" in learners:
        models = learners["boosting"].regressor, learners["boosting"].for_treatment(binary)

        def in_sample() -> Estimate:
            everything = [(np.arange(n), np.arange(n))]
            Y_hat, T_hat = cross_fit_predictions(X, Y, T, everything, *models)
            return _slope(Y - Y_hat, T - T_hat, T)

        plug_in = partial(_plug_in, Y, T, X, models[0], binary, counted)
        add("Boosting, plug-in", "plug-in", average, plug_in)
        add("Boosting, no cross-fitting", "plug-in", "slope", in_sample)

    def partialling_out(learner: Learner) -> tuple[Estimate, tuple[Array, ...]]:
        result = double_ml(
            Y,
            T,
            X,
            n_folds=n_folds,
            outcome_model=learner.regressor,
            treatment_model=learner.for_treatment(binary),
            random_state=random_state,
        )
        predictions = Y - result.Y_residual, T - result.T_residual
        return Estimate(result.theta, result.se), predictions

    def stacked_slope(held_out: list[tuple[Array, ...]]) -> Estimate:
        outcome, treatment = zip(*held_out)
        return _slope(Y - _stacked(Y, outcome), T - _stacked(T, treatment), T)

    fits.add_learners("DML-PLR", "slope", n, learners, partialling_out, stacked_slope, truth)

    def augmented(learner: Learner) -> tuple[Estimate, tuple[Array, ...]]:
        result = double_ml_interactive(
            Y,
            T,
            X,
            n_folds=n_folds,
            outcome_model=learner.regressor,
            propensity_model=learner.for_treatment(True),
            target=target,
            trim=trim,
            random_state=random_state,
        )
        predictions = result.outcome_treated, result.outcome_control, result.propensity
        return Estimate(result.theta, result.se), predictions

    def stacked_average(held_out: list[tuple[Array, ...]]) -> Estimate:
        treated, control, propensity = (np.column_stack(columns) for columns in zip(*held_out))
        rows = T == 1
        theta, se, _ = interactive_estimate(
            Y,
            T,
            # An arm's regression can only be judged on the rows of that arm.
            treated @ stacking_weights(Y[rows], treated[rows]),
            control @ stacking_weights(Y[~rows], control[~rows]),
            np.clip(
                propensity @ stacking_weights(T, propensity),
                trim if target == "ate" else 0.0,
                1 - trim,
            ),
            target,
        )
        return Estimate(theta, se)

    if binary:
        fits.add_learners("DML-AIPW", average, n, learners, augmented, stacked_average, truth)
    elif learners:
        fits.left_out["DML-AIPW"] = "needs a 0/1 treatment"

    if nuisances is not None:
        residuals = Y - nuisances.outcome, T - nuisances.treatment
        add("True nuisances, PLR", "true nuisances", "slope", partial(_slope, *residuals, T))
        treated_mean, control_mean = nuisances.outcome_treated, nuisances.outcome_control
        if binary and treated_mean is not None and control_mean is not None:
            theta, se, _ = interactive_estimate(
                Y, T, treated_mean, control_mean, nuisances.treatment, target
            )
            known = Estimate(theta, se)
            add("True nuisances, AIPW", "true nuisances", average, lambda: known)
    return fits.finish()


# --------------------------------------------------------------------------- one series


def _history(Y: Array, T: Array, X: Array, n_lags: int) -> tuple[Array, Array, Array, Array]:
    """Outcome, treatment, current controls, and the full history, for the rows with all lags."""
    if n_lags < 1:
        raise ValueError(f"n_lags must be at least 1, got {n_lags!r}")
    past = classical.lagged(np.column_stack([X, T, Y]), n_lags)
    current = X[n_lags:]
    return Y[n_lags:], T[n_lags:], current, np.column_stack([current, past])


def compare_time_series(
    Y: ArrayLike,
    T: ArrayLike,
    X: ArrayLike,
    *,
    n_lags: int = 1,
    truth: float | None = None,
    nuisances: TrueNuisances | None = None,
    learners: Mapping[str, Learner] | None = None,
    n_folds: int = 5,
    alpha: float = 0.05,
    random_state: int = 0,
) -> MethodComparison:
    """Fit the methods for the effect of T on Y within the period, in one ordered series.

    The history of a row is the current controls with ``n_lags`` lags of the controls, the
    treatment and the outcome. The rows of the table:

    - No controls, and OLS on the current controls (a static regression).
    - OLS on the history: an autoregressive distributed-lag regression. The impact response of a
      vector autoregression of (X, T, Y) with the same lags is the same number, so it has no row
      of its own.
    - OLS on spline terms, and on squares and products, of the history.
    - Lasso with double selection from the history.
    - Boosting, plug-in: no standard error.
    - DML, shuffled folds: ``double_ml`` on the history, with its standard error for independent
      rows. This is what applying the cross-sectional estimator to a series gives.
    - DML, forward folds: ``TemporalPLRDML`` on the history. Its first block of rows is never
      scored, so it uses fewer rows.
    - DML, two-sided folds: contiguous blocks, trained on both sides at a distance of ``n_lags``
      rows. On this history, which holds the lags already, ``TemporalPLRDML`` gives the same
      estimate with its own ``n_lags=0``, ``cv_strategy="two_sided"`` and this ``n_lags`` as gap.

    All standard errors but those of the shuffled rows are Newey-West with the automatic
    bandwidth, the integer part of ``n ** (1/3)``.

    Args:
        Y: Outcome, in time order.
        T: Treatment.
        X: Controls. They must be determined before the treatment of the same period, or not
            respond to it.
        n_lags: Lags in the history.
        truth: The effect, if it is known. Adds the columns ``error`` and ``covers``.
        nuisances: The true conditional means given the history, for the rows after the first
            ``n_lags``. Adds a row that uses them.
        learners: By name, instead of :func:`default_learners`.
        n_folds: Folds of the cross-fitting.
        alpha: The intervals have level ``1 - alpha``.
        random_state: Seed of the shuffled folds and of the default learners.

    Examples:
        The treatment reacts to the last outcome, so the current controls are not enough.

        >>> import numpy as np
        >>> rng = np.random.default_rng(0)
        >>> x, (u, v) = rng.normal(size=(600, 1)), rng.normal(size=(2, 600))
        >>> T, Y = np.zeros(600), np.zeros(600)
        >>> for t in range(1, 600):
        ...     T[t] = 0.8 * Y[t - 1] + x[t, 0] + v[t]
        ...     Y[t] = 0.5 * T[t] + 0.5 * Y[t - 1] + x[t, 0] + u[t]
        >>> table = compare_time_series(Y, T, x, truth=0.5, learners={}).table.set_index("method")
        >>> bool(table.loc["OLS, current controls", "covers"])
        False
        >>> bool(table.loc["OLS, history", "covers"])
        True
    """
    Y, T, X = as_validated_arrays(Y, T, X, numeric_controls=True)
    learners = default_learners(random_state) if learners is None else dict(learners)
    binary = set(np.unique(T)) == {0.0, 1.0}
    Y, T, current, history = _history(Y, T, X, n_lags)
    n = len(Y)
    fits = _Rows(alpha)
    ols = partial(classical.ols_effect, Y, T, hac=True)

    def add(method: str, family: str, fit: Callable[[], Estimate]) -> None:
        fits.add(method, family, "slope", n, fit, truth)

    add("No controls", "unadjusted", partial(ols, current[:, :0]))
    add("OLS, current controls", "classical", partial(ols, current))
    for name, controls in _regression_controls(history, 2, fits).items():
        name = "OLS, history" if name == "OLS, linear terms" else f"{name} of the history"
        add(name, "classical", partial(ols, controls))
    selected = partial(classical.double_selection, Y, T, history, hac=True)
    add("Lasso, double selection", "lasso", selected)
    if "boosting" in learners:
        everyone = np.ones(n, dtype=bool)
        model = learners["boosting"].regressor
        plug_in = partial(_plug_in, Y, T, history, model, binary, everyone)
        add("Boosting, plug-in", "plug-in", plug_in)

    def shuffled(learner: Learner) -> tuple[Estimate, tuple[Array, ...]]:
        result = double_ml(
            Y,
            T,
            history,
            n_folds=n_folds,
            outcome_model=learner.regressor,
            treatment_model=learner.for_treatment(binary),
            random_state=random_state,
        )
        predictions = Y - result.Y_residual, T - result.T_residual
        return Estimate(result.theta, result.se), predictions

    def forward(learner: Learner) -> tuple[Estimate, tuple[Array, ...]]:
        result = TemporalPLRDML(
            n_lags=0,
            model_y=learner.regressor,
            model_t=learner.for_treatment(binary),
            n_splits=n_folds,
            random_state=random_state,
        ).fit(Y, T, history)
        scored = slice(n - result.n_periods, None)
        predictions = Y[scored] - result.Y_residual, T[scored] - result.T_residual
        return Estimate(result.theta, result.se), predictions

    def two_sided(learner: Learner) -> tuple[Estimate, tuple[Array, ...]]:
        gap = int(n_lags)  # the splitter negates it, and an unsigned integer would wrap around
        folds = PurgedKFold(n_splits=n_folds, purge_gap=gap, embargo_pct=0.0).split(history)
        models = learner.regressor, learner.for_treatment(binary)
        Y_hat, T_hat = cross_fit_predictions(history, Y, T, folds, *models)
        return _slope(Y - Y_hat, T - T_hat, T, hac=True), (Y_hat, T_hat)

    def stacked(held_out: list[tuple[Array, ...]], hac: bool) -> Estimate:
        outcome, treatment = zip(*held_out)
        y, t = Y[-len(outcome[0]) :], T[-len(outcome[0]) :]
        return _slope(y - _stacked(y, outcome), t - _stacked(t, treatment), t, hac)

    scored = n_folds * (n // (n_folds + 1))
    for label, rows, fit, hac in (
        ("DML, shuffled folds", n, shuffled, False),
        ("DML, forward folds", scored, forward, True),
        ("DML, two-sided folds", n, two_sided, True),
    ):
        stack = partial(stacked, hac=hac)
        fits.add_learners(label, "slope", rows, learners, fit, stack, truth)

    if nuisances is not None:
        residuals = Y - nuisances.outcome, T - nuisances.treatment
        add("True nuisances", "true nuisances", partial(_slope, *residuals, T, hac=True))
    return fits.finish()


# --------------------------------------------------------------------------- impulse responses


def compare_impulse_responses(
    Y: ArrayLike,
    T: ArrayLike,
    X: ArrayLike,
    horizons: Sequence[int],
    *,
    n_lags: int = 1,
    truth: Sequence[float] | None = None,
    learners: Mapping[str, Learner] | None = None,
    n_folds: int = 5,
    alpha: float = 0.05,
    random_state: int = 0,
) -> MethodComparison:
    """Fit the methods for the effect of T on Y several periods later, in one ordered series.

    The effect at horizon ``h`` is the change of ``Y[t + h]`` per unit of ``T[t]``, given the
    history at ``t``. It includes what the treatment does to later treatments. The rows, for
    every horizon:

    - Local projection: OLS of ``Y[t + h]`` on ``T[t]`` and the history (Jordà 2005).
    - Vector autoregression of (X, T, Y) with ``n_lags`` lags, iterated ``h`` times.
    - DML local projection: ``TemporalPLRDML`` with the outcome ``Y[t + h]`` and the history, and a
      gap of ``h`` rows between training and scoring, so that no training outcome falls in the
      scored block. With every learner of ``learners``.

    The Newey-West bandwidth is at least ``h``, as a precaution: outcomes that overlap make the
    errors of a projection correlated up to ``h`` periods apart. Its scores need not be. Montiel Olea
    and Plagborg-Møller (2021) prove this for linear vector autoregressions, if the history contains
    the lags of all variables and if past and future shocks do not help to predict a shock. The
    standard error of the autoregression assumes homoskedastic shocks.

    Args:
        Y: Outcome, in time order.
        T: Treatment.
        X: Controls, ordered before the treatment.
        horizons: Numbers of periods, zero or more.
        n_lags: Lags in the history and in the autoregression.
        truth: The effect at each of the horizons, if known.
        learners: By name, instead of :func:`default_learners`.
        n_folds: Forward folds.
        alpha: The intervals have level ``1 - alpha``.
        random_state: Seed of the default learners.
    """
    Y, T, X = as_validated_arrays(Y, T, X, numeric_controls=True)
    learners = default_learners(random_state) if learners is None else dict(learners)
    horizons = [int(h) for h in horizons]
    if not horizons or min(horizons) < 0:
        raise ValueError("horizons must be a non-empty sequence of non-negative integers")
    if truth is not None and len(truth) != len(horizons):
        raise ValueError(f"truth has {len(truth)} values for {len(horizons)} horizons")
    binary = set(np.unique(T)) == {0.0, 1.0}
    outcome, treatment, _, history = _history(Y, T, X, n_lags)
    fits = _Rows(alpha)
    responses: list[Estimate] = []

    def from_autoregression(k: int) -> Estimate:
        if not responses:
            responses.extend(classical.var_impulse_response(Y, T, X, horizons, n_lags=n_lags))
        return responses[k]

    def bandwidth(rows: int, h: int) -> int:
        return max(h, int(np.floor(np.cbrt(rows) + 1e-9)))

    def learned(learner: Learner, later: Array, now: Array, x: Array, h: int) -> Estimate:
        result = TemporalPLRDML(
            n_lags=0,
            model_y=learner.regressor,
            model_t=learner.for_treatment(binary),
            n_splits=n_folds,
            gap=h,
            hac_bandwidth=bandwidth(n_folds * (len(now) // (n_folds + 1)), h),
            random_state=random_state,
        ).fit(later, now, x)
        return Estimate(result.theta, result.se)

    for k, h in enumerate(horizons):
        rows = len(outcome) - h
        data = outcome[h:], treatment[:rows], history[:rows]

        def add(
            method: str, family: str, rows: int, fit: Callable[[], Estimate], k: int = k
        ) -> None:
            effect = None if truth is None else float(truth[k])
            fits.add(method, family, "slope", rows, fit, effect, horizon=horizons[k])

        project = partial(classical.ols_effect, *data, hac=True, bandwidth=bandwidth(rows, h))
        add("Local projection", "classical", rows, project)
        iterate = partial(from_autoregression, k)
        add("Vector autoregression", "classical", len(outcome), iterate)
        scored = n_folds * (rows // (n_folds + 1))
        for name, learner in learners.items():
            fit = partial(learned, learner, *data, h)
            add(f"DML local projection, {name}", "DML", scored, fit)
    return fits.finish()


# --------------------------------------------------------------------------- panel


def default_panel_learners() -> dict[str, BaseEstimator]:
    """Cross-validated ridge and lasso, the learners that ``PanelDML`` supports."""
    return {
        "ridge": make_pipeline(StandardScaler(), RidgeCV(_RIDGE_PENALTIES)),
        "lasso": make_pipeline(StandardScaler(), LassoCV(cv=5)),
    }


def compare_panel(
    Y: ArrayLike,
    T: ArrayLike,
    X: ArrayLike,
    unit: ArrayLike,
    date: ArrayLike,
    *,
    fixed_effects: Literal["individual", "twoway"] = "individual",
    truth: float | None = None,
    learners: Mapping[str, BaseEstimator] | None = None,
    n_folds: int = 5,
    alpha: float = 0.05,
    random_state: int = 0,
) -> MethodComparison:
    """Fit the methods for units observed over time, with effects of units (and periods).

    The rows of the table, all with standard errors clustered by unit:

    - Pooled OLS on the linear terms, without unit effects.
    - First differences between consecutive periods, linear terms; with ``"twoway"`` also with
      period effects.
    - Fixed effects with linear terms, the within estimator. In a balanced panel, pooled OLS with
      the unit means of all regressors added (Mundlak's regression) gives the same number.
    - Fixed effects with cubic terms: OLS on all products of the controls up to degree three.
    - ``PanelDML`` with ``nuisance="basis_within"``: the same cubic terms, with penalized fits
      and folds of whole units.

    Args:
        Y: Outcome, one value per row.
        T: Treatment.
        X: Controls.
        unit: Identifier of the unit of each row.
        date: Identifier of the period of each row. Its sorted values are the periods.
        fixed_effects: Effects of units, or of units and periods.
        truth: The effect, if it is known. Adds the columns ``error`` and ``covers``.
        learners: Linear regressors by name, instead of :func:`default_panel_learners`.
        n_folds: Folds of whole units.
        alpha: The intervals have level ``1 - alpha``.
        random_state: Seed of the folds.
    """
    Y, T, X = as_validated_arrays(Y, T, X, numeric_controls=True)
    learners = default_panel_learners() if learners is None else dict(learners)
    if fixed_effects not in ("individual", "twoway"):
        raise ValueError(f"fixed_effects must be 'individual' or 'twoway', got {fixed_effects!r}")
    n = len(Y)
    units, dates = group_codes(unit, n, "unit"), group_codes(date, n, "date")
    order = np.lexsort((dates, units))
    y, t, x, u, d = Y[order], T[order], X[order], units[order], dates[order]
    absorbed = "Unit effects" if fixed_effects == "individual" else "Unit and period effects"
    fits = _Rows(alpha)

    def clustered(data: Array, clusters: NDArray[np.int64], treatment: Array) -> Estimate:
        """Slope of the first column on the second, given the rest, clustered by unit."""
        _, residuals, _ = classical._least_squares(data[:, 2:], data[:, :2])
        slope = _slope(residuals[:, 0], residuals[:, 1], treatment).value
        _, scores = _influence_function_se(residuals[:, 0], residuals[:, 1], slope)
        se, _ = panel_standard_error(scores, clusters, clusters, "unit_cluster")
        return Estimate(slope, se)

    def within(controls: Array) -> Estimate:
        data = fixed_effects_transform(np.column_stack([y, t, controls]), u, d, fixed_effects)
        return clustered(data, u, t)

    def penalized(learner: BaseEstimator) -> Estimate:
        result = PanelDML(
            nuisance="basis_within",
            fixed_effects=fixed_effects,
            model_y=learner,
            model_t=learner,
            n_folds=n_folds,
            random_state=random_state,
        ).fit(y, t, x, u, d)
        return Estimate(result.theta, result.se)

    def add(method: str, family: str, fit: Callable[[], Estimate], rows: int = n) -> None:
        fits.add(method, family, "slope", rows, fit, truth)

    levels = np.column_stack([y, t, x])
    add(
        "Pooled OLS, linear terms",
        "classical",
        partial(clustered, np.column_stack([levels, np.ones(n)]), u, t),
    )
    later = np.flatnonzero((u[1:] == u[:-1]) & (d[1:] == d[:-1] + 1)) + 1
    if fixed_effects == "individual":
        intercepts = np.ones((len(later), 1))
    else:
        intercepts = np.eye(int(d.max()) + 1)[d[later]]
    changes = np.column_stack([levels[later] - levels[later - 1], intercepts])
    differenced = partial(clustered, changes, u[later], t[later])
    add("First differences, linear terms", "classical", differenced, len(later))
    add(f"{absorbed}, linear terms", "classical", partial(within, x))
    cubic = PolynomialFeatures(3, include_bias=False).fit_transform(classical._standardized(x))
    name = f"{absorbed}, cubic terms"
    if cubic.shape[1] > _LARGEST_COLUMN_SHARE * (n - int(u.max()) - 1):
        fits.left_out[name] = f"{cubic.shape[1]:,} columns for {n:,} rows"
    else:
        add(name, "classical", partial(within, cubic))
    for label, learner in learners.items():
        add(f"PanelDML, {label}", "DML", partial(penalized, learner))
    return fits.finish()


# --------------------------------------------------------------------------- dynamic treatments


def compare_dynamic_treatments(
    Y: ArrayLike,
    T: ArrayLike,
    X: ArrayLike,
    groups: ArrayLike,
    *,
    truth: Sequence[float] | None = None,
    learners: Mapping[str, Learner] | None = None,
    n_folds: int = 5,
    alpha: float = 0.05,
    random_state: int = 0,
) -> MethodComparison:
    """Fit the methods for the effect of each period's treatment on the final outcome.

    Units are treated in every period, and a treatment changes the state on which the next one
    is decided. The effect of an early treatment includes what it does through later states, and
    not what it does through later treatments: those are held fixed. The rows, for every period:

    - All treatments, no controls: OLS of the final outcome on the treatments.
    - All treatments, first state: also controls for the state before the first treatment. The
      later states confound the later treatments.
    - All treatments, every state: also controls for the later states. They carry part of the
      effect of the earlier treatments, which this regression removes.
    - Linear g-estimation: a regression for every period, from the last to the first, each on
      what was known then.
    - Dynamic DML: ``DynamicGEstimationDML``, the same recursion with every learner of
      ``learners`` and folds of whole units.

    Args:
        Y: Outcome, one row per unit and period, the periods of a unit together and in time
            order. The last one of each unit is used.
        T: Treatment, in the same layout.
        X: State before the treatment of the period, in the same layout.
        groups: Identifier of the unit of each row. All units have the same number of periods.
        truth: The effect of each period's treatment, first period first, if known.
        learners: By name, instead of :func:`default_learners`. Their regressors are used.
        n_folds: Folds of units.
        alpha: The intervals have level ``1 - alpha``.
        random_state: Seed of the folds and of the default learners.
    """
    Y, T, X = as_validated_arrays(Y, T, X, numeric_controls=True)
    learners = default_learners(random_state) if learners is None else dict(learners)
    units = np.asarray(groups)
    layout = DynamicGEstimationDML()._reshape_panel(Y, T, X, units)
    final, treatments, states = layout[0][:, -1], layout[1], layout[2]
    n, m = treatments.shape
    if truth is not None and len(truth) != m:
        raise ValueError(f"truth has {len(truth)} values for {m} periods")
    fits = _Rows(alpha)

    def one_regression(controls: Array) -> list[Estimate]:
        return [
            classical.ols_effect(
                final,
                treatments[:, period],
                np.column_stack([np.delete(treatments, period, axis=1), controls]),
            )
            for period in range(m)
        ]

    def learned(learner: Learner) -> list[Estimate]:
        result = DynamicGEstimationDML(
            model_y=learner.regressor,
            model_t=learner.regressor,
            n_folds=n_folds,
            random_state=random_state,
        ).fit(Y, T, X, groups=units)
        return [Estimate(float(v), float(s)) for v, s in zip(result.theta_t, result.se_t)]

    def add(method: str, family: str, fit: Callable[[], list[Estimate]]) -> None:
        effects: list[Estimate] = []

        def effect_of(period: int) -> Estimate:
            if not effects:
                effects.extend(fit())
            return effects[period]

        for period in range(m):
            known = None if truth is None else float(truth[period])
            one = partial(effect_of, period)
            fits.add(method, family, "effect of the period", n, one, known, period=period + 1)

    every_state = states.reshape(n, -1)
    add("All treatments, no controls", "unadjusted", partial(one_regression, every_state[:, :0]))
    add("All treatments, first state", "classical", partial(one_regression, states[:, 0]))
    add("All treatments, every state", "classical", partial(one_regression, every_state))
    linear = partial(classical.linear_g_estimation, final, treatments, states)
    add("Linear g-estimation", "classical", linear)
    for name, learner in learners.items():
        add(f"Dynamic DML, {name}", "DML", partial(learned, learner))
    return fits.finish()
