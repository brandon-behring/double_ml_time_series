"""Short tables from the archived summary, written before the run so that their form does not depend on the results.
All of them are description. usage: tables_for_readme.py <folder with summary.csv, pairs.csv, predictions.csv>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

folder = Path(sys.argv[1])
s, pairs, rules = (pd.read_csv(folder / f"{x}.csv", float_precision="round_trip") for x in ("summary", "pairs", "predictions"))
s["rmse"] = np.sqrt(s.bias**2 + s.sd_bias**2 * (s.attempted - s.failed_hat - 1) / (s.attempted - s.failed_hat))
s["leak_in_sd"] = s.leak / s.sd_over_pairs
s["layout"] = s.arm.str.rstrip("0123456789")
order = list(dict.fromkeys(s.arm)); designs = list(dict.fromkeys(s.design))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 500)


def show(title, table, digits=3):
    print(f"\n## {title}\n"); print(table.round(digits).to_string())


print(rules.groupby(["prediction", "kind"], sort=False).outcome.value_counts().unstack(fill_value=0).to_string())
a = s[s.study == "A"]
g = a[a.learner == "ridge"]
show("1. ridge: the largest |leak| in SD over the three sizes, by design and arm", g.assign(x=g.leak_in_sd.abs()).pivot_table(index="design", columns="arm", values="x", aggfunc="max")[order].loc[designs])
show("2. ridge: the largest |bias| in SD over the three sizes", g.assign(x=(g.bias / g.sd_bias).abs()).pivot_table(index="design", columns="arm", values="x", aggfunc="max")[order].loc[designs])
for name in ("lag0", "default", "prewhitened", "fixed_b"):
    c = g[g.n == 500].pivot(index="design", columns="arm", values=f"coverage_{name}")
    show(f"3. ridge, 500 rows: coverage of {name}", c[order].loc[designs])
base = g[g.arm == "F5"].set_index(["design", "n"]).rmse
ratio = g.assign(x=[r.rmse / base[r.design, r.n] for r in g.itertuples()])
show("4. ridge: RMSE relative to F5, by design and size", ratio.pivot(index=["design", "n"], columns="arm", values="x")[order].loc[designs])
b = rules[rules.prediction.isin(["P2a", "P2b", "P3", "P4", "P5"])]
show("5. tknn5: predicted and measured leak, rules S and V", b[["prediction", "study", "design", "n", "arm", "statistic", "mcse", "predicted", "bound", "outcome"]].reset_index(drop=True), 5)
f = s[s.study == "F"]
show("6. forest: leak in SD", f.pivot(index="design", columns="arm", values="leak_in_sd"))
