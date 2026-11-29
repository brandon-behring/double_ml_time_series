"""Checks behind the corrections of issue #65 (Appendix A, Chapters 1, 3 and 10).

Each section prints what a corrected sentence of the manuscript rests on. The last section
reads the numbers that Chapter 1 quotes from these sections out of both editions
(``chapters/chapter_01.tex`` and its web port) and compares them with what the sections
compute. It also compares the listing's printed output in both editions with the snapshot
``chapter_01_propensity_listing.txt``. The script exits with status 1, and names each
difference, when one of them differs.

Run (a few seconds, one process), after run_listing.py has written the snapshot:
    OMP_NUM_THREADS=1 venv/bin/python -B docs/audits/2026-11-28_errata_65/checks.py > docs/audits/2026-11-28_errata_65/checks.txt
"""

import math
import os
import re
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TEX = ROOT / "chapters" / "chapter_01.tex"
MDX = ROOT / "web" / "src" / "content" / "chapters" / "chapter01-fwl-potential-outcomes.mdx"
SNAPSHOT = HERE / "chapter_01_propensity_listing.txt"
LISTING_MARKER = "Generate propensity score with overlap"


def ipw_and_naive(x: np.ndarray, t: np.ndarray, y: np.ndarray) -> tuple[float, float, np.ndarray]:
    """The listing's estimators: the naive difference and IPW with a fitted logistic propensity."""
    e_hat = LogisticRegression(penalty=None, max_iter=1000).fit(x, t).predict_proba(x)[:, 1]
    naive = y[t == 1].mean() - y[t == 0].mean()
    ipw = (t * y / e_hat).mean() - ((1 - t) * y / (1 - e_hat)).mean()
    return naive, ipw, e_hat


def chapter_1_listing_over_seeds(replications: int = 500) -> dict[str, str]:
    """Chapter 1's propensity listing over many seeds: is the IPW error of one run bias?"""
    print("1. Chapter 1, the propensity listing's design, true ATE 3")
    # The listing's own draws, in its order (legacy generator, seed 42), through the estimator
    # used below: this ties the 500 samples to the listing's printed output.
    np.random.seed(42)
    n = 500
    x = np.random.randn(n, 3)
    e_true = 1 / (1 + np.exp(-(x[:, 0] + 0.5 * x[:, 1])))
    t = np.random.binomial(1, e_true)
    y = x[:, 0] + x[:, 1] ** 2 + np.random.randn(n) + 3 * t
    naive_42, ipw_42, e_hat = ipw_and_naive(x, t, y)
    w_control = 1 / (1 - e_hat[t == 0])
    n_control = int((1 - t).sum())
    ess_control = round(w_control.sum() ** 2 / (w_control**2).sum())
    print(f"   the listing's draws (np.random.seed(42)), this estimator: naive {naive_42:.3f}, "
          f"IPW {ipw_42:.3f}; the {n} true propensities lie from {e_true.min():.3f} to "
          f"{e_true.max():.3f}; control effective size {ess_control}/{n_control}")  # fmt: skip
    kish = math.sqrt(n_control / ess_control)
    print(f"   Kish's factor for the standard error of the weighted control mean (fixed weights, "
          f"outcomes unrelated to them): sqrt({n_control}/{ess_control}) = {kish:.2f}")  # fmt: skip

    naive, ipw = [], []
    for seed in range(replications):
        rng = np.random.default_rng(seed)
        x = rng.standard_normal((n, 3))
        e_true_s = 1 / (1 + np.exp(-(x[:, 0] + 0.5 * x[:, 1])))
        t_s = rng.binomial(1, e_true_s)
        y0 = x[:, 0] + x[:, 1] ** 2 + rng.standard_normal(n)
        d_naive, d_ipw, _ = ipw_and_naive(x, t_s, y0 + 3 * t_s)
        naive.append(d_naive)
        ipw.append(d_ipw)
    print(f"   {replications} samples of 500: naive mean {np.mean(naive):.3f} (sd {np.std(naive):.3f}); "
          f"IPW mean {np.mean(ipw):.3f} (sd {np.std(ipw):.3f})")  # fmt: skip
    mc_se = np.std(ipw, ddof=1) / math.sqrt(replications)
    low, high = np.mean(ipw) - 3 - 1.96 * mc_se, np.mean(ipw) - 3 + 1.96 * mc_se
    bound = math.ceil(max(abs(low), abs(high)) * 100) / 100
    print(f"   Monte Carlo standard error of the IPW mean {mc_se:.3f}: 95% interval of its bias "
          f"[{low:+.3f}, {high:+.3f}], within +-{bound:.2f}")  # fmt: skip
    return {
        "naive, seed 42": f"{naive_42:.3f}",
        "IPW, seed 42": f"{ipw_42:.3f}",
        "error of the naive estimate, seed 42": f"{naive_42 - 3:+.3f}",
        "error of the IPW estimate, seed 42": f"{ipw_42 - 3:+.3f}",
        "units in the listing's sample": f"{n}",
        "smallest true propensity of the sample": f"{e_true.min():.3f}",
        "largest true propensity of the sample": f"{e_true.max():.3f}",
        "lower bound below the smallest": f"{math.floor(e_true.min() * 100) / 100:.2f}",
        "upper bound above the largest": f"{math.ceil(e_true.max() * 100) / 100:.2f}",
        "controls, seed 42": f"{n_control}",
        "control effective size, seed 42": f"{ess_control}",
        "Kish's standard-error factor": f"{kish:.2f}",
        "samples": f"{replications}",
        "IPW mean over the samples": f"{np.mean(ipw):.3f}",
        "IPW sd over the samples": f"{np.std(ipw):.3f}",
        "naive mean over the samples": f"{np.mean(naive):.3f}",
        "naive sd over the samples": f"{np.std(naive):.3f}",
        "Monte Carlo SE of the IPW mean": f"{mc_se:.3f}",
        "95% bound of the IPW bias": f"{bound:.2f}",
    }


