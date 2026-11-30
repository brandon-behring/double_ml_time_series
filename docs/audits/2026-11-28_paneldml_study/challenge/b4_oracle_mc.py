"""Part B.4 - the true-nuisance arms on many more replications, my own seeds, my own code.

Fact used (checked in step 0 on the harness's panels): with the harness's l0 and m0 the
residuals are Y - l0 = 2 e_T + e_Y and T - m0 = e_T in EVERY cell, so arm T is a regression
of pure noise on pure noise and depends on the cell only through
  (i)  the rows present (unbalanced cell), and
  (ii) in the two-way cell, arm T:within, the date effects estimated on the training folds.

    b4_oracle_mc.py check            step 0 only (validation against the stored draws)
    b4_oracle_mc.py mc N R [seed]    balanced panels of N units, R replications
    b4_oracle_mc.py unb R [seed]     unbalanced cell, N = 160
"""
import json
import sys
import time

import numpy as np

from common import ST, h2_draw, proto_seeds

Z95 = 1.959963984540054
M = 6


def fwl_cluster(tr, er, G=None, w=None):
    """tr, er: (R, N, k) residuals (er = outcome residual at the truth, i.e. e_Y part + 2*tr is
    irrelevant: theta_hat - 2 = sum(tr*er)/sum(tr^2)).  Returns theta_hat - 2 and the CR1 se."""
    sxx = np.einsum("rnk,rnk->r", tr, tr)
    d = np.einsum("rnk,rnk->r", tr, er) / sxx
    psi_sum = np.einsum("rnk,rnk->rn", tr, er - d[:, None, None] * tr)  # per unit, un-normalised
    n_rows = tr.shape[1] * tr.shape[2] if w is None else w
    G = tr.shape[1] if G is None else G
    # psi = tr*(yr - theta tr)/mean(tr^2);  var = G/(G-1) sum_g (sum psi)^2 / n^2
    var = G / (G - 1) * np.einsum("rn,rn->r", psi_sum, psi_sum) / sxx**2  # the n's cancel
    return d, np.sqrt(var)


def balanced(eT, eY, fold):
    """All four oracle statistics on one batch of noise. fold: (R, N) fold id in 0..3."""
    R, N, _ = eT.shape
    tT = eT - eT.mean(2, keepdims=True)
    tY = eY - eY.mean(2, keepdims=True)
    out = {}
    out["cre"] = fwl_cluster(tT, tY)                       # = T:within and T:cre, individual effects
    out["fd"] = fwl_cluster(np.diff(eT, axis=2), np.diff(eY, axis=2))
    # two-way within of arm A: date effects = period means of the unit-demeaned TRAINING rows
    wT, wY = np.empty_like(tT), np.empty_like(tY)
    for k in range(4):
        te = fold == k                                      # (R, N)
        n_tr = (~te).sum(1)[:, None]
        aT = np.where(te[:, :, None], 0.0, tT).sum(1) / n_tr   # (R, 6) training period means
        aY = np.where(te[:, :, None], 0.0, tY).sum(1) / n_tr
        aT -= aT.mean(1, keepdims=True)
        aY -= aY.mean(1, keepdims=True)
        wT = np.where(te[:, :, None], tT - aT[:, None, :], wT)
        wY = np.where(te[:, :, None], tY - aY[:, None, :], wY)
    out["tw_within"] = fwl_cluster(wT, wY)
    # two-way within on ALL rows at once (no folds), for comparison only
    fT = tT - tT.mean(1, keepdims=True)
    fY = tY - tY.mean(1, keepdims=True)
    out["tw_full_sample"] = fwl_cluster(fT, fY)
    return out


def summarize(name, d, se, block=1000):
    cov = np.abs(d) <= Z95 * se
    R = len(d)
    nb = R // block
    cb = cov[: nb * block].reshape(nb, block).sum(1)
    sd = d.std(ddof=1)
    # MC error of mean(se)/sd by batch means over blocks of `block`
    ratios = se[: nb * block].reshape(nb, block).mean(1) / d[: nb * block].reshape(nb, block).std(1, ddof=1)
    res = {"arm": name, "R": R, "coverage": cov.mean(), "coverage_mcse": np.sqrt(cov.mean() * (1 - cov.mean()) / R),
           "bias": d.mean(), "sd": sd, "bias_over_sd": d.mean() / sd, "mean_se_over_sd": se.mean() / sd,
           "mean_se_over_sd_mcse": ratios.std(ddof=1) / np.sqrt(nb), "rms_se_over_sd": np.sqrt(np.mean(se**2)) / sd,
           "blocks": nb, "share_blocks_below_925": float(np.mean(cb < 925)), "share_blocks_at_most_924_exact": float(np.mean(cb <= 924))}
    return res, cb


def kfold_ids(N, seed):
    from sklearn.model_selection import KFold
    fid = np.empty(N, dtype=int)
    for k, (_, te) in enumerate(KFold(4, shuffle=True, random_state=seed).split(np.arange(N))):
        fid[te] = k
    return fid


