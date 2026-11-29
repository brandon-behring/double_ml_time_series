"""Runs Appendix A's Python listing of the DML estimator exactly as it is printed, and checks it.

The listing is read from the .tex file (the Python block that defines ``class DoubleML``) and
executed in an empty namespace; every other Python block of the appendix is compiled. The
script prints what the listing returns and exits non-zero if it does not behave as the
appendix says:

1. a sample with a heterogeneous effect of mean 1 and a propensity that is not one half;
2. Y = T (effect 1), true propensity 0.7, a classifier that says p for every row, and correct
   outcome regressions (the arm means). The listing's AIPW score is 1 for every row. The old
   pooled score of the appendix's text, (Y - m)(T - e) / (e (1 - e)), computed here on the
   listing's folds with the same classifier and a pooled mean, has expectation
   0.21 / (p (1 - p)): 1.09 at p = 0.74, and 1 at p = 0.7 and at p = 0.3 = 1 - 0.7;
3. a correct constant propensity e0 and outcome regressions off by +0.5 in both arms: the
   listing's estimate moves by -0.5 e0 / q + 0.5 (1 - e0) / (1 - q), with q the propensity
   clipped to [0.01, 0.99], which is 0 where e0 lies in that interval;
4. the inputs (a column outcome, a DataFrame), the propensity model cloned in each fold, and a
   training fold without treated rows.

Run (from the repository root; the .tex path is optional):
    venv/bin/python docs/audits/2026-11-28_errata_65/appendix_a_python.py [chapters/appendix_a.tex]
"""

import re
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import sklearn
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin, clone
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import KFold

PYTHON_BLOCK = r"\\begin\{minted\}(?:\[[^\]]*\])?\{python\}\n(.*?)\\end\{minted\}"
FAILURES: list[str] = []


def check(ok: bool, what: str) -> None:
    print(f"   [{'ok' if ok else 'FAIL'}] {what}")
    if not ok:
        FAILURES.append(what)


class ConstantPropensity(ClassifierMixin, BaseEstimator):
    """A classifier that says P(T = 1) = p for every row, whatever it is fitted on."""

    def __init__(self, p: float = 0.5) -> None:
        self.p = p

    def fit(self, X: Any, y: Any) -> "ConstantPropensity":
        self.classes_ = np.array([0, 1])
        return self

    def predict_proba(self, X: Any) -> np.ndarray:
        return np.column_stack([np.full(len(X), 1 - self.p), np.full(len(X), self.p)])


class ShiftedMean(RegressorMixin, BaseEstimator):
    """A regressor that predicts its training mean plus a fixed error."""

    def __init__(self, shift: float = 0.0) -> None:
        self.shift = shift

    def fit(self, X: Any, y: Any) -> "ShiftedMean":
        self.value_ = float(np.mean(y)) + self.shift
        return self

    def predict(self, X: Any) -> np.ndarray:
        return np.full(len(X), self.value_)


def old_score(prop_model: Any, X: np.ndarray, T: np.ndarray, Y: np.ndarray) -> float:
    """The appendix's pooled score on the listing's folds: (Y - m)(T - e) / (e (1 - e))."""
    e_hat, m_hat = np.zeros(len(T)), np.zeros(len(T))
    for train, test in KFold(n_splits=5, shuffle=True, random_state=0).split(X):
        e_hat[test] = clone(prop_model).fit(X[train], T[train]).predict_proba(X[test])[:, 1]
        m_hat[test] = DummyRegressor().fit(X[train], Y[train]).predict(X[test])
    return float(np.mean((Y - m_hat) * (T - e_hat) / (e_hat * (1 - e_hat))))


