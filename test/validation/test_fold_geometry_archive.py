"""The archived fold-geometry study (#116): files, record, rules and report belong together.

The driver's own tests are in ``test_fold_geometry.py`` and refuse every draw with the master
seed. One test here computes a few of the archived rows again, with the seed that the archive's
record names, so that a trial of these tests on another archive cannot draw with the master seed.
"""

import json
from pathlib import Path

import pandas as pd
import pytest

from scripts import validate_fold_geometry as study

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "docs/audits/2026-12-26_fold_geometry"
ALL_DRAWS = ARCHIVE / "draws.csv.gz"
STUDIES = ("A", "B", "F")


@pytest.fixture(scope="module")
def record():
    return json.loads((ARCHIVE / "provenance.json").read_text())


@pytest.fixture(scope="module")
def tables():
    """``summary.csv`` and ``pairs.csv`` with every digit that was stored."""
    names = ("summary", "pairs")
    return [pd.read_csv(ARCHIVE / f"{x}.csv", float_precision="round_trip") for x in names]


@pytest.fixture(scope="module")
def checked():
    return study.read_draws(ARCHIVE / "draws_every_50th.csv.gz")


@pytest.mark.tier1
def test_the_files_are_those_that_the_evaluation_wrote(record):
    """The table of all draws is too large for the repository; only its digest is here."""
    digests = dict(record["outputs"])
    assert len(digests.pop(ALL_DRAWS.name)) == 64
    tables = ("draws_every_50th.csv.gz", "summary.csv", "pairs.csv", "predictions.csv")
    assert set(digests) == {*tables, "report.md"}
    assert digests == {name: study.sha256(ARCHIVE / name) for name in digests}


@pytest.mark.tier1
def test_the_run_used_this_driver_this_protocol_and_the_frozen_libraries(record):
    source = record["source"]
    for name in ("script", "protocol"):
        assert source[f"{name}_sha256"] == study.sha256(ROOT / source[name]), name
    assert source["config"] == json.loads(json.dumps(study.CONFIG))
    libraries = study.DRIVER["libraries"]
    assert {name: source["versions"][name] for name in libraries} == libraries
    assert set(source["threads"].values()) == {"1"}
    assert {name: run["workers"] for name, run in record["runs"].items()} == dict.fromkeys(
        STUDIES, study.CONFIG["runs"]["workers"]
    )


@pytest.mark.tier1
def test_one_worker_gave_the_same_rows(record, checked):
    """Every 50th replication of each cell was computed again and is stored."""
    wanted = {name: range(0, study.REPETITIONS[name], 50) for name in STUDIES}
    for (name, *_), rows in checked.groupby(study.CELL, observed=True):
        assert list(rows.replication) == list(wanted[name])
    for name in STUDIES:
        found = record["one_worker_check"][name]
        designs, sizes, learners, arms = map(len, study.study_cells(name))
        assert found["rows"] == designs * sizes * learners * arms * len(wanted[name])
        assert found["rows"] == (checked.study == name).sum()
        assert found["largest_difference"] <= study.CONFIG["runs"]["one_worker_tolerance"]


@pytest.mark.tier1
def test_the_rules_the_reading_and_the_report_follow_from_the_two_tables(record, tables):
    summary, pairs = tables
    rules = study.evaluate_rules(summary, pairs)
    assert rules.to_csv(index=False) == (ARCHIVE / "predictions.csv").read_text()
    assert study.reading(rules) == record["reading"]
    assert study.report(summary, pairs, rules) == (ARCHIVE / "report.md").read_text("utf-8")


@pytest.mark.tier2
@pytest.mark.parametrize("design", study.DESIGNS)
def test_archived_rows_are_computed_again(record, checked, design):
    """One replication of each design, at sizes whose automatic bandwidths temporalcv kept.

    At 1,000 rows temporalcv 2.5.0 takes another one than the version of the protocol. Of the
    forest only one arm is computed, because all of them take 20 seconds.
    """
    seed, replication = record["source"]["config"]["master_seed"], 50 * study.DESIGNS.index(design)
    again = [study.run_task(study.Task(seed, "A", design, 200, (replication,)))]
    if design in study.study_cells("B")[0]:
        again.append(study.run_task(study.Task(seed, "B", design, 500, (replication,))))
    if design in study.study_cells("F")[0]:
        cell = ("F", design, 500, "forest", "F5")
        intervals = study.CONFIG["studies"]["F"]["intervals"]
        row = study.fit_arm("forest", "F5", study.draw(seed, *cell[:3], replication), intervals)
        key = dict(zip(study.CELL, cell, strict=True)) | {"replication": replication}
        again.append(pd.DataFrame([key | row], columns=list(study.FIELDS)))
    keys = [*study.CELL, "replication"]
    for rows in again:
        stored = rows[keys].merge(checked.astype(dict.fromkeys(study.CELL[:2], str)), on=keys)
        assert len(stored) == len(rows)
        assert study.largest_difference(rows, stored) < 1e-9


@pytest.mark.tier3
@pytest.mark.skipif(
    not ALL_DRAWS.exists(),
    reason="needs draws.csv.gz, which is attached to the release 1.2.0, in the archive's folder",
)
def test_the_two_tables_follow_from_all_draws(record, tables):
    assert study.sha256(ALL_DRAWS) == record["outputs"][ALL_DRAWS.name]
    cells = study.by_cell(study.read_draws(ALL_DRAWS), study.REPETITIONS)
    summary = pd.DataFrame([study.summarize_cell(key, rows) for key, rows in cells.items()])
    for name, table in (("summary", summary), ("pairs", study.summarize_pairs(cells))):
        assert table.to_csv(index=False) == (ARCHIVE / f"{name}.csv").read_text(), name
