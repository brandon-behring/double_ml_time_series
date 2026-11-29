"""Part B.3 - re-fit stored replications by calling the package directly, and compare.

    b3_refit.py branch|main|snapshot      (PYTHONPATH must point at the matching export)

Data: my own generator in the README [H2] order with my own protocol-5 seeds (common.h2_draw);
it never calls run.py. Learners and estimator calls are written from protocol section 3.
Arm T is my own implementation (numpy only, none of the package's transform helpers).
A separate block ("harness order") calls run.py's fit_arm for every arm of the group on one
panel, to test that no arm changes the panel that the next arm sees.
"""
import os
import sys
import time
import warnings

import numpy as np
import pandas as pd

from common import CELL_INDEX, ST, h2_draw, load_harness, proto_seeds

warnings.simplefilter("ignore")
group = sys.argv[1]
EXPORT = {"branch": "export-branch-fdae411", "main": "export-main-55073a7", "snapshot": "export-snapshot"}[group]
import dml_ts  # noqa: E402

origin = os.path.dirname(os.path.dirname(os.path.realpath(dml_ts.__file__)))
assert origin == f"{ST}/{EXPORT}", origin
print("dml_ts imported from", dml_ts.__file__)

draws = pd.read_csv(f"{ST}/run1/draws.csv.gz", keep_default_na=False, na_values=[""], dtype={"error": str})
draws = draws.set_index(["cell", "units", "replication", "arm", "learner"])
FE = {"twoway": "twoway"}
Z95 = 1.959963984540054
worst = {"theta": 0.0, "se": 0.0, "ci": 0.0, "se_two_way": 0.0}
n_cmp = 0


def panel_for(cell, N, r):
    d_ss, l_ss = proto_seeds(cell, N, r)
    p = h2_draw(cell, N, np.random.default_rng(d_ss))
    return p, int(l_ss.generate_state(1)[0])


def compare(tag, key, theta, se, se_tw=None):
    global n_cmp
    s = draws.loc[key]
    d_t, d_s = abs(theta - s.theta), abs(se - s.se)
    lo, hi = theta - Z95 * se, theta + Z95 * se
    d_ci = max(abs(lo - s.ci_lower), abs(hi - s.ci_upper))
    cov = int(lo <= 2.0 <= hi)
    worst["theta"], worst["se"], worst["ci"] = max(worst["theta"], d_t), max(worst["se"], d_s), max(worst["ci"], d_ci)
    extra = ""
    if se_tw is not None:
        d_tw = abs(se_tw - s.se_two_way) if not np.isnan(s.se_two_way) else float("nan")
        worst["se_two_way"] = max(worst["se_two_way"], 0.0 if np.isnan(d_tw) else d_tw)
        extra = f" |d se_two_way| {d_tw:.1e}"
    n_cmp += 1
    print(f"  {tag:34s} {str(key):46s} theta {theta:.6f} se {se:.6f} |d theta| {d_t:.1e} |d se| {d_s:.1e} covered {cov} (stored {int(s.covered)}){extra}")
    assert cov == int(s.covered)


def cluster_var(psi, codes):
    sums = np.bincount(codes, weights=psi)
    g = len(sums)
    return g / (g - 1) * float(sums @ sums) / len(psi) ** 2


def my_two_way_se(psi, unit, date):
    _, u = np.unique(unit, return_inverse=True)
    _, d = np.unique(date, return_inverse=True)
    _, c = np.unique(np.column_stack((u, d)), axis=0, return_inverse=True)
    v = cluster_var(psi, u) + cluster_var(psi, d) - cluster_var(psi, c.ravel())
    return float(np.sqrt(v)) if v > 0 else float("nan")


REPS = (0, 499, 999)
t0 = time.time()

