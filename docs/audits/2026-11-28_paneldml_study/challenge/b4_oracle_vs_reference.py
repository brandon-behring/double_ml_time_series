"""The stored true-nuisance rows against their measured true coverages (b4_*.json): z-scores."""
import os
import json
import numpy as np
import pandas as pd
from scipy import stats
ST = os.environ["PANELDML_STUDY_DIR"]  # the folder with the exports and run1
ref = {}
for tag in ("mc_N20", "mc_N80", "mc_N160", "unbalanced_N160"):
    for r in json.load(open(f"{ST}/challenge/b4_{tag}.json"))["results"]:
        ref[(tag, r["arm"])] = r["coverage"]
t = pd.read_csv(f"{ST}/challenge/a2_table.csv")
t = t[(t.arm == "T") & (t.cell != "absorbed")]
rows = []
for _, r in t.iterrows():
    if r.cell == "unbalanced":
        p = ref[("unbalanced_N160", "fd" if r.learner == "fd" else "within")]
    else:
        key = "fd" if r.learner == "fd" else ("tw_within" if (r.cell == "twoway" and r.learner == "within") else "cre")
        p = ref[(f"mc_N{r.units}", key)]
    z = (r.covered - 1000 * p) / np.sqrt(1000 * p * (1 - p))
    lo = stats.binom.cdf(r.covered, 1000, p); hi = stats.binom.sf(r.covered - 1, 1000, p)
    rows.append((r.cell, r.units, r.learner, int(r.covered), round(100 * p, 2), round(z, 2), round(min(lo, hi), 4)))
d = pd.DataFrame(rows, columns=["cell", "units", "arm", "covered", "true_cov_%", "z", "one_sided_p"])
print(d.to_string(index=False))
dist = d[~((d.arm == "cre") & (d.cell != "twoway"))]  # within == cre outside the two-way cell
print("distinct statistics:", len(dist), " sum z^2 =", round(float((dist.z**2).sum()), 1), " (chi-square df", len(dist), "p =", round(float(stats.chi2.sf((dist.z**2).sum(), len(dist))), 3), "- statistics of one cell are dependent, so indicative only)")
print("|z| > 2.5:", dist[dist.z.abs() > 2.5].to_string(index=False))
