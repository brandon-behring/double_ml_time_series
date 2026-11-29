"""Part A.1 - describe the draws file. Written from the protocol alone (no report.py)."""
import os
import hashlib
import sys

import numpy as np
import pandas as pd

ST = os.environ["PANELDML_STUDY_DIR"]  # the folder with the exports and run1
F = f"{ST}/run1/draws.csv.gz"
print("sha256", hashlib.sha256(open(F, "rb").read()).hexdigest())
d = pd.read_csv(F, keep_default_na=False, na_values=[""], dtype={"error": str})
print("columns", list(d.columns))
print("dtypes\n", d.dtypes)
print("rows", len(d))

key = ["cell", "units", "arm", "learner"]
cnt = d.groupby(key, sort=False).size()
print("\n# distinct (cell,units,arm,learner):", len(cnt))
print("counts of rows per group -> number of groups:\n", cnt.value_counts())
print("\ncells x units:\n", d.groupby(["cell", "units"], sort=False).size())
print("\narm x learner pairs:", sorted(set(zip(d.arm, d.learner))))
piv = d.groupby(["cell", "units"], sort=False).apply(lambda g: len(set(zip(g.arm, g.learner))))
print("arm-learner pairs per cell-size:\n", piv)

full = key + ["replication"]
dup = d.duplicated(full, keep=False).sum()
print("\nduplicated (cell,units,arm,learner,replication) rows:", dup)
# replications run 0..R-1 exactly?
ok = d.groupby(key, sort=False).replication.apply(lambda s: sorted(s) == list(range(len(s))))
print("groups whose replications are exactly 0..R-1:", int(ok.sum()), "of", len(ok))

print("\nmissing per column:\n", d.isna().sum())
err = d.error.notna()
print("\nrows with an error message:", int(err.sum()))
print("error rows by cell:\n", d[err].groupby(["cell", "units"], sort=False).size())
num = ["theta", "se", "ci_lower", "ci_upper"]
for c in num:
    v = d[c]
    print(f"{c}: missing {int(v.isna().sum())}, non-finite among present {int((~np.isfinite(v.dropna())).sum())}")
print("rows with error AND a theta:", int((err & d.theta.notna()).sum()))
print("rows with NO error and missing theta/se:", int((~err & (d.theta.isna() | d.se.isna())).sum()))
print("se <= 0 among present:", int((d.se.dropna() <= 0).sum()), " min se", d.se.min(), " max se", d.se.max())
print("theta range", d.theta.min(), d.theta.max())
print("covered values:", d.covered.value_counts(dropna=False).to_dict())
print("covered on error rows:", d[err].covered.value_counts(dropna=False).to_dict())

# covered vs theta/se
g = d[~err].copy()
for name, z in [("1.96", 1.96), ("1.959963984540054", 1.959963984540054), ("t? 2.0", 2.0)]:
    rec = ((g.theta - z * g.se <= 2.0) & (2.0 <= g.theta + z * g.se)).astype(int)
    print(f"critical {name}: disagreements with stored covered = {int((rec != g.covered).sum())} of {len(g)}")
rec196 = ((g.theta - 1.96 * g.se <= 2.0) & (2.0 <= g.theta + 1.96 * g.se)).astype(int)
bad = g[rec196 != g.covered]
print("rows where 1.96 disagrees:\n", bad[["cell", "units", "replication", "arm", "learner", "theta", "se", "covered"]].assign(zabs=lambda x: (x.theta - 2).abs() / x.se).to_string())
# from stored interval
rec_ci = ((g.ci_lower <= 2.0) & (2.0 <= g.ci_upper)).astype(int)
print("stored ci vs covered disagreements:", int((rec_ci != g.covered).sum()))
half = (g.ci_upper - g.ci_lower) / 2 / g.se
print("half-width/se: min %.15f max %.15f" % (half.min(), half.max()))
print("max |(ci mid) - theta|:", float(((g.ci_upper + g.ci_lower) / 2 - g.theta).abs().max()))

# two-way columns
tw = d.se_two_way.notna()
print("\nrows with se_two_way:", int(tw.sum()))
print(d[tw].groupby(["cell", "units", "arm"], sort=False).size())
twc = d[d.cell == "twoway"]
print("twoway rows by arm with/without se_two_way:\n", twc.assign(has=twc.se_two_way.notna()).groupby(["arm", "has"]).size())
g2 = d[tw]
rec2 = ((g2.theta - 1.959963984540054 * g2.se_two_way <= 2) & (2 <= g2.theta + 1.959963984540054 * g2.se_two_way)).astype(int)
print("covered_two_way disagreements:", int((rec2 != g2.covered_two_way).sum()))
