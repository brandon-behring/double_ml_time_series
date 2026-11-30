"""Exercise 8.2's break rule on draws without a break.

``scripts/mc_insurance_pricing.py`` scores one product's rolling windows on 200 draws of the full
insurance design (seeds 42 to 241) and tests for a break between the last window before month 60
and the first after it; the rule rejects in 21.5% of the draws. This script applies the same
draw function to the same seeds with the effect's change at month 60 set to zero
(``regime_shift = -0.2`` becomes ``0.0`` in ``create_insurance_dgp``). Nothing else changes: the
generator draws the same random numbers, the treatment, controls and windows are the same, and
only the outcome's effect after month 60 differs.

Before that run, the script re-runs the archived draws with the break and checks that every
field of ``insurance-rolling-tests.csv`` (the windows compared, ``z``, the rejection and the
failure) is reproduced exactly, so that the harness is the archive's; if one differs, it writes
nothing and exits 1. For both sets of draws it also reports the spread of the two windows'
difference about its truth against the standard error the statistic uses.

This run was added after the review of 2026-11-29; it is not part of the frozen protocol of
``docs/plans/active/2026-11-29_chapter_tables_protocol.md``.

Run from the repository root, one BLAS thread a process::

    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=. \\
        venv/bin/python -B docs/audits/2026-11-29_chapters_6_8/break_test_without_break.py \\
        --workers 4 > docs/audits/2026-11-29_chapters_6_8/break_test_without_break.txt

It writes ``break-test-without-break.csv`` beside itself: one row a draw, with the two windows'
estimates, standard errors and truths.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import math
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = ROOT / "docs/audits/2026-11-19_time_series_dml/insurance-rolling-tests.csv"
OUTPUT = HERE / "break-test-without-break.csv"
SEEDS = range(42, 242)
SHIFT = "regime_shift = -0.2  # Effect weakens 20% after shift"


def draw_function(without_break: bool):
    """The archived script's ``rolling_draw``, with the generator's break removed if asked."""
    import dml_ts
    import dml_ts.validation.insurance_dgp as generator

    if not Path(dml_ts.__file__).resolve().is_relative_to(ROOT):
        raise SystemExit(f"dml_ts imported from {dml_ts.__file__}, not from {ROOT}")
    spec = importlib.util.spec_from_file_location(
        "mc_insurance_pricing", ROOT / "scripts/mc_insurance_pricing.py"
    )
    assert spec is not None and spec.loader is not None
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    if without_break:
        source = Path(generator.__file__).read_text(encoding="utf-8")
        if source.count(SHIFT) != 1:
            raise SystemExit(f"the generator no longer holds {SHIFT!r} exactly once")
        namespace = dict(vars(generator))
        code = compile(source.replace(SHIFT, "regime_shift = 0.0"), generator.__file__, "exec")
        exec(code, namespace)
        vars(script)["create_insurance_dgp"] = namespace["create_insurance_dgp"]
    return script.rolling_draw


FIELDS = ("seed", "pre_window", "post_window", "z", "rejects", "failure")


def one(job: tuple[bool, int]) -> dict:
    without_break, seed = job
    windows, test = draw_function(without_break)(seed)
    row = {k: test[k] for k in FIELDS}
    for side in ("pre", "post"):
        window = windows[test[f"{side}_window"]]
        row.update({f"{side}_{k}": window[k] for k in ("estimate", "se", "truth")})
    return row


def contrast(tests: list[dict]) -> str:
    """The SD of the two windows' difference about its truth, and the SE the statistic uses."""
    ok = [t for t in tests if not t["failure"]]
    errors = [
        (t["post_estimate"] - t["pre_estimate"]) - (t["post_truth"] - t["pre_truth"]) for t in ok
    ]
    mean = sum(errors) / len(errors)
    sd = math.sqrt(sum((e - mean) ** 2 for e in errors) / (len(errors) - 1))
    se = sum(math.hypot(t["post_se"], t["pre_se"]) for t in ok) / len(ok)
    pre = [t["pre_estimate"] - t["pre_truth"] for t in ok]
    post = [t["post_estimate"] - t["post_truth"] for t in ok]
    mp, mq = sum(pre) / len(pre), sum(post) / len(post)
    cov = sum((a - mp) * (b - mq) for a, b in zip(pre, post, strict=True)) / (len(ok) - 1)
    sp = math.sqrt(sum((a - mp) ** 2 for a in pre) / (len(ok) - 1))
    sq = math.sqrt(sum((b - mq) ** 2 for b in post) / (len(ok) - 1))
    return (
        f"SD of the difference about its truth {sd:.3f}, mean SE of the difference {se:.3f}, "
        f"correlation of the two windows' errors {cov / (sp * sq):.3f}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Exercise 8.2's break rule on draws without a break."
    )
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    with Pool(args.workers) as pool:
        again = pool.map(one, [(False, s) for s in SEEDS])
        without = pool.map(one, [(True, s) for s in SEEDS])

    with open(ARCHIVE, newline="", encoding="utf-8") as handle:
        archived = {int(r["seed"]): r for r in csv.DictReader(handle)}
    differ = [
        t["seed"]
        for t in again
        if t["seed"] not in archived or any(archived[t["seed"]][k] != str(t[k]) for k in FIELDS)
    ]
    differ += sorted(set(archived) - {t["seed"] for t in again})
    print(f"archived draws re-run with the break: {len(again)}; draws that differ: {len(differ)}")
    if differ:
        print(f"not written: the archive is not reproduced (seeds {differ[:10]})")
        return 1

    with open(OUTPUT, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(without[0]))
        writer.writeheader()
        writer.writerows(without)

    for name, tests in (("with the break", again), ("without the break", without)):
        n = len(tests)
        failed = sum(bool(t["failure"]) for t in tests)
        p = sum(t["rejects"] for t in tests) / n
        z = [t["z"] for t in tests if not t["failure"]]
        mean = sum(z) / len(z)
        sd = math.sqrt(sum((v - mean) ** 2 for v in z) / (len(z) - 1))
        print(
            f"{name}: {n} draws, {failed} without a statistic, |z| > 1.96 in "
            f"{sum(t['rejects'] for t in tests)} ({100 * p:.1f}%, Monte Carlo SE "
            f"{100 * math.sqrt(p * (1 - p) / n):.1f} percentage points); mean z {mean:.3f}, "
            f"SD of z {sd:.3f}"
        )
        print(f"  {contrast(tests)}")
    paired = [b["rejects"] - a["rejects"] for a, b in zip(again, without, strict=True)]
    mean = sum(paired) / len(paired)
    se = math.sqrt(sum((d - mean) ** 2 for d in paired) / (len(paired) - 1) / len(paired))
    print(
        f"without minus with the break, draw by draw: {100 * mean:+.1f} percentage points "
        f"(SE {100 * se:.1f})"
    )
    print(f"written: {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
