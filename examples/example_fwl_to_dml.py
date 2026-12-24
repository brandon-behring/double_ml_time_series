"""From FWL to double machine learning, in three steps that each remove one error.

    1. FWL. Residualizing outcome and treatment on the controls by linear regression, and
       regressing one residual on the other, gives the coefficient of multiple regression. That
       is an identity, whatever the data are.
    2. A flexible learner in place of the linear regression (Robinson 1988 used kernels). It
       matters if what the linear terms leave out of the outcome is correlated with what they
       leave out of the treatment. A nonlinear outcome alone adds noise and no bias.
    3. Cross-fitting: every residual comes from a fit that has not seen its row. It matters if
       the learner can adapt to the noise of the rows it is fitted on, above all when there are
       many controls.

One dataset cannot show a bias, so every number below is an average over datasets with a known
effect of 1, with the standard error of that average.

Usage:
    venv/bin/python examples/example_fwl_to_dml.py
"""

import numpy as np
import pandas as pd

from dml_ts.dml import double_ml
from dml_ts.dml.fwl import fwl_estimate, fwl_vs_ols_comparison
from dml_ts.dml.robinson import robinson_estimator
from dml_ts.validation.comparison_designs import CROSS_SECTION, ComparisonData
from dml_ts.validation.method_comparison import default_learners

EFFECT, DATASETS = 1.0, 15
BOOSTING = default_learners()["boosting"].regressor


def nonlinear_outcome_only(n, rng):
    """The outcome is far from linear, but nothing nonlinear moves the treatment as well."""
    X = rng.normal(size=(n, 5))
    T = np.sin(X[:, 0]) + 0.5 * X[:, 1] + 0.5 * rng.normal(size=n)
    Y = EFFECT * T + np.cos(X[:, 0]) + X[:, 1] ** 2 + 0.5 * rng.normal(size=n)
    return ComparisonData(Y, T, X, EFFECT, EFFECT)


DESIGNS = {
    "linear confounding": (CROSS_SECTION["linear"], 1000),
    "nonlinear outcome only": (nonlinear_outcome_only, 1000),
    "two controls confound jointly": (CROSS_SECTION["interaction"], 1000),
    "250 controls, 500 rows": (CROSS_SECTION["many controls"], 500),
}


def estimates(d):
    """The estimates of the three steps."""
    held_out = double_ml(d.Y, d.T, d.X, outcome_model=BOOSTING, treatment_model=BOOSTING)
    return {
        "1 linear (FWL)": fwl_estimate(d.Y, d.T, d.X).theta,
        "2 boosting, in sample": robinson_estimator(d.Y, d.T, d.X, model=BOOSTING).theta,
        "3 boosting, cross-fitted (DML)": held_out.theta,
    }


def main() -> None:
    d = CROSS_SECTION["linear"](1000, np.random.default_rng(0))
    check = fwl_vs_ols_comparison(d.Y, d.T, d.X)
    print(f"FWL and multiple regression differ by {check['difference']:.0e}")

    rows = []
    for design, (draw, n) in DESIGNS.items():
        for seed in range(DATASETS):
            for step, theta in estimates(draw(n, np.random.default_rng(seed))).items():
                rows.append((design, step, theta - EFFECT))
    errors = pd.DataFrame(rows, columns=["design", "step", "error"])
    summary = errors.groupby(["design", "step"], sort=False)["error"].agg(["mean", "sem"])
    print(f"\nMean error over {DATASETS} datasets of each design, and its standard error")
    print(summary.round(2).to_string())


if __name__ == "__main__":
    main()
