"""Part A.3 - compare run1/report.md, number by number, with my table (a2_table.csv)."""
import os
import re

import numpy as np
import pandas as pd

ST = os.environ["PANELDML_STUDY_DIR"]  # the folder with the exports and run1
mine = pd.read_csv(f"{ST}/challenge/a2_table.csv")
text = open(f"{ST}/run1/report.md", encoding="utf-8").read()
body = text.split("## Every cell, size, arm and learner")[1].split("## Raises")[0]
rows = []
for line in body.splitlines():
    if not line.startswith("| ") or line.startswith("| cell") or line.startswith("|---"):
        continue
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    rows.append(c)
print("report table rows:", len(rows), " my rows:", len(mine))
diffs = 0
maxd = {}
for c in rows:
    cell, units, arm, learner, R, raises = c[0], int(c[1]), c[2], c[3], int(c[4]), int(c[5])
    m = mine[(mine.cell == cell) & (mine.units == units) & (mine.arm == arm) & (mine.learner == learner)]
    assert len(m) == 1, (cell, units, arm, learner)
    m = m.iloc[0]
    problems = []
    if R != m.R or raises != m.raises:
        problems.append(f"R/raises {R}/{raises} vs {m.R}/{m.raises}")
    cov = re.match(r"([\d.]+) \(([\d.]+)\)", c[10])
    pairs = [("coverage", float(cov.group(1)), m.coverage, 5e-4), ("cov_mcse", float(cov.group(2)), m.cov_mcse, 5e-4)]
    if c[6]:
        pairs += [("bias", float(c[6]), m.bias, 5e-5), ("sd", float(c[7]), m.sd, 5e-5),
                  ("bias_over_sd", float(c[8]), m.bias_over_sd, 5e-4), ("rmse", float(c[9]), m.rmse, 5e-5),
                  ("se_over_sd", float(c[11]), m.se_over_sd, 5e-4)]
    for name, theirs, my, tol in pairs:
        d = abs(theirs - my)
        maxd[name] = max(maxd.get(name, 0), d)
        if d > tol * 1.0001:
            problems.append(f"{name}: report {theirs} mine {my}")
    verdict = {"covers": "covers", "FAILS": "fails", "marginal": "marginal"}[m.cov_class]
    if c[12] != verdict:
        problems.append(f"verdict {c[12]} vs {verdict}")
    if c[6] and (c[13] == "met") != bool(m.bias_ok):
        problems.append(f"bias rule {c[13]} vs {m.bias_ok}")
    if c[14]:
        theirs = float(c[14])
        if not np.isnan(m.cov_two_way) and abs(theirs - m.cov_two_way) > 5e-4:
            problems.append(f"two-way coverage: report {theirs} (missing counted as not covered, /R) vs mine {m.cov_two_way:.4f} (over {int(m.n_two_way)} non-missing)")
    elif not np.isnan(m.cov_two_way):
        problems.append("report has no two-way coverage, mine has")
    if problems:
        diffs += 1
        print(cell, units, arm, learner, "->", "; ".join(problems))
print("rows with any difference:", diffs)
print("largest absolute differences (rounding of the report's printed digits):", {k: float(f"{v:.2g}") for k, v in maxd.items()})
head = text.split("## Every cell")[0]
print(head)
