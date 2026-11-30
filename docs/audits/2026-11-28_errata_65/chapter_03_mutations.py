"""Show that ``chapter_03_numbers.py`` fails on changed copies of Chapter 3's two editions.

Usage (from the repository root):
    venv/bin/python -B docs/audits/2026-11-28_errata_65/chapter_03_mutations.py

Two kinds of change, each made to a copy of the editions in a temporary folder; the chapters
are not touched.

1. Every captured item of every check, in each edition the check reads, is changed alone (a
   number's last digit goes up by one; a word is replaced or extended). The copies are written
   without comments and on one line, as the checker reads them; the unchanged texts in that
   form must pass.
2. Edits of the words around the numbers, in the original files: another fold count, seed or
   learner named; a comparison reversed; the old sentence kept in a TeX or MDX comment while
   the visible value changes; a number continued past the match (``5`` as ``5,000``); a bare
   ``%`` in the tex edition, where TeX starts a comment.

Every change must make the checker exit 1. Four edits test one of the checker's safeguards
(comment removal, or the number boundary): each is run a second time with that safeguard
disabled, and must then pass, which shows that the safeguard is what catches it. The script
prints a count of each kind and every change that went otherwise, and exits 1 when one did or
the unchanged texts fail.
"""

import contextlib
import importlib.util
import io
import re
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("chapter_03_numbers", HERE / "chapter_03_numbers.py")
assert spec is not None and spec.loader is not None
c3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c3)

WORDS = {"Twenty": "Thirty", "none": "some", "Most": "Much", "most": "much", "No": "One",
         "no": "one", "not": "also", "half": "a third of", "mostly": "partly",
         "repairs": "fixes", "does not separate": "separates",
         "do not resolve": "resolve"}  # fmt: skip

BOTH = ("tex", "mdx")
P_SENTENCE = "The 100 datasets do not resolve a difference of that size (exact $p = 0.18$)."
EDITS = {
    "these 20 designs -> 30": [(BOTH, "these 20 designs do not distinguish", "these 30 designs do not distinguish")],
    "At K=5 the errors -> K=2": [(BOTH, "At $K=5$ the errors of the two datasets", "At $K=2$ the errors of the two datasets")],
    "chosen at K=5 -> K=10": [(BOTH, "chosen by their estimate at $K=5$", "chosen by their estimate at $K=10$")],
    "the lowest seed -> the highest": [(BOTH, "For the seed with the lowest estimate at $K=5$", "For the seed with the highest estimate at $K=5$")],
    "recommendation: most -> little": [(BOTH, "it reaches most of the reduction in spread", "it reaches little of the reduction in spread")],
    "recommendation: no fold count repairs -> every": [(BOTH, "no fold count repairs the forest's coverage", "every fold count repairs the forest's coverage")],
    "tex: 93\\% -> a bare 93%": [(("tex",), "coverage of 93\\% to 95\\% at the four", "coverage of 93% to 95\\% at the four")],
    "output line: 100 datasets -> 200": [(("tex",), "(100 datasets; about eleven", "(200 datasets; about eleven"), (("mdx",), "**Output** (100 datasets,", "**Output** (200 datasets,")],
    "four biases -> three": [(("tex",), "The four biases lie", "The three biases lie"), (("mdx",), "the four biases lie", "the three biases lie")],
    "what falls is mostly between designs -> sampling error": [(BOTH, "What falls with $K$ is mostly the spread of that bias across designs.", "What falls with $K$ is mostly sampling error.")],
    "summary: what fell -> sampling error": [(BOTH, "What fell was mostly the spread of its bias across designs.", "What fell was mostly sampling error.")],
    "pooled over these designs -> the three fixed designs": [(BOTH, "Pooled over these designs, the standard", "Pooled over the three fixed designs, the standard")],
    "does not separate them -> separates them": [(BOTH, "and the experiment does not separate them", "and the experiment separates them")],
    "tex roadmap: 2-10 folds -> 2-20": [(("tex",), "(2-10 folds)", "(2-20 folds)")],
    "falls as K grows -> rises": [(BOTH, "falls as $K$ grows", "rises as $K$ grows")],
    "half the fits -> a tenth": [(BOTH, "with half the fits", "with a tenth of the fits")],
    "the three seeds held fixed -> four": [(BOTH, "The three seeds held fixed", "The four seeds held fixed")],
    "not with ridge -> with ridge": [(BOTH, "with the forest and not with ridge", "with the forest and with ridge")],
    "tex: p changed, the old sentence kept in a TeX comment": [(("tex",), P_SENTENCE, P_SENTENCE.replace("0.18", "0.4") + "\n% " + P_SENTENCE + "\n")],
    "mdx: p changed, the old sentence kept in an MDX comment": [(("mdx",), P_SENTENCE, P_SENTENCE.replace("0.18", "0.4") + " {/* " + P_SENTENCE + " */}")],
    "depth 5 -> 5,000": [(BOTH, "depth at most 5,", "depth at most 5,000,")],
    'model="ridge" -> "lasso"': [(BOTH, 'model="ridge"', 'model="lasso"')],
    "recommendation: most -> less than half": [(BOTH, "it reaches most of the reduction", "it reaches less than half of the reduction")],
    "17 of the 40 datasets -> of the 50": [(BOTH, "17 of the 40 datasets", "17 of the 50 datasets")],
    "1.7 times -> 5.0 times": [(BOTH, "less than 1.7 times", "less than 5.0 times")],
    "largest pair K=2, K=10 -> K=3, K=5": [(BOTH, "between $K=2$ and $K=10$, is 0.0085", "between $K=3$ and $K=5$, is 0.0085")],
    "summary: 77% -> 78%": [(("tex",), "covered in 77\\% to 82\\%", "covered in 78\\% to 82\\%"), (("mdx",), "covered in 77% to 82%", "covered in 78% to 82%")],
}  # fmt: skip
SAFEGUARD = {
    "tex: 93\\% -> a bare 93%": "comments",
    "tex: p changed, the old sentence kept in a TeX comment": "comments",
    "mdx: p changed, the old sentence kept in an MDX comment": "comments",
    "depth 5 -> 5,000": "boundary",
}
assert set(SAFEGUARD) <= set(EDITS), set(SAFEGUARD) - set(EDITS)


