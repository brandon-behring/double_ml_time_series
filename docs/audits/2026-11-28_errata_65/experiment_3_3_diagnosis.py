"""Why the intervals of Experiment 3.3 cover less than 95%: the learner's bias, design by design.

The corrected listing of Chapter 3 (``chapter_03_experiment_3_3.txt``) gives a coverage of 77%
to 82% with ``double_ml``'s default learner. The generator draws new coefficients for every
seed, so its 100 datasets come from 100 designs. This script repeats the listing with the
estimates kept seed by seed, and separates what is spread within a design from what differs
between designs:

1. the listing's 100 datasets at every fold count, with the default learner (``double_ml``
   called without ``model``, as the listing calls it; checked to be the random forest) and with
   ridge, and the six pairs of fold counts compared on the same datasets (paired);
2. three designs held fixed, with 40 fresh datasets drawn from each. They are chosen by their
   estimate (the seeds whose default estimate at K = 5 was lowest, highest and closest to the
   true effect), so they are extreme cases and not a sample of the designs;
3. twenty designs taken in seed order (seeds 0 to 19, not chosen by their estimate), each with
   one fresh dataset beside the listing's, default learner at every fold count. Two independent
   datasets of one design separate the spread between designs from the spread within a design.

Run (one thread, about seventeen minutes):
    DML_N_JOBS=1 venv/bin/python docs/audits/2026-11-28_errata_65/experiment_3_3_diagnosis.py
A tiny run that checks the script and not the experiment (3 datasets, 3 designs, 3 fresh draws):
    EXPERIMENT_3_3_TINY=1 DML_N_JOBS=1 venv/bin/python docs/audits/2026-11-28_errata_65/experiment_3_3_diagnosis.py
"""

import os
from itertools import combinations

import numpy as np
from scipy import stats

from dml_ts import double_ml
from dml_ts.validation.dgp_generator import DGPGenerator

TINY = os.environ.get("EXPERIMENT_3_3_TINY") == "1"
N, P, EFFECT = 1000, 5, 2.0
N_SIMULATIONS = 3 if TINY else 100
FOLDS = (2, 3, 5, 10)
FRESH = 3 if TINY else 40
DESIGNS = 3 if TINY else 20
BOOTSTRAP = 2000
# None: double_ml is called without `model`, as the listing calls it.
LEARNERS: dict[str, str | None] = {"default": None, "ridge": "ridge"}
HEADER = "| mean error |   SD   | mean SE | SE/SD |     coverage     | mean error / its SE"


def generator(seed: int) -> DGPGenerator:
    return DGPGenerator(n=N, p=P, true_effect=EFFECT, confounding_strength=1.0, random_state=seed)


def fit(y, t, x, model: str | None, folds: int = 5) -> tuple[float, float, bool]:
    options = {} if model is None else {"model": model}
    result = double_ml(y, t, x, n_folds=folds, random_state=42, **options)
    return result.theta, result.se, bool(result.ci_lower <= EFFECT <= result.ci_upper)


def summary(label: str, theta, se, covered) -> None:
    estimates = np.asarray(theta)
    inside = np.asarray(covered, dtype=bool)
    mean_error = estimates.mean() - EFFECT
    sd = estimates.std()
    count = f"{int(inside.sum())}/{len(inside)}"
    print(
        f"{label:36s} | {mean_error:+.4f} | {sd:.4f} |  {np.mean(se):.4f} | {np.mean(se) / sd:.3f} | "
        f"{count:>7s} = {inside.mean():6.1%} | "
        f"{mean_error / (estimates.std(ddof=1) / np.sqrt(len(estimates))):+6.1f}"
    )


def paired(theta: dict[int, np.ndarray], covered: dict[int, np.ndarray], a: int, b: int) -> None:
    """Fold counts a and b on the same datasets: mean error and coverage."""
    difference = theta[a] - theta[b]
    paired_se = difference.std(ddof=1) / np.sqrt(len(difference))
    only_a = int(np.sum(covered[a] & ~covered[b]))
    only_b = int(np.sum(~covered[a] & covered[b]))
    p_coverage = stats.binomtest(only_a, only_a + only_b, 0.5).pvalue if only_a + only_b else 1.0
    print(
        f"   K={a} against K={b}: mean error differs by {difference.mean():+.4f} (paired SE {paired_se:.4f}, "
        f"{difference.mean() / paired_se:+.1f} SE); covered at one only: {only_a} and {only_b} "
        f"(exact p = {p_coverage:.3f})"
    )


def decomposition(first: np.ndarray, second: np.ndarray) -> tuple[float, float]:
    """Errors of two independent datasets of each design: variance between and within designs."""
    between = float(np.cov(first, second, ddof=1)[0, 1])
    within = float(np.var(first - second, ddof=1) / 2)
    return between, within


def root(variance: float) -> str:
    return f"{np.sqrt(variance):.4f}" if variance > 0 else "  <0  "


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


def fresh_dataset(beta: np.ndarray, gamma: np.ndarray, rng: np.random.Generator):
    x = rng.standard_normal((N, P))
    t = (rng.random(N) < 1 / (1 + np.exp(-(x @ beta)))).astype(int)
    y = EFFECT * t + x @ gamma + rng.standard_normal(N)
    return y, t, x


