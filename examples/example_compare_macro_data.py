"""Quarterly data of the United States, 1959 to 2009: which methods can be trusted on them?

202 quarters are few, and interest rates and unemployment move slowly. Both make learning
difficult. The example goes in two steps.

1. A planted effect. The controls are the real inflation, output growth and unemployment. The
   treatment and the outcome are simulated from them, with an effect of 1, so every method can
   be judged on the very series that the second step uses. The controls confound linearly, or
   only when inflation is above and unemployment below its median.
2. The open question. By how many points does unemployment change when the Treasury bill rate
   rises by one point? The answer is causal only if the rate, given its own history and that of
   the economy, moves for reasons that have nothing to do with later unemployment. That is
   doubtful: a central bank acts on forecasts. The table shows what each method makes of the same
   assumption, and the first step tells which of them to doubt.

The data come with statsmodels and are in the public domain.

Usage:
    venv/bin/python examples/example_compare_macro_data.py
"""

import numpy as np
import pandas as pd
from statsmodels.datasets import macrodata

from dml_ts.validation.method_comparison import (
    compare_impulse_responses,
    compare_time_series,
    default_learners,
    repeat_comparison,
)

EVERY = default_learners()
LEARNERS = {name: EVERY[name] for name in ("lasso", "boosting", "ridge + boosting")}


def quarterly() -> pd.DataFrame:
    """Annualized growth rates of prices and output, and two rates, in percent."""
    data = macrodata.load_pandas().data
    return pd.DataFrame(
        {
            "inflation": 400 * np.log(data["cpi"]).diff(),
            "growth": 400 * np.log(data["realgdp"]).diff(),
            "unemployment": data["unemp"],
            "bill rate": data["tbilrate"],
        }
    ).iloc[1:]


def planted(controls: pd.DataFrame, joint: bool, rng: np.random.Generator):
    """A comparison on the real controls, with a simulated treatment that has effect 1."""
    z = (controls - controls.mean()) / controls.std()
    if joint:
        overheated = (z["inflation"] > z["inflation"].median()) & (
            z["unemployment"] < z["unemployment"].median()
        )
        dose, level = 1.5 * overheated, 2.5 * overheated
    else:
        dose = 0.6 * z["inflation"] - 0.6 * z["unemployment"]
        level = z["inflation"] - z["unemployment"] + 0.5 * z["growth"]
    treatment = dose + rng.normal(size=len(z))
    outcome = 1.0 * treatment + level + rng.normal(size=len(z))
    return compare_time_series(outcome, treatment, z, truth=1.0, learners=LEARNERS)


def main() -> None:
    data = quarterly()
    print(data.describe().loc[["mean", "std", "min", "max"]].round(1).to_string())
    print("correlation with the quarter before:")
    print(data.apply(lambda column: column.autocorr()).round(2).to_string())

    controls = data[["inflation", "growth", "unemployment"]]
    summaries = {
        name: repeat_comparison(
            lambda rng, joint=joint: planted(controls, joint, rng), replications=20
        )[["bias", "rmse", "coverage"]]
        for name, joint in (("linear", False), ("only jointly", True))
    }
    print("\n=== Planted effect of 1 on the real controls, 20 draws; confounding is ... ===")
    print("(by chance a correct 95% interval covers in 0.85 or less of 20 draws one time in 13)")
    print(pd.concat(summaries, axis=1).round(2).to_string())

    print(
        "\n=== Unemployment, in points, h quarters after a rise of the bill rate by one point ==="
    )
    print(
        compare_impulse_responses(
            data["unemployment"],
            data["bill rate"],
            data[["inflation", "growth"]],
            horizons=(1, 4, 8, 12),
            n_lags=2,
            learners=LEARNERS,
        )
    )


if __name__ == "__main__":
    main()
