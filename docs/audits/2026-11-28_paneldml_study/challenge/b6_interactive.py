"""Part B.6 - why every candidate fails the interactive cell: bias that does not shrink with N.

Interactive cell (protocol 2):  T = alpha_i X + e_T,  Y = 2 T + alpha_i X + e_Y.
The confounder alpha_i * X_it is a unit-specific SLOPE, not g(X_it) + (unit constant).

(1) population limits, by formula and by one very large panel, of an estimator that knows the
    best possible nuisance functions of the controls alone, through each candidate's transform;
(2) the package's candidates themselves at N = 160, 1000, 4000, 16000 units (my data, my seeds);
(3) the same numbers in the stored draws.
PYTHONPATH must point at export-branch-fdae411.
"""
import os
import warnings

import numpy as np
import pandas as pd

from common import ST, proto_gen

warnings.simplefilter("ignore")
import dml_ts  # noqa: E402

assert os.path.realpath(dml_ts.__file__).startswith(f"{ST}/export-branch-fdae411/"), dml_ts.__file__
from sklearn.linear_model import LassoCV, RidgeCV  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import PolynomialFeatures, StandardScaler  # noqa: E402

from dml_ts.dml import PanelDML  # noqa: E402

M = 6
# ---- (1a) formulas.  alpha ~ N(0,1), mu = 1.2 alpha + N(0,.25), X_it = mu + N(0,1)
var_mu = 1.44 + 0.25
v_cre = 1 - 1.44 / (var_mu + 1 / M)       # Var(alpha | X_i1..X_i6) = Var(alpha | Xbar_i)
v_fd = 1 - 1.44 / (var_mu + 1 / 2)        # Var(alpha | X_it, X_i,t-1)
print("(1a) limits by formula, bias = v / (1 + v) with v = Var(alpha_i | what the learner sees):")
print(f"     CRE  (learner sees X_it and the unit mean): v = {v_cre:.4f}, limit of theta_hat - 2 = {v_cre / (1 + v_cre):+.4f}")
print(f"     FD   (learner sees X_it and X_i,t-1):       v = {v_fd:.4f}, limit of theta_hat - 2 = {v_fd / (1 + v_fd):+.4f}")

# ---- (1b) one very large panel; the exact conditional means of T and Y given the controls
rng = np.random.default_rng(20261128)
N = 400_000
p = proto_gen("interactive", N, rng)
X = p["x"][:, 0].reshape(N, M); T = p["t"].reshape(N, M); Y = p["y"].reshape(N, M)
xbar = X.mean(1, keepdims=True)
c = 1.2 / (var_mu + 1 / M)
m_cre = c * xbar * X                      # E[T | X_i.] = E[alpha | Xbar] X_it ;  E[Y | X_i.] = 3 * that
tr = (T - m_cre) - (T - m_cre).mean(1, keepdims=True)
yr = (Y - 3 * m_cre) - (Y - 3 * m_cre).mean(1, keepdims=True)
print(f"(1b) N = {N} units, exact E[.|controls] as nuisances:")
print(f"     CRE transform:  theta_hat - 2 = {np.sum(tr * yr) / np.sum(tr * tr) - 2:+.4f}")
c2 = 1.2 / (var_mu + 0.5)
a_hat = c2 * (X[:, 1:] + X[:, :-1]) / 2
dX = X[:, 1:] - X[:, :-1]
trd = (T[:, 1:] - T[:, :-1]) - a_hat * dX
yrd = (Y[:, 1:] - Y[:, :-1]) - 3 * a_hat * dX
print(f"     FD transform:   theta_hat - 2 = {np.sum(trd * yrd) / np.sum(trd * trd) - 2:+.4f}")
# basis_within: OLS on the within-transformed cubic dictionary (the limit of any linear fit on it)
B = np.stack([X, X**2, X**3], axis=2)
Bw = (B - B.mean(1, keepdims=True)).reshape(-1, 3)
Tw = (T - T.mean(1, keepdims=True)).ravel(); Yw = (Y - Y.mean(1, keepdims=True)).ravel()
rt = Tw - Bw @ np.linalg.lstsq(Bw, Tw, rcond=None)[0]
ry = Yw - Bw @ np.linalg.lstsq(Bw, Yw, rcond=None)[0]
print(f"     within transform, cubic dictionary by OLS: theta_hat - 2 = {np.sum(rt * ry) / np.sum(rt * rt) - 2:+.4f}")
# the true-nuisance arm of the harness is GIVEN alpha_i * X_it:
print(f"     harness oracle (m0 = alpha_i X_it):         theta_hat - 2 = {np.sum((T - p['alpha'][:, None] * X) * (Y - 3 * p['alpha'][:, None] * X)) / np.sum((T - p['alpha'][:, None] * X) ** 2) - 2:+.4f}")
# a method that fits a slope per unit (not one of the candidates): within-unit regression on X
Xw = X - X.mean(1, keepdims=True)
bT = (Xw * T).sum(1, keepdims=True) / (Xw * Xw).sum(1, keepdims=True)
bY = (Xw * Y).sum(1, keepdims=True) / (Xw * Xw).sum(1, keepdims=True)
rT = (T - T.mean(1, keepdims=True)) - bT * Xw; rY = (Y - Y.mean(1, keepdims=True)) - bY * Xw
print(f"     unit-specific slopes on X (outside A, B, C): theta_hat - 2 = {np.sum(rT * rY) / np.sum(rT * rT) - 2:+.4f}")


# ---- (2) the package's candidates as N grows
def learner(arm, name):
    final = RidgeCV(alphas=np.logspace(-3, 3, 13)) if name == "ridge" else LassoCV(cv=5, n_alphas=50, max_iter=10_000, random_state=0)
    return final if arm == "A" else make_pipeline(StandardScaler(), PolynomialFeatures(degree=3, include_bias=False), final)


print("\n(2) PanelDML of the candidate package on interactive panels of growing size (4 panels each): mean of theta_hat - 2 [min, max], mean se")
NU = {"A": "basis_within", "B": "cre", "C": "first_difference"}
for arm, name in [("A", "ridge"), ("B", "lasso"), ("C", "lasso")]:
    for n_units in (160, 1000, 4000, 16000):
        est, ses = [], []
        for k in range(4):
            q = proto_gen("interactive", n_units, np.random.default_rng([77, n_units, k]))
            fit = PanelDML(nuisance=NU[arm], fixed_effects="individual", inference="unit_cluster", model_y=learner(arm, name),
                           model_t=learner(arm, name), n_folds=4, random_state=k).fit(q["y"], q["t"], q["x"], q["unit"], q["date"])
            est.append(fit.theta - 2); ses.append(fit.se)
        print(f"     {arm}:{name:5s} N={n_units:6d}: {np.mean(est):+.4f} [{min(est):+.4f}, {max(est):+.4f}]  se {np.mean(ses):.4f}", flush=True)

# ---- (3) the stored draws
d = pd.read_csv(f"{ST}/run1/draws.csv.gz", keep_default_na=False, na_values=[""], dtype={"error": str})
s = d[(d.cell == "interactive")].groupby(["units", "arm", "learner"]).agg(bias=("theta", lambda v: v.mean() - 2), sd=("theta", "std"), mean_se=("se", "mean"), covered=("covered", "sum"))
s["bias_mcse"] = s.sd / np.sqrt(1000)
print("\n(3) interactive cell in the stored draws:")
print(s.round(4).to_string())
