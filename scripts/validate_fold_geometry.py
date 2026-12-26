"""Fold geometry and intervals for a scalar partially linear estimate on one series (#116).

When does the layout of the folds, or a buffer between training and scored rows, change the part of
the bias that comes from dependence between the two? And how do seven intervals cover on each
layout? The protocol ``docs/plans/active/2026-12-03_fold_geometry_protocol.md`` was frozen before
this file was written. The driver reads the protocol's Configuration block itself and refuses any
other text, so designs, arms, learners, intervals, cells, rules and predicted values cannot drift
from it. ``DRIVER`` holds what the block leaves open, and the protocol's amendment lists it.

Every arm is computed twice on the same folds: with nuisances trained on the sample, and with
nuisances trained on its twin, which has the same controls and independent copies of all other
innovations. The mean difference of the two estimates is the leak.

Commands, from the root of an export of the run's commit, in the environment of the freeze:

    pilot      five replications a cell with the pilot seed: times, memory and failures, no result
    run        one study with the master seed; a stopped run continues with the missing parts
    check      2% of a study again on one worker, compared with the stored rows
    evaluate   cells, pairs, rules and the report, from the stored rows
"""

import argparse
import gzip
import hashlib
import importlib.metadata
import itertools
import json
import math
import os
import platform
import re
import resource
import shutil
import time
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd
import scipy
import sklearn
import temporalcv
from scipy import stats
from scipy.signal import lfilter
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from temporalcv import TimeSeriesCrossValidator, newey_west_se
from threadpoolctl import threadpool_limits

import dml_ts
from dml_ts.dml._utils import cross_fit_predictions

TREE = Path(__file__).resolve().parents[1]
if not Path(dml_ts.__file__).resolve().is_relative_to(TREE):
    raise SystemExit(f"dml_ts was imported from {dml_ts.__file__}, not from {TREE}")

PROTOCOL = TREE / "docs/plans/active/2026-12-03_fold_geometry_protocol.md"
BLOCK_SHA256 = "379d8e709ce007814c721c16545a4c6ed3069981c85e51af1a01633529ee7637"


def frozen_block(path: Path = PROTOCOL) -> dict:
    """The protocol's Configuration block; any text other than the frozen one is refused."""
    blocks = re.findall(r"^```json\n(.*?)\n```", path.read_text(encoding="utf-8"), re.S | re.M)
    if len(blocks) != 1 or hashlib.sha256(blocks[0].encode()).hexdigest() != BLOCK_SHA256:
        raise SystemExit(f"{path} does not hold the Configuration block as it was frozen")
    return json.loads(blocks[0])


DRIVER = {
    "deviations": (
        "one, of sections 8 and 11: before the run, a trial of a test drew 16 samples with the "
        "master seed; it printed names of columns and no estimate (amendment 1)"
    ),
    "lock_file": "uv.lock of ca29bead9a72c905e6b15abae8dc72e956e77bc2, with temporalcv 2.2.0",
    "learner_objects": {
        "ridge": "Ridge(alpha=1.0)",
        "forest": (
            "RandomForestRegressor(n_estimators=100, max_depth=5, min_samples_leaf=10, "
            "random_state=42, n_jobs=1)"
        ),
    },
    "libraries": {
        "numpy": "2.4.6",
        "pandas": "3.0.3",
        "scipy": "1.17.1",
        "scikit-learn": "1.6.1",
        "temporalcv": "2.2.0",
    },
    "starting_values": "every recursion is at 0 in the row before the first, and s^2 of D4 at 1",
    "fixed_b_cubic": [1.9600, 2.9694, 0.4160, -0.5324],
    "per_fold_pooled_bandwidth": "weights 1 - j/(m + 1) with the pooled m; lags end with the fold",
    "coverage_interval": "Clopper-Pearson, from the attempted fits",
    "failure_touches": {
        "control_of_the_driver": "every rule",
        "replicate_in_law": "every rule on the same layout, whatever K, and every rule of D2",
    },
    "replications_per_task": {"A": 10, "B": 100, "F": 2},
    "memory_max_gib": 16,
}
CONFIG = {**frozen_block(), "driver": DRIVER}

TARGET = CONFIG["target"]
NOMINAL = CONFIG["nominal"]
BURN_IN = CONFIG["burn_in"]
CHECKS = CONFIG["checks"]
MULTIPLE = CHECKS["monte_carlo_se_multiple"]
DESIGNS = tuple(CONFIG["designs"])
SIZES = tuple(CONFIG["sizes"])
ARMS = tuple(
    f"{layout}{k}" for layout, spec in CONFIG["arms"].items() for k in spec.get("K", ("",))
)
REPETITIONS = {study: spec["repetitions"] for study, spec in CONFIG["studies"].items()}
MIRROR, MIRRORED = "D2", CONFIG["designs"]["D2"]["as"]
INTERVALS = tuple(CONFIG["intervals"])
STANDARD_ERRORS = (*INTERVALS, "per_fold_pooled_bandwidth")
CELL = ["study", "design", "n", "learner", "arm"]
MESSAGES = ("failure_hat", "failure_twin", "failure_intervals")
BANDWIDTHS = ("lag0", "default", "prewhitened", "fixed_b", "nw94_pooled")
FIELDS = (
    *CELL,
    "replication",
    "theta_hat",
    "theta_twin",
    "theta_fold_average",
    *(f"se_{name}" for name in STANDARD_ERRORS),
    *(f"bandwidth_{name}" for name in BANDWIDTHS),
    "bandwidths_nw94_per_fold",
    *MESSAGES,
)
PILOT_FIELDS = (
    "study",
    "design",
    "n",
    "first_replication",
    "replications",
    "seconds",
    "peak_memory_mib",
    "failed_fits",
    "failed_twin_fits",
    "failed_intervals",
)
THREAD_VARIABLES = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "DML_N_JOBS")
FAILURES = (ValueError, np.linalg.LinAlgError)


# ------------------------------------------------------------------------------------- designs


class Draw(NamedTuple):
    """One sample and its twin: the same controls, two outcomes and two treatments."""

    X: np.ndarray
    Y: np.ndarray
    T: np.ndarray
    Y_twin: np.ndarray
    T_twin: np.ndarray


def ar1(innovations: np.ndarray, rho: float) -> np.ndarray:
    """A first-order autoregression with unit variance, started at 0 before the first row."""
    return np.asarray(lfilter([math.sqrt(1 - rho**2)], [1.0, -rho], innovations, axis=0))


def garch(z: np.ndarray, spec: dict) -> np.ndarray:
    """The outcome error of D4, ``e = s z``, whose variance reacts more to a negative error."""
    error, variance = 0.0, 1.0
    out = np.empty(len(z))
    for i, shock in enumerate(z.tolist()):
        reaction = spec["alpha"] + spec["gamma"] * (error < 0)
        variance = spec["omega"] + reaction * error**2 + spec["beta"] * variance
        error = math.sqrt(variance) * shock
        out[i] = error
    return out


