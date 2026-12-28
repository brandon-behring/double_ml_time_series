"""The learners that the estimators know by name, in one table.

An estimator takes a learner as a scikit-learn object, which it uses as it is, or by name. A name
stands for a regressor. It also stands for a classifier, which predicts a treatment coded 0 and 1
where an estimator asks for one (``double_ml_interactive``, and ``double_ml`` with the default):

- ``"ridge_boosting"``: :class:`RidgeThenBoosting`; boosted trees as the classifier. Both read
  a column of pandas' category dtype as numbers, like the other learners of the table.
- ``"ridge"``: ridge regression with penalty 1; logistic regression with a penalty of the same kind.
- ``"lasso"``: a lasso whose penalty is chosen by five-fold cross-validation; a logistic lasso whose
  penalty is chosen by the likelihood of the held-out rows.
- ``"linear"``: least squares; logistic regression without a penalty, on controls divided by
  their standard deviations so that the solver reaches the same fit in any units.
- ``"random_forest"``: 100 trees of depth at most 5, with at least 10 rows in a leaf.
- ``"gradient_boosting"``: 100 trees of depth 3, without early stopping.

Units of the data (#51). A penalty acts on coefficients, and coefficients have units. So the
penalized learners see each control in units of its standard deviation. ``"ridge"``, ``"lasso"``
and ``"ridge_boosting"`` then give the same slope whatever the units of the controls, the outcome
and the treatment are: in the tests a factor of 1,000 either way moves it by less than one part
in ten million. One case is excepted. ``double_ml`` with the default gives the classifier to a
treatment with the values 0 and 1 only. The same treatment recorded as 0 and 1,000, or as 1 and
2, is read as continuous and gets the regressor, and its slope is not the slope of the 0/1
coding in the new units: in a test the two differ by 5%.

Few rows. The boosted classifier holds out a tenth of its training rows, within each arm, and
puts at least 20 rows in a leaf. It cannot be fitted on fewer than two rows of an arm or eleven
rows in all, and on fewer than 45 rows no tree splits: every row then gets one probability.
``fold_too_small_for_boosting`` says which training fold is too small, and the estimators say
what they do then. The lasso chooses its penalties by five-fold cross-validation, which takes
five rows, and for the classifier five rows of each arm (``fold_too_small_for_lasso``).

Sparse controls. ``"ridge_boosting"``, ``"ridge"`` and ``"lasso"`` read a sparse matrix, and a
pandas frame whose columns are all sparse, as a dense array: sparse numbers cannot be centred,
and the boosted trees do not take them. The fit is that of the same numbers held densely, and
the dense copy needs the memory of all entries. The three other names hand a sparse matrix to
scikit-learn. To keep a matrix sparse with a penalized learner, pass a learner of your own.

Time. ``"ridge_boosting"`` and ``"lasso"`` choose a penalty, and the first a number of trees, on
rows that they hold out of their training rows: one row at a time for the ridge penalty, a tenth
drawn at random for the trees, five blocks in turn for the lasso penalty. In a series those rows
have neighbours in time among the rows that train.

Two penalties (#126). ``"ridge_boosting"`` and ``"lasso"`` choose the penalty of the outcome
model and that of the treatment model apart, each by its own cross-validation. The two models
are then different maps of their targets, and where there are many controls for few rows the
estimate is the effect times a factor below 1, plus what the penalties leave of the confounding.
Measured on 48 datasets of 200 rows and 150 controls that all matter a little
(``docs/audits/2026-12-27_learner_defaults``): the factor is 0.92 for the default and 0.89 for
the lasso, and at the effect 0 they leave a bias of 0.26 and 0.38. One penalty for both models
makes the factor exactly 1 and does not remove the rest: the penalty 100 for both leaves 0.25.
``"ridge"`` and ``"linear"``, which leave 0.05 and 0.03, are no remedy there: their estimates
scatter about twice as widely, and their 95% intervals cover in 56% and 50% of the datasets.
To give both models one penalty, pass the two learners yourself.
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
# The boosted classifier holds out a tenth of its training rows, drawn within each arm: below
# these two numbers scikit-learn raises.
_LEAST_ROWS_OF_AN_ARM = 2
_LEAST_ROWS_FOR_THE_CLASSIFIER = 11
# It puts at least 20 rows in a leaf, so a tree splits only if 40 rows are left when the tenth,
# rounded up, is gone: 45 rows less 5. Below that it predicts one probability for every row.
LEAST_ROWS_FOR_A_TREE_TO_SPLIT = 45
# The lasso chooses its penalties in five parts of the training rows. The classifier needs a row
# of each arm in every part, and the regressor of an arm a row of that arm in every part.
_LEAST_ROWS_OF_AN_ARM_FOR_THE_LASSO = 5


def _dense(X: Any) -> Any:
    """Sparse numbers held densely, and anything else as it is.

    A sparse matrix becomes an array. A pandas frame whose columns are all sparse, which
    scikit-learn would read as a sparse matrix, becomes a frame of ordinary columns.

    Examples
    --------
    >>> from scipy import sparse
    >>> _dense(sparse.csr_matrix([[1.0, 0.0]]))
    array([[1., 0.]])
    >>> import pandas as pd
    >>> frame = pd.DataFrame.sparse.from_spmatrix(sparse.csr_matrix([[1.0, 0.0]]))
    >>> _dense(frame).dtypes.tolist()
    [dtype('float64'), dtype('float64')]
    """
    if sparse.issparse(X):
        return X.toarray()
    # Only a frame whose columns are all sparse has this accessor.
    if hasattr(X, "dtypes") and hasattr(X, "sparse"):
        return X.sparse.to_dense()
    return X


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

    The ridge chooses its penalty for the target that it is given. As the outcome model and the
    treatment model of an estimator, two fits of this class therefore have two penalties, and
    with many controls for few rows the estimated effect is multiplied by a factor below 1: by
    0.92 with 150 controls for 200 rows (``docs/audits/2026-12-27_learner_defaults``; "Two
    penalties" in the description of this module says what else that study found).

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
        # any gain at all, in whatever units (test_learners.py shows both). It would also read
        # a column of pandas' category dtype as categories; the ridge above reads its numbers,
        # and so do these trees.
        trees = HistGradientBoostingRegressor(
            max_depth=3,
            early_stopping=True,
            tol=0.0,
            categorical_features=None,
            random_state=self.random_state,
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
    HistGradientBoostingClassifier(categorical_features=None, early_stopping=True,
                                   max_depth=3, random_state=3)
    >>> get_propensity_model("linear")
    Pipeline(steps=[('standardscaler', StandardScaler(with_mean=False)),
                    ('logisticregression',
                     LogisticRegression(C=inf, max_iter=1000))])
    """
    _refuse_unknown_name(model_type)
    if model_type == "ridge_boosting":
        # A column of pandas' category dtype is read as numbers, as by the regressor.
        trees = HistGradientBoostingClassifier(
            max_depth=3, early_stopping=True, categorical_features=None, random_state=random_state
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
        # No penalty, so the best fit is the same in any units. The solver stops short of it
        # on a control in very small or very large units (a factor of a million moved an effect
        # by 5% in test_learners.py), so it gets every control divided by its standard
        # deviation. That leaves a sparse matrix sparse.
        return make_pipeline(
            StandardScaler(with_mean=False), LogisticRegression(C=np.inf, max_iter=1000)
        )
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


def _first_fold_that_is_too_small(
    T: NDArray[np.float64],
    training_folds: Iterable[NDArray[np.int64]],
    least_rows_of_an_arm: int,
    least_rows: int,
) -> str | None:
    """What the first training fold with too few rows holds, as a clause, else None."""
    for number, train in enumerate(training_folds, start=1):
        treated = int(np.sum(T[train] == 1))
        for value, count in ((1, treated), (0, len(train) - treated)):
            if count < least_rows_of_an_arm:
                rows = "row" if count == 1 else "rows"
                return f"the training rows of fold {number} hold {count} {rows} with T = {value}"
        if len(train) < least_rows:
            return f"fold {number} trains on {len(train)} rows"
    return None


def fold_too_small_for_boosting(
    T: NDArray[np.float64],
    training_folds: Iterable[NDArray[np.int64]],
    classifier: bool = True,
    least_rows: int = _LEAST_ROWS_FOR_THE_CLASSIFIER,
) -> str | None:
    """Say which training fold is too small for the learners of ``"ridge_boosting"``.

    For a treatment coded 0 and 1. The boosted trees hold out a tenth of their training rows.
    The classifier draws that tenth within each arm, so it needs two rows of each arm and eleven
    rows in all. The regressor that ``double_ml_interactive`` fits within an arm needs two rows
    of that arm. With 45 for ``least_rows`` the question is whether a tree of the classifier
    can split (``LEAST_ROWS_FOR_A_TREE_TO_SPLIT``).

    Parameters
    ----------
    T : array, shape (n,)
        Treatment, coded 0 and 1.
    training_folds : iterable of arrays
        Positions of the training rows of each fold.
    classifier : bool
        Whether the boosted classifier is fitted. Without it only the arms are counted.
    least_rows : int
        Rows that the classifier is to have in a training fold: eleven to be fitted, 45 for a
        tree to split.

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
    >>> T = np.tile([0.0, 1.0], 25)
    >>> fold_too_small_for_boosting(T, [np.arange(12)]) is None
    True
    >>> fold_too_small_for_boosting(T, [np.arange(12)], least_rows=45)
    'fold 1 trains on 12 rows'
    """
    rows = least_rows if classifier else 0
    return _first_fold_that_is_too_small(T, training_folds, _LEAST_ROWS_OF_AN_ARM, rows)


def fold_too_small_for_lasso(
    T: NDArray[np.float64], training_folds: Iterable[NDArray[np.int64]]
) -> str | None:
    """Say which training fold is too small for the learners of ``"lasso"``.

    For a treatment coded 0 and 1, in ``double_ml_interactive``. The lasso chooses its
    penalties in five parts of the training rows. Its classifier needs a row of each arm in
    every part, and the regressor of an arm a row of that arm in every part: five rows of each
    arm. With fewer, scikit-learn raises for the regressor, and for the classifier it scores a
    part without an arm as missing and goes on.

    Parameters
    ----------
    T : array, shape (n,)
        Treatment, coded 0 and 1.
    training_folds : iterable of arrays
        Positions of the training rows of each fold.

    Returns
    -------
    str or None
        What the first fold that is too small holds, as a clause; None when every fold is
        large enough.

    Examples
    --------
    >>> import numpy as np
    >>> T = np.array([1.0] * 4 + [0.0] * 16)
    >>> fold_too_small_for_lasso(T, [np.arange(20)])
    'the training rows of fold 1 hold 4 rows with T = 1'
    >>> fold_too_small_for_lasso(np.tile([0.0, 1.0], 5), [np.arange(10)]) is None
    True
    """
    least = _LEAST_ROWS_OF_AN_ARM_FOR_THE_LASSO
    return _first_fold_that_is_too_small(T, training_folds, least, 0)
