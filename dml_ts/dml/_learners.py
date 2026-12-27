"""The learners that the estimators know by name, in one table.

An estimator takes a learner as a scikit-learn object, which it uses as it is, or by name. A name
stands for a regressor. It also stands for a classifier, which predicts a treatment coded 0 and 1
where an estimator asks for one (``double_ml_interactive``, and ``double_ml`` with the default):

- ``"ridge_boosting"``: :class:`RidgeThenBoosting`; boosted trees as the classifier.
- ``"ridge"``: ridge regression with penalty 1; logistic regression with a penalty of the same kind.
- ``"lasso"``: a lasso whose penalty is chosen by five-fold cross-validation; a logistic lasso whose
  penalty is chosen by the likelihood of the held-out rows.
- ``"linear"``: least squares; logistic regression without a penalty.
- ``"random_forest"``: 100 trees of depth at most 5, with at least 10 rows in a leaf.
- ``"gradient_boosting"``: 100 trees of depth 3, without early stopping.

Units of the data (#51). A penalty acts on coefficients, and coefficients have units. So the
penalized learners see each control in units of its standard deviation. ``"ridge"``, ``"lasso"``
and ``"ridge_boosting"`` then give the same slope whatever the units of the controls, the outcome
and the treatment are: in the tests a factor of 1,000 either way moves it by less than one part
in ten million.

Sparse controls. ``"ridge_boosting"``, ``"ridge"`` and ``"lasso"`` read a sparse matrix as a
dense array: a sparse matrix cannot be centred, and the boosted trees do not take one. The fit
is that of the same numbers held densely, and the dense copy needs the memory of all entries.
The three other names hand a sparse matrix to scikit-learn. To keep a matrix sparse with a
penalized learner, pass a learner of your own.

Time. ``"ridge_boosting"`` and ``"lasso"`` choose a penalty, and the first a number of trees, on
rows that they hold out of their training rows: one row at a time for the ridge penalty, a tenth
drawn at random for the trees, five blocks in turn for the lasso penalty. In a series those rows
have neighbours in time among the rows that train.
"""

from __future__ import annotations

import os
from collections.abc import Iterable
from typing import Any, Literal, cast, get_args

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import sparse
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.ensemble import (
    GradientBoostingClassifier,
    GradientBoostingRegressor,
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
    RandomForestClassifier,
    RandomForestRegressor,
)
from sklearn.linear_model import LassoCV, LinearRegression, LogisticRegression, Ridge, RidgeCV
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

# Configurable parallelism: default uses all cores; tests set DML_N_JOBS=1.
_DEFAULT_N_JOBS = int(os.environ.get("DML_N_JOBS", "-1"))

ModelType = Literal[
    "ridge_boosting", "ridge", "lasso", "linear", "random_forest", "gradient_boosting"
]
LEARNER_NAMES: tuple[str, ...] = get_args(ModelType)
_NAMES_IN_WORDS = ", ".join(repr(name) for name in LEARNER_NAMES)

_RIDGE_PENALTIES = np.logspace(-3, 4, 29)
_LOGISTIC_LASSO_PENALTIES = np.logspace(-4, 2, 13)
# The boosted classifier holds out a tenth of its training rows, drawn within each arm.
_LEAST_ROWS_OF_AN_ARM = 2
_LEAST_ROWS_FOR_THE_CLASSIFIER = 11


def _dense(X: Any) -> Any:
    """A sparse matrix as a dense array, and anything else as it is.

    Examples
    --------
    >>> from scipy import sparse
    >>> _dense(sparse.csr_matrix([[1.0, 0.0]]))
    array([[1., 0.]])
    """
    return X.toarray() if sparse.issparse(X) else X


class DenseStandardScaler(StandardScaler):
    """``StandardScaler`` that reads a sparse matrix as a dense array.

    scikit-learn scales a sparse matrix and does not centre it. With this scaler the columns
    of a sparse matrix get mean zero and standard deviation one, like those of an array.

    Examples
    --------
    >>> from scipy import sparse
    >>> DenseStandardScaler().fit_transform(sparse.csr_matrix([[0.0], [2.0]])).ravel()
    array([-1.,  1.])
    """

    def fit(self, X: Any, y: Any = None, sample_weight: Any = None) -> DenseStandardScaler:
        """Mean and standard deviation of each column."""
        scaler: DenseStandardScaler = super().fit(_dense(X), y, sample_weight)
        return scaler

    def transform(self, X: Any, copy: bool | None = None) -> Any:
        """The columns with mean zero and standard deviation one."""
        return super().transform(_dense(X), copy)


