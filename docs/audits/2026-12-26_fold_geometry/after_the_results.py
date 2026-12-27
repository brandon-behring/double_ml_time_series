"""Checks made after the results, for limits that the review of the archive found. They decide no rule.

Usage, from the repository root:
python docs/audits/2026-12-26_fold_geometry/after_the_results.py <draws.csv.gz> <target.csv> [workers]

1. "two learners": the leak when outcome and treatment have different learners. The derivation assumes the same
   weights on the training rows in both roles. With others the treatment's part of the outcome does not cancel,
   and its own persistence can be enough for a leak.
2. "one learner": the same with a forest in both roles. Its weights depend on the outcome that it learns.
   ``tknn5`` in both roles stands beside it. Its weights are the same, so it must not leak.
3. "more controls": the leak of ridge with more than the two controls of the designs.
4. "further series": how often two intervals cover in cells where the study's 1,000 series stood out.
5. "paired": differences of two layouts in the study's own draws, with their Monte Carlo errors.

The first four have a seed of their own and use the driver's folds, learners and intervals. Two of them use its
draws as well; "one learner" and "more controls" draw with ``sample``. The column ``first`` is the mean over the
first five series, which a test computes again.
"""

import itertools
import math
import sys
from collections.abc import Callable
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts import validate_fold_geometry as study  # noqa: E402

SEED = 20261226
CONTROLS = (2, 10, 20)
FIRST = 5
KEYS = ["check", "design", "n", "layout", "outcome_learner", "treatment_learner", "controls", "quantity"]


def two_learners(design: str, n: int, layouts: tuple, names: tuple, series: int) -> dict:
    """The estimate and its twin for each pair of learners."""
    data, found = study.draw(SEED, "A", design, n, series), {}
    for layout in layouts:
        residuals = {
            (name, twin): study.held_out_residuals(name, study.folds(layout, n), data, twin)
            for name in names
            for twin in (False, True)
        }
        for outcome, treatment in itertools.product(names, names):
            hat, twin = (
                study.slope(residuals[outcome, which][0], residuals[treatment, which][1])
                for which in (False, True)
            )
            key = ("two learners", design, n, layout, outcome, treatment, 2, "leak")
            found[key] = hat - twin, hat
    return found


def sample(key: list, n: int, controls: int, disturbances: Callable) -> study.Draw:
    """As the study's samples: the first control moves the treatment, the second the outcome, others nothing."""
    X, own, other = (
        np.random.Generator(np.random.PCG64(child)).standard_normal((study.BURN_IN + n, columns))
        for child, columns in zip(np.random.SeedSequence(key).spawn(3), (controls, 2, 2), strict=True)
    )
    X, columns = study.ar1(X, study.CONFIG["controls"]["ar_coefficient"]), []
    for v, e in (disturbances(shocks) for shocks in (own, other)):
        T = X[:, 0] + v
        columns += [(study.TARGET * T + X[:, 1] + e)[study.BURN_IN :], T[study.BURN_IN :]]
    return study.Draw(X[study.BURN_IN :], *columns)


def one_learner(name: str, runs: tuple, series: int) -> dict:
    """One learner in both roles, for an AR(1) treatment at 0.95 and an unrelated white error of the outcome.

    A run is a layout and a number of controls: the two of the designs, or these and the date.
    """
    n, found = 500, {}
    data = sample([SEED, 95, n, series], n, 2, lambda z: (study.ar1(z[:, 0], 0.95), z[:, 1]))
    dated = data._replace(X=np.column_stack((data.X, np.arange(n))))
    for layout, controls in runs:
        row = study.fit_arm(name, layout, dated if controls == 3 else data, False)
        key = ("one learner", "treatment AR(0.95)", n, layout, name, name, controls, "leak")
        found[key] = row["theta_hat"] - row["theta_twin"], row["theta_hat"]
    return found


def more_controls(design: str, n: int, layouts: tuple, series: int) -> dict:
    """Ridge on 2 to 20 controls."""
    key = [SEED, study.CONFIG["streams"]["design"][design], n, series]
    data = sample(key, n, max(CONTROLS), partial(study.disturbances, design))
    found = {}
    for layout, number in itertools.product(layouts, CONTROLS):
        row = study.fit_arm("ridge", layout, data._replace(X=data.X[:, :number]), False)
        key = ("more controls", design, n, layout, "ridge", "ridge", number, "leak")
        found[key] = row["theta_hat"] - row["theta_twin"], row["theta_hat"]
    return found


def further_series(design: str, n: int, layouts: tuple, series: int) -> dict:
    """Whether the default and the prewhitened interval cover, and the first layout less the second."""
    data, found = study.draw(SEED, "A", design, n, series), {}
    for layout in layouts:
        row = study.fit_arm("ridge", layout, data, True)
        limits = study.critical_values(study.scored_rows(layout, n))
        for name in ("default", "prewhitened"):
            covers = abs(row["theta_hat"] - study.TARGET) <= limits[name] * row[f"se_{name}"]
            key = ("further series", design, n, layout, "ridge", "ridge", 2, f"covered_{name}")
            found[key] = float(covers), row["theta_hat"]
    if len(layouts) == 2:
        first, second = (found[key][0] for key in found if key[-1] == "covered_default")
        key = ("further series", design, n, " - ".join(layouts), "ridge", "ridge", 2, "covered_default")
        found[key] = first - second, math.nan
    return found


