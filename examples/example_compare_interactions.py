"""Which learner finds how two controls act as a pair? DML removes only what its learner finds.

Two or three of ten controls raise treatment and outcome through one term. The term is a jump, or a
product:

    corner       a jump where both controls are above zero
    same sign    a jump where both are above zero or both are below
    product      the two controls multiplied
    three signs  a jump where the product of three controls is above zero

Trees split on one control at a time, and take the split that helps most at once. At a corner each of
the two controls helps by itself. In the other three shapes no control says anything by itself, so
a tree comes upon the right splits only by chance, which takes many trees. As the comparisons set it
(``default_learners``), boosting stops after ten trees without gain on held-out rows, which is often
too soon. Three remedies are compared here:

    patience     up to 1,000 trees, and a stop only after 100 of them without gain
    best round   the same, but the predictions leave out the trees after the best held-out score. That
                 finds less of a shape, and raises the AIPW error less in a design without one
    products     the products of all pairs of controls as further columns: the second shape then takes
                 one split, and the third is a column

None of them reaches the last shape, which needs three controls at once.

The effect is 1 in every design.

Usage:
    venv/bin/python examples/example_compare_interactions.py
"""

from itertools import islice

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

from dml_ts.validation.method_comparison import (
    Learner,
    compare_cross_section,
    default_learners,
    repeat_comparison,
)

# For every shape: the term, and what it adds to the log-odds of treatment and to the outcome.
SHAPES = {
    "corner": (lambda X: (X[:, 0] > 0) & (X[:, 1] > 0), 2.0, 2.5),
    "same sign": (lambda X: X[:, 0] * X[:, 1] > 0, 2.0, 2.5),
    "product": (lambda X: X[:, 0] * X[:, 1], 0.8, 1.0),
    "three signs": (lambda X: X[:, 0] * X[:, 1] * X[:, 2] > 0, 2.0, 2.5),
}


def draw(shape, rows, rng):
    term, on_treatment, on_outcome = SHAPES[shape]
    X = rng.normal(size=(rows, 10))
    start = 0.0 if shape == "product" else -0.8
    T = (rng.random(rows) < expit(start + on_treatment * term(X))).astype(float)
    Y = 1.0 * T + on_outcome * term(X) + 0.5 * X[:, 3] + rng.normal(size=rows)
    return Y, T, X


def with_products(learner):
    """The same learner on the controls, their squares and the products of all pairs."""

    def extended(model):
        return make_pipeline(PolynomialFeatures(2, include_bias=False), model)

    return Learner(extended(learner.regressor), extended(learner.classifier))


PATIENCE = {"max_iter": 1000, "n_iter_no_change": 100}


def patient(learner):
    """The same boosted trees with more time."""
    models = learner.regressor, learner.classifier
    return Learner(*(clone(model).set_params(**PATIENCE) for model in models))


class BestRoundRegressor(HistGradientBoostingRegressor):
    """Predicts from the round with the best held-out score, not from the last one."""

    def predict(self, X):
        best = int(np.argmax(self.validation_score_[1:]))
        return next(islice(self.staged_predict(X), best, None))


class BestRoundClassifier(HistGradientBoostingClassifier):
    """The same for the probability of a 0/1 treatment."""

    def predict_proba(self, X):
        best = int(np.argmax(self.validation_score_[1:]))
        return next(islice(self.staged_predict_proba(X), best, None))

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(axis=1)]


def best_round(learner):
    """The same patience, without the trees after the best round."""
    regressor, classifier = learner.regressor.get_params(), learner.classifier.get_params()
    return Learner(
        BestRoundRegressor(**regressor | PATIENCE), BestRoundClassifier(**classifier | PATIENCE)
    )


BOOSTING = default_learners()["boosting"]
LEARNERS = {
    "boosting": BOOSTING,
    "patient boosting": patient(BOOSTING),
    "patient boosting, best round": best_round(BOOSTING),
    "boosting with products": with_products(BOOSTING),
}


def main() -> None:
    summaries = {}
    for shape in SHAPES:

        def compare(rng, shape=shape):
            return compare_cross_section(*draw(shape, 1000, rng), truth=1.0, learners=LEARNERS)

        summaries[shape] = repeat_comparison(compare, replications=5)
    for column, title in (
        ("rmse", "Root mean squared error"),
        ("coverage", "Share of the 95% intervals that cover"),
    ):
        table = pd.DataFrame({shape: s[column] for shape, s in summaries.items()})
        print(f"\n=== {title}, 5 datasets of 1,000 rows ===")
        print(table.astype(float).round(2).to_string())


if __name__ == "__main__":
    main()
