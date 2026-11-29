"""Part B.1 - the harness's generator (run.py draw) against protocol section 2.

(1) exact structural identities on the harness's own panels (real seeds, replications 0..199);
(2) distributional comparison: harness panels (its seeds) against panels of a generator I wrote
    from the protocol text with my own draw order and my own seeds: z-scores of 30+ moments;
(3) the two-way cell under the README's [H1] reading and under the "shift after" reading.
"""
import sys

import numpy as np

from common import CELL_INDEX, M, h2_draw, load_harness, proto_gen, proto_seeds

H = load_harness()
R = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
CELLS = [("linear", 160), ("quadratic", 160), ("quadratic", 80), ("interactive", 160),
         ("uncorrelated", 160), ("twoway", 160), ("unbalanced", 160), ("few_units", 20),
         ("feedback", 160), ("absorbed", 80)]


def gm(v, codes):
    return np.bincount(codes, weights=v) / np.bincount(codes)


def stats(p):
    y, t, x, unit, date = p["y"], p["t"], p["x"][:, 0], p["unit"], p["date"]
    _, u = np.unique(unit, return_inverse=True)
    s = {"n_rows": len(y), "mean_x": x.mean(), "mean_t": t.mean(), "mean_y": y.mean(),
         "var_x": x.var(), "var_t": t.var(), "var_y": y.var(),
         "cov_xt": np.cov(x, t)[0, 1], "cov_xy": np.cov(x, y)[0, 1], "cov_ty": np.cov(t, y)[0, 1],
         "E_t_x2": np.mean(t * x**2), "E_y_x2": np.mean(y * x**2), "E_x3": np.mean(x**3),
         "E_x4": np.mean(x**4), "E_t2x": np.mean(t**2 * x)}
    xb, tb, yb = gm(x, u), gm(t, u), gm(y, u)
    s.update(between_var_x=xb.var(), between_var_t=tb.var(), between_var_y=yb.var(),
             between_cov_xt=np.cov(xb, tb)[0, 1], between_cov_xy=np.cov(xb, yb)[0, 1])
    xw, tw, yw = x - xb[u], t - tb[u], y - yb[u]
    s.update(within_var_x=xw.var(), within_var_t=tw.var(), within_var_y=yw.var(),
             within_cov_xt=np.mean(xw * tw), within_cov_ty=np.mean(tw * yw),
             within_cov_x2t=np.mean((x**2 - gm(x**2, u)[u]) * tw))
    # period means: variance across the 6 periods
    s.update(period_var_x=gm(x, date).var(), period_var_t=gm(t, date).var(), period_var_y=gm(y, date).var(),
             period_cov_xt=np.mean((gm(x, date) - x.mean()) * (gm(t, date) - t.mean())))
    # lag structure: cov(T_it, Y_i,t-1), cov(X_it, Y_i,t-1) on consecutive rows of a unit
    ok = (unit[1:] == unit[:-1]) & (date[1:] == date[:-1] + 1)
    s.update(cov_t_ylag=np.cov(t[1:][ok], y[:-1][ok])[0, 1], cov_tw_ywlag=np.mean(tw[1:][ok] * yw[:-1][ok]),
             var_t_p0=t[date == 0].var(), var_t_p5=t[date == 5].var(), var_y_p5=y[date == 5].var(),
             frac_rows=len(y) / (len(np.unique(unit)) * M) if len(y) else 0)
    return s