if group == "branch":
    from sklearn.linear_model import LassoCV, RidgeCV
    from sklearn.model_selection import KFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures, StandardScaler

    from dml_ts.dml import PanelDML
    from dml_ts.dml._utils import get_nuisance_model

    def learner(arm, name, seed, by_name=False):
        if name == "forest":
            return "random_forest" if by_name else get_nuisance_model("random_forest", random_state=seed)
        if name == "boosting":
            return "gradient_boosting" if by_name else get_nuisance_model("gradient_boosting", random_state=seed)
        final = RidgeCV(alphas=np.logspace(-3, 3, 13)) if name == "ridge" else LassoCV(cv=5, n_alphas=50, max_iter=10_000, random_state=seed)
        if arm == "A":
            return final
        return make_pipeline(StandardScaler(), PolynomialFeatures(degree=3, include_bias=False), final)

    COMBOS = [("quadratic", 160, "A", "ridge"), ("interactive", 80, "A", "lasso"), ("twoway", 160, "A", "ridge"),
              ("twoway", 80, "B", "lasso"), ("linear", 80, "B", "forest"), ("uncorrelated", 160, "B", "lasso"),
              ("unbalanced", 160, "B", "boosting"), ("unbalanced", 160, "C", "lasso"), ("twoway", 160, "C", "boosting"),
              ("feedback", 160, "C", "forest"), ("few_units", 20, "C", "lasso"), ("interactive", 160, "B", "lasso")]
    NU = {"A": "basis_within", "B": "cre", "C": "first_difference"}
    print("\n[candidates: PanelDML called directly]")
    for cell, N, arm, name in COMBOS:
        for r in REPS:
            p, seed = panel_for(cell, N, r)
            fe = FE.get(cell, "individual")
            fit = PanelDML(nuisance=NU[arm], fixed_effects=fe, inference="unit_cluster",
                           model_y=learner(arm, name, seed), model_t=learner(arm, name, seed),
                           n_folds=4, random_state=seed).fit(p["y"], p["t"], p["x"], p["unit"], p["date"])
            se_tw = None
            if fe == "twoway":
                rows = fit.scored_row_indices
                se_tw = my_two_way_se(fit.influence_scores, p["unit"][rows], p["date"][rows])
            compare("PanelDML direct", (cell, N, r, arm, name), fit.theta, fit.se, se_tw)
            assert fit.cv_strategy == "whole_unit" and fit.inference == "unit_cluster"
            # whole-unit folds, 4 of them
            fid = fit.fold_ids
            ru = p["unit"][fit.scored_row_indices]
            assert len(np.unique(fid)) == 4 and all(len(np.unique(fid[ru == u])) == 1 for u in np.unique(ru))
    print("\n[forest and boosting given by NAME instead of as objects: same numbers?]")
    for cell, N, arm, name in [("linear", 80, "B", "forest"), ("twoway", 160, "C", "boosting")]:
        p, seed = panel_for(cell, N, 0)
        fit = PanelDML(nuisance=NU[arm], fixed_effects=FE.get(cell, "individual"), inference="unit_cluster",
                       model_y=learner(arm, name, seed, True), model_t=learner(arm, name, seed, True),
                       n_folds=4, random_state=seed).fit(p["y"], p["t"], p["x"], p["unit"], p["date"])
        compare("PanelDML, learner by name", (cell, N, 0, arm, name), fit.theta, fit.se)

    # ---- arm T: my own implementation
    def dm(a, codes):
        k = int(codes.max()) + 1
        cnt = np.bincount(codes, minlength=k)
        out = a.copy()
        for j in range(a.shape[1]):
            out[:, j] -= (np.bincount(codes, weights=a[:, j], minlength=k) / np.maximum(cnt, 1))[codes]
        return out

    def my_oracle(p, cell, transform, seed):
        y, t, unit, date = p["y"], p["t"], p["unit"], p["date"]
        m0 = t - p["eT"]
        l0 = y - 2 * p["eT"] - p["eY"]
        D = np.column_stack((y, t, l0, m0))
        if transform == "fd":
            later = np.flatnonzero((unit[1:] == unit[:-1]) & (date[1:] == date[:-1] + 1)) + 1
            Dd = D[later] - D[later - 1]
            rows = later
        else:
            rows = np.flatnonzero(np.bincount(unit)[unit] > 1)
            D, u, d = D[rows], unit[rows], date[rows]
            if transform == "cre" or cell != "twoway":
                Dd = dm(D, u)
            else:  # two-way within: date effects by OLS on unit and date dummies of the TRAINING units
                Dd = np.full_like(D, np.nan)
                units = np.unique(u)
                for tr_u, te_u in KFold(4, shuffle=True, random_state=seed).split(units):
                    tr = np.flatnonzero(np.isin(u, units[tr_u]))
                    te = np.flatnonzero(np.isin(u, units[te_u]))
                    _, uc = np.unique(u[tr], return_inverse=True)
                    X = np.zeros((len(tr), uc.max() + 1 + 6))
                    X[np.arange(len(tr)), uc] = 1.0
                    X[np.arange(len(tr)), uc.max() + 1 + d[tr]] = 1.0
                    coef = np.linalg.lstsq(X, D[tr], rcond=None)[0]
                    date_eff = coef[uc.max() + 1:]
                    Dd[te] = dm(D[te] - date_eff[d[te]], u[te])
        yr, tr_ = Dd[:, 0] - Dd[:, 2], Dd[:, 1] - Dd[:, 3]
        theta = float(yr @ tr_ / (tr_ @ tr_))
        psi = tr_ * (yr - theta * tr_) / np.mean(tr_**2)
        _, uc = np.unique(unit[rows], return_inverse=True)
        se = float(np.sqrt(cluster_var(psi, uc)))
        return theta, se, my_two_way_se(psi, unit[rows], date[rows])

    print("\n[arm T: my own numpy implementation]")
    for cell, N, tr in [("twoway", 160, "within"), ("twoway", 80, "within"), ("unbalanced", 160, "fd"), ("unbalanced", 160, "within"),
                        ("interactive", 80, "cre"), ("twoway", 160, "fd"), ("feedback", 160, "within"), ("quadratic", 160, "fd")]:
        for r in REPS:
            p, seed = panel_for(cell, N, r)
            th, se, se_tw = my_oracle(p, cell, tr, seed)
            compare("oracle, own code", (cell, N, r, "T", tr), th, se, se_tw if cell == "twoway" else None)
    # every stored T:within row of the two cells that decide validity
    for cell, N in [("twoway", 160), ("twoway", 80)]:
        res = {k: [] for k in ("within", "cre", "fd")}
        dmax = 0.0
        for r in range(1000):
            p, seed = panel_for(cell, N, r)
            for tr in res:
                th, se, _ = my_oracle(p, cell, tr, seed)
                s = draws.loc[(cell, N, r, "T", tr)]
                dmax = max(dmax, abs(th - s.theta), abs(se - s.se))
                res[tr].append(abs(th - 2.0) <= Z95 * se)
        print(f"  all 1000 replications of {cell} {N}, own oracle: covered within {sum(res['within'])}, cre {sum(res['cre'])}, fd {sum(res['fd'])}; largest |difference| from the stored theta or se: {dmax:.1e}")

    print("\n[absorbed cell: type and message of the raise, PanelDML called directly]")
    for arm, name in [("A", "ridge"), ("B", "forest"), ("C", "lasso")]:
        for r in (0, 19):
            p, seed = panel_for("absorbed", 80, r)
            try:
                PanelDML(nuisance=NU[arm], fixed_effects="individual", inference="unit_cluster", model_y=learner(arm, name, seed),
                         model_t=learner(arm, name, seed), n_folds=4, random_state=seed).fit(p["y"], p["t"], p["x"], p["unit"], p["date"])
                print("  NO RAISE", arm, name, r)
            except Exception as exc:  # noqa: BLE001
                msg = f"{type(exc).__name__}: {' '.join(str(exc).split())}"[:300]
                print(f"  {arm}:{name} r={r}: {type(exc).__name__}; message equals the stored one: {msg == draws.loc[('absorbed', 80, r, arm, name)].error}")
