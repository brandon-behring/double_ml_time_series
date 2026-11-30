"""Run Appendix A's PythonCall listing from Python, as it is printed, and check what it returns.

Usage (an environment outside the repository; see the README of this folder), from the
repository root:
    <env>/venv/bin/python -B docs/audits/2026-11-28_errata_65/appendix_a_juliacall.py [chapters/appendix_a.tex]

The listing (the Python block that imports ``juliacall``) includes a file of Julia code, loads
DataFrames, builds a Julia DataFrame ``X`` from a pandas DataFrame ``df``, and calls
``jl.fit_dml(dml, X, T, Y)``; it does not define ``df``, ``T``, ``Y`` or ``dml``. This script
writes Appendix A's estimator listing (the Julia block that defines ``fit_dml(dml::DoubleML``)
to that file, in a temporary folder, and defines the four names in Python: ``dml`` built from
the included listing with decision trees (each with a fixed seed, so that the two fits below
do not depend on the state of Julia's default random number generator), ``df`` a pandas
DataFrame of three controls, ``T``
and ``Y`` NumPy arrays. The controls are named so as to catch a conversion that loses or
renames columns: ``x`` (the confounder), ``copycols`` (a keyword of Julia's DataFrame
constructor) and the integer label ``0`` (an integer column). To build ``dml`` the script
includes the file once before the printed lines (which loads MLJ, not DataFrames); the printed
lines include it again, which redefines identical definitions. They then run unchanged, in a
Julia session where ``DataFrame`` is not yet defined.

It checks that the printed lines run; that the listing's ``X`` has ``df``'s column names, in
order, and its values and element types; that ``res.ate`` and ``res.se`` are Python floats
equal to those of the same fit made inside Julia on a DataFrame built in Julia from copies of
the same three columns; that the estimate is within 3 standard errors of the true effect; and
the listing's comment: a pandas DataFrame passed as it is reaches Julia as a non-table, and
the fit then fails with the error of a non-table. ``PYTHON_JULIACALL_THREADS`` is set to 1
before Julia starts (a ``-X juliacall-threads`` option given to Python takes precedence); the
output prints the number of Julia threads. Paths in ``PYTHON_JULIAPKG_PROJECT``,
``PYTHON_JULIAPKG_EXE`` and ``JULIA_DEPOT_PATH`` are made absolute before the script changes
directory. The script exits 1 when a check fails.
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


def absolute_paths() -> None:
    """Make the environment's paths absolute: the script changes directory before Julia starts."""
    for name in ("PYTHON_JULIAPKG_PROJECT", "PYTHON_JULIAPKG_EXE"):
        value = os.environ.get(name)
        if value and os.sep in value:  # a bare command name is looked up on PATH; keep it
            os.environ[name] = os.path.abspath(value)
    depots = os.environ.get("JULIA_DEPOT_PATH")
    if depots:  # an empty entry stands for Julia's default depots; keep it
        parts = depots.split(os.pathsep)
        os.environ["JULIA_DEPOT_PATH"] = os.pathsep.join(
            os.path.abspath(p) if p else p for p in parts
        )


estimator = one([b for b in listings("julia") if "function fit_dml(dml::DoubleML" in b],
                "define fit_dml(dml::DoubleML")  # fmt: skip
printed = one([b for b in listings("python") if "juliacall" in b], "use juliacall")
included = one(re.findall(r'jl\.include\("([^"]+)"\)', printed), "include a Julia file")