print(f"R = {R} replications per cell and generator\n")
for cell, N in CELLS:
    c = CELL_INDEX[cell]
    reps = min(R, 20) if cell == "absorbed" else R
    # ---- (1) exact structural identities on the harness's panels
    worst = {}
    same_bytes = 0
    for r in range(min(reps, 200)):
        rng, seed = H.seeds(c, N, r)
        p = H.draw(cell, N, rng)
        y, t, x, unit, date, l0, m0 = p["y"], p["t"], p["x"][:, 0], p["unit"], p["date"], p["l0"], p["m0"]
        # protocol-5 seeds written by me give the same panel through my [H2]-ordered generator?
        d_ss, l_ss = proto_seeds(cell, N, r)
        q = h2_draw(cell, N, np.random.default_rng(d_ss))
        same = all(np.array_equal(p[k], q[k]) for k in ("y", "t", "x", "unit", "date"))
        same_bytes += same and int(l_ss.generate_state(1)[0]) == seed
        chk = {}
        chk["unit_major"] = float(not (np.all(np.diff(unit) >= 0) and np.all(np.diff(date)[np.diff(unit) == 0] > 0)))
        chk["periods_not_0..5"] = float(not set(np.unique(date)) <= set(range(6)))
        counts = np.bincount(unit, minlength=N)
        if cell != "unbalanced":
            chk["not_6_rows_per_unit"] = float(not np.all(counts == 6) or len(counts) != N)
        g = x if cell == "linear" else x**2
        eT, eY = t - m0, y - l0 - 0  # y - l0 = 2 e_T + e_Y
        if cell == "interactive":
            a_row = m0 / x
            chk["l0-3*m0"] = np.max(np.abs(l0 - 3 * m0))
        elif cell == "feedback":
            prev = np.zeros(len(y))
            later = np.flatnonzero((unit[1:] == unit[:-1]) & (date[1:] == date[:-1] + 1)) + 1
            prev[later] = y[later - 1]
            a_row = m0 - 0.8 * g - 0.3 * prev
            chk["l0-(2m0+a+g)"] = np.max(np.abs(l0 - (2 * m0 + a_row + g)))
            chk["first_period_uses_Y=0"] = np.max(np.abs((m0 - 0.8 * g)[date == 0] - a_row[date == 0]))
        elif cell == "absorbed":
            a_row = l0 - 2 * m0 - g
            chk["T_not_constant_in_unit"] = np.max(np.abs(t - gm(t, unit)[unit]))
            chk["m0-t"] = np.max(np.abs(m0 - t))
        else:
            a_row = m0 - 0.8 * g  # alpha_i (+ lambda_t in the two-way cell)
            chk["l0-(2m0+rest)"] = np.max(np.abs(l0 - (2 * m0 + a_row + g)))
        if cell == "twoway":
            # a_row must be exactly additive: alpha_i + lambda_t
            aw = a_row - gm(a_row, unit)[unit]
            lam_hat = gm(aw, date)
            chk["alpha+lambda_not_additive"] = np.max(np.abs(aw - lam_hat[date]))
        else:
            tol_scale = np.maximum(1.0, np.abs(a_row))
            chk["alpha_not_constant_in_unit"] = np.max(np.abs(a_row - gm(a_row, unit)[unit]) / tol_scale)
        for k, v in chk.items():
            worst[k] = max(worst.get(k, 0.0), float(v))
    print(f"== {cell} N={N}: harness panels 0..{min(reps, 200) - 1}: byte-identical to my [H2]-ordered generator with my protocol-5 seeds (data and learner seed): {same_bytes}/{min(reps, 200)}")
    print("   worst violation of each exact identity:", {k: float(f"{v:.2g}") for k, v in worst.items()})

    # ---- (2) moments: harness (its seeds) vs my protocol generator (my seeds)
    hs, ms, lat = [], [], []
    my_rng = np.random.default_rng([987654321, c, N])
    for r in range(reps):
        rng, _ = H.seeds(c, N, r)
        p = H.draw(cell, N, rng)
        hs.append(stats(p))
        # latent moments from the harness's own output
        x = p["x"][:, 0]
        g = x if cell == "linear" else x**2
        eT = p["t"] - p["m0"]
        eY = p["y"] - p["l0"] - 2 * eT
        xb = gm(x, p["unit"])
        L = {"var_eT": eT.var(), "var_eY": eY.var(), "cov_eT_eY": np.mean(eT * eY), "mean_eT": eT.mean(),
             "cov_eT_x": np.mean(eT * x), "cov_eY_x": np.mean(eY * x)}
        if cell not in ("interactive", "feedback", "absorbed", "twoway"):
            a = gm(p["m0"] - 0.8 * g, p["unit"])
            L.update(var_alpha=a.var(), mean_alpha=a.mean(), cov_alpha_xbar=np.cov(a, xb)[0, 1], var_xbar=xb.var())
        if cell == "absorbed":
            a = gm(p["l0"] - 2 * p["m0"] - g, p["unit"])
            tt = gm(p["t"], p["unit"])
            L.update(var_alpha=a.var(), cov_alpha_T=np.cov(a, tt)[0, 1], mean_T=tt.mean(), var_T=tt.var(),
                     cov_T_xbar2=np.cov(tt, xb**2)[0, 1])
        if cell == "twoway":
            al = p["m0"] - 0.8 * g
            lam_hat = gm(al - gm(al, p["unit"])[p["unit"]], p["date"])
            L.update(var_lambda_ddof1=lam_hat.var(ddof=1), var_alpha=gm(al, p["unit"]).var())
        lat.append(L)
        ms.append(stats(proto_gen(cell, N, my_rng)))
    keys = list(hs[0])
    h = np.array([[s[k] for k in keys] for s in hs])
    m = np.array([[s[k] for k in keys] for s in ms])
    z = (h.mean(0) - m.mean(0)) / np.sqrt(h.var(0, ddof=1) / len(h) + m.var(0, ddof=1) / len(m) + 1e-300)
    order = np.argsort(-np.abs(np.nan_to_num(z)))
    print(f"   moments compared: {len(keys)}; largest |z| (harness vs my protocol generator): "
          + ", ".join(f"{keys[i]} z={z[i]:+.2f} (h {h.mean(0)[i]:.4f}, mine {m.mean(0)[i]:.4f})" for i in order[:4]))
    print(f"   number of moments with |z| > 3: {int((np.abs(np.nan_to_num(z)) > 3).sum())} of {len(keys)}")
    lk = list(lat[0])
    la = np.array([[s[k] for k in lk] for s in lat])
    print("   latent moments recovered from the harness's panels (mean +- MC SE): "
          + "; ".join(f"{k} {la.mean(0)[i]:.4f}+-{la.std(0, ddof=1)[i] / np.sqrt(len(la)):.4f}" for i, k in enumerate(lk)))
    if cell == "unbalanced":
        fr = np.array([s["frac_rows"] for s in hs])
        nr = np.array([s["n_rows"] for s in hs])
        print(f"   kept fraction of rows {nr.sum() / (reps * N * M):.5f} (drop rate {1 - nr.sum() / (reps * N * M):.5f}, binomial SE {np.sqrt(.16 / (reps * N * M)):.5f})")
        # is dropping independent of the data?  correlation of the keep flag with x, t, y, period, unit effect
        cors = []
        for r in range(min(reps, 300)):
            rng, _ = H.seeds(c, N, r)
            alpha = rng.normal(size=N); munoise = rng.normal(scale=0.5, size=N)
            xn = rng.normal(size=N * M); eT = rng.normal(size=N * M); eY = rng.normal(size=N * M)
            keep = rng.random(N * M) >= 0.2
            unit = np.repeat(np.arange(N), M); date = np.tile(np.arange(M), N)
            x = (1.2 * alpha + munoise)[unit] + xn
            t = alpha[unit] + 0.8 * x**2 + eT
            yv = 2 * t + alpha[unit] + x**2 + eY
            cors.append([np.corrcoef(keep, v)[0, 1] for v in (x, t, yv, date, alpha[unit], x**2)])
        cors = np.array(cors)
        print("   corr(keep, [x, t, y, period, alpha, x^2]) mean over panels:", np.round(cors.mean(0), 4), " SE", np.round(cors.std(0, ddof=1) / np.sqrt(len(cors)), 4))
        singles = [int((np.bincount(H.draw(cell, N, H.seeds(c, N, r)[0])["unit"], minlength=N) <= 1).sum()) for r in range(reps)]
        print(f"   units left with <= 1 row: mean {np.mean(singles):.3f} a panel, max {max(singles)}; panels with any: {int(np.sum(np.array(singles) > 0))}/{reps}")

