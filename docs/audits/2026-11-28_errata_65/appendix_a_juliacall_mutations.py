"""Show that ``appendix_a_juliacall.py`` fails on changed copies of Appendix A's PythonCall listing.

Usage: the command of ``appendix_a_juliacall.py`` in the README, with this script's name in
place of that one (it runs that script with the same Python and environment).

Each change is made to a copy of ``chapters/appendix_a.tex`` in a temporary folder; the
appendix is not touched. The unchanged copy must pass, and each change must make the script
exit 1 with the failed check named here.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEX = HERE.parents[2] / "chapters/appendix_a.tex"
SCRIPT = HERE / "appendix_a_juliacall.py"

NAMES = "X = to_table([str(name) for name in df.columns],"
COLUMNS = "             [column.to_numpy() for _, column in df.items()])"
CHANGES = {
    "no `using DataFrames`": ('jl.seval("using DataFrames")\n', "", "the printed lines run"),
    "no `str` around the names": (
        "[str(name) for name in df.columns]", "[name for name in df.columns]",
        "the printed lines run",
    ),
    "the first column only": (
        f"{NAMES}\n{COLUMNS}",
        "X = to_table([str(name) for name in df.columns[:1]],\n"
        "             [column.to_numpy() for _, column in list(df.items())[:1]])",
        "X has df's column names, in order",
    ),
    "no `res`, fixed numbers": (
        "res = jl.fit_dml(dml, X, T, Y)\nate, se = res.ate, res.se",
        "res = None\nate, se = 0.9889581299601005, 0.05000823905577444",
        "the checks of X and res ran",
    ),
    "keyword arguments in place of names and columns": (
        'to_table = jl.seval("""(names, cols) ->\n'
        '    DataFrame([String(n) => collect(c) for (n, c) in zip(names, cols)])""")\n'
        f"{NAMES}\n{COLUMNS}",
        "X = jl.DataFrame(**{name: df[name].to_numpy() for name in df.columns})",
        "the printed lines run",
    ),
}  # fmt: skip


def run(text: str, folder: Path, name: str) -> tuple[int, str]:
    copy = folder / f"{name}.tex"
    copy.write_text(text, encoding="utf-8")
    done = subprocess.run(
        [sys.executable, "-B", str(SCRIPT), str(copy)], capture_output=True, text=True
    )
    return done.returncode, done.stdout


def main() -> int:
    original = TEX.read_text(encoding="utf-8")
    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        code, _ = run(original, folder, "unchanged")
        print(f"unchanged listing: exit {code}")
        failures += code != 0
        for i, (label, (old, new, expected)) in enumerate(CHANGES.items()):
            if original.count(old) != 1:
                raise SystemExit(f"{label}: the text to change occurs {original.count(old)} times")
            code, out = run(original.replace(old, new), folder, f"change{i}")
            failed = [line.strip() for line in out.splitlines() if "[FAIL]" in line]
            caught = code == 1 and any(expected in line for line in failed)
            print(f"{label}: exit {code}; failed: {'; '.join(failed) or 'none'}")
            print(f"   {'caught' if caught else 'MISSED'} (expected a failure of: {expected})")
            failures += not caught
    print(
        "every change is caught" if not failures else f"{failures} change(s) not caught as expected"
    )
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