absolute_paths()
with tempfile.TemporaryDirectory() as folder:
    os.chdir(folder)  # jl.include resolves the printed file name from here
    Path(included).write_text(estimator, encoding="utf-8")
    os.environ["PYTHON_JULIACALL_THREADS"] = "1"  # read when juliacall starts Julia

    # juliapkg prints where it found Julia and the project (paths of this machine) on stdout
    # when it checks them; those lines go to stderr, so the output holds only the checks.
    with contextlib.redirect_stdout(sys.stderr):
        from juliacall import Main as jl

    jl.include(included)  # before the printed lines, so that dml can be built; loads MLJ
    Tree = jl.seval("@load DecisionTreeClassifier pkg=DecisionTree verbosity=0")
    Reg = jl.seval("@load DecisionTreeRegressor pkg=DecisionTree verbosity=0")

    # A heterogeneous effect with mean 1 and a propensity that is not one half (as in
    # appendix_a_julia.jl, drawn here with NumPy), and two controls that matter to neither.
    rng = np.random.default_rng(1)
    n = 4000
    x = rng.standard_normal(n)
    z = rng.standard_normal(n)
    w = rng.integers(0, 5, n)
    e0 = 1 / (1 + np.exp(-(0.5 + x)))
    T = (rng.random(n) < e0).astype(np.int64)
    Y = x + (1 + x) * T + rng.standard_normal(n)
    df = pd.DataFrame({"x": x, "copycols": z})
    df[0] = w
    # The trees get a seed of their own: without one they take their random choices from a
    # generator derived from Julia's default one, so the result depends on that generator's
    # state, which loading a package between the two fits changes.
    dml = jl.DoubleML(propensity_model=Tree(max_depth=4, min_samples_leaf=50, rng=7),
                      outcome_model=Reg(max_depth=4, min_samples_leaf=50, rng=7))  # fmt: skip

    print("1. the printed lines, with df (pandas: columns 'x', 'copycols', 0), T, Y (NumPy), dml")
    before = bool(jl.seval("isdefined(Main, :DataFrame)"))
    check(not before, "before the printed lines, DataFrame is not defined in Julia's Main")
    scope = {"__name__": "__main__", "dml": dml, "df": df, "T": T, "Y": Y}
    try:
        exec(compile(printed, f"{TEX.name}: PythonCall listing", "exec"), scope)
        error = None
    except Exception as exc:  # the listing's failure is the finding, reported below
        error = f"{type(exc).__name__}: {exc}"
    check(
        error is None,
        "the printed lines run" + ("" if error is None else f" ({error.splitlines()[0]})"),
    )

    jl.seval("using DataFrames, MLJ")  # the checks' own needs, after the printed lines ran
    versions = {
        "Python": sys.version.split()[0],
        "juliacall": importlib.metadata.version("juliacall"),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "Julia": str(jl.seval("string(VERSION)")),
        "PythonCall": str(jl.seval("string(pkgversion(PythonCall))")),
        "MLJ": str(jl.seval("string(pkgversion(MLJ))")),
        "DataFrames": str(jl.seval("string(pkgversion(DataFrames))")),
        "Julia threads": str(jl.seval("Threads.nthreads()")),
    }
    print("versions:", ", ".join(f"{k} {v}" for k, v in versions.items()))
    describe = jl.seval('v -> string(typeof(v), ", a table: ", DataFrames.Tables.istable(v))')
    column = jl.seval("(X, i) -> collect(X[!, i])")

    def check_result() -> None:
        """The checks of the listing's X and res, after the printed lines ran."""
        X = scope["X"]
        names = [str(v) for v in jl.names(X)]
        eltypes = [str(v) for v in jl.seval("X -> eltype.(eachcol(X))")(X)]
        print(f"   X reaches Julia as {describe(X)}; columns {names} of {eltypes}")
        print(f"   T as {jl.typeof(T)}, Y as {jl.typeof(Y)}")
        check(names == [str(c) for c in df.columns], "X has df's column names, in order")
        same = len(names) == df.shape[1] and all(
            np.array_equal(np.asarray(column(X, i + 1)), values.to_numpy())
            for i, (_, values) in enumerate(df.items())
        )
        check(same, "each column of X holds df's values")
        check(eltypes == ["Float64", "Float64", "Int64"], "the columns keep their element types")
        res = scope["res"]
        ate, se = res.ate, res.se
        print(f"   res.ate = {ate!r}, res.se = {se!r} (types {type(ate).__name__}, "
              f"{type(se).__name__}; true ATE 1)")  # fmt: skip
        check(
            isinstance(ate, float) and isinstance(se, float),
            "res.ate and res.se arrive as Python floats",
        )
        check(
            (scope["ate"], scope["se"]) == (ate, se),
            "the listing's ate and se are res.ate and res.se",
        )
        native = jl.seval(
            '(dml, x, z, w, T, Y) -> fit_dml(dml, DataFrame("x" => collect(Float64, x), '
            '"copycols" => collect(Float64, z), "0" => collect(Int, w)), collect(Int, T), '
            "collect(Float64, Y))"
        )(dml, x, z, w, T, Y)
        print(
            "2. the same fit inside Julia, on a DataFrame built in Julia from copies of the "
            f"three columns: ate = {native.ate!r}, se = {native.se!r}"
        )
        check(abs(ate - native.ate) <= 1e-12 and abs(se - native.se) <= 1e-12,
              "the Python call and the Julia call give the same ate and se (to 1e-12)")  # fmt: skip
        check(abs(ate - 1) < 3 * se, "the estimate is within 3 standard errors of the true ATE")

    if error is None:
        try:
            check_result()
        except Exception as exc:  # a broken X or res is a finding: a failed check, not a crash
            check(False, f"the checks of X and res ran ({type(exc).__name__}: "
                         f"{str(exc).splitlines()[0]})")  # fmt: skip

    print(f"3. a pandas DataFrame passed as it is reaches Julia as {describe(df)}")
    try:
        jl.fit_dml(dml, df, T, Y)
        direct = "no error"
    except Exception as exc:
        direct = f"{type(exc).__name__}: {str(exc).splitlines()[0]}"
    print(f"   fit_dml(dml, df, T, Y): {direct}")
    check(
        not bool(jl.seval("DataFrames.Tables.istable")(df))
        and "containers implementing the Tables interface" in direct,
        "the listing's comment holds: a pandas DataFrame does not reach Julia as a table, and "
        "the fit fails with the error of a non-table",
    )

if FAILURES:
    print(f"{len(FAILURES)} check(s) failed: " + "; ".join(FAILURES))
    raise SystemExit(1)
print("all checks passed")
