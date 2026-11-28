"""The PanelDML study of the frozen protocol (docs/plans/active/2026-11-27_paneldml_protocol.md).

Sections of the protocol are cited as "P2" (data), "P3" (arms), "P5" (seeds). A detail that
the protocol leaves to the harness is marked [H] here and listed in the README.

The generator below imports nothing from ``dml_ts``. Each arm group runs in its own
processes, with the package it needs first on ``PYTHONPATH``:

- ``branch``:   arms A, B, C and T, with the package of the branch that holds this file;
- ``main``:     arm Z, with an export of ``main`` (the estimator that demeans the controls);
- ``snapshot``: arm S, with an export of ``refs/snapshots/backlog-2026-11-24``.

Every group draws the same data from ``SeedSequence(20261127, spawn_key=(cell, N, r))``.

Usage (see the README for the exports and the memory guard):

    run.py pilot  --out DIR --main-export DIR --snapshot-export DIR [--jobs 15]
    run.py full   --out DIR --main-export DIR --snapshot-export DIR [--jobs 15]
    run.py worker --group G --cell C --units N --start A --stop B --out FILE   (internal)

``pilot`` runs 20 replications a cell and prints the projected time of a full run. ``full``
runs every replication, writes ``draws.csv.gz`` and prints its SHA-256. Two full runs into
two directories must give the same hash.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import subprocess
import sys
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20261127
PERIODS = 6
THETA = 2.0
N_FOLDS = 4

# P2, in the order of its table. (name, sizes, fixed effects, replications)
CELLS = [
    ("linear", (80, 160), "individual", 1000),
    ("quadratic", (80, 160), "individual", 1000),
    ("interactive", (80, 160), "individual", 1000),
    ("uncorrelated", (160,), "individual", 1000),
    ("twoway", (80, 160), "twoway", 1000),
    ("unbalanced", (160,), "individual", 1000),
    ("few_units", (20,), "individual", 1000),
    ("feedback", (160,), "individual", 1000),
    ("absorbed", (80,), "individual", 20),
]
GATING = ("linear", "quadratic", "interactive", "uncorrelated", "twoway", "unbalanced")
COLUMNS = [
    "cell", "units", "replication", "arm", "learner", "theta", "se", "ci_lower", "ci_upper",
    "covered", "se_two_way", "covered_two_way", "error",
]  # fmt: skip
ARMS = {
    "main": [("Z", "forest"), ("Z", "boosting")],
    "snapshot": [("S", "forest"), ("S", "boosting")],
    "branch": [
        ("A", "ridge"), ("A", "lasso"),
        ("B", "lasso"), ("B", "boosting"), ("B", "forest"),
        ("C", "lasso"), ("C", "boosting"), ("C", "forest"),
        ("T", "within"), ("T", "cre"), ("T", "fd"),
    ],
}  # fmt: skip


# ------------------------------------------------------------------------------ the data


def seeds(cell_index: int, units: int, replication: int) -> tuple[np.random.Generator, int]:
    """P5: the first child draws the data, the second gives the learners' and folds' seed."""
    data, learners = np.random.SeedSequence(SEED, spawn_key=(cell_index, units, replication)).spawn(
        2
    )
    return np.random.default_rng(data), int(learners.generate_state(1)[0])


def draw(cell: str, units: int, rng: np.random.Generator) -> dict[str, np.ndarray]:
    """One panel of P2, unit-major, with the generator's conditional means for arm T.

    ``l0`` and ``m0`` are the means of Y and T given the controls and the unit effect (and
    the period effect, in the two-way cell). In the feedback cell they also condition on
    the lagged outcome, which the generator uses there [H].

    The order of the draws is fixed: alpha, then z or the noise of mu, then lambda (two-way
    only), then the noise of X, e_T, e_Y, and last the cell's own draws.
    """
    unit = np.repeat(np.arange(units), PERIODS)
    date = np.tile(np.arange(PERIODS), units)
    n = units * PERIODS
    alpha = rng.normal(size=units)
    if cell == "uncorrelated":
        mu = 1.3 * rng.normal(size=units)
    else:
        mu = 1.2 * alpha + rng.normal(scale=0.5, size=units)
    period = rng.normal(size=PERIODS) if cell == "twoway" else np.zeros(PERIODS)
    a, lam = alpha[unit], period[date]
    x = mu[unit] + lam + rng.normal(size=n)  # the period effect enters X with coefficient 1
    e_t = rng.normal(size=n)
    e_y = rng.normal(size=n)

    if cell == "interactive":
        m0 = a * x
        l0 = 2.0 * m0 + a * x
        t = m0 + e_t
        y = THETA * t + a * x + e_y
    elif cell == "feedback":
        g = x**2
        t, y, m0 = np.empty(n), np.empty(n), np.empty(n)
        previous = np.zeros(units)  # Y_i,-1 = 0
        for p in range(PERIODS):
            rows = np.flatnonzero(date == p)
            m0[rows] = alpha + 0.8 * g[rows] + 0.3 * previous
            t[rows] = m0[rows] + e_t[rows]
            y[rows] = THETA * t[rows] + alpha + g[rows] + e_y[rows]
            previous = y[rows]
        l0 = THETA * m0 + a + g
    elif cell == "absorbed":
        g = x**2
        t = (alpha + 0.8 * mu**2 + rng.normal(size=units))[unit]  # one draw per unit
        m0 = t.copy()
        l0 = THETA * m0 + a + g
        y = THETA * t + a + g + e_y
    else:  # linear, quadratic, uncorrelated, twoway, unbalanced, few_units
        g = x if cell == "linear" else x**2
        m0 = a + 0.8 * g + lam
        l0 = THETA * m0 + a + g + lam
        t = m0 + e_t
        y = THETA * t + a + g + lam + e_y

    panel = {"y": y, "t": t, "x": x[:, None], "unit": unit, "date": date, "l0": l0, "m0": m0}
    if cell == "unbalanced":
        keep = rng.random(n) >= 0.2  # each unit-period dropped with probability 0.2
        panel = {k: v[keep] for k, v in panel.items()}
    return panel


# ------------------------------------------------------------------------------ the arms


def _row(fit_theta: float, se: float) -> dict[str, object]:
    half = 1.959963984540054 * se
    lower, upper = fit_theta - half, fit_theta + half
    return {
        "theta": fit_theta, "se": se, "ci_lower": lower, "ci_upper": upper,
        "covered": int(lower <= THETA <= upper),
    }  # fmt: skip


def _fit_main(panel, effects, learner, seed):
    from dml_ts.dml import PanelDML

    name = {"forest": "random_forest", "boosting": "gradient_boosting"}[learner]
    # P3: no fold option; the rows are split by position, in the generator's order.
    fit = PanelDML(
        fixed_effects=effects, cluster_se=True, model_y=name, model_t=name,
        n_folds=N_FOLDS, random_state=seed,
    ).fit(panel["y"], panel["t"], panel["x"], panel["unit"], panel["date"])  # fmt: skip
    return _row(fit.theta, fit.se)


def _fit_snapshot(panel, effects, learner, seed):
    from dml_ts.dml import PanelDML

    name = {"forest": "random_forest", "boosting": "gradient_boosting"}[learner]
    fit = PanelDML(
        fold_design="whole_unit", inference="unit_cluster", fixed_effects=effects,
        model_y=name, model_t=name, n_folds=N_FOLDS, random_state=seed,
    ).fit(panel["y"], panel["t"], panel["x"], panel["unit"], panel["date"])  # fmt: skip
    return _row(fit.theta, fit.se)


def _two_way(row, psi, unit, date):
    """P3: in the two-way cell the two-way-clustered error of the same fit is reported too."""
    from dml_ts.dml._panel import panel_standard_error

    try:
        se, _ = panel_standard_error(psi, unit, date, "two_way_cluster")
    except ValueError:
        return row  # a variance that is not positive: the columns stay empty
    half = 1.959963984540054 * se
    row["se_two_way"] = se
    row["covered_two_way"] = int(row["theta"] - half <= THETA <= row["theta"] + half)
    return row


def _branch_learner(learner: str, seed: int, on_dictionary: bool):
    """P3: the learners. A's dictionary is built by the estimator, B's and C's by the learner."""
    from sklearn.linear_model import LassoCV, RidgeCV
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures, StandardScaler

    from dml_ts.dml._utils import get_nuisance_model

    if learner == "forest":
        return get_nuisance_model("random_forest", random_state=seed)
    if learner == "boosting":
        return get_nuisance_model("gradient_boosting", random_state=seed)
    final = (
        RidgeCV(alphas=np.logspace(-3, 3, 13))
        if learner == "ridge"
        else LassoCV(cv=5, n_alphas=50, max_iter=10_000, random_state=seed)
    )
    if not on_dictionary:
        return final
    return make_pipeline(StandardScaler(), PolynomialFeatures(3, include_bias=False), final)


