"""Tables and verdicts of the PanelDML study, from its draws file alone.

Reads ``draws.csv.gz`` (written by ``run.py full``) and applies section 4 of the frozen
protocol. It imports nothing from ``dml_ts`` and nothing from ``run.py``, so that the
verdicts can be recomputed by someone who has only the protocol and the draws.

Usage:
    report.py DRAWS.csv.gz [--markdown OUT.md]

Protocol, section 4:

- an arm **covers** in a cell if its 95% interval covers 2 in at least 92.5% of the
  replications, **fails** below 90%, and is **marginal** in between; a replication that
  raised counts as not covered;
- **bias rule**: |mean(theta) - 2| <= 0.2 * SD(theta), over the replications that returned;
- a candidate **passes** if, with at least one of its learners, it covers and meets the
  bias rule in every gating cell at every size, and it raises in the absorbed cell with
  every learner;
- the study is **valid** only if the three true-nuisance arms cover and meet the bias rule
  in every gating cell, and arm Z fails the quadratic cell with both learners.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import math
from collections import defaultdict
from pathlib import Path

THETA = 2.0
GATING = [
    ("linear", 80), ("linear", 160), ("quadratic", 80), ("quadratic", 160),
    ("interactive", 80), ("interactive", 160), ("uncorrelated", 160),
    ("twoway", 80), ("twoway", 160), ("unbalanced", 160),
]  # fmt: skip
CANDIDATES = {
    "A": ("basis_within", ["ridge", "lasso"]),
    "B": ("cre", ["lasso", "boosting", "forest"]),
    "C": ("first_difference", ["lasso", "boosting", "forest"]),
}
ORACLES = ["within", "cre", "fd"]


def read(path: Path) -> list[dict[str, str]]:
    with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def summarize(rows: list[dict[str, str]]) -> dict[tuple, dict[str, float]]:
    """One summary per (cell, units, arm, learner)."""
    groups: dict[tuple, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        groups[(row["cell"], int(row["units"]), row["arm"], row["learner"])].append(row)
    out = {}
    for key, members in groups.items():
        returned = [m for m in members if not m["error"]]
        estimates = [float(m["theta"]) for m in returned]
        errors = [float(m["se"]) for m in returned]
        n, k = len(members), len(estimates)
        coverage = sum(int(m["covered"]) for m in members) / n
        summary = {"replications": n, "raises": n - k, "coverage": coverage,
                   "coverage_mc_se": math.sqrt(coverage * (1 - coverage) / n)}  # fmt: skip
        if k >= 2:
            mean = sum(estimates) / k
            sd = math.sqrt(sum((e - mean) ** 2 for e in estimates) / (k - 1))
            summary.update(
                bias=mean - THETA,
                sd=sd,
                bias_over_sd=(mean - THETA) / sd if sd > 0 else math.nan,
                rmse=math.sqrt(sum((e - THETA) ** 2 for e in estimates) / k),
                se_over_sd=(sum(errors) / k) / sd if sd > 0 else math.nan,
            )
        two_way = [m for m in members if m["covered_two_way"] != ""]
        if two_way:
            summary["coverage_two_way"] = sum(int(m["covered_two_way"]) for m in members
                                              if m["covered_two_way"] != "") / n  # fmt: skip
            summary["two_way_missing"] = n - len(two_way)
        messages: dict[str, int] = defaultdict(int)
        for m in members:
            if m["error"]:
                messages[m["error"][:110]] += 1
        summary["messages"] = dict(messages)  # type: ignore[assignment]
        out[key] = summary
    return out


def covers(s: dict[str, float]) -> str:
    if s["coverage"] >= 0.925:
        return "covers"
    return "fails" if s["coverage"] < 0.90 else "marginal"


def bias_ok(s: dict[str, float]) -> bool:
    return "bias" in s and abs(s["bias"]) <= 0.2 * s["sd"]


def passes_cell(s: dict[str, float]) -> bool:
    return covers(s) == "covers" and bias_ok(s)


def verdicts(table: dict[tuple, dict[str, float]]) -> dict[str, object]:
    result: dict[str, object] = {}
    oracle_failures = [
        (cell, units, name)
        for cell, units in GATING
        for name in ORACLES
        if not passes_cell(table[(cell, units, "T", name)])
    ]
    z_quadratic = {
        (units, learner): covers(table[("quadratic", units, "Z", learner)])
        for units in (80, 160)
        for learner in ("forest", "boosting")
    }
    result["oracle_failures"] = oracle_failures
    result["z_quadratic"] = z_quadratic
    result["valid"] = not oracle_failures and all(v == "fails" for v in z_quadratic.values())
    for arm, (name, learners) in CANDIDATES.items():
        by_learner = {}
        for learner in learners:
            failed = [(c, u) for c, u in GATING if not passes_cell(table[(c, u, arm, learner)])]
            absorbed = table[("absorbed", 80, arm, learner)]
            by_learner[learner] = {
                "failed_cells": failed,
                "raises_in_absorbed": absorbed["raises"] == absorbed["replications"],
            }
        raises_everywhere = all(v["raises_in_absorbed"] for v in by_learner.values())
        passing = [k for k, v in by_learner.items() if not v["failed_cells"]]
        result[arm] = {"nuisance": name, "learners": by_learner, "passing_learners": passing,
                       "passes": bool(passing) and raises_everywhere}  # fmt: skip
    return result


def markdown(table: dict[tuple, dict[str, float]], verdict: dict[str, object], sha: str) -> str:
    lines = [f"Draws file SHA-256: `{sha}`", ""]
    lines += ["## Validity of the study", ""]
    lines.append(
        f"- True-nuisance arms failing a gating cell: {verdict['oracle_failures'] or 'none'}"
    )
    lines.append(f"- Arm Z in the quadratic cell (must fail): {verdict['z_quadratic']}")
    lines.append(f"- **The study is {'valid' if verdict['valid'] else 'NOT valid'}.**")
    lines += ["", "## Verdicts", ""]
    lines.append("| candidate | learner | gating cells not passed | raises in the absorbed cell |")
    lines.append("|---|---|---|---|")
    for arm in CANDIDATES:
        info = verdict[arm]
        for learner, v in info["learners"].items():  # type: ignore[index]
            cells = ", ".join(f"{c} {u}" for c, u in v["failed_cells"]) or "none"
            lines.append(f"| {arm} `{info['nuisance']}` | {learner} | {cells} | "  # type: ignore[index]
                         f"{'yes' if v['raises_in_absorbed'] else 'NO'} |")  # fmt: skip
    lines.append("")
    for arm in CANDIDATES:
        info = verdict[arm]
        lines.append(f"- **{arm} (`{info['nuisance']}`): "  # type: ignore[index]
                     f"{'passes' if info['passes'] else 'does not pass'}** "  # type: ignore[index]
                     f"(learners that pass every gating cell: "
                     f"{', '.join(info['passing_learners']) or 'none'})")  # type: ignore[index]  # fmt: skip
    lines += ["", "## Every cell, size, arm and learner", ""]
    lines.append("| cell | N | arm | learner | R | raises | bias | SD | bias/SD | RMSE | coverage "
                 "(MC SE) | SE/SD | verdict | bias rule | two-way coverage |")  # fmt: skip
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for (cell, units, arm, learner), s in table.items():
        if "bias" in s:
            numbers = (f"{s['bias']:+.4f} | {s['sd']:.4f} | {s['bias_over_sd']:+.3f} | "
                       f"{s['rmse']:.4f}")  # fmt: skip
            ratio = f"{s['se_over_sd']:.3f}"
            rule = "met" if bias_ok(s) else "NOT met"
        else:
            numbers, ratio, rule = " | | | ", "", ""
        two_way = f"{s['coverage_two_way']:.3f}" if "coverage_two_way" in s else ""
        lines.append(
            f"| {cell} | {units} | {arm} | {learner} | {s['replications']} | {s['raises']} | "
            f"{numbers} | {s['coverage']:.3f} ({s['coverage_mc_se']:.3f}) | {ratio} | "
            f"{covers(s)} | {rule} | {two_way} |"
        )
    lines += ["", "## Raises, by cell, arm and message", ""]
    for (cell, units, arm, learner), s in table.items():
        for message, count in s["messages"].items():  # type: ignore[attr-defined]
            lines.append(f"- {cell} {units} {arm} {learner}: {count} x `{message}`")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("draws")
    parser.add_argument("--markdown")
    args = parser.parse_args()
    path = Path(args.draws)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    table = summarize(read(path))
    verdict = verdicts(table)
    text = markdown(table, verdict, sha)
    if args.markdown:
        Path(args.markdown).write_text(text, encoding="utf-8")
    print(text.split("## Every cell")[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
