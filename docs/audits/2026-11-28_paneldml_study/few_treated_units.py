"""How PanelDML's unit-clustered interval behaves when few units carry treatment variation.

A panel of 30 units and 10 periods, two controls, no unit effect and a true slope of 2. The
treatment varies in the first ``k`` units and is zero in the others. For k = 1, 5 and 30 and
each nuisance treatment, with ridge learners, 200 panels are drawn and fitted.

This is not a cell of the frozen protocol. It measures the limit that the docstring of
``PanelDML``, ``ASSUMPTIONS.md`` and the CHANGELOG state.

Run (about one minute, one process):
    venv/bin/python docs/audits/2026-11-28_paneldml_study/few_treated_units.py
"""

import warnings

import numpy as np

from dml_ts.dml import PanelDML

SEEDS = 200
UNITS, PERIODS, SLOPE = 30, 10, 2.0


def panel(treated_units: int, seed: int):
    rng = np.random.default_rng(seed)
    individual = np.repeat(np.arange(UNITS), PERIODS)
    period = np.tile(np.arange(PERIODS), UNITS)
    x = rng.standard_normal((UNITS * PERIODS, 2))
    treatment = np.where(individual < treated_units, rng.standard_normal(UNITS * PERIODS), 0.0)
    y = SLOPE * treatment + x[:, 1] + rng.standard_normal(UNITS * PERIODS)
    return y, treatment, x, individual, period


def main() -> None:
    warnings.simplefilter("ignore")
    print(f"{SEEDS} panels per row; {UNITS} units, {PERIODS} periods, slope {SLOPE}")
    print("units that vary | nuisance         | mean    | sd      | mean SE | coverage of 95%")
    for treated_units in (1, 5, 30):
        for nuisance in ("basis_within", "cre", "first_difference"):
            estimates, errors, covered = [], [], []
            for seed in range(SEEDS):
                fit = PanelDML(
                    nuisance=nuisance, model_y="ridge", model_t="ridge", random_state=seed
                ).fit(*panel(treated_units, seed))
                estimates.append(fit.theta)
                errors.append(fit.se)
                covered.append(fit.ci_lower <= SLOPE <= fit.ci_upper)
            print(
                f"{treated_units:15d} | {nuisance:16s} | {np.mean(estimates):.4f}  | "
                f"{np.std(estimates):.4f}  | {np.mean(errors):.4f}  | {np.mean(covered):.3f}"
            )


if __name__ == "__main__":
    main()
