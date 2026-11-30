"""Part B.7 - the pilot's rows (package at 5d7b79c) against the first 20 replications of run 1
(package at fdae411): same seeds, so any difference is a change of the code between the two."""
import hashlib
import os

import numpy as np
import pandas as pd

ST = os.environ["PANELDML_STUDY_DIR"]  # the folder with the exports and run1
KEY = ["cell", "units", "replication", "arm", "learner"]
run = pd.read_csv(f"{ST}/run1/draws.csv.gz", keep_default_na=False, na_values=[""], dtype={"error": str})
for name in ("draws.pilot.csv.gz", "draws.pilot2.csv.gz"):
    path = f"{ST}/pilot/{name}"
    print(f"\n== {name}: sha256 {hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]}..., mtime {pd.Timestamp(os.path.getmtime(path), unit='s')}")
    pil = pd.read_csv(path, keep_default_na=False, na_values=[""], dtype={"error": str})
    print("   rows", len(pil), "; replications per cell:", sorted(pil.groupby(['cell', 'units']).replication.nunique().unique()))
    m = pil.merge(run, on=KEY, suffixes=("_p", "_r"), how="left", indicator=True)
    print("   pilot rows found in run 1:", int((m._merge == "both").sum()), "of", len(m))
    m["d_theta"] = (m.theta_p - m.theta_r).abs()
    m["d_se"] = (m.se_p - m.se_r).abs()
    m["err_diff"] = m.error_p.fillna("") != m.error_r.fillna("")
    g = m.groupby(["cell", "arm"]).agg(rows=("d_theta", "size"), identical=("d_theta", lambda v: int((v == 0).sum())),
                                       max_d_theta=("d_theta", "max"), max_d_se=("d_se", "max"),
                                       covered_changed=("covered_p", lambda v: int((v.to_numpy() != m.loc[v.index, "covered_r"].to_numpy()).sum())),
                                       message_changed=("err_diff", "sum"))
    changed = g[(g.max_d_theta > 0) | (g.max_d_se > 0) | (g.message_changed > 0)]
    print("   (cell, arm) groups whose numbers or messages differ between the pilot and run 1:")
    print(changed.to_string() if len(changed) else "   none")
    b = m[(m.cell == "twoway") & (m.arm == "B")]
    if len(b):
        s = b.groupby(["units", "learner"]).agg(pilot_bias=("theta_p", lambda v: v.mean() - 2), run_bias=("theta_r", lambda v: v.mean() - 2),
                                                pilot_cov=("covered_p", "sum"), run_cov=("covered_r", "sum"), n=("covered_p", "size"))
        print("   arm B in the two-way cell, same 20 panels:\n", s.round(4).to_string())
print()
for f in ("pilot.log", "free-before.txt"):
    print(f, "mtime", pd.Timestamp(os.path.getmtime(f"{ST}/pilot/{f}"), unit="s"))
print("export-branch-5d7b79c mtime", pd.Timestamp(os.path.getmtime(f"{ST}/export-branch-5d7b79c"), unit="s"),
      "; export-branch-fdae411 mtime", pd.Timestamp(os.path.getmtime(f"{ST}/export-branch-fdae411"), unit="s"))
