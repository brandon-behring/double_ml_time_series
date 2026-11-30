"""Part A.2 / A.4 - verdicts of protocol section 4 from the draws alone.

Written from the protocol text only (report.py and report.md not read).
Conventions I chose where the protocol is silent (each is printed, and alternatives are tested):
  coverage   = sum(covered) / (all replications), a raise counting as not covered (P4 last bullet)
  MC SE      = sqrt(p (1 - p) / R)
  bias, SD   = over the replications that returned a number; SD with ddof=1
  bias rule  = |bias| <= 0.2 * SD
  covers     = coverage >= 0.925 ; fails = coverage < 0.90 ; else marginal
  gating     = linear 80,160; quadratic 80,160; interactive 80,160; uncorrelated 160;
               twoway 80,160; unbalanced 160   (10 cell-sizes)
  absorbed   = "raises ValueError": the stored error text must start with "ValueError:" in all 20
"""
import os
import json

import numpy as np
import pandas as pd

ST = os.environ["PANELDML_STUDY_DIR"]  # the folder with the exports and run1
d = pd.read_csv(f"{ST}/run1/draws.csv.gz", keep_default_na=False, na_values=[""], dtype={"error": str})
THETA = 2.0
GATING = [("linear", 80), ("linear", 160), ("quadratic", 80), ("quadratic", 160),
          ("interactive", 80), ("interactive", 160), ("uncorrelated", 160),
          ("twoway", 80), ("twoway", 160), ("unbalanced", 160)]
CELL_ORDER = ["linear", "quadratic", "interactive", "uncorrelated", "twoway", "unbalanced",
              "few_units", "feedback", "absorbed"]
ARM_ORDER = [("Z", "forest"), ("Z", "boosting"), ("S", "forest"), ("S", "boosting"),
             ("A", "ridge"), ("A", "lasso"), ("B", "lasso"), ("B", "boosting"), ("B", "forest"),
             ("C", "lasso"), ("C", "boosting"), ("C", "forest"),
             ("T", "within"), ("T", "cre"), ("T", "fd")]

rows = []
for (cell, units, arm, learner), g in d.groupby(["cell", "units", "arm", "learner"], sort=False):
    R = len(g)
    raised = g.error.notna()
    n_raise = int(raised.sum())
    n_val = int((raised & g.error.fillna("").str.startswith("ValueError:")).sum())
    k = int(g.covered.sum())
    p = k / R
    th = g.theta[~raised].to_numpy()
    se = g.se[~raised].to_numpy()
    if len(th) > 1:
        bias = th.mean() - THETA
        sd = th.std(ddof=1)
        sd0 = th.std(ddof=0)
        ratio = bias / sd
        # MC SE of bias/sd by the delta method under normality, and by a bootstrap
        ratio_se = np.sqrt((1 + ratio**2 / 2) / len(th))
        se_over_sd = se.mean() / sd
        rmse = np.sqrt(np.mean((th - THETA) ** 2))
        # SE of mean(se)/sd: bootstrap
        rng = np.random.default_rng(12345)
        idx = rng.integers(0, len(th), size=(400, len(th)))
        bs_ratio = (th[idx].mean(1) - THETA) / th[idx].std(1, ddof=1)
        bs_sesd = se[idx].mean(1) / th[idx].std(1, ddof=1)
        ratio_se_bs = bs_ratio.std(ddof=1)
        sesd_se = bs_sesd.std(ddof=1)
        # coverage two-way
        tw = g.covered_two_way.dropna()
        cov_tw = tw.mean() if len(tw) else np.nan
        n_tw = len(tw)
    else:
        bias = sd = sd0 = ratio = ratio_se = se_over_sd = rmse = ratio_se_bs = sesd_se = cov_tw = np.nan
        n_tw = 0
    rows.append(dict(cell=cell, units=units, arm=arm, learner=learner, R=R, raises=n_raise,
                     raises_ValueError=n_val, covered=k, coverage=p,
                     cov_mcse=np.sqrt(p * (1 - p) / R), bias=bias, sd=sd, sd0=sd0,
                     bias_over_sd=ratio, ratio_mcse=ratio_se, ratio_mcse_bs=ratio_se_bs,
                     rmse=rmse, mean_se=se.mean() if len(th) > 1 else np.nan,
                     se_over_sd=se_over_sd, sesd_mcse=sesd_se, cov_two_way=cov_tw, n_two_way=n_tw))
