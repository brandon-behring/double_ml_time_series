"""Panel DML with unit effects and unit-clustered inference.

Demonstrates ``PanelDML`` on a synthetic panel whose unit effect confounds the treatment.
The nuisance treatment has to be named: here ``"cre"`` (correlated random effects), in which
the learners see the controls and their unit means and within-unit residuals are taken.
Folds hold out whole units, and the standard error is clustered by unit.

Usage:
    venv/bin/python examples/example_panel_dml.py
"""

import numpy as np

from dml_ts.dml import PanelDML


def main() -> None:
    """Run the panel DML pipeline on synthetic panel data."""
    TRUE_THETA = 2.0

    print("=" * 60)
    print("Panel DML (unit effects, correlated random effects)")
    print("=" * 60)

    rng = np.random.default_rng(42)
    n_units, m = 60, 6
    n_obs = n_units * m
    individual_id = np.repeat(np.arange(n_units), m)
    time_id = np.tile(np.arange(m), n_units)

    # Unit-level confounder (the fixed effect) plus idiosyncratic controls.
    unit_effect = np.repeat(rng.standard_normal(n_units), m)
    X = rng.standard_normal((n_obs, 2))
    T = 0.5 * X[:, 0] + unit_effect + rng.standard_normal(n_obs)
    Y = TRUE_THETA * T + X[:, 1] + 3.0 * unit_effect + rng.standard_normal(n_obs)

    print(f"  units:        {n_units}")
    print(f"  periods:      {m}")
    print(f"  observations: {n_obs}")
    print(f"  True effect:  {TRUE_THETA}")
    print()

    model = PanelDML(
        nuisance="cre",
        fixed_effects="individual",
        inference="unit_cluster",
        model_y="ridge",
        model_t="ridge",
        n_folds=3,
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
