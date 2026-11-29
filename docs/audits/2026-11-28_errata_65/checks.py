"""Checks behind the corrections of issue #65 (Appendix A, Chapters 1 and 3).

Each section prints what a corrected sentence of the manuscript rests on.

Run (about a minute, one process):
    venv/bin/python docs/audits/2026-11-28_errata_65/checks.py
"""

import numpy as np
from sklearn.linear_model import LogisticRegression


def chapter_1_listing_over_seeds(replications: int = 500) -> None:
    """Chapter 1's propensity listing over many seeds: is the IPW error of one run bias?"""
    naive, ipw = [], []
    for seed in range(replications):
        rng = np.random.default_rng(seed)
        n = 500
        x = rng.standard_normal((n, 3))
        e_true = 1 / (1 + np.exp(-(x[:, 0] + 0.5 * x[:, 1])))
        t = rng.binomial(1, e_true)
        y0 = x[:, 0] + x[:, 1] ** 2 + rng.standard_normal(n)
        y = y0 + 3 * t
        e_hat = LogisticRegression(penalty=None, max_iter=1000).fit(x, t).predict_proba(x)[:, 1]
        naive.append(y[t == 1].mean() - y[t == 0].mean())
        ipw.append((t * y / e_hat).mean() - ((1 - t) * y / (1 - e_hat)).mean())
    print("1. Chapter 1, the propensity listing's design, true ATE 3")
    print(f"   {replications} samples of 500: naive mean {np.mean(naive):.3f} (sd {np.std(naive):.3f}); "
          f"IPW mean {np.mean(ipw):.3f} (sd {np.std(ipw):.3f})")  # fmt: skip


def chapter_1_variance_theorem() -> None:
    """The theorem as printed, and as restated for the linear residual."""
    rng = np.random.default_rng(0)
    n = 200_000
    x = rng.standard_normal(n)
    print("2. Chapter 1, variance of the residualized treatment")
    # (a) T = X**2: uncorrelated with X, yet the conditional-mean residual is zero.
    t = x**2
    print(f"   T = X^2: corr(T, X) = {np.corrcoef(t, x)[0, 1]:+.4f}; Var(T) = {t.var():.3f}; "
          f"Var(T - E[T|X]) = {np.var(t - x**2):.3f}")  # fmt: skip
    design = np.column_stack([np.ones(n), x])
    linear = t - design @ np.linalg.lstsq(design, t, rcond=None)[0]
    print(f"            linear residual M_X T: Var = {linear.var():.3f} (equal to Var(T) up to "
          f"{abs(linear.var() - t.var()):.1e}, as the restated theorem says)")  # fmt: skip
    # (b) T = |X| * eps: E[T | X] = 0, so the residual variance equals Var(T), yet T depends on X.
    eps = rng.standard_normal(n)
    t = np.abs(x) * eps
    print(f"   T = |X| eps: E[T|X] = 0, so Var(T - E[T|X]) = Var(T) = {t.var():.3f}; "
          f"corr(T^2, X^2) = {np.corrcoef(t**2, x**2)[0, 1]:+.3f} (T is not independent of X)")  # fmt: skip
    # (c) the sample identity with an intercept: Var_n(T) = Var_n(P_X T) + Var_n(M_X T)
    t = 0.7 * x + rng.standard_normal(n)
    fitted = design @ np.linalg.lstsq(design, t, rcond=None)[0]
    gap = t.var() - (fitted.var() + (t - fitted).var())
    print(f"   T = 0.7 X + noise: Var_n(T) - Var_n(P_X T) - Var_n(M_X T) = {gap:.1e}")


def appendix_a_scores() -> None:
    """Sensitivity of the old score and of AIPW to an error in the propensity.

    With the true pooled regression, the old score's conditional expectation is
    ``tau * e0 * (1 - e0) / (e * (1 - e))``: it moves in the first order with the propensity
    ``e`` wherever the effect is not zero and the true propensity ``e0`` is not one half. A
    varying effect is not needed. The nuisances below are the true ones, with the propensity
    off by ``delta``: an orthogonal score moves with ``delta**2``, the old one with ``delta``.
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
        print("   delta | old score (pooled E[Y|X]) | its expectation by the formula | AIPW")
        for delta in (0.0, 0.02, 0.04, 0.08):
            e = np.clip(e0 + delta, 0.01, 0.99)
            old = np.mean((y - pooled) * (t - e) / (e * (1 - e)))
            formula = np.mean(tau * e0 * (1 - e0) / (e * (1 - e)))
            aipw = np.mean(tau + t * (y - mu0 - tau) / e - (1 - t) * (y - mu0) / (1 - e))
            print(f"   {delta:5.2f} | {old:+.4f}                   | {formula:+.4f}"
                  f"                        | {aipw:+.4f}")  # fmt: skip
    print(f"   exact, constant effect 1 and propensity 0.7 read as 0.74: "
          f"0.21 / (0.74 * 0.26) = {0.21 / (0.74 * 0.26):.4f}")  # fmt: skip


if __name__ == "__main__":
    chapter_1_listing_over_seeds()
    chapter_1_variance_theorem()
    appendix_a_scores()