CHECKS = [  # the function, its arguments, the number of series
    (two_learners, ("D3_rho80", 500, ("F20", "T20", "N20"), ("ridge", "tknn5")), 1_000),
    (two_learners, ("D3_rho95", 500, ("F20", "T20", "N20"), ("ridge", "tknn5")), 1_000),
    (two_learners, ("D5", 500, ("F20", "T20", "N20"), ("ridge", "tknn5")), 1_000),
    (two_learners, ("D3_rho95", 500, ("F10", "T10"), ("ridge", "forest")), 300),
    (one_learner, ("forest", (("T10", 2), ("T10", 3), ("F10", 3))), 300),
    (one_learner, ("tknn5", (("T10", 2), ("T10", 3), ("F10", 3))), 300),
    (more_controls, ("D1_rho80", 200, ("F20", "T20")), 6_000),
    (further_series, ("D3_rho80", 200, ("F5",)), 10_000),
    (further_series, ("D3_rho95", 200, ("T5", "F5")), 10_000),
]


def one(job: tuple) -> dict:
    check, series = job
    function, arguments, _ = CHECKS[check]
    return function(*arguments, series)


def summary(key: tuple, values: np.ndarray, estimates: np.ndarray) -> dict:
    return dict(zip(KEYS, key, strict=True)) | {
        "series": len(values),
        "mean": values.mean(),
        "mcse": values.std(ddof=1) / math.sqrt(len(values)),
        "sd_of_estimate": estimates.std(ddof=1),
        "first": values[:FIRST].mean(),
        "predicted": predicted(*key),
    }


def predicted(check, design, n, layout, outcome, treatment, *_) -> float:
    """To first order, the leak of ``tknn5`` for the outcome beside ridge for an AR(1) treatment.

    The outcome's residual keeps -1/5 of the treatment's disturbance at each of the five nearest training rows.
    This is the leading term only. It leaves out ridge's own weights inside ``tknn5`` and what they do to the
    variance of the treatment's residual. In D3(0.95) the measured leak is 0.7 to 0.9 times as large.
    """
    if (check, outcome, treatment) != ("two learners", "tknn5", "ridge") or design == "D5":
        return math.nan
    rho, shares = study.CONFIG["designs"][design]["rho"], []
    for train, test in study.folds(layout, n):
        distance = train[study.nearest_rows(train, test, 5)] - test[:, None]
        shares.append((rho ** np.abs(distance)).mean(axis=1))
    return -study.TARGET * float(np.concatenate(shares).mean())


def paired(draws: pd.DataFrame) -> list[dict]:
    """The first layout less the second, replication by replication."""

    def differences(name: str, learner: str, design: str, n: int, first: str, second: str, of: dict):
        rows = draws[(draws.study == name) & (draws.learner == learner) & (draws.design == design)]
        rows = rows[rows.n == n].set_index(["arm", "replication"]).sort_index()
        for quantity, value in of.items():
            one, other = (value(rows.loc[arm], arm, n) for arm in (first, second))
            key = ("paired", design, n, f"{first} - {second}", learner, learner, 2, quantity)
            yield summary(key, (one - other).to_numpy(), np.full(2, math.nan))

    accuracy = {
        "estimate": lambda rows, arm, n: rows.theta_hat,
        "twin": lambda rows, arm, n: rows.theta_twin,
        "squared_error": lambda rows, arm, n: (rows.theta_hat - study.TARGET) ** 2,
    }

    def covers(rows, arm, n):
        limit = study.critical_values(study.scored_rows(arm, n))["default"]
        return ((rows.theta_hat - study.TARGET).abs() <= limit * rows.se_default).astype(float)

    found = []
    for design in ("D1_rho80", "D1_rho95", "D2"):
        found += differences("F", "forest", design, 500, "T10", "F10", accuracy)
    found += differences("A", "ridge", "D3_rho95", 200, "T5", "F5", {"covered_default": covers})
    return found


def main(draws: str, target: str, workers: str = "15") -> None:
    rows = []
    with Pool(int(workers)) as pool:
        for check, (function, arguments, number) in enumerate(CHECKS):
            jobs = [(check, series) for series in range(number)]
            found = pool.map(one, jobs, chunksize=max(1, number // 200))
            for key in found[0]:
                values, estimates = np.array([series[key] for series in found]).T
                rows.append(summary(key, values, estimates))
            print(function.__name__, *arguments, number, "series", flush=True)
    rows += paired(study.read_draws(Path(draws)))
    pd.DataFrame(rows).to_csv(target, index=False)


if __name__ == "__main__":
    main(*sys.argv[1:])
