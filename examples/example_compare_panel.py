"""Double machine learning beside panel regressions, on 100 units and 6 periods.

Every unit has a level of its own that moves both its treatment and its outcome, so a regression
that ignores the units is wrong. First differences and unit effects remove the levels. In the
second design the control confounds through its square, which only the methods with nonlinear
terms can remove. The effect is 1 in both. All standard errors are clustered by unit.

Usage:
    venv/bin/python examples/example_compare_panel.py
"""

import numpy as np

from dml_ts.validation.comparison_designs import PANEL
from dml_ts.validation.method_comparison import compare_panel, repeat_comparison


def compare(design, units, rng):
    d = PANEL[design](units, rng)
    return compare_panel(d.Y, d.T, d.X, d.unit, d.date, truth=float(d.truth[0]))


def main() -> None:
    for design in ("linear", "square"):
        print(f"\n=== {design} confounding, one panel ===")
        print(compare(design, 100, np.random.default_rng(0)))
        print(f"\n=== {design} confounding, 40 panels ===")
        print("(by chance a correct 95% interval covers in 0.88 or less one time in 20)")
        summary = repeat_comparison(lambda rng, design=design: compare(design, 100, rng), 40)
        print(summary.round(3).to_string())


if __name__ == "__main__":
    main()
