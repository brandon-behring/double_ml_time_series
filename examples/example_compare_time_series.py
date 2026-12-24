"""Double machine learning beside other methods, on one ordered series with a known effect.

Every table fits the same periods with every method that applies: a static regression, a
regression on the history, their flexible versions, lasso selection, and DML with three kinds of
folds and several learners. The effect is 1 in all designs.

    feedback     the treatment reacts to the last outcome, so the past confounds
    interaction  two controls act as a pair: a jump where both are above zero
    persistent   the controls have autoregressive coefficient 0.98: they move slowly, and four
                 times as far from their mean as in the other designs

The last part repeats two of the designs, because one series cannot show how often a method is
right.

Usage:
    venv/bin/python examples/example_compare_time_series.py
"""

import numpy as np
import pandas as pd

from dml_ts.validation.comparison_designs import TIME_SERIES
from dml_ts.validation.method_comparison import (
    compare_time_series,
    default_learners,
    repeat_comparison,
)

EVERY = default_learners()


def compare(design, periods, rng, names):
    d = TIME_SERIES[design](periods, rng)
    learners = {name: EVERY[name] for name in names}
    return compare_time_series(
        d.Y, d.T, d.X, truth=d.truth, nuisances=d.nuisances, learners=learners
    )


def main() -> None:
    names = ("lasso", "boosting", "ridge + boosting")
    for design in ("feedback", "interaction", "persistent"):
        print(f"\n=== {design}, 600 periods, one series ===")
        print(compare(design, 600, np.random.default_rng(0), names))

    summaries = {
        design: repeat_comparison(
            lambda rng, design=design: compare(design, 400, rng, names[1:]), replications=20
        )[["bias", "rmse", "coverage"]]
        for design in ("feedback", "persistent")
    }
    print("\n=== 400 periods, 20 series of each design ===")
    print("(by chance a correct 95% interval covers in 0.85 or less of 20 series one time in 13)")
    print(pd.concat(summaries, axis=1).round(2).to_string())


if __name__ == "__main__":
    main()
