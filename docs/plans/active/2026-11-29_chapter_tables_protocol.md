# Chapters 6 and 8: the protocol of their Monte Carlo tables (frozen)

Date: 2026-11-29. Status: **frozen.** Its SHA-256 is recorded in
`docs/plans/active/2026-11-24_backlog_landing.md` (Addendum 8), in the commit that holds it and
the two scripts, which is pushed before any seed of section 7 runs. A change after that is an
amendment, dated, with its reason, appended to section 9; the results of every run are kept.

## 1. Source and rule

The owner's decisions of 2026-11-29 (Addendum 8):

- Chapter 6's table is recomputed on the chapter's own design with the supported configuration
  of the PanelDML study (`nuisance="basis_within"` with `RidgeCV`), and the chapter says that
  this design lies outside the study's (one control, six periods, 80 or 160 units).
- Chapter 8 is recomputed in the same pull request. Its listings use `basis_within` with
  `RidgeCV`; its Monte Carlo table reports `basis_within` and `cre` side by side.
- The configurations are fixed here, before the runs, and the results are **printed whatever
  they show**. A re-run after the results are seen is an amendment (section 9).

Every fit that raises stays in the draws as a row with its exception and counts as an interval
that does not cover. No draw is dropped, and no seed is replaced.

## 2. Chapter 6: `scripts/mc_panel_dml_table.py`