def chapter_1_variance_theorem() -> dict[str, str]:
    """The theorem as printed, and as restated for the linear residual."""
    rng = np.random.default_rng(0)
    n = 200_000
    x = rng.standard_normal(n)
    print("2. Chapter 1, variance of the residualized treatment")
    # (a) T = X**2: uncorrelated with X, yet the conditional-mean residual is zero.
    t = x**2
    corr = np.corrcoef(t, x)[0, 1]
    print(f"   T = X^2: corr(T, X) = {corr:+.4f} (R^2 = {corr**2:.1e}); Var(T) = {t.var():.3f}; "
          f"Var(T - E[T|X]) = {np.var(t - x**2):.3f}")  # fmt: skip
    design = np.column_stack([np.ones(n), x])
    linear = t - design @ np.linalg.lstsq(design, t, rcond=None)[0]
    print(f"            linear residual M_X T: Var = {linear.var():.3f}, smaller than Var(T) by "
          f"{t.var() - linear.var():.1e} = Var_n(T) corr^2 = {t.var() * corr**2:.1e}, the variance "
          f"the fit explains (the sample covariance is not zero: the strict case of the theorem)")  # fmt: skip
    # The equality case: x paired with -x makes the sample covariance of x**2 with x zero.
    paired = np.concatenate([x[: n // 2], -x[: n // 2]])
    t_paired = paired**2
    design_paired = np.column_stack([np.ones(n), paired])
    resid_paired = (
        t_paired - design_paired @ np.linalg.lstsq(design_paired, t_paired, rcond=None)[0]
    )
    cov_paired = np.mean((t_paired - t_paired.mean()) * (paired - paired.mean()))
    equal = abs(cov_paired) < 1e-12 and abs(t_paired.var() - resid_paired.var()) < 1e-12
    print(f"            paired sample (x, -x), T = x^2: sample covariance and Var_n(T) - Var_n(M_X T) "
          f"both below 1e-12: {equal} (the equality case of the theorem)")  # fmt: skip
    nodes, weights = np.polynomial.hermite_e.hermegauss(20)
    moment = lambda k: float(np.sum(weights * nodes**k) / math.sqrt(2 * math.pi))  # noqa: E731
    var_x2 = moment(4) - moment(2) ** 2
    print(f"            population, X standard normal: Var(X^2) = E[X^4] - E[X^2]^2 = {var_x2:.6f} "
          f"(Gauss-Hermite quadrature, exact for these moments)")  # fmt: skip
    # (b) T = |X| * eps: E[T | X] = 0, so the residual variance equals Var(T), yet T depends on X.
    eps = rng.standard_normal(n)
    t = np.abs(x) * eps
    print(f"   T = |X| eps: E[T|X] = 0, so Var(T - E[T|X]) = Var(T) = {t.var():.3f}; "
          f"corr(T^2, X^2) = {np.corrcoef(t**2, x**2)[0, 1]:+.3f} (T is not independent of X)")  # fmt: skip
    # (c) the sample identity with an intercept: Var_n(T) = Var_n(P_X T) + Var_n(M_X T)
    t = 0.7 * x + rng.standard_normal(n)
    fitted = design @ np.linalg.lstsq(design, t, rcond=None)[0]
    gap = t.var() - (fitted.var() + (t - fitted).var())
    print(
        f"   T = 0.7 X + noise: |Var_n(T) - Var_n(P_X T) - Var_n(M_X T)| below 1e-12: {abs(gap) < 1e-12}"
    )
    return {
        "Var(X^2), X standard normal": f"{var_x2:.0f}"
        if abs(var_x2 - round(var_x2)) < 1e-9
        else f"{var_x2:.6f}"
    }


def appendix_a_scores() -> None:
    """Sensitivity of the old score and of AIPW to an error in the propensity.

    With the true pooled regression, the old score's conditional expectation is
    ``tau * e0 * (1 - e0) / (e * (1 - e))``: it moves in the first order with the propensity
    ``e`` wherever the effect is not zero and the true propensity ``e0`` is not one half; where
    ``e0`` is one half it moves with ``delta**2`` (the factor is ``1 / (1 - 4 delta**2)``). A
    varying effect is not needed. The nuisances below are the true ones, with the propensity
    off by ``delta`` and clipped to [0.01, 0.99]; the table counts the rows that the clip
    changes. With the true outcome regressions the AIPW expectation does not depend on
    ``delta`` at all (its error is the product of the outcome and the propensity errors, and
    the first is zero): its column moves only by the noise that the weights carry.
    """
    rng = np.random.default_rng(1)
    n = 2_000_000
    x = rng.standard_normal(n)
    noise = rng.standard_normal(n)
    designs = {
        "constant effect 1, propensity 0.7": (np.ones(n), np.full(n, 0.7)),
        "effect 1 + x, propensity expit(0.5 + x)": (1.0 + x, 1 / (1 + np.exp(-(0.5 + x)))),
        "effect 1 + x, propensity 0.5": (1.0 + x, np.full(n, 0.5)),
    }
    print(
        "3. Appendix A, the score's sensitivity to a propensity error delta (true ATE 1 in each design)"
    )
    for label, (tau, e0) in designs.items():
        t = rng.binomial(1, e0)
        mu0 = x
        y = mu0 + tau * t + noise
        pooled = mu0 + tau * e0  # E[Y | X]
        print(f"   {label} (one sample of {n:,})")
        print(
            "   delta | old score (pooled E[Y|X]) | its expectation by the formula | AIPW    | rows clipped"
        )
        for delta in (0.0, 0.02, 0.04, 0.08):
            clipped = int(np.count_nonzero((e0 + delta < 0.01) | (e0 + delta > 0.99)))
            e = np.clip(e0 + delta, 0.01, 0.99)
            old = np.mean((y - pooled) * (t - e) / (e * (1 - e)))
            formula = np.mean(tau * e0 * (1 - e0) / (e * (1 - e)))
            aipw = np.mean(tau + t * (y - mu0 - tau) / e - (1 - t) * (y - mu0) / (1 - e))
            print(f"   {delta:5.2f} | {old:+.4f}                   | {formula:+.4f}"
                  f"                        | {aipw:+.4f} | {clipped:,}")  # fmt: skip
            if delta == 0.0 and clipped:
                print(f"           (at delta 0, {clipped:,} true propensities lie outside [0.01, 0.99]: "
                      f"this row uses the clipped propensity, not the true one)")  # fmt: skip
    print(f"   exact, constant effect 1 and propensity 0.7 read as 0.74: "
          f"0.21 / (0.74 * 0.26) = {0.21 / (0.74 * 0.26):.4f}")  # fmt: skip


def package_defaults() -> None:
    """Two facts of the package that Chapters 3 and 10 state, shown by calling it."""
    os.environ.setdefault("DML_N_JOBS", "1")
    from dml_ts import double_ml
    from dml_ts.dml._utils import get_nuisance_model
    from dml_ts.production.causal_monitor import CausalMonitor

    print("4. Package defaults that Chapters 3 and 10 state")
    rng = np.random.default_rng(0)
    x = rng.standard_normal((300, 3))
    t = x[:, 0] + rng.standard_normal(300)
    y = 2 * t + x[:, 1] + rng.standard_normal(300)
    default = double_ml(y, t, x, n_folds=2, random_state=42).theta
    forest = double_ml(y, t, x, n_folds=2, random_state=42, model="random_forest").theta
    learner = get_nuisance_model("random_forest", random_state=42)
    print(f"   double_ml with no model and with model='random_forest': the same estimate {default == forest} "
          f"({default:.4f}); that learner is {type(learner).__name__}(max_depth={learner.max_depth}, "
          f"n_estimators={learner.n_estimators}, min_samples_leaf={learner.min_samples_leaf})")  # fmt: skip
    monitor = CausalMonitor()
    levels = []
    for current in (0.801, 0.799):
        result = monitor.check_nuisance_degradation(0.90, current, r2_outcome_baseline=1.0)
        levels.append(f"outcome R^2 {current} (a fall of {1 - current:.1%}) -> {result.level.name}")
    print(
        f"   CausalMonitor().check_nuisance_degradation against an outcome R^2 baseline of 1.0: {'; '.join(levels)}"
    )


def _flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def compare_with_chapter(computed: dict[str, str]) -> list[str]:
    """Read the numbers that Chapter 1 quotes from sections 1 and 2 out of both editions."""
    editions = {"tex": _flat(TEX), "mdx": _flat(MDX)}
    open_math, close_math = r"(?:\\\(|\$)", r"(?:\\\)|\$)"
    quotes = [  # (what is computed, a pattern whose one group is the number the chapter quotes)
        ("naive, seed 42", r"\\hat\{\\text\{ATE\}\} = (\d\.\d+)" + close_math + r" vs\. true"),
        ("IPW, seed 42", r"weighting gives " + open_math + r"\\hat\{\\text\{ATE\}\} = (\d\.\d+)"),
        (
            "error of the naive estimate, seed 42",
            rf"vs\. true \$?3\.0\$?, an error of {open_math}([+-]\d\.\d+)",
        ),
        (
            "error of the IPW estimate, seed 42",
            rf"weighting gives {open_math}\\hat\{{\\text\{{ATE\}}\}} = \d\.\d+{close_math}, an error of "
            rf"{open_math}([+-]\d\.\d+)",
        ),
        ("units in the listing's sample", r"[Aa]ll (\d+) sampled units"),
        ("lower bound below the smallest", r"(\d\.\d+) < e\(X\) < \d\.\d+"),
        ("upper bound above the largest", r"\d\.\d+ < e\(X\) < (\d\.\d+)"),
        ("smallest true propensity of the sample", r"whose extremes are (\d\.\d+) and \d\.\d+"),
        ("largest true propensity of the sample", r"whose extremes are \d\.\d+ and (\d\.\d+)"),
        ("samples", r"over (\d+) fresh samples of this design"),
        ("IPW mean over the samples", r"the IPW estimate averages (\d\.\d+)"),
        ("Monte Carlo SE of the IPW mean", r"Monte Carlo standard error of (\d\.\d+)"),
        ("95% bound of the IPW bias", rf"its bias lies within {open_math}\\pm (\d\.\d+)"),
        ("IPW sd over the samples", r"Its standard deviation over those samples is (\d\.\d+)"),
        ("naive mean over the samples", r"The naive difference averages (\d\.\d+)"),
        ("samples", r"Over the (\d+) fresh samples quoted after the listing"),
        ("IPW sd over the samples", r"that estimate has a standard deviation of (\d\.\d+)"),
        ("naive sd over the samples", r"against (\d\.\d+) for the naive difference"),
        ("controls, seed 42", r"\\sqrt\{(\d+) ?/ ?\d+\} \\approx"),
        ("control effective size, seed 42", r"\\sqrt\{\d+ ?/ ?(\d+)\} \\approx"),
        ("Kish's standard-error factor", r"\\sqrt\{\d+ ?/ ?\d+\} \\approx (\d\.\d+)"),
        ("Var(X^2), X standard normal", r"not \$\\Var\(T\) = (\d+)\$"),
    ]
    differences = []
    print("5. Chapter 1's quoted numbers (both editions) against sections 1 and 2")
    for what, pattern in quotes:
        found = {}
        for name, text in editions.items():
            hits = re.findall(pattern, text)
            found[name] = hits[0] if len(hits) == 1 else f"<{len(hits)} matches>"
        ok = all(value == computed[what] for value in found.values())
        print(f"   {what}: computed {computed[what]}; tex {found['tex']}, mdx {found['mdx']}: "
              f"{'OK' if ok else 'DIFFERS'}")  # fmt: skip
        if not ok:
            differences.append(
                f"{what}: computed {computed[what]}, tex {found['tex']}, mdx {found['mdx']}"
            )
    # The listing's printed output in both editions against the snapshot of its run.
    raw_tex, raw_mdx = TEX.read_text(encoding="utf-8"), MDX.read_text(encoding="utf-8")
    marker = re.escape(LISTING_MARKER)
    blocks = {
        "tex": re.findall(marker + r".*?\\end\{minted\}\s*\\textbf\{Expected output\}:\s*"
                          r"\\begin\{verbatim\}\n(.*?)\\end\{verbatim\}", raw_tex, re.S),
        "mdx": re.findall(marker + r".*?```\s*\*\*Expected output\*\*:\s*```\n(.*?)```", raw_mdx, re.S),
    }  # fmt: skip
    snapshot = SNAPSHOT.read_text(encoding="utf-8").strip()
    for name, hits in blocks.items():
        ok = len(hits) == 1 and hits[0].strip() == snapshot
        print(
            f"   the listing's expected output in the {name} edition equals {SNAPSHOT.name}: {ok}"
        )
        if not ok:
            differences.append(
                f"expected output in the {name} edition: {len(hits)} blocks, equal: {ok}"
            )
    for what, line in (
        ("naive, seed 42", "Naive (ignore confounding)"),
        ("IPW, seed 42", "IPW (logistic e(X))"),
    ):
        printed = re.findall(re.escape(line) + r": (\d\.\d+)", snapshot)
        ok = printed == [computed[what]]
        print(f"   {SNAPSHOT.name}, '{line}': {printed}; this script's estimator on the same draws "
              f"{computed[what]}: {'OK' if ok else 'DIFFERS'}")  # fmt: skip
        if not ok:
            differences.append(f"snapshot {line}: {printed}, computed {computed[what]}")
    return differences


if __name__ == "__main__":
    computed = chapter_1_listing_over_seeds()
    computed |= chapter_1_variance_theorem()
    appendix_a_scores()
    package_defaults()
    differences = compare_with_chapter(computed)
    if differences:
        print(
            f"{len(differences)} quoted numbers differ from what this script computes:",
            file=sys.stderr,
        )
        for difference in differences:
            print(f"  {difference}", file=sys.stderr)
        sys.exit(1)