def main(tex_path: Path) -> None:
    blocks = re.findall(PYTHON_BLOCK, tex_path.read_text(encoding="utf-8"), re.S)
    print("0. the appendix's Python blocks")
    for i, block in enumerate(blocks, start=1):
        compile(block, f"appendix_a.tex: Python block {i}", "exec")  # raises on a syntax error
    print(f"   all {len(blocks)} Python blocks compile")
    hits = [block for block in blocks if "class DoubleML" in block]
    if len(hits) != 1:
        raise SystemExit(f"{len(hits)} Python listings define class DoubleML; need exactly one")
    namespace: dict[str, Any] = {}
    exec(compile(hits[0], "appendix_a.tex: DML estimator (Python)", "exec"), namespace)
    DoubleML = namespace["DoubleML"]
    print(f"   numpy {np.__version__}, scikit-learn {sklearn.__version__}")

    rng = np.random.default_rng(1)
    n = 4000
    x = rng.standard_normal(n)
    t = rng.binomial(1, 1 / (1 + np.exp(-(0.5 + x))))
    y = x + (1 + x) * t + rng.standard_normal(n)
    fit = DoubleML(LogisticRegression(), LinearRegression()).fit(x[:, None], t, y)
    print(
        "1. Appendix A's Python listing as printed, logistic and linear regressions: "
        f"ate_ = {fit.ate_:.3f}, se_ = {fit.se_:.3f} (true ATE 1)"
    )
    check(abs(fit.ate_ - 1) < 3 * fit.se_, "the estimate is within 3 standard errors of 1")

    rng = np.random.default_rng(7)
    n_big = 400_000
    X = rng.standard_normal((n_big, 1))
    T = rng.binomial(1, 0.7, n_big)
    Y = T.astype(float)
    print(
        f"2. Y = T (effect 1), true propensity 0.7, n = {n_big:,}, a classifier that says p "
        "for every row, outcome regressions = the arm means"
    )
    print("   p    | listing (AIPW): ate_, se_ | old pooled score | 0.21 / (p (1 - p))")
    for p in (0.70, 0.74, 0.30):
        fit = DoubleML(ConstantPropensity(p), DummyRegressor()).fit(X, T, Y)
        old = old_score(ConstantPropensity(p), X, T, Y)
        expected = 0.21 / (p * (1 - p))
        print(
            f"   {p:.2f} | {fit.ate_:.6f}, {fit.se_:.1e}        | {old:.4f}           "
            f"| {expected:.4f}"
        )
        check(
            abs(fit.ate_ - 1) < 1e-12 and fit.se_ < 1e-12,
            f"p = {p:.2f}: the listing gives 1 with standard error 0",
        )
        check(
            abs(old - expected) < 0.01,
            f"p = {p:.2f}: the old score is within 0.01 of {expected:.4f}",
        )

    print(
        "3. Y = T, a correct constant propensity e0, outcome regressions off by +0.5 in both arms"
    )
    print("   e0    | listing: ate_ - 1 | by the formula with the clip | without the clip")
    for e0, tolerance in ((0.3, 0.02), (0.005, 0.05)):
        T = rng.binomial(1, e0, n_big)
        Y = T.astype(float)
        fit = DoubleML(ConstantPropensity(e0), ShiftedMean(0.5)).fit(X, T, Y)
        q = min(max(e0, 0.01), 0.99)
        clipped = -0.5 * e0 / q + 0.5 * (1 - e0) / (1 - q)
        # the displayed score with the same nuisances (mu1 = 1.5, mu0 = 0.5, e = e0), unclipped
        unclipped = float(np.mean(1 - 0.5 * T / e0 + 0.5 * (1 - T) / (1 - e0))) - 1
        print(f"   {e0:<5} | {fit.ate_ - 1:+.4f}           | {clipped:+.4f}                      | {unclipped:+.4f}")  # fmt: skip
        check(
            abs(fit.ate_ - 1 - clipped) < tolerance,
            f"e0 = {e0}: the listing moves as the clipped score does ({clipped:+.4f})",
        )

    print("4. inputs, the propensity model, and a training fold without treated rows")
    base = DoubleML(LogisticRegression(), LinearRegression()).fit(x[:, None], t, y).ate_
    column = DoubleML(LogisticRegression(), LinearRegression()).fit(x[:, None], t, y[:, None])
    frame = DoubleML(LogisticRegression(), LinearRegression()).fit(
        pd.DataFrame({"x": x}), pd.Series(t), pd.Series(y)
    )
    print(f"   Y of shape (n, 1): ate_ = {column.ate_:.4f}; X a DataFrame: ate_ = {frame.ate_:.4f}")
    check(abs(column.ate_ - base) < 1e-12, "a column outcome gives the same estimate as a 1-D one")
    check(abs(frame.ate_ - base) < 1e-12, "a DataFrame and Series give the same estimate as arrays")
    caller = LogisticRegression()
    DoubleML(caller, LinearRegression()).fit(x[:, None], t, y)
    check(
        not hasattr(caller, "coef_"),
        "the caller's propensity model is not fitted: each fold fits a clone",
    )
    first_test = next(KFold(n_splits=5, shuffle=True, random_state=0).split(np.zeros((10, 1))))[1]
    t10 = np.zeros(10, dtype=int)
    t10[first_test] = 1
    try:
        DoubleML(LogisticRegression(), LinearRegression()).fit(np.arange(10.0)[:, None], t10, t10)
        message = "no error"
    except ValueError as exc:
        message = f"ValueError: {exc}"
    print(f"   treated rows {first_test.tolist()}, the first test fold: {message}")
    check(
        message == "ValueError: a training fold lacks a treatment arm",
        "the listing refuses a training fold without treated rows, naming the cause",
    )

    if FAILURES:
        print(f"{len(FAILURES)} check(s) failed")
        sys.exit(1)
    print("all checks passed")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("chapters/appendix_a.tex"))
