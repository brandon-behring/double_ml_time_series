"""Run the method comparison: every method on every design, many times. See README.md.

    python run.py full   --out DIR --jobs 10     the archived run (master seed of CONFIG)
    python run.py repeat --out DIR --jobs 10     its first replications again, to compare bytes
    python run.py pilot  --out DIR --jobs 10     another seed, for timing

A block of replications of one cell is written to one file, so that a stopped run resumes where
it was. ``merge`` joins the files into ``draws.csv.gz``. CONFIG is printed in the protocol,
``docs/plans/active/2026-12-23_method_comparison_protocol.md``.
"""

import argparse
import gzip
import hashlib
import io
import json
import os
import platform
import re
import time
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn
import temporalcv
from threadpoolctl import threadpool_limits

import dml_ts
from dml_ts.validation import comparison_designs as designs
from dml_ts.validation import method_comparison as comparison

TREE = Path(__file__).resolve().parents[3]
if not Path(dml_ts.__file__).resolve().is_relative_to(TREE):
    raise SystemExit(f"dml_ts was imported from {dml_ts.__file__}, not from {TREE}")

CONFIG = {
    "master_seed": 20261223,
    "pilot_seed": 902,
    "replications": 400,
    "repeated_replications": 40,
    "block": 10,
    "level": 0.95,
    "folds": 5,
    "horizons": [0, 1, 4, 8],
    "cells": [
        ["cross_section", "linear", 1000, 5],
        ["cross_section", "smooth", 1000, 5],
        ["cross_section", "interaction", 250, 5],
        ["cross_section", "interaction", 1000, 5],
        ["cross_section", "interaction", 4000, 5],
        ["cross_section", "varying effect", 1000, 5],
        ["cross_section", "weak overlap", 1000, 5],
        ["cross_section", "hidden", 1000, 5],
        ["cross_section", "many controls", 500, 5],
        ["cross_section", "interaction", 250, 2],
        ["cross_section", "interaction", 250, 10],
        ["cross_section", "interaction", 1000, 2],
        ["cross_section", "interaction", 1000, 10],
        ["time_series", "linear", 600, 5],
        ["time_series", "interaction", 200, 5],
        ["time_series", "interaction", 600, 5],
        ["time_series", "interaction", 2000, 5],
        ["time_series", "persistent", 600, 5],
        ["time_series", "feedback", 600, 5],
        ["time_series", "moving sums", 600, 5],
        ["time_series", "hidden", 600, 5],
        ["time_series", "many series", 200, 5],
        ["impulse_responses", "linear", 600, 5],
        ["impulse_responses", "interaction", 600, 5],
        ["panel", "linear", 100, 5],
        ["panel", "square", 100, 5],
        ["dynamic_treatments", "linear", 500, 5],
        ["dynamic_treatments", "interaction", 500, 5],
    ],
}
FAMILIES = {
    "cross_section": designs.CROSS_SECTION,
    "time_series": designs.TIME_SERIES,
    "impulse_responses": designs.IMPULSE_RESPONSES,
    "panel": designs.PANEL,
    "dynamic_treatments": designs.DYNAMIC_TREATMENTS,
}
THREADS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "DML_N_JOBS")
KEYS = ["family", "design", "n", "folds", "replication"]


def one_dataset(seed: int, cell: list, replication: int) -> pd.DataFrame:
    """Draw one dataset and fit every method. Cells that differ in folds only share their data."""
    family, design, n, folds = cell
    names = list(FAMILIES[family])
    stream = [seed, list(FAMILIES).index(family), names.index(design), n, replication]
    data = FAMILIES[family][design](n, np.random.default_rng(stream))
    options = {"n_folds": folds, "random_state": replication, "alpha": 1 - CONFIG["level"]}
    if family == "cross_section":
        result = comparison.compare_cross_section(
            data.Y, data.T, data.X, nuisances=data.nuisances, **options
        )
    elif family == "time_series":
        result = comparison.compare_time_series(
            data.Y, data.T, data.X, nuisances=data.nuisances, **options
        )
    elif family == "impulse_responses":
        result = comparison.compare_impulse_responses(
            data.Y, data.T, data.X, CONFIG["horizons"], **options
        )
    elif family == "panel":
        result = comparison.compare_panel(data.Y, data.T, data.X, data.unit, data.date, **options)
    else:
        result = comparison.compare_dynamic_treatments(data.Y, data.T, data.X, data.unit, **options)
    table = result.table
    if folds != CONFIG["folds"]:
        table = table[table["family"] == "DML"]  # the other methods have no folds
    at = table.get("horizon", table.get("period", pd.Series("", index=table.index)))
    return table.assign(**dict(zip(KEYS, [family, design, n, folds, replication])), at=at)


