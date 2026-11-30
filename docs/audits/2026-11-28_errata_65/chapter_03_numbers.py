"""Compare what Chapter 3 says about Experiment 3.3 with the two runs it comes from.

Usage (from the repository root):
    venv/bin/python -B docs/audits/2026-11-28_errata_65/chapter_03_numbers.py [TEX MDX]

The two runs are ``chapter_03_experiment_3_3.txt`` (the listing as printed) and
``experiment_3_3_diagnosis.txt`` (the same datasets kept seed by seed), beside this script, and
``checks.txt`` for the default forest's settings.

Each check reads one passage of both editions (one, the roadmap's range of fold counts, exists
in the tex edition only, and is read there) with a pattern that must match exactly once, after TeX and MDX comments are
removed, and compares what it captures with values computed from the runs. A captured number
must end at a number boundary (``5`` is not read out of ``5,000``). Each pattern holds the
words that say what the number is (which fold count, which seed, which learner), so a change
of those words fails the check as a pattern without a match. Two shares of the data, 50% and
90%, are compared with ``100 (1 - 1/K)``, not with a run.

Sentences that state a comparison are checked as the comparison:

- "most of the reduction" (three times): the standard deviation falls from K=2 to K=10, and
  more than half of that fall is reached by K=5;
- "mostly the spread of that bias across designs" (three times): over the 20 designs, the
  variance between designs falls more from K=2 to K=10 than the variance within a design;
- "the experiment does not separate them": every pair of fold counts differs by less than 1.96
  paired standard errors;
- "less than 1.7 times": 1.7 is the smallest one-decimal bound above every pair's
  |difference| / paired SE;
- "the largest difference": that pair's |difference| is larger than every other pair's;
- "no K reaches the nominal 95%";
- "it is there at every K with the forest and not with ridge", and "no fold count repairs the
  forest's coverage": at every K the forest's coverage lies below, and ridge's at or above,
  95% minus two binomial standard errors (90.6% for 100 datasets);
- "do not resolve a difference of that size": exact p above 0.05;
- "with half the fits": K=5 against K=10.

Not checked: "about eleven minutes", "barely moves" and "barely changes" (the numbers they
describe are checked), "The table's biases are averages over such designs", and "The outcome
here is linear in the treatment and the controls".

The script prints one line per check and exits 1 when a check fails or a run cannot be parsed.
Other chapter paths can be given, so a changed copy of either edition can be checked.
"""

import math
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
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
PCT = r"\\?%"  # \% in the tex edition, % in the mdx edition (a bare % in TeX is a comment)
NUM4 = r"(\d\.\d{4})"
WAY = r"(\d\.\d\d (?:below|above))"
WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 10: "ten", 20: "twenty"}


@dataclass(frozen=True)
class Holds:
    """A captured word that stands for a comparison; it agrees when the comparison holds."""

    what: str
    holds: bool

    def __str__(self) -> str:
        return f"[{self.what}: {'holds' if self.holds else 'FAILS'}]"


Expected = str | Holds | tuple[str | Holds, ...] | Callable[[tuple[str, ...]], tuple[str, ...]]


def fail(message: str) -> None:
    raise SystemExit(f"cannot parse the runs: {message}")


def word(n: int, capital: bool = False) -> str:
    text = WORDS.get(n, f"<no word for {n}>")
    return text.capitalize() if capital else text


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
        r"^2\. Three designs held fixed, (\d+) fresh datasets from each, K=(\d+)", text, re.M
    )
    chosen_at = re.findall(r"estimate at K=(\d+) was lowest, highest, and closest", text)
    default_is_forest = "the default learner is the random forest" in text
    depth = re.findall(
        r"RandomForestRegressor\(max_depth=(\d+)", CHECKS.read_text(encoding="utf-8")
    )
    for name, got, want in (
        ("listing rows", sorted(runs["listing"]), list(FOLDS)),
        ("default rows", sorted(runs["default"]), list(FOLDS)),
        ("ridge rows", sorted(runs["ridge"]), list(FOLDS)),
        ("20-design rows", sorted(runs["designs"]), list(FOLDS)),
        ("pairs", len(runs["pairs"]), 6), ("fixed-design rows", len(runs["fixed"]), 6),
        ("design count", len(n_designs), 1), ("within-design interval", len(within_ci), 1),
        ("dataset count", len(n_datasets), 1), ("fresh-dataset count", len(fresh), 1),
        ("fold count of the selection", len(chosen_at), 1), ("forest depth", len(depth), 1),
    ):  # fmt: skip
        if got != want:
            fail(f"{name}: found {got}, expected {want}")
    runs["n_designs"] = int(n_designs[0])
    runs["within_ci"] = tuple(float(v) for v in within_ci[0])
    runs["n_datasets"] = int(n_datasets[0])
    runs["n_fresh"], runs["fixed_k"] = (int(v) for v in fresh[0])
    runs["chosen_at"] = int(chosen_at[0])
    runs["default_is_forest"] = default_is_forest
    runs["depth"] = int(depth[0])
    if {v["n"] for v in runs["fixed"].values()} != {runs["n_fresh"]}:
        fail("a fixed-design row has a denominator other than the fresh-dataset count")
    return runs