else:
    from dml_ts.dml import PanelDML

    NAME = {"forest": "random_forest", "boosting": "gradient_boosting"}
    arm = "Z" if group == "main" else "S"
    COMBOS = ([("quadratic", 80, "forest"), ("twoway", 160, "boosting"), ("linear", 160, "boosting"), ("unbalanced", 160, "forest")]
              if group == "main" else
              [("quadratic", 160, "boosting"), ("unbalanced", 160, "forest"), ("twoway", 80, "forest"), ("linear", 80, "boosting")])
    print(f"\n[arm {arm}: PanelDML of this export called directly]")
    for cell, N, name in COMBOS:
        for r in REPS:
            p, seed = panel_for(cell, N, r)
            fe = FE.get(cell, "individual")
            if group == "main":
                fit = PanelDML(fixed_effects=fe, cluster_se=True, model_y=NAME[name], model_t=NAME[name],
                               n_folds=4, random_state=seed).fit(p["y"], p["t"], p["x"], p["unit"], p["date"])
                info = f"cv={fit.cv_strategy} scored {len(fit.influence_scores)}/{len(p['y'])} rows, dropped_initial_rows={fit.dropped_initial_rows}"
            else:
                fit = PanelDML(fold_design="whole_unit", inference="unit_cluster", fixed_effects=fe, model_y=NAME[name],
                               model_t=NAME[name], n_folds=4, random_state=seed).fit(p["y"], p["t"], p["x"], p["unit"], p["date"])
                fid, ru = fit.fold_ids, p["unit"][fit.scored_row_indices]
                whole = all(len(np.unique(fid[ru == u])) == 1 for u in np.unique(ru))
                info = f"cv={fit.cv_strategy} inference={fit.inference} folds={len(np.unique(fid))} whole units={whole} scored {fit.n_periods}/{len(p['y'])}"
            compare(f"{arm} direct", (cell, N, r, arm, name), fit.theta, fit.se)
            if r == 0:
                print("      ", info)
    print("\n[absorbed cell]")
    for name in ("forest", "boosting"):
        p, seed = panel_for("absorbed", 80, 0)
        try:
            if group == "main":
                PanelDML(fixed_effects="individual", cluster_se=True, model_y=NAME[name], model_t=NAME[name], n_folds=4, random_state=seed).fit(p["y"], p["t"], p["x"], p["unit"], p["date"])
            else:
                PanelDML(fold_design="whole_unit", inference="unit_cluster", fixed_effects="individual", model_y=NAME[name], model_t=NAME[name], n_folds=4, random_state=seed).fit(p["y"], p["t"], p["x"], p["unit"], p["date"])
            print("  NO RAISE", name)
        except Exception as exc:  # noqa: BLE001
            msg = f"{type(exc).__name__}: {' '.join(str(exc).split())}"[:300]
            print(f"  {arm}:{name}: {type(exc).__name__}; message equals the stored one: {msg == draws.loc[('absorbed', 80, 0, arm, name)].error}")