t = pd.DataFrame(rows)
t["cell_i"] = t.cell.map(CELL_ORDER.index)
t["arm_i"] = [ARM_ORDER.index((a, l)) for a, l in zip(t.arm, t.learner)]
t = t.sort_values(["cell_i", "units", "arm_i"]).drop(columns=["cell_i", "arm_i"]).reset_index(drop=True)
t["covers"] = t.coverage >= 0.925
t["cov_class"] = np.where(t.coverage >= 0.925, "covers", np.where(t.coverage < 0.90, "FAILS", "marginal"))
t["bias_ok"] = t.bias.abs() <= 0.2 * t.sd
t["bias_ok_ddof0"] = t.bias.abs() <= 0.2 * t.sd0
t["z_cov"] = (t.coverage - 0.925) / t.cov_mcse.replace(0, np.nan)
t["z_cov90"] = (t.coverage - 0.90) / t.cov_mcse.replace(0, np.nan)
t["z_bias"] = (t.bias_over_sd.abs() - 0.2) / t.ratio_mcse
t.to_csv(f"{ST}/challenge/a2_table.csv", index=False)

pd.set_option("display.width", 250, "display.max_rows", 500, "display.max_columns", 50)
show = ["cell", "units", "arm", "learner", "R", "raises", "covered", "coverage", "cov_mcse", "bias",
        "sd", "bias_over_sd", "rmse", "se_over_sd", "sesd_mcse", "cov_class", "bias_ok"]
fmt = {"coverage": "{:.3f}".format, "cov_mcse": "{:.4f}".format, "bias": "{:+.4f}".format,
       "sd": "{:.4f}".format, "bias_over_sd": "{:+.3f}".format, "rmse": "{:.4f}".format,
       "se_over_sd": "{:.3f}".format, "sesd_mcse": "{:.3f}".format}
print("=== FULL TABLE ===")
print(t[show].to_string(formatters=fmt))

print("\nbias_ok differs between ddof=1 and ddof=0 in", int((t.bias_ok != t.bias_ok_ddof0).sum()), "rows")

def sel(cell, units, arm, learner):
    r = t[(t.cell == cell) & (t.units == units) & (t.arm == arm) & (t.learner == learner)]
    assert len(r) == 1
    return r.iloc[0]

print("\n=== VALIDITY CHECK 1: true-nuisance arms cover and meet bias rule in every gating cell ===")
valid1 = True
for tr in ["within", "cre", "fd"]:
    for cell, units in GATING:
        r = sel(cell, units, "T", tr)
        ok = bool(r.covers and r.bias_ok and r.raises == 0)
        valid1 &= ok
        print(f"T:{tr:7s} {cell:12s} {units:4d}  cov {r.covered}/{r.R} = {r.coverage:.3f} (z vs 92.5: {r.z_cov:+.2f})"
              f"  bias/sd {r.bias_over_sd:+.3f} (z vs 0.2: {r.z_bias:+.2f})  se/sd {r.se_over_sd:.3f}  -> {'ok' if ok else 'MISS'}"
              f"{'' if r.covers else ' [coverage]'}{'' if r.bias_ok else ' [bias]'}")
print("validity check 1:", "PASS" if valid1 else "FAIL")

print("\n=== VALIDITY CHECK 2: Z fails (coverage < 90%) the quadratic cell with both learners ===")
valid2 = True
for units in (80, 160):
    for lr in ("forest", "boosting"):
        r = sel("quadratic", units, "Z", lr)
        ok = r.coverage < 0.90
        valid2 &= ok
        print(f"Z:{lr:8s} quadratic {units}: cov {r.covered}/{r.R} = {r.coverage:.3f}  bias {r.bias:+.3f}  -> {'fails (as required)' if ok else 'DOES NOT FAIL'}")
print("validity check 2:", "PASS" if valid2 else "FAIL")
print("\nSTUDY VALID:", valid1 and valid2)

