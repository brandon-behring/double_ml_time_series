"""The predicted values of the fold-geometry protocol, evaluated exactly from its Appendix A.

What it computes
----------------
For the temporally local learner with five neighbours (``tknn5``) in design D1 of the protocol
``2026-12-03_fold_geometry_protocol.md``, this script evaluates three entries of the protocol's
Configuration block:

- ``predicted_leak_tknn5``: the first-order leak ``q`` of Appendix A, step 4, at ``rho`` = 0, 0.8
  and 0.95, at 200 and 500 rows, for the arms F20, P20, R20, T20, Tb20 and N20;
- ``predicted_twin_bias_tknn5``: the twin's own first-order bias (the product term of step 3 over
  the twin's denominator of step 4) at ``rho`` = 0 and 0.8, for the same sizes and arms;
- the registered difference of section 7: the first-order bias of the estimate under T20 minus
  that under N20, at ``rho`` = 0.8 and 1,000 rows.

The mirror design D2 is evaluated as well, with the cross-covariance of D1(0.8) reversed in
time, and the script requires that its values equal those of D1(0.8) before it prints the
protocol's reference "the values of D1_rho80".

How it computes them
--------------------
The fold layouts are built from the text of section 5.1 of the protocol, and the neighbour sets
from section 5.3: weight 1/5 on the five training rows nearest in time to the scored row, a tie
going to the earlier row. The sums are those of Appendix A. With ``w_ts`` the weight of training
row ``s`` for scored row ``t``, ``g_ve(h) = E[v_{t+h} e_t]`` and ``g_v(h) = E[v_{t+h} v_t]``:

- step 2: ``E[N] = sum_t [ - sum_s w_ts (g_ve(s-t) + g_ve(t-s)) + sum_s sum_r w_ts w_tr
  g_ve(s-r) ]``;
- step 3: ``E[N'] = sum_t sum_s sum_r w_ts w_tr g_ve(s-r)``;
- step 4: ``E[sum Tr^2] = sum_t [ g_v(0) - 2 sum_s w_ts g_v(s-t) + sum_s sum_r w_ts w_tr
  g_v(s-r) ]``, the twin's denominator is the same without the middle term, and
  ``q = E[N] / E[sum Tr^2] - E[N'] / E[sum Tr'^2]``.

In D1(rho) the treatment's disturbance is ``v_t = u_t + 0.5 S_{t-1}`` with
``S_t = rho S_{t-1} + (1 - rho) e_t`` and ``u``, ``e`` independent white noise of unit variance
(section 4). Hence ``g_ve(h) = 0.5 (1 - rho) rho^(h-1)`` for ``h >= 1`` and zero otherwise, and
``g_v(h) = [h = 0] + 0.25 (1 - rho) / (1 + rho) rho^|h|``.

Only the local learner's own weights enter. The ridge part of the learner is left out, as it is
in the protocol's values (Appendix A, step 6(b)). Every value is an exact finite sum: the script
draws no random number and simulates nothing. It evaluates no other entry of the block: not the
forecasts of noise, not the learners ``tknn20``, ``ridge`` and ``forest``, and no cell of the
grid other than the registered pair.

Standing
--------
This implementation was written for the independent check of 3 December 2026 that preceded the
freezing of the protocol. It is not the script that first produced the values of the
Configuration block, and whether it reproduces them is what ``--check`` reports. It is not under
test. The driver slice ports it into a tested function, which recomputes the values before any
run (protocol, section 11).

How to run it
-------------
It needs numpy and nothing else outside the standard library. It was written for Python 3.13
and run under it, and it takes less than a second.

    python 2026-12-03_fold_geometry_predictions.py
    python 2026-12-03_fold_geometry_predictions.py --check 2026-12-03_fold_geometry_protocol.md

With no argument it prints the values as JSON, with the keys and nesting of the Configuration
block, rounded to five decimals. With ``--check`` it reads the one fenced ``json`` block of the
named file, compares every value of the two predicted tables and the registered difference with
the unrounded values computed here, and prints the largest absolute difference and each value
that differs by more than 0.00001. It exits with 0 if no value differs by more than that, with 1
if one does, and with 2 if the block cannot be read. A value that is in the block and not
computed here, or computed here and absent from the block, is reported and counts as a
difference, and so does a registered cell that is not the one evaluated here. The values that
the block gives for D2 by reference are compared with the values computed for the mirror design.
"""

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

