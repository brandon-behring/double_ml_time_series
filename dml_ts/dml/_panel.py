"""Panel helpers of ``PanelDML``: identifiers, fixed-effect transforms, folds and inference.

Private module. It holds

- ``group_codes``: identifiers compared as given;
- the fixed-effect transforms (``group_means``, ``absorb_twoway``, ``within_transform_fold``);
- one cross-fitting step per nuisance treatment (``basis_within_fold``, ``cre_fold``,
  ``first_difference_fold``) and ``cross_fit_panel``, which runs one of them over whole-unit
  folds;
- ``panel_standard_error``: unit clusters, two-way clusters and the date HAC.

The three nuisance treatments are the candidates of
``docs/plans/active/2026-11-27_paneldml_design_gate.md``. Each is a way for the learners to
see the controls of a partially linear panel model with unit effects,
``Y = theta * T + g(X) + alpha_i + U`` and ``T = m(X) + gamma_i + V``:

- ``basis_within`` builds a dictionary ``B(X)`` on levels and applies the fixed-effect
  transform to ``Y``, ``T`` and the dictionary. A fit that is linear in the dictionary
  commutes with the transform, so nothing is approximated when ``g`` and ``m`` lie in its
  span.
- ``cre`` (correlated random effects) lets any learner see ``(X_it, mean_i X)`` on levels and
  takes within-unit residuals, which is the treatment-mean correction of Clarke and Polselli
  (2026, Section 5.1.1).
- ``first_difference`` learns the differenced outcome and treatment on ``(X_it, X_i,t-1)``
  (their Section 5.1.2 b).

Demeaning the controls before a learner sees them, which ``PanelDML`` did before, is none of
these: it is biased when ``g`` or ``m`` is not linear.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Literal

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike, NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.base import BaseEstimator, clone, is_classifier
from sklearn.linear_model._base import LinearModel
from sklearn.model_selection import KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import (
    MaxAbsScaler,
    MinMaxScaler,
    PolynomialFeatures,
    RobustScaler,
    StandardScaler,
)
from temporalcv import finite_se, newey_west_se

from ._utils import _LEVEL_NORM_RATIO, no_variation_tolerance, predict_conditional_mean

PanelInference = Literal["unit_cluster", "two_way_cluster", "date_hac"]
FixedEffects = Literal["individual", "time", "twoway"]
PanelNuisance = Literal["basis_within", "cre", "first_difference"]

_INFERENCE = ("unit_cluster", "two_way_cluster", "date_hac")
FIXED_EFFECTS = ("individual", "time", "twoway")
NUISANCE_TREATMENTS = ("basis_within", "cre", "first_difference")
# The treatment that is supported after the study of 2026-11-28 (the owner's decision of
# 2026-11-29); the other two stay selectable and every fit with them warns.
SUPPORTED_NUISANCE = "basis_within"
# The package's learners that are refused by name under the other two treatments. In the
# study the forest and the boosting failed every gating cell there, the forest with intervals
# that covered in no panel of 1,000 in most cells. "ridge_boosting" fits boosted trees too and
# was not in the study.
STUDIED_AND_REFUSED = ("random_forest", "gradient_boosting")
REFUSED_BY_NAME_UNLESS_SUPPORTED = (*STUDIED_AND_REFUSED, "ridge_boosting")
STUDY = "docs/audits/2026-11-28_paneldml_study"


class PanelNuisanceNotValidatedWarning(UserWarning):
    """A fit with a nuisance treatment outside the supported scope (``"cre"``, ``"first_difference"``)."""


# Degree of the polynomial dictionary of ``basis_within`` (frozen protocol, section 3).
BASIS_DEGREE = 3

_Rows = NDArray[np.int64]
_SCALERS = (StandardScaler, MinMaxScaler, MaxAbsScaler, RobustScaler)
_NO_TRAINING_DATE = (
    "A held-out date has no training observations to estimate its fixed effect: {count} of the "
    "held-out dates occur only in units of one fold. Which units share a fold depends on "
    "random_state and n_folds."
)
_TargetsAndFitted = tuple[NDArray[np.float64], NDArray[np.float64]]


def group_codes(labels: ArrayLike, n: int, name: str) -> NDArray[np.int64]:
    """Encode identifiers as integer codes, comparing them as given.

    The identifiers are not converted first: the unit ``1`` and the unit ``"1"`` are two
    units, and the units 1.00, 1.01, ..., 1.29 are thirty. Identifiers that Python treats as
    equal (``1``, ``1.0`` and ``True``) are one unit. Codes follow the identifiers' sorted
    order, numbers before strings when both occur: dates given as dates or numbers are coded
    in time order, dates given as text in text order, and a pandas categorical in the order
    of its categories.

    Args:
        labels: One identifier per observation: a list, tuple or range, a numpy array, a
            pandas Series, Index or Categorical, or an object that numpy converts to an
            array. A string, bytes, a set or a mapping is refused, and so is a masked array.
        n: Number of observations.
        name: Argument name used in error messages.

    Returns:
        Integer codes in ``0 .. k - 1`` for the ``k`` distinct identifiers.

    Raises:
        ValueError: If there is not one identifier per observation, if one is missing, or if
            the identifiers cannot be compared and sorted.

    Examples:
        >>> group_codes([1, "1", 2], 3, "unit").tolist()
        [0, 2, 1]
        >>> len(set(group_codes([1 + k / 100 for k in range(30)], 30, "unit")))
        30
    """
    if isinstance(labels, np.ma.MaskedArray):
        # np.asarray would drop the mask. A string, bytes, a set or a mapping becomes a
        # 0-d array there, and the shape check below refuses it.
        raise ValueError(f"{name} must contain one identifier per observation")
    values: np.ndarray | pd.Categorical
    if isinstance(getattr(labels, "dtype", None), pd.CategoricalDtype):
        # A categorical keeps its own order of categories, as pandas sorts it.
        values = pd.Categorical(labels)
    elif isinstance(labels, (pd.Series, pd.Index)):
        values = labels.to_numpy()
    elif isinstance(labels, (list, tuple, range)):
        # np.asarray would turn [1, "1"] into two equal strings.
        values = pd.Series(list(labels), dtype=object).to_numpy()
    else:
        values = np.asarray(labels)
    if values.shape != (n,):
        raise ValueError(f"{name} must contain one identifier per observation")
    try:
        codes, _ = pd.factorize(values, sort=True)
    except TypeError as exc:
        raise ValueError(f"{name} identifiers cannot be compared and sorted: {exc}") from None
    if (codes < 0).any():
        raise ValueError(f"Missing {name} in panel data")
    return np.asarray(codes, dtype=np.int64)


def _cluster_variance(scores: NDArray[np.float64], groups: NDArray[np.int64]) -> float:
    """CR1 with a group-count correction on observation-weighted score sums.

    ``groups`` holds integer codes, one column per clustering dimension; rows with the same
    codes form one cluster.
    """
    _, codes = np.unique(groups, return_inverse=True, axis=0)
    sums = np.bincount(codes.reshape(-1), weights=scores)
    g = len(sums)
    if g < 2:
        raise ValueError("Cluster inference requires at least 2 retained clusters per dimension")
    return float((g / (g - 1)) * np.dot(sums, sums) / len(scores) ** 2)


def panel_standard_error(
    scores: ArrayLike, unit: ArrayLike, date: ArrayLike, inference: PanelInference
) -> tuple[float, int]:
    """Standard error of the mean of a scalar score, and the HAC bandwidth.

    ``scores`` are the influence-function values ``psi_i`` of an estimate ``theta``, so that
    ``theta - theta_0`` is approximately ``mean(psi)``; at the estimate they sum to zero. The
    variance of that mean is estimated as follows. The cluster methods use the scores as
    given, and the date HAC centres the date sums, as Newey-West does; for scores that do not
    sum to zero the two differ.

    - ``unit_cluster``: ``g / (g - 1) * sum_c (sum_{i in c} psi_i)**2 / n**2`` over the ``g``
      units (CR1 with the group-count factor only).
    - ``two_way_cluster``: the unit and the date variances minus the variance clustered by
      (unit, date) cell (Cameron, Gelbach and Miller), each with its own group-count factor.
      A variance that is not positive is refused.
    - ``date_hac``: the scores are summed by date, scaled by ``d / n`` for ``d`` dates, and the
      Newey-West standard error of their mean is taken in the dates' sorted order (Bartlett
      kernel, automatic bandwidth). The bandwidth is returned; it is 0 for the cluster methods.

    Args:
        scores: The influence-function values, one per observation.
        unit: Unit identifier per observation, compared as given (see ``group_codes``).
        date: Date identifier per observation, compared as given and sorted for ``date_hac``.
        inference: ``"unit_cluster"``, ``"two_way_cluster"`` or ``"date_hac"``.

    Returns:
        ``(se, bandwidth)``.

    Raises:
        ValueError: For an unknown method, scores that are not a finite real vector, identifiers
            that ``group_codes`` refuses, fewer than two clusters or dates, or a variance that
            is not finite and positive. Only an exact zero or a negative value is refused: a
            variance that is zero in exact arithmetic can come out as a tiny positive number
            after rounding (about 1e-17 for scores of order one), and it is returned.

    Examples:
        >>> se, bandwidth = panel_standard_error(
        ...     [1.0, 0.0, 0.5, 0.5], ["a", "a", "b", "b"], [1, 2, 1, 2], "unit_cluster"
        ... )
        >>> round(se, 6), bandwidth
        (0.5, 0)
    """
    if inference not in _INFERENCE:
        raise ValueError(f"Unknown panel inference method {inference!r}")
    raw = np.asarray(scores)
    if isinstance(scores, np.ma.MaskedArray) or raw.dtype.kind not in "iuf":
        raise ValueError("scores must be a finite vector of real numbers")
    psi = raw.astype(np.float64)
    if psi.ndim != 1 or not np.all(np.isfinite(psi)):
        raise ValueError("scores must be a finite vector of real numbers")
    n = len(psi)
    if inference == "date_hac":
        date_codes = group_codes(date, n, "date")
        sums = np.bincount(date_codes, weights=psi)
        if len(sums) < 2:
            raise ValueError("Date HAC requires at least 2 retained dates")
        date_scores = sums * (len(sums) / n)
        result = newey_west_se(date_scores, bandwidth="auto")
        finite_se(result.se, name="date_hac standard error")
        return float(result.se), int(result.bandwidth)
    u = group_codes(unit, n, "unit")
    variance = _cluster_variance(psi, u[:, None])
    if inference == "two_way_cluster":
        d = group_codes(date, n, "date")
        variance += _cluster_variance(psi, d[:, None]) - _cluster_variance(
            psi, np.column_stack((u, d))
        )
    finite_se(variance, name=f"{inference} variance")
    return float(np.sqrt(variance)), 0


# --------------------------------------------------------------------- fixed-effect transforms


def group_means(data: NDArray[np.float64], codes: NDArray[np.int64]) -> NDArray[np.float64]:
    """Column means of ``data`` by integer group code, one row per code.

    A code without rows gets a row of zeros.

    Examples:
        >>> group_means(np.array([[1.0], [3.0], [10.0]]), np.array([0, 0, 2])).ravel().tolist()
        [2.0, 0.0, 10.0]
    """
    counts = np.bincount(codes)
    sums = np.zeros((len(counts), data.shape[1]))
    np.add.at(sums, codes, data)
    return sums / np.maximum(counts, 1)[:, None]


def absorb_twoway(
    data: NDArray[np.float64], unit: NDArray[np.int64], date: NDArray[np.int64]
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Residuals of ``data`` on unit and date dummies, and the date effects removed.

    The unit means are removed first. The date effects then solve the normal equations of
    the date dummies with their unit means removed, a system with one row per date, which is
    solved by least squares. The result is the projection, for a balanced panel and for an
    unbalanced one; removing each mean once is the projection only when the panel is
    balanced. The cost is that of a dense matrix with one row and one column per date.

    The accuracy is that of float64 beside the column's largest magnitude: a column whose
    units differ by many orders of magnitude is transformed less exactly in its small units
    (for magnitudes of 1 and 1e16 in one column, the error in the small units is of order 1).

    Returns:
        ``(residual, date_effects)``. ``date_effects`` has one row per date code. Within a
        connected set of units and dates it is the date effect up to one constant, which the
        unit effects carry.

    Raises:
        ValueError: If the solution leaves unit or date means that are not rounding residue.
    """
    n_units, n_dates = int(unit.max()) + 1, int(date.max()) + 1
    within = data - group_means(data, unit)[unit]
    rows = coo_matrix((np.ones(len(unit)), (unit, date)), shape=(n_units, n_dates)).tocsr()
    per_unit = np.maximum(np.asarray(rows.sum(axis=1)).ravel(), 1.0)
    shared = (rows.T @ rows.multiply(1.0 / per_unit[:, None])).toarray()
    normal = np.diag(np.asarray(rows.sum(axis=0)).ravel()) - shared
    sums = np.zeros((n_dates, data.shape[1]))
    np.add.at(sums, date, within)
    date_effects = np.linalg.lstsq(normal, sums, rcond=None)[0]
    fitted = date_effects[date]
    residual = within - (fitted - group_means(fitted, unit)[unit])
    # A solve that failed would leave means behind. Each column is judged in its own units.
    scale = np.maximum(np.max(np.abs(data), axis=0), np.finfo(float).tiny)
    left = np.maximum(
        np.max(np.abs(group_means(residual, unit)), axis=0),
        np.max(np.abs(group_means(residual, date)), axis=0),
    )
    if not np.all(left <= 1e-8 * scale):
        raise ValueError(
            "Two-way fixed effects could not be removed to rounding on this panel: the "
            f"largest remaining unit or date mean is {float(np.max(left / scale)):.2g} of its "
            "column's largest magnitude"
        )
    return residual, date_effects


