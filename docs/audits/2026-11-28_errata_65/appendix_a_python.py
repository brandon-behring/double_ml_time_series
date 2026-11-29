"""Runs Appendix A's Python listing of the DML estimator exactly as it is printed.

The listing is read from the .tex file (the Python block that defines ``class DoubleML``),
executed, and fitted to a sample with a heterogeneous effect of mean 1 and a propensity that
is not one half.

Run:
    venv/bin/python docs/audits/2026-11-28_errata_65/appendix_a_python.py
"""

import re
from pathlib import Path

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression


def main() -> None:
    text = Path("chapters/appendix_a.tex").read_text(encoding="utf-8")
    blocks = re.findall(
        r"\\begin\{minted\}(?:\[[^\]]*\])?\{python\}\n(.*?)\\end\{minted\}", text, re.S
    )
    hits = [block for block in blocks if "class DoubleML" in block]
    if len(hits) != 1:
        raise SystemExit(f"{len(hits)} Python listings define class DoubleML; need exactly one")
    namespace: dict[str, object] = {}
    exec(compile(hits[0], "appendix_a.tex: DML estimator (Python)", "exec"), namespace)

    rng = np.random.default_rng(1)
    n = 4000
    x = rng.standard_normal(n)
    t = rng.binomial(1, 1 / (1 + np.exp(-(0.5 + x))))
    y = x + (1 + x) * t + rng.standard_normal(n)
    fit = namespace["DoubleML"](LogisticRegression(), LinearRegression()).fit(x[:, None], t, y)  # type: ignore[operator]
    print(
        f"Appendix A's Python listing as printed: ate_ = {fit.ate_:.3f}, se_ = {fit.se_:.3f} (true ATE 1)"
    )


if __name__ == "__main__":
    main()
