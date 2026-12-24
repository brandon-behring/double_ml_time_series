"""An effect that moves over time: rolling-window DML beside a rolling regression.

The effect rises from 0.5 to 2.5 over 1,500 periods. One regression over the whole sample can
only return an average of it. ``RollingWindowDML`` and an ordinary regression are therefore fitted
to the same windows of 300 periods. Two controls confound only together, which the regression
cannot remove in any window: it follows the rise, at a distance.

A window costs precision. The nuisance functions are learned from the rows of one window, so what
learning gains in bias it can lose in variance.

Usage:
    venv/bin/python examples/example_rolling_window_dml.py
"""

import numpy as np
import pandas as pd

from dml_ts.dml import RollingWindowDML
from dml_ts.validation.classical_estimators import ols_effect
from dml_ts.validation.method_comparison import default_learners

PERIODS, WINDOW, STEP = 1500, 300, 200


def draw(rng):
    X = rng.normal(size=(PERIODS, 3))
    together = (X[:, 0] > 0) & (X[:, 1] > 0)
    effect = np.linspace(0.5, 2.5, PERIODS)
    T = 1.5 * together + rng.normal(size=PERIODS)
    Y = effect * T + 2.5 * together + 0.5 * X[:, 2] + rng.normal(size=PERIODS)
    return Y, T, X, effect


def windows(Y, T, X, effect):
    """One row per window: the effect at its center and the estimate of every method."""
    boosting = default_learners()["boosting"].regressor
    columns = {}
    for name, learner in (("DML, ridge", "ridge"), ("DML, boosting", boosting)):
        model = RollingWindowDML(WINDOW, STEP, model_y=learner, model_t=learner, random_state=0)
        centers, estimates, errors = model.fit(Y, T, X).get_effects()
        columns[name], columns[f"{name}: se"] = estimates, errors
    regressions = []
    for center in centers:
        rows = slice(center - WINDOW // 2, center + WINDOW // 2)
        regressions.append(ols_effect(Y[rows], T[rows], X[rows], hac=True))
    columns["regression"] = [r.value for r in regressions]
    columns["regression: se"] = [r.se for r in regressions]
    table = pd.DataFrame(columns, index=pd.Index(centers, name="center"))
    table.insert(0, "effect", effect[centers])
    return table


def main() -> None:
    data = draw(np.random.default_rng(0))
    whole = ols_effect(*data[:3], hac=True)
    print(f"One regression over all periods: {whole.value:.2f} (standard error {whole.se:.2f})")
    print("\n=== One series, by window ===")
    print(windows(*data).round(2).to_string())

    errors = []
    for seed in range(1, 11):
        table = windows(*draw(np.random.default_rng(seed)))
        methods = [name for name in table if name != "effect" and not name.endswith("se")]
        errors.append(table[methods].sub(table["effect"], axis=0))
    errors = pd.concat(errors)
    print(f"\n=== 10 series, {len(errors)} windows ===")
    summary = {"bias": errors.mean(), "rmse": np.sqrt((errors**2).mean())}
    print(pd.DataFrame(summary).round(2).to_string())


if __name__ == "__main__":
    main()
