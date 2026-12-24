"""Seconds in Python and in Julia for the same work, one thread each (Appendix A).

The functions are read from the listings of chapters/appendix_a.tex, except the two marked below.
Both languages get the same arrays. Where a function draws nothing at random, its two results must
agree to ten digits; the forests draw their own folds and rows, and must agree within their errors.
A time is the fastest of the calls made within a few seconds, after one call that is not counted
(Julia compiles then).

    python docs/audits/2026-12-23_method_comparison/speed.py JULIA_ENV [JULIA]

JULIA_ENV is a Julia environment with MLJ, MLJDecisionTreeInterface and DataFrames, JULIA the
executable. Writes speed.csv.
"""

import os
import re
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable
from importlib.metadata import version
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "JULIA_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor  # noqa: E402
from temporalcv import newey_west_se  # noqa: E402

HERE = Path(__file__).parent
APPENDIX = HERE.parents[2] / "chapters/appendix_a.tex"
SECONDS = 5.0


def listing(language: str, contains: str) -> str:
    text = APPENDIX.read_text(encoding="utf-8")
    blocks = re.findall(
        rf"\\begin{{minted}}\[[^]]*\]{{{language}}}\n(.*?)\\end{{minted}}", text, re.S
    )
    (found,) = [block for block in blocks if contains in block]
    return found


def series(noise_t: np.ndarray, noise_y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """A treatment that reacts to the last outcome: each period needs the one before it."""
    t, y = np.zeros(len(noise_t)), np.zeros(len(noise_y))
    for i in range(1, len(t)):
        t[i] = 0.5 * t[i - 1] + 0.3 * y[i - 1] + noise_t[i]
        y[i] = 0.5 * t[i] + 0.4 * y[i - 1] + noise_y[i]
    return t, y


def fastest(call: Callable[[], object]) -> float:
    call()
    times, stop = [], time.perf_counter() + SECONDS
    while not times or time.perf_counter() < stop:
        start = time.perf_counter()
        call()
        times.append(time.perf_counter() - start)
    return min(times)


def main() -> None:
    environment, *rest = sys.argv[1:]
    code: dict[str, object] = {}
    for name in ("def plr(", "class DoubleML"):
        exec(listing("python", name), code)  # noqa: S102
    plr, double_ml = code["plr"], code["DoubleML"]

    rng = np.random.default_rng(1)
    arrays: dict[str, np.ndarray] = {}
    for label, n in (("small", 200), ("large", 20_000)):
        X = rng.normal(size=(n, 10))
        T = X[:, 0] + rng.normal(size=n)
        arrays |= {
            f"{label}_X": X,
            f"{label}_T": T,
            f"{label}_Y": 0.5 * T + X[:, 1] + rng.normal(size=n),
        }
    X = rng.normal(size=(2_000, 10))
    T = (rng.uniform(size=2_000) < 1 / (1 + np.exp(-X[:, 0]))).astype(float)
    arrays |= {"binary_X": X, "binary_T": T, "binary_Y": T + X[:, 0] + rng.normal(size=2_000)}
    arrays |= {"noise_t": rng.normal(size=600), "noise_y": rng.normal(size=600)}
    arrays["scores"] = series(rng.normal(size=50_000), rng.normal(size=50_000))[1]

    def forests() -> tuple[float, float]:
        shape = {"n_estimators": 100, "min_samples_leaf": 10, "max_features": "sqrt"}
        fit = double_ml(RandomForestClassifier(**shape), RandomForestRegressor(**shape))
        fit.fit(arrays["binary_X"], arrays["binary_T"].astype(int), arrays["binary_Y"])
        return fit.ate_, fit.se_

    def last(pair: tuple[np.ndarray, np.ndarray]) -> tuple[float, float]:
        return pair[0][-1], pair[1][-1]

    small, large = ([arrays[f"{size}_{name}"] for name in "YTX"] for size in ("small", "large"))
    tasks: dict[str, tuple[Callable[[], object], Callable[[], tuple[float, float]]]] = {
        "series": (
            lambda: series(arrays["noise_t"], arrays["noise_y"]),
            lambda: last(series(arrays["noise_t"], arrays["noise_y"])),
        ),
        "plr_small": (lambda: plr(*small), lambda: plr(*small)),
        "plr_large": (lambda: plr(*large), lambda: plr(*large)),
        "hac": (
            lambda: newey_west_se(arrays["scores"], bandwidth=36),
            lambda: (float(newey_west_se(arrays["scores"], bandwidth=36).se), 0.0),
        ),
        "forests": (forests, forests),
    }
    rows = [
        {
            "task": name,
            "language": "Python",
            "seconds": fastest(call),
            "first": first,
            "second": second,
        }
        for name, (call, value) in tasks.items()
        for first, second in [value()]
    ]
    with tempfile.TemporaryDirectory() as folder:
        for name, array in arrays.items():
            array.astype(np.float64).ravel(order="F").tofile(Path(folder, name))
        for name, contains in (("plr", "function plr("), ("aipw", "struct DoubleML")):
            Path(folder, f"{name}.jl").write_text(listing("julia", contains), encoding="utf-8")
        command = [*(rest or ["julia"]), "--startup-file=no", f"--project={environment}"]
        done = subprocess.run(
            [*command, str(HERE / "speed.jl"), folder, str(SECONDS)],
            check=True,
            stdout=subprocess.PIPE,
            text=True,
        )
    for line in done.stdout.splitlines():
        task, seconds, first, second = line.split(",")
        rows.append(
            {
                "task": task,
                "language": "Julia",
                "seconds": float(seconds),
                "first": float(first),
                "second": float(second),
            }
        )
    table = pd.DataFrame(rows)
    wide = table.pivot(index="task", columns="language")
    for task in ("series", "plr_small", "plr_large", "hac"):
        for column in ("first", "second"):
            pair = wide.loc[task, column]
            np.testing.assert_allclose(pair["Julia"], pair["Python"], rtol=1e-10, err_msg=task)
    ate, se = wide.loc["forests", "first"], wide.loc["forests", "second"]
    assert abs(ate["Julia"] - ate["Python"]) < 2 * se["Python"], (ate, se)
    table.to_csv(HERE / "speed.csv", index=False)
    print(table.to_string(index=False))
    print({name: version(name) for name in ("numpy", "scikit-learn", "temporalcv")})


if __name__ == "__main__":
    main()
