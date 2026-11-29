"""Run Appendix A's PythonCall listing from Python, as it is printed, and check what it returns.

Usage (an environment outside the repository; see the README of this folder), from the
repository root:
    <env>/venv/bin/python -B docs/audits/2026-11-28_errata_65/appendix_a_juliacall.py [chapters/appendix_a.tex]

The listing (the Python block that imports ``juliacall``) includes a file of Julia code, makes
a Julia DataFrame ``X`` from a pandas DataFrame ``df``, and calls ``jl.fit_dml(dml, X, T, Y)``;
it does not define ``df``, ``T``, ``Y`` or ``dml``. This script writes Appendix A's estimator
listing (the Julia block that defines ``fit_dml(dml::DoubleML``) to that file, in a temporary
folder, and defines the four names in Python: ``dml`` built from the included listing with
decision trees, ``df`` a pandas DataFrame, ``T`` and ``Y`` NumPy arrays. To build ``dml`` the
script includes the file once before the printed lines; they include it again, which redefines
identical definitions. The printed lines then run unchanged.

It checks the listing's comment (a pandas DataFrame passed as it is does not reach Julia as a
table, and the fit then fails), that the listing's ``X`` is a table, that the call returns, that
``res.ate`` and ``res.se`` are numbers equal to those of the same fit made inside Julia on Julia
copies of the data, and that the estimate is within 3 standard errors of the true effect. Julia
runs on one thread. The script exits 1 when a check fails.
"""

import contextlib
import importlib.metadata
import os
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TEX = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "chapters/appendix_a.tex"
TEXT = TEX.read_text(encoding="utf-8")
FAILURES: list[str] = []


def listings(lang: str) -> list[str]:
    pattern = r"\\begin\{minted\}(?:\[[^\]]*\])?\{" + lang + r"\}\n(.*?)\\end\{minted\}"
    return re.findall(pattern, TEXT, re.S)


def one(blocks: list[str], what: str) -> str:
    if len(blocks) != 1:
        raise SystemExit(f"{len(blocks)} listings of {TEX} {what}; need exactly one")
    return blocks[0]


def check(ok: bool, what: str) -> None:
    print(f"   [{'ok' if ok else 'FAIL'}] {what}")
    if not ok:
        FAILURES.append(what)


estimator = one([b for b in listings("julia") if "function fit_dml(dml::DoubleML" in b],
                "define fit_dml(dml::DoubleML")  # fmt: skip
printed = one([b for b in listings("python") if "juliacall" in b], "use juliacall")
included = one(re.findall(r'jl\.include\("([^"]+)"\)', printed), "include a Julia file")

with tempfile.TemporaryDirectory() as folder:
    os.chdir(folder)  # jl.include resolves the printed file name from here
    Path(included).write_text(estimator, encoding="utf-8")
    os.environ["PYTHON_JULIACALL_THREADS"] = "1"  # read when juliacall starts Julia

    # juliapkg prints where it found Julia and the project (paths of this machine) on stdout
    # when it checks them; those lines go to stderr, so the output holds only the checks.
    with contextlib.redirect_stdout(sys.stderr):
        from juliacall import Main as jl

    jl.include(included)  # before the printed lines, so that dml can be built
    jl.seval("using DataFrames, MLJ")
    Tree = jl.seval("@load DecisionTreeClassifier pkg=DecisionTree verbosity=0")
    Reg = jl.seval("@load DecisionTreeRegressor pkg=DecisionTree verbosity=0")
    versions = {
        "Python": sys.version.split()[0],
        "juliacall": importlib.metadata.version("juliacall"),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "Julia": str(jl.seval("string(VERSION)")),
        "PythonCall": str(jl.seval("string(pkgversion(PythonCall))")),
        "MLJ": str(jl.seval("string(pkgversion(MLJ))")),
        "DataFrames": str(jl.seval("string(pkgversion(DataFrames))")),
    }
    print("versions:", ", ".join(f"{k} {v}" for k, v in versions.items()))

    # A heterogeneous effect with mean 1 and a propensity that is not one half (as in
    # appendix_a_julia.jl, drawn here with NumPy).
    rng = np.random.default_rng(1)
    n = 4000
    x = rng.standard_normal(n)
    e0 = 1 / (1 + np.exp(-(0.5 + x)))
    T = (rng.random(n) < e0).astype(np.int64)
    Y = x + (1 + x) * T + rng.standard_normal(n)
    df = pd.DataFrame({"x": x})
    dml = jl.DoubleML(propensity_model=Tree(max_depth=4, min_samples_leaf=50),
                      outcome_model=Reg(max_depth=4, min_samples_leaf=50))  # fmt: skip
    describe = jl.seval('v -> string(typeof(v), ", a table: ", DataFrames.Tables.istable(v))')

    print(f"1. a pandas DataFrame passed as it is reaches Julia as {describe(df)}")
    try:
        jl.fit_dml(dml, df, T, Y)
        direct = "no error"
    except Exception as exc:
        direct = f"{type(exc).__name__}: {str(exc).splitlines()[0]}"
    print(f"   fit_dml(dml, df, T, Y): {direct}")
    check(not bool(jl.seval("DataFrames.Tables.istable")(df)) and direct != "no error",
          "the listing's comment holds: a pandas DataFrame does not reach Julia as a table")  # fmt: skip

    scope = {"__name__": "__main__", "dml": dml, "df": df, "T": T, "Y": Y}
    try:
        exec(compile(printed, f"{TEX.name}: PythonCall listing", "exec"), scope)
        error = None
    except Exception as exc:  # the listing's failure is the finding, reported below
        error = f"{type(exc).__name__}: {exc}"
    print("2. the printed lines, with df (pandas), T, Y (NumPy) and dml defined")
    check(
        error is None,
        "the printed lines run" + ("" if error is None else f" ({error.splitlines()[0]})"),
    )
    if error is None:
        print(
            f"   the listing's X reaches Julia as {describe(scope['X'])}; T as {jl.typeof(T)}, Y as {jl.typeof(Y)}"
        )
        check(bool(jl.seval("DataFrames.Tables.istable")(scope["X"])), "the listing's X is a table")
        ate, se = scope["ate"], scope["se"]
        print(
            f"   ate = {ate!r}, se = {se!r} (types {type(ate).__name__}, {type(se).__name__}; true ATE 1)"
        )
        check(
            isinstance(ate, float) and isinstance(se, float),
            "res.ate and res.se arrive as Python floats",
        )
        native = jl.seval(
            "(dml, x, T, Y) -> fit_dml(dml, DataFrame(x = collect(Float64, x)), collect(Int, T), "
            "collect(Float64, Y))"
        )(dml, x, T, Y)
        print(
            f"3. the same fit inside Julia on Julia copies: ate = {native.ate!r}, se = {native.se!r}"
        )
        check(abs(ate - native.ate) <= 1e-12 and abs(se - native.se) <= 1e-12,
              "the Python call and the Julia call give the same ate and se (to 1e-12)")  # fmt: skip
        check(abs(ate - 1) < 3 * se, "the estimate is within 3 standard errors of the true ATE")

if FAILURES:
    print(f"{len(FAILURES)} check(s) failed: " + "; ".join(FAILURES))
    raise SystemExit(1)
print("all checks passed")
