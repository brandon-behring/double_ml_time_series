"""An effect that moves over time: rolling-window DML beside a rolling regression.

The effect rises from 0.5 to 2.5 over 1,500 periods. One regression over the whole sample can
only return an average of it. ``RollingWindowDML`` and an ordinary regression are therefore fitted
to the same windows of 300 periods. The confounder is a jump where two controls are both above zero.
The regression cannot remove it in any window: it follows the rise, at a distance.

How the folds of a window are cut matters as much. ``RollingWindowDML`` uses forward folds unless it is
told otherwise. The first 75 rows of a window only train, and the next 75 are predicted from them alone.
Of so few rows a tenth, eight rows, decides when boosting stops, and it stops too soon. Without early
stopping the trees learn more of the jump. And because the first rows are never scored, the estimate
belongs to dates after the center of the window, where the effect is higher. No learner repairs that.

With ``cv_strategy="two_sided"`` every row of a window is scored, and predicted from the 200 rows of the
other two blocks. With the random folds of ``double_ml`` it is predicted from 240 others. The same trees
then leave little of the bias. Random folds are right here only because the noise is independent from
period to period; two-sided folds, with a gap, also stand noise that is correlated over a few periods.

If the controls act in the same way throughout, the nuisance functions can also be learned once from
all periods, with time as one more control. Only the slope of the residuals is then estimated by
window. The last method does this.

Usage:
    venv/bin/python examples/example_rolling_window_dml.py
"""

import numpy as np
import pandas as pd
from sklearn.base import clone

from dml_ts.dml import RollingWindowDML, double_ml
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
    learners = {"ridge": "ridge", "boosting": boosting}
    learners["no early stop"] = clone(boosting).set_params(early_stopping=False)  # all 100 trees
    runs = {name: (learner, {}) for name, learner in learners.items()}
    for name in ("boosting", "no early stop"):
        runs[f"{name}, two-sided"] = learners[name], {"cv_strategy": "two_sided"}
    columns = {}
    for name, (learner, folds) in runs.items():
        name = f"DML, {name}"
        model = RollingWindowDML(
            WINDOW, STEP, model_y=learner, model_t=learner, random_state=0, **folds
        )
        centers, estimates, errors = model.fit(Y, T, X).get_effects()
        columns[name], columns[f"{name}: se"] = estimates, errors
    rows = [slice(center - WINDOW // 2, center + WINDOW // 2) for center in centers]
    random_folds = [double_ml(Y[w], T[w], X[w], model=boosting) for w in rows]
    columns["DML, random folds"] = [fit.theta for fit in random_folds]
    columns["DML, random folds: se"] = [fit.se for fit in random_folds]
    once = double_ml(Y, T, np.column_stack([X, np.arange(PERIODS)]), model=boosting)
    slopes = {"regression": (Y, T, X)}
    slopes["DML, learned once"] = (once.Y_residual, once.T_residual, np.empty((PERIODS, 0)))
    for name, (y, t, controls) in slopes.items():
        fits = [ols_effect(y[w], t[w], controls[w], hac=True) for w in rows]
        columns[name] = [fit.value for fit in fits]
        columns[f"{name}: se"] = [fit.se for fit in fits]
    table = pd.DataFrame(columns, index=pd.Index(centers, name="center"))
    table.insert(0, "effect", effect[centers])
    return table


def main() -> None:
    data = draw(np.random.default_rng(0))
    whole = ols_effect(*data[:3], hac=True)
    print(f"One regression over all periods: {whole.value:.2f} (standard error {whole.se:.2f})")
    print("\n=== One series, by window ===")
    table = windows(*data)
    print(table[[name for name in table if not name.endswith("se")]].round(2).to_string())

    errors, covered = [], []
    for seed in range(1, 11):
        table = windows(*draw(np.random.default_rng(seed)))
        methods = [name for name in table if name != "effect" and not name.endswith("se")]
        errors.append(table[methods].sub(table["effect"], axis=0))
        inside = {name: errors[-1][name].abs() < 1.96 * table[f"{name}: se"] for name in methods}
        covered.append(pd.DataFrame(inside))
    errors = pd.concat(errors)
    print(f"\n=== 10 series, {len(errors)} windows ===")
    summary = {"bias": errors.mean(), "rmse": np.sqrt((errors**2).mean())}
    summary["coverage"] = pd.concat(covered).mean()
    print(pd.DataFrame(summary).round(2).to_string())


if __name__ == "__main__":
    main()