def below_above(x: float) -> str:
    return f"{abs(x):.2f} {'below' if x < 0 else 'above'}"


def checks(runs: dict) -> list[tuple[str, str, Expected, tuple[str, ...]]]:
    """(what, pattern, expected, editions read)."""
    L, D, R = runs["listing"], runs["default"], runs["ridge"]
    pairs, designs = runs["pairs"], runs["designs"]
    n, n_fresh = runs["n_datasets"], runs["n_fresh"]
    fixed_default = {s: v for (s, learner), v in runs["fixed"].items() if learner == "default"}
    n_fixed = len(fixed_default)
    lowest = min(fixed_default, key=lambda s: fixed_default[s]["above"])
    highest = max(fixed_default, key=lambda s: fixed_default[s]["above"])
    closest = min(fixed_default, key=lambda s: abs(fixed_default[s]["above"]))
    ridge_fixed = sorted(
        v["cover"] for (_, learner), v in runs["fixed"].items() if learner == "ridge"
    )
    ratios = {ab: abs(v["diff"]) / v["se"] for ab, v in pairs.items()}
    bound = f"{math.floor(max(ratios.values()) * 10) / 10 + 0.1:.1f}"
    largest = max(pairs, key=lambda ab: abs(pairs[ab]["diff"]))
    strictly_largest = all(
        abs(pairs[largest]["diff"]) > abs(v["diff"]) for ab, v in pairs.items() if ab != largest
    )
    sd_falls = L[2]["sd"] > L[10]["sd"]
    by_5 = sd_falls and (L[2]["sd"] - L[5]["sd"]) / (L[2]["sd"] - L[10]["sd"]) > 0.5
    between_fall = designs[2]["between"] ** 2 - designs[10]["between"] ** 2
    within_fall = designs[2]["within"] ** 2 - designs[10]["within"] ** 2
    mostly_between = between_fall > 0 and between_fall > within_fall
    band = 95 - 2 * 100 * math.sqrt(0.95 * 0.05 / n)  # 95% minus two binomial SEs, in points
    forest_short = all(L[k]["cover"] < band for k in FOLDS)
    ridge_not = all(R[k]["cover"] >= band for k in FOLDS)
    ridge_cover = [R[k]["cover"] for k in FOLDS]
    lo, hi = runs["within_ci"][1], runs["within_ci"][2]
    p = pairs[(2, 10)]["p"]

    def design_k(hit: tuple[str, ...]) -> tuple[str, ...]:
        k = int(hit[0])
        if k not in designs:
            return (f"<no run at K={k}>",)
        d = designs[k]
        return (hit[0], f"{d['corr']:.2f}", f"{d['within']:.4f}", f"{d['se']:.4f}")

    def ridge_k(hit: tuple[str, ...]) -> tuple[str, ...]:
        k = int(hit[0])
        return (hit[0], f"{R[k]['sd']:.3f}", f"{R[k]['se']:.3f}") if k in R else (f"<no K={k}>",)

    both = ("tex", "mdx")
    out: list[tuple[str, str, Expected, tuple[str, ...]]] = []
    for k in FOLDS:  # the table, row by row
        cell = rf"(?:\\\\|\\hline|\|) {k} {SEP} "
        out += [
            (f"table, K={k}, bias", cell + r"\$([+-]\d\.\d{4})\$", f"{L[k]['bias']:+.4f}", both),
            (f"table, K={k}, SD", cell + rf"\$[+-]\d\.\d{{4}}\$ {SEP} {NUM4}", f"{L[k]['sd']:.4f}", both),
            (f"table, K={k}, coverage", cell + rf"\$[+-]\d\.\d{{4}}\$ {SEP} \d\.\d{{4}} {SEP} (\d+){PCT}",
             str(L[k]["cover"]), both),
        ]  # fmt: skip
    out += [
        # The chapter's roadmap and the listing's output line
        ("roadmap: fold counts", r"Experiment 3\.3\}: Cross-fitting sensitivity \((\d+)-(\d+) folds\)",
         (str(min(FOLDS)), str(max(FOLDS))), ("tex",)),
        ("output line: datasets", r"Output\S* \((\d+) datasets[;,]", str(n), both),
        # The Spread item
        ("SD from K=2 to K=10", rf"falls as \$K\$ grows, from {NUM4} at \$K=2\$ to {NUM4} at \$K=10\$\.",
         (f"{L[2]['sd']:.4f}", f"{L[10]['sd']:.4f}"), both),
        ("share of the data at K=2 and K=10", rf"of the data \((\d+){PCT} at \$K=2\$, (\d+){PCT} at \$K=10\$\)",
         (f"{100 * (1 - 1 / 2):.0f}", f"{100 * (1 - 1 / 10):.0f}"), both),
        ("most of the reduction reached by K=5", r"(Most) of the reduction is reached by \$K=5\$\.",
         Holds("SD falls from K=2 to K=10, over half of it by K=5", by_5), both),
        ("what falls is mostly between designs",
         r"What falls with \$K\$ is (mostly) the spread of that bias across designs\.",
         Holds("variance between designs falls more than within", mostly_between), both),
        ("forest mean SE at K=2 and K=10",
         rf"The mean standard error barely moves \({NUM4} at \$K=2\$, {NUM4} at \$K=10\$\)",
         (f"{D[2]['se']:.4f}", f"{D[10]['se']:.4f}"), both),
        ("ridge SD at K=2 and K=10", rf"With ridge the standard deviation barely moves either \({NUM4} and {NUM4}\)",
         (f"{R[2]['sd']:.4f}", f"{R[10]['sd']:.4f}"), both),
        ("designs drawn twice", r"In (\d+) designs drawn twice each", str(runs["n_designs"]), both),
        ("SD between designs, K=2 and K=10",
         rf"mean error across designs falls from {NUM4} at \$K=2\$ to {NUM4} at \$K=10\$\.",
         (f"{designs[2]['between']:.4f}", f"{designs[10]['between']:.4f}"), both),
        ("SD within a design, K=2 and K=10",
         rf"Within a design the standard deviation is {NUM4} at \$K=2\$ and {NUM4} at \$K=10\$, a difference "
         rf"these (\d+) designs do not distinguish from (none)\.",
         (f"{designs[2]['within']:.4f}", f"{designs[10]['within']:.4f}", str(runs["n_designs"]),
          "none" if lo <= 0 <= hi else "a difference"), both),
        # The Bias item
        ("the biases", r"[Tt]he (\w+) biases lie between \$([+-]\d\.\d{4})\$ and \$([+-]\d\.\d{4})\$, and the "
         r"experiment (does not separate) them\.",
         (word(len(L)), f"{max(L[k]['bias'] for k in FOLDS):+.4f}", f"{min(L[k]['bias'] for k in FOLDS):+.4f}",
          Holds("every pair below 1.96 paired SEs", all(r < 1.96 for r in ratios.values()))), both),
        ("the pairs", r"On the same (\d+) datasets, in each of the (\w+) pairs of fold counts the difference in "
         r"bias is less than (\d\.\d) times its paired standard error\.", (str(n), word(len(pairs)), bound), both),
        ("the largest difference", rf"The largest difference, between \$K=(\d+)\$ and \$K=(\d+)\$, is {NUM4} "
         rf"with a paired standard error of {NUM4}\.",
         (str(largest[0]), str(largest[1]), f"{abs(pairs[largest]['diff']):.4f}", f"{pairs[largest]['se']:.4f}")
         if strictly_largest else ("<a tie for the largest>",), both),
        # The Coverage item
        ("no K reaches 95%", rf"([Nn]o) \$K\$ reaches the nominal 95{PCT}\.",
         Holds("forest coverage below 95% at every K", max(L[k]["cover"] for k in FOLDS) < 95), both),
        ("coverage gain, K=10 over K=2", r"Coverage is (\d+) points higher at \$K=10\$ than at \$K=2\$",
         str(L[10]["cover"] - L[2]["cover"]), both),
        ("covered at one fold count only", r"of the (\d+) datasets, (\d+) are covered at \$K=2\$ and not at "
         r"\$K=10\$, and (\d+) the other way round\.",
         (str(n), str(pairs[(2, 10)]["only_a"]), str(pairs[(2, 10)]["only_b"])), both),
        ("exact p, K=2 against K=10", r"The (\d+) datasets (do not resolve) a difference of that size "
         r"\(exact \$p = (\d\.\d\d)\$\)\.", (str(n), Holds("p > 0.05", p > 0.05), f"{p:.2f}"), both),
        ("the shortfall comes from the learner", r"it is there at every \$K\$ with the forest and (not) with "
         r"ridge\.", Holds(f"forest below and ridge at or above {band:.1f}% at every K", forest_short and ridge_not),
         both),
        ("the default forest", r"of \S*double\S*ml\S* is a (random forest) with trees of depth at most (\d+),",
         ("random forest" if runs["default_is_forest"] else "<not shown>", str(runs["depth"])), both),
        ("fresh datasets per fixed design", r"one seed fixed and drawing (\d+) fresh datasets shows it",
         str(n_fresh), both),
        ("the seeds held fixed", r"The (\w+) seeds held fixed were chosen by their estimate at \$K=(\d+)\$, as "
         r"the lowest, the highest and the closest to the true effect",
         (word(n_fixed), str(runs["chosen_at"])), both),
        ("the lowest seed", rf"For the seed with the lowest estimate at \$K=(\d+)\$ the forest averages {WAY} the "
         r"true effect, and its interval covers in (\d+) of the (\d+) datasets\.",
         (str(runs["chosen_at"]), below_above(fixed_default[lowest]["error"]),
          str(fixed_default[lowest]["cover"]), str(n_fresh)), both),
        ("the highest seed", rf"For the seed with the highest it averages {WAY} \((\d+) of (\d+)\)",
         (below_above(fixed_default[highest]["error"]), str(fixed_default[highest]["cover"]), str(n_fresh)), both),
        ("the closest seed", rf"and for the seed closest to the truth {WAY} \((\d+) of (\d+)\)\.",
         (below_above(fixed_default[closest]["error"]), str(fixed_default[closest]["cover"]), str(n_fresh)), both),
        ("designs in seed order", r"(\w+) designs taken in seed order, each drawn a second time, show the same "
         r"without that selection\.", word(runs["n_designs"], capital=True), both),
        ("the designs at one fold count", rf"At \$K=(\d+)\$ the errors of the two datasets of a design correlate "
         rf"at (\d\.\d\d) across these designs, so the error depends on the design\. Pooled over these designs, "
         rf"the standard deviation within a design is {NUM4}, against a mean standard error of {NUM4}\.",
         design_k, both),
        ("ridge coverage", rf'model="ridge"[}}`]* the same (\d+) datasets give a coverage of (\d+){PCT} to '
         rf"(\d+){PCT} at the (\w+) fold counts", (str(n), str(min(ridge_cover)), str(max(ridge_cover)),
                                                  word(len(R))), both),
        ("ridge at one fold count", r"fold counts \(at \$K=(\d+)\$: spread (\d\.\d{3}), mean standard error "
         r"(\d\.\d{3})\)", ridge_k, both),
        ("ridge in the fixed designs", r"and (\d+ or \d+) of (\d+) in the (\w+) fixed designs\.",
         (f"{ridge_fixed[0]} or {ridge_fixed[-1]}" if len(set(ridge_fixed)) == 2 else "<not two values>",
          str(n_fresh), word(n_fixed)), both),
        # The Recommendation
        ("recommendation: most of the reduction", r"\$K=5\$ is a reasonable default for the forest: it reaches "
         r"(most) of the reduction in spread that \$K=10\$ gives, with (half) the fits\.",
         (Holds("SD falls from K=2 to K=10, over half of it by K=5", by_5), Holds("5 of 10 fits", 5 / 10 == 0.5)),
         both),
        ("recommendation: mostly between designs", r"That reduction is (mostly) in the spread of the forest's "
         r"bias across designs;", Holds("variance between designs falls more than within", mostly_between), both),
        ("recommendation: coverage", r"no fold count (repairs) the forest's coverage, and with ridge the interval "
         r"covers in (\d+) to (\d+) of the (\d+) datasets at every one\.",
         (Holds(f"forest below {band:.1f}% at every K", forest_short), str(min(ridge_cover)),
          str(max(ridge_cover)), str(n)), both),
        # The chapter summary
        ("summary: SD", rf"spread of the forest's estimates, from {NUM4} at \$K=2\$ to {NUM4} at \$K=10\$, (most) "
         r"of it by \$K=5\$\.", (f"{L[2]['sd']:.4f}", f"{L[10]['sd']:.4f}",
                                Holds("over half of the fall by K=5", by_5)), both),
        ("summary: mostly between designs", r"What fell was (mostly) the spread of its bias across designs\.",
         Holds("variance between designs falls more than within", mostly_between), both),
        ("summary: coverage", rf"the 95{PCT} interval covered in (\d+){PCT} to (\d+){PCT} of (\d+) datasets at "
         rf"every \$K\$, because of a bias that depends on each dataset's coefficients; with ridge it covered in "
         rf"(\d+){PCT} to (\d+){PCT}\.",
         (str(min(L[k]["cover"] for k in FOLDS)), str(max(L[k]["cover"] for k in FOLDS)), str(n),
          str(min(ridge_cover)), str(max(ridge_cover))), both),
    ]  # fmt: skip
    return out


