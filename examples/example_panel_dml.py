"""Panel DML with unit effects and unit-clustered inference.

Demonstrates ``PanelDML`` in the configuration that is supported: the nuisance treatment
``"basis_within"`` with a cross-validated ridge. A cubic dictionary of the control is built
on levels, the within transform is applied to the outcome, the treatment and the dictionary,
and the ridge is fitted on the transformed dictionary. Folds hold out whole units, and the
standard error is clustered by unit.

The panel has the shape of the study behind that choice
(``docs/audits/2026-11-28_paneldml_study``): 80 units, six periods, one control, a unit
effect that is correlated with the control, and confounding that is quadratic in it.

Usage:
    venv/bin/python examples/example_panel_dml.py
"""

import numpy as np
from sklearn.linear_model import RidgeCV

from dml_ts.dml import PanelDML


def main() -> None:
    """Run the panel DML pipeline on synthetic panel data."""
    TRUE_THETA = 2.0

    print("=" * 60)
    print("Panel DML (unit effects, basis first and then the within transform)")
    print("=" * 60)

    rng = np.random.default_rng(42)
    n_units, m = 80, 6
    n_obs = n_units * m
    individual_id = np.repeat(np.arange(n_units), m)
    time_id = np.tile(np.arange(m), n_units)

    # The unit effect confounds the treatment and moves the control's unit mean; the
    # control enters the treatment and the outcome through its square.
    alpha = rng.standard_normal(n_units)
    unit_effect = np.repeat(alpha, m)
    X = (np.repeat(1.2 * alpha + 0.5 * rng.standard_normal(n_units), m))[:, None]
    X = X + rng.standard_normal((n_obs, 1))
    g = X[:, 0] ** 2
    T = unit_effect + 0.8 * g + rng.standard_normal(n_obs)
    Y = TRUE_THETA * T + unit_effect + g + rng.standard_normal(n_obs)

    print(f"  units:        {n_units}")
    print(f"  periods:      {m}")
    print(f"  observations: {n_obs}")
    print(f"  True effect:  {TRUE_THETA}")
    print()

    learner = RidgeCV(alphas=np.logspace(-3, 3, 13))
    model = PanelDML(
        nuisance="basis_within",
        fixed_effects="individual",
        inference="unit_cluster",
        model_y=learner,
        model_t=learner,
        n_folds=4,
        random_state=42,
    )
    result = model.fit(Y, T, X, individual_id, time_id)

    print(f"  Panel DML estimate: {result.theta:.3f} (true: {TRUE_THETA})")
    print(f"  Unit-clustered SE:  {result.se:.4f}")
    print(f"  95% CI:             [{result.ci_lower:.3f}, {result.ci_upper:.3f}]")
    print(
        f"  Scored rows:        {result.n_periods} of {result.n_samples}, "
        f"from {result.n_units} units"
    )


if __name__ == "__main__":
    main()
