"""Part B.4 (c) - is 924/1000 for T:within in twoway-160 a property of the harness's stream of
replications, or of the first 1,000 of them?

(1) The harness's OWN code (run.py draw + _fit_oracle, package of export-branch-fdae411) on
    replication indices the study never ran: r = 1000 .. 1000+K-1 of the same seed scheme.
(2) My byte-identical generator + my vectorised oracle on r = 1000 .. 60999.
(3) The first 1,000 against the rest: the t-statistics compared (Kolmogorov-Smirnov).
PYTHONPATH must point at export-branch-fdae411.
"""
import os
import sys
import warnings

import numpy as np
from scipy import stats

from common import CELL_INDEX, ST, h2_draw, load_harness, proto_seeds

warnings.simplefilter("ignore")
import dml_ts  # noqa: E402

assert os.path.realpath(dml_ts.__file__).startswith(f"{ST}/export-branch-fdae411/"), dml_ts.__file__
Z95 = 1.959963984540054
M = 6
H = load_harness()
K_H = 4000

# balanced() and kfold_ids() of b4_oracle_mc.py, imported without running its main part
src = open(f"{ST}/challenge/b4_oracle_mc.py").read().split("mode = sys.argv[1]")[0]
ns = {}
exec(compile(src, "b4_oracle_mc_defs", "exec"), ns)
balanced, kfold_ids = ns["balanced"], ns["kfold_ids"]

for cell, N in [("twoway", 160), ("twoway", 80), ("quadratic", 160)]:
    c = CELL_INDEX[cell]
    fe = H.CELLS[c][2]
    # (1) harness code, fresh replication indices
    cov = {k: [] for k in ("within", "cre", "fd")}
    for r in range(1000, 1000 + K_H):
        rng, seed = H.seeds(c, N, r)
        panel = H.draw(cell, N, rng)
        for k in cov:
            cov[k].append(H._fit_oracle(panel, fe, k, seed)["covered"])
    msg = "; ".join(f"T:{k} {100 * np.mean(v):.2f}% (MC SE {100 * np.sqrt(np.mean(v) * (1 - np.mean(v)) / K_H):.2f})" for k, v in cov.items())
    print(f"(1) {cell} {N}: run.py's own draw + _fit_oracle on replications 1000..{1000 + K_H - 1}: {msg}", flush=True)

    # (2) my generator + vectorised oracle on r = 0..999 and 1000..60999
    K = 61000
    key = "tw_within" if cell == "twoway" else "cre"
    tstat = np.empty(K)
    covered = {a: np.empty(K, dtype=bool) for a in (key, "cre", "fd")}
    for start in range(0, K, 2000):
        idx = range(start, min(start + 2000, K))
        eT = np.empty((len(idx), N, M)); eY = np.empty_like(eT); fold = np.empty((len(idx), N), dtype=int)
        for j, r in enumerate(idx):
            d_ss, l_ss = proto_seeds(cell, N, r)
            p = h2_draw(cell, N, np.random.default_rng(d_ss))
            eT[j], eY[j] = p["eT"].reshape(N, M), p["eY"].reshape(N, M)
            fold[j] = kfold_ids(N, int(l_ss.generate_state(1)[0]))
        out = balanced(eT, eY, fold)
        for a in covered:
            d, se = out[a]
            covered[a][start:start + len(idx)] = np.abs(d) <= Z95 * se
        tstat[start:start + len(idx)] = out[key][0] / out[key][1]
    first, rest = covered[key][:1000], covered[key][1000:]
    blocks = rest.reshape(-1, 1000).sum(1)
    print(f"(2) {cell} {N}, T:within, same seed scheme: replications 0..999 covered {int(first.sum())}/1000; "
          f"replications 1000..{K - 1}: {100 * rest.mean():.2f}% (MC SE {100 * np.sqrt(rest.mean() * (1 - rest.mean()) / len(rest)):.2f}); "
          f"per block of 1000: min {blocks.min()}, max {blocks.max()}, blocks below 925: {int((blocks < 925).sum())} of {len(blocks)}")
    for a in ("cre", "fd"):
        print(f"      T:{a}: 0..999 covered {int(covered[a][:1000].sum())}; 1000..{K - 1}: {100 * covered[a][1000:].mean():.2f}%")
    ks = stats.ks_2samp(tstat[:1000], tstat[1000:])
    print(f"(3) t-statistics of T:within, first 1000 vs the next {K - 1000}: SD {tstat[:1000].std(ddof=1):.4f} vs {tstat[1000:].std(ddof=1):.4f}; "
          f"KS statistic {ks.statistic:.4f}, p = {ks.pvalue:.3f}; binomial P(X <= {int(first.sum())} | p = {rest.mean():.4f}) = {stats.binom.cdf(int(first.sum()), 1000, rest.mean()):.4f}", flush=True)
