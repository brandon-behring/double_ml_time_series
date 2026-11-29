"""Why the intervals of Experiment 3.3 cover less than 95%: the learner's bias, design by design.

The corrected listing of Chapter 3 (``chapter_03_experiment_3_3.txt``) gives a coverage of 77%
to 82% with ``double_ml``'s default learner. The generator draws new coefficients for every
seed, so its 100 datasets come from 100 designs. This script repeats the listing with the
estimates kept seed by seed, and separates what is spread within a design from what differs
between designs:

1. the listing's 100 datasets at every fold count, default forest and ridge, with the
   comparisons between fold counts made on the same datasets (paired);
2. three designs held fixed (the seeds whose forest estimate at K = 5 was lowest, highest and
   closest to the true effect), with 40 fresh datasets drawn from each.

Run (one thread, about fifteen minutes):
    DML_N_JOBS=1 venv/bin/python docs/audits/2026-11-28_errata_65/experiment_3_3_diagnosis.py
"""

import numpy as np
from scipy import stats

from dml_ts import double_ml
from dml_ts.validation.dgp_generator import DGPGenerator

N, P, EFFECT = 1000, 5, 2.0
N_SIMULATIONS = 100
FOLDS = (2, 3, 5, 10)
FRESH = 40
HEADER = "| mean error |   SD   | mean SE | SE/SD | coverage | mean error / its SE"


def generator(seed: int) -> DGPGenerator:
    return DGPGenerator(n=N, p=P, true_effect=EFFECT, confounding_strength=1.0, random_state=seed)


def fit(y, t, x, learner: str, folds: int = 5) -> tuple[float, float, bool]:
    result = double_ml(y, t, x, n_folds=folds, model=learner, random_state=42)
    return result.theta, result.se, bool(result.ci_lower <= EFFECT <= result.ci_upper)


def summary(label: str, theta, se, covered) -> None:
    estimates = np.asarray(theta)
    mean_error = estimates.mean() - EFFECT
    sd = estimates.std()
    print(
        f"{label:36s} | {mean_error:+.4f} | {sd:.4f} |  {np.mean(se):.4f} | {np.mean(se) / sd:.3f} | "
        f"  {np.mean(covered):4.0%}   | {mean_error / (estimates.std(ddof=1) / np.sqrt(len(estimates))):+6.1f}"
    )


def paired(theta: dict[int, np.ndarray], covered: dict[int, np.ndarray], a: int, b: int) -> None:
    """Fold counts a and b on the same datasets: mean error, spread and coverage."""
    difference = theta[a] - theta[b]
    paired_se = difference.std(ddof=1) / np.sqrt(len(difference))
    # Pitman-Morgan: equal variances of two paired samples <=> their sum and difference are uncorrelated.
    r, p_spread = stats.pearsonr(theta[a] + theta[b], theta[a] - theta[b])
    only_a = int(np.sum(covered[a] & ~covered[b]))
    only_b = int(np.sum(~covered[a] & covered[b]))
    p_coverage = stats.binomtest(only_a, only_a + only_b, 0.5).pvalue if only_a + only_b else 1.0
    print(
        f"   K={a} against K={b}: mean error differs by {difference.mean():+.4f} (paired SE {paired_se:.4f}); "
        f"equal spread p = {p_spread:.4f}; covered at one only: {only_a} and {only_b} (exact p = {p_coverage:.3f})"
    )


def coefficients(seed: int) -> tuple[np.ndarray, np.ndarray]:
    """The treatment and outcome coefficients the generator draws for a seed.

    They are read by replaying the generator's draws in its order (controls, treatment
    coefficients, treatment uniforms, outcome coefficients, noise), and the replay is checked
    against the generator's own data, exactly.
    """
    rng = np.random.RandomState(seed)
    x = rng.randn(N, P)
    beta = rng.randn(P)
    uniforms = rng.rand(N)
    gamma = rng.randn(P)
    noise = rng.randn(N)
    t = (uniforms < 1 / (1 + np.exp(-(x @ beta)))).astype(int)
    y = EFFECT * t + x @ gamma + noise
    data = generator(seed).generate()
    same = np.array_equal(x, data.X) and np.array_equal(t, data.T)
    if not (same and np.allclose(y, data.Y, rtol=0, atol=1e-12)):
        raise AssertionError(f"the replay of seed {seed} does not reproduce the generator's data")
    return beta, gamma


def main() -> None:
    print(
        f"1. The listing's {N_SIMULATIONS} datasets (one design each), n={N}, p={P}, true effect {EFFECT:g}"
    )
    print(f"{'learner, folds':36s} {HEADER}")
    theta: dict[str, dict[int, np.ndarray]] = {}
    covered: dict[str, dict[int, np.ndarray]] = {}
    for learner in ("random_forest", "ridge"):
        theta[learner], covered[learner] = {}, {}
        for folds in FOLDS:
            rows = []
            for seed in range(N_SIMULATIONS):
                data = generator(seed).generate()
                rows.append(fit(data.Y, data.T, data.X, learner, folds))
            estimates, errors, inside = (np.array(column) for column in zip(*rows, strict=True))
            theta[learner][folds], covered[learner][folds] = estimates, inside.astype(bool)
            summary(f"{learner}, K={folds}", estimates, errors, inside)
    print("   The fold counts on the same datasets, default forest:")
    for a, b in ((2, 10), (2, 5), (5, 10)):
        paired(theta["random_forest"], covered["random_forest"], a, b)

    forest_error = theta["random_forest"][5] - EFFECT
    lowest, highest = int(np.argmin(forest_error)), int(np.argmax(forest_error))
    nearest = int(np.argmin(np.abs(forest_error)))
    print(f"\n2. Three designs held fixed, {FRESH} fresh datasets from each, K=5")
    print(
        "   (the seeds whose forest estimate at K=5 was lowest, highest, and closest to the true effect)"
    )
    print(f"{'design, learner':36s} {HEADER}")
    for seed in (lowest, highest, nearest):
        beta, gamma = coefficients(seed)
        results: dict[str, list[tuple[float, float, bool]]] = {"random_forest": [], "ridge": []}
        for draw in range(FRESH):
            rng = np.random.default_rng([20261128, seed, draw])
            x = rng.standard_normal((N, P))
            t = (rng.random(N) < 1 / (1 + np.exp(-(x @ beta)))).astype(int)
            y = EFFECT * t + x @ gamma + rng.standard_normal(N)
            for learner, rows in results.items():
                rows.append(fit(y, t, x, learner))
        for learner, rows in results.items():
            estimates, errors, inside = (np.array(column) for column in zip(*rows, strict=True))
            summary(
                f"seed {seed} ({forest_error[seed]:+.3f} above), {learner}",
                estimates,
                errors,
                inside,
            )


if __name__ == "__main__":
    main()
