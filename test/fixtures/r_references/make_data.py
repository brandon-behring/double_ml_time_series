"""Write the two datasets on which reference.R runs the R packages hdm and Matching."""

from pathlib import Path

import numpy as np

HERE = Path(__file__).parent


def main():
    rng = np.random.default_rng(20261223)
    n, p = 120, 40
    X = rng.normal(size=(n, p))
    X[:, 1:] = 0.5 * X[:, :-1] + np.sqrt(0.75) * X[:, 1:]
    T = 0.8 * X[:, 0] + 0.5 * X[:, 3] + rng.normal(size=n)
    Y = 0.5 * T + 0.3 * X[:, 0] + X[:, 6] + 0.7 * X[:, 9] + rng.normal(size=n)
    np.savetxt(HERE / "lasso.csv", np.column_stack([Y, T, X]), delimiter=",", fmt="%.5g")

    # A discrete control makes some distances tie.
    X = np.column_stack([rng.normal(size=(n, 1)), rng.integers(0, 3, n), rng.integers(0, 4, n)])
    D = rng.binomial(1, 1 / (1 + np.exp(-0.8 * X[:, 0])))
    Y = D + X[:, 0] + 0.5 * X[:, 0] ** 2 + 0.4 * X[:, 1] + rng.normal(size=n)
    X[:, 0] = np.round(X[:, 0], 0)
    np.savetxt(HERE / "matching.csv", np.column_stack([Y, D, X]), delimiter=",", fmt="%.5g")


if __name__ == "__main__":
    main()