def one_block(seed: int, cell_id: int, block: int, out: Path) -> None:
    """The replications of one block of one cell, in three files written at the end."""
    cell, size = CONFIG["cells"][cell_id], CONFIG["block"]
    tables, seen = [], Counter()
    with threadpool_limits(1):
        for replication in range(block * size, (block + 1) * size):
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                tables.append(one_dataset(seed, cell, replication))
            seen.update(
                f"{w.category.__name__}: {re.sub(r'[0-9]+', '#', str(w.message))[:90]}"
                for w in caught
            )
    table = pd.concat(tables)
    stem = f"{cell_id:02d}_{block:03d}"
    columns = [*KEYS, "at", "method", "estimate", "se", "note"]
    parts = {
        f"seconds/{stem}.csv": table[[*KEYS, "at", "method", "seconds"]].to_csv(index=False),
        f"warnings/{stem}.json": json.dumps(seen, indent=1, sort_keys=True),
        f"draws/{stem}.csv": table[columns].to_csv(index=False, float_format="%.9g"),
    }
    for name, text in parts.items():  # draws last: its presence marks a finished block
        temporary = out / f"{name}.tmp"
        temporary.write_text(text)
        temporary.replace(out / name)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def merge(out: Path, seed: int, replications: int, commit: str) -> None:
    """Join the parts into the archive's files."""
    blocks = range(replications // CONFIG["block"])
    stems = [f"{c:02d}_{b:03d}" for c in range(len(CONFIG["cells"])) for b in blocks]
    header, *_ = (out / "draws" / f"{stems[0]}.csv").read_text().split("\n", 1)
    text = "\n".join(
        [header]
        + [(out / "draws" / f"{s}.csv").read_text().split("\n", 1)[1].rstrip("\n") for s in stems]
    )
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", mtime=0) as packed:
        packed.write((text + "\n").encode())
    (out / "draws.csv.gz").write_bytes(buffer.getvalue())

    seconds = pd.concat(pd.read_csv(out / "seconds" / f"{s}.csv") for s in stems)
    cell = ["family", "design", "n", "folds", "method"]
    total = seconds.groupby([*cell, "replication"], sort=False)["seconds"].sum()
    total.groupby(cell, sort=False).median().round(4).to_csv(out / "seconds.csv")

    seen: dict[str, Counter] = {}
    for stem in stems:
        family, design, n, folds = CONFIG["cells"][int(stem[:2])]
        counts = seen.setdefault(f"{family}, {design}, n={n}, folds={folds}", Counter())
        counts.update(json.loads((out / "warnings" / f"{stem}.json").read_text()))
    (out / "warnings.json").write_text(json.dumps(seen, indent=1, sort_keys=True) + "\n")

    provenance = {
        "config": CONFIG,
        "seed": seed,
        "replications": replications,
        "commit": commit,
        "sha256": {
            name: sha256(path)
            for name, path in {
                "run.py": Path(__file__),
                "method_comparison.py": Path(comparison.__file__),
                "comparison_designs.py": Path(designs.__file__),
                "draws.csv.gz": out / "draws.csv.gz",
            }.items()
        },
        "versions": {
            "python": platform.python_version(),
            **{m.__name__: m.__version__ for m in (np, pd, scipy, sklearn, temporalcv)},
        },
        "threads": {name: os.environ.get(name) for name in THREADS},
    }
    (out / "provenance.json").write_text(json.dumps(provenance, indent=1) + "\n")
    print(f"draws.csv.gz {provenance['sha256']['draws.csv.gz']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("mode", choices=["full", "repeat", "pilot"])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--jobs", type=int, required=True)
    parser.add_argument("--commit", default="", help="commit of the exported tree")
    parser.add_argument("--replications", type=int, help="pilot only")
    args = parser.parse_args()
    if any(os.environ.get(name) != "1" for name in THREADS):
        raise SystemExit(f"set {', '.join(THREADS)} to 1 before starting")
    if args.replications and args.mode != "pilot":
        raise SystemExit("--replications is for the pilot; the protocol fixes the others")
    if args.mode != "pilot" and not args.commit:
        raise SystemExit("--commit is required")
    seed = CONFIG["pilot_seed" if args.mode == "pilot" else "master_seed"]
    replications = {
        "full": CONFIG["replications"],
        "repeat": CONFIG["repeated_replications"],
        "pilot": args.replications or CONFIG["block"],
    }[args.mode]
    for part in ("draws", "seconds", "warnings"):
        (args.out / part).mkdir(parents=True, exist_ok=True)

    jobs = [
        (cell, block)
        for block in range(replications // CONFIG["block"])
        for cell in range(len(CONFIG["cells"]))
        if not (args.out / "draws" / f"{cell:02d}_{block:03d}.csv").exists()
    ]
    start = time.perf_counter()
    with ProcessPoolExecutor(args.jobs) as pool:
        running = [pool.submit(one_block, seed, *job, args.out) for job in jobs]
        for done, future in enumerate(as_completed(running), 1):
            future.result()
            if done % 20 == 0 or done == len(jobs):
                minutes = (time.perf_counter() - start) / 60
                print(f"{done} of {len(jobs)} blocks, {minutes:.1f} min", flush=True)
    merge(args.out, seed, replications, args.commit)


if __name__ == "__main__":
    main()
