"""Compare the numbers Chapter 3 quotes about Experiment 3.3 with the two runs they come from.

Usage (from the repository root):
    venv/bin/python -B docs/audits/2026-11-28_errata_65/chapter_03_numbers.py [TEX MDX]

The two runs are ``chapter_03_experiment_3_3.txt`` (the listing as printed) and
``experiment_3_3_diagnosis.txt`` (the same datasets kept seed by seed), beside this script, and
``checks.txt`` for the default forest's settings. Every number of the Experiment 3.3 passages is
read out of both editions with a pattern that must match exactly once, and compared with the
value formatted at the text's precision. A few sentences state a comparison rather than a
number ("less than 1.7 times", "most of the reduction", "no K reaches 95%"); those are checked
as the comparison they state. The script prints one line per check and exits 1 when a check
fails or a run cannot be parsed. Other chapter paths can be given, so a changed copy of either
edition can be checked.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TEX = ROOT / "chapters/chapter_03.tex"
MDX = ROOT / "web/src/content/chapters/chapter03-validation-framework.mdx"
LISTING = HERE / "chapter_03_experiment_3_3.txt"
DIAGNOSIS = HERE / "experiment_3_3_diagnosis.txt"
CHECKS = HERE / "checks.txt"

FOLDS = (2, 3, 5, 10)
SEP = r"(?:&|\|)"  # a table cell boundary in the tex (&) and the mdx (|) edition
PCT = r"\\?%"  # \% in the tex edition, % in the mdx edition
NUM4 = r"(\d\.\d{4})"


def fail(message: str) -> None:
    raise SystemExit(f"cannot parse the runs: {message}")


def parse_runs() -> dict:
    """Read the values the chapter quotes out of the two runs; refuse anything missing."""
    runs: dict = {
        "listing": {},
        "default": {},
        "ridge": {},
        "pairs": {},
        "fixed": {},
        "designs": {},
    }
    for k, bias, sd, cover in re.findall(
        r"K=(\d+): Bias=([+-]\d\.\d{4}), Std=(\d\.\d{4}), Coverage=(\d+)%",
        LISTING.read_text(encoding="utf-8"),
    ):
        runs["listing"][int(k)] = {"bias": float(bias), "sd": float(sd), "cover": int(cover)}
    text = DIAGNOSIS.read_text(encoding="utf-8")
    row = r"^(default|ridge), K=(\d+) +\| ([+-]\d\.\d{4}) \| (\d\.\d{4}) \| +(\d\.\d{4}) \|.*?\| +(\d+)/100 ="
    for learner, k, error, sd, se, cover in re.findall(row, text, re.M):
        runs[learner][int(k)] = {"error": float(error), "sd": float(sd), "se": float(se),
                                 "cover": int(cover)}  # fmt: skip
    pair = (r"K=(\d+) against K=(\d+): mean error differs by ([+-]\d\.\d{4}) \(paired SE (\d\.\d{4}), "
            r"([+-]\d\.\d) SE\); covered at one only: (\d+) and (\d+) \(exact p = (\d\.\d{3})\)")  # fmt: skip
    for a, b, diff, se, ratio, only_a, only_b, p in re.findall(pair, text):
        runs["pairs"][(int(a), int(b))] = {
            "diff": float(diff), "se": float(se), "ratio": float(ratio),
            "only_a": int(only_a), "only_b": int(only_b), "p": float(p),
        }  # fmt: skip
    fixed = (r"^seed (\d+) \(([+-]\d\.\d{3}) above\), (default|ridge) +\| ([+-]\d\.\d{4}) \|.*?\| +"
             r"(\d+)/(\d+) =")  # fmt: skip
    for seed, above, learner, error, cover, n in re.findall(fixed, text, re.M):
        runs["fixed"][(int(seed), learner)] = {"above": float(above), "error": float(error),
                                               "cover": int(cover), "n": int(n)}  # fmt: skip
    design = (r"K=(\d+) *: SD between designs (\d\.\d{4}), within a design (\d\.\d{4}); mean SE "
              r"(\d\.\d{4}); correlation of the two errors ([+-]\d\.\d{3})")  # fmt: skip
    for k, between, within, se, corr in re.findall(design, text):
        runs["designs"][int(k)] = {"between": float(between), "within": float(within),
                                   "se": float(se), "corr": float(corr)}  # fmt: skip
    n_designs = re.findall(r"^3\. (\d+) designs taken in seed order", text, re.M)
    within_ci = re.findall(
        r"variance within a design ([+-]\d\.\d{5}) \[([+-]\d\.\d{5}), ([+-]\d\.\d{5})\]", text
    )
    n_datasets = re.findall(r"^1\. The listing's (\d+) datasets", text, re.M)
    fresh = re.findall(
        r"^2\. Three designs held fixed, (\d+) fresh datasets from each, K=5", text, re.M
    )
    default_is_forest = "the default learner is the random forest" in text
    depth = re.findall(
        r"RandomForestRegressor\(max_depth=(\d+)", CHECKS.read_text(encoding="utf-8")
    )
    for name, got, want in (
        ("listing rows", len(runs["listing"]), 4), ("default rows", len(runs["default"]), 4),
        ("ridge rows", len(runs["ridge"]), 4), ("pairs", len(runs["pairs"]), 6),
        ("fixed-design rows", len(runs["fixed"]), 6), ("20-design rows", len(runs["designs"]), 4),
        ("design count", len(n_designs), 1), ("within-design interval", len(within_ci), 1),
        ("dataset count", len(n_datasets), 1), ("fresh-dataset count", len(fresh), 1),
        ("forest depth", len(depth), 1),
    ):  # fmt: skip
        if got != want:
            fail(f"{name}: found {got}, expected {want}")
    runs["n_designs"] = int(n_designs[0])
    runs["within_ci"] = tuple(float(v) for v in within_ci[0])
    runs["n_datasets"] = int(n_datasets[0])
    runs["n_fresh"] = int(fresh[0])
    runs["default_is_forest"] = default_is_forest
    runs["depth"] = int(depth[0])
    return runs


def below_above(x: float) -> str:
    return f"{abs(x):.2f} {'below' if x < 0 else 'above'}"


def checks(runs: dict) -> list[tuple[str, str, object]]:
    """(what, pattern with one group, expected text or a test of the captured text)."""
    L, D, R = runs["listing"], runs["default"], runs["ridge"]
    pairs, designs = runs["pairs"], runs["designs"]
    fixed_default = {s: v for (s, learner), v in runs["fixed"].items() if learner == "default"}
    lowest = min(fixed_default, key=lambda s: fixed_default[s]["above"])
    highest = max(fixed_default, key=lambda s: fixed_default[s]["above"])
    closest = min(fixed_default, key=lambda s: abs(fixed_default[s]["above"]))
    ridge_fixed = sorted(
        v["cover"] for (_, learner), v in runs["fixed"].items() if learner == "ridge"
    )
    largest_pair = max(pairs, key=lambda ab: abs(pairs[ab]["diff"]))
    reduction_by_5 = (L[2]["sd"] - L[5]["sd"]) / (L[2]["sd"] - L[10]["sd"])
    ridge_cover = [R[k]["cover"] for k in FOLDS]
    lo, hi = runs["within_ci"][1], runs["within_ci"][2]
    words = {20: "Twenty"}
    out: list[tuple[str, str, object]] = []
    for k in FOLDS:  # the table, row by row
        cell = rf"(?:\\\\|\\hline|\|) {k} {SEP} "
        out += [
            (f"table, K={k}, bias", cell + r"\$([+-]\d\.\d{4})\$", f"{L[k]['bias']:+.4f}"),
            (f"table, K={k}, SD", cell + rf"\$[+-]\d\.\d{{4}}\$ {SEP} {NUM4}", f"{L[k]['sd']:.4f}"),
            (f"table, K={k}, coverage", cell + rf"\$[+-]\d\.\d{{4}}\$ {SEP} \d\.\d{{4}} {SEP} (\d+){PCT}",
             str(L[k]["cover"])),
        ]  # fmt: skip
    out += [
        # The Spread item
        ("SD at K=2", rf"falls as \$K\$ grows, from {NUM4} at \$K=2\$", f"{L[2]['sd']:.4f}"),
        ("SD at K=10", rf"grows, from \d\.\d{{4}} at \$K=2\$ to {NUM4} at \$K=10\$", f"{L[10]['sd']:.4f}"),
        ("share of the data at K=2", rf"of the data \((\d+){PCT} at \$K=2\$", f"{100 * (1 - 1 / 2):.0f}"),
        ("share of the data at K=10", rf"of the data \(\d+{PCT} at \$K=2\$, (\d+){PCT} at \$K=10\$\)",
         f"{100 * (1 - 1 / 10):.0f}"),
        ("most of the reduction reached by K=5", r"(Most) of the reduction is reached by \$K=5\$",
         lambda _: reduction_by_5 > 0.5),
        ("mean SE at K=2", rf"error barely moves \({NUM4} at \$K=2\$", f"{D[2]['se']:.4f}"),
        ("mean SE at K=10", rf"barely moves \(\d\.\d{{4}} at \$K=2\$, {NUM4} at \$K=10\$\)", f"{D[10]['se']:.4f}"),
        ("ridge SD at K=2", rf"barely moves either \({NUM4} and", f"{R[2]['sd']:.4f}"),
        ("ridge SD at K=10", rf"barely moves either \(\d\.\d{{4}} and {NUM4}\)", f"{R[10]['sd']:.4f}"),
        ("designs drawn twice", r"In (\d+) designs drawn twice each", str(runs["n_designs"])),
        ("SD between designs, K=2", rf"across designs falls from {NUM4} at \$K=2\$", f"{designs[2]['between']:.4f}"),
        ("SD between designs, K=10", rf"across designs falls from \d\.\d{{4}} at \$K=2\$ to {NUM4} at \$K=10\$",
         f"{designs[10]['between']:.4f}"),
        ("SD within a design, K=2", rf"Within a design the standard deviation is {NUM4} at \$K=2\$",
         f"{designs[2]['within']:.4f}"),
        ("SD within a design, K=10", rf"Within a design the standard deviation is \d\.\d{{4}} at \$K=2\$ and "
         rf"{NUM4} at \$K=10\$", f"{designs[10]['within']:.4f}"),
        ("the designs do not distinguish the within-design difference from none",
         r"these \d+ designs do not distinguish from (none)", "none" if lo <= 0 <= hi else "a difference"),
        # The Bias item
        ("largest bias", r"biases lie between \$([+-]\d\.\d{4})\$ and", f"{max(L[k]['bias'] for k in FOLDS):+.4f}"),
        ("smallest bias", r"biases lie between \$[+-]\d\.\d{4}\$ and \$([+-]\d\.\d{4})\$",
         f"{min(L[k]['bias'] for k in FOLDS):+.4f}"),
        ("datasets of the pairs", r"On the same (\d+) datasets, in each of the six pairs", str(runs["n_datasets"])),
        ("every pair below the stated multiple of its paired SE",
         r"the difference in bias is less than (\d\.\d) times its paired standard error",
         lambda bound: all(abs(v["ratio"]) < float(bound) and abs(v["diff"]) / v["se"] < float(bound)
                           for v in pairs.values())),
        ("the largest difference is K=2 against K=10", r"The (largest) difference, between \$K=2\$ and \$K=10\$",
         lambda _: largest_pair == (2, 10)),
        ("difference K=2 against K=10", rf"between \$K=2\$ and \$K=10\$, is {NUM4} with a paired",
         f"{abs(pairs[(2, 10)]['diff']):.4f}"),
        ("its paired SE", rf"with a paired standard error of {NUM4}\.", f"{pairs[(2, 10)]['se']:.4f}"),
        # The Coverage item
        ("no K reaches 95%", rf"([Nn]o) \$K\$ reaches the nominal 95{PCT}", lambda _: max(L[k]["cover"] for k in FOLDS) < 95),
        ("coverage gain, K=10 over K=2", r"Coverage is (\d+) points higher at \$K=10\$ than at \$K=2\$",
         str(L[10]["cover"] - L[2]["cover"])),
        ("covered at K=2 only", r"of the 100 datasets, (\d+) are covered at \$K=2\$ and not at \$K=10\$",
         str(pairs[(2, 10)]["only_a"])),
        ("covered at K=10 only", r"and not at \$K=10\$, and (\d+) the other way round", str(pairs[(2, 10)]["only_b"])),
        ("exact p, K=2 against K=10", r"exact \$p = (\d\.\d\d)\$", f"{pairs[(2, 10)]['p']:.2f}"),
        ("the default is a forest", r"of \S*double\S*ml\S* is a (random forest) with trees",
         "random forest" if runs["default_is_forest"] else "not shown"),
        ("its depth", r"with trees of depth at most (\d+)", str(runs["depth"])),
        ("fresh datasets per fixed design", r"one seed fixed and drawing (\d+) fresh datasets", str(runs["n_fresh"])),
        ("lowest seed's mean error", r"the forest averages (\d\.\d\d (?:below|above)) the true effect",
         below_above(fixed_default[lowest]["error"])),
        ("lowest seed's coverage", r"its interval covers in (\d+) of the 40 datasets", str(fixed_default[lowest]["cover"])),
        ("highest seed's mean error", r"For the seed with the highest it averages (\d\.\d\d (?:below|above)) \(",
         below_above(fixed_default[highest]["error"])),
        ("highest seed's coverage", r"it averages \d\.\d\d (?:below|above) \((\d+) of 40\)", str(fixed_default[highest]["cover"])),
        ("closest seed's mean error", r"closest to the truth (\d\.\d\d (?:below|above)) \(",
         below_above(fixed_default[closest]["error"])),
        ("closest seed's coverage", r"closest to the truth \d\.\d\d (?:below|above) \((\d+) of 40\)",
         str(fixed_default[closest]["cover"])),
        ("designs in seed order", r"(Twenty) designs taken in seed order", words.get(runs["n_designs"], "?")),
        ("correlation of the errors at K=5", r"correlate at (\d\.\d\d) across these designs", f"{designs[5]['corr']:.2f}"),
        ("SD within a design at K=5", rf"standard deviation within a design is {NUM4}, against", f"{designs[5]['within']:.4f}"),
        ("mean SE at K=5, 20 designs", rf"against a mean standard error of {NUM4}\.", f"{designs[5]['se']:.4f}"),
        ("ridge datasets", r"the same (\d+) datasets give a coverage of", str(runs["n_datasets"])),
        ("ridge coverage, lowest", rf"give a coverage of (\d+){PCT} to \d+{PCT} at the four fold counts", str(min(ridge_cover))),
        ("ridge coverage, highest", rf"give a coverage of \d+{PCT} to (\d+){PCT} at the four fold counts", str(max(ridge_cover))),
        ("ridge SD at K=5", r"at \$K=5\$: spread (\d\.\d{3}),", f"{R[5]['sd']:.3f}"),
        ("ridge mean SE at K=5", r"spread \d\.\d{3}, mean standard error (\d\.\d{3})\)", f"{R[5]['se']:.3f}"),
        ("ridge coverage in the fixed designs", r"and (\d+ or \d+) of 40 in the three fixed designs",
         f"{ridge_fixed[0]} or {ridge_fixed[-1]}" if len(set(ridge_fixed)) == 2 else "not two values"),
        # The Recommendation
        ("ridge coverage, recommendation, lowest", r"the interval covers in (\d+) to \d+ of the 100 datasets", str(min(ridge_cover))),
        ("ridge coverage, recommendation, highest", r"the interval covers in \d+ to (\d+) of the 100 datasets", str(max(ridge_cover))),
        # The chapter summary
        ("summary, SD at K=2", rf"spread of the forest's estimates, from {NUM4} at \$K=2\$", f"{L[2]['sd']:.4f}"),
        ("summary, SD at K=10", rf"forest's estimates, from \d\.\d{{4}} at \$K=2\$ to {NUM4} at \$K=10\$, most of it",
         f"{L[10]['sd']:.4f}"),
        ("summary, most of it by K=5", r"at \$K=10\$, (most) of it by \$K=5\$", lambda _: reduction_by_5 > 0.5),
        ("summary, forest coverage, lowest", rf"interval covered in (\d+){PCT} to \d+{PCT} of 100 datasets",
         str(min(L[k]["cover"] for k in FOLDS))),
        ("summary, forest coverage, highest", rf"interval covered in \d+{PCT} to (\d+){PCT} of 100 datasets",
         str(max(L[k]["cover"] for k in FOLDS))),
        ("summary, ridge coverage, lowest", rf"with ridge it covered in (\d+){PCT} to \d+{PCT}", str(min(ridge_cover))),
        ("summary, ridge coverage, highest", rf"with ridge it covered in \d+{PCT} to (\d+){PCT}", str(max(ridge_cover))),
    ]  # fmt: skip
    return out


def compare(tex: Path, mdx: Path) -> int:
    editions = {
        name: " ".join(p.read_text(encoding="utf-8").split())
        for name, p in (("tex", tex), ("mdx", mdx))
    }
    failures = 0
    for what, pattern, expected in checks(parse_runs()):
        found, ok = {}, True
        for name, text in editions.items():
            hits = re.findall(pattern, text)
            if len(hits) != 1:
                found[name], ok = f"<{len(hits)} matches>", False
                continue
            found[name] = hits[0]
            ok = ok and bool(expected(hits[0]) if callable(expected) else hits[0] == expected)
        want = "the stated comparison holds" if callable(expected) else expected
        print(
            f"{what}: runs {want}; tex {found['tex']}, mdx {found['mdx']}: {'OK' if ok else 'DIFFERS'}"
        )
        failures += not ok
    return failures


if __name__ == "__main__":
    tex, mdx = (Path(sys.argv[1]), Path(sys.argv[2])) if len(sys.argv) == 3 else (TEX, MDX)
    n = compare(tex, mdx)
    print(f"{n} of the checks differ" if n else "every check agrees")
    raise SystemExit(1 if n else 0)
