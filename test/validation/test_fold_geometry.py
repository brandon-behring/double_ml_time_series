"""The driver of the fold-geometry study against its frozen protocol (#116).

Inputs are built by hand or drawn with the pilot seed, never with the master seed, and no test
reads a mean over replications of an estimate, a leak or a coverage (protocol, section 11).
"""

import hashlib
import importlib.util
import itertools
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import temporalcv
from scipy import stats
from sklearn.linear_model import Ridge
from temporalcv import newey_west_se

from scripts import validate_fold_geometry as study
from scripts.validate_fold_geometry import (
    ARMS,
    CONFIG,
    DESIGNS,
    FAIL,
    INTERVALS,
    PASS,
    PILOT_FIELDS,
    PROTOCOL,
    STANDARD_ERRORS,
    UNDETERMINED,
    UNREADABLE,
    Draw,
    draw,
    first_order,
    fit_arm,
    folds,
    judge,
    judge_count,
)

ROOT = Path(__file__).resolve().parents[2]
SEED = CONFIG["pilot_seed"]
FROZEN_PROTOCOL_SHA256 = "040772fe14073158c51d84bbfc3325a1320502876581075a792ece71df3a1eea"
FROZEN_SCRIPT_SHA256 = "bcf7bba407118bbeb33ee2fd22fd70b121ef3e071712036c3b4368f18f59f980"


# --------------------------------------------------------------------------------------------
# The frozen text
# --------------------------------------------------------------------------------------------


def leaves(tree, path=()):
    """Every value of a nested dictionary with its path."""
    if isinstance(tree, dict) and tree:
        for key, value in tree.items():
            yield from leaves(value, (*path, key))
    else:
        yield path, tree


@pytest.mark.tier1
def test_the_configuration_contains_the_frozen_block_leaf_by_leaf():
    (block,) = re.findall(r"^```json\n(.*?)\n```", PROTOCOL.read_text(), re.S | re.M)
    frozen, config = dict(leaves(json.loads(block))), dict(leaves(CONFIG))
    assert {path: config.get(path) for path in frozen} == frozen
    assert {path[0] for path in config.keys() - frozen.keys()} == {"driver"}


@pytest.mark.tier1
def test_the_protocol_is_the_frozen_text_and_amendments():
    """What was added since the freeze lies between the end of section 11 and Appendix A."""
    text = PROTOCOL.read_text(encoding="utf-8")
    frozen = re.sub(r"^### Amendment 1.*?(?=^## Appendix A)", "", text, flags=re.S | re.M)
    assert hashlib.sha256(frozen.encode()).hexdigest() == FROZEN_PROTOCOL_SHA256


@pytest.mark.tier1
def test_the_amendment_lists_every_added_key():
    amendment = PROTOCOL.read_text(encoding="utf-8").split("### Amendment 1", 1)[1]
    listed = re.findall(r"^\| `driver\.(\w+)` \|", amendment, re.M)
    assert listed == list(CONFIG["driver"])


@pytest.mark.tier1
def test_a_changed_block_is_refused(tmp_path):
    changed = tmp_path / "protocol.md"
    changed.write_text(
        PROTOCOL.read_text().replace('"value_tolerance": 0.2,', '"value_tolerance": 0.3,')
    )
    with pytest.raises(SystemExit, match="as it was frozen"):
        study.frozen_block(changed)


@pytest.mark.tier1
def test_the_predicted_values_are_the_exact_sums():
    """By the driver's own function, and by the script that the protocol names."""
    assert study.largest_departure_from_the_block() < 0.00001
    script = ROOT / "docs/plans/active/2026-12-03_fold_geometry_predictions.py"
    assert hashlib.sha256(script.read_bytes()).hexdigest() == FROZEN_SCRIPT_SHA256
    command = [sys.executable, "-I", str(script), "--check", str(PROTOCOL)]
    subprocess.run(command, check=True, capture_output=True, timeout=120)


# --------------------------------------------------------------------------------------------
# Designs
# --------------------------------------------------------------------------------------------


def innovations(study_code: int, design_code: int, n: int, replication: int) -> list[np.ndarray]:
    """The three arrays of standard normal draws that the block describes."""
    children = np.random.SeedSequence([SEED, study_code, design_code, n, replication]).spawn(3)
    return [
        np.random.Generator(np.random.PCG64(child)).standard_normal((200 + n, 2))
        for child in children
    ]