NEIGHBOURS = 5
FOLDS = 20
BUFFER_ROWS = {200: 6, 500: 8, 1000: 10}
ARMS = ("F20", "P20", "R20", "T20", "Tb20", "N20")
SIZES = (200, 500)
# Each design is a name, the coefficient rho, and whether the rows are in reversed order.
DESIGNS = (
    ("D1_rho00", 0.0, False),
    ("D1_rho80", 0.8, False),
    ("D1_rho95", 0.95, False),
    ("D2", 0.8, True),
)
TWIN_DESIGNS = ("D1_rho00", "D1_rho80", "D2")
MIRROR, MIRRORED_DESIGN = "D2", "D1_rho80"
MIRROR_REFERENCE = f"the values of {MIRRORED_DESIGN}"
REGISTERED = {
    "study": "A",
    "design": "D1_rho80",
    "n": 1000,
    "learner": "tknn5",
    "pair": ["T20", "N20"],
}
TOLERANCE = 0.00001
LEAK, TWIN, HYPOTHESIS = "predicted_leak_tknn5", "predicted_twin_bias_tknn5", "working_hypothesis"
DIFFERENCE_KEY = (HYPOTHESIS, "registered_counterexample", "predicted_difference")


def folds(arm: str, n: int) -> list[tuple[np.ndarray, np.ndarray]]:
    """Return the training rows and the scored rows of each fold (protocol, section 5.1).

    The training rows of every fold are in ascending order.
    """
    rows = np.arange(n)
    if arm == "F20":
        # Forward: test blocks of floor(n / (K + 1)) rows that end at the last row, each
        # trained on all earlier rows.
        size = n // (FOLDS + 1)
        starts = [n - (FOLDS - i) * size for i in range(FOLDS)]
        return [(rows[:start], rows[start : start + size]) for start in starts]
    if arm == "P20":
        # Progressive: the second half in K blocks, each trained on all earlier rows. Where K
        # does not divide the half, the earlier blocks are one row longer.
        return [(rows[: block[0]], block) for block in np.array_split(rows[n // 2 :], FOLDS)]
    blocks = np.array_split(rows, FOLDS)
    if arm == "R20":
        # Reverse: the first half of the blocks are trained on all later rows, the others on
        # all earlier rows.
        return [
            (rows[block[-1] + 1 :] if i < FOLDS // 2 else rows[: block[0]], block)
            for i, block in enumerate(blocks)
        ]
    if arm in ("T20", "Tb20"):
        # Two-sided: each block is trained on every other row, less the buffer on each side.
        gap = BUFFER_ROWS[n] if arm == "Tb20" else 0
        return [
            (rows[(rows < block[0] - gap) | (rows > block[-1] + gap)], block) for block in blocks
        ]
    if arm == "N20":
        # Neighbours left out: each block is trained on every block but itself and its two
        # neighbours.
        return [
            (np.concatenate([b for j, b in enumerate(blocks) if abs(j - i) > 1]), block)
            for i, block in enumerate(blocks)
        ]
    raise ValueError(f"unknown arm {arm!r}")


def nearest_rows(arm: str, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Return the scored rows and, for each of them, its nearest training rows.

    Nearest is by absolute difference of row index. The training rows are in ascending order,
    so a stable sort by distance sends a tie to the earlier row.
    """
    scored, near = [], []
    for train, test in folds(arm, n):
        if len(train) < NEIGHBOURS:
            raise ValueError(f"{arm} at {n} rows has a training set of {len(train)} rows")
        for row in test:
            order = np.argsort(np.abs(train - row), kind="stable")
            scored.append(row)
            near.append(train[order[:NEIGHBOURS]])
    return np.array(scored), np.array(near)


def cross_covariance(lag: np.ndarray, rho: float, mirrored: bool) -> np.ndarray:
    """Return g_ve(h) = E[v_{t+h} e_t] of D1(rho); the mirror design has g_ve(-h) instead."""
    lag = -lag if mirrored else lag
    steps = np.maximum(lag, 1) - 1.0
    return np.where(lag >= 1, 0.5 * (1.0 - rho) * rho**steps, 0.0)


def treatment_covariance(lag: np.ndarray, rho: float) -> np.ndarray:
    """Return g_v(h) = E[v_{t+h} v_t] of D1(rho), which the mirror design shares."""
    filtered = 0.25 * (1.0 - rho) / (1.0 + rho)
    return (lag == 0) + filtered * rho ** np.abs(lag).astype(float)


def first_order(arm: str, n: int, rho: float, mirrored: bool = False) -> dict[str, float]:
    """Return the first-order bias of the estimate, that of its twin, and the leak.

    The four sums are those of Appendix A, steps 2 to 4, with weight 1/k on each of the k
    nearest training rows of a scored row.
    """
    scored, near = nearest_rows(arm, n)
    weight = 1.0 / NEIGHBOURS
    # ``to_scored`` holds s - t for each neighbour s of a scored row t, and ``between`` holds
    # s - r for each pair of neighbours of the same scored row.
    to_scored = near - scored[:, None]
    between = near[:, :, None] - near[:, None, :]
    leak_sum = weight * float(
        cross_covariance(to_scored, rho, mirrored).sum()
        + cross_covariance(-to_scored, rho, mirrored).sum()
    )
    product = weight**2 * float(cross_covariance(between, rho, mirrored).sum())
    middle = weight * float(treatment_covariance(to_scored, rho).sum())
    square = weight**2 * float(treatment_covariance(between, rho).sum())
    variance = len(scored) * float(treatment_covariance(np.zeros(1, dtype=int), rho)[0])
    bias = (product - leak_sum) / (variance - 2.0 * middle + square)
    twin_bias = product / (variance + square)
    return {"bias": bias, "twin_bias": twin_bias, "leak": bias - twin_bias}


def computed_values() -> dict[tuple[str, ...], float]:
    """Return every value this script evaluates, unrounded, keyed by its place in the block."""
    values = {}
    for design, rho, mirrored in DESIGNS:
        for n in SIZES:
            for arm in ARMS:
                cell = first_order(arm, n, rho, mirrored)
                values[(LEAK, design, str(n), arm)] = cell["leak"]
                if design in TWIN_DESIGNS:
                    values[(TWIN, design, str(n), arm)] = cell["twin_bias"]
    rho = {name: value for name, value, _ in DESIGNS}[REGISTERED["design"]]
    first, second = (first_order(arm, REGISTERED["n"], rho)["bias"] for arm in REGISTERED["pair"])
    values[DIFFERENCE_KEY] = first - second
    return values


def configuration_block(values: dict[tuple[str, ...], float]) -> dict:
    """Return the values rounded to five decimals, nested as the protocol's block is."""
    block: dict = {LEAK: {}, TWIN: {}}
    for key, value in values.items():
        if key == DIFFERENCE_KEY:
            continue
        table, design, size, arm = key
        if design == MIRROR:
            # The protocol writes the mirror design as a reference to the design it mirrors.
            # The reference is printed only after the computed values are found equal.
            original = values[(table, MIRRORED_DESIGN, size, arm)]
            if abs(value - original) > 1e-12:
                raise ArithmeticError(f"{MIRROR} differs at {key}: {value}, {original}")
            block[table][MIRROR] = MIRROR_REFERENCE
        else:
            # Adding zero turns a negative zero into zero.
            block[table].setdefault(design, {}).setdefault(size, {})[arm] = round(value, 5) + 0.0
    difference = round(values[DIFFERENCE_KEY], 5) + 0.0
    block[HYPOTHESIS] = {
        "registered_counterexample": REGISTERED | {"predicted_difference": difference}
    }
    return block


def read_block(path: str) -> dict:
    """Return the one fenced json block of a protocol file, parsed."""
    text = Path(path).read_text(encoding="utf-8")
    found = re.findall(r"^```json\n(.*?)\n```", text, flags=re.S | re.M)
    if len(found) != 1:
        raise ValueError(f"expected one fenced json block, found {len(found)}")
    block = json.loads(found[0])
    if not isinstance(block, dict):
        raise ValueError("the fenced json block is not an object")
    return block


def stated_values(block: dict) -> dict[tuple[str, ...], float]:
    """Return the predicted values of a parsed block, keyed by their place in it.

    A design that the block gives as "the values of <design>" takes that design's values.
    """
    values = {}
    for table in (LEAK, TWIN):
        for design, entry in block[table].items():
            if isinstance(entry, str):
                reference = re.fullmatch(r"the values of (\w+)", entry)
                if reference is None:
                    raise ValueError(f"cannot read {table}.{design}: {entry!r}")
                entry = block[table][reference[1]]
            for size, arms in entry.items():
                for arm, value in arms.items():
                    values[(table, design, size, arm)] = float(value)
    values[DIFFERENCE_KEY] = float(block[HYPOTHESIS][DIFFERENCE_KEY[1]][DIFFERENCE_KEY[2]])
    return values


def check(path: str) -> int:
    """Compare the block of a protocol file with the computed values; return the exit code."""
    try:
        block = read_block(path)
        stated = stated_values(block)
        cell = dict(block[HYPOTHESIS][DIFFERENCE_KEY[1]])
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"cannot read the Configuration block of {path}: {error!r}", file=sys.stderr)
        return 2
    computed = computed_values()
    shared = [key for key in computed if key in stated]
    one_sided = [key for key in computed if key not in stated]
    one_sided += [key for key in stated if key not in computed]
    differences = {key: abs(stated[key] - computed[key]) for key in shared}
    print(f"compared {len(shared)} values at a tolerance of {TOLERANCE:.5f}")
    for entry in (LEAK, TWIN, HYPOTHESIS):
        within = {key: value for key, value in differences.items() if key[0] == entry}
        if within:
            worst = max(within, key=within.__getitem__)
            print(f"largest in {entry}: {within[worst]:.7f} at {'.'.join(worst[1:])}")
    if differences:
        print(f"largest absolute difference: {max(differences.values()):.7f}")
    failed = [key for key in shared if differences[key] > TOLERANCE]
    for key in failed:
        print(
            f"differs: {'.'.join(key)}: the block has {stated[key]}, computed "
            f"{computed[key]:.7f}, difference {differences[key]:.7f}"
        )
    for key in one_sided:
        side = "the block" if key in stated else "this script"
        print(f"not compared: {'.'.join(key)} is in {side} only")
    # The registered difference is compared only as the difference of the cell named here.
    moved = [name for name, value in REGISTERED.items() if cell.get(name) != value]
    for name in moved:
        print(
            f"differs: {'.'.join(DIFFERENCE_KEY[:2])}.{name}: the block has {cell.get(name)!r}, "
            f"this script evaluates {REGISTERED[name]!r}"
        )
    return 1 if failed or one_sided or moved else 0


def main() -> int:
    """Print the values, or check them against a protocol file."""
    parser = argparse.ArgumentParser(
        description="Evaluate the predicted values of the fold-geometry protocol exactly."
    )
    parser.add_argument(
        "--check",
        metavar="PROTOCOL.md",
        help="compare with the fenced json block of this file instead of printing the values",
    )
    arguments = parser.parse_args()
    if arguments.check is not None:
        return check(arguments.check)
    print(json.dumps(configuration_block(computed_values()), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