class RidgeThenBoosting(RegressorMixin, BaseEstimator):
    """Cross-validated ridge regression, then boosted trees on what it leaves.

    Trees predict a constant beyond the range of the training rows and approximate a line by
    steps. The ridge fit carries the linear part, extrapolation included, and the trees the
    rest. With a persistent control this matters: the series wanders into values that the
    training rows do not have.

    The trees have a depth of at most 3. A tenth of the training rows, drawn at random, decides
    how many of them are used, up to 100: the fit stops after ten trees without gain. That can
    be too soon for an interaction of controls that say nothing one by one
    (``examples/example_compare_interactions.py``).

    Parameters
    ----------
    random_state : int, optional
        Seed of the boosting.

    Examples
    --------
    A line is continued beyond the training rows, where trees alone would predict at most the
    largest outcome they have seen, 198.

    >>> import numpy as np
    >>> X = np.arange(100.0)[:, None]
    >>> model = RidgeThenBoosting(random_state=0).fit(X, 2.0 * X[:, 0])
    >>> round(float(model.predict([[150.0]])[0]))
    300
    """

    def __init__(self, random_state: int | None = None):
        self.random_state = random_state

    def fit(self, X: Any, y: ArrayLike) -> RidgeThenBoosting:
        """Fit the ridge regression, then the trees on its residuals."""
        X, y = _dense(X), np.asarray(y, dtype=float)
        self.linear_ = make_pipeline(StandardScaler(), RidgeCV(_RIDGE_PENALTIES)).fit(X, y)
        # scikit-learn stops the trees when the loss of the held-out tenth gains less than an
        # absolute 1e-7, which depends on the units of the target. A tolerance of zero asks for
        # any gain at all, in whatever units (test_learners.py shows both).
        trees = HistGradientBoostingRegressor(
            max_depth=3, early_stopping=True, tol=0.0, random_state=self.random_state
        )
        self.trees_ = trees.fit(X, y - self.linear_.predict(X))
        return self

    def predict(self, X: Any) -> NDArray[np.float64]:
        """Sum of the two predictions."""
        X = _dense(X)
        return np.asarray(self.linear_.predict(X) + self.trees_.predict(X), dtype=float)


def _refuse_unknown_name(name: object) -> None:
    if name not in LEARNER_NAMES:
        raise ValueError(f"Unknown model type: {name!r}. Choose from: {_NAMES_IN_WORDS}")


def get_nuisance_model(model_type: ModelType, random_state: int | None = None) -> BaseEstimator:
    """The unfitted regressor that a name stands for.

    Parameters
    ----------
    model_type : str
        One of the names of the table at the head of this module.
    random_state : int, optional
        Seed of the learners that draw at random. ``double_ml``, ``double_ml_interactive`` and
        ``robinson_estimator`` pass 42, the other estimators their own seed.

    Raises
    ------
    ValueError
        If the name is not in the table.

    Examples
    --------
    >>> get_nuisance_model("ridge")
    Pipeline(steps=[('densestandardscaler', DenseStandardScaler()),
                    ('ridge', Ridge())])
    >>> get_nuisance_model("ridge_boosting", random_state=3)
    RidgeThenBoosting(random_state=3)
    """
    _refuse_unknown_name(model_type)
    if model_type == "ridge_boosting":
        return RidgeThenBoosting(random_state)
    if model_type == "ridge":
        return make_pipeline(DenseStandardScaler(), Ridge(alpha=1.0))
    if model_type == "lasso":
        return make_pipeline(DenseStandardScaler(), LassoCV(cv=5))
    if model_type == "linear":
        return LinearRegression()
    if model_type == "random_forest":
        return RandomForestRegressor(
            n_estimators=100,
            max_depth=5,
            min_samples_leaf=10,
            random_state=random_state,
            n_jobs=_DEFAULT_N_JOBS,
        )
    return GradientBoostingRegressor(
        n_estimators=100, max_depth=3, learning_rate=0.1, random_state=random_state
    )


