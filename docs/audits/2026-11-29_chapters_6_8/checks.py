"""Compare Chapters 6 and 8 with the runs that produced their numbers.

Usage:
    venv/bin/python -B docs/audits/2026-11-29_chapters_6_8/checks.py \
        > docs/audits/2026-11-29_chapters_6_8/checks.txt

Both editions are read: ``chapters/chapter_06.tex`` and ``chapters/chapter_08.tex``, and their
MDX ports in ``web/src/content/chapters/``. Every check prints one line, and the script exits 1
if any fails.

1. Listings. Each listing in ``LISTINGS`` is run as printed, in a new process whose working
   directory is empty, with one BLAS thread and ``dml_ts`` imported from this checkout. A listing
   with an output block must print exactly that block, and the block must be the same in both
   editions. A listing that continues another (the plot after the rolling fit, the validation
   step after the pipeline) runs after it in the same process. Two variants of Chapter 8's panel
   listing, each with one argument changed, give the numbers of the remark that follows it. The
   MDX's Python blocks must equal the tex's, in order.
2. Runs. The draws in ``docs/audits/2026-11-19_time_series_dml/`` are summarized again, by the
   formulas of the two scripts, and must equal the summary files the scripts wrote. The listings'
   results must equal, to 1e-10, the draws they repeat: the panel listing and its ``cre`` variant
   the seed-42 rows, the rolling listing the seed-42 windows, Exercise 8.1 the ``basis_within``
   fits with every control for seeds 42 to 141.
3. Tables. Every cell of ``tab:panel_monte_carlo``, ``tab:macro_monte_carlo`` and
   ``tab:rolling_monte_carlo``, in each edition, against the draws.
4. Prose. Each quoted number is found by a phrase that must match exactly once in each edition,
   and is compared with the value computed from the draws, from a listing's run, from the
   generator's source, or from the PanelDML study's README (for the scope notes' quotations).
   Every such check is then run on copies of the editions with one of its numbers changed, one at
   a time, and must fail there; the count is printed.

Not checked: the prose outside these phrases; the three listings of Chapter 8's real-data
handoff, which read a DataFrame of real data that does not exist here; Chapter 6's rolling-window
fragment, which continues no listing and which this change does not touch.
"""

from __future__ import annotations

import csv
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.stats import norm
from sklearn.preprocessing import PolynomialFeatures

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNS = ROOT / "docs/audits/2026-11-19_time_series_dml"
STUDY = ROOT / "docs/audits/2026-11-28_paneldml_study/README.md"
GENERATOR = ROOT / "dml_ts/validation/insurance_dgp.py"
EDITIONS = {
    6: (
        ROOT / "chapters/chapter_06.tex",
        ROOT / "web/src/content/chapters/chapter06-panel-rolling-window.mdx",
    ),
    8: (
        ROOT / "chapters/chapter_08.tex",
        ROOT / "web/src/content/chapters/chapter08-insurance-competitor-pricing.mdx",
    ),
}
TARGET = -0.8  # the insurance designs' effect
SLOPE = 2.0  # Chapter 6's slope
WORDS = {
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
    8: "eight",
    9: "nine",
    10: "ten",
    30: "thirty",
}
MINTED = re.compile(r"\\begin\{minted\}(?:\[[^\]]*\])?\{python\}\n(.*?)\\end\{minted\}", re.S)
NOT_END = r"(?:(?!\\end\{minted\}).)*"

PANEL = "# The outcome also depends on the previous month's treatment of the"
ROLLING = "# Full DGP: product-specific effects that weaken by 20% from month 60"
PIPELINE = "Complete Pipeline: Insurance Competitor Pricing Analysis"
EX81 = "from dml_ts.validation import validate_dgp_recovery"
RESULT = {"theta": "float(result.theta)", "se": "float(result.se)"}
FOLDS = {"scored": "result.scored_row_indices.tolist()", "folds": "result.fold_ids.tolist()"}
LISTINGS: dict[str, dict] = {
    "ch6 panel": {
        "chapter": 6,
        "markers": ["pooled = double_ml("],
        "output": True,
        "dump": {
            "p": "X.shape[1]",
            "rows": "len(Y)",
            "lower": "float(panel_result.ci_lower)",
            "upper": "float(panel_result.ci_upper)",
        },
    },
    "ch6 cluster_robust_se": {"chapter": 6, "markers": ["def cluster_robust_se(influence_scores"]},
    "ch6 dynamic g-estimation": {
        "chapter": 6,
        "markers": ["from dml_ts import DynamicGEstimationDML"],
        "dump": {"theta_t": "[float(v) for v in data.theta_t]"},
    },
    "ch8 insurance designs": {
        "chapter": 8,
        "markers": ["# Pedagogical version: simple linear DGP"],
    },
    "ch8 panel": {
        "chapter": 8,
        "markers": [PANEL],
        "output": True,
        "dump": {
            **RESULT,
            "controls": "controls.shape[1]",
            "x": "dgp.X.shape[1]",
            "rows": "len(dgp.Y)",
            "used": "len(kept)",
            "units": "int(result.n_units)",
            "held": "sorted({len(set(dgp.product_index[kept][result.scored_row_indices]"
            "[result.fold_ids == k].tolist())) for k in set(result.fold_ids.tolist())})",
            **FOLDS,
        },
    },
    "ch8 panel, random_state=42": {
        "chapter": 8,
        "markers": [PANEL],
        "edits": [("    random_state=0,\n", "    random_state=42,\n")],
        "dump": RESULT,
    },
    'ch8 panel, nuisance="cre"': {
        "chapter": 8,
        "markers": [PANEL],
        "edits": [('    nuisance="basis_within",\n', '    nuisance="cre",\n')],
        "dump": {**RESULT, **FOLDS},
    },
    "ch8 integration": {
        "chapter": 8,
        "markers": ["# Combine firm controls with macro, and the previous month's"],
    },
    "ch8 rolling": {
        "chapter": 8,
        "markers": [ROLLING],
        "output": True,
        "dump": {
            "theta": "[float(v) for v in theta_series]",
            "se": "[float(v) for v in se_series]",
            "first": "[int(months[s]) for s in range(0, len(rows) - 39, 5)]",
            "warnings": "len(caught)",
            "controls": "controls.shape[1]",
            "window": "model.window_size",
            "break": "int(params.regime_shift_period)",
            "before30": "int((months < 30).sum())",
        },
    },
    "ch8 rolling, then the plot": {
        "chapter": 8,
        "markers": [ROLLING, "import matplotlib.pyplot as plt"],
        "dump": {"pdf": "__import__('os').path.getsize('rolling_window_effect.pdf') > 0"},
    },
    "ch8 pipeline": {"chapter": 8, "markers": [PIPELINE]},
    "ch8 pipeline, then the validation step": {
        "chapter": 8,
        "markers": [PIPELINE, "config = CompetitorAnalysisConfig(use_synthetic=True)"],
        "name": "listing",
        "expect_error": True,
        "dump": {"bias_pct": "float(val['bias_pct'])", "estimate": "float(result.theta)"},
    },
    "ch8 result checks": {"chapter": 8, "markers": ["def check_result_quality(result, config):"]},
    "ch8 exercise 8.1": {
        "chapter": 8,
        "markers": [EX81],
        "output": True,
        "dump": {
            k: f"float(results[{k!r}])"
            for k in (
                "bias",
                "rmse",
                "coverage",
                "avg_se",
                "empirical_se",
                "n_failed",
                "n_successful",
            )
        },
    },
}