def main() -> None:
    if DESIGNS > N_SIMULATIONS:
        raise ValueError("section 3 needs the listing's estimates of its designs")
    print(
        f"1. The listing's {N_SIMULATIONS} datasets (one design each), n={N}, p={P}, true effect {EFFECT:g}"
    )
    print('   "default": double_ml called without `model`, as in the listing')
    print(f"{'learner, folds':36s} {HEADER}")
    theta: dict[str, dict[int, np.ndarray]] = {}
    se: dict[str, dict[int, np.ndarray]] = {}
    covered: dict[str, dict[int, np.ndarray]] = {}
    for name, model in LEARNERS.items():
        theta[name], se[name], covered[name] = {}, {}, {}
        for folds in FOLDS:
            rows = []
            for seed in range(N_SIMULATIONS):
                data = generator(seed).generate()
                rows.append(fit(data.Y, data.T, data.X, model, folds))
            estimates, errors, inside = (np.array(column) for column in zip(*rows, strict=True))
            theta[name][folds], se[name][folds] = estimates, errors
            covered[name][folds] = inside.astype(bool)
            summary(f"{name}, K={folds}", estimates, errors, inside)
    data = generator(0).generate()
    forest = fit(data.Y, data.T, data.X, "random_forest")
    if forest[:2] != (theta["default"][5][0], se["default"][5][0]):
        raise AssertionError("the default learner of double_ml does not give model='random_forest'")
    print(
        '   The default gives the same estimate and SE as model="random_forest" (seed 0, K=5): '
        "the default learner is the random forest."
    )
    print("   The six pairs of fold counts on the same datasets, default forest:")
    for a, b in combinations(FOLDS, 2):
        paired(theta["default"], covered["default"], a, b)

    forest_error = theta["default"][5] - EFFECT
    lowest, highest = int(np.argmin(forest_error)), int(np.argmax(forest_error))
    nearest = int(np.argmin(np.abs(forest_error)))
    print(f"\n2. Three designs held fixed, {FRESH} fresh datasets from each, K=5")
    print(
        "   (chosen by their estimate, so extreme cases and not a sample: the seeds whose default\n"
        "   estimate at K=5 was lowest, highest, and closest to the true effect)"
    )
    print(f"{'design, learner':36s} {HEADER}")
    for seed in (lowest, highest, nearest):
        beta, gamma = coefficients(seed)
        results: dict[str, list[tuple[float, float, bool]]] = {name: [] for name in LEARNERS}
        for draw in range(FRESH):
            y, t, x = fresh_dataset(beta, gamma, np.random.default_rng([20261128, seed, draw]))
            for name, rows in results.items():
                rows.append(fit(y, t, x, LEARNERS[name]))
        for name, rows in results.items():
            estimates, errors, inside = (np.array(column) for column in zip(*rows, strict=True))
            summary(
                f"seed {seed} ({forest_error[seed]:+.3f} above), {name}",
                estimates,
                errors,
                inside,
            )

    print(
        f"\n3. {DESIGNS} designs taken in seed order (seeds 0 to {DESIGNS - 1}, not chosen by their estimate),"
        " default forest:\n"
        "   the listing's dataset and one fresh dataset of each design. Between designs: the SD of the\n"
        "   design's mean error (root of the covariance of the two errors). Within a design: the SD of\n"
        "   an estimate around that mean (root of half the variance of the difference of the two)."
    )
    second: dict[int, list[tuple[float, float, bool]]] = {folds: [] for folds in FOLDS}
    for seed in range(DESIGNS):
        beta, gamma = coefficients(seed)
        y, t, x = fresh_dataset(beta, gamma, np.random.default_rng([20261129, seed, 0]))
        for folds in FOLDS:
            second[folds].append(fit(y, t, x, None, folds))
    errors_1: dict[int, np.ndarray] = {}
    errors_2: dict[int, np.ndarray] = {}
    for folds in FOLDS:
        e1 = theta["default"][folds][:DESIGNS] - EFFECT
        s1 = se["default"][folds][:DESIGNS]
        c1 = covered["default"][folds][:DESIGNS]
        estimates, errors, inside = (
            np.array(column) for column in zip(*second[folds], strict=True)
        )
        e2, s2, c2 = estimates - EFFECT, errors, inside.astype(bool)
        errors_1[folds], errors_2[folds] = e1, e2
        between, within = decomposition(e1, e2)
        agree = int(np.sum(np.abs(e1 - e2) <= 1.96 * np.sqrt(s1**2 + s2**2)))
        print(
            f"   K={folds:<2d}: SD between designs {root(between)}, within a design {root(within)}; "
            f"mean SE {np.mean(np.concatenate([s1, s2])):.4f}; correlation of the two errors "
            f"{np.corrcoef(e1, e2)[0, 1]:+.3f}; the two estimates differ by less than 1.96 SE of their "
            f"difference in {agree}/{DESIGNS} designs; covered {int(c1.sum() + c2.sum())}/{2 * DESIGNS}"
        )
    low, high = FOLDS[0], FOLDS[-1]

    def fall(index: np.ndarray) -> np.ndarray:
        at_low = decomposition(errors_1[low][index], errors_2[low][index])
        at_high = decomposition(errors_1[high][index], errors_2[high][index])
        return np.subtract(at_low, at_high)

    point = fall(np.arange(DESIGNS))
    resamples = np.random.default_rng(20261129).integers(0, DESIGNS, size=(BOOTSTRAP, DESIGNS))
    boot = np.array([fall(index) for index in resamples])
    lower, upper = np.percentile(boot, [2.5, 97.5], axis=0)
    print(
        f"   K={low} minus K={high}, bootstrap over the {DESIGNS} designs ({BOOTSTRAP} resamples, 95% interval):\n"
        f"      variance between designs {point[0]:+.5f} [{lower[0]:+.5f}, {upper[0]:+.5f}]; "
        f"variance within a design {point[1]:+.5f} [{lower[1]:+.5f}, {upper[1]:+.5f}]\n"
        f"      for comparison, the variance of the listing's {N_SIMULATIONS} default estimates falls by "
        f"{theta['default'][low].var() - theta['default'][high].var():+.5f}"
    )


if __name__ == "__main__":
    main()
