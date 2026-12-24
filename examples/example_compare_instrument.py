"""A hidden confounder and an instrument: regression, two-stage least squares, and DML.

An instrument moves the treatment and, given the controls, reaches the outcome only through it. The
effect of the treatment is then the effect of the instrument on the outcome, divided by its effect
on the treatment. Both are ordinary DML effects, so two fits are enough, and the package has no
separate estimator for it. With two fits of ``double_ml`` the ratio is the estimator of the partially
linear model with an instrument. With two fits of ``double_ml_interactive`` and a 0/1 instrument it is
the average effect on the compliers, the units whose treatment follows the instrument.

The first table uses simulated data with an effect of 1. The hidden confounder biases every method
that does without the instrument. The instrument itself depends on the square of a control that also
moves the outcome, so a method that controls for linear terms only is wrong as well.

The second table asks what participation in a 401(k) plan does to a household's net financial assets
(Chernozhukov et al. 2018, section 6.2). People choose to participate, so participants differ in ways
that the data do not show. Eligibility, which the employer decides, serves as the instrument. The
paper reports $8,944 with a lasso and $11,764 with a forest for the compliers (Table 3, five folds,
medians over 100 partitions). The rows here use one partition.

Usage:
    venv/bin/python examples/example_compare_instrument.py
"""

from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.linear_model import LassoCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from dml_ts import double_ml
from dml_ts.dml import double_ml_interactive
from dml_ts.validation.classical_estimators import Estimate, ols_effect, product_terms
from dml_ts.validation.method_comparison import default_learners

EFFECT = 1.0
DATA = Path(__file__).resolve().parents[1] / "test" / "fixtures" / "401k_data.csv"
CONTROLS = "age inc educ fsize marr twoearn db pira hown".split()


def with_instrument(on_outcome, on_treatment) -> Estimate:
    """The effect of the treatment, from two DML fits of the instrument that share their folds."""
    effect = on_outcome.theta / on_treatment.theta
    scores = on_outcome.influence_scores - effect * on_treatment.influence_scores
    scores = scores / on_treatment.theta
    return Estimate(effect, scores.std() / np.sqrt(len(scores)))


def two_stage(Y: np.ndarray, T: np.ndarray, Z: np.ndarray, controls: np.ndarray) -> Estimate:
    """Two-stage least squares with one instrument, and its robust standard error."""
    design = np.column_stack([np.ones(len(Y)), controls])
    y, t, z = (v - design @ np.linalg.lstsq(design, v, rcond=None)[0] for v in (Y, T, Z))
    effect = (z @ y) / (z @ t)
    return Estimate(effect, np.linalg.norm(z * (y - effect * t)) / abs(z @ t))


def draw(rng: np.random.Generator, n: int = 2000) -> tuple[np.ndarray, ...]:
    X = rng.normal(size=(n, 5))
    hidden = rng.normal(size=n)
    Z = X[:, 0] ** 2 + rng.normal(size=n)
    T = Z + X[:, 1] + hidden + rng.normal(size=n)
    Y = EFFECT * T + 2 * X[:, 0] ** 2 + X[:, 1] + hidden + rng.normal(size=n)
    return Y, T, Z, X


def compare(
    Y, T, Z, X, learners: dict[str, BaseEstimator], random_state: int = 42
) -> dict[str, Estimate]:
    """Every method on the same rows, by name."""
    rows = {
        "Regression, linear terms": ols_effect(Y, T, X),
        "Two-stage least squares, linear terms": two_stage(Y, T, Z, X),
        "Two-stage least squares, squares and products": two_stage(Y, T, Z, product_terms(X)),
    }
    for name, learner in learners.items():
        models = {"outcome_model": learner, "treatment_model": learner}
        fit = partial(double_ml, X=X, random_state=random_state, **models)
        direct = fit(Y, T)
        rows[f"DML without the instrument, {name}"] = Estimate(direct.theta, direct.se)
        rows[f"DML with the instrument, {name}"] = with_instrument(fit(Y, Z), fit(T, Z))
    return rows


def compliers(Y, T, Z, X, learner, random_state: int = 42) -> Estimate:
    """The average effect on the compliers of a 0/1 instrument."""
    models = {"outcome_model": learner.regressor, "propensity_model": learner.classifier}
    fit = partial(double_ml_interactive, X=X, random_state=random_state, **models)
    return with_instrument(fit(Y, Z), fit(T, Z))


def table(rows: dict[str, Estimate]) -> pd.DataFrame:
    lines = {name: [e.value, e.se] for name, e in rows.items()}
    return pd.DataFrame.from_dict(lines, orient="index", columns=["estimate", "se"])


def main() -> None:
    terms = [PolynomialFeatures(2), StandardScaler(), LassoCV(cv=5)]
    learners = {
        "lasso on squares and products": make_pipeline(*terms),
        "boosting": default_learners()["boosting"].regressor,
    }
    simulated = compare(*draw(np.random.default_rng(3)), learners)
    print(f"=== Simulated data, true effect {EFFECT:.0f} ===")
    print(table(simulated).round(3).to_string())

    data = pd.read_csv(DATA).astype(float)
    assets, participates, eligible = (data[c].to_numpy() for c in ("net_tfa", "p401", "e401"))
    X = data[CONTROLS].to_numpy()
    boosting = default_learners()["boosting"]
    rows = compare(assets, participates, eligible, X, {"boosting": boosting.regressor})
    rows["DML for the compliers, boosting"] = compliers(assets, participates, eligible, X, boosting)
    print("\n=== Effect of 401(k) participation on net financial assets, dollars ===")
    print(table(rows).map("{:,.0f}".format).to_string())


if __name__ == "__main__":
    main()