def fixed_effects_transform(
    data: NDArray[np.float64],
    unit: NDArray[np.int64],
    date: NDArray[np.int64],
    fixed_effects: FixedEffects,
) -> NDArray[np.float64]:
    """``data`` with the fixed effects removed, computed on all the rows given."""
    if fixed_effects == "individual":
        return data - group_means(data, unit)[unit]
    if fixed_effects == "time":
        return data - group_means(data, date)[date]
    if fixed_effects == "twoway":
        return absorb_twoway(data, unit, date)[0]
    raise ValueError(f"Unknown fixed effects {fixed_effects!r}")


def within_transform_fold(
    data: NDArray[np.float64],
    unit: NDArray[np.int64],
    date: NDArray[np.int64],
    train: NDArray[np.int64],
    test: NDArray[np.int64],
    fixed_effects: FixedEffects,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Remove the fixed effects from training rows and from held-out units.

    The held-out rows are whole units. A unit effect is removed with the unit's own means,
    over its own rows. A date effect cannot be estimated from one held-out unit, so it is
    estimated on the training units and subtracted from the held-out rows.

    Returns:
        ``(training, held_out)``, the transformed rows of ``train`` and of ``test``.

    Raises:
        ValueError: If a held-out date has no training row, or if a held-out unit has dates
            in two parts of the training panel that share no unit: their date effects are
            then known up to two different constants.
    """
    u, d = unit[train], date[train]
    ut, dt = unit[test], date[test]
    training, held_out = data[train], data[test]
    if fixed_effects == "individual":
        return (
            training - group_means(training, u)[u],
            held_out - group_means(held_out, ut)[ut],
        )
    if fixed_effects not in ("time", "twoway"):
        raise ValueError(f"Unknown fixed effects {fixed_effects!r}")
    _refuse_dates_without_training_rows(dt, d)
    if fixed_effects == "time":
        means = group_means(training, d)
        return training - means[d], held_out - means[dt]

    training, date_effects = absorb_twoway(training, u, d)
    n_units = int(u.max()) + 1
    size = n_units + int(d.max()) + 1
    graph = coo_matrix((np.ones(len(u)), (u, n_units + d)), shape=(size, size))
    _, components = connected_components(graph, directed=False)
    unit_components = np.unique(np.column_stack((ut, components[n_units + dt])), axis=0)
    if len(unit_components) != np.unique(ut).size:
        raise ValueError("Held-out unit spans disconnected training fixed-effect components")
    held_out = held_out - date_effects[dt]
    return training, held_out - group_means(held_out, ut)[ut]


def _refuse_dates_without_training_rows(
    held_out: NDArray[np.int64], training: NDArray[np.int64]
) -> None:
    """Refuse a fold in which a held-out date occurs in no training row."""
    missing = np.setdiff1d(held_out, training)
    if len(missing):
        raise ValueError(_NO_TRAINING_DATE.format(count=len(missing)))


# ------------------------------------------------------------------ the nuisance treatments


def refuse_nonlinear_learner(name: str, model: BaseEstimator) -> None:
    """Refuse a learner whose predictions are not linear in its inputs, for ``basis_within``.

    The dictionary is transformed before the fit. That is exact only when the prediction is
    linear in the dictionary: ``Q(B) @ beta`` is then ``Q(B @ beta)``. A scikit-learn linear
    regressor passes, and so does a ``Pipeline`` of scalers that ends in one
    (``StandardScaler``, ``MinMaxScaler``, ``MaxAbsScaler``, ``RobustScaler``). The check is
    by type: a subclass of one of them whose ``transform`` is not affine passes it. A classifier
    is refused, since its predictions are class labels, and so is a pipeline with any other
    step: ``PolynomialFeatures`` after the transform is the nonlinearity this refusal is for.

    Raises:
        ValueError: Naming the argument, the supported learners and the two other nuisance
            treatments.
    """
    advice = (
        " The dictionary is transformed before the fit, which is exact only for a prediction "
        "that is linear in it. Use RidgeCV or LassoCV, the supported configuration, or another "
        "scikit-learn linear regressor. For a nonlinear learner object use nuisance='cre' or "
        "'first_difference', which are not validated and refuse the names 'random_forest', "
        "'gradient_boosting' and 'ridge_boosting'."
    )
    steps = [step for _, step in model.steps] if isinstance(model, Pipeline) else [model]
    final = steps[-1]
    if not isinstance(final, LinearModel) or is_classifier(final):
        raise ValueError(
            f"{name} must be a linear model under nuisance='basis_within', got "
            f"{type(final).__name__}.{advice}"
        )
    for step in steps[:-1]:
        if not isinstance(step, _SCALERS):
            raise ValueError(
                f"{name} must be a linear model under nuisance='basis_within': the pipeline "
                f"step {type(step).__name__} before it is not a scaler.{advice}"
            )


def _fit_predict(
    model: BaseEstimator,
    features: NDArray[np.float64],
    target: NDArray[np.float64],
    held_out: NDArray[np.float64],
) -> NDArray[np.float64]:
    """Fit a clone of ``model`` and predict the held-out rows' conditional mean.

    A classifier is read through its class probabilities, as in the other estimators
    (``predict_conditional_mean``): its ``predict`` returns labels, not a mean.
    """
    fitted = clone(model).fit(features, target)
    prediction = predict_conditional_mean(fitted, held_out)
    if prediction.shape != (len(held_out),):
        raise ValueError(
            f"A nuisance learner returned predictions of shape {prediction.shape} for "
            f"{len(held_out)} rows"
        )
    return prediction


def basis_within_fold(
    y: NDArray[np.float64],
    t: NDArray[np.float64],
    x: NDArray[np.float64],
    unit: NDArray[np.int64],
    date: NDArray[np.int64],
    train: NDArray[np.int64],
    test: NDArray[np.int64],
    fixed_effects: FixedEffects,
    model_y: BaseEstimator,
    model_t: BaseEstimator,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Candidate A: a dictionary on levels, then the fixed-effect transform, then a linear fit.

    The dictionary is every monomial of degree 1 to ``BASIS_DEGREE`` of the controls, which
    are standardized with the training rows' means and scales. ``Y``, ``T`` and the dictionary
    are transformed together (``within_transform_fold``), and the learners are fitted on the
    transformed training rows.

    Returns:
        ``(targets, fitted)`` for the held-out rows, each with a column for the outcome and
        one for the treatment: the transformed values and their predictions.
    """
    scaler = StandardScaler().fit(x[train])
    dictionary = PolynomialFeatures(BASIS_DEGREE, include_bias=False).fit_transform(
        scaler.transform(x)
    )
    training, held_out = within_transform_fold(
        np.column_stack((y, t, dictionary)), unit, date, train, test, fixed_effects
    )
    fitted = np.column_stack(
        [
            _fit_predict(model, training[:, 2:], training[:, column], held_out[:, 2:])
            for column, model in enumerate((model_y, model_t))
        ]
    )
    return held_out[:, :2], fitted


def cre_features(x: NDArray[np.float64], unit: NDArray[np.int64]) -> NDArray[np.float64]:
    """What the learners of ``cre`` see with unit effects: the controls and their unit means.

    A unit's means are taken over its own rows and are a function of its controls alone.
    """
    return np.column_stack((x, group_means(x, unit)[unit]))


def cre_fold(
    y: NDArray[np.float64],
    t: NDArray[np.float64],
    x: NDArray[np.float64],
    unit: NDArray[np.int64],
    date: NDArray[np.int64],
    train: NDArray[np.int64],
    test: NDArray[np.int64],
    fixed_effects: FixedEffects,
    model_y: BaseEstimator,
    model_t: BaseEstimator,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Candidate B: learn on levels with the unit means, then take within-unit residuals.

    The learners predict ``Y`` and ``T`` from the controls and their unit means
    (``cre_features``). With two-way effects the period means of the controls and of the
    treatment are added (Fuhr and Papies, Section 4.5.4). They are taken over the training
    rows, so that nothing of a held-out unit enters a fit, and a held-out date without a
    training row is refused. The period mean of the treatment carries the treatment's period
    effect, which the learners can then model. Nothing is projected out, as ``basis_within``
    projects it out: a period effect of the outcome that those means do not explain stays in
    the outcome residual.

    The residual of the treatment is ``(T - mean_i T) - (m_hat - mean_i m_hat)``: the
    prediction is corrected by the unit's mean residual, which removes the part of the unit
    effect that the unit means of the controls do not explain (Clarke and Polselli, Section
    5.1.1, steps 1 to 3). The outcome is treated alike. Because the treatment residual sums
    to zero within a unit, the estimate and its unit-clustered standard error are the same
    as with the outcome residual left on levels. A standard error clustered by date as well
    is not the same number: it sums the scores within dates, where the unit constants do not
    cancel.

    ``test`` must hold whole units, as ``unit_folds`` gives them: the within-unit means are
    taken over the held-out rows.

    Returns:
        ``(targets, fitted)`` for the held-out rows: the within-unit demeaned ``Y`` and ``T``,
        and their within-unit demeaned predictions.

    Raises:
        ValueError: With two-way effects, if a held-out date has no training row.
    """
    features = cre_features(x, unit)
    if fixed_effects == "twoway":
        _refuse_dates_without_training_rows(date[test], date[train])
        period_means = group_means(np.column_stack((x, t))[train], date[train])[date]
        features = np.column_stack((features, period_means))
    targets = np.column_stack((y, t))[test]
    fitted = np.column_stack(
        [
            _fit_predict(model, features[train], column[train], features[test])
            for model, column in ((model_y, y), (model_t, t))
        ]
    )
    means = group_means(np.column_stack((targets, fitted)), unit[test])[unit[test]]
    return targets - means[:, :2], fitted - means[:, 2:]


def first_difference_design(
    y: NDArray[np.float64],
    t: NDArray[np.float64],
    x: NDArray[np.float64],
    unit: NDArray[np.int64],
    date: NDArray[np.int64],
    fixed_effects: FixedEffects,
) -> tuple[NDArray[np.int64], NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Candidate C: differences of consecutive periods and what the learners see.

    The rows must be sorted by unit and then by date, with no repeated (unit, date). A row
    is differenced against the row before it when that row is the same unit one date code
    earlier. A unit's first row, and a row after a gap, have no difference.

    Returns:
        ``(later, dy, dt, features)``: the positions of the later row of each pair, the
        differenced outcome and treatment, and the learners' inputs ``(X_it, X_i,t-1)``.
        With two-way effects a dummy for the later row's date is added to the inputs: the
        difference of two period effects is a constant of that date, which the learners
        then model. It is not projected out.
    """
    later = np.flatnonzero((unit[1:] == unit[:-1]) & (date[1:] == date[:-1] + 1)) + 1
    earlier = later - 1
    columns = [x[later], x[earlier]]
    if fixed_effects == "twoway":
        _, period = np.unique(date[later], return_inverse=True)
        columns.append(np.eye(int(period.max()) + 1 if len(period) else 0)[period])
    return later, y[later] - y[earlier], t[later] - t[earlier], np.column_stack(columns)


def first_difference_fold(
    dy: NDArray[np.float64],
    dt: NDArray[np.float64],
    features: NDArray[np.float64],
    train: NDArray[np.int64],
    test: NDArray[np.int64],
    model_y: BaseEstimator,
    model_t: BaseEstimator,
    period: NDArray[np.int64] | None = None,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Candidate C: learn the differenced outcome and treatment on ``(X_it, X_i,t-1)``.

    ``train`` and ``test`` index the pairs of ``first_difference_design``. With two-way
    effects ``period`` gives the date of each pair's later row: a held-out pair whose date
    has no training pair is refused, since its dummy is zero in every training row and the
    learners cannot have learned that date's effect.

    Returns:
        ``(targets, fitted)`` for the held-out pairs: the differences and their predictions.

    Raises:
        ValueError: If ``period`` is given and a held-out date has no training pair.
    """
    if period is not None:
        _refuse_dates_without_training_rows(period[test], period[train])
    fitted = np.column_stack(
        [
            _fit_predict(model, features[train], column[train], features[test])
            for model, column in ((model_y, dy), (model_t, dt))
        ]
    )
    return np.column_stack((dy, dt))[test], fitted


# ------------------------------------------------------------------------- whole-unit folds


def unit_folds(
    unit: NDArray[np.int64], n_folds: int, random_state: int | None
) -> Iterator[tuple[NDArray[np.int64], NDArray[np.int64]]]:
    """Whole-unit folds: every row of a unit is in the same fold.

    Yields ``(train, test)`` row positions. The units are shuffled once with ``random_state``
    and split into ``n_folds`` groups (block-k-fold, Clarke and Polselli, Algorithm 5.1).

    Raises:
        ValueError: If there are fewer units than folds.
    """
    units = np.unique(unit)
    if len(units) < n_folds:
        raise ValueError(
            f"PanelDML needs at least as many units as folds: {len(units)} units with rows "
            f"to score, n_folds={n_folds}"
        )
    splitter = KFold(n_folds, shuffle=True, random_state=random_state)
    for train_units, test_units in splitter.split(units):
        yield (
            np.flatnonzero(np.isin(unit, units[train_units])),
            np.flatnonzero(np.isin(unit, units[test_units])),
        )


@dataclass(frozen=True)
class PanelCrossFit:
    """Out-of-fold targets and predictions of one panel fit.

    Attributes:
        rows: Positions, in the sorted panel, of the scored rows. For ``first_difference``
            these are the later rows of the pairs.
        fold_ids: The fold in which each scored row was held out.
        targets: Transformed outcome and treatment of the scored rows, two columns.
        fitted: Their out-of-fold predictions, two columns.
        singleton_rows: Rows of units that have one row and therefore no within-unit contrast.
        reference: The treatment values against which the residual variation is judged
            (``no_variation_tolerance``): the treatment on the scored rows, or its differences
            under ``first_difference``.
        level_norm: Under ``first_difference``, the norm of the treatment on both rows of
            every pair, whose rounding a difference carries; otherwise 0.
    """

    rows: NDArray[np.int64]
    fold_ids: NDArray[np.int64]
    targets: NDArray[np.float64]
    fitted: NDArray[np.float64]
    singleton_rows: int
    reference: NDArray[np.float64]
    level_norm: float


def _refuse_absorbed_treatment(
    transformed: NDArray[np.float64], treatment: NDArray[np.float64], removed: str
) -> None:
    """Refuse a treatment that the transform leaves with rounding residue only.

    The size of what is left is judged against the treatment before the transform
    (``no_variation_tolerance``): afterwards there is no level left to compare with. A
    treatment that varies by less than ``1.5e-8`` of its level is refused by the same rule,
    and the message says so.
    """
    left = float(np.linalg.norm(transformed))
    bound = no_variation_tolerance(treatment)
    if left <= bound:
        raise ValueError(
            f"Treatment has no variation after removing {removed}: it is constant within "
            f"the demeaned groups, or varies by less than {_LEVEL_NORM_RATIO:.1e} of its "
            f"level (norm after the transform {left:.3g} <= bound {bound:.3g}). If the level "
            "is large and the variation real, subtract the level first."
        )


def cross_fit_panel(
    y: NDArray[np.float64],
    t: NDArray[np.float64],
    x: NDArray[np.float64],
    unit: NDArray[np.int64],
    date: NDArray[np.int64],
    *,
    nuisance: PanelNuisance,
    fixed_effects: FixedEffects,
    model_y: BaseEstimator,
    model_t: BaseEstimator,
    n_folds: int,
    random_state: int | None,
) -> PanelCrossFit:
    """Cross-fit one nuisance treatment over whole-unit folds.

    The rows must be sorted by unit and then by date, with no repeated (unit, date), and
    ``unit`` and ``date`` must be the codes of ``group_codes``.

    Raises:
        ValueError: For an unknown or unsupported combination of ``nuisance`` and
            ``fixed_effects``; if the fixed effects absorb the treatment; if fewer units than
            folds have rows to score; or if a fold transform refuses the panel.
    """
    if nuisance not in NUISANCE_TREATMENTS:
        raise ValueError(f"Unknown nuisance treatment {nuisance!r}")
    if fixed_effects not in FIXED_EFFECTS:
        raise ValueError(f"Unknown fixed effects {fixed_effects!r}")
    if nuisance != "basis_within" and fixed_effects == "time":
        raise ValueError(
            f"nuisance={nuisance!r} removes unit effects; with fixed_effects='time' use "
            "nuisance='basis_within'"
        )
    single = np.bincount(unit)[unit] == 1
    singleton_rows = int(single.sum()) if fixed_effects != "time" else 0

    # Each branch sets the rows that can be scored, their units, and one function that
    # cross-fits a fold of those rows.
    if nuisance == "first_difference":
        rows, dy, dt, pair_features = first_difference_design(y, t, x, unit, date, fixed_effects)
        if not len(rows):
            raise ValueError("No unit has two consecutive periods to difference")
        left = dt[:, None]
        if fixed_effects == "twoway":
            # A treatment of the form unit effect plus period effect has differences that
            # are constant within a date, and the period dummies absorb them.
            left = left - group_means(left, date[rows])[date[rows]]
        # The scale is that of the rows which enter a difference: a unit with one row, or
        # a row beside a gap, does not set it.
        levels = np.concatenate((t[rows], t[rows - 1]))
        _refuse_absorbed_treatment(left, levels, "unit effects by first differences")
        row_unit = unit[rows]
        reference, level_norm = dt, float(np.linalg.norm(levels))
        pair_date = date[rows] if fixed_effects == "twoway" else None

        def fold(train: _Rows, test: _Rows) -> _TargetsAndFitted:
            return first_difference_fold(
                dy, dt, pair_features, train, test, model_y, model_t, period=pair_date
            )

    else:
        rows = np.flatnonzero(~single) if fixed_effects != "time" else np.arange(len(y))
        if not len(rows):
            raise ValueError("No unit has two rows: unit effects leave nothing to estimate")
        row_unit, row_date = unit[rows], date[rows]
        y_kept, t_kept, x_kept = y[rows], t[rows], x[rows]
        _refuse_absorbed_treatment(
            fixed_effects_transform(t_kept[:, None], row_unit, row_date, fixed_effects),
            t_kept,
            f"{fixed_effects} fixed effects",
        )
        reference, level_norm = t_kept, 0.0
        if nuisance == "cre":

            def fold(train: _Rows, test: _Rows) -> _TargetsAndFitted:
                return cre_fold(
                    y_kept, t_kept, x_kept, row_unit, row_date, train, test,
                    fixed_effects, model_y, model_t,
                )  # fmt: skip

        else:

            def fold(train: _Rows, test: _Rows) -> _TargetsAndFitted:
                return basis_within_fold(
                    y_kept, t_kept, x_kept, row_unit, row_date, train, test,
                    fixed_effects, model_y, model_t,
                )  # fmt: skip

    fold_ids = np.full(len(rows), -1, dtype=np.int64)
    targets = np.full((len(rows), 2), np.nan)
    fitted = np.full((len(rows), 2), np.nan)
    for fold_id, (train, test) in enumerate(unit_folds(row_unit, n_folds, random_state)):
        targets[test], fitted[test] = fold(train, test)
        fold_ids[test] = fold_id
    return PanelCrossFit(
        rows=rows,
        fold_ids=fold_ids,
        targets=targets,
        fitted=fitted,
        singleton_rows=singleton_rows,
        reference=reference,
        level_norm=level_norm,
    )
