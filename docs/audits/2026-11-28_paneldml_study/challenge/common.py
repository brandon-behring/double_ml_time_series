"""Shared helpers of the challenge scripts. Nothing here imports dml_ts.

- proto_gen:   a generator written from the protocol's section 2 alone (my own draw order);
               returns the latent draws too, so that every structural claim can be checked.
- h2_draw:     my re-implementation of the data in the order of the README's [H2], needed
               only to rebuild the *same bytes* as a stored replication.
- proto_seeds: the seeds of protocol section 5, written from its text.
- load_harness: imports run.py as a module (definitions only) to compare against.
"""
import os
import importlib.util

import numpy as np

ST = os.environ["PANELDML_STUDY_DIR"]  # the folder with the exports and run1
RUN_PY = f"{ST}/export-branch-fdae411/docs/audits/2026-11-28_paneldml_study/run.py"
CELL_INDEX = {"linear": 0, "quadratic": 1, "interactive": 2, "uncorrelated": 3, "twoway": 4,
              "unbalanced": 5, "few_units": 6, "feedback": 7, "absorbed": 8}
M = 6


def load_harness():
    spec = importlib.util.spec_from_file_location("harness_run", RUN_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def proto_seeds(cell, units, replication):
    """Protocol 5: SeedSequence(20261127, spawn_key=(c, N, r)); child 1 data, child 2 learners."""
    ss = np.random.SeedSequence(20261127, spawn_key=(CELL_INDEX[cell], units, replication))
    data, learners = ss.spawn(2)
    return data, learners


def proto_gen(cell, N, rng, twoway_reading="structural"):
    """Protocol section 2, from its text. Returns a dict with observables and latents (all rows)."""
    alpha = rng.standard_normal(N)
    if cell == "uncorrelated":
        mu = 1.3 * rng.standard_normal(N)
    else:
        mu = 1.2 * alpha + 0.5 * rng.standard_normal(N)
    u = rng.standard_normal((N, M))
    eT = rng.standard_normal((N, M))
    eY = rng.standard_normal((N, M))
    X = mu[:, None] + u
    A = np.repeat(alpha[:, None], M, axis=1)
    lam = np.zeros(M)
    if cell == "interactive":
        T = A * X + eT
        Y = 2 * T + A * X + eY
    elif cell == "twoway":
        lam = rng.standard_normal(M)
        if twoway_reading == "structural":  # the README's [H1]
            X = X + lam
            g = X**2
            T = A + 0.8 * g + lam + eT
            Y = 2 * T + A + g + lam + eY
        elif twoway_reading == "shift_after":  # quadratic cell first, then lambda added to X, T, Y
            g = X**2
            T0 = A + 0.8 * g + eT
            Y0 = 2 * T0 + A + g + eY
            X, T, Y = X + lam, T0 + lam, Y0 + lam
        else:
            raise ValueError(twoway_reading)
    elif cell == "feedback":
        g = X**2
        T = np.empty((N, M))
        Y = np.empty((N, M))
        prev = np.zeros(N)
        for p in range(M):
            T[:, p] = alpha + 0.8 * g[:, p] + 0.3 * prev + eT[:, p]
            Y[:, p] = 2 * T[:, p] + alpha + g[:, p] + eY[:, p]
            prev = Y[:, p]
    elif cell == "absorbed":
        g = X**2
        T = np.repeat((alpha + 0.8 * mu**2 + rng.standard_normal(N))[:, None], M, axis=1)
        Y = 2 * T + A + g + eY
    else:
        g = X if cell == "linear" else X**2
        T = A + 0.8 * g + eT
        Y = 2 * T + A + g + eY
    unit = np.repeat(np.arange(N), M)
    date = np.tile(np.arange(M), N)
    out = {"y": Y.ravel(), "t": T.ravel(), "x": X.ravel()[:, None], "unit": unit, "date": date,
           "eT": eT.ravel(), "eY": eY.ravel(), "alpha_row": A.ravel(), "lam_row": lam[date]}
    if cell == "unbalanced":
        keep = rng.random(N * M) >= 0.2
        out = {k: v[keep] for k, v in out.items()}
    out["alpha"], out["mu"], out["lam"] = alpha, mu, lam
    return out


def h2_draw(cell, N, rng):
    """Same panels as the harness, re-implemented in the README [H2] order of draws:
    alpha; z or mu's noise; lambda (two-way only); X noise; e_T; e_Y; the cell's own draws."""
    n = N * M
    unit = np.repeat(np.arange(N), M)
    date = np.tile(np.arange(M), N)
    alpha = rng.normal(size=N)
    mu = 1.3 * rng.normal(size=N) if cell == "uncorrelated" else 1.2 * alpha + rng.normal(scale=0.5, size=N)
    lam = rng.normal(size=M) if cell == "twoway" else np.zeros(M)
    x = mu[unit] + lam[date] + rng.normal(size=n)
    eT = rng.normal(size=n)
    eY = rng.normal(size=n)
    a = alpha[unit]
    if cell == "interactive":
        t = a * x + eT
        y = 2.0 * t + a * x + eY
    elif cell == "feedback":
        t = np.empty(n)
        y = np.empty(n)
        prev = np.zeros(N)
        for p in range(M):
            r = np.flatnonzero(date == p)
            t[r] = (alpha + 0.8 * x[r] ** 2 + 0.3 * prev) + eT[r]
            y[r] = 2.0 * t[r] + alpha + x[r] ** 2 + eY[r]
            prev = y[r]
    elif cell == "absorbed":
        t = (alpha + 0.8 * mu**2 + rng.normal(size=N))[unit]
        y = 2.0 * t + a + x**2 + eY
    else:
        g = x if cell == "linear" else x**2
        t = (a + 0.8 * g + lam[date]) + eT
        y = 2.0 * t + a + g + lam[date] + eY
    out = {"y": y, "t": t, "x": x[:, None], "unit": unit, "date": date, "eT": eT, "eY": eY}
    if cell == "unbalanced":
        keep = rng.random(n) >= 0.2
        out = {k: v[keep] for k, v in out.items()}
    return out