- **Design** (the script's, unchanged from `main`): 40 units of 15 periods, rows unit-major,
  true slope 2. `alpha_i ~ N(0, 1)`; two controls `X ~ N(0, 1)` drawn independently of
  `alpha_i`; `T = 0.5 X0 + 0.8 alpha_i + N(0, 1)`; `Y = 2 T + X0 + alpha_i + N(0, 1)`. The
  confounding through the controls is linear, the unit effect enters both equations, and there
  are no period effects.
- **Seeds:** 1000 to 1099, one panel each (`np.random.default_rng(seed)`).
- **Fits**, each with `RidgeCV(alphas=np.logspace(-3, 3, 13))` for both learners:
  `pooled` (`double_ml`, 5 folds of rows; its standard error treats the rows as independent),
  `individual` and `twoway`
  (`PanelDML(nuisance="basis_within")`, 5 folds of whole units, unit-clustered standard error,
  `random_state=0`).
- **Printed:** one row per fit: bias, empirical SD (`ddof=1`), mean SE, intervals that cover
  out of 100 with the package's normal critical values, and, for the two `PanelDML` rows, out
  of 100 with `t(N - 1)` critical values, `N` the units with a scored row (39 degrees of freedom
  here; computed from the estimate and its SE, since the package has no such option).
- **The footnote says:** the design lies outside the study's; the pooled row differs from the
  others in its folds (rows, not units) and its standard error (not clustered), as well as in
  its fixed effects; the design has no period effects, so the two-way row removes no more than
  the individual row needs.

## 3. Chapter 8 panel: `scripts/mc_insurance_pricing.py`, part 1

- **Design:** `create_insurance_dgp(realism="moderate", n_periods=120, n_products=10,
  true_tau=-0.8, seed=seed)`, seeds 42 to 241. Its outcome is
  `-0.8 T_t - 0.24 T_(t-1) + macro + product effect + AR(1) error`. A product's treatment is
  `a_p T_(t-1) + 100 s_p (fed_funds_t - fed_funds_(t-1)) + noise`, with `a_p` drawn from
  [0.2, 0.4] and `s_p` from [0.3, 0.7] for each product, and no product intercept. Those
  coefficients differ from product to product, which the PanelDML study treats as outside the
  model (no slope of the controls that differs from unit to unit); the chapter says so. `X` is
  four firm controls, which enter neither equation, and the five macro controls of the month.
- **Rows:** those with the previous month's treatment of the same product
  (`dgp.treatment_history(1)`): each product's first month is left out, 1,190 rows.
- **Control sets**, every one with that lag as its last column: `lag`, `lag+firm`,
  `lag+macro`, `lag+firm+macro`. The last is the fit `validate_dgp_recovery` makes, column for
  column.
- **Fits:** `PanelDML(nuisance=..., fixed_effects="individual", inference="unit_cluster",
  n_folds=5, random_state=0)` with `RidgeCV(alphas=np.logspace(-3, 3, 13))` for both learners,
  under `basis_within` and under `cre`: 8 fits per panel, 1,600 in all. The dictionary of
  `basis_within` has 3, 55, 83 and 285 columns for the four sets.
- **Printed (the table, two blocks of four rows):** bias, empirical SD, mean SE, intervals that
  cover out of 200 (normal), the same with `t(9)`, and the failures. The count of
  `PanelNuisanceNotValidatedWarning` per row is kept in the draws (one per `cre` fit).
- **Exercise 8.1** prints `validate_dgp_recovery(nuisance="basis_within", realism="moderate",
  n_periods=120, n_products=10, true_tau=-0.8, n_sims=100, seed=42)`. Its numbers must equal
  those computed from this part's `basis_within` / `lag+firm+macro` draws for seeds 42 to 141;
  `docs/audits/2026-11-29_chapters_6_8/checks.py` checks it.
- **Dropped:** the comparison without fixed effects. In this design the product effects do not
  enter the treatment, so omitting them biases nothing, and the chapter's claim that it does is
  removed rather than recomputed.

## 4. Chapter 8 rolling: `scripts/mc_insurance_pricing.py`, part 2

- **Design:** `create_insurance_dgp(realism="full", n_periods=120, n_products=10,
  true_tau=-0.8, seed=seed)`, seeds 42 to 241; seed 42 is the chapter's listing. Its effect
  differs by product and is multiplied by 0.8 from month 60 (the regime break); its outcome
  holds three lagged effects and a seasonal term `3 sin(2 pi month / 4)`, which the treatment
  does not hold.
- **Series:** product zero's months with three previous months (3 to 119, 117 rows).
- **Controls:** the nine columns of `X`, the treatment of the three previous months, and eleven
  month-of-year indicators (`month % 12 == k`, `k = 1..11`).
- **Fit:** `RollingWindowDML(window_size=40, step_size=5, n_folds=3, model_y="ridge",
  model_t="ridge", random_state=0)`: 16 windows. The rolling estimator takes learners by name
  only, so this part uses the package's `"ridge"` (`Ridge(alpha=1.0)`), not `RidgeCV`.
- **Scoring, never fitting, uses the break:** a window is `pre` if its last month is before 60
  (4 windows), `post` if its first month is 60 or later (4 windows), `mixed` otherwise (8).
  Pre and post windows are compared with product zero's effect in that regime; mixed windows
  are estimates only.
- **Printed:** for the listing's draw, each window's months, regime, estimate, SE and interval;
  over the 200 draws, for pre and post windows, the mean error, its SD, the mean SE and the
  share of intervals that cover (its Monte Carlo SE taken over draws, since a draw's windows
  overlap); for mixed windows, the mean estimate and mean SE.
- **Exercise 8.2:** the break statistic `z = (first post - last pre) / sqrt(se_post^2 +
  se_pre^2)` (windows of months 18-57 and 63-102, which do not overlap) for the listing's draw,
  and the share of the 200 draws in which `|z| > 1.96`. A draw whose test lacks one of the two
  windows keeps its row with the reason and counts as not rejecting.

## 5. Listings

Every listing of Chapters 6 and 8 that the text prints with its output runs alone, as printed,
with its own imports, and its output block is what it prints
(`docs/audits/2026-11-29_chapters_6_8/`). Where a listing fits a draw of these runs (Chapter
8's panel listing is seed 42, `lag+firm+macro`, `basis_within`), `checks.py` also compares its
numbers with that row of the draws.

## 6. Deviations from Addendum 8's wording, decided before any run

- Addendum 8 says "month-of-quarter indicators". The design's seasonal cycle is four months,
  which month-of-quarter indicators (`month % 3`) do not span; month-of-year indicators do,
  because 4 divides 12, and they assume nothing of the design beyond the calendar.
- Addendum 8 names `insurance-rolling.csv`. The rolling part writes
  `insurance-rolling-draws.csv` (every window of every draw), `insurance-rolling-tests.csv`
  (the break statistic of every draw) and `insurance-rolling-summary.csv`.

## 7. Runs

- From a `git archive` export of the commit that holds this file, with `PYTHONPATH` set to the
  export (each script refuses a `dml_ts` from elsewhere), one BLAS thread per process (the
  scripts set it), under `systemd-run --user --scope -p MemoryMax=40G -p MemorySwapMax=0`, at
  most 14 worker processes, started with at least 60 GiB available.
- Each script runs twice into two folders; every output file must be byte-identical (`cmp`). If
  one differs, the run stops and is reported.
- **Pilot:** `--pilot` runs seeds 9000 to 9004 of every part into a scratch folder, to time the
  runs and check the mechanics. If a full run projects past one hour, it stops and is reported;
  it is not trimmed.
- **What the pilot showed (2026-11-29, before this file was frozen):** with five workers, 1.7 s
  for Chapter 6's five seeds and 2.4 s for Chapter 8's, wall time with start-up included; a
  full run is projected at a few minutes at most. No fit failed. In the rolling part, 75 of the
  80 pilot windows (16 in four draws, 11 in the fifth) warned that a nuisance R² was below
  -0.25. A separate fit of the same pilot windows gave 75 of 80 with the month indicators, 74
  without them and 75 with `X` alone (median R² between -0.78 and -0.60 for both nuisances),
  so the indicators are not the cause; the windows are short, and the first of each window's
  three folds trains on ten rows. The design is kept, and the chapter reports the warning.

## 8. Outputs

In `docs/audits/2026-11-19_time_series_dml/`, committed apart from the code:
`panel-draws.csv`, `panel-summary.csv`, `panel-provenance.json`,
`insurance-panel-draws.csv`, `insurance-panel-summary.csv`, `insurance-rolling-draws.csv`,
`insurance-rolling-tests.csv`, `insurance-rolling-summary.csv`, `insurance-provenance.json`.
Each provenance file holds its script's SHA-256, the source commit, the configuration below,
the versions and the SHA-256 of each output; `test/integration/test_published_results.py`
checks that the configuration equals the block below and that each script's SHA-256 equals its
provenance.

## Configuration

The `CONFIG` of each script, as JSON:

```json
{
  "chapter_6": {
    "table": "Chapter 6, tab:panel_monte_carlo",
    "seeds": {
      "first": 1000,
      "count": 100
    },
    "pilot_seeds": {
      "first": 9000,
      "count": 5
    },
    "design": {
      "n_units": 40,
      "n_periods": 15,
      "true_tau": 2.0,
      "draws": "rng = np.random.default_rng(seed); alpha_i = rng.normal(size=40); X = rng.normal(size=(600, 2)); T = 0.5 X[:, 0] + 0.8 alpha_i + rng.normal(size=600); Y = 2 T + X[:, 0] + alpha_i + rng.normal(size=600); rows unit-major"
    },
    "learner": "RidgeCV(alphas=np.logspace(-3, 3, 13)) for both nuisances",
    "methods": {
      "pooled": "double_ml(Y, T, X, n_folds=5, model=learner, random_state=0)",
      "individual": "PanelDML(nuisance='basis_within', fixed_effects='individual', inference='unit_cluster', n_folds=5, random_state=0)",
      "twoway": "PanelDML(nuisance='basis_within', fixed_effects='twoway', inference='unit_cluster', n_folds=5, random_state=0)"
    },
    "intervals": "covered: the package's 95% interval (normal); covered_t: t(n_units - 1) critical value, PanelDML fits only",
    "failures": "ValueError or LinAlgError: a row with the exception, counted as not covering"
  },
  "chapter_8": {
    "tables": "Chapter 8: tab:macro_monte_carlo, the rolling section, Exercises 8.1 and 8.2",
    "pilot_seeds": {
      "first": 9000,
      "count": 5
    },
    "panel": {
      "seeds": {
        "first": 42,
        "count": 200
      },
      "dgp": "create_insurance_dgp(realism='moderate', n_periods=120, n_products=10, true_tau=-0.8, seed=seed)",
      "target": -0.8,
      "rows": "kept, lag = dgp.treatment_history(1)",
      "control_sets": {
        "lag": "[lag]",
        "lag+firm": "[X[kept, :4], lag]",
        "lag+macro": "[X[kept, 4:], lag]",
        "lag+firm+macro": "[X[kept, :4], X[kept, 4:], lag]"
      },
      "nuisances": [
        "basis_within",
        "cre"
      ],
      "estimator": "PanelDML(nuisance=..., model_y=learner, model_t=learner, fixed_effects='individual', inference='unit_cluster', n_folds=5, random_state=0)",
      "learner": "RidgeCV(alphas=np.logspace(-3, 3, 13)) for both nuisances",
      "intervals": "covered: the package's 95% interval (normal); covered_t: t(n_units - 1)"
    },
    "rolling": {
      "seeds": {
        "first": 42,
        "count": 200
      },
      "listing_seed": 42,
      "dgp": "create_insurance_dgp(realism='full', n_periods=120, n_products=10, true_tau=-0.8, seed=seed)",
      "rows": "kept, history = dgp.treatment_history(3); product 0's rows of kept",
      "controls": "[X, history, month-of-year indicators (month % 12 == k, k = 1..11)]",
      "estimator": "RollingWindowDML(window_size=40, step_size=5, n_folds=3, model_y='ridge', model_t='ridge', random_state=0)",
      "regimes": "pre: last month < regime_shift_period; post: first month >= it; mixed: otherwise (estimates only)",
      "truth": "pre: tau_by_product[0]; post: tau_by_product[0] * (1 + regime_shift)",
      "interval": "estimate +/- norm.ppf(0.975) * se",
      "break_statistic": "(first post - last pre) / sqrt(se_post^2 + se_pre^2); rejects when |z| > norm.ppf(0.975)"
    },
    "failures": "ValueError, LinAlgError or a skipped window: a row with the message, counted as not covering"
  }
}
```

## 9. Amendments

None.