DRIVER = r"""
import json, re, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
spec = json.loads(sys.argv[1])
text = Path(spec["tex"]).read_text(encoding="utf-8")
blocks = re.findall(r"\\begin\{minted\}(?:\[[^\]]*\])?\{python\}\n(.*?)\\end\{minted\}", text, re.S)
parts = []
for marker in spec["markers"]:
    hits = [b for b in blocks if marker in b]
    if len(hits) != 1:
        raise SystemExit(f"{len(hits)} listings contain {marker!r}; need exactly one")
    parts.append(hits[0])
code = "\n".join(parts)
for old, new in spec["edits"]:
    if code.count(old) != 1:
        raise SystemExit(f"{code.count(old)} occurrences of {old!r}; need exactly one")
    code = code.replace(old, new)
import dml_ts
if not Path(dml_ts.__file__).resolve().is_relative_to(Path(spec["root"])):
    raise SystemExit(f"dml_ts imported from {dml_ts.__file__}, not from {spec['root']}")
namespace = {"__name__": spec["name"]}
raised = None
try:
    exec(compile(code, "listing", "exec"), namespace)
except Exception as exc:
    if not spec["expect_error"]:
        raise
    raised = f"{type(exc).__name__}: {exc}"
values = {key: eval(expr, namespace) for key, expr in spec["dump"].items()}
values["raised"] = raised
Path(spec["out"]).write_text(json.dumps(values))
"""

failures: list[str] = []


def report(ok: bool, what: str, detail: str = "") -> bool:
    print(f"{'ok  ' if ok else 'FAIL'}  {what}" + (f": {detail}" if detail else ""))
    if not ok:
        failures.append(what)
    return ok


def close(a: float, b: float, tol: float = 1e-10) -> bool:
    return math.isclose(a, b, rel_tol=tol, abs_tol=tol)


def word(n: int) -> str:
    return WORDS[n]


def thousands(n: int) -> str:
    return f"{n:,}"


# ---------------------------------------------------------------------------------------------
# 1. Listings
# ---------------------------------------------------------------------------------------------


def run_listing(spec: dict) -> tuple[int, str, str, dict | None]:
    with tempfile.TemporaryDirectory() as cwd:
        out = Path(cwd) / "values.json"
        payload = {
            "tex": str(EDITIONS[spec["chapter"]][0]),
            "markers": spec["markers"],
            "edits": spec.get("edits", []),
            "name": spec.get("name", "__main__"),
            "expect_error": spec.get("expect_error", False),
            "dump": spec.get("dump", {}),
            "out": str(out),
            "root": str(ROOT),
        }
        env = {
            **os.environ,
            "PYTHONPATH": str(ROOT),
            "OMP_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
            "MKL_NUM_THREADS": "1",
            "MPLBACKEND": "Agg",
        }
        proc = subprocess.run(
            [sys.executable, "-B", "-c", DRIVER, json.dumps(payload)],
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            timeout=3600,
        )
        values = json.loads(out.read_text()) if out.exists() else None
    return proc.returncode, proc.stdout, proc.stderr, values


def output_blocks(chapter: int, marker: str) -> dict[str, list[str]]:
    tex, mdx = (p.read_text(encoding="utf-8") for p in EDITIONS[chapter])
    in_tex = re.finditer(
        rf"\\begin\{{minted\}}(?:\[[^\]]*\])?\{{python\}}\n({NOT_END})\\end\{{minted\}}"
        r"\s*Output:\s*\\begin\{verbatim\}\n(.*?)\\end\{verbatim\}",
        tex,
        re.S,
    )
    in_mdx = re.finditer(
        r"```python\n((?:(?!```).)*)```\s*\*\*Output\*\*:\s*```\n((?:(?!```).)*)```", mdx, re.S
    )
    return {
        "tex": [m.group(2) for m in in_tex if marker in m.group(1)],
        "mdx": [m.group(2) for m in in_mdx if marker in m.group(1)],
    }


def check_listings() -> dict[str, dict]:
    results = {}
    for what, spec in LISTINGS.items():
        code, stdout, stderr, values = run_listing(spec)
        ran = code == 0 and values is not None
        tail = stderr.strip().splitlines()[-1] if stderr.strip() and not ran else ""
        if not report(ran, f"listing runs: {what}", tail):
            continue
        assert values is not None
        if spec.get("expect_error"):
            report(
                values["raised"] == "AssertionError: Validation failed",
                f"listing raises what the text says: {what}",
                str(values["raised"]),
            )
        if spec.get("output"):
            blocks = output_blocks(spec["chapter"], spec["markers"][0])
            for edition, found in blocks.items():
                report(
                    found == [stdout],
                    f"output block ({edition}) equals what it prints: {what}",
                    "" if found == [stdout] else f"{len(found)} blocks; printed {stdout!r}",
                )
        results[what] = values
    g = results.get("ch6 dynamic g-estimation")
    if g:
        for edition, path in zip(("tex", "mdx"), EDITIONS[6], strict=True):
            hits = re.findall(r"data\.theta_t == \[([^\]]*)\]", path.read_text(encoding="utf-8"))
            printed = [float(v) for v in hits[0].split(",")] if len(hits) == 1 else None
            report(
                printed == [round(v, 1) for v in g["theta_t"]],
                f"Chapter 6 g-estimation listing ({edition}): its comment gives the generator's blips",
                f"{printed} against {g['theta_t']}",
            )
    for chapter, (tex, mdx) in EDITIONS.items():
        in_tex = [b.rstrip(" ") for b in MINTED.findall(tex.read_text(encoding="utf-8"))]
        in_mdx = re.findall(r"```python\n(.*?)```", mdx.read_text(encoding="utf-8"), re.S)
        report(
            in_tex == in_mdx,
            f"Chapter {chapter}: the MDX's {len(in_mdx)} Python blocks equal the tex's "
            f"{len(in_tex)}, in order",
        )
    return results


# ---------------------------------------------------------------------------------------------
# 2. Runs
# ---------------------------------------------------------------------------------------------


