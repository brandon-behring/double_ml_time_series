"""Why the intervals of Experiment 3.3 cover less than 95%: standard error against spread.

The corrected listing of Chapter 3 (``chapter_03_experiment_3_3.txt``) gives a coverage of 77%
to 82% with ``double_ml``'s default learner. This script repeats its 100 datasets at K = 5 and
prints, for the default forest and for ridge regression, the bias, the standard deviation of
the estimates, the mean standard error and the coverage, and how well each learner predicts
the treatment out of fold.

Run (one thread, about three minutes):
    DML_N_JOBS=1 venv/bin/python docs/audits/2026-11-28_errata_65/experiment_3_3_diagnosis.py
"""

import numpy as np

from dml_ts import double_ml
from dml_ts.validation.dgp_generator import DGPGenerator

N_SIMULATIONS = 100


def main() -> None:
    print(f"{N_SIMULATIONS} datasets, n=1000, p=5, true effect 2, K=5")
    print("learner        |   bias |     SD | mean SE | SE/SD | coverage | R2(T) | R2(Y)")
    for learner in ("random_forest", "ridge"):
        theta, se, covered, r2_t, r2_y = [], [], [], [], []
        for seed in range(N_SIMULATIONS):
            data = DGPGenerator(
                n=1000, p=5, true_effect=2.0, confounding_strength=1.0, random_state=seed
            ).generate()
            result = double_ml(data.Y, data.T, data.X, n_folds=5, model=learner, random_state=42)
            theta.append(result.theta)
            se.append(result.se)
            covered.append(result.ci_lower <= 2.0 <= result.ci_upper)
            r2_t.append(result.treatment_r2_cv)
            r2_y.append(result.outcome_r2_cv)
        sd = float(np.std(theta))
        print(
            f"{learner:14s} | {np.mean(theta) - 2.0:+.4f} | {sd:.4f} |  {np.mean(se):.4f} | "
            f"{np.mean(se) / sd:.3f} |   {np.mean(covered):4.0%}   | {np.mean(r2_t):.3f} | "
            f"{np.mean(r2_y):.3f}"
        )


if __name__ == "__main__":
    main()
