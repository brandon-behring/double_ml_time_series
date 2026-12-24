"""How the effect varies with the controls: DML-based learners beside the S-, T- and X-learner.

An average effect is one number. Here the whole function x -> effect(x) is estimated, by five
recipes that share the same boosted trees and differ only in what they fit:

    S-learner   one outcome model with the treatment as a regressor; its change from 0 to 1
    T-learner   one outcome model per arm; their difference
    X-learner   the effects that the T-learner's models impute to every row, regressed on x
                (Kunzel et al. 2019)
    DR-learner  the cross-fitted AIPW signal of every row, regressed on x
    R-learner   the residual of the outcome on the residual of the treatment, with a slope that
                depends on x (Nie and Wager 2021)

The last two rest on the orthogonal scores of double machine learning: errors of the nuisance
functions enter only as products. Two simple answers stand beside the five: the average effect,
given to everybody, and a linear regression of the AIPW signal on x. The error reported is the
root mean squared distance between the estimated and the true function over new rows.

A function estimated by trees comes without a standard error. The coefficients of the linear
regression have ordinary robust ones. They are right if the nuisance functions are estimated well
enough, and the last table shows one learner that does this at 2,000 rows and one that does not.

This is demonstration code. The package itself has no estimator of effect functions.

Usage:
    venv/bin/python examples/example_compare_effect_functions.py
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.base import clone

from dml_ts.dml import double_ml_interactive
from dml_ts.validation.comparison_designs import CROSS_SECTION
from dml_ts.validation.method_comparison import default_learners

LEARNERS = {name: default_learners()[name] for name in ("lasso", "boosting")}
TREES = LEARNERS["boosting"]
ROWS, DATASETS = 2000, 10
DESIGNS = {
    # The effect is 1 + x0, and 23% of the rows are treated.
    "varying effect": lambda X: 1 + X[:, 0],
    # The effect is 1 for everybody. Two controls act on treatment and outcome as a pair.
    "interaction": lambda X: np.ones(len(X)),
}


def fit(X, y, weight=None):
    return clone(TREES.regressor).fit(X, y, sample_weight=weight)


def interactive(d, learner):
    """Cross-fitted nuisances and the AIPW signal, whose mean is the average effect."""
    result = double_ml_interactive(
        d.Y, d.T, d.X, outcome_model=learner.regressor, propensity_model=learner.classifier
    )
    return result, result.theta + result.influence_scores


def effect_functions(d, X_new):
    """The estimated effect at every row of X_new, by recipe."""
    Y, T, X = d.Y, d.T, d.X
    treated, control = T == 1, T == 0
    together = fit(np.column_stack([T, X]), Y)
    with_, without = (
        together.predict(np.column_stack([np.full(len(X_new), arm), X_new])) for arm in (1, 0)
    )
    arm1, arm0 = fit(X[treated], Y[treated]), fit(X[control], Y[control])
    chance = clone(TREES.classifier).fit(X, T).predict_proba(X_new)[:, 1]
    imputed1 = fit(X[treated], Y[treated] - arm0.predict(X[treated]))
    imputed0 = fit(X[control], arm1.predict(X[control]) - Y[control])

    result, signal = interactive(d, TREES)
    e = result.propensity
    mean = e * result.outcome_treated + (1 - e) * result.outcome_control
    residual = T - e
    line = np.linalg.lstsq(sm.add_constant(X), signal, rcond=None)[0]
    return {
        "One effect for all": np.full(len(X_new), result.theta),
        "S-learner": with_ - without,
        "T-learner": arm1.predict(X_new) - arm0.predict(X_new),
        "X-learner": chance * imputed0.predict(X_new) + (1 - chance) * imputed1.predict(X_new),
        "DR-learner": fit(X, signal).predict(X_new),
        "R-learner": fit(X, (Y - mean) / residual, residual**2).predict(X_new),
        "Line through the AIPW signal": sm.add_constant(X_new) @ line,
    }


def main() -> None:
    rows, lines = [], []
    for design, effect in DESIGNS.items():
        for seed in range(DATASETS):
            rng = np.random.default_rng(seed)
            d = CROSS_SECTION[design](ROWS, rng)
            X_new = rng.normal(size=d.X.shape)
            for recipe, estimate in effect_functions(d, X_new).items():
                error = np.sqrt(np.mean((estimate - effect(X_new)) ** 2))
                rows.append((design, recipe, error, estimate.std()))
            if design == "varying effect":
                for name, learner in LEARNERS.items():
                    _, signal = interactive(d, learner)
                    line = sm.OLS(signal, sm.add_constant(d.X[:, 0])).fit(cov_type="HC1")
                    slope, se = line.params[1], line.bse[1]
                    lines.append((name, slope, se, abs(slope - 1) < 1.96 * se))

    print(f"=== {ROWS} rows, {DATASETS} datasets: mean error, and spread of the estimates ===")
    table = pd.DataFrame(rows, columns=["design", "recipe", "error", "spread"])
    print(table.groupby(["design", "recipe"], sort=False).mean().unstack(0).round(2).to_string())
    print("The true spread is 1 with the varying effect and 0 with the constant one.")

    print("\n=== Varying effect: slope in x0 of a line through the AIPW signal; it is 1 ===")
    table = pd.DataFrame(lines, columns=["learner", "mean slope", "mean se", "coverage"])
    print(table.groupby("learner", sort=False).mean().round(2).to_string())


if __name__ == "__main__":
    main()
