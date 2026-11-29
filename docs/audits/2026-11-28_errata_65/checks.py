"""Checks behind the corrections of issue #65 (Appendix A, Chapters 1 and 3).

Each section prints what a corrected sentence of the manuscript rests on.

Run (about a minute, one process):
    venv/bin/python docs/audits/2026-11-28_errata_65/checks.py
"""

import numpy as np
from sklearn.base import clone
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import KFold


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


class AIPW:
    """Appendix A's reference estimator as corrected: the cross-fitted AIPW score."""

    def __init__(self, propensity_model, outcome_model, n_folds=5):
        self.prop_model = propensity_model
        self.out_model = outcome_model
        self.n_folds = n_folds

    def fit(self, X, T, Y, e_shift=0.0):
        cv = KFold(n_splits=self.n_folds, shuffle=True, random_state=0)
        e_hat, mu1, mu0 = (np.zeros(len(T)) for _ in range(3))
        for train, test in cv.split(X):
            self.prop_model.fit(X[train], T[train])
            e_hat[test] = self.prop_model.predict_proba(X[test])[:, 1]
            treated, control = train[T[train] == 1], train[T[train] == 0]
            mu1[test] = clone(self.out_model).fit(X[treated], Y[treated]).predict(X[test])
            mu0[test] = clone(self.out_model).fit(X[control], Y[control]).predict(X[test])
        e = np.clip(e_hat + e_shift, 0.01, 0.99)
        psi = mu1 - mu0 + T * (Y - mu1) / e - (1 - T) * (Y - mu0) / (1 - e)
        self.ate_ = np.mean(psi)
        self.se_ = np.std(psi) / np.sqrt(len(T))
        return self


def appendix_a_scores() -> None:
    """Sensitivity of the old score and of AIPW to an error in the propensity.

    The effect is heterogeneous and the propensity is not one half, the case in which the
    old score is not orthogonal. The nuisances are the true ones, perturbed in the
    propensity by ``delta``: an orthogonal score moves with ``delta**2``, the old one with
    ``delta``.
    """
    rng = np.random.default_rng(1)
    n = 2_000_000
    x = rng.standard_normal(n)
    e0 = 1 / (1 + np.exp(-(0.5 + x)))
    t = rng.binomial(1, e0)
    tau = 1.0 + x
    mu0 = x
    y = mu0 + tau * t + rng.standard_normal(n)
    pooled = mu0 + tau * e0  # E[Y | X]
    print("3. Appendix A, the score's sensitivity to a propensity error delta (true ATE 1)")
    print("   delta | old score (pooled E[Y|X])   | AIPW")
    for delta in (0.0, 0.02, 0.04, 0.08):
        e = np.clip(e0 + delta, 0.01, 0.99)
        old = np.mean((y - pooled) * (t - e) / (e * (1 - e)))
        aipw = np.mean(mu0 + tau - mu0 + t * (y - mu0 - tau) / e - (1 - t) * (y - mu0) / (1 - e))
        print(f"   {delta:5.2f} | {old:+.4f}                     | {aipw:+.4f}")
    # The corrected class runs, on a sample with estimated nuisances.
    m = 4000
    X = x[:m, None]
    fit = AIPW(LogisticRegression(), LinearRegression()).fit(X, t[:m], y[:m])
    print(f"   The corrected class on 4,000 rows: ate_ = {fit.ate_:.3f}, se_ = {fit.se_:.3f}")


if __name__ == "__main__":
    chapter_1_listing_over_seeds()
    chapter_1_variance_theorem()
    appendix_a_scores()