def strip_comments(text: str, edition: str) -> str:
    """Remove what is never printed: TeX comments, or MDX's {/* ... */} and <!-- ... -->."""
    if edition == "tex":
        return re.sub(r"(?m)(?<!\\)((?:\\\\)*)%.*$", r"\1", text)
    return re.sub(r"\{/\*.*?\*/\}|<!--.*?-->", "", text, flags=re.S)


def bounded(text: str, match: re.Match) -> bool:
    """No captured number continues into a longer one (5 out of 5,000; 0.67 out of 10.67)."""
    for i in range(1, (match.lastindex or 0) + 1):
        start, end = match.span(i)
        before, after = text[max(0, start - 2) : start], text[end : end + 2]
        if re.fullmatch(r"\d", after[:1]) or re.fullmatch(r"[.,]\d", after):
            return False
        if re.fullmatch(r"\d", before[-1:]) or re.fullmatch(r"\d[.,]", before):
            return False
    return True


def agrees(hit: tuple[str, ...], expected: tuple[str | Holds, ...]) -> bool:
    if len(hit) != len(expected):
        return False
    return all(
        e.holds if isinstance(e, Holds) else h == e for h, e in zip(hit, expected, strict=True)
    )


def compare(tex: Path, mdx: Path) -> int:
    editions = {
        name: " ".join(strip_comments(p.read_text(encoding="utf-8"), name).split())
        for name, p in (("tex", tex), ("mdx", mdx))
    }
    failures = 0
    for what, pattern, expected, read in checks(parse_runs()):
        found, want, ok = {}, None, True
        for name in read:
            text = editions[name]
            hits = list(re.finditer(pattern, text))
            if len(hits) != 1:
                found[name], ok = f"<{len(hits)} matches>", False
                continue
            hit = hits[0].groups()
            target = expected(hit) if callable(expected) else expected
            target = target if isinstance(target, tuple) else (target,)
            want = want or target
            found[name] = ", ".join(hit)
            ok = ok and bounded(text, hits[0]) and agrees(hit, target)
            if not bounded(text, hits[0]):
                found[name] += " <a number continues past the match>"
        shown = ", ".join(str(e) for e in want) if want else "<no match to compare>"
        print(f"{what}: runs {shown}; " + "; ".join(f"{name} {found[name]}" for name in read)
              + f": {'OK' if ok else 'DIFFERS'}")  # fmt: skip
        failures += not ok
    return failures


if __name__ == "__main__":
    tex, mdx = (Path(sys.argv[1]), Path(sys.argv[2])) if len(sys.argv) == 3 else (TEX, MDX)
    n = compare(tex, mdx)
    print(f"{n} of the checks differ" if n else "every check agrees")
    raise SystemExit(1 if n else 0)