print("\n=== ABSORBED CELL ===")
ab = d[d.cell == "absorbed"]
for (arm, lr), g in ab.groupby(["arm", "learner"], sort=False):
    types = g.error.fillna("<no error>").str.split(":").str[0].value_counts().to_dict()
    print(f"{arm}:{lr:8s} raises {int(g.error.notna().sum())}/20  types {types}  returned a number: {int(g.theta.notna().sum())}")
print("distinct messages by arm:")
for (arm, lr), g in ab.groupby(["arm", "learner"], sort=False):
    for m, c in g.error.fillna("<none>").str.replace(r"[-+]?\d+\.\d+(e[-+]?\d+)?", "#", regex=True).value_counts().items():
        print(f"  {arm}:{lr}: {c} x {m}")

print("\n=== CANDIDATES ===")
verdict = {}
for arm in ("A", "B", "C", "S"):
    learners = [l for a, l in ARM_ORDER if a == arm]
    absorbed_ok = all(sel("absorbed", 80, arm, l).raises_ValueError == 20 for l in learners)
    any_pass = False
    for l in learners:
        missed = []
        for cell, units in GATING:
            r = sel(cell, units, arm, l)
            why = []
            if not r.covers:
                why.append(f"coverage {r.covered}/{r.R} [{r.cov_class}]")
            if not r.bias_ok:
                why.append(f"bias/sd {r.bias_over_sd:+.3f}")
            if why:
                missed.append(f"{cell}-{units}: " + ", ".join(why))
        ok = not missed
        any_pass |= ok
        print(f"{arm}:{l:8s} gating cell-sizes passed {10 - len(missed)}/10" + ("" if ok else "\n      missed: " + "\n              ".join(missed)))
    verdict[arm] = bool(any_pass and absorbed_ok)
    print(f"  -> {arm}: a learner passes every gating cell: {any_pass}; raises ValueError 20/20 with every learner: {absorbed_ok}; "
          f"CANDIDATE {'PASSES' if verdict[arm] else 'DOES NOT PASS'} (conditional on validity)")

print("\n=== FRAGILITY: every gating/validity check within 3 MC SE of its threshold ===")
gate = t[[(c, u) in GATING for c, u in zip(t.cell, t.units)]]
for _, r in gate.iterrows():
    if r.arm == "Z" and r.cell != "quadratic":
        continue
    msgs = []
    if r.arm == "Z":
        if abs(r.z_cov90) < 3:
            msgs.append(f"coverage {r.covered}/{r.R} is {r.z_cov90:+.2f} MC SE from 90% ({(r.coverage - .90) * 100:+.1f} pts)")
    else:
        if abs(r.z_cov) < 3:
            msgs.append(f"coverage {r.covered}/{r.R} is {r.z_cov:+.2f} MC SE from 92.5% ({(r.coverage - .925) * 100:+.1f} pts; MC SE {r.cov_mcse * 100:.2f}) [{r.cov_class}]")
        if abs(r.z_cov90) < 3:
            msgs.append(f"coverage {r.covered}/{r.R} is {r.z_cov90:+.2f} MC SE from 90% (fails/marginal line)")
        if abs(r.z_bias) < 3:
            msgs.append(f"|bias/sd| {abs(r.bias_over_sd):.3f} is {r.z_bias:+.2f} MC SE from 0.2 (MC SE {r.ratio_mcse:.3f}, bootstrap {r.ratio_mcse_bs:.3f}) [{'ok' if r.bias_ok else 'MISS'}]")
    for m in msgs:
        print(f"{r.arm}:{r.learner:8s} {r.cell:12s} {r.units:4d}: {m}")

print("\n=== NON-GATING (reported apart) ===")
print(t[t.cell.isin(["few_units", "feedback"])][show].to_string(formatters=fmt))
print("\n=== two-way cluster coverage (twoway cell) ===")
print(t[(t.cell == "twoway")][["cell", "units", "arm", "learner", "coverage", "cov_two_way", "n_two_way"]].to_string())
json.dump({"valid1": bool(valid1), "valid2": bool(valid2), "verdict": verdict}, open(f"{ST}/challenge/a2_verdicts.json", "w"), indent=1)
