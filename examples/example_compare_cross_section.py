"""Double machine learning beside other methods, on independent rows with a known effect.

Every table fits the same rows with every method that applies: regressions, lasso selection,
matching, propensity weighting, plug-in learning and DML. The effect is 1 in all designs, so the
columns "error" and "covers" can be filled in.

    linear          the controls act linearly, so linear regression is correctly specified
    interaction     two controls act as a pair: a jump where both are above zero
    varying effect  the effect rises with a control: a slope and an average effect are two numbers
    many controls   250 controls for 500 rows

One dataset shows how far a method was off once. The last part repeats the second design to show
how far each method is off on average, and how often its 95% interval is right.

Usage:
    venv/bin/python examples/example_compare_cross_section.py
"""

import numpy as np
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor

from dml_ts.validation.comparison_designs import CROSS_SECTION
from dml_ts.validation.method_comparison import (
    Learner,
    compare_cross_section,
    default_learners,
    repeat_comparison,
)

EVERY = default_learners()
FAST = {name: EVERY[name] for name in ("lasso", "boosting")}


def compare(design, n, rng, learners):
    d = CROSS_SECTION[design](n, rng)
    return compare_cross_section(
        d.Y, d.T, d.X, truth=d.truth, nuisances=d.nuisances, learners=learners
    )


def main() -> None:
    for design, n in (
        ("linear", 1000),
        ("interaction", 1000),
        ("varying effect", 1000),
        ("many controls", 500),
    ):
        print(f"\n=== {design}, {n} rows, one dataset ===")
        print(compare(design, n, np.random.default_rng(0), FAST))

    # A learner of your own joins the table under the name you give it: a regressor, and for a
    # 0/1 treatment a classifier.
    own = {
        "boosting": EVERY["boosting"],
        "50 neighbours": Learner(KNeighborsRegressor(50), KNeighborsClassifier(50)),
    }
    print("\n=== interaction, 1000 rows, 30 datasets, with a learner of our own ===")
    print("(by chance a correct 95% interval covers in 0.87 or less of 30 datasets one time in 16)")
    summary = repeat_comparison(lambda rng: compare("interaction", 1000, rng, own), 30)
    print(summary.round(2).to_string())


if __name__ == "__main__":
    main()
