"""Part A.4 / B.6 support - a candidate's true coverage in one cell, on fresh panels.

    b8_candidate_mc.py CELL N R ARM LEARNER [seed]     (PYTHONPATH -> export-branch-fdae411)

Panels come from my protocol generator (common.proto_gen) with my own seeds; the estimator
is PanelDML of the candidate package, called directly with the protocol's learners.
"""
import os
import sys
import time
import warnings

import numpy as np

from common import ST, proto_gen

warnings.simplefilter("ignore")
import dml_ts  # noqa: E402

assert os.path.realpath(dml_ts.__file__).startswith(f"{ST}/export-branch-fdae411/"), dml_ts.__file__
from sklearn.linear_model import LassoCV, RidgeCV  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import PolynomialFeatures, StandardScaler  # noqa: E402

from dml_ts.dml import PanelDML  # noqa: E402

cell, N, R, arm, name = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
seed0 = int(sys.argv[6]) if len(sys.argv) > 6 else 31337
NU = {"A": "basis_within", "B": "cre", "C": "first_difference"}
Z95 = 1.959963984540054


def learner(s):
    final = RidgeCV(alphas=np.logspace(-3, 3, 13)) if name == "ridge" else LassoCV(cv=5, n_alphas=50, max_iter=10_000, random_state=s)
    return final if arm == "A" else make_pipeline(StandardScaler(), PolynomialFeatures(degree=3, include_bias=False), final)


t0 = time.time()
th, se = np.empty(R), np.empty(R)
ss = np.random.SeedSequence([seed0, N]).spawn(R)
for r in range(R):
    d, l = ss[r].spawn(2)
    s = int(l.generate_state(1)[0])
    p = proto_gen(cell, N, np.random.default_rng(d))
    fit = PanelDML(nuisance=NU[arm], fixed_effects="twoway" if cell == "twoway" else "individual", inference="unit_cluster",
                   model_y=learner(s), model_t=learner(s), n_folds=4, random_state=s).fit(p["y"], p["t"], p["x"], p["unit"], p["date"])
    th[r], se[r] = fit.theta, fit.se
    if time.time() - t0 > 17 * 60:
        R = r + 1
        th, se = th[:R], se[:R]
        print("stopped at 17 minutes")
        break
cov = np.abs(th - 2) <= Z95 * se
nb = R // 1000
cb = cov[: nb * 1000].reshape(nb, 1000).sum(1)
sd = th.std(ddof=1)
ratios = se[: nb * 1000].reshape(nb, 1000).mean(1) / th[: nb * 1000].reshape(nb, 1000).std(1, ddof=1)
print(f"{cell} N={N} {arm}:{name} R={R}: coverage {100 * cov.mean():.2f}% (MC SE {100 * np.sqrt(cov.mean() * (1 - cov.mean()) / R):.2f}); "
      f"bias {th.mean() - 2:+.5f} (MC SE {sd / np.sqrt(R):.5f}), bias/SD {(th.mean() - 2) / sd:+.3f}; mean(se)/SD {se.mean() / sd:.4f} (MC SE {ratios.std(ddof=1) / np.sqrt(nb):.4f}); "
      f"blocks of 1000 below 925: {int((cb < 925).sum())} of {nb} (min {cb.min()}, max {cb.max()}); {time.time() - t0:.0f} s")
np.save(f"{ST}/challenge/b8_{cell}_{N}_{arm}_{name}.npy", np.column_stack((th, se)))