mode = sys.argv[1]
if mode == "check":
    import pandas as pd
    draws = pd.read_csv(f"{ST}/run1/draws.csv.gz", keep_default_na=False, na_values=[""], dtype={"error": str})
    for cell, N in [("twoway", 160), ("twoway", 80), ("quadratic", 160), ("interactive", 80), ("feedback", 160), ("linear", 80), ("few_units", 20)]:
        eT = np.empty((1000, N, M)); eY = np.empty((1000, N, M)); fold = np.empty((1000, N), dtype=int)
        for r in range(1000):
            d_ss, l_ss = proto_seeds(cell, N, r)
            p = h2_draw(cell, N, np.random.default_rng(d_ss))
            eT[r], eY[r] = p["eT"].reshape(N, M), p["eY"].reshape(N, M)
            fold[r] = kfold_ids(N, int(l_ss.generate_state(1)[0]))
        out = balanced(eT, eY, fold)
        sub = draws[(draws.cell == cell) & (draws.units == N) & (draws.arm == "T")].sort_values("replication")
        line = []
        for arm, key in [("within", "tw_within" if cell == "twoway" else "cre"), ("cre", "cre"), ("fd", "fd")]:
            s = sub[sub.learner == arm]
            d, se = out[key]
            line.append(f"{arm}: covered {int((np.abs(d) <= Z95 * se).sum())} (stored {int(s.covered.sum())}), max|d theta| {np.max(np.abs(d + 2 - s.theta.to_numpy())):.1e}, max|d se| {np.max(np.abs(se - s.se.to_numpy())):.1e}")
        print(f"{cell} {N}, noise-only vectorised oracle vs the 1000 stored rows -> " + "; ".join(line), flush=True)
    sys.exit(0)

t0 = time.time()
if mode == "mc":
    N, R = int(sys.argv[2]), int(sys.argv[3])
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 4242
    rng = np.random.default_rng([seed, N])
    chunk = 4000
    acc = {k: ([], []) for k in ("cre", "fd", "tw_within", "tw_full_sample")}
    fold0 = np.repeat(np.arange(4), N // 4)  # KFold on N divisible by 4: four groups of N/4 units
    for start in range(0, R, chunk):
        r = min(chunk, R - start)
        eT = rng.standard_normal((r, N, M)); eY = rng.standard_normal((r, N, M))
        # a random assignment of units to folds, as KFold(shuffle=True) gives
        fold = np.array([rng.permutation(fold0) for _ in range(r)])
        out = balanced(eT, eY, fold)
        for k in acc:
            acc[k][0].append(out[k][0]); acc[k][1].append(out[k][1])
    results, blocks = [], {}
    for k in acc:
        d, se = np.concatenate(acc[k][0]), np.concatenate(acc[k][1])
        res, cb = summarize(k, d, se)
        results.append(res); blocks[k] = cb
    # joint events in blocks of 1000 replications (one "cell" of the study)
    ind = (blocks["cre"] < 925) | (blocks["fd"] < 925)
    tw = (blocks["tw_within"] < 925) | (blocks["cre"] < 925) | (blocks["fd"] < 925)
    joint = {"N": N, "blocks": int(len(ind)), "P(individual cell: any T arm < 925/1000)": float(ind.mean()),
             "P(two-way cell: any T arm < 925/1000)": float(tw.mean()),
             "P(two-way cell: T:within < 925/1000)": float((blocks["tw_within"] < 925).mean())}
    tag = f"mc_N{N}"
else:
    R = int(sys.argv[2]); N = 160
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 4243
    rng = np.random.default_rng([seed, 999])
    ds = {"within": ([], []), "fd": ([], [])}
    chunk = 4000
    for start in range(0, R, chunk):
        r = min(chunk, R - start)
        eT = rng.standard_normal((r, N, M)); eY = rng.standard_normal((r, N, M))
        keep = rng.random((r, N, M)) >= 0.2
        cnt = keep.sum(2, keepdims=True)
        use = keep & (cnt > 1)                                   # units with one row are left out
        c = np.maximum(cnt, 1)
        tT = np.where(use, eT - (eT * keep).sum(2, keepdims=True) / c, 0.0)
        tY = np.where(use, eY - (eY * keep).sum(2, keepdims=True) / c, 0.0)
        G = (cnt[:, :, 0] > 1).sum(1)
        d, se = fwl_cluster(tT, tY, G=G)
        ds["within"][0].append(d); ds["within"][1].append(se)
        pair = keep[:, :, 1:] & keep[:, :, :-1]                  # consecutive periods both present
        dT = np.where(pair, np.diff(eT, axis=2), 0.0)
        dY = np.where(pair, np.diff(eY, axis=2), 0.0)
        G = pair.any(2).sum(1)
        d, se = fwl_cluster(dT, dY, G=G)
        ds["fd"][0].append(d); ds["fd"][1].append(se)
    results, blocks = [], {}
    for k in ds:
        d, se = np.concatenate(ds[k][0]), np.concatenate(ds[k][1])
        res, cb = summarize(k, d, se)
        results.append(res); blocks[k] = cb
    un = (blocks["within"] < 925) | (blocks["fd"] < 925)
    joint = {"N": 160, "blocks": int(len(un)), "P(unbalanced cell: any T arm < 925/1000)": float(un.mean())}
    tag = "unbalanced_N160"

for res in results:
    print(f"{tag} {res['arm']:15s} R={res['R']}: coverage {100 * res['coverage']:.3f}% (MC SE {100 * res['coverage_mcse']:.3f}) "
          f"bias/SD {res['bias_over_sd']:+.4f}  mean(se)/SD {res['mean_se_over_sd']:.4f} (MC SE {res['mean_se_over_sd_mcse']:.4f}) "
          f"SD {res['sd']:.5f}  share of 1000-replication blocks below 925: {res['share_blocks_below_925']:.4f} ({res['blocks']} blocks)")
print(json.dumps(joint))
json.dump({"results": results, "joint": joint, "seconds": time.time() - t0}, open(f"{ST}/challenge/b4_{tag}.json", "w"), indent=1, default=float)
print(f"{time.time() - t0:.0f} s")