def by_the_equations(design: str, normal: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The two disturbances of section 4, row by row."""
    v = e = filtered = 0.0
    square = 1.0
    out = []
    for a, b in normal.tolist():
        if design == "D0":
            v, e = a, b
        elif design in ("D1_rho00", "D1_rho80", "D1_rho95", "D2"):
            rho = {"D1_rho00": 0.0, "D1_rho95": 0.95}.get(design, 0.8)
            v, e = a + 0.5 * filtered, b
            filtered = rho * filtered + (1 - rho) * e
        elif design in ("D3_rho80", "D3_rho95"):
            rho = 0.8 if design == "D3_rho80" else 0.95
            v = rho * v + math.sqrt(1 - rho**2) * a
            e = rho * e + math.sqrt(1 - rho**2) * b
        elif design == "D4":
            v = 0.8 * v + 0.6 * (a**2 - 1) / math.sqrt(2)
            square = 0.075 + (0.05 + 0.15 * (e < 0)) * e**2 + 0.80 * square
            e = math.sqrt(square) * b
        else:
            v, e = a, 0.95 * e + math.sqrt(1 - 0.95**2) * b
        out.append((v, e))
    return tuple(np.array(out).T)


@pytest.mark.tier1
@pytest.mark.parametrize("code, design", enumerate(DESIGNS))
def test_a_draw_follows_the_equations_and_its_twin_shares_only_the_controls(code, design):
    n = 200
    data = draw(SEED, "F", design, n, 7)
    controls, own, other = innovations(3, code, n, 7)
    X = np.zeros((200 + n, 2))
    for row in range(200 + n):
        X[row] = 0.8 * (X[row - 1] if row else 0) + 0.6 * controls[row]
    order = slice(None, None, -1) if design == "D2" else slice(None)
    np.testing.assert_allclose(data.X, X[200:][order], atol=1e-12)
    for normal, Y, T in ((own, data.Y, data.T), (other, data.Y_twin, data.T_twin)):
        v, e = by_the_equations(design, normal)
        treatment = v if design == "D5" else X[:, 0] + v
        np.testing.assert_allclose(T, treatment[200:][order], atol=1e-11)
        np.testing.assert_allclose(Y, (treatment + X[:, 1] + e)[200:][order], atol=1e-11)
    assert not np.isclose(own, other).any()
    correlation = np.corrcoef(np.column_stack((controls, own, other)).T) - np.eye(6)
    assert np.abs(correlation).max() < 4 / math.sqrt(200 + n)


@pytest.mark.tier1
def test_no_two_cells_share_a_stream():
    """The mirror is a fresh draw, and studies, sizes and replications differ."""
    keys = [("A", "D1_rho80", 200, 0), ("A", "D2", 200, 0), ("B", "D1_rho80", 200, 0)]
    keys += [("A", "D1_rho80", 500, 0), ("A", "D1_rho80", 200, 1)]
    draws = [draw(SEED, *key).Y[:200] for key in keys]
    for one, two in itertools.combinations(draws, 2):
        assert not np.isclose(one, two).any()
        assert not np.isclose(one, two[::-1]).any()


# --------------------------------------------------------------------------------------------
# Folds and learners
# --------------------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def archived():
    """The checks of 22 November, whose fold constructors and variances the protocol cites."""
    path = ROOT / "docs/audits/2026-11-22_mathematical_review/checks.py"
    spec = importlib.util.spec_from_file_location("archived_review_checks", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    yield module
    del sys.modules[spec.name]


SCORED = {
    "F5": (165, 415, 830),
    "F10": (180, 450, 900),
    "F20": (180, 460, 940),
    "P5": (100, 250, 500),
    "P10": (100, 250, 500),
    "P20": (100, 250, 500),
}


@pytest.mark.tier1
def test_folds_score_the_rows_of_the_protocol():
    """Section 5.1: 17 arms, their scored rows, and a smallest training set of 20 rows."""
    assert len(ARMS) == 17
    smallest = {}
    for arm in ARMS:
        assert tuple(study.scored_rows(arm, n) for n in (200, 500, 1000)) == SCORED.get(
            arm, (200, 500, 1000)
        )
        for n in (200, 500, 1000):
            layout = folds(arm, n)
            scored = np.concatenate([test for _, test in layout])
            np.testing.assert_array_equal(scored, np.arange(n - len(scored), n))
            for train, test in layout:
                assert (np.diff(train) > 0).all()
                assert arm == "IS" or not set(train.tolist()) & set(test.tolist())
            smallest[arm, n] = min(len(train) for train, _ in layout)
    assert min(smallest.values()) == 20
    assert [cell for cell, rows in smallest.items() if rows == 20] == [("F10", 200), ("F20", 200)]


@pytest.mark.tier1
def test_layouts_by_hand():
    def lists(arm, n):
        return [(train.tolist(), test.tolist()) for train, test in folds(arm, n)]

    assert lists("P2", 8) == [([0, 1, 2, 3], [4, 5]), ([0, 1, 2, 3, 4, 5], [6, 7])]
    assert lists("R4", 8) == [
        ([2, 3, 4, 5, 6, 7], [0, 1]),
        ([4, 5, 6, 7], [2, 3]),
        ([0, 1, 2, 3], [4, 5]),
        ([0, 1, 2, 3, 4, 5], [6, 7]),
    ]
    assert lists("R5", 5)[2] == ([0, 1, 3, 4], [2])
    assert lists("T3", 6)[1] == ([0, 1, 4, 5], [2, 3])
    assert lists("N5", 10)[1] == ([6, 7, 8, 9], [2, 3])
    train, test = folds("Tb20", 200)[3]
    assert test.tolist() == list(range(30, 40))
    assert train.tolist() == [*range(24), *range(46, 200)]


@pytest.mark.tier1
@pytest.mark.parametrize("n", CONFIG["sizes"])
def test_folds_equal_the_archived_constructors(archived, n):
    gap = CONFIG["arms"]["Tb"]["buffer_rows"][str(n)]
    pairs = {f"F{k}": archived.make_splits("forward", n, k) for k in (5, 10, 20)}
    pairs |= {f"P{k}": archived.make_splits("half", n, k) for k in (5, 10, 20)}
    pairs |= {f"T{k}": archived.buffered_two_sided_splits(n, k, 0) for k in (5, 10, 20)}
    pairs |= {f"Tb{k}": archived.buffered_two_sided_splits(n, k, gap) for k in (10, 20)}
    pairs |= {f"N{k}": archived.make_splits("neighbours_out", n, k) for k in (10, 20)}
    for arm, expected in pairs.items():
        for ours, theirs in zip(folds(arm, n), expected, strict=True):
            np.testing.assert_array_equal(ours[0], theirs[0])
            np.testing.assert_array_equal(ours[1], theirs[1])


@pytest.mark.tier1
@pytest.mark.parametrize("arm", ARMS)
def test_which_layouts_a_reversal_leaves_unchanged(arm):
    """The kind "replicate in law" rests on this (section 6.1)."""
    n = 200
    layout = {(frozenset(a.tolist()), frozenset(b.tolist())) for a, b in folds(arm, n)}
    mirrored = {
        (frozenset(n - 1 - s for s in a), frozenset(n - 1 - s for s in b)) for a, b in layout
    }
    assert (mirrored == layout) == study.same_when_reversed(arm)


@pytest.mark.tier1
def test_nearest_rows_against_every_distance():
    """A tie goes to the earlier row; the row itself counts when it is a training row."""
    rng = np.random.default_rng(SEED)
    at = np.arange(60)
    for _ in range(100):
        training = np.sort(rng.choice(60, size=int(rng.integers(8, 60)), replace=False))
        k = int(rng.integers(1, 9))
        nearest = [sorted(sorted(training, key=lambda s: (abs(s - t), s))[:k]) for t in at]
        np.testing.assert_array_equal(training[study.nearest_rows(training, at, k)], nearest)
    with pytest.raises(ValueError, match="3 training rows for 5 neighbours"):
        study.nearest_rows(np.arange(3), at, 5)


@pytest.mark.tier1
def test_the_local_learner_is_ridge_plus_the_mean_residual_of_its_neighbours():
    rng = np.random.default_rng(SEED)
    time = rng.permutation(80).astype(float)
    X, y = np.column_stack((rng.normal(size=(80, 2)), time)), rng.normal(size=80)
    train, test = np.arange(50), np.arange(50, 80)
    ridge = Ridge(alpha=1.0).fit(X[train, :2], y[train])
    residual = y[train] - ridge.predict(X[train, :2])
    expected = []
    for row in test:
        near = sorted(train, key=lambda s: (abs(time[s] - time[row]), time[s]))[:20]
        expected.append(ridge.predict(X[[row], :2])[0] + residual[near].mean())
    fitted = study.learner("tknn20").fit(X[train], y[train])
    np.testing.assert_allclose(fitted.predict(X[test]), expected, atol=1e-12)
    assert study.learner("tknn5").k == 5


@pytest.mark.tier1
@pytest.mark.parametrize("arm", ["F4", "P4", "R4", "R5", "T4", "N5", "IS"])
def test_the_leak_of_a_small_case_is_the_exact_sum_of_appendix_a(arm):
    """D1(0) at 40 rows, without a random draw.

    With controls at zero the ridge predicts the training mean, so the local learner's weights are
    exactly 1/5 on five rows, and the driver's residuals are linear in the disturbances. Unit
    vectors read off that linear map; the covariances of D1(0) then give the expectations.
    """
    n = 40
    layout, zero, X = folds(arm, n), np.zeros(n), np.zeros((n, 2))
    own, kept, learned = [], [], []
    for unit in np.eye(n):
        ry, rt = study.held_out_residuals("tknn5", layout, Draw(X, unit, unit, zero, zero), False)
        np.testing.assert_allclose(ry, rt, atol=1e-14)
        own.append(ry)
        ry, rt = study.held_out_residuals("tknn5", layout, Draw(X, unit, zero, zero, unit), True)
        kept.append(ry)
        learned.append(rt)
    own, kept, learned = (np.array(columns).T for columns in (own, kept, learned))
    variance = 1.25 * np.eye(n)  # v_t = u_t + 0.5 e_{t-1}
    cross = 0.5 * np.eye(n, k=-1)  # E[v_t e_s]

    def expectation(maps, covariance):
        return sum(np.trace(m @ covariance @ m.T) for m in maps)

    bias = expectation([own], cross) / expectation([own], variance)
    twin_bias = expectation([kept, learned], cross) / expectation([kept, learned], variance)
    exact = first_order("D1_rho00", n, arm, 5)
    assert bias - twin_bias == pytest.approx(exact["leak"], abs=1e-12)
    assert twin_bias == pytest.approx(exact["twin_bias"], abs=1e-12)
    if arm == "N5":  # a block between them is more than the reach of the dependence, one row
        assert exact["leak"] == pytest.approx(0, abs=1e-12)
    else:
        assert exact["leak"] < -0.001


# --------------------------------------------------------------------------------------------
# Intervals
# --------------------------------------------------------------------------------------------


@pytest.mark.tier1
def test_the_rule_of_newey_and_west_by_hand():
    """sigma = (5.75, 4.25), s1/s0 = 8.5/14.25; and the two caps, 0 and T - 1."""
    scores = np.array([3.0, 3.0, 2.0, 1.0])
    assert study.nw94_lags(4) == 1
    assert study.nw94_bandwidth(scores) == math.floor(
        1.1447 * (8.5 / 14.25) ** (2 / 3) * 4 ** (1 / 3)
    )
    assert study.nw94_bandwidth(scores) == 1
    assert study.bartlett_variance(scores, 1) == pytest.approx(5.75 + 4.25)
    assert study.nw94_bandwidth(np.ones(16)) == 3  # s1 = 5.375, s0 = 4.625, 3.188 before the floor
    # sigma = (0.2, 0.1, 0, 0, 0): s1/s0 = 0.5, and 1.1447 * 0.25^(1/3) * 100^(1/3) = 3.35
    assert study.nw94_bandwidth(np.tile([1.0, 1.0, *[0.0] * 8], 10)) == 3
    assert study.nw94_bandwidth(np.array([1.0, -1.0])) == 0  # s0 = 0
    assert study.nw94_bandwidth(np.array([1.0, -0.999])) == 1  # s0 is tiny: capped at T - 1


@pytest.mark.tier1
def test_the_variances_by_fold_by_hand():
    """Two folds of four scores. By fold the bandwidths are 1 and 0, and pooled it is 2."""
    scores = np.array([3.0, 3.0, 2.0, 1.0, 2.0, 1.0, -1.0, 0.0])
    row, failures = study.standard_errors(scores, [4, 4])
    assert not failures
    assert row["bandwidth_nw94_pooled"] == 2
    assert row["se_nw94_pooled"] == pytest.approx(math.sqrt((3.625 + 13 / 3) / 8))
    assert row["bandwidths_nw94_per_fold"] == "1 0"
    assert row["se_nw94_per_fold"] == pytest.approx(math.sqrt((10 / 2 + 1.5 / 2) / 8))
    first, second = 5.75 + 2 * (2 / 3 * 4.25 + 1 / 3 * 2.25), 1.5
    assert row["se_per_fold_pooled_bandwidth"] == pytest.approx(
        math.sqrt((first / 2 + second / 2) / 8)
    )
    # Folds of five and three scores weigh 5/8 and 3/8. In the first, s1/s0 = 18/18.2 gives 1.943
    # before the floor and the variance 5.4 + 3.8; in the second s0 = 0, and the variance is 2/3
    row, _ = study.standard_errors(scores, [5, 3])
    assert row["bandwidths_nw94_per_fold"] == "1 0"
    assert row["se_nw94_per_fold"] == pytest.approx(math.sqrt((5 / 8 * 9.2 + 3 / 8 * 2 / 3) / 8))


@pytest.mark.tier1
def test_constants_by_number_of_scored_rows():
    """S, nu, n_lag and the critical value of Table I, as the block and section 5.5 give them."""
    table_i = {100: 2.3255, 165: 2.2442, 180: 2.2350, 200: 2.2210, 250: 2.1902, 415: 2.1387}
    table_i |= {450: 2.1310, 460: 2.1273, 500: 2.1250, 830: 2.0873, 900: 2.0808, 940: 2.0788}
    table_i |= {1000: 2.0773}
    sizes = {study.scored_rows(arm, n) for arm in ARMS for n in CONFIG["sizes"]}
    assert sizes == set(table_i) == {int(n) for n in CONFIG["auto_bandwidth_by_scored_rows"]}
    for n_s, value in table_i.items():
        critical = study.critical_values(n_s)
        assert critical["fixed_b"] == pytest.approx(value, abs=5.1e-5)
        assert study.fixed_b_rows(n_s) == CONFIG["fixed_b_S_by_scored_rows"][str(n_s)]
        assert study.nw94_lags(n_s) == CONFIG["nw94_pooled_n_lag_by_scored_rows"][str(n_s)]
        terms = CONFIG["cosine_terms_by_scored_rows"][str(n_s)]
        assert len(study.cosine_basis(n_s)) == terms
        assert critical["cosine_t"] == pytest.approx(stats.t.ppf(0.975, terms))
        normal = [critical[name] for name in ("lag0", "default", "prewhitened", "nw94_pooled")]
        assert [*normal, critical["nw94_per_fold"]] == pytest.approx([stats.norm.ppf(0.975)] * 5)


@pytest.mark.tier1
def test_every_standard_error_against_another_computation(archived):
    rng = np.random.default_rng(SEED)
    scores = np.convolve(rng.normal(size=419), np.ones(5), "valid")
    scores -= scores.mean()
    row, failures = study.standard_errors(scores, [83] * 5)
    assert not failures
    assert row["se_lag0"] == pytest.approx(math.sqrt(scores @ scores) / 415)
    for name, options in (
        ("default", {"bandwidth": "auto"}),
        ("prewhitened", {"bandwidth": "auto", "prewhiten": True}),
        ("fixed_b", {"bandwidth": 26}),
    ):
        fit = newey_west_se(scores, kernel="bartlett", **options)
        assert (row[f"se_{name}"], row[f"bandwidth_{name}"]) == (fit.se, fit.bandwidth)
    variance, terms = archived.cosine_long_run_variance(scores)
    assert row["se_cosine_t"] == pytest.approx(math.sqrt(variance / 415))
    assert terms == 22
    # The study's own Bartlett sum is temporalcv's at the same bandwidth, for centred scores
    bandwidth = row["bandwidth_nw94_pooled"]
    assert bandwidth > 1
    assert row["se_nw94_pooled"] == pytest.approx(newey_west_se(scores, bandwidth=bandwidth).se)
    assert study.critical_values(415)["fixed_b_cubic"] == pytest.approx(
        archived.fixed_b_critical_value(27 / 415)
    )


@pytest.mark.tier1
def test_another_environment_is_refused(monkeypatch):
    """The lock file of the freeze passes; a later temporalcv has bandwidth 10 at 1,000 rows."""
    for name in study.THREAD_VARIABLES:
        monkeypatch.setenv(name, "1")
    if temporalcv.__version__ == "2.2.0":
        study.refuse_another_environment()
    else:
        with pytest.raises(
            SystemExit, match="uses bandwidth 10 at 1000 scored rows, the protocol 9"
        ):
            study.refuse_another_environment()
    monkeypatch.setenv("OMP_NUM_THREADS", "2")
    with pytest.raises(SystemExit, match="one numerical thread"):
        study.refuse_another_environment()


# --------------------------------------------------------------------------------------------
# Rows, failures and runs
# --------------------------------------------------------------------------------------------


@pytest.mark.tier1
def test_a_row_holds_the_pooled_slope_and_the_mean_of_the_fold_slopes():
    data = draw(SEED, "A", "D3_rho80", 200, 0)
    row = fit_arm("ridge", "N10", data, True)
    products, squares, scores = [], [], []
    for train, test in folds("N10", 200):
        outcome = Ridge(alpha=1.0).fit(data.X[train], data.Y[train])
        treatment = Ridge(alpha=1.0).fit(data.X[train], data.T[train])
        ry = data.Y[test] - outcome.predict(data.X[test])
        rt = data.T[test] - treatment.predict(data.X[test])
        products.append(ry @ rt)
        squares.append(rt @ rt)
        scores.append((ry, rt))
    assert row["theta_hat"] == pytest.approx(sum(products) / sum(squares), abs=1e-12)
    slopes = np.array(products) / np.array(squares)
    assert row["theta_fold_average"] == pytest.approx(slopes.mean(), abs=1e-12)
    ry, rt = (np.concatenate(parts) for parts in zip(*scores, strict=True))
    psi = (ry - row["theta_hat"] * rt) * rt / np.mean(rt**2)
    assert row["se_lag0"] == pytest.approx(math.sqrt(psi @ psi) / 200, abs=1e-12)
    # The twin's nuisances learn from the twin and are scored on the sample
    swapped = Draw(data.X, data.Y_twin, data.T_twin, data.Y, data.T)
    learned = [
        [Ridge(alpha=1.0).fit(data.X[train], target[train]) for target in swapped[1:3]]
        for train, _ in folds("N10", 200)
    ]
    residuals = [
        [data.Y[test] - y.predict(data.X[test]), data.T[test] - t.predict(data.X[test])]
        for (y, t), (_, test) in zip(learned, folds("N10", 200), strict=True)
    ]
    ry, rt = (np.concatenate(parts) for parts in zip(*residuals, strict=True))
    assert row["theta_twin"] == pytest.approx(ry @ rt / (rt @ rt), abs=1e-12)


@pytest.mark.tier1
def test_a_failure_stays_as_a_row_with_its_reason():
    data = draw(SEED, "A", "D0", 200, 0)
    zero = np.zeros(200)
    row = fit_arm("ridge", "T5", data._replace(T=zero), True)
    assert row["failure_hat"] == "ValueError: the treatment residuals do not vary"
    assert "theta_hat" not in row and "se_lag0" not in row
    broken = data.Y_twin.copy()
    broken[3] = np.nan
    row = fit_arm("ridge", "T5", data._replace(Y_twin=broken), True)
    assert row["failure_twin"].startswith("ValueError: Input y contains NaN")
    assert "theta_twin" not in row and row["failure_hat"] == "" and row["se_lag0"] > 0
    # Without an outcome error every score is zero: the estimate stands and each interval fails
    row = fit_arm("ridge", "T5", data._replace(Y=data.T), True)
    assert row["theta_hat"] == 1 and row["failure_hat"] == ""
    assert not any(f"se_{name}" in row for name in STANDARD_ERRORS)
    assert all(f"{name} (" in row["failure_intervals"] for name in STANDARD_ERRORS)
    with pytest.raises(KeyError):
        fit_arm("an unknown learner", "T5", data, True)


@pytest.mark.tier1
def test_the_pilot_reads_no_result():
    assert PILOT_FIELDS == (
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
    row = dict(zip(PILOT_FIELDS, study.time_task(study.Task(SEED, "B", "D2", 200, (0,)))))
    assert (row["study"], row["design"], row["n"], row["replications"]) == ("B", "D2", 200, 1)
    assert row["failed_fits"] == row["failed_twin_fits"] == row["failed_intervals"] == 0
    assert row["seconds"] > 0 and row["peak_memory_mib"] > 0


@pytest.mark.tier2
def test_one_and_two_workers_store_the_same_bytes_and_a_stopped_run_continues(tmp_path):
    """Two replications of each cell of study B with the pilot seed; only equality is read."""
    for folder in ("one", "two"):
        (tmp_path / folder).mkdir()
    one = study.compute("B", SEED, 2, tmp_path / "one", 1)
    two = study.compute("B", SEED, 2, tmp_path / "two", 2)
    assert one.read_bytes() == two.read_bytes()
    rows = study.one_worker_check("B", SEED, 2, one)
    assert len(rows) == 4 * 2 * 6 and (rows.replication == 0).all()

    parts = sorted((tmp_path / "two/parts").iterdir())
    times = {part.name: part.stat().st_mtime_ns for part in parts}
    parts[3].unlink()
    assert study.compute("B", SEED, 2, tmp_path / "two", 2).read_bytes() == one.read_bytes()
    again = {part.name: part.stat().st_mtime_ns for part in (tmp_path / "two/parts").iterdir()}
    assert {name for name in times if again[name] != times[name]} == {parts[3].name}

    stored = study.read_draws(one)
    cell = {"design": "D1_rho95", "n": 500, "arm": "T20", "replication": 1}
    (row,) = stored[np.logical_and.reduce([stored[k] == v for k, v in cell.items()])].to_dict(
        "records"
    )
    fitted = fit_arm("tknn5", "T20", draw(SEED, "B", "D1_rho95", 500, 1), False)
    assert (row["theta_hat"], row["theta_twin"]) == (fitted["theta_hat"], fitted["theta_twin"])
    changed = stored.copy()
    changed.loc[0, "theta_twin"] += 1e-11
    changed.to_csv(tmp_path / "changed.csv", index=False)
    with pytest.raises(SystemExit, match="one worker gives another number"):
        study.one_worker_check("B", SEED, 2, tmp_path / "changed.csv")
    with pytest.raises(ValueError, match="other keys or another order"):
        study.largest_difference(stored.iloc[::-1], stored)


# --------------------------------------------------------------------------------------------
# Cells, pairs and rules, on numbers written by hand
# --------------------------------------------------------------------------------------------


@pytest.mark.tier1
def test_a_cell_by_hand():
    """Four forest rows: one without a twin, one whose default interval failed."""
    rows = pd.DataFrame(
        {
            "theta_hat": [1.1, 0.9, 1.3, 0.5],
            "theta_twin": [1.0, 0.9, np.nan, 0.8],
            "theta_fold_average": [1.0, 1.0, 1.2, 0.6],
        }
        | {f"se_{name}": [0.1, 0.1, 0.1, 0.1] for name in STANDARD_ERRORS}
    )
    rows["se_default"] = [0.2, np.nan, 0.2, 0.2]
    rows["se_per_fold_pooled_bandwidth"] = [0.08, 0.09, 0.09, 0.06]
    rows["se_cosine_t"], rows["se_fixed_b"] = 0.0485, 0.0466
    line = study.summarize_cell(("F", "D2", 500, "forest", "F5"), rows)
    assert (line["attempted"], line["failed_hat"], line["failed_twin"], line["pairs"]) == (
        4,
        0,
        1,
        3,
    )
    assert line["bias"] == pytest.approx(-0.05)
    assert line["leak"] == pytest.approx((0.1 + 0.0 - 0.3) / 3)
    assert line["mcse_leak"] == pytest.approx(np.std([0.1, 0.0, -0.3], ddof=1) / math.sqrt(3))
    assert line["sd_over_pairs"] == pytest.approx(np.std([1.1, 0.9, 0.5], ddof=1))
    assert line["scored_rows"] == 415
    # Errors 0.1, 0.1, 0.3, 0.5 against 1.96 standard errors of 0.1: two intervals cover
    assert (line["covered_lag0"], line["failed_lag0"]) == (2, 0)
    # Against 1.96 of 0.2 the errors 0.1 and 0.3 are covered; the failed interval is not
    assert (line["covered_default"], line["failed_default"]) == (2, 1)
    assert line["coverage_default"] == 0.5
    assert line["coverage_of_found_default"] == pytest.approx(2 / 3)
    assert line["nominal_inside_default"] == (line["low_default"] <= 0.95 <= line["high_default"])
    # An error of 0.1 is 2.062 of 0.0485 and 2.146 of 0.0466. The critical values are 2.074 (t on
    # 22 degrees of freedom), 2.139 (Table I) and 2.155 (the cubic)
    assert line["covered_cosine_t"] == 2
    assert (line["covered_fixed_b"], line["covered_fixed_b_cubic"]) == (0, 2)
    assert line["change_per_fold_pooled_bandwidth"] == pytest.approx(-0.02)
    assert line["ratio_per_fold_pooled_bandwidth"] == pytest.approx(0.8)
    assert line["both_per_fold_pooled_bandwidth"] == 4


@pytest.mark.tier1
def test_the_exact_interval_is_scipys():
    for count, attempted in (
        (0, 500),
        (1, 500),
        (475, 500),
        (935, 1000),
        (999, 1000),
        (1000, 1000),
    ):
        expected = stats.binomtest(count, attempted).proportion_ci()
        assert study.exact_interval(count, attempted) == pytest.approx(tuple(expected))


@pytest.mark.tier1
def test_a_pair_by_hand():
    columns = {f"se_{name}": [0.1, 0.1, 0.1] for name in STANDARD_ERRORS}
    first = pd.DataFrame({"theta_hat": [1.0, 1.4, np.nan], **columns})
    second = pd.DataFrame({"theta_hat": [1.1, 1.1, 1.0], **columns})
    cells = {
        ("A", "D1_rho95", 1000, "tknn5", arm): rows
        for arm, rows in (("T20", first), ("N20", second))
    }
    line = study.summarize_pair(cells, "tknn5", "D1_rho95", 1000, "N20")
    assert (line["two_sided"], line["attempted"], line["read"], line["short"]) == (
        "T20",
        3,
        2,
        True,
    )
    assert line["difference"] == pytest.approx((-0.1 + 0.3) / 2)
    assert line["mcse_difference"] == pytest.approx(np.std([-0.1, 0.3], ddof=1) / math.sqrt(2))
    assert line["sd"] == pytest.approx(np.std([1.0, 1.4], ddof=1))
    assert line["squared_error_difference"] == pytest.approx((-0.01 + 0.15) / 2)
    assert line["coverage_difference_lag0"] == pytest.approx((0 - 1) / 2)


@pytest.mark.tier1
def test_short_blocks():
    """Section 7: 42 of the 324 pairs are short, 14 for each learner."""
    short = [
        (design, n, k)
        for design, n, k in itertools.product(DESIGNS, CONFIG["sizes"], (10, 20))
        if study.is_short(design, n, k)
    ]
    assert short == [
        ("D1_rho80", 200, 20),
        ("D1_rho95", 200, 10),
        ("D1_rho95", 200, 20),
        ("D1_rho95", 500, 10),
        ("D1_rho95", 500, 20),
        ("D1_rho95", 1000, 20),
        ("D2", 200, 20),
    ]


@pytest.mark.tier1
@pytest.mark.parametrize(
    "rule, numbers, outcome",
    [
        ("Z", {"mean": -4.0, "mcse": 1.0, "sd": 1.0}, PASS),
        ("Z", {"mean": 4.01, "mcse": 1.0, "sd": 1.0}, FAIL),
        ("Z", {"mean": 1.99, "mcse": 0.1, "sd": 100.0}, PASS),
        ("Z", {"mean": 2.01, "mcse": 0.1, "sd": 100.0}, FAIL),
        ("M", {"mean": -1.0, "mcse": 1.0, "sd": 100.0}, PASS),
        ("M", {"mean": 1.01, "mcse": 1.0, "sd": 100.0}, UNDETERMINED),
        ("M", {"mean": 9.0, "mcse": 1.0, "sd": 100.0}, UNDETERMINED),
        ("M", {"mean": -9.01, "mcse": 1.0, "sd": 100.0}, FAIL),
        ("S", {"mean": -4.0, "mcse": 1.0}, FAIL),
        ("S", {"mean": -4.01, "mcse": 1.0}, PASS),
        ("S", {"mean": 9.0, "mcse": 1.0}, FAIL),
        ("V", {"mean": -14.9, "mcse": 1.0, "q": -10.0}, PASS),
        ("V", {"mean": -16.1, "mcse": 1.0, "q": -10.0}, FAIL),
        ("V", {"mean": -3.9, "mcse": 1.0, "q": -10.0}, FAIL),
    ],
)
def test_the_edges_of_the_rules_on_means(rule, numbers, outcome):
    assert judge(rule, **numbers)[1] == outcome


@pytest.mark.tier1
def test_the_edges_of_the_rules_on_counts():
    assert [judge_count("C", covered, 0)[2] for covered in (921, 922, 973, 974)] == [
        FAIL,
        PASS,
        PASS,
        FAIL,
    ]
    assert judge_count("C", 921, 1)[2] == FAIL  # a failed interval does not cover
    assert judge_count("U", 499, 0, 500)[2] == PASS
    assert judge_count("U", 499, 1, 500)[2] == FAIL
    assert not study.too_many_failed(980, 1000)
    assert study.too_many_failed(979, 1000)


def summary_by_hand() -> pd.DataFrame:
    """A summary in which every rule passes. Its numbers are written down, not estimated."""
    lines = []
    for name in CONFIG["studies"]:
        for cell in itertools.product((name,), *study.study_cells(name)):
            _, design, n, learner, arm = cell
            responds = design.startswith("D1") or design == "D2"
            leak = twin_bias = 0.0
            if name == "B":
                leak = study.predicted("predicted_leak_tknn5", design, n, arm)
                if design != "D1_rho95":
                    twin_bias = study.predicted("predicted_twin_bias_tknn5", design, n, arm)
            elif responds and arm == "IS":
                leak = -0.05
            attempted = study.REPETITIONS[name]
            line = dict(zip(study.CELL, cell, strict=True)) | {
                "attempted": attempted,
                "failed_hat": 0,
                "failed_twin": 0,
                "pairs": attempted,
                "sd_over_pairs": 0.1,
                "leak": leak,
                "mcse_leak": 1e-4,
                "twin_bias": twin_bias,
                "mcse_twin_bias": 1e-4,
                "sd_twin_bias": 0.1,
                "bias": 0.0,
                "sd_bias": 0.1,
            }
            if name != "B":
                for interval in INTERVALS:
                    short = {"lag0": 300, "default": 800}.get(interval, 940)
                    covered = short if design == "D3_rho95" else 950
                    line |= {f"covered_{interval}": covered, f"failed_{interval}": 0}
                    line |= {f"se_{interval}": 0.1, f"nominal_inside_{interval}": covered == 950}
                for other in ("per_fold_pooled_bandwidth", "nw94_per_fold"):
                    line |= {f"both_{other}": attempted, f"change_{other}": -0.01}
                    line |= {f"mcse_change_{other}": 1e-4, f"ratio_{other}": 1.04}
            lines.append(line)
    return pd.DataFrame(lines)


def pairs_by_hand() -> pd.DataFrame:
    """Pairs without a difference, except the registered counterexample."""
    lines = []
    designs, sizes, learners, _ = study.study_cells("A")
    for learner, design, n, arm in itertools.product(
        learners, designs, sizes, ("Tb10", "Tb20", "N10", "N20")
    ):
        k = int(arm[-2:])
        registered = (learner, design, n, arm) == ("tknn5", "D1_rho80", 1000, "N20")
        lines.append(
            {"learner": learner, "design": design, "n": n, "two_sided": f"T{k}", "buffered": arm}
            | {"short": study.is_short(design, n, k), "attempted": 1000, "read": 1000, "sd": 0.1}
            | {"difference": -0.02 if registered else 0.0, "mcse_difference": 1e-4}
            | {"squared_error_difference": 0.0, "mcse_squared_error_difference": 1e-4}
            | {"coverage_difference_default": 0.0, "mcse_coverage_difference_default": 0.01}
        )
    return pd.DataFrame(lines)


@pytest.fixture(scope="module")
def by_hand():
    summary, pairs = summary_by_hand(), pairs_by_hand()
    return summary, pairs, study.evaluate_rules(summary, pairs)


@pytest.mark.tier1
def test_the_rules_are_those_of_the_block_in_number_and_kind(by_hand):
    _, _, rules = by_hand
    assert rules.outcome.eq(PASS).all()
    book = CONFIG["predictions"]
    for prediction, spec in book.items():
        part = rules[rules.prediction == prediction]
        assert len(part) == spec["rules"], prediction
        assert part.kind.value_counts().to_dict() == spec["kinds"], prediction
    assert set(rules.prediction) == {*book, "H, ridge", "H, counterexample"}
    section_6 = rules[rules.prediction.isin(list(book))]
    for part, name in ((section_6, "section_6"), (rules, "with_section_7")):
        expected = dict(CONFIG["reading"]["kinds"][name])
        assert len(part) == expected.pop("all")
        assert part.kind.value_counts().to_dict() == expected
        assert len(study.events(part)) == CONFIG["reading"]["groups"][name]
    cells = ["prediction", "study", "design", "n", "learner", "arm", "interval"]
    assert not rules.duplicated(cells).any()


def changed(by_hand, cell: dict, **numbers) -> pd.DataFrame:
    """The rules after a change of one cell of the summary."""
    summary, pairs, _ = by_hand
    summary = summary.copy()
    chosen = np.logical_and.reduce([summary[key] == value for key, value in cell.items()])
    assert chosen.sum() == 1
    for name, value in numbers.items():
        summary.loc[chosen, name] = value
    rules = study.evaluate_rules(summary, pairs)
    return rules[rules.outcome != PASS]


@pytest.mark.tier1
def test_which_rules_a_changed_cell_fails(by_hand):
    """Each change has to fail the rules that read that number, and no other."""
    cell = {"study": "B", "design": "D2", "n": 500, "learner": "tknn5", "arm": "F20"}
    failed = changed(by_hand, cell, leak=0.0)
    assert failed.prediction.tolist() == ["P2a", "P4"]
    assert failed.design.tolist() == ["D2", "D2 against D1_rho80"]
    failed = changed(by_hand, cell, leak=-0.01157 - 0.0019)  # P4 allows 4 MCSE and 10% of q
    assert failed.prediction.tolist() == ["P4"]
    failed = changed(by_hand, cell | {"design": "D1_rho80"}, leak=-0.02)
    assert failed.prediction.tolist() == ["P3", "P4"]
    failed = changed(by_hand, cell | {"arm": "T20"}, twin_bias=0.0)
    assert failed[["prediction", "kind"]].values.tolist() == [["P8", "replicate_in_law"]]
    failed = changed(by_hand, cell, failed_twin=201, pairs=9799)
    assert failed.prediction.tolist() == ["P2a", "P8", "P4"]
    assert failed.outcome.eq(UNREADABLE).all()
    cell = {"study": "A", "design": "D0", "n": 1000, "learner": "ridge", "arm": "T10"}
    failed = changed(by_hand, cell, covered_default=921, failed_lag0=21, ratio_nw94_per_fold=0.94)
    assert failed[["prediction", "interval", "outcome"]].values.tolist() == [
        ["P9a", "lag0", UNREADABLE],
        ["P9a", "default", FAIL],
        ["P10b", "nw94_per_fold", FAIL],
    ]
    failed = changed(by_hand, cell | {"design": "D3_rho95"}, covered_lag0=495, failed_lag0=5)
    assert failed.prediction.tolist() == ["P9c"]
    cell |= {"design": "D3_rho80", "n": 200, "arm": "R20"}
    failed = changed(by_hand, cell, change_per_fold_pooled_bandwidth=-3e-4)
    assert failed.prediction.tolist() == ["P10a"]


@pytest.mark.tier1
def test_the_rules_of_section_7(by_hand):
    summary, pairs, _ = by_hand
    ridge = (pairs.learner == "ridge") & (pairs.design == "D0") & (pairs.n == 200)
    pairs = pairs.copy()
    pairs.loc[ridge, "difference"] = [0.0095, 0.0097, 0.0105, 0.0097]
    pairs.loc[ridge, "read"] = [1000, 1000, 1000, 979]
    pairs.loc[pairs.difference == -0.02, "difference"] = -0.0099
    rules = study.evaluate_rules(summary, pairs)
    changed = rules[rules.outcome != PASS]
    assert changed.outcome.tolist() == [UNDETERMINED, FAIL, UNREADABLE, FAIL]
    assert changed.prediction.tolist() == ["H, ridge"] * 3 + ["H, counterexample"]


@pytest.mark.tier1
def test_the_reading_of_support(by_hand):
    _, _, rules = by_hand

    def support(prediction, kind, outcome):
        changed = rules.copy()
        row = changed.index[(changed.prediction == prediction) & (changed.kind == kind)][0]
        changed.loc[row, "outcome"] = outcome
        return study.reading(changed)

    read = study.reading(rules)
    assert read["support"] == "supported"
    assert read["supporting_rules"] == CONFIG["reading"]["supported_rules"] == 106
    assert {part["reading"] for part in read["as_a_whole"].values()} == {"holds"}
    assert support("P3", "at_risk", FAIL)["support"] == "not supported"
    assert support("P3", "at_risk", UNREADABLE)["support"] == "not decided"
    assert support("P6a", "forecast_not_derived", FAIL)["support"] == "supported"
    assert support("H, counterexample", "at_risk", FAIL)["support"] == "supported"
    for prediction, kind in (("P1", "control_of_the_driver"), ("P4", "replicate_in_law")):
        assert support(prediction, kind, FAIL)["support"].startswith("open")
    whole = support("P7", "forecast_not_derived", UNDETERMINED)["as_a_whole"]
    assert (whole["P7"]["reading"], whole["P6a"]["reading"]) == ("not decided", "holds")
    whole = support("P7", "forecast_not_derived", FAIL)["as_a_whole"]
    assert (whole["P7"]["reading"], whole["P7"][FAIL]) == ("fails", 1)


@pytest.mark.tier1
def test_the_report_names_failures_in_its_first_paragraph_and_prints_every_rule(by_hand):
    summary, pairs, rules = by_hand
    rules = rules.copy()
    rules.loc[rules.index[rules.prediction == "P1"][0], "outcome"] = FAIL
    rules.loc[rules.index[rules.prediction == "P3"][:2], "outcome"] = FAIL
    text = study.report(summary, pairs, rules)
    first = text.split("\n\n")[1]
    assert "Of 625 rules 622 passed, 3 failed, 0 are undetermined and 0 unreadable." in first
    assert "Failed or unreadable: P1 (1 of 255), P3 (2 of 20), in 2 groups" in first
    assert "Deviations from the protocol: none." in first
    controls = text.index("## Failed or unreadable controls of the driver and replicates in law")
    assert (
        controls < text.index("## Other failed or unreadable rules") < text.index("## Every rule")
    )
    every = text[text.index("## Every rule") : text.index("## Every cell")]
    assert len(re.findall(r"^\| (?:P\d|H,)", every, re.M)) == 625
    cells = text[text.index("## Every cell") : text.index("## Every pair")]
    assert len(re.findall(r"^\| (?:ridge|tknn|forest)", cells, re.M)) == len(summary) == 1443
    assert len(re.findall(r"^\| (?:ridge|tknn)", text[text.index("## Every pair") :], re.M)) == 324


@pytest.mark.tier2
def test_evaluate_from_stored_rows_to_the_report(tmp_path):
    """Rows of random numbers for every cell, two replications each: files, hashes, rejections."""
    rng = np.random.default_rng(SEED)
    repetitions = dict.fromkeys(CONFIG["studies"], 2)
    for name in repetitions:
        cells = list(itertools.product(*study.study_cells(name), range(2)))
        frame = pd.DataFrame(cells, columns=[*study.CELL[1:], "replication"])
        frame.insert(0, "study", name)
        frame = frame.reindex(columns=list(study.FIELDS))
        numbers = ["theta_hat", "theta_twin"]
        if name != "B":
            numbers += ["theta_fold_average", *(f"se_{n}" for n in STANDARD_ERRORS)]
        frame[numbers] = rng.uniform(0.5, 1.5, size=(len(frame), len(numbers)))
        frame.to_csv(tmp_path / f"part_{name}.csv", index=False)
        study.write_gzip(tmp_path / f"draws_{name}.csv.gz", [tmp_path / f"part_{name}.csv"])
        frame[frame.replication == 0].to_csv(tmp_path / f"check_{name}.csv", index=False)
    (tmp_path / "provenance.json").write_text("{}")
    study.evaluate(tmp_path, repetitions)
    record = json.loads((tmp_path / "provenance.json").read_text())
    for name, digest in record["outputs"].items():
        assert hashlib.sha256((tmp_path / name).read_bytes()).hexdigest() == digest
    draws = study.read_draws(tmp_path / "draws.csv.gz")
    assert len(draws) == 2 * 1443
    summary = pd.read_csv(tmp_path / "summary.csv", float_precision="round_trip")
    pairs = pd.read_csv(tmp_path / "pairs.csv", float_precision="round_trip")
    assert len(summary) == 1443 and len(pairs) == 324
    # The stored rules and the report follow from the two stored tables alone
    rules = study.evaluate_rules(summary, pairs)
    assert rules.to_csv(index=False) == (tmp_path / "predictions.csv").read_text()
    assert study.report(summary, pairs, rules) == (tmp_path / "report.md").read_text()
    with pytest.raises(ValueError, match="does not hold replications 0 to 1"):
        study.by_cell(draws.iloc[1:], repetitions)