# ---- (3) the two-way sentence: [H1] reading vs "shift after"
print("\n== two-way cell: README [H1] ('structural') against the 'shift after' reading; my generator, 400 panels each, N=160")
for reading in ("structural", "shift_after"):
    rng = np.random.default_rng([555, 4, 160])
    out = []
    for r in range(400):
        p = proto_gen("twoway", 160, rng, twoway_reading=reading)
        x, t, y, date, unit = p["x"][:, 0], p["t"], p["y"], p["date"], p["unit"]
        lam = p["lam_row"]
        # is the confounder additively separable in (function of observed X) + unit + period?
        g_true = x**2 if reading == "structural" else (x - lam) ** 2
        # regress the true g on [x, x^2, x^3] + unit dummies + period dummies: share left unexplained
        Z = np.column_stack([x, x**2, x**3])
        def tw(v):
            v = v - gm(v, unit)[unit]
            return v - gm(v, date)[date]
        Zt = np.column_stack([tw(Z[:, j]) for j in range(3)])
        gt = tw(g_true)
        beta = np.linalg.lstsq(Zt, gt, rcond=None)[0]
        unexplained = np.var(gt - Zt @ beta) / np.var(gt)
        # the within estimator with the cubic dictionary projected out (what arm A targets, OLS)
        tt, yt = tw(t), tw(y)
        rt = tt - Zt @ np.linalg.lstsq(Zt, tt, rcond=None)[0]
        ry = yt - Zt @ np.linalg.lstsq(Zt, yt, rcond=None)[0]
        out.append([unexplained, np.sum(rt * ry) / np.sum(rt * rt), np.var(gm(x, date)), np.var(gm(t, date)), np.var(gm(y, date))])
    o = np.array(out)
    print(f"   {reading:12s}: share of two-way-demeaned g not in span{{X,X^2,X^3}}: {o[:, 0].mean():.4f};"
          f" OLS within-dictionary estimate of theta: mean {o[:, 1].mean():.4f} (SD {o[:, 1].std(ddof=1):.4f}, MC SE {o[:, 1].std(ddof=1) / 20:.4f});"
          f" var of period means X {o[:, 2].mean():.2f}, T {o[:, 3].mean():.2f}, Y {o[:, 4].mean():.2f}")
