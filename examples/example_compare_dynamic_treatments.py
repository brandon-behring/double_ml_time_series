"""Treatments in several periods: what each regression gets wrong, and what g-estimation does.

500 units are treated in three periods. A treatment changes the state of the unit, and the state
influences the next treatment and the final outcome. The question is the effect of each period's
treatment on the final outcome, with the later treatments held fixed. It is 0.8, 1.1 and 0.5 for
periods 1, 2 and 3.

One regression cannot answer it for all periods. Without the later states the later treatments
are confounded. With them, the part of an early treatment's effect that runs through the later
states is removed. G-estimation goes backwards: it estimates the last effect, subtracts it from
the outcome, and moves on to the period before.

Usage:
    venv/bin/python examples/example_compare_dynamic_treatments.py
"""

import numpy as np

from dml_ts.validation.comparison_designs import DYNAMIC_TREATMENTS
from dml_ts.validation.method_comparison import (
    compare_dynamic_treatments,
    default_learners,
    repeat_comparison,
)

EVERY = default_learners()


def compare(design, units, rng, names):
    d = DYNAMIC_TREATMENTS[design](units, rng)
    learners = {name: EVERY[name] for name in names}
    return compare_dynamic_treatments(d.Y, d.T, d.X, d.unit, truth=d.truth, learners=learners)


def main() -> None:
    for design in ("linear", "interaction"):
        print(f"\n=== {design} confounding, 500 units, one dataset ===")
        print(compare(design, 500, np.random.default_rng(0), ("lasso", "boosting")))

    print("\n=== interaction, 500 units, 25 datasets ===")
    print("(by chance a correct 95% interval covers in 0.88 or less of 25 datasets one time in 8)")
    summary = repeat_comparison(
        lambda rng: compare("interaction", 500, rng, ("ridge + boosting",)), replications=25
    )
    print(summary.round(2).to_string())


if __name__ == "__main__":
    main()
