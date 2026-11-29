"""Smaller checks.  PYTHONPATH -> export-branch-fdae411.

(a) Two-way cell: what the true-nuisance arms would give if the truth held X and the unit
    effect only (the protocol's words) and not the period effect (what run.py does).
(b) Warnings that run.py silences (warnings.simplefilter("ignore") in worker): which, how many.
(c) Analytic false-alarm rate of validity check 1, from the measured true coverages.
"""
import json
import os
import warnings

import numpy as np
from scipy import stats

from common import ST, h2_draw, proto_gen, proto_seeds

import dml_ts  # noqa: E402

assert os.path.realpath(dml_ts.__file__).startswith(f"{ST}/export-branch-fdae411/"), dml_ts.__file__
from sklearn.linear_model import LassoCV, RidgeCV  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import PolynomialFeatures, StandardScaler  # noqa: E402

from dml_ts.dml import PanelDML  # noqa: E402
from dml_ts.dml._utils import get_nuisance_model  # noqa: E402

Z95 = 1.959963984540054
M = 6

# ---------------------------------------------------------------- (a)
print("(a) two-way cell, N=160, 400 panels: truth with and without the period effect")
rng = np.random.default_rng(909)
res = {k: [] for k in ("cre, lambda in truth", "cre, lambda not in truth", "fd, lambda in truth", "fd, lambda not in truth")}
for _ in range(400):
    p = proto_gen("twoway", 160, rng)
    N = 160
    y, t, lam = p["y"].reshape(N, M), p["t"].reshape(N, M), p["lam_row"].reshape(N, M)
    eT, eY = p["eT"].reshape(N, M), p["eY"].reshape(N, M)
    for with_lam in (True, False):
        m0 = t - eT - (0 if with_lam else lam)
        l0 = y - 2 * eT - eY - (0 if with_lam else 3 * lam)
        for tr_name in ("cre", "fd"):
            if tr_name == "cre":
                tr = (t - m0) - (t - m0).mean(1, keepdims=True)
                yr = (y - l0) - (y - l0).mean(1, keepdims=True)
            else:
                tr = np.diff(t - m0, axis=1)
                yr = np.diff(y - l0, axis=1)
            th = np.sum(tr * yr) / np.sum(tr * tr)
            s = (tr * (yr - th * tr)).sum(1)
            se = np.sqrt(N / (N - 1) * np.sum(s * s)) / np.sum(tr * tr)
            res[f"{tr_name}, lambda {'in' if with_lam else 'not in'} truth"].append((th, abs(th - 2) <= Z95 * se))
for k, v in res.items():
    v = np.array(v)
    print(f"    T:{k:26s}: mean theta_hat {v[:, 0].mean():.4f}, coverage {100 * v[:, 1].mean():.1f}%")


# ---------------------------------------------------------------- (b)
def learner(arm, name, seed):
    if name == "forest":
        return get_nuisance_model("random_forest", random_state=seed)
    if name == "boosting":
        return get_nuisance_model("gradient_boosting", random_state=seed)
    final = RidgeCV(alphas=np.logspace(-3, 3, 13)) if name == "ridge" else LassoCV(cv=5, n_alphas=50, max_iter=10_000, random_state=seed)
    return final if arm == "A" else make_pipeline(StandardScaler(), PolynomialFeatures(degree=3, include_bias=False), final)


print("\n(b) warnings raised inside PanelDML.fit on stored replications 0..9 (run.py ignores all warnings)")
NU = {"A": "basis_within", "B": "cre", "C": "first_difference"}
for cell, N in [("quadratic", 160), ("twoway", 80), ("twoway", 160), ("unbalanced", 160), ("few_units", 20), ("interactive", 80)]:
    for arm, name in [("A", "ridge"), ("A", "lasso"), ("B", "lasso"), ("C", "lasso")]:
        counts = {}
        fits_with = 0
        for r in range(10):
            d_ss, l_ss = proto_seeds(cell, N, r)
            p = h2_draw(cell, N, np.random.default_rng(d_ss))
            seed = int(l_ss.generate_state(1)[0])
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                PanelDML(nuisance=NU[arm], fixed_effects="twoway" if cell == "twoway" else "individual", inference="unit_cluster",
                         model_y=learner(arm, name, seed), model_t=learner(arm, name, seed), n_folds=4,
                         random_state=seed).fit(p["y"], p["t"], p["x"], p["unit"], p["date"])
            fits_with += bool(w)
            for x in w:
                counts[x.category.__name__] = counts.get(x.category.__name__, 0) + 1
        print(f"    {cell:11s} {N:3d} {arm}:{name:5s}: fits with any warning {fits_with}/10; warnings by category {counts or 'none'}")

# ---------------------------------------------------------------- (c)
print("\n(c) validity check 1 when everything is correct: P(some true-nuisance arm shows < 925/1000 in some gating cell)")
cov = {}
for tag in ("mc_N80", "mc_N160", "unbalanced_N160"):
    j = json.load(open(f"{ST}/challenge/b4_{tag}.json"))
    for r in j["results"]:
        cov[(tag, r["arm"])] = r["coverage"]
    print("   ", tag, {r["arm"]: round(100 * r["coverage"], 3) for r in j["results"]}, "| joint, from 1000-replication blocks:", {k: v for k, v in j["joint"].items() if k.startswith("P(")})
tail = lambda p: stats.binom.cdf(924, 1000, p)  # noqa: E731
checks = ([("individual N=80 within=cre", cov[("mc_N80", "cre")], 3), ("individual N=80 fd", cov[("mc_N80", "fd")], 3),
           ("individual N=160 within=cre", cov[("mc_N160", "cre")], 4), ("individual N=160 fd", cov[("mc_N160", "fd")], 4),
           ("twoway N=80 within", cov[("mc_N80", "tw_within")], 1), ("twoway N=80 cre", cov[("mc_N80", "cre")], 1), ("twoway N=80 fd", cov[("mc_N80", "fd")], 1),
           ("twoway N=160 within", cov[("mc_N160", "tw_within")], 1), ("twoway N=160 cre", cov[("mc_N160", "cre")], 1), ("twoway N=160 fd", cov[("mc_N160", "fd")], 1),
           ("unbalanced within=cre", cov[("unbalanced_N160", "within")], 1), ("unbalanced fd", cov[("unbalanced_N160", "fd")], 1)])
log_ok = 0.0
for name, pcov, mult in checks:
    q = tail(pcov)
    log_ok += mult * np.log1p(-q)
    print(f"    {name:28s} true coverage {100 * pcov:.2f}%: P(<= 924 of 1000) = {q:.4f}  x {mult} cell-size(s)")
print(f"    union over the 22 distinct statistics, treated as independent (an upper bound within a cell): {1 - np.exp(log_ok):.3f}")
print(f"    the one that missed, T:within in twoway-160: P(<= 924 of 1000 | {100 * cov[('mc_N160', 'tw_within')]:.2f}%) = {tail(cov[('mc_N160', 'tw_within')]):.4f}")
