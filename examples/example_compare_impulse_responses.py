"""Effects several periods later: local projections, a vector autoregression, and DML.

A unit of treatment raises the outcome in the same period, half of the treatment remains in the
next period, and the outcome keeps half of what it had. The effect after h periods is therefore
(h + 1) / 2**h: 1, 1, 0.75, 0.3125 and 0.0352 at the horizons 0, 1, 2, 4 and 8.

The three methods condition on the same history and differ in what they assume about it. The
autoregression assumes one linear law for every horizon and iterates it. The local projection
fits a linear regression for each horizon. The DML local projection also fits each horizon, and
learns how the history enters.

Usage:
    venv/bin/python examples/example_compare_impulse_responses.py
"""

import numpy as np

from dml_ts.validation.comparison_designs import IMPULSE_RESPONSES, impulse_response
from dml_ts.validation.method_comparison import (
    compare_impulse_responses,
    default_learners,
    repeat_comparison,
)

HORIZONS = (0, 1, 2, 4, 8)
EVERY = default_learners()


def compare(design, periods, rng, horizons, names):
    d = IMPULSE_RESPONSES[design](periods, rng)
    return compare_impulse_responses(
        d.Y,
        d.T,
        d.X,
        horizons,
        truth=[impulse_response(h) for h in horizons],
        learners={name: EVERY[name] for name in names},
    )


def main() -> None:
    for design in ("linear", "interaction"):
        print(f"\n=== {design} confounding, 600 periods, one series ===")
        print(compare(design, 600, np.random.default_rng(0), HORIZONS, ("lasso", "boosting")))

    print("\n=== interaction, 600 periods, 25 series ===")
    print("(by chance a correct 95% interval covers in 0.88 or less of 25 series one time in 8)")
    summary = repeat_comparison(
        lambda rng: compare("interaction", 600, rng, (0, 2, 8), ("boosting",)), replications=25
    )
    print(summary.round(2).to_string())


if __name__ == "__main__":
    main()