def _fit_candidate(panel, effects, arm, learner, seed):
    from dml_ts.dml import PanelDML

    nuisance = {"A": "basis_within", "B": "cre", "C": "first_difference"}[arm]
    fit = PanelDML(
        nuisance=nuisance,
        fixed_effects=effects,
        inference="unit_cluster",
        model_y=_branch_learner(learner, seed, on_dictionary=arm != "A"),
        model_t=_branch_learner(learner, seed, on_dictionary=arm != "A"),
        n_folds=N_FOLDS,
        random_state=seed,
    ).fit(panel["y"], panel["t"], panel["x"], panel["unit"], panel["date"])
    row = _row(fit.theta, fit.se)
    if effects == "twoway":
        scored = fit.scored_row_indices
        row = _two_way(row, fit.influence_scores, panel["unit"][scored], panel["date"][scored])
    return row


def _fit_oracle(panel, effects, transform, seed):
    """Arm T: the generator's conditional means through a candidate's transform, folds and score.

    The transforms, the folds and the score are the package's own functions; only the
    learners are replaced by the truth. Units with one row are left out, as the candidates
    leave them out.
    """
    from dml_ts.dml._panel import (
        first_difference_design,
        group_means,
        panel_standard_error,
        unit_folds,
        within_transform_fold,
    )
    from dml_ts.dml._utils import theta_via_fwl

    y, t, x, unit, date = (panel[k] for k in ("y", "t", "x", "unit", "date"))
    truth = np.column_stack((panel["l0"], panel["m0"]))
    if transform == "fd":
        rows, dy, dt, _ = first_difference_design(y, t, x, unit, date, "individual")
        targets = np.column_stack((dy, dt))
        fitted = truth[rows] - truth[rows - 1]
    else:
        rows = np.flatnonzero(np.bincount(unit)[unit] > 1)
        data = np.column_stack((y, t, truth))[rows]
        if transform == "cre":
            data = data - group_means(data, unit[rows])[unit[rows]]
        else:
            held = np.full_like(data, np.nan)
            for train, test in unit_folds(unit[rows], N_FOLDS, seed):
                held[test] = within_transform_fold(
                    data, unit[rows], date[rows], train, test, effects
                )[1]
            data = held
        targets, fitted = data[:, :2], data[:, 2:]
    yr, tr = (targets - fitted).T
    theta, _ = theta_via_fwl(
        yr, tr, treatment=t[rows], no_variation_msg="No residual treatment variation on scored rows"
    )
    psi = tr * (yr - theta * tr) / np.mean(tr**2)
    se, _ = panel_standard_error(psi, unit[rows], date[rows], "unit_cluster")
    row = _row(theta, se)
    if effects == "twoway":
        row = _two_way(row, psi, unit[rows], date[rows])
    return row


