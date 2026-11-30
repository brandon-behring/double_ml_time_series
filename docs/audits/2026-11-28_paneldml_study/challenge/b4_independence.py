"""Are the stored replications of an oracle arm independent of each other? Autocorrelation of
the t-statistic across the replication index, and correlation across cells at equal index."""
import os
import numpy as np
import pandas as pd
ST = os.environ["PANELDML_STUDY_DIR"]  # the folder with the exports and run1
d = pd.read_csv(f"{ST}/run1/draws.csv.gz", keep_default_na=False, na_values=[""], dtype={"error": str})
d = d[(d.arm == "T") & (d.cell != "absorbed")].assign(tstat=lambda x: (x.theta - 2) / x.se)
w = d.pivot_table(index="replication", columns=["cell", "units", "learner"], values="tstat")
print("lag-1..3 autocorrelation of the t-statistic over the replication index (2/sqrt(1000) = 0.063):")
for col in [("twoway", 160, "within"), ("twoway", 80, "within"), ("quadratic", 160, "fd"), ("quadratic", 160, "cre"), ("linear", 80, "cre")]:
    s = w[col].to_numpy()
    print("  ", col, [round(float(np.corrcoef(s[k:], s[:-k])[0, 1]), 3) for k in (1, 2, 3)], " SD of t", round(float(s.std(ddof=1)), 4))
c = w.corr().to_numpy()
cols = list(w.columns)
off = [(abs(c[i, j]), cols[i], cols[j]) for i in range(len(cols)) for j in range(i) if cols[i][:2] != cols[j][:2]]
off.sort(reverse=True)
print("largest |correlation| of t-statistics between DIFFERENT cell-sizes at the same replication index:", [(round(a, 3), b, e) for a, b, e in off[:3]])
print("number of cross-cell pairs:", len(off), "; share with |r| > 0.063:", round(float(np.mean([a > 0.0632 for a, _, _ in off])), 3), "(about 0.046 expected for independent series)")