def disabled(safeguard: str) -> contextlib.AbstractContextManager[None]:
    """Run the checker with comment removal, or the number boundary, turned off."""
    name, stand_in = {
        "comments": ("strip_comments", lambda text, edition: text),
        "boundary": ("bounded", lambda text, match: True),
    }[safeguard]

    @contextlib.contextmanager
    def swap():
        real = getattr(c3, name)
        setattr(c3, name, stand_in)
        try:
            yield
        finally:
            setattr(c3, name, real)

    return swap()


def run(texts: dict[str, str], folder: Path) -> int:
    for name, text in texts.items():
        (folder / f"chapter.{name}").write_text(text, encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        return c3.compare(folder / "chapter.tex", folder / "chapter.mdx")


def change(item: str) -> str:
    if re.search(r"\d", item):
        i = max(i for i, ch in enumerate(item) if ch.isdigit())
        return item[:i] + str((int(item[i]) + 1) % 10) + item[i + 1 :]
    return WORDS.get(item, item + "x")


def main() -> int:
    original = {n: p.read_text(encoding="utf-8") for n, p in (("tex", c3.TEX), ("mdx", c3.MDX))}
    flat = {n: " ".join(c3.strip_comments(t, n).split()) for n, t in original.items()}
    passed: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        base_flat, base = run(flat, folder), run(original, folder)
        print(f"unchanged editions: {base} checks differ; in the one-line form: {base_flat}")
        n_items = 0
        for what, pattern, _, read in c3.checks(c3.parse_runs()):
            for name in read:
                match = re.search(pattern, flat[name])
                assert match is not None, (what, name)
                for group in range(1, (match.lastindex or 0) + 1):
                    a, b = match.span(group)
                    texts = dict(flat)
                    texts[name] = flat[name][:a] + change(flat[name][a:b]) + flat[name][b:]
                    n_items += 1
                    if run(texts, folder) == 0:
                        passed.append(f"{what} [{name}] item {group}: {flat[name][a:b]!r}")
        print(f"1. captured items changed one at a time: {n_items}; "
              f"caught {n_items - len(passed)}")  # fmt: skip
        first = len(passed)
        for label, edits in EDITS.items():
            texts = dict(original)
            for names, old, new in edits:
                for name in names:
                    if texts[name].count(old) != 1:
                        raise SystemExit(
                            f"{label}: {old!r} occurs {texts[name].count(old)} times in {name}"
                        )
                    texts[name] = texts[name].replace(old, new)
            if run(texts, folder) == 0:
                passed.append(f"edit: {label}")
            elif label in SAFEGUARD:
                with disabled(SAFEGUARD[label]):
                    without = run(texts, folder)
                print(f"   {label}: caught; with {SAFEGUARD[label]} disabled, exit {without}")
                if without != 0:
                    passed.append(f"edit: {label} is caught without its safeguard too")
        print(
            f"2. edits of the surrounding words: {len(EDITS)}; caught {len(EDITS) - len(passed) + first}"
        )
    for line in passed:
        print(f"   PASSED (a change the checker missed): {line}")
    ok = base == 0 and base_flat == 0 and not passed
    print("every change is caught" if ok else "a change was missed or the unchanged texts fail")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
