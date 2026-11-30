"""Three limits of PanelDML that no cell of the frozen protocol can show.

Every cell of the protocol has one control, and its two-way cell adds the period effect to
that control. These checks vary what the protocol holds fixed. They back statements in the
docstring of ``PanelDML``, in ``ASSUMPTIONS.md`` and in the CHANGELOG; they are not part of
the study's verdict.

1. A period effect that is in the treatment and the outcome and NOT in the control.
2. The cubic dictionary of ``basis_within`` as the number of controls grows.
3. The package's named ``lasso`` (a penalty of 0.1 in the units of its target) when the
   outcome and the treatment are both rescaled.

Run (a few minutes, one process):
    venv/bin/python docs/audits/2026-11-28_paneldml_study/supplementary_checks.py
"""

import warnings
from math import comb

import numpy as np
from sklearn.linear_model import LinearRegression

from dml_ts.dml import PanelDML
from dml_ts.dml._utils import get_nuisance_model

SLOPE = 2.0


def summarize(fits):
    theta = np.array([f.theta for f in fits])
    covered = np.mean([f.ci_lower <= SLOPE <= f.ci_upper for f in fits])
    mean_se = np.mean([f.se for f in fits])
    return f"{theta.mean():.4f} | {theta.std(ddof=1):.4f} | {mean_se:.4f} | {covered:.3f}"


def period_effect_panel(seed, n_units=60, n_dates=6, scale=3.0):
    rng = np.random.default_rng(seed)
    unit = np.repeat(np.arange(n_units), n_dates)
    date = np.tile(np.arange(n_dates), n_units)
    alpha = rng.normal(size=n_units)[unit]
    period = scale * rng.normal(size=n_dates)[date]
    x = rng.normal(size=(unit.size, 1))
    t = alpha + period + 0.5 * x[:, 0] + rng.normal(size=unit.size)
    y = SLOPE * t + alpha + 2.0 * period + x[:, 0] + rng.normal(size=unit.size)
    return y, t, x, unit, date


def protocol_panel(seed, n_units, cell, extra_controls=0, n_dates=6):
    """The protocol's base generator, with controls that enter nothing added beside X."""
    rng = np.random.default_rng(seed)
    unit = np.repeat(np.arange(n_units), n_dates)
    date = np.tile(np.arange(n_dates), n_units)
    alpha = rng.normal(size=n_units)
    mu = 1.2 * alpha + rng.normal(scale=0.5, size=n_units)
    x = mu[unit] + rng.normal(size=unit.size)
    g = x if cell == "linear" else x**2
    t = alpha[unit] + 0.8 * g + rng.normal(size=unit.size)
    y = SLOPE * t + alpha[unit] + g + rng.normal(size=unit.size)
    controls = np.column_stack([x, rng.normal(size=(unit.size, extra_controls))])
    return y, t, controls, unit, date


def main() -> None:
    warnings.simplefilter("ignore")

    print("1. A period effect (sd 3) in T and Y that is not in X; 60 units, 6 periods, slope 2")
    print(
        "nuisance         | effects    | learner           | reps | mean   | sd     | mean SE | coverage"
    )
    learners = [("ols", LinearRegression(), 40), ("ridge", "ridge", 40),
                ("gradient_boosting", "gradient_boosting", 40), ("random_forest", "random_forest", 12)]  # fmt: skip
    for nuisance in ("basis_within", "cre", "first_difference"):
        for effects in ("twoway", "individual"):
            for name, learner, reps in learners:
                if nuisance == "basis_within" and name in ("gradient_boosting", "random_forest"):
                    continue  # refused: not linear
                if effects == "individual" and name != "ols":
                    continue  # one row is enough to show what leaving the effect in does
                # Since the decision of 2026-11-29 the package's forest and boosting are
                # refused by name under "cre" and "first_difference". As objects with the
                # seed the name would have been given, they are the same learners.
                by_name = isinstance(learner, str) and name != "ridge"
                fits = [
                    PanelDML(
                        nuisance=nuisance,
                        fixed_effects=effects,
                        model_y=get_nuisance_model(learner, random_state=r) if by_name else learner,
                        model_t=get_nuisance_model(learner, random_state=r) if by_name else learner,
                        n_folds=4,
                        random_state=r,
                    ).fit(*period_effect_panel(r))
                    for r in range(reps)
                ]
                print(
                    f"{nuisance:16s} | {effects:10s} | {name:17s} | {reps:4d} | {summarize(fits)}"
                )

    print()
    print("2. The cubic dictionary and the number of controls; protocol linear cell, 80 units,")
    print("   named ridge, 30 replications. Controls beyond the first enter nothing.")
    print("controls | dictionary columns | nuisance     | mean   | sd     | mean SE | coverage")
    for extra in (0, 4, 8, 11):
        p = 1 + extra
        for nuisance in ("basis_within", "cre"):
            fits = [
                PanelDML(nuisance=nuisance, model_y="ridge", model_t="ridge", n_folds=4,
                         random_state=r).fit(*protocol_panel(r, 80, "linear", extra))
                for r in range(30)
            ]  # fmt: skip
            columns = comb(p + 3, 3) - 1 if nuisance == "basis_within" else 2 * p
            print(f"{p:8d} | {columns:18d} | {nuisance:12s} | {summarize(fits)}")

    print()
    print("3. Named lasso and named ridge under basis_within when Y and T are both multiplied")
    print(
        "   by a constant (the slope stays 2); protocol quadratic cell, 80 units, 30 replications."
    )
    print("learner | Y and T multiplied by | mean   | sd     | mean SE | coverage")
    for learner in ("ridge", "lasso"):
        for factor in (1.0, 0.1, 0.01):
            fits = []
            for r in range(30):
                y, t, x, unit, date = protocol_panel(r, 80, "quadratic")
                fits.append(
                    PanelDML(nuisance="basis_within", model_y=learner, model_t=learner,
                             n_folds=4, random_state=r).fit(factor * y, factor * t, x, unit, date)
                )  # fmt: skip
            print(f"{learner:7s} | {factor:21g} | {summarize(fits)}")


if __name__ == "__main__":
    main()
