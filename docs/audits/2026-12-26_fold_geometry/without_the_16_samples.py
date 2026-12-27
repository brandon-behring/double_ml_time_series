"""Every rule once more without the 16 samples that were drawn before the run (amendment 1, deviation).

Usage, from the repository root: python docs/audits/2026-12-26_fold_geometry/without_the_16_samples.py <draws.csv.gz>
It prints the outcomes that change. The rules of the protocol read all replications; this decides nothing.
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts import validate_fold_geometry as study  # noqa: E402

SIZE = {"A": 200, "B": 500, "F": 500}
DRAWN = {
    (name, design, SIZE[name]): 50 * place
    for place, design in enumerate(study.DESIGNS)
    for name in SIZE
    if design in study.study_cells(name)[0]
}


def rules_of(cells: dict) -> tuple[pd.DataFrame, dict]:
    summary = pd.DataFrame([study.summarize_cell(key, rows) for key, rows in cells.items()])
    rules = study.evaluate_rules(summary, study.summarize_pairs(cells))
    return rules, study.reading(rules)


def main(path: str) -> None:
    assert len(DRAWN) == 16
    cells = study.by_cell(study.read_draws(Path(path)), study.REPETITIONS)
    all_rules, whole = rules_of(cells)
    fewer = {key: rows[rows.replication != DRAWN.get(key[:3], -1)] for key, rows in cells.items()}
    left_out = sum(map(len, cells.values())) - sum(map(len, fewer.values()))
    rules, reading = rules_of(fewer)
    keys = ["prediction", "kind", *study.CELL, "outcome"]
    changed = all_rules[keys].assign(without_them=rules.outcome)[all_rules.outcome != rules.outcome]
    print(f"{len(DRAWN)} samples, {left_out:,} rows left out; {len(changed)} of {len(rules)} outcomes change")
    if len(changed):
        print(changed.to_string(index=False))
    for key in ("support", "support_if_explained"):
        print(f"{key}: {whole[key]}; without them: {reading[key]}")
    for name in study.AS_A_WHOLE:
        now, then = (x["as_a_whole"][name]["reading"] for x in (whole, reading))
        print(f"{name}: {now}; without them: {then}")


if __name__ == "__main__":
    main(sys.argv[1])