# ---- harness order: does an arm change the panel the next arm sees?  (run.py's own fit_arm)
H = load_harness()
print("\n[harness order: every arm of the group on one panel, panel compared before and after]")
for cell, N, r in [("twoway", 80, 7), ("unbalanced", 160, 3), ("feedback", 160, 11)]:
    c = CELL_INDEX[cell]
    rng, seed = H.seeds(c, N, r)
    panel = H.draw(cell, N, rng)
    before = {k: v.copy() for k, v in panel.items()}
    flags = {k: v.flags.writeable for k, v in panel.items()}
    dmax = 0.0
    for arm_, lr in H.ARMS[group]:
        row = H.fit_arm(group, panel, H.CELLS[c][2], arm_, lr, seed)
        s = draws.loc[(cell, N, r, arm_, lr)]
        dmax = max(dmax, abs(row["theta"] - s.theta), abs(row["se"] - s.se))
        changed = [k for k in panel if not np.array_equal(panel[k], before[k])]
        if changed:
            print(f"  PANEL CHANGED by {arm_}:{lr}: {changed}")
    print(f"  {cell} {N} r={r}: {len(H.ARMS[group])} arms, panel unchanged after every arm: "
          f"{all(np.array_equal(panel[k], before[k]) for k in panel)}; largest |difference| from stored theta/se {dmax:.1e}")

print(f"\n{group}: {n_cmp} direct comparisons; largest absolute differences: {worst}; {time.time() - t0:.0f} s")