def disturbances(design: str, innovations: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The disturbances of treatment and outcome, from the two columns that the block names."""
    spec = CONFIG["designs"][design]
    first, second = innovations.T
    if design == "D0":
        return first, second
    if design.startswith("D1"):
        rho = spec["rho"]
        filtered = np.asarray(lfilter([1 - rho], [1.0, -rho], second))
        return first + 0.5 * np.concatenate(([0.0], filtered[:-1])), second
    if design.startswith("D3"):
        return ar1(first, spec["rho"]), ar1(second, spec["rho"])
    if design == "D4":
        skewed = (first**2 - 1) / math.sqrt(2)
        return np.asarray(lfilter([0.6], [1.0, -0.8], skewed)), garch(second, spec)
    if design == "D5":
        return first, ar1(second, spec["rho"])
    raise ValueError(f"unknown design {design!r}")


def draw(seed: int, study: str, design: str, n: int, replication: int) -> Draw:
    """The sample and its twin, from three independent streams (protocol, sections 5.2 and 5.6)."""
    streams = CONFIG["streams"]
    key = [seed, streams["study"][study], streams["design"][design], n, replication]
    controls, own, other = (
        np.random.Generator(np.random.PCG64(child)).standard_normal((BURN_IN + n, 2))
        for child in np.random.SeedSequence(key).spawn(3)
    )
    X = ar1(controls, CONFIG["controls"]["ar_coefficient"])
    columns = [X]
    for innovations in (own, other):
        v, e = disturbances(MIRRORED if design == MIRROR else design, innovations)
        T = v if design == "D5" else X[:, 0] + v
        columns += [TARGET * T + X[:, 1] + e, T]
    kept = [column[BURN_IN:] for column in columns]
    if design == MIRROR:
        kept = [column[::-1].copy() for column in kept]
    return Draw(*kept)


# ---------------------------------------------------------------------------- folds and learners


def folds(arm: str, n: int) -> list[tuple[np.ndarray, np.ndarray]]:
    """The training rows and the scored rows of each fold, both in the order of time."""
    rows = np.arange(n)
    if arm == "IS":
        return [(rows, rows)]
    layout, k = arm.rstrip("0123456789"), int(arm.lstrip("FPRTNb"))
    if layout == "F":
        splitter = TimeSeriesCrossValidator(n_splits=k, gap=0, expanding=True)
        return list(splitter.split(np.zeros((n, 1))))
    if layout == "P":
        return [(rows[: block[0]], block) for block in np.array_split(rows[n // 2 :], k)]
    blocks = np.array_split(rows, k)
    if layout == "R":
        centre = (k - 1) / 2  # between two blocks for an even K
        return [
            (
                np.concatenate(
                    (
                        rows[: block[0]] if i >= centre else rows[:0],
                        rows[block[-1] + 1 :] if i <= centre else rows[:0],
                    )
                ),
                block,
            )
            for i, block in enumerate(blocks)
        ]
    if layout in ("T", "Tb"):
        gap = CONFIG["arms"]["Tb"]["buffer_rows"][str(n)] if layout == "Tb" else 0
        return [
            (rows[(rows < block[0] - gap) | (rows > block[-1] + gap)], block) for block in blocks
        ]
    if layout == "N":
        return [
            (np.concatenate([b for j, b in enumerate(blocks) if abs(j - i) > 1]), block)
            for i, block in enumerate(blocks)
        ]
    raise ValueError(f"unknown arm {arm!r}")


@cache
def scored_rows(arm: str, n: int) -> int:
    """The number of rows that an arm scores."""
    return sum(len(test) for _, test in folds(arm, n))


def nearest_rows(training: np.ndarray, at: np.ndarray, k: int) -> np.ndarray:
    """Positions, in the ascending ``training``, of the ``k`` values nearest to each of ``at``.

    A tie goes to the earlier value. The nearest values of a sorted sequence are consecutive, and
    the window that starts at ``i`` has to move on while its first value is further away than the
    value after its last one.
    """
    if len(training) < k:
        raise ValueError(f"{len(training)} training rows for {k} neighbours")
    first = np.searchsorted(training[: len(training) - k] + training[k:], 2 * at, side="left")
    return first[:, None] + np.arange(k)


class LocalInTime(RegressorMixin, BaseEstimator):
    """The study's positive control: ridge, plus the mean residual of the k nearest rows in time.

    The last column of ``X`` is the row's time in its own series. It is used for nothing else.
    """

    def __init__(self, k: int = 5):
        self.k = k

    def fit(self, X, y):
        self.ridge_ = Ridge(alpha=1.0).fit(X[:, :-1], y)
        order = np.argsort(X[:, -1], kind="stable")
        self.time_ = X[order, -1]
        self.residuals_ = (y - self.ridge_.predict(X[:, :-1]))[order]
        return self

    def predict(self, X):
        near = nearest_rows(self.time_, X[:, -1], self.k)
        return self.ridge_.predict(X[:, :-1]) + self.residuals_[near].mean(axis=1)


def learner(name: str) -> BaseEstimator:
    """The learner of both nuisances. The two of the package are built here and not by name."""
    if name == "ridge":
        return Ridge(alpha=1.0)
    if name == "forest":
        return RandomForestRegressor(
            n_estimators=100, max_depth=5, min_samples_leaf=10, random_state=42, n_jobs=1
        )
    return LocalInTime(k=CONFIG["learners"][name]["k"])


# ------------------------------------------------------------------------ estimate and intervals


def held_out_residuals(
    name: str, layout: list, data: Draw, twin: bool
) -> tuple[np.ndarray, np.ndarray]:
    """Residuals of the sample's scored rows; the nuisances learn from the sample or its twin.

    Sample and twin are stacked, and training on the twin shifts the training rows into its half.
    """
    n = len(data.Y)
    X = data.X
    if isinstance(learner(name), LocalInTime):
        X = np.column_stack((X, np.arange(n, dtype=float)))
    shift = n if twin else 0
    Y_hat, T_hat = cross_fit_predictions(
        np.vstack((X, X)),
        np.concatenate((data.Y, data.Y_twin)),
        np.concatenate((data.T, data.T_twin)),
        [(train + shift, test) for train, test in layout],
        learner(name),
        learner(name),
    )
    scored = np.concatenate([test for _, test in layout])
    return data.Y[scored] - Y_hat[scored], data.T[scored] - T_hat[scored]


def slope(ry: np.ndarray, rt: np.ndarray) -> float:
    """The pooled slope of the outcome residuals on the treatment residuals."""
    square = float(rt @ rt)
    if not square > 0:
        raise ValueError("the treatment residuals do not vary")
    return float(ry @ rt) / square


def autocovariances(scores: np.ndarray, lags: int) -> np.ndarray:
    """Products of the scores at lags 0 to ``lags``, summed and divided by the number of rows."""
    size = len(scores)
    return np.array([scores[lag:] @ scores[: size - lag] for lag in range(lags + 1)]) / size


def bartlett_variance(scores: np.ndarray, bandwidth: int) -> float:
    """Long-run variance with the weights ``1 - j/(bandwidth + 1)`` and no centring."""
    lags = min(bandwidth, len(scores) - 1)
    weights = 1 - np.arange(lags + 1) / (bandwidth + 1)
    weights[1:] *= 2
    return float(weights @ autocovariances(scores, lags))


def nw94_lags(size: int) -> int:
    """How many autocovariances the bandwidth rule of Newey and West (1994) reads."""
    return math.floor(4 * (size / 100) ** (2 / 9))


def nw94_bandwidth(scores: np.ndarray) -> int:
    """The bandwidth rule of Newey and West (1994), without the prewhitening they recommend."""
    size, lags = len(scores), nw94_lags(len(scores))
    sigma = autocovariances(scores, lags)
    s0 = float(sigma[0] + 2 * sigma[1:].sum())
    if s0 == 0:
        return 0
    s1 = float(2 * (np.arange(1, lags + 1) @ sigma[1:]))
    with np.errstate(over="ignore"):
        gamma = 1.1447 * np.square(np.divide(s1, s0)) ** (1 / 3)
    return math.floor(min(gamma * size ** (1 / 3), size - 1))


def fixed_b_rows(n_s: int) -> int:
    """The truncation ``S`` of the fixed-b interval; its bandwidth in temporalcv is ``S - 1``."""
    return math.ceil(1.3 * math.sqrt(n_s))


@cache
def cosine_basis(n_s: int) -> np.ndarray:
    """Orthonormal type-II cosines, as many as Lazarus, Lewis, Stock and Watson (2018) advise."""
    terms = max(2, math.floor(0.4 * n_s ** (2 / 3)))
    phases = np.outer(np.arange(1, terms + 1), np.arange(1, n_s + 1) - 0.5)
    return math.sqrt(2 / n_s) * np.cos(np.pi * phases / n_s)


@cache
def critical_values(n_s: int) -> dict[str, float]:
    """Each interval's critical value, and the cubic that is reported beside Table I."""
    values = dict.fromkeys(INTERVALS, float(stats.norm.ppf((1 + NOMINAL) / 2)))
    values["cosine_t"] = float(stats.t.ppf((1 + NOMINAL) / 2, len(cosine_basis(n_s))))
    b = fixed_b_rows(n_s) / n_s
    grid = {float(point): value for point, value in CONFIG["table_I"].items()}
    if not min(grid) <= b <= max(grid):
        raise ValueError(f"b = {b} lies outside Table I as the block gives it")
    values["fixed_b"] = float(np.interp(b, list(grid), list(grid.values())))
    values["fixed_b_cubic"] = sum(c * b**power for power, c in enumerate(DRIVER["fixed_b_cubic"]))
    return values


def message(exc: Exception) -> str:
    """The type and message of a failure."""
    return f"{type(exc).__name__}: {exc}"


def standard_errors(scores: np.ndarray, sizes: list[int]) -> tuple[dict, dict]:
    """The standard errors and bandwidths of one fit, and the failed intervals with their reason.

    ``sizes`` are the numbers of scored rows of the folds, in the order of the scores. A standard
    error that is not finite or not positive fails its own interval and no other.
    """
    n_s = len(scores)
    parts = np.split(scores, np.cumsum(sizes)[:-1])

    def call(**options):
        fit = newey_west_se(scores, **options)
        return fit.se, fit.bandwidth

    def cosine():
        return math.sqrt(np.mean((cosine_basis(n_s) @ scores) ** 2) / n_s), None

    def pooled():
        bandwidth = nw94_bandwidth(scores)
        return math.sqrt(bartlett_variance(scores, bandwidth) / n_s), bandwidth

    def by_fold(choose):
        bandwidths = [choose(part) for part in parts]
        variance = sum(
            len(part) / n_s * bartlett_variance(part, bandwidth)
            for part, bandwidth in zip(parts, bandwidths, strict=True)
        )
        return math.sqrt(variance / n_s), " ".join(map(str, bandwidths))

    calls = {
        "lag0": lambda: call(bandwidth=0),
        "default": lambda: call(bandwidth="auto", kernel="bartlett"),
        "prewhitened": lambda: call(bandwidth="auto", kernel="bartlett", prewhiten=True),
        "cosine_t": cosine,
        "fixed_b": lambda: call(bandwidth=fixed_b_rows(n_s) - 1, kernel="bartlett"),
        "nw94_pooled": pooled,
        "nw94_per_fold": lambda: by_fold(nw94_bandwidth),
        "per_fold_pooled_bandwidth": lambda: by_fold(lambda part: nw94_bandwidth(scores)),
    }
    row: dict = {}
    failures: dict[str, str] = {}
    for name, compute in calls.items():
        try:
            se, bandwidth = compute()
        except FAILURES as exc:
            failures[name] = message(exc)
            continue
        if not (math.isfinite(se) and se > 0):
            failures[name] = f"standard error {se}"
            continue
        row[f"se_{name}"] = se
        if name in BANDWIDTHS:
            row[f"bandwidth_{name}"] = bandwidth
        elif name == "nw94_per_fold":
            row["bandwidths_nw94_per_fold"] = bandwidth
    return row, failures


def fit_arm(name: str, arm: str, data: Draw, intervals: bool) -> dict:
    """One row of the draws: the estimate, its twin and, if asked, the intervals."""
    layout = folds(arm, len(data.Y))
    row: dict = dict.fromkeys(MESSAGES, "") | {"bandwidths_nw94_per_fold": ""}
    residuals = {}
    for which, twin in (("hat", False), ("twin", True)):
        try:
            residuals[which] = held_out_residuals(name, layout, data, twin)
            theta = slope(*residuals[which])
        except FAILURES as exc:
            row[f"failure_{which}"] = message(exc)
            continue
        if math.isfinite(theta):
            row[f"theta_{which}"] = theta
        else:
            row[f"failure_{which}"] = f"estimate {theta}"
    if not intervals or "theta_hat" not in row:
        return row
    ry, rt = residuals["hat"]
    sizes = [len(test) for _, test in layout]
    edges = np.cumsum(sizes)[:-1]
    products = [part.sum() for part in np.split(ry * rt, edges)]
    squares = [part.sum() for part in np.split(rt**2, edges)]
    if all(square > 0 for square in squares):
        row["theta_fold_average"] = float(np.mean(np.divide(products, squares)))
    scores = (ry - row["theta_hat"] * rt) * rt / np.mean(rt**2)
    errors, failures = standard_errors(scores, sizes)
    row |= errors
    row["failure_intervals"] = "; ".join(f"{key} ({why})" for key, why in failures.items())
    return row


# --------------------------------------------------------------------- values predicted in advance


def first_order(design: str, n: int, arm: str, k: int) -> dict[str, float]:
    """First-order bias of the estimate and of its twin, for weights 1/k on the k nearest rows.

    These are the exact sums of the protocol's Appendix A, steps 2 to 4, for D1 and its mirror,
    evaluated on the driver's own folds and neighbours.
    """
    rho = CONFIG["designs"][MIRRORED if design == MIRROR else design]["rho"]
    direction = -1 if design == MIRROR else 1

    def g_ve(lag):
        lag = direction * lag
        return np.where(lag >= 1, 0.5 * (1 - rho) * rho ** (np.maximum(lag, 1) - 1.0), 0.0)

    def g_v(lag):
        return (lag == 0) + 0.25 * (1 - rho) / (1 + rho) * rho ** np.abs(lag).astype(float)

    leak = product = middle = square = 0.0
    for train, test in folds(arm, n):
        near = train[nearest_rows(train, test, k)]
        to_scored = near - test[:, None]
        between = near[:, :, None] - near[:, None, :]
        leak += float((g_ve(to_scored) + g_ve(-to_scored)).sum()) / k
        product += float(g_ve(between).sum()) / k**2
        middle += float(g_v(to_scored).sum()) / k
        square += float(g_v(between).sum()) / k**2
    variance = scored_rows(arm, n) * float(g_v(np.zeros(1, dtype=int))[0])
    bias = (product - leak) / (variance - 2 * middle + square)
    twin_bias = product / (variance + square)
    return {"bias": bias, "twin_bias": twin_bias, "leak": bias - twin_bias}


def predicted(table: str, design: str, n: int, arm: str) -> float:
    """A predicted value as the block writes it; D2 has the values of D1(0.8)."""
    values = CONFIG[table]
    return float(values[MIRRORED if design == MIRROR else design][str(n)][arm])


def largest_departure_from_the_block() -> float:
    """The largest difference between a predicted value of the block and its exact sum."""
    k = CONFIG["learners"]["tknn5"]["k"]
    departures = []
    for part in ("leak", "twin_bias"):
        table = f"predicted_{part}_tknn5"
        for design in CONFIG[table]:
            for n, arms in CONFIG[table][MIRRORED if design == MIRROR else design].items():
                for arm in arms:
                    value = first_order(design, int(n), arm, k)[part]
                    departures.append(abs(value - predicted(table, design, int(n), arm)))
    registered = CONFIG["working_hypothesis"]["registered_counterexample"]
    first, second = (
        first_order(registered["design"], registered["n"], arm, k)["bias"]
        for arm in registered["pair"]
    )
    departures.append(abs(first - second - registered["predicted_difference"]))
    return max(departures)


# ---------------------------------------------------------------------------------------- the runs


class Task(NamedTuple):
    """Replications of one study, design and size: the unit that a worker computes."""

    seed: int
    study: str
    design: str
    n: int
    replications: tuple[int, ...]

    @property
    def name(self) -> str:
        return f"{self.study}_{self.design}_{self.n}_{self.replications[0]:05d}"


def study_cells(study: str) -> tuple[tuple, tuple, tuple, tuple]:
    """Designs, sizes, learners and arms of a study."""
    spec = CONFIG["studies"][study]
    designs = DESIGNS if spec["designs"] == "all nine" else tuple(spec["designs"])
    arms = ARMS if spec["arms"] == "all seventeen" else tuple(spec["arms"])
    return designs, tuple(spec["sizes"]), tuple(spec["learners"]), arms


def tasks(study: str, seed: int, replications: range, per_task: int) -> list[Task]:
    """The tasks of a study, in the order in which its rows are stored."""
    designs, sizes, _, _ = study_cells(study)
    chunks = [tuple(chunk) for chunk in itertools.batched(replications, per_task)]
    return [Task(seed, study, *cell) for cell in itertools.product(designs, sizes, chunks)]


def run_task(task: Task) -> pd.DataFrame:
    """The rows of a task."""
    _, _, learners, arms = study_cells(task.study)
    intervals = CONFIG["studies"][task.study]["intervals"]
    rows = []
    for replication in task.replications:
        data = draw(task.seed, task.study, task.design, task.n, replication)
        for name, arm in itertools.product(learners, arms):
            key = dict(zip(CELL, (task.study, task.design, task.n, name, arm), strict=True))
            rows.append(key | {"replication": replication} | fit_arm(name, arm, data, intervals))
    frame = pd.DataFrame(rows, columns=list(FIELDS))
    whole = [f"bandwidth_{name}" for name in BANDWIDTHS]
    return frame.astype(dict.fromkeys(whole, "Int64"))


def time_task(task: Task) -> tuple:
    """A task's time, the worker's peak memory and its failures. The rows are not kept."""
    start = time.perf_counter()
    frame = run_task(task)
    seconds = time.perf_counter() - start
    fitted = frame[frame.failure_hat == ""]
    missing = fitted[[f"se_{name}" for name in STANDARD_ERRORS]].isna().to_numpy().sum()
    return (
        task.study,
        task.design,
        task.n,
        task.replications[0],
        len(task.replications),
        round(seconds, 3),
        round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024),
        int((frame.failure_hat != "").sum()),
        int((frame.failure_twin != "").sum()),
        int(missing) if CONFIG["studies"][task.study]["intervals"] else 0,
    )