def fit_arm(group, panel, effects, arm, learner, seed):
    if group == "main":
        return _fit_main(panel, effects, learner, seed)
    if group == "snapshot":
        return _fit_snapshot(panel, effects, learner, seed)
    if arm == "T":
        return _fit_oracle(panel, effects, learner, seed)
    return _fit_candidate(panel, effects, arm, learner, seed)


# ---------------------------------------------------------------------------- the worker


def worker(group: str, cell_index: int, units: int, start: int, stop: int, out: Path) -> None:
    """Fit the group's arms on replications ``start`` to ``stop - 1`` of one cell and size."""
    warnings.simplefilter("ignore")
    import dml_ts

    # The package must be the one this group was given, not another copy on the path.
    expected = os.environ.get("PANELDML_PACKAGE_ROOT")
    origin = str(Path(dml_ts.__file__).resolve().parent.parent)
    if expected is not None and origin != str(Path(expected).resolve()):
        raise SystemExit(f"group {group} imported dml_ts from {origin}, expected {expected}")
    cell, _, effects, _ = CELLS[cell_index]
    seconds = {f"{arm}:{learner}": 0.0 for arm, learner in ARMS[group]}
    rows = []
    for replication in range(start, stop):
        rng, seed = seeds(cell_index, units, replication)
        panel = draw(cell, units, rng)
        for arm, learner in ARMS[group]:
            row = {"cell": cell, "units": units, "replication": replication,
                   "arm": arm, "learner": learner}  # fmt: skip
            began = time.perf_counter()
            try:
                row.update(fit_arm(group, panel, effects, arm, learner, seed))
            except Exception as exc:  # P4: a raise is a non-covering interval, with its message
                message = " ".join(str(exc).split())
                row.update({"covered": 0, "error": f"{type(exc).__name__}: {message}"[:300]})
            seconds[f"{arm}:{learner}"] += time.perf_counter() - began
            rows.append(row)
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=COLUMNS, lineterminator="\n")
    for row in rows:
        writer.writerow({k: _text(row.get(k, "")) for k in COLUMNS})
    out.write_text(text.getvalue(), encoding="utf-8")
    out.with_suffix(".seconds.json").write_text(json.dumps(seconds), encoding="utf-8")