def read(name: str) -> list[dict]:
    with open(RUNS / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def read_here(name: str) -> list[dict]:
    with open(HERE / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def summary_row(rows: list[dict], estimate: str, failure: str, target: float) -> dict:
    """The panel summary of both scripts: failed fits count as not covered."""
    fits = [r for r in rows if not r[failure]]
    est = np.array([float(r[estimate]) for r in fits])
    se = np.array([float(r["se"]) for r in fits])
    n = len(rows)
    coverage = sum(int(r["covered"]) for r in rows) / n
    return {
        "n_draws": n,
        "n_failed": n - len(fits),
        "mean": float(est.mean()),
        "bias": float(est.mean() - target),
        "empirical_sd": float(est.std(ddof=1)),
        "mean_se": float(se.mean()),
        "n_covered": sum(int(r["covered"]) for r in rows),
        "coverage": coverage,
        "mcse": math.sqrt(coverage * (1 - coverage) / n),
        "n_covered_t": sum(int(r["covered_t"]) for r in rows if r["covered_t"] != ""),
    }


def agree(recomputed: dict, written: dict, keys: tuple[str, ...]) -> list[str]:
    wrong = []
    for key in keys:
        if written[key] == "":
            continue
        if not close(float(recomputed[key]), float(written[key]), 1e-12):
            wrong.append(f"{key} {recomputed[key]!r} != {written[key]!r}")
    return wrong


def check_runs() -> dict:
    runs: dict = {}
    # Chapter 6
    draws = read("panel-draws.csv")
    runs["ch6_draws"] = draws
    runs["ch6"] = {}
    for written in read("panel-summary.csv"):
        mine = [r for r in draws if r["method"] == written["method"]]
        s = summary_row(mine, "theta", "error", SLOPE)
        if written["n_covered_t"] == "":
            s["n_covered_t"] = ""
        runs["ch6"][written["method"]] = s
        wrong = agree(
            s,
            written,
            (
                "n_draws",
                "n_failed",
                "bias",
                "empirical_sd",
                "mean_se",
                "n_covered",
                "coverage",
                "mcse",
                "n_covered_t",
            ),
        )
        report(
            not wrong, f"Chapter 6 summary equals its draws: {written['method']}", "; ".join(wrong)
        )
    # Chapter 8, panel
    draws = read("insurance-panel-draws.csv")
    runs["ch8_draws"] = draws
    runs["ch8"] = {}
    for written in read("insurance-panel-summary.csv"):
        key = (written["nuisance"], written["design"])
        mine = [r for r in draws if (r["nuisance"], r["design"]) == key]
        s = summary_row(mine, "estimate", "failure", float(mine[0]["target"]))
        s["n_controls"] = int(written["n_controls"])
        s["warned"] = sum(int(r["not_validated_warnings"]) for r in mine)
        s["seeds"] = sorted(int(r["seed"]) for r in mine)
        runs["ch8"][key] = s
        wrong = agree(
            s,
            written,
            (
                "n_draws",
                "n_failed",
                "bias",
                "empirical_sd",
                "mean_se",
                "n_covered",
                "coverage",
                "mcse",
                "n_covered_t",
            ),
        )
        if s["warned"] != int(written["not_validated_warnings"]):
            wrong.append("not_validated_warnings")
        report(not wrong, f"Chapter 8 panel summary equals its draws: {key}", "; ".join(wrong))
    # Chapter 8, rolling
    windows = read("insurance-rolling-draws.csv")
    tests = read("insurance-rolling-tests.csv")
    runs["windows"], runs["tests"] = windows, tests
    runs["rolling"] = {}
    for written in read("insurance-rolling-summary.csv"):
        regime = written["row"]
        if regime == "break_test":
            rejects = np.array([int(t["rejects"]) for t in tests], dtype=float)
            z = np.array([float(t["z"]) for t in tests if not t["failure"]])
            s = {
                "n_windows": len(tests),
                "n_failed": sum(1 for t in tests if t["failure"]),
                "mean_estimate": float(z.mean()),
                "error_sd": float(z.std(ddof=1)),
                "coverage": float(rejects.mean()),
                "mcse_by_draw": math.sqrt(rejects.mean() * (1 - rejects.mean()) / len(rejects)),
            }
        else:
            mine = [w for w in windows if w["regime"] == regime]
            fits = [w for w in mine if not w["failure"]]
            est = np.array([float(w["estimate"]) for w in fits])
            s = {
                "n_windows": len(mine),
                "n_failed": len(mine) - len(fits),
                "mean_estimate": float(est.mean()),
                "mean_se": float(np.mean([float(w["se"]) for w in fits])),
            }
            if regime != "mixed":
                errors = np.array([float(w["estimate"]) - float(w["truth"]) for w in fits])
                by_seed: dict[str, list[int]] = {}
                for w in mine:
                    by_seed.setdefault(w["seed"], []).append(int(w["covered"]))
                by_draw = np.array(
                    [np.mean(v) for _, v in sorted(by_seed.items(), key=lambda kv: int(kv[0]))]
                )
                s.update(
                    bias=float(errors.mean()),
                    error_sd=float(errors.std(ddof=1)),
                    coverage=float(np.mean([int(w["covered"]) for w in mine])),
                    mcse_by_draw=float(by_draw.std(ddof=1) / math.sqrt(len(by_draw))),
                )
        runs["rolling"][regime] = s
        wrong = agree(s, written, tuple(k for k in s if k in written))
        report(not wrong, f"Chapter 8 rolling summary equals its draws: {regime}", "; ".join(wrong))
    runs["null"] = break_test_without_break(tests)
    runs["naive"] = naive_slopes(sorted({int(r["seed"]) for r in draws}))
    return runs


def break_test_without_break(tests: list[dict]) -> dict:
    """The no-break CSV: each z from its windows, each rejection from its z, and the spread."""
    rows = read_here("break-test-without-break.csv")
    cut = float(norm.ppf(0.975))
    for name, table in (("with the break", tests), ("without the break", rows)):
        wrong = [
            t["seed"]
            for t in table
            if not t["failure"] and int(abs(float(t["z"])) > cut) != int(t["rejects"])
        ]
        report(not wrong, f"Break test {name}: each rejection recomputed from its z", str(wrong))
    ok = [t for t in rows if not t["failure"]]
    f = {
        k: np.array([float(t[k]) for t in ok])
        for k in next(iter(ok))
        if k.startswith(("pre_", "post_"))
    }
    z = (f["post_estimate"] - f["pre_estimate"]) / np.hypot(f["post_se"], f["pre_se"])
    report(
        np.allclose(z, [float(t["z"]) for t in ok], rtol=1e-12, atol=0),
        "Break test without the break: each z recomputed from its two windows",
    )
    pre, post = f["pre_estimate"] - f["pre_truth"], f["post_estimate"] - f["post_truth"]
    by_seed = {t["seed"]: int(t["rejects"]) for t in tests}
    paired = np.array([int(t["rejects"]) - by_seed[t["seed"]] for t in rows], dtype=float)
    return {
        "n": len(rows),
        "rate": float(np.mean(np.abs(z) > cut)) if len(ok) == len(rows) else float("nan"),
        "failed": len(rows) - len(ok),
        "seeds": sorted(int(t["seed"]) for t in rows),
        "sd": float(np.std(post - pre, ddof=1)),
        "se": float(np.mean(np.hypot(f["post_se"], f["pre_se"]))),
        "corr": float(np.corrcoef(pre, post)[0, 1]),
        "paired": float(paired.mean()),
        "paired_se": float(paired.std(ddof=1) / math.sqrt(len(paired))),
    }


def naive_slopes(seeds: list[int]) -> np.ndarray:
    """The slope of Y on T with an intercept and no controls, in the moderate panels."""
    from dml_ts.validation import create_insurance_dgp

    slopes = []
    for seed in seeds:
        dgp = create_insurance_dgp(
            realism="moderate", n_periods=120, n_products=10, true_tau=TARGET, seed=seed
        )
        kept, _ = dgp.treatment_history(1)
        design = np.column_stack([dgp.T[kept], np.ones(len(kept))])
        slopes.append(np.linalg.lstsq(design, dgp.Y[kept], rcond=None)[0][0])
    return np.array(slopes)


def check_repeats(runs: dict, listing: dict[str, dict]) -> None:
    def row(nuisance: str, design: str, seed: int) -> dict:
        (hit,) = [
            r
            for r in runs["ch8_draws"]
            if (r["nuisance"], r["design"], int(r["seed"])) == (nuisance, design, seed)
        ]
        return hit

    for what, nuisance in (("ch8 panel", "basis_within"), ('ch8 panel, nuisance="cre"', "cre")):
        if what in listing:
            r, v = row(nuisance, "lag+firm+macro", 42), listing[what]
            report(
                close(v["theta"], float(r["estimate"])) and close(v["se"], float(r["se"])),
                f"{what} equals the draws' seed-42 {nuisance} fit with every control",
                f"{v['theta']!r}, {v['se']!r} against {r['estimate']}, {r['se']}",
            )
    if "ch8 rolling" in listing:
        v = listing["ch8 rolling"]
        mine = sorted(
            (w for w in runs["windows"] if w["seed"] == "42"), key=lambda w: int(w["window"])
        )
        same = len(mine) == len(v["theta"]) and all(
            close(t, float(w["estimate"]))
            and close(s, float(w["se"]))
            and f == int(w["first_month"])
            for t, s, f, w in zip(v["theta"], v["se"], v["first"], mine, strict=False)
        )
        report(same, f"ch8 rolling equals the draws' seed-42 windows ({len(mine)})")
    if "ch8 exercise 8.1" in listing:
        v = listing["ch8 exercise 8.1"]
        mine = [
            r
            for r in runs["ch8_draws"]
            if (r["nuisance"], r["design"]) == ("basis_within", "lag+firm+macro")
            and 42 <= int(r["seed"]) <= 141
        ]
        est = np.array([float(r["estimate"]) for r in mine])
        want = {
            "bias": est.mean() - TARGET,
            "rmse": math.sqrt(np.mean((est - TARGET) ** 2)),
            "coverage": np.mean([int(r["covered"]) for r in mine]),
            "avg_se": np.mean([float(r["se"]) for r in mine]),
            "empirical_se": est.std(ddof=1),
            "n_failed": 0.0,
            "n_successful": 100.0,
        }
        wrong = [k for k in want if not close(v[k], float(want[k]))]
        report(
            len(mine) == 100 and not wrong,
            "ch8 exercise 8.1 equals the draws' basis_within fits with every control, seeds 42-141",
            ", ".join(wrong),
        )
    runs["ex81"] = listing.get("ch8 exercise 8.1")


# ---------------------------------------------------------------------------------------------
# 3 and 4. Tables and prose
# ---------------------------------------------------------------------------------------------


def strip_comments(text: str, edition: str) -> str:
    if edition == "tex":
        return re.sub(r"(?m)(?<!\\)((?:\\\\)*)%.*$", r"\1", text)
    return re.sub(r"\{/\*.*?\*/\}|<!--.*?-->", "", text, flags=re.S)


def plain(text: str, edition: str) -> str:
    """What is printed, without markup: one line of words, numbers and math."""
    text = strip_comments(text, edition)
    if edition == "tex":
        text = re.sub(r"\\begin\{(minted|verbatim)\}.*?\\end\{\1\}", " ", text, flags=re.S)
        text = re.sub(r"\\(?:texttt|textbf|emph|textit|nolinkurl)\{([^{}]*)\}", r"\1", text)
        for old, new in (
            ("\\%", "%"),
            ("\\_", "_"),
            ("~", " "),
            ("\\ ", " "),
            ("``", '"'),
            ("''", '"'),
        ):
            text = text.replace(old, new)
    else:
        text = re.sub(r"```.*?```", " ", text, flags=re.S)
        text = text.replace("`", "").replace("**", "")
    # Math is LaTeX in both editions: a thin space is a space.
    text = text.replace("\\,", " ").replace("$", "").replace("−", "-").replace("---", "—")
    return " ".join(text.split())


def cell(text: str) -> str:
    text = re.sub(r"\\texttt\{([^{}]*)\}", r"\1", text)
    for old, new in (("$", ""), ("`", ""), ("\\_", "_"), ("−", "-"), ("\\%", "%"), ("---", "—")):
        text = text.replace(old, new)
    return " ".join(text.split())


def table(text: str, edition: str, tex_label: str, mdx_header: str) -> list[tuple[str, ...]]:
    text = strip_comments(text, edition)
    if edition == "tex":
        start = text.index(f"\\label{{{tex_label}}}")
        body = text[start : text.index("\\bottomrule", start)].split("\\midrule", 1)[1]
        rows = [r.replace("\\midrule", "") for r in body.split("\\\\")]
        return [tuple(cell(c) for c in r.split("&")) for r in rows if r.strip()]
    lines = text.splitlines()
    (start,) = [i for i, line in enumerate(lines) if line.startswith(mdx_header)]
    rows = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        rows.append(tuple(cell(c) for c in line.strip().strip("|").split("|")))
    return rows


def check_tables(runs: dict) -> None:
    f4, s4 = (lambda x: f"{x:.4f}"), (lambda x: f"{x:+.4f}")
    ch6 = runs["ch6"]
    want6 = [
        (
            "Pooled",
            s4(ch6["pooled"]["bias"]),
            f4(ch6["pooled"]["empirical_sd"]),
            f4(ch6["pooled"]["mean_se"]),
            f"{ch6['pooled']['n_covered']}/100",
            "—",
        ),
    ] + [
        (
            label,
            s4(ch6[m]["bias"]),
            f4(ch6[m]["empirical_sd"]),
            f4(ch6[m]["mean_se"]),
            f"{ch6[m]['n_covered']}/100",
            f"{ch6[m]['n_covered_t']}/100",
        )
        for label, m in (("Individual FE", "individual"), ("Two-way FE", "twoway"))
    ]
    degree = PolynomialFeatures(3, include_bias=False)

    def columns(nuisance: str, p: int) -> int:
        return (
            degree.fit(np.zeros((1, p))).n_output_features_ if nuisance == "basis_within" else 2 * p
        )

    labels = {
        "lag": "lag",
        "lag+firm": "lag, firm",
        "lag+macro": "lag, macro",
        "lag+firm+macro": "lag, firm, macro",
    }
    want8 = []
    for nuisance in ("basis_within", "cre"):
        for i, design in enumerate(labels):
            s = runs["ch8"][(nuisance, design)]
            want8.append(
                (
                    nuisance if i == 0 else "",
                    labels[design],
                    str(columns(nuisance, s["n_controls"])),
                    s4(s["bias"]),
                    f4(s["empirical_sd"]),
                    f4(s["mean_se"]),
                    str(s["n_covered"]),
                    str(s["n_covered_t"]),
                )
            )
    roll = runs["rolling"]
    want_roll = [
        (
            label,
            str(roll[r]["n_windows"]),
            f4(roll[r]["mean_estimate"]),
            f4(roll[r]["mean_se"]),
            s4(roll[r]["bias"]),
            f4(roll[r]["error_sd"]),
            f"{100 * roll[r]['coverage']:.1f}%",
        )
        for label, r in (("Before the break", "pre"), ("After the break", "post"))
    ] + [
        (
            "Across it",
            str(roll["mixed"]["n_windows"]),
            f4(roll["mixed"]["mean_estimate"]),
            f4(roll["mixed"]["mean_se"]),
            "—",
            "—",
            "—",
        )
    ]
    for chapter, label, header, want in (
        (6, "tab:panel_monte_carlo", "| Method | Bias | Empirical SD |", want6),
        (8, "tab:macro_monte_carlo", "| Treatment | Controls |", want8),
        (8, "tab:rolling_monte_carlo", "| Windows | Count |", want_roll),
    ):
        for edition, path in zip(("tex", "mdx"), EDITIONS[chapter], strict=True):
            found = table(path.read_text(encoding="utf-8"), edition, label, header)
            diff = [
                f"row {i}: {f} != {w}"
                for i, (f, w) in enumerate(zip(found, want, strict=False))
                if f != w
            ]
            if len(found) != len(want):
                diff.append(f"{len(found)} rows, not {len(want)}")
            report(
                not diff, f"{label} ({edition}): {len(want)} rows from the draws", "; ".join(diff)
            )


def study_values() -> dict:
    text = STUDY.read_text(encoding="utf-8")
    header = found(r"^\| arm, learner \|(.*)\|$", text, re.M).group(1)
    cells = [c.strip() for c in header.split("|")]
    row = found(r"^\| A ridge \|(.*)\|$", text, re.M).group(1)
    values = [float(c.split()[0]) for c in row.split("|")]
    by_cell = dict(zip(cells, values, strict=True))
    gating = [v for c, v in by_cell.items() if not c.startswith("interactive")]
    interactive = [v for c, v in by_cell.items() if c.startswith("interactive")]
    validity = found(
        r"\*\*(\d+) of (\d+)\.\*\* .*? covers in \*\*(\d+) of ([\d,]+)\*\* replications; "
        r"the rule asks for (\d+)",
        text,
    )
    few = found(r"\*\*Few units \((\d+)\):\*\* .*? A in (\d+\.\d)% to (\d+\.\d)%", text, re.S)
    feedback = found(
        r"\*\*Feedback \(a violation\):\*\* A and B with linear learners .*? cover in (\d+)%",
        text,
        re.S,
    )
    twoway = found(r"\*\*Two-way clustered errors\*\* .*? cover in (\d+)% to (\d+)%", text, re.S)
    units = sorted({int(c.split()[-1]) for c in cells})
    periods = found(r"(\w+) periods are (\w+) clusters", text)
    return {
        "gating": gating,
        "interactive": interactive,
        "validity": validity.groups(),
        "few": few.groups(),
        "feedback": feedback.group(1),
        "twoway": twoway.groups(),
        "units": units,
        "periods": periods.group(1),
    }


def generator_values() -> dict:
    src = GENERATOR.read_text(encoding="utf-8")
    moderate = src[src.index('elif realism == "moderate":') : src.index("else:  # full")]
    sens = found(r"rate_sens = ([\d.]+) \+ ([\d.]+) \* rng\.random\(\)", moderate).groups()
    ar = found(r"ar_coef = ([\d.]+) \+ ([\d.]+) \* rng\.random\(\)", moderate).groups()
    scale = found(r"rate_sens \* rate_change \* (\d+)", moderate).group(1)
    lag = found(r"Y_base\[1:, p\] \+= ([\d.]+) \* true_tau \* T_reshaped\[:-1, p\]", src).group(1)
    return {
        "sens": tuple(map(float, sens)),
        "ar": tuple(map(float, ar)),
        "scale": scale,
        "lag": float(lag),
    }


def found(pattern: str, text: str, flags: int = 0) -> re.Match:
    """The first match, or an exit that names the pattern the source no longer contains."""
    match = re.search(pattern, text, flags)
    if match is None:
        raise SystemExit(f"no match for {pattern!r}: the source changed; update this checker")
    return match


def interval(pair: tuple[float, float]) -> tuple[str, str]:
    low, width = pair
    return f"{low:.1f}", f"{low + width:.1f}"


def prose_checks(
    runs: dict, listing: dict[str, dict]
) -> list[tuple[str, int, str, tuple[str, ...], bool]]:
    """(what, chapter, pattern, expected groups, condition) for each quoted number."""
    ch6, ch8, roll = runs["ch6"], runs["ch8"], runs["rolling"]
    null = runs["null"]
    study, gen = study_values(), generator_values()
    pf = PolynomialFeatures(3, include_bias=False)

    def dictionary(p: int) -> int:
        return pf.fit(np.zeros((1, p))).n_output_features_

    checks: list[tuple[str, int, str, tuple[str, ...], bool]] = []

    def add(
        what: str, chapter: int, pattern: str, expected: tuple[str, ...], condition: bool = True
    ) -> None:
        checks.append((what, chapter, pattern, expected, bool(condition)))

    # Both scope notes quote the study.
    lo, hi = min(study["gating"]), max(study["gating"])
    passed, total, covered, of, rule = study["validity"]
    add(
        "Scope: the study's coverage in the cells it passes",
        6,
        r"covered the effect in (\d+) to (\d+)% of ([\d,]+) panels a cell",
        (f"{lo:.0f}", f"{hi:.0f}", of),
    )
    add(
        "Scope: one of the thirty checks missed by one panel in a thousand",
        6,
        r"one of its (\w+) checks missed by (\w+) panel in a thousand",
        (word(int(total)), word(int(rule) - int(covered))),
        int(total) - int(passed) == 1 and of == "1,000",
    )
    add(
        "Scope: a slope that differs from unit to unit",
        6,
        r"the interval covered in fewer than (\d+)% of the panels",
        ("1",),
        max(study["interactive"]) < 1,
    )
    add(
        "Scope: feedback and 20 units",
        6,
        r"with feedback from past outcomes to the treatment in (\d+)%, and with (\d+) units in "
        r"(\d+\.\d) to (\d+\.\d)%",
        (study["feedback"], *study["few"]),
    )
    add(
        "Scope: the study's design",
        6,
        r"linear learner, one control, (\w+) periods, and (\d+) or (\d+) units",
        (study["periods"], *map(str, study["units"])),
    )
    add(
        "Scope: the study's design, as Chapter 8 quotes it",
        8,
        r"where the study had one control, (\w+) periods and (\d+) or (\d+) units",
        (study["periods"], *map(str, study["units"])),
    )
    add(
        "Remark: the study's two-way clustered intervals",
        6,
        r"over (\w+) periods, (\w+) date clusters, covered in (\d+) to (\d+)% of the panels",
        (study["periods"], study["periods"], *study["twoway"]),
    )

    # Chapter 6: the listing.
    v = listing.get("ch6 panel")
    if v:
        add(
            "Chapter 6 listing: the dictionary's columns",
            6,
            r"lies in the span of the (\d+) columns of the dictionary",
            (str(dictionary(v["p"])),),
        )
        add(
            "Chapter 6 listing: its interval contains the slope",
            6,
            r"Its interval contains the true slope of (\d)",
            ("2",),
            v["lower"] < SLOPE < v["upper"],
        )
        add(
            "Chapter 6 listing: the rows",
            6,
            r"Its standard error treats the ([\d,]+) rows as independent",
            (thousands(v["rows"]),),
        )
    g = listing.get("ch6 dynamic g-estimation")
    if g:
        add(
            "Chapter 6 g-estimation: the true total blips",
            6,
            r"the true \*?total\*? blips, (\d\.\d\d), (\d\.\d\d) and (\d\.\d\d): the direct coefficients",
            tuple(f"{v:.2f}" for v in g["theta_t"]),
        )
    code6 = MINTED.findall(EDITIONS[6][0].read_text(encoding="utf-8"))
    (coefficient,) = [m for b in code6 for m in re.findall(r"T = .*?([\d.]+) \* alpha_expanded", b)]
    add(
        "Chapter 6 listing: the unit effect's coefficient in the treatment",
        6,
        r"which the treatment carries with a coefficient of ([\d.]+)",
        (coefficient,),
    )

    # Chapter 6: the Monte Carlo.
    draws6 = runs["ch6_draws"]
    seeds = sorted({int(r["seed"]) for r in draws6})
    panel_rows = [r for r in draws6 if r["method"] != "pooled"]
    units = {int(r["n_units"]) for r in panel_rows}
    scored = {int(r["n_scored"]) for r in draws6}
    add(
        "Chapter 6 MC: seeds, units and dates",
        6,
        r"One hundred panels \(seeds (\d+) to (\d+)\) each hold (\d+) units observed on (\d+) dates",
        (
            str(seeds[0]),
            str(seeds[-1]),
            *(str(u) for u in units),
            *(str(s // u) for s in scored for u in units),
        ),
        len(seeds) == 100 and len(units) == 1 and len(scored) == 1,
    )
    add(
        "Chapter 6 MC: rows scored, none failed",
        6,
        r"Every fit scored (\d+) rows, and none failed",
        tuple(str(s) for s in scored),
        all(not r["error"] for r in draws6),
    )
    for chapter in (6, 8):
        add(
            f"Chapter {chapter}: the learner",
            chapter,
            r"RidgeCV with (\d+) penalties from 10\^\{(-?\d)\} to 10\^\{(-?\d)\}",
            ("13", "-3", "3"),
            "logspace(-3, 3, 13)"
            in (
                ROOT
                / (
                    "scripts/mc_panel_dml_table.py"
                    if chapter == 6
                    else "scripts/mc_insurance_pricing.py"
                )
            ).read_text(),
        )
    ind, tw, pooled = ch6["individual"], ch6["twoway"], ch6["pooled"]
    add(
        "Chapter 6 MC: the pooled mean",
        6,
        r"The pooled slope averages (\d\.\d{3}) because",
        (f"{pooled['mean']:.3f}",),
    )
    add(
        "Chapter 6 MC: the fixed-effects means",
        6,
        r"the average slope is (\d\.\d{3}), and adding date effects changes the average by less than (0\.\d+)",
        (f"{ind['mean']:.3f}", "0.001"),
        abs(tw["mean"] - ind["mean"]) < 0.001,
    )
    add(
        "Chapter 6 MC: coverage and its MCSE",
        6,
        r"cover (\d+) and (\d+) times in 100 panels, with coverage Monte Carlo standard errors of "
        r"(\d\.\d) and (\d\.\d) percentage points",
        (
            str(ind["n_covered"]),
            str(tw["n_covered"]),
            f"{100 * ind['mcse']:.1f}",
            f"{100 * tw['mcse']:.1f}",
        ),
    )
    add(
        "Chapter 6 MC: mean SEs below the SDs",
        6,
        r"Their mean standard errors, (0\.\d{4}) and (0\.\d{4}), are below the standard deviations of "
        r"the estimates, (0\.\d{4}) and (0\.\d{4})",
        tuple(
            f"{x:.4f}"
            for x in (ind["mean_se"], tw["mean_se"], ind["empirical_sd"], tw["empirical_sd"])
        ),
        ind["mean_se"] < ind["empirical_sd"] and tw["mean_se"] < tw["empirical_sd"],
    )
    add(
        "Chapter 6 MC: the pooled fit's upper limit",
        6,
        r"The pooled fit's (\d+) of 100 has an exact two-sided 95% binomial upper limit of (\d\.\d)%",
        (str(pooled["n_covered"]), f"{100 * (1 - 0.025 ** (1 / 100)):.1f}"),
        pooled["n_covered"] == 0,
    )
    add(
        "Chapter 6 MC footnote: degrees of freedom",
        6,
        r"uses the critical value of t with (\d+) degrees of freedom, one fewer than the (\d+) units",
        tuple(str(x) for u in units for x in (u - 1, u)),
    )

    # Chapter 8: the design.
    add(
        "Chapter 8 design: the lag coefficient",
        8,
        r"the outcome is (-0\.8) T_\{it\} - (0\.\d+) T_\{i,t-1\}",
        (f"{TARGET}", f"{gen['lag'] * -TARGET:.2f}"),
    )
    add(
        "Chapter 8 design: the treatment's coefficients",
        8,
        r"(\d+) s_i \(r_t - r_\{t-1\}\).*?a_i \\in \[(\d\.\d), (\d\.\d)\], s_i \\in \[(\d\.\d), (\d\.\d)\]",
        (gen["scale"], *interval(gen["ar"]), *interval(gen["sens"])),
    )
    p = listing.get("ch8 panel")
    if p:
        add(
            "Chapter 8 design: the rows that remain",
            8,
            r"and ([\d,]+) of the ([\d,]+) rows remain",
            (thousands(p["used"]), thousands(p["rows"])),
            all(int(r["n_used"]) == p["used"] for r in runs["ch8_draws"]),
        )
        add(
            "Chapter 8 remark: the controls",
            8,
            r"With (\w+) controls, (\w+) columns of X and the lag",
            (word(p["controls"]), word(p["x"])),
            p["controls"] == p["x"] + 1,
        )
        add(
            "Chapter 8 remark: the dictionary and the folds",
            8,
            r"the dictionary has (\d+) columns, fitted in each fold on the rows of (\w+) of the (\w+) products",
            (
                str(dictionary(p["controls"])),
                word(p["units"] - p["held"][0]),
                word(p["units"]),
            ),
            len(p["held"]) == 1,
        )
    s42 = listing.get("ch8 panel, random_state=42")
    if s42:
        add(
            "Chapter 8 remark: another fold seed",
            8,
            r"with random_state=42 in place of 0, which changes only the assignment of products to folds, "
            r"the same panel gives (-0\.\d{3})",
            (f"{s42['theta']:.3f}",),
        )
    cre = [
        r
        for r in runs["ch8_draws"]
        if (r["nuisance"], r["design"], r["seed"]) == ("cre", "lag+firm+macro", "42")
    ][0]
    add(
        "Chapter 8 remark: cre on this panel",
        8,
        r'On this panel nuisance="cre", with the same learner and folds, gives (-0\.\d{4}) '
        r"\(SE (0\.\d{4})\), "
        r"an interval that contains (-0\.8)",
        (f"{float(cre['estimate']):.4f}", f"{float(cre['se']):.4f}", f"{TARGET}"),
        cre["covered"] == "1"
        and int(cre["not_validated_warnings"]) == 1
        and all(
            listing.get("ch8 panel", {}).get(k, 1)
            == listing.get('ch8 panel, nuisance="cre"', {}).get(k, 2)
            for k in FOLDS
        ),
    )

    # Chapter 8: the panel Monte Carlo.
    seeds8 = sorted({int(r["seed"]) for r in runs["ch8_draws"]})
    add(
        "Chapter 8 MC: seeds",
        8,
        r"Two hundred panels of the moderate design \(seeds (\d+) to (\d+)\)",
        (str(seeds8[0]), str(seeds8[-1])),
        len(seeds8) == 200 and all(len(s["seeds"]) == 200 for s in ch8.values()),
    )
    add(
        "Chapter 8 MC footnote: none failed, cre warned",
        8,
        r"No fit failed, and every cre fit warned that cre is not validated",
        (),
        all(s["n_failed"] == 0 for s in ch8.values())
        and all(s["warned"] == (s["n_draws"] if k[0] == "cre" else 0) for k, s in ch8.items()),
    )
    add(
        "Chapter 8 MC footnote: degrees of freedom",
        8,
        r'With t_9" uses t with (\d+) degrees of freedom, one fewer than the (\w+) products',
        ("9", word(10)),
        {int(r["n_units"]) for r in runs["ch8_draws"]} == {10},
    )
    b, c = ch8[("basis_within", "lag")], ch8[("cre", "lag")]
    mcse_units = [s["bias"] / (s["empirical_sd"] / math.sqrt(s["n_draws"])) for s in (b, c)]
    add(
        "Chapter 8 insight: the lag-only bias",
        8,
        r"With the lag alone both treatments are biased by (\+0\.\d{4}), about (\w+) Monte Carlo standard "
        r"errors, and with the macro series added by (-0\.\d{4}) and (-0\.\d{4})",
        (
            f"{b['bias']:+.4f}",
            word(round(mcse_units[0])),
            f"{ch8[('basis_within', 'lag+macro')]['bias']:.4f}",
            f"{ch8[('cre', 'lag+macro')]['bias']:.4f}",
        ),
        f"{b['bias']:+.4f}" == f"{c['bias']:+.4f}" and round(mcse_units[0]) == round(mcse_units[1]),
    )
    cres = [s for k, s in ch8.items() if k[0] == "cre"]
    add(
        "Chapter 8 insight: cre",
        8,
        r"Under cre the bias stays within (0\.\d{3}) of zero for every control set, and the macro controls "
        r"bring the coverage from (\d+) to (\d+) of (\d+) \((\d+) with t_9\)",
        (
            "0.009",
            str(c["n_covered"]),
            str(ch8[("cre", "lag+macro")]["n_covered"]),
            str(c["n_draws"]),
            str(ch8[("cre", "lag+macro")]["n_covered_t"]),
        ),
        max(abs(s["bias"]) for s in cres) < 0.009,
    )
    firm = ch8[("basis_within", "lag+firm")]
    add(
        "Chapter 8 insight: the firm controls' spread",
        8,
        r"make the estimates' spread (\w+) times larger \((0\.\d{4}) against (0\.\d{4})\)",
        (
            word(round(firm["empirical_sd"] / b["empirical_sd"])),
            f"{firm['empirical_sd']:.4f}",
            f"{b['empirical_sd']:.4f}",
        ),
    )
    full = ch8[("basis_within", "lag+firm+macro")]
    add(
        "Chapter 8 insight: every control",
        8,
        r"with all ten controls, (\d+) columns, the bias is (\+0\.\d{4}) and (\d+) of (\d+) intervals cover",
        (
            str(dictionary(full["n_controls"])),
            f"{full['bias']:+.4f}",
            str(full["n_covered"]),
            str(full["n_draws"]),
        ),
    )
    below = all(s["coverage"] < 0.95 for s in ch8.values())
    add(
        "Chapter 8 insight: no row covers in 95%",
        8,
        r"In every row the normal intervals cover in fewer than (\d+)% of the panels\. With t_9",
        ("95",),
        below,
    )
    add(
        "Chapter 8 summary: no row covers in 95%",
        8,
        r"in every row the normal intervals cover in fewer than (\d+)% of the panels",
        ("95",),
        below,
    )
    worst = ("basis_within", "lag+firm+macro")
    rest = [s["n_covered_t"] / s["n_draws"] for k, s in ch8.items() if k != worst]
    w = ch8[worst]
    add(
        "Chapter 8 insight: coverage with t(9)",
        8,
        r"With t_9 critical values, which allow for ten clusters, the rows cover in (\d+\.\d) to "
        r"(\d+\.\d)% of the panels, except the basis_within row with all ten controls, whose bias "
        r"is (\d\.\d) times its mean standard error \((\d+) of (\d+)\)",
        (
            f"{100 * min(rest):.1f}",
            f"{100 * max(rest):.1f}",
            f"{w['bias'] / w['mean_se']:.1f}",
            str(w["n_covered_t"]),
            str(w["n_draws"]),
        ),
        w["n_covered_t"] / w["n_draws"] < min(rest),
    )

    # Chapter 8: the rolling listing and its Monte Carlo.
    w42 = sorted((w for w in runs["windows"] if w["seed"] == "42"), key=lambda w: int(w["window"]))
    pre = [w for w in w42 if w["regime"] == "pre"]
    post = [w for w in w42 if w["regime"] == "post"]
    mixed = [float(w["estimate"]) for w in w42 if w["regime"] == "mixed"]
    r = listing.get("ch8 rolling")
    if r:
        add(
            "Chapter 8 rolling: product 0's effects",
            8,
            r"Product 0's effect is (-\d\.\d{3}) before month (\d+) and (-\d\.\d{3}) after it",
            (f"{float(pre[0]['truth']):.3f}", str(r["break"]), f"{float(post[0]['truth']):.3f}"),
            len({w["truth"] for w in pre}) == 1 and len({w["truth"] for w in post}) == 1,
        )
        add(
            "Chapter 8 rolling: every window warned",
            8,
            r"Every window warned that a nuisance model's cross-validated R\^2 is below (-0\.\d+): a window of "
            r"(\d+) months with (\d+) controls",
            ("-0.25", str(r["window"]), str(r["controls"])),
            r["warnings"] == len(r["theta"]) and "below -0.25" in runs["tests"][0]["warnings"],
        )
    add(
        "Chapter 8 rolling: windows that cover",
        8,
        r"Of the (\w+) windows that end before the break, (\w+) intervals contain (-\d\.\d{3}); of the (\w+) that "
        r"start after it, (\w+) contains (-\d\.\d{3})",
        (
            word(len(pre)),
            word(sum(int(w["covered"]) for w in pre)),
            f"{float(pre[0]['truth']):.3f}",
            word(len(post)),
            word(sum(int(w["covered"]) for w in post)),
            f"{float(post[0]['truth']):.3f}",
        ),
    )
    add(
        "Chapter 8 rolling: the mixed windows",
        8,
        r"The mixed windows' estimates range from (-?\d\.\d{3}) to (-?\d\.\d{3})",
        (f"{min(mixed):.3f}", f"{max(mixed):.3f}"),
    )
    seeds_w = sorted({int(w["seed"]) for w in runs["windows"]})
    add(
        "Chapter 8 rolling MC: draws",
        8,
        r"The same fit was made on (\d+) draws of the design \(seeds (\d+) to (\d+)\)",
        (str(len(seeds_w)), str(seeds_w[0]), str(seeds_w[-1])),
    )
    add(
        "Chapter 8 rolling MC footnote: MCSE",
        8,
        r"its Monte Carlo standard error, taken over draws because a draw's windows overlap, is (\d\.\d) "
        r"percentage points in both rows",
        (f"{100 * roll['pre']['mcse_by_draw']:.1f}",),
        f"{100 * roll['pre']['mcse_by_draw']:.1f}" == f"{100 * roll['post']['mcse_by_draw']:.1f}",
    )
    add(
        "Chapter 8 rolling MC footnote: none failed",
        8,
        r"No window failed\.",
        (),
        all(roll[k]["n_failed"] == 0 for k in ("pre", "post", "mixed")),
    )
    add(
        "Chapter 8 rolling insight: error SDs",
        8,
        r"the windows' errors have a standard deviation of (0\.\d\d) before the break and (0\.\d\d) after it",
        (f"{roll['pre']['error_sd']:.2f}", f"{roll['post']['error_sd']:.2f}"),
    )
    add(
        "Chapter 8 rolling insight: coverage",
        8,
        r"the intervals cover in (\d+\.\d)% and (\d+\.\d)% of the windows",
        (f"{100 * roll['pre']['coverage']:.1f}", f"{100 * roll['post']['coverage']:.1f}"),
    )
    bt = roll["break_test"]
    add(
        "Chapter 8 rolling insight: the break test",
        8,
        r"rejects in (\d+\.\d)% of the draws",
        (f"{100 * bt['coverage']:.1f}",),
    )
    add(
        "Chapter 8 summary: rolling",
        8,
        r"windows before and after the break cover its effect in about three windows of four, and a break "
        r"test built on their standard errors rejects in about one draw in five, with the break and without it",
        (),
        all(abs(roll[k]["coverage"] - 0.75) < 0.05 for k in ("pre", "post"))
        and abs(bt["coverage"] - 0.2) < 0.05
        and abs(null["rate"] - 0.2) < 0.05,
    )
    add(
        "Chapter 6 remark: the break rule in Chapter 8's design",
        6,
        r"it rejects in about one draw in five with the break and without it",
        (),
        abs(bt["coverage"] - 0.2) < 0.05 and abs(null["rate"] - 0.2) < 0.05,
    )

    # Exercise 8.2.
    t42 = [t for t in runs["tests"] if t["seed"] == "42"][0]
    a, z = w42[int(t42["pre_window"])], w42[int(t42["post_window"])]
    z_again = (float(z["estimate"]) - float(a["estimate"])) / math.hypot(
        float(z["se"]), float(a["se"])
    )
    add(
        "Exercise 8.2: the two windows",
        8,
        r"months (\d+) to (\d+) and (\d+) to (\d+), which do not overlap",
        (a["first_month"], a["last_month"], z["first_month"], z["last_month"]),
        int(a["last_month"]) < int(z["first_month"]),
    )
    add(
        "Exercise 8.2: the statistic",
        8,
        r"= \\frac\{(-?\d\.\d{3}) - \((-?\d\.\d{3})\)\}\{\\sqrt\{(\d\.\d{3})\^2 \+ (\d\.\d{3})\^2\}\} = (\d\.\d\d)",
        (
            f"{float(z['estimate']):.3f}",
            f"{float(a['estimate']):.3f}",
            f"{float(z['se']):.3f}",
            f"{float(a['se']):.3f}",
            f"{float(t42['z']):.2f}",
        ),
        close(z_again, float(t42["z"]), 1e-9),
    )
    add(
        "Exercise 8.2: the critical values",
        8,
        r"This does not reject at the 5% level \(critical value (\d\.\d+)\) and rejects at 10% \((\d\.\d+)\)",
        ("1.96", "1.645"),
        1.645 < float(t42["z"]) < 1.96,
    )
    add(
        "Exercise 8.2: over the draws",
        8,
        r"\|z\| > 1\.96 in (\d+\.\d)% \(Monte Carlo SE (\d\.\d) percentage points\)",
        (f"{100 * bt['coverage']:.1f}", f"{100 * bt['mcse_by_draw']:.1f}"),
    )
    add(
        "Exercise 8.2: the rule without the break",
        8,
        r"with the change at month (\d+) removed, the rule rejects in (\d+\.\d)% \(Monte Carlo SE "
        r"(\d\.\d) percentage points",
        (
            str(r["break"]) if r else "60",
            f"{100 * null['rate']:.1f}",
            f"{100 * math.sqrt(null['rate'] * (1 - null['rate']) / null['n']):.1f}",
        ),
        null["seeds"] == seeds_w and null["failed"] == 0,
    )
    add(
        "Exercise 8.2: the size, and the rate with the break",
        8,
        r"Its size is therefore about (\d+)%, not 5%, and with the break it rejects no more often: "
        r"draw by draw the two rates differ by (\d\.\d) percentage points \(SE (\d\.\d)\)",
        (
            f"{100 * null['rate']:.0f}",
            f"{abs(100 * null['paired']):.1f}",
            f"{100 * null['paired_se']:.1f}",
        ),
        bt["coverage"] <= null["rate"],
    )
    add(
        "Exercise 8.2: the spread of the difference without the break",
        8,
        r"the difference of the two windows' estimates has a standard deviation of (\d\.\d\d), "
        r"and the standard error the statistic gives it averages (\d\.\d\d)\. The two windows' "
        r"errors are positively correlated \((\d\.\d\d)\)",
        (f"{null['sd']:.2f}", f"{null['se']:.2f}", f"{null['corr']:.2f}"),
        null["corr"] > 0 and null["sd"] > null["se"],
    )
    if r:
        code8 = MINTED.findall(EDITIONS[8][0].read_text(encoding="utf-8"))
        (lags,) = [
            int(m)
            for b in code8
            if ROLLING in b
            for m in re.findall(r"treatment_history\((\d)\)", b)
        ]
        (minimum,) = re.findall(
            r"if len\(Y_window\) < (\d+):", (ROOT / "dml_ts/dml/temporal_plr_dml.py").read_text()
        )
        add(
            "Exercise 8.2 (d): the months before month 30 and the smallest window",
            8,
            r"Before month (\d+) the rolling listing's series has (\d+) months, since its first (\w+) "
            r"months have no (\w+)-month history, and RollingWindowDML fits no window of fewer than "
            r"(\d+) rows",
            ("30", str(r["before30"]), word(lags), word(lags), minimum),
            r["before30"] < int(minimum),
        )

    # Exercise 8.1 and the validation step.
    e = runs.get("ex81")
    if e:
        add("Exercise 8.1: the panels", 8, r"on 100 panels, seeds (\d+) to (\d+)", ("42", "141"))
        same = [
            r
            for r in runs["ch8_draws"]
            if (r["nuisance"], r["design"]) == ("cre", "lag+firm+macro")
            and 42 <= int(r["seed"]) <= 141
        ]
        errors = np.array([float(r["estimate"]) - TARGET for r in same])
        add(
            "Exercise 8.1 (d): the same panels under cre",
            8,
            r"give a bias of (-?0\.\d{4}), (\d\.\d) Monte Carlo standard errors, and (\d+) of 100 "
            r"intervals cover",
            (
                f"{errors.mean():.4f}",
                f"{abs(errors.mean()) / (errors.std(ddof=1) / math.sqrt(len(errors))):.1f}",
                str(sum(int(r["covered"]) for r in same)),
            ),
            len(same) == 100 and not any(r["failure"] for r in same),
        )
        add(
            "Exercise 8.1: the fits",
            8,
            r"The bias, (0\.\d{4}), is (\d+)% of the effect's size, the estimates' standard deviation is "
            r"(\d\.\d) times the mean standard error, and (\d+) of 100 intervals cover",
            (
                f"{e['bias']:.4f}",
                f"{100 * e['bias'] / abs(TARGET):.0f}",
                f"{e['empirical_se'] / e['avg_se']:.1f}",
                f"{100 * e['coverage']:.0f}",
            ),
        )
    val = listing.get("ch8 pipeline, then the validation step")
    if val:
        add(
            "Validation step: it fails",
            8,
            r"on its synthetic panel, seed 42, the estimate is (-0\.\d{4}), an error of (\d+)% on this one "
            r"panel",
            (f"{val['estimate']:.4f}", f"{val['bias_pct']:.0f}"),
            abs(val["bias_pct"]) >= 10,
        )
    add(
        "Rate confounding: the sign with the lag, and without it",
        8,
        r"In this chapter's design the bias is small \(the lag rows of [^)]*\)\. Without the lag the "
        r"bias has the other sign",
        (),
        all(runs["ch8"][(n, "lag")]["bias"] > 0 for n in ("basis_within", "cre"))
        and runs["naive"].mean() < TARGET,
    )
    add(
        "Chapter 8 summary: the macro bias",
        8,
        r"remove a bias of about (\w+) Monte Carlo standard errors",
        (word(round(mcse_units[0])),),
    )
    return checks


def matches(text: str, pattern: str) -> list[re.Match]:
    return list(re.finditer(pattern, text))


def mutated(text: str, match: re.Match, group: int) -> str:
    start, end = match.span(group)
    value = text[start:end]
    if value[-1].isdigit():
        new = value[:-1] + str((int(value[-1]) + 1) % 10)
    else:
        names = list(WORDS.values())
        new = names[(names.index(value) + 1) % len(names)] if value in names else value + "x"
    return text[:start] + new + text[end:]


def check_prose(runs: dict, listing: dict[str, dict]) -> None:
    texts = {
        (chapter, edition): plain(path.read_text(encoding="utf-8"), edition)
        for chapter, paths in EDITIONS.items()
        for edition, path in zip(("tex", "mdx"), paths, strict=True)
    }
    caught = tried = 0
    for what, chapter, pattern, expected, condition in prose_checks(runs, listing):
        problems = [] if condition else ["the condition it states does not hold in the runs"]
        for edition in ("tex", "mdx"):
            text = texts[(chapter, edition)]
            hits = matches(text, pattern)
            if len(hits) != 1:
                problems.append(f"{edition}: {len(hits)} matches")
                continue
            if hits[0].groups() != expected:
                problems.append(f"{edition}: {hits[0].groups()} != {expected}")
                continue
            for group in range(1, len(expected) + 1):
                tried += 1
                again = matches(mutated(text, hits[0], group), pattern)
                caught += not (len(again) == 1 and again[0].groups() == expected)
        report(not problems, what, "; ".join(problems) or ", ".join(expected))
    report(
        caught == tried,
        f"each prose number changed in a copy of its edition fails its check: {caught} of {tried}",
    )


def main() -> int:
    import dml_ts

    report(
        Path(dml_ts.__file__).resolve().is_relative_to(ROOT), "dml_ts imported from this checkout"
    )
    listing = check_listings()
    runs = check_runs()
    check_repeats(runs, listing)
    check_tables(runs)
    check_prose(runs, listing)
    print(f"\n{len(failures)} failed" if failures else "\nevery check agrees")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