def store_task(job: tuple[Task, Path]) -> None:
    """Compute a task and store its rows; the file gets its name when it is complete."""
    task, folder = job
    unfinished = folder / f"{task.name}.unfinished"
    run_task(task).to_csv(unfinished, index=False)
    unfinished.rename(folder / f"{task.name}.csv")


def is_complete(part: Path, task: Task) -> bool:
    """Whether a stored part holds every row of its task. A power failure can leave it empty."""
    if not part.exists() or not part.stat().st_size:
        return False
    _, _, learners, arms = study_cells(task.study)
    rows = len(task.replications) * len(learners) * len(arms)
    return len(pd.read_csv(part, usecols=["arm"])) == rows


def in_pool(function, jobs: list, workers: int, label: str) -> list:
    """Map over the jobs in order, with one numerical thread a process, and report progress."""
    results = []
    start = time.monotonic()
    step = max(1, len(jobs) // 20)

    def collect(stream):
        for result in stream:
            results.append(result)
            if len(results) % step == 0 or len(results) == len(jobs):
                minutes = (time.monotonic() - start) / 60
                print(
                    f"{label}: {len(results)} of {len(jobs)} tasks, {minutes:.1f} min", flush=True
                )

    with threadpool_limits(limits=1):
        if workers == 1:
            collect(map(function, jobs))
        else:
            with ProcessPoolExecutor(workers, None, threadpool_limits, (1,)) as pool:
                collect(pool.map(function, jobs))
    return results


def refuse_another_environment() -> None:
    """Stop unless threads, bandwidths, libraries and predicted values are the protocol's."""
    threads = {name: os.environ.get(name, "") for name in THREAD_VARIABLES}
    if set(threads.values()) != {"1"}:
        raise SystemExit(f"one numerical thread a process is part of the protocol: {threads}")
    series = np.random.default_rng(0).standard_normal(max(SIZES))
    for n_s, bandwidth in CONFIG["auto_bandwidth_by_scored_rows"].items():
        used = newey_west_se(series[: int(n_s)], bandwidth="auto", kernel="bartlett").bandwidth
        if used != bandwidth:
            raise SystemExit(
                f"temporalcv {temporalcv.__version__} uses bandwidth {used} at {n_s} scored rows, "
                f"the protocol {bandwidth}: install {DRIVER['lock_file']}"
            )
    libraries = {name: importlib.metadata.version(name) for name in DRIVER["libraries"]}
    if libraries != DRIVER["libraries"]:
        raise SystemExit(f"{libraries} are not the libraries of {DRIVER['lock_file']}")
    departure = largest_departure_from_the_block()
    if departure > 0.00001:
        raise SystemExit(f"a predicted value of the block is {departure:.7f} from its exact sum")


def memory_of_the_scope() -> dict[str, str]:
    """The memory limit of the control group this process runs in, and its peak use."""
    memory = {}
    for name in ("max", "peak"):
        try:
            group = Path("/proc/self/cgroup").read_text().strip().split("::")[-1]
            size = int((Path("/sys/fs/cgroup") / group[1:] / f"memory.{name}").read_text())
            memory[f"memory_{name}"] = f"{size // 2**20} MiB"
        except (OSError, ValueError):  # no control group, or a group without a limit
            memory[f"memory_{name}"] = "unknown"
    return memory


def sha256(path: Path) -> str:
    """The digest of a file."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_gzip(target: Path, sources: list[Path]) -> None:
    """Join CSV files under the first one's header; the same input gives the same bytes."""
    unfinished = target.with_suffix(".unfinished")
    with unfinished.open("wb") as raw, gzip.GzipFile("", "wb", fileobj=raw, mtime=0) as packed:
        for i, source in enumerate(sources):
            with (gzip.open if source.suffix == ".gz" else open)(source, "rb") as stream:
                header = stream.readline()
                if i == 0:
                    packed.write(header)
                shutil.copyfileobj(stream, packed)
    unfinished.rename(target)


def read_draws(path: Path) -> pd.DataFrame:
    """Stored rows; an empty message or list of bandwidths reads as an empty text."""
    names = dict.fromkeys(("study", "design", "learner", "arm"), "category")
    texts = dict.fromkeys((*MESSAGES, "bandwidths_nw94_per_fold"), "str")
    frame = pd.read_csv(path, dtype={**names, **texts}, float_precision="round_trip")
    return frame.fillna(dict.fromkeys(texts, ""))


def compute(study: str, seed: int, repetitions: int, output: Path, workers: int) -> Path:
    """The rows of a study. Parts that an earlier, stopped run completed are kept."""
    parts = output / "parts"
    parts.mkdir(exist_ok=True)
    every = tasks(study, seed, range(repetitions), DRIVER["replications_per_task"][study])
    missing = [task for task in every if not is_complete(parts / f"{task.name}.csv", task)]
    print(f"study {study}: {len(missing)} of {len(every)} tasks to compute", flush=True)
    in_pool(store_task, [(task, parts) for task in missing], workers, f"study {study}")
    target = output / f"draws_{study}.csv.gz"
    write_gzip(target, [parts / f"{task.name}.csv" for task in every])
    return target


def largest_difference(again: pd.DataFrame, stored: pd.DataFrame) -> float:
    """The largest absolute difference of two sets of rows, whose keys and messages must agree."""
    keys = [*CELL, "replication"]
    a, b = (
        frame.astype(dict.fromkeys(("study", "design", "learner", "arm"), str)).set_index(keys)
        for frame in (again, stored)
    )
    if not a.index.equals(b.index):
        raise ValueError("the two sets of rows have other keys or another order")
    largest = 0.0
    for column in a.columns:
        if column in MESSAGES or column == "bandwidths_nw94_per_fold":
            if not (a[column] == b[column]).all():
                raise ValueError(f"{column} differs")
            continue
        x, y = (frame[column].to_numpy(float, na_value=np.nan) for frame in (a, b))
        if not np.array_equal(np.isnan(x), np.isnan(y)):
            raise ValueError(f"{column} is missing in other rows")
        if np.isfinite(x).any():
            largest = max(largest, float(np.nanmax(np.abs(x - y))))
    return largest


def one_worker_check(study: str, seed: int, repetitions: int) -> pd.DataFrame:
    """Every 50th replication computed again, in this process."""
    every = tasks(study, seed, range(0, repetitions, 50), repetitions)
    return pd.concat([run_task(task) for task in every], ignore_index=True)


def agreement(output: Path, study: str) -> dict:
    """The rows of the one-worker check against the stored ones; a difference stops (section 8)."""
    again = read_draws(output / f"check_{study}.csv")
    stored = read_draws(output / f"draws_{study}.csv.gz")
    try:
        difference = largest_difference(again, stored[stored.replication % 50 == 0])
    except ValueError as exc:
        raise SystemExit(f"study {study}: one worker gives other rows: {exc}") from exc
    if difference > CONFIG["runs"]["one_worker_tolerance"]:
        raise SystemExit(f"study {study}: one worker gives another number, by {difference}")
    return {"rows": len(again), "largest_difference": difference}


# ---------------------------------------------------------------------------- cells, pairs, rules


def mean_and_error(values: np.ndarray) -> tuple[float, float, float]:
    """Mean, sample standard deviation and Monte Carlo standard error of the mean."""
    if len(values) < 2:
        return (float(values.mean()) if len(values) else np.nan), np.nan, np.nan
    sd = float(np.std(values, ddof=1))
    return float(np.mean(values)), sd, sd / math.sqrt(len(values))


def exact_interval(count: int, attempted: int) -> tuple[float, float]:
    """The Clopper-Pearson 95% interval of a share."""
    low = stats.beta.ppf(0.025, count, attempted - count + 1) if count else 0.0
    high = stats.beta.ppf(0.975, count + 1, attempted - count) if count < attempted else 1.0
    return float(low), float(high)


def covers(theta: np.ndarray, se: np.ndarray, critical: float) -> np.ndarray:
    """Whether each interval holds the target; a missing number does not."""
    return np.abs(theta - TARGET) <= critical * se


def summarize_cell(key: tuple, rows: pd.DataFrame) -> dict:
    """One line of ``summary.csv``: every mean with its Monte Carlo standard error (``mcse``).

    ``failed_`` counts the attempted fits without that estimate or interval, so a failed fit is
    in the count of each of its intervals.
    """
    study, _, n, _, arm = key
    attempted = len(rows)
    hat, twin = rows.theta_hat.to_numpy(float), rows.theta_twin.to_numpy(float)
    good_hat, good_twin = np.isfinite(hat), np.isfinite(twin)
    both, fitted = good_hat & good_twin, int(good_hat.sum())
    line = dict(zip(CELL, key, strict=True)) | {
        "attempted": attempted,
        "failed_hat": int((~good_hat).sum()),
        "failed_twin": int((~good_twin).sum()),
        "pairs": int(both.sum()),
        "sd_over_pairs": mean_and_error(hat[both])[1],
    }
    for name, values in (
        ("bias", hat[good_hat] - TARGET),
        ("twin_bias", twin[good_twin] - TARGET),
        ("leak", (hat - twin)[both]),
    ):
        line[name], line[f"sd_{name}"], line[f"mcse_{name}"] = mean_and_error(values)
    if not CONFIG["studies"][study]["intervals"]:
        return line
    average = rows.theta_fold_average.to_numpy(float)
    average = average[np.isfinite(average)] - TARGET
    line["fold_average_bias"], _, line["mcse_fold_average_bias"] = mean_and_error(average)
    line["scored_rows"] = scored_rows(arm, n)
    errors = {name: rows[f"se_{name}"].to_numpy(float) for name in STANDARD_ERRORS}
    for name, se in errors.items():
        found = np.isfinite(se)
        line[f"failed_{name}"] = int((~found).sum())
        line[f"se_{name}"], _, line[f"mcse_se_{name}"] = mean_and_error(se[found])
    for name, critical in critical_values(scored_rows(arm, n)).items():
        se = errors[name.removesuffix("_cubic")]
        covered = int(covers(hat, se, critical).sum())
        low, high = exact_interval(covered, attempted)
        line |= {
            f"covered_{name}": covered,
            f"coverage_{name}": covered / attempted,
            f"coverage_of_successful_fits_{name}": covered / fitted if fitted else np.nan,
            f"low_{name}": low,
            f"high_{name}": high,
            f"nominal_inside_{name}": low <= NOMINAL <= high,
        }
    for name in ("per_fold_pooled_bandwidth", "nw94_per_fold"):
        found = np.isfinite(errors["nw94_pooled"]) & np.isfinite(errors[name])
        own, pooled = errors[name][found], errors["nw94_pooled"][found]
        line[f"both_{name}"] = len(own)
        line[f"change_{name}"], _, line[f"mcse_change_{name}"] = mean_and_error(own - pooled)
        line[f"ratio_{name}"] = float(own.mean() / pooled.mean()) if len(own) else np.nan
    return line


def by_cell(draws: pd.DataFrame, repetitions: dict[str, int]) -> dict[tuple, pd.DataFrame]:
    """The rows of each cell in the block's order; every replication has to be there, in order."""
    found = dict(iter(draws.groupby(CELL, observed=True)))
    cells = {}
    for study, wanted in repetitions.items():
        for cell in itertools.product((study,), *study_cells(study)):
            rows = found.pop(cell, None)
            if rows is None or not np.array_equal(rows.replication, np.arange(wanted)):
                raise ValueError(f"cell {cell} does not hold replications 0 to {wanted - 1}")
            cells[cell] = rows
    if found:
        raise ValueError(f"rows of unknown cells: {list(found)[:3]}")
    return cells


def is_short(design: str, n: int, k: int) -> bool:
    """Whether a block has at most three times the range of the cross-covariance."""
    if not design.startswith("D1") and design != MIRROR:
        return False
    rho = CONFIG["designs"][MIRRORED if design == MIRROR else design]["rho"]
    return n / k <= 3 / (1 - rho)


def summarize_pair(cells: dict, learner_name: str, design: str, n: int, buffered: str) -> dict:
    """Section 7: a two-sided arm minus the arm with a buffer, on the same draws of study A."""
    k = int(buffered.lstrip("NTb"))
    first, second = (cells["A", design, n, learner_name, arm] for arm in (f"T{k}", buffered))
    a, b = first.theta_hat.to_numpy(float), second.theta_hat.to_numpy(float)
    good = np.isfinite(a) & np.isfinite(b)
    line: dict = {"learner": learner_name, "design": design, "n": n, "two_sided": f"T{k}"}
    line |= {"buffered": buffered, "short": is_short(design, n, k)}
    line |= {"attempted": len(a), "read": int(good.sum()), "sd": mean_and_error(a[good])[1]}
    differences = {
        "difference": a - b,
        "squared_error_difference": (a - TARGET) ** 2 - (b - TARGET) ** 2,
    }
    critical = critical_values(n)
    for name in INTERVALS:
        own, other = (
            covers(theta, rows[f"se_{name}"].to_numpy(float), critical[name]).astype(float)
            for theta, rows in ((a, first), (b, second))
        )
        differences[f"coverage_difference_{name}"] = own - other
    for name, values in differences.items():
        line[name], _, line[f"mcse_{name}"] = mean_and_error(values[good])
    return line


def summarize_pairs(cells: dict) -> pd.DataFrame:
    """The 324 pairs of section 7."""
    designs, sizes, learners, _ = study_cells("A")
    buffered = [arm for arm in ARMS if arm.startswith(("Tb", "N"))]
    every = itertools.product(learners, designs, sizes, buffered)
    return pd.DataFrame([summarize_pair(cells, *pair) for pair in every])


PASS, FAIL, UNDETERMINED, UNREADABLE = "pass", "fail", "undetermined", "unreadable"
OUTCOMES = (PASS, FAIL, UNDETERMINED, UNREADABLE)
CONTROL, REPLICATE, AT_RISK = "control_of_the_driver", "replicate_in_law", "at_risk"


def judge(rule: str, mean: float, mcse: float, sd: float = np.nan, q: float = np.nan):
    """The bound and the outcome of the rules on a mean, Z, M, S and V (section 6.1)."""
    if rule == "Z":
        bound = max(MULTIPLE * mcse, CHECKS["no_leak_sd_share"] * sd)
        return bound, PASS if abs(mean) <= bound else FAIL
    if rule == "M":
        return judge_materiality(mean, mcse, CHECKS["immaterial_sd_share"] * sd)
    if rule == "S":
        return -MULTIPLE * mcse, PASS if mean < -MULTIPLE * mcse else FAIL
    if rule == "V":
        bound = MULTIPLE * mcse + CHECKS["value_tolerance"] * abs(q)
        return bound, PASS if abs(mean - q) <= bound else FAIL
    raise ValueError(f"unknown rule {rule!r}")


def judge_materiality(mean: float, mcse: float, bound: float) -> tuple[float, str]:
    """Shown immaterial (pass), shown material (fail), or undetermined."""
    if abs(mean) + MULTIPLE * mcse <= bound:
        return bound, PASS
    return bound, FAIL if abs(mean) - MULTIPLE * mcse > bound else UNDETERMINED


def judge_count(rule: str, covered: int, failed: int, threshold: int = 0):
    """Rules C and U: what is counted, the bound, and the outcome."""
    if rule == "C":
        low, high = CHECKS["coverage_band_of_1000"]
        return covered, low, PASS if low <= covered <= high else FAIL
    return covered + failed, threshold, PASS if covered + failed < threshold else FAIL


def too_many_failed(read: float, attempted: float) -> bool:
    """Whether more than 2% of what a rule reads failed."""
    return attempted - read > CHECKS["max_failed_share"] * attempted


def same_when_reversed(arm: str) -> bool:
    """Whether an arm's layout stays as it is when the order of the rows is reversed."""
    return not arm.startswith(("F", "P"))


def cells_of(prediction: str):
    """The cells of study, design, size, learner and arm that a prediction reads, in order."""
    spec = CONFIG["predictions"][prediction]
    designs, sizes, learners, arms = study_cells(spec["study"])
    chosen = spec.get("designs", designs)
    if not isinstance(chosen, dict):
        chosen = dict.fromkeys(chosen, spec.get("sizes", sizes))
    named = {
        "all seventeen": ARMS,
        "the sixteen cross-fitted arms": tuple(arm for arm in ARMS if arm != "IS"),
    }
    wanted = spec.get("arms", arms)
    wanted = named[wanted] if isinstance(wanted, str) else wanted
    for design, own_sizes in chosen.items():
        for n, name, arm in itertools.product(own_sizes, spec.get("learners", learners), wanted):
            yield (spec["study"], design, n, name, arm)


def kind_of(prediction: str, design: str, arm: str) -> str:
    """The kind of a rule: a replicate in law, or the prediction's other kind."""
    kinds = list(CONFIG["predictions"][prediction]["kinds"])
    if REPLICATE in kinds and design.startswith(MIRROR) and same_when_reversed(arm):
        return REPLICATE
    return next(kind for kind in kinds if kind != REPLICATE)


def evaluate_rules(summary: pd.DataFrame, pairs: pd.DataFrame) -> pd.DataFrame:
    """The 625 rules of sections 6 and 7, each with what it read, its bound and its outcome."""
    lines: list[dict] = []
    cells = dict(zip(summary[CELL].itertuples(False, None), records(summary), strict=True))

    def add(prediction, kind, rule, cell, statistic, bound, outcome, unreadable, **extra):
        blank = {"interval": "", "mcse": np.nan, "sd": np.nan, "predicted": np.nan}
        blank["upper_bound"] = CHECKS["coverage_band_of_1000"][1] if rule == "C" else np.nan
        lines.append(
            {"prediction": prediction, "kind": kind, "rule": rule}
            | dict(zip(CELL, cell, strict=True))
            | {"statistic": statistic}
            | blank
            | extra
            | {"bound": bound, "outcome": UNREADABLE if unreadable else outcome}
        )

    book = CONFIG["predictions"]
    for prediction in ("P1", "P2a", "P2b", "P3", "P5", "P6a", "P6b", "P7", "P8"):
        name, value = ("twin_bias", "twin_bias") if prediction == "P8" else ("leak", "leak")
        rule = book[prediction]["rule"].split()[0]
        for cell in cells_of(prediction):
            _, design, n, _, arm = cell
            line = cells[cell]
            q = predicted(f"predicted_{value}_tknn5", design, n, arm) if rule == "V" else np.nan
            read = line["attempted"] - line["failed_twin"] if name == "twin_bias" else line["pairs"]
            sd = line["sd_twin_bias"] if name == "twin_bias" else line["sd_over_pairs"]
            mean, mcse = line[name], line[f"mcse_{name}"]
            bound, outcome = judge(rule, mean, mcse, sd, q)
            unreadable = too_many_failed(read, line["attempted"])
            kind = kind_of(prediction, design, arm)
            extra = {"mcse": mcse, "sd": sd, "predicted": q}
            add(prediction, kind, rule, cell, mean, bound, outcome, unreadable, **extra)

    (against,) = book["P4"]["designs"]
    for n, arm in itertools.product(book["P4"]["sizes"], book["P4"]["arms"]):
        second, first = (cells["B", d, n, "tknn5", arm] for d in against.split(" against "))
        mcse = math.hypot(first["mcse_leak"], second["mcse_leak"])
        q = predicted("predicted_leak_tknn5", MIRROR, n, arm)
        bound = MULTIPLE * mcse + CHECKS["direction_tolerance"] * abs(q)
        difference = second["leak"] - first["leak"]
        outcome = PASS if abs(difference) <= bound else FAIL
        unreadable = any(too_many_failed(c["pairs"], c["attempted"]) for c in (first, second))
        kind, cell = kind_of("P4", against, arm), ("B", against, n, "tknn5", arm)
        extra = {"mcse": mcse, "predicted": q}
        add("P4", kind, "direction", cell, difference, bound, outcome, unreadable, **extra)

    for prediction in ("P9a", "P9b", "P9c"):
        spec = book[prediction]
        for cell, interval in itertools.product(cells_of(prediction), spec["intervals"]):
            line = cells[cell]
            failed = line[f"failed_{interval}"]
            threshold = spec.get("fewer_than_of_1000", {}).get(interval, 0)
            counted = judge_count(spec["rule"], line[f"covered_{interval}"], failed, threshold)
            unreadable = too_many_failed(line["attempted"] - failed, line["attempted"])
            kind = kind_of(prediction, cell[1], cell[4])
            add(prediction, kind, spec["rule"], cell, *counted, unreadable, interval=interval)

    for cell in cells_of("P10a"):
        line, name = cells[cell], "per_fold_pooled_bandwidth"
        mean, mcse = line[f"change_{name}"], line[f"mcse_change_{name}"]
        bound, outcome = judge("S", mean, mcse)
        unreadable = too_many_failed(line[f"both_{name}"], line["attempted"])
        kind, extra = kind_of("P10a", cell[1], cell[4]), {"mcse": mcse, "interval": name}
        add("P10a", kind, "S", cell, mean, bound, outcome, unreadable, **extra)
    for cell in cells_of("P10b"):
        line, name = cells[cell], "nw94_per_fold"
        departure, bound = line[f"ratio_{name}"] - 1, CHECKS["per_fold_equal_tolerance"]
        outcome = PASS if abs(departure) <= bound else FAIL
        unreadable = too_many_failed(line[f"both_{name}"], line["attempted"])
        kind = kind_of("P10b", cell[1], cell[4])
        add("P10b", kind, "ratio", cell, departure, bound, outcome, unreadable, interval=name)

    share = CHECKS["material_sd_share"]
    registered = CONFIG["working_hypothesis"]["registered_counterexample"]
    for pair in records(pairs):
        arms = (pair["two_sided"], pair["buffered"])
        cell = ("A", pair["design"], pair["n"], pair["learner"], " - ".join(arms))
        mean, mcse, sd = pair["difference"], pair["mcse_difference"], pair["sd"]
        unreadable = too_many_failed(pair["read"], pair["attempted"])
        extra = {"mcse": mcse, "sd": sd}
        if pair["learner"] == "ridge" and not pair["short"]:
            ((kind, _),) = CONFIG["working_hypothesis"]["ridge"]["kinds"].items()
            bound, outcome = judge_materiality(mean, mcse, share * sd)
            add("H, ridge", kind, "M at 0.10 SD", cell, mean, bound, outcome, unreadable, **extra)
        if cell[1:4] == (registered["design"], registered["n"], registered["learner"]) and arms == (
            tuple(registered["pair"])
        ):
            bound = min(-MULTIPLE * mcse, -share * sd)
            outcome = PASS if mean < bound else FAIL
            extra["predicted"] = registered["predicted_difference"]
            rule = "negative and material"
            add("H, counterexample", AT_RISK, rule, cell, mean, bound, outcome, unreadable, **extra)
    return pd.DataFrame(lines)


def records(frame: pd.DataFrame) -> list[dict]:
    """The rows of a frame as dictionaries."""
    return frame.to_dict("records")


SUPPORTING = ("P2a", "P2b", "P3", "P4", "P5", "P8")
AS_A_WHOLE = ("P6a", "P7", "H, ridge")


def events(rules: pd.DataFrame) -> set[tuple[str, str, int]]:
    """The groups of a study, a design and a size whose draws the rules read."""
    return {
        (study, design, n)
        for study, names, n in zip(rules.study, rules.design, rules.n, strict=True)
        for design in names.split(" against ")
    }


def unexplained(rules: pd.DataFrame) -> pd.DataFrame:
    """The failed controls, and the failed replicates whose original did not fail with them.

    A replicate in law that fails together with its original is read as the original's kind says
    (section 6.1). P4 compares the two cells in one rule, so that its replicates have no original.
    """
    failed = rules[rules.outcome.isin((FAIL, UNREADABLE))]
    cells = list(zip(failed.prediction, failed.design, failed.n, failed.learner, failed.arm))
    alone = [
        kind == CONTROL or (kind == REPLICATE and (prediction, MIRRORED, *where) not in cells)
        for kind, (prediction, _, *where) in zip(failed.kind, cells, strict=True)
    ]
    return failed[np.array(alone, dtype=bool)]


def layouts(arm: str) -> set[str]:
    """The layout of an arm without its number of folds, or the two layouts of a pair."""
    return {name.rstrip("0123456789") for name in arm.split(" - ")}


def touched(rules: pd.DataFrame, failures: pd.DataFrame) -> np.ndarray:
    """Which rules the unexplained failures touch, as ``DRIVER["failure_touches"]`` defines it.

    The prediction of a control holds for any folds (Appendix A, step 5), so its failure does not
    point to the folds of its arm but to what more cells use. A replicate compares D2 with its
    original on one layout, so its failure points to that layout or to the draw of D2.
    """
    if (failures.kind == CONTROL).any():
        return np.ones(len(rules), dtype=bool)
    stopped = set().union(*map(layouts, failures.arm))
    either = [
        design.startswith(MIRROR) or not stopped.isdisjoint(layouts(arm))
        for design, arm in zip(rules.design, rules.arm, strict=True)
    ]
    return np.array(either, dtype=bool) & bool(stopped)


def verdict(rules: pd.DataFrame, stopped: np.ndarray, holds: str, fails: str) -> str:
    """What a set of rules says while the ``stopped`` ones may not be interpreted."""
    if ((rules.outcome == FAIL) & ~stopped).any():
        return fails
    return holds if (rules.outcome == PASS).all() and not stopped.any() else "not decided"


def names_of(rules: pd.DataFrame) -> list[str]:
    """Rules by their prediction and their cell."""
    return [
        f"{r['prediction']} ({r['design']}, {r['n']} rows, {r['learner']}, {r['arm']})"
        for r in records(rules)
    ]


def reading(rules: pd.DataFrame) -> dict:
    """Support, and immateriality read as a whole, as section 6.1 defines them.

    An unexplained failure of a control or a replicate stops the reading of what it touches. None
    is taken as explained here: what explains it is for the words beside the report, and the
    readings ``if_explained`` are the ones after that.
    """
    failures = unexplained(rules)
    supporting = rules[rules.prediction.isin(SUPPORTING) & (rules.kind == AT_RISK)]

    def now_and_if_explained(part: pd.DataFrame, holds: str, fails: str) -> tuple[str, str]:
        now = verdict(part, touched(part, failures), holds, fails)
        return now, verdict(part, np.zeros(len(part), dtype=bool), holds, fails)

    support, support_if_explained = now_and_if_explained(supporting, "supported", "not supported")
    whole = {}
    for prediction in AS_A_WHOLE:
        part = rules[rules.prediction == prediction]
        now, if_explained = now_and_if_explained(part, "holds", "fails")
        whole[prediction] = {name: int((part.outcome == name).sum()) for name in OUTCOMES}
        whole[prediction] |= {"reading": now, "reading_if_explained": if_explained}
    return {
        "rules": len(rules),
        "outcomes": {outcome: int((rules.outcome == outcome).sum()) for outcome in OUTCOMES},
        "supporting_rules": len(supporting),
        "supporting_rules_passed": int((supporting.outcome == PASS).sum()),
        "supporting_rules_failed": names_of(supporting[supporting.outcome == FAIL]),
        "supporting_rules_unreadable": names_of(supporting[supporting.outcome == UNREADABLE]),
        "unexplained_failures": names_of(failures),
        "support": support,
        "support_if_explained": support_if_explained,
        "as_a_whole": whole,
    }


# ------------------------------------------------------------------------------------- the report


def markdown(header: list[str], rows: list[list[str]], left: int = 1) -> list[str]:
    """A Markdown table; the first ``left`` columns are aligned to the left."""
    marks = ["---" if i < left else "---:" for i in range(len(header))]
    return ["| " + " | ".join(line) + " |" for line in (header, marks, *rows)] + [""]


def signed(value: float, digits: int = 5) -> str:
    """A signed number, or a dash where there is none."""
    return "-" if pd.isna(value) else f"{value:+.{digits}f}"


def words(name: str) -> str:
    """An identifier as words."""
    return name.replace("_", " ")


RULE_HEADER = ["Prediction", "Kind", "Rule", "Learner", "Arm", "Statistic", "MCSE", "SD"]
RULE_HEADER += ["Predicted", "Bound", "Outcome"]


def rule_row(rule: dict) -> list[str]:
    """A rule as a row of a table. The cell's study, design and size are in the heading."""
    if rule["rule"] == "C":
        statistic, bound = (
            str(rule["statistic"]),
            "{} to {}".format(*CHECKS["coverage_band_of_1000"]),
        )
    elif rule["rule"] == "U":
        statistic, bound = str(rule["statistic"]), f"below {rule['bound']}"
    else:
        statistic, bound = signed(rule["statistic"]), signed(rule["bound"])
    arm = rule["arm"] + (f", {rule['interval']}" if rule["interval"] else "")
    row = [rule["prediction"], words(rule["kind"]), rule["rule"], rule["learner"], arm, statistic]
    row += ["-" if pd.isna(rule[name]) else f"{rule[name]:.5f}" for name in ("mcse", "sd")]
    return [*row, signed(rule["predicted"]), bound, rule["outcome"]]


def rule_tables(rules: pd.DataFrame) -> list[str]:
    """The rules in one table for each study, design and size."""
    lines = []
    for (study, design, n), part in rules.groupby(["study", "design", "n"], sort=False):
        lines += [f"**Study {study}, {design}, {n} rows**", ""]
        lines += markdown(RULE_HEADER, [rule_row(rule) for rule in records(part)], 5)
    return lines


def report(summary: pd.DataFrame, pairs: pd.DataFrame, rules: pd.DataFrame) -> str:
    """Every rule and every cell, failures first (protocol, sections 6.1, 7 and 9)."""
    read = reading(rules)
    failed = rules[rules.outcome.isin((FAIL, UNREADABLE))]
    by_prediction = [
        f"{prediction} ({len(part)} of {(rules.prediction == prediction).sum()})"
        for prediction, part in failed.groupby("prediction", sort=False)
    ]
    tally = read["outcomes"]
    with_failures = int((summary.failed_hat[summary.failed_default.notna()] > 0).sum())
    lines = [
        "# Fold geometry: every rule and every cell",
        "",
        f"Of {read['rules']} rules {tally[PASS]} passed, {tally[FAIL]} failed, "
        f"{tally[UNDETERMINED]} are undetermined and {tally[UNREADABLE]} unreadable. "
        + (
            f"Failed or unreadable: {', '.join(by_prediction)}, in "
            f"{len(events(failed))} groups of a study, a design and a size. "
            if by_prediction
            else ""
        )
        + f"Of the {read['supporting_rules']} at-risk rules on which the support of the "
        f"derivation rests, {read['supporting_rules_passed']} passed; the derivation is "
        f"**{read['support']}**. Deviations from the protocol: {DRIVER['deviations']}.",
        "",
        "Written by `scripts/validate_fold_geometry.py evaluate` from the stored draws. Do not "
        "edit. The protocol is `docs/plans/active/2026-12-03_fold_geometry_protocol.md`.",
        "",
        "## Support of the derivation",
        "",
        "A failed control of the driver touches every rule. A replicate in law that failed "
        "without its original touches every rule on the same layout, whatever the number of "
        "folds, and every rule of D2. What is touched stays undecided until the failure is "
        "explained. Chance is not an explanation, and nothing is explained here. If every such "
        f"failure were explained, the derivation would be {read['support_if_explained']}.",
        "",
        *(
            f"- {title}: {'; '.join(read[key]) or 'none'}."
            for title, key in (
                ("Failed at-risk rules", "supporting_rules_failed"),
                ("Unreadable at-risk rules", "supporting_rules_unreadable"),
                ("Unexplained failures of controls and replicates", "unexplained_failures"),
            )
        ),
        "",
        "## Rules by prediction",
        "",
    ]
    rows = []
    for (prediction, kind), part in rules.groupby(["prediction", "kind"], sort=False):
        counts = [str((part.outcome == outcome).sum()) for outcome in OUTCOMES]
        rows.append([prediction, words(kind), str(len(part)), *counts])
    lines += markdown(["Prediction", "Kind", "Rules", *map(str.capitalize, OUTCOMES)], rows, 2)
    lines += [
        "## Immateriality read as a whole",
        "",
        "A pass is a cell that is shown immaterial, a fail one that is shown material. What an "
        "unexplained failure touches stays undecided here too, and the last column is the reading "
        "if every such failure were explained.",
        "",
    ]
    header = ["Prediction", *map(str.capitalize, OUTCOMES), "Reading", "If explained"]
    whole = read["as_a_whole"].items()
    lines += markdown(header, [[name, *map(str, counts.values())] for name, counts in whole])
    guards = failed.kind.isin((CONTROL, REPLICATE))
    undetermined = rules[rules.outcome == UNDETERMINED]
    for title, part in (
        ("Failed or unreadable controls of the driver and replicates in law", failed[guards]),
        ("Other failed or unreadable rules", failed[~guards]),
        ("Undetermined rules", undetermined),
    ):
        lines += [f"## {title}", ""]
        lines += rule_tables(part) if len(part) else ["None.", ""]
    lines += [
        "## Every rule",
        "",
        "The rules are "
        + ", ".join(f"{letter} ({name})" for letter, name in CHECKS["rule_names"].items())
        + ". The statistic of P10b is the ratio of the two mean standard errors, minus 1. "
        "The bound is what the statistic is compared with; for V and P4 it is what its distance "
        "from the predicted value, or from 0, is compared with. Rule M compares the statistic "
        "plus and minus four Monte Carlo standard errors (MCSE). The threshold of materiality is "
        "0.05 SD for the leak of one arm (rule M) and 0.10 SD for the difference of two arms.",
        "",
        *rule_tables(rules),
        "## Every cell",
        "",
        "Bias of the estimate and of its twin; the leak, their mean paired difference, with its "
        "Monte Carlo standard error; the standard deviation of the estimate; the failed fits of "
        "the estimate and of its twin. An interval's column holds its mean standard error and "
        "how many intervals cover out of the attempted fits. A star says that 0.95 lies outside "
        "the exact binomial 95% interval of that coverage, and a number with an f counts failed "
        "intervals. If every interval covered in exactly 95%, about one in 24 would have a star: "
        "no interval is called calibrated or miscalibrated, and none is ranked, on these columns. "
        "In the column of `fixed_b` the first count takes its critical value from Table I, and the "
        "second from the recalled cubic. `nw94_pooled` is not the procedure that Newey and West "
        "recommend, which includes prewhitening. `summary.csv` also holds the Monte Carlo standard "
        "error of every mean, the coverage over the successful fits, which differs from the one "
        f"over the attempted fits in {with_failures} cells, and the columns that are description "
        "only.",
        "",
    ]
    for (study, design, n), part in summary.groupby(["study", "design", "n"], sort=False):
        attempted = part.attempted.iloc[0]
        lines += [f"### Study {study}, {design}, {n} rows, {attempted:,} replications", ""]
        names = INTERVALS if CONFIG["studies"][study]["intervals"] else ()
        rows = []
        for cell in records(part):
            row = [cell["learner"], cell["arm"], signed(cell["bias"], 4)]
            row += [signed(cell["twin_bias"], 4), signed(cell["leak"]), f"{cell['mcse_leak']:.5f}"]
            row += [f"{cell['sd_bias']:.4f}", f"{cell['failed_hat']} and {cell['failed_twin']}"]
            for name in names:
                star = "" if cell[f"nominal_inside_{name}"] else "*"
                count = f"{cell[f'se_{name}']:.4f}, {int(cell[f'covered_{name}'])}{star}"
                if name == "fixed_b":
                    count += f" and {int(cell['covered_fixed_b_cubic'])}"
                lost = int(cell[f"failed_{name}"])
                row.append(f"{count}, {lost}f" if lost else count)
            rows.append(row)
        header = ["Learner", "Arm", "Bias", "Twin's bias", "Leak", "MCSE", "SD", "Failed fits"]
        lines += markdown([*header, *names], rows, 2)
    lines += [
        "## Every pair of a two-sided arm and an arm with a buffer",
        "",
        "The difference is the estimate without a buffer minus the one with it, on the same "
        "draws, and SD that of the arm without a buffer. The last two columns are description: "
        "the same differences of the squared error and of the coverage of the default interval.",
        "",
    ]
    rows = [
        [
            pair["learner"],
            pair["design"],
            str(pair["n"]),
            f"{pair['two_sided']}, {pair['buffered']}",
            "yes" if pair["short"] else "no",
            signed(pair["difference"]),
            f"{pair['mcse_difference']:.5f}",
            signed(pair["difference"] / pair["sd"], 3),
            f"{MULTIPLE * pair['mcse_difference'] / pair['sd']:.3f}",
            "{} ({:.5f})".format(
                signed(pair["squared_error_difference"]), pair["mcse_squared_error_difference"]
            ),
            "{} ({:.3f})".format(
                signed(pair["coverage_difference_default"], 3),
                pair["mcse_coverage_difference_default"],
            ),
        ]
        for pair in records(pairs)
    ]
    header = ["Learner", "Design", "Rows", "Pair", "Short block", "Difference", "MCSE", "In SD"]
    header += ["4 MCSE in SD", "Squared error (MCSE)", "Coverage (MCSE)"]
    lines += markdown(header, rows, 4)
    return "\n".join(lines).rstrip() + "\n"


# ----------------------------------------------------------------------------------- the commands


def provenance(source_commit: str) -> dict:
    """What a stored result needs to be traced: script, commit, configuration, versions, threads."""
    return {
        "script": Path(__file__).resolve().relative_to(TREE).as_posix(),
        "script_sha256": sha256(Path(__file__)),
        "protocol": PROTOCOL.relative_to(TREE).as_posix(),
        "protocol_sha256": sha256(PROTOCOL),
        "source_commit": source_commit,
        "config": CONFIG,
        "versions": {
            "python": platform.python_version(),
            "dml_ts": dml_ts.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "scikit-learn": sklearn.__version__,
            "temporalcv": temporalcv.__version__,
        },
        "threads": {name: os.environ.get(name, "") for name in THREAD_VARIABLES},
    }


def write_record(output: Path, record: dict) -> None:
    """Replace ``provenance.json`` in one step, so that a crash cannot leave half of it."""
    unfinished = output / "provenance.unfinished"
    unfinished.write_text(json.dumps(record, indent=2) + "\n")
    unfinished.replace(output / "provenance.json")


def own_record(output: Path) -> dict:
    """The record of a run by this script in this environment. Anything else is refused."""
    path = output / "provenance.json"
    if not path.exists():
        raise SystemExit(f"{output} has no {path.name}: a run begins in an empty folder")
    record = json.loads(path.read_text())
    if record["source"] != provenance(record["source"]["source_commit"]):
        raise SystemExit(f"{path} belongs to another script or environment")
    return record


def pilot(output: Path, workers: int) -> None:
    """Five replications a cell with the pilot seed. Nothing but times, memory and failures."""
    refuse_another_environment()
    replications = range(CONFIG["pilot_repetitions"])
    for study, spec in CONFIG["studies"].items():
        jobs = tasks(study, CONFIG["pilot_seed"], replications, 1)
        rows = in_pool(time_task, jobs, workers, f"pilot {study}")
        frame = pd.DataFrame(rows, columns=list(PILOT_FIELDS))
        frame.to_csv(output / f"pilot_{study}.csv", index=False)
        draws = len(jobs) // len(replications) * spec["repetitions"]
        print(
            f"study {study}: {frame.seconds.mean():.2f} s a draw, "
            f"{frame.seconds.mean() * draws / 3600:.1f} core-hours for {draws} draws; at most "
            f"{frame.peak_memory_mib.max()} MiB a worker; failed fits {frame.failed_fits.sum()} "
            f"and {frame.failed_twin_fits.sum()}, failed intervals {frame.failed_intervals.sum()}",
            flush=True,
        )
    print(f"all workers together: {memory_of_the_scope()}")


def run(study: str, output: Path, workers: int, source_commit: str) -> None:
    """One study with the master seed."""
    refuse_another_environment()
    if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        raise SystemExit("--source-commit has to be the full hash of the exported commit")
    if not any(output.iterdir()):
        started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        write_record(output, {"source": provenance(source_commit), "started": started, "runs": {}})
    record = own_record(output)
    if record["source"]["source_commit"] != source_commit:
        raise SystemExit(f"{output} holds a run of {record['source']['source_commit']}")
    compute(study, CONFIG["master_seed"], REPETITIONS[study], output, workers)
    record["runs"][study] = {"workers": workers, **memory_of_the_scope()}
    write_record(output, record)
    print(f"study {study}: {record['runs'][study]}")


def check(study: str, output: Path) -> None:
    """The one-worker check of section 8. Its rows are stored before they are compared."""
    refuse_another_environment()
    own_record(output)
    if not (output / f"draws_{study}.csv.gz").exists():
        raise SystemExit(f"study {study} has not run")
    again = one_worker_check(study, CONFIG["master_seed"], REPETITIONS[study])
    again.to_csv(output / f"check_{study}.csv", index=False)
    print(f"study {study}: {agreement(output, study)}")


def evaluate(output: Path) -> None:
    """Join the three studies and write the cells, the pairs, the rules and the report.

    The run is not reported if a study lacks its one-worker check or differs from it.
    """
    refuse_another_environment()
    record = own_record(output)
    studies = tuple(CONFIG["studies"])
    unchecked = [study for study in studies if not (output / f"check_{study}.csv").exists()]
    if unchecked:
        raise SystemExit(f"no one-worker check of {', '.join(unchecked)}: the run is not reported")
    record["one_worker_check"] = {study: agreement(output, study) for study in studies}
    write_gzip(output / "draws.csv.gz", [output / f"draws_{study}.csv.gz" for study in studies])
    checked = [output / f"check_{study}.csv" for study in studies]
    write_gzip(output / "draws_every_50th.csv.gz", checked)
    cells = by_cell(read_draws(output / "draws.csv.gz"), REPETITIONS)
    summary = pd.DataFrame([summarize_cell(key, rows) for key, rows in cells.items()])
    pairs = summarize_pairs(cells)
    rules = evaluate_rules(summary, pairs)
    for name, frame in (("summary", summary), ("pairs", pairs), ("predictions", rules)):
        frame.to_csv(output / f"{name}.csv", index=False)
    (output / "report.md").write_text(report(summary, pairs, rules), encoding="utf-8")
    names = ("draws.csv.gz", "draws_every_50th.csv.gz", "summary.csv", "pairs.csv")
    names += ("predictions.csv", "report.md")
    record["outputs"] = {name: sha256(output / name) for name in names}
    record["reading"] = reading(rules)
    write_record(output, record)
    print(json.dumps(record["reading"], indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="The fold-geometry study under its protocol.")
    parser.add_argument("command", choices=("pilot", "run", "check", "evaluate"))
    parser.add_argument("--study", choices=tuple(CONFIG["studies"]))
    parser.add_argument("--workers", type=int, default=CONFIG["runs"]["workers"])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-commit", default="", help="the commit this tree is an export of")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    if (args.command in ("run", "check")) != (args.study is not None):
        parser.error("--study goes with run and check, and only with them")
    args.output.mkdir(parents=True, exist_ok=True)
    if args.command == "pilot":
        pilot(args.output, args.workers)
    elif args.command == "run":
        run(args.study, args.output, args.workers, args.source_commit)
    elif args.command == "check":
        check(args.study, args.output)
    else:
        evaluate(args.output)


if __name__ == "__main__":
    main()