def _text(value: object) -> str:
    """Floats are written with ``repr``: equal numbers give equal bytes."""
    return repr(float(value)) if isinstance(value, (float, np.floating)) else str(value)


# ------------------------------------------------------------------------ the orchestrator


def _tasks(replications: int | None, chunk: int):
    for cell_index, (cell, sizes, _, planned) in enumerate(CELLS):
        total = min(planned, replications) if replications else planned
        for units in sizes:
            for start in range(0, total, chunk):
                for group in ARMS:
                    yield group, cell_index, cell, units, start, min(start + chunk, total)


def orchestrate(args: argparse.Namespace, replications: int | None) -> int:
    out = Path(args.out)
    parts = out / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    branch = str(Path(__file__).resolve().parents[3])
    path = {"branch": branch, "main": args.main_export, "snapshot": args.snapshot_export}
    for group, root in path.items():
        if not (Path(root) / "dml_ts" / "__init__.py").is_file():
            raise SystemExit(f"no dml_ts package under {root} (group {group})")
    threads = {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}

    def run(task):
        group, cell_index, cell, units, start, stop = task
        part = parts / f"{cell_index}-{cell}-{units}-{group}-{start:04d}.csv"
        env = dict(os.environ, **threads, PYTHONPATH=path[group], DML_N_JOBS="1",
                   PYTHONDONTWRITEBYTECODE="1", PANELDML_PACKAGE_ROOT=path[group])  # fmt: skip
        command = [sys.executable, "-B", str(Path(__file__).resolve()), "worker",
                   "--group", group, "--cell", str(cell_index), "--units", str(units),
                   "--start", str(start), "--stop", str(stop), "--out", str(part)]  # fmt: skip
        began = time.perf_counter()
        done = subprocess.run(command, env=env, capture_output=True, text=True, cwd=str(out))
        return task, part, done.returncode, done.stderr[-2000:], time.perf_counter() - began

    tasks = list(_tasks(replications, args.chunk))
    began = time.perf_counter()
    failed = []
    task_seconds = 0.0
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for i, (task, _, code, stderr, elapsed) in enumerate(pool.map(run, tasks), 1):
            task_seconds += elapsed
            if code != 0:
                failed.append((task, stderr))
            if i % 60 == 0 or i == len(tasks):
                print(f"{i}/{len(tasks)} tasks, {time.perf_counter() - began:.0f} s", flush=True)
    if failed:
        for task, stderr in failed[:5]:
            print("FAILED", task, stderr, file=sys.stderr)
        return 1
    wall = time.perf_counter() - began

    seconds: dict[str, float] = {}
    for file in sorted(parts.glob("*.seconds.json")):
        for arm, value in json.loads(file.read_text(encoding="utf-8")).items():
            seconds[arm] = seconds.get(arm, 0.0) + value
    fitted = sum(seconds.values())
    summary = {"tasks": len(tasks), "jobs": args.jobs, "wall_seconds": round(wall, 1),
               "task_seconds": round(task_seconds, 1),
               "fit_seconds_by_arm": {k: round(v, 1) for k, v in sorted(seconds.items())},
               "fit_seconds": round(fitted, 1)}  # fmt: skip
    if replications:
        # Every simulated cell runs 1,000 replications (the absorbed cell runs 20 either way,
        # so this overstates a little). A full run has enough tasks to keep every worker
        # busy, so its time is the tasks' time divided by the workers; the pilot's own wall
        # time is set by its few longest tasks.
        scale = 1000 / replications
        summary["projected_full_run_hours"] = round(task_seconds * scale / args.jobs / 3600, 2)
        summary["projected_cpu_hours"] = round(task_seconds * scale / 3600, 1)
    else:
        summary["sha256"] = combine(parts, out / "draws.csv.gz")
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0