def get_propensity_model(model_type: ModelType, random_state: int | None = None) -> BaseEstimator:
    """The unfitted classifier that a name stands for, for a treatment coded 0 and 1.

    Parameters
    ----------
    model_type : str
        One of the names of the table at the head of this module.
    random_state : int, optional
        Seed of the learners that draw at random.

    Raises
    ------
    ValueError
        If the name is not in the table.

    Examples
    --------
    >>> get_propensity_model("ridge_boosting", random_state=3)[-1]
    HistGradientBoostingClassifier(early_stopping=True, max_depth=3, random_state=3)
    >>> get_propensity_model("linear")
    LogisticRegression(C=inf, max_iter=1000)
    """
    _refuse_unknown_name(model_type)
    if model_type == "ridge_boosting":
        trees = HistGradientBoostingClassifier(
            max_depth=3, early_stopping=True, random_state=random_state
        )
        return make_pipeline(FunctionTransformer(_dense), trees)
    if model_type == "ridge":
        return make_pipeline(DenseStandardScaler(), LogisticRegression(max_iter=1000))
    if model_type == "lasso":
        # LogisticRegressionCV would choose the penalty by the share of rows classified
        # correctly, which says little about probabilities and nothing when few rows are
        # treated. The solver penalizes the intercept too; the scaling divides that penalty
        # by 100.
        logistic = LogisticRegression(
            penalty="l1",
            solver="liblinear",
            intercept_scaling=100.0,
            max_iter=1000,
            random_state=random_state,  # the solver visits the coefficients in random order
        )
        penalties = {"C": _LOGISTIC_LASSO_PENALTIES}
        chosen = GridSearchCV(logistic, penalties, scoring="neg_log_loss", cv=5)
        return make_pipeline(DenseStandardScaler(), chosen)
    if model_type == "linear":
        return LogisticRegression(C=np.inf, max_iter=1000)
    if model_type == "random_forest":
        return RandomForestClassifier(
            n_estimators=100,
            max_depth=5,
            min_samples_leaf=10,
            random_state=random_state,
            n_jobs=_DEFAULT_N_JOBS,
        )
    return GradientBoostingClassifier(
        n_estimators=100, max_depth=3, learning_rate=0.1, random_state=random_state
    )


def resolve_learner(argument: str, spec: object, random_state: int | None) -> Any:
    """The unfitted regressor that an argument of an estimator asks for.

    A name is looked up in the table and gets the seed. A scikit-learn estimator is copied
    unfitted and keeps its own settings, its seed included.

    Parameters
    ----------
    argument : str
        Name of the estimator's argument, for the message of a refusal.
    spec : str or scikit-learn estimator
        What the caller passed.
    random_state : int, optional
        Seed for a learner that is given by name.

    Raises
    ------
    ValueError
        If ``spec`` is an unknown name, or neither a name nor an estimator.

    Examples
    --------
    >>> from sklearn.linear_model import Ridge
    >>> resolve_learner("model_y", "random_forest", 7).random_state
    7
    >>> resolve_learner("model_y", Ridge(alpha=3.0), 7)
    Ridge(alpha=3.0)
    """
    if isinstance(spec, BaseEstimator):
        return clone(spec)
    if isinstance(spec, str):
        # An unknown name is refused there, with the list of names.
        return get_nuisance_model(cast(ModelType, spec), random_state)
    raise ValueError(
        f"{argument} must be one of {_NAMES_IN_WORDS} or a scikit-learn estimator, got "
        f"{type(spec).__name__}"
    )


def fold_too_small_for_boosting(
    T: NDArray[np.float64],
    training_folds: Iterable[NDArray[np.int64]],
    classifier: bool = True,
) -> str | None:
    """Say which training fold is too small for the learners of ``"ridge_boosting"``.

    For a treatment coded 0 and 1. The boosted trees hold out a tenth of their training rows.
    The classifier draws that tenth within each arm, so it needs two rows of each arm and eleven
    rows in all. The regressor that ``double_ml_interactive`` fits within an arm needs two rows
    of that arm.

    Parameters
    ----------
    T : array, shape (n,)
        Treatment, coded 0 and 1.
    training_folds : iterable of arrays
        Positions of the training rows of each fold.
    classifier : bool
        Whether the boosted classifier is fitted. Without it only the arms are counted.

    Returns
    -------
    str or None
        What the first fold that is too small holds, as a clause; None when every fold is
        large enough.

    Examples
    --------
    >>> import numpy as np
    >>> T = np.array([1.0] + [0.0] * 19)
    >>> fold_too_small_for_boosting(T, [np.arange(10), np.arange(10, 20)])
    'the training rows of fold 1 hold 1 row with T = 1'
    >>> fold_too_small_for_boosting(np.tile([0.0, 1.0], 10), [np.arange(12)]) is None
    True
    """
    for number, train in enumerate(training_folds, start=1):
        treated = int(np.sum(T[train] == 1))
        for value, count in ((1, treated), (0, len(train) - treated)):
            if count < _LEAST_ROWS_OF_AN_ARM:
                rows = "row" if count == 1 else "rows"
                return f"the training rows of fold {number} hold {count} {rows} with T = {value}"
        if classifier and len(train) < _LEAST_ROWS_FOR_THE_CLASSIFIER:
            return f"fold {number} trains on {len(train)} rows"
    return None
