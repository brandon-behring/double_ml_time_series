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
  bias rule in every gating cell at every size, and it raises ``ValueError`` in the absorbed
  cell with every learner;
- the study is **valid** only if the three true-nuisance arms cover and meet the bias rule
  in every gating cell, and arm Z fails the quadratic cell with both learners. If it is not
  valid, no verdict is drawn: the candidates' rows are then printed for information only.

Amended after run 1, on the findings of the independent challenge (README, "Changes to the
report script"): a raise of another type than ``ValueError`` no longer counts in the absorbed
cell; the two-way coverage is taken over the replications that have a two-way error, and the
number without one is printed; the cells that do not gate are printed apart; and the
candidates' rows are not printed as verdicts when the study is not valid. No number of a
gating cell changed.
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
                   "covered": sum(int(m["covered"]) for m in members),
                   "value_errors": sum(m["error"].startswith("ValueError") for m in members),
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
            # Over the replications that have a two-way error: the estimator's variance is
            # not always positive, and such a replication has no interval to count.
            summary["coverage_two_way"] = sum(int(m["covered_two_way"]) for m in two_way) / len(
                two_way
            )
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
    result["oracle_failures"] = [
        f"{name} in {cell} {units}: covered {table[(cell, units, 'T', name)]['covered']} of "
        f"{table[(cell, units, 'T', name)]['replications']} ({covers(table[(cell, units, 'T', name)])}), "
        f"bias rule {'met' if bias_ok(table[(cell, units, 'T', name)]) else 'NOT met'}"
        for cell, units, name in oracle_failures
    ]
    result["z_quadratic"] = z_quadratic
    result["valid"] = not oracle_failures and all(v == "fails" for v in z_quadratic.values())
    for arm, (name, learners) in CANDIDATES.items():
        by_learner = {}
        for learner in learners:
            failed = [(c, u) for c, u in GATING if not passes_cell(table[(c, u, arm, learner)])]
            absorbed = table[("absorbed", 80, arm, learner)]
            by_learner[learner] = {
                "failed_cells": failed,
                "raises_in_absorbed": absorbed["value_errors"] == absorbed["replications"],
            }
        raises_everywhere = all(v["raises_in_absorbed"] for v in by_learner.values())
        passing = [k for k, v in by_learner.items() if not v["failed_cells"]]
        result[arm] = {"nuisance": name, "learners": by_learner, "passing_learners": passing,
                       "passes": bool(passing) and raises_everywhere}  # fmt: skip
    return result


NOT_GATING = ("few_units", "feedback")
HEAD = [
    "| cell | N | arm | learner | R | raises | bias | SD | bias/SD | RMSE | coverage "
    "(MC SE) | SE/SD | verdict | bias rule | two-way coverage |",
    "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
]


def _row(key: tuple, s: dict[str, float]) -> str:
    cell, units, arm, learner = key
    if "bias" in s:
        numbers = (f"{s['bias']:+.4f} | {s['sd']:.4f} | {s['bias_over_sd']:+.3f} | "
                   f"{s['rmse']:.4f}")  # fmt: skip
        ratio = f"{s['se_over_sd']:.3f}"
        rule = "met" if bias_ok(s) else "NOT met"
    else:
        numbers, ratio, rule = " | | | ", "", ""
    two_way = ""
    if "coverage_two_way" in s:
        two_way = f"{s['coverage_two_way']:.3f}"
        if s["two_way_missing"]:
            two_way += f" ({s['two_way_missing']} without a two-way error)"
    return (
        f"| {cell} | {units} | {arm} | {learner} | {s['replications']} | {s['raises']} | "
        f"{numbers} | {s['coverage']:.3f} ({s['coverage_mc_se']:.3f}) | {ratio} | "
        f"{covers(s)} | {rule} | {two_way} |"
    )


def markdown(table: dict[tuple, dict[str, float]], verdict: dict[str, object], sha: str) -> str:
    valid = bool(verdict["valid"])
    failures: list[str] = verdict["oracle_failures"]  # type: ignore[assignment]
    lines = [f"Draws file SHA-256: `{sha}`", ""]
    lines += ["## Validity of the study", ""]
    lines.append("- True-nuisance arms failing a gating cell: " + ("; ".join(failures) or "none"))
    lines.append(f"- Arm Z in the quadratic cell (must fail): {verdict['z_quadratic']}")
    lines.append(f"- **The study is {'valid' if valid else 'NOT valid'}.**")
    if valid:
        lines += ["", "## Verdicts", ""]
    else:
        lines += ["", "## No verdict is drawn (protocol, section 4)", "",
                  "The rows below say what each candidate's draws show. They are printed for "
                  "information and are not verdicts of the study.", ""]  # fmt: skip
    lines.append(
        "| candidate | learner | gating cells not passed | raises ValueError in the absorbed cell |"
    )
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
        passes = bool(info["passes"])  # type: ignore[index]
        outcome = ("passes" if passes else "does not pass") if valid else (
            "would pass" if passes else "would not pass")  # fmt: skip
        lines.append(f"- **{arm} (`{info['nuisance']}`): {outcome}** "  # type: ignore[index]
                     f"(learners that pass every gating cell: "
                     f"{', '.join(info['passing_learners']) or 'none'})")  # type: ignore[index]  # fmt: skip
    lines += ["", "## Gating cells and the absorbed cell: every size, arm and learner", ""] + HEAD
    lines += [_row(key, s) for key, s in table.items() if key[0] not in NOT_GATING]
    lines += [
        "",
        "## Cells that do not gate: few units (reported only) and feedback (a violation)",
        "",
    ]
    lines += HEAD + [_row(key, s) for key, s in table.items() if key[0] in NOT_GATING]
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
    print(text.split("## Gating cells and the absorbed cell")[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