def combine(parts: Path, target: Path) -> str:
    """Sort every row by (cell, units, replication, arm, learner) and write one gzip file.

    The gzip header carries no time and no file name, so equal rows give equal bytes.
    """
    order = {cell: i for i, (cell, *_) in enumerate(CELLS)}
    arms = {pair: i for i, pair in enumerate(p for group in ARMS.values() for p in group)}
    rows = []
    for file in sorted(parts.glob("*.csv")):
        with file.open(encoding="utf-8", newline="") as handle:
            rows.extend(csv.DictReader(handle, fieldnames=COLUMNS))
    rows.sort(key=lambda r: (order[r["cell"]], int(r["units"]), int(r["replication"]),
                             arms[(r["arm"], r["learner"])]))  # fmt: skip
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    with (
        target.open("wb") as raw,
        gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as packed,
    ):
        packed.write(text.getvalue().encode("utf-8"))
    return hashlib.sha256(target.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("pilot", "full"):
        sub = commands.add_parser(name)
        sub.add_argument("--out", required=True)
        sub.add_argument("--main-export", required=True)
        sub.add_argument("--snapshot-export", required=True)
        sub.add_argument("--jobs", type=int, default=15)
        sub.add_argument("--chunk", type=int, default=20 if name == "pilot" else 50)
    sub = commands.add_parser("worker")
    sub.add_argument("--group", required=True, choices=sorted(ARMS))
    sub.add_argument("--cell", type=int, required=True)
    sub.add_argument("--units", type=int, required=True)
    sub.add_argument("--start", type=int, required=True)
    sub.add_argument("--stop", type=int, required=True)
    sub.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.command == "worker":
        worker(args.group, args.cell, args.units, args.start, args.stop, Path(args.out))
        return 0
    if args.jobs > 15:
        raise SystemExit("at most 15 workers beside this process (16 Python processes a job)")
    return orchestrate(args, 20 if args.command == "pilot" else None)


if __name__ == "__main__":
    raise SystemExit(main())
