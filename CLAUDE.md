# CLAUDE.md

Repository guidance for coding agents working in this repo.

## Project Frame

This is a book-grade companion repository for a Double Machine Learning manuscript,
not production deployment software and not a stable public package. The public contract
is being rebuilt around verified runtime behavior.

Use [docs/CURRENT_STATUS.md](docs/CURRENT_STATUS.md) as the only current status source.
Older reports and roadmaps live under
[docs/archive/superseded_2026-05-02](docs/archive/superseded_2026-05-02/ARCHIVE_INDEX.md).

A `web/` Astro companion (consumer of `book-scaffold-astro`, deployed at
`dml.brandon-behring.dev`) renders the book online; LaTeX `chapters/*.tex` stays
canonical and the MDX is a parallel port. See [web/CLAUDE.md](web/CLAUDE.md). The Sphinx docs
are published too, at `brandon-behring.github.io/double_ml_time_series` (branch `gh-pages`).

A merge to `main` publishes if it touches a path that one of these workflows lists:
`deploy-web.yml` (`web/**`, `bibliography.bib` and the workflow file itself) or `docs.yml`
(`docs/sphinx/**`, `dml_ts/**`, `examples/**`, `pyproject.toml`, `uv.lock`, `requirements-docs.txt`).

Current core:

- FWL, Robinson, and cross-sectional/i.i.d.-style `double_ml`
- `double_ml_interactive`: average effect of a 0/1 treatment (ATE or ATT) from the cross-fitted
  AIPW score
- `TemporalPLRDML`: scalar temporal PLR DML with lagged treatment controls,
  temporal cross-fitting, and HAC inference
- `RollingWindowDML` and `PanelDML` as companion estimators
- `DynamicGEstimationDML`: recursive dynamic g-estimation (Lewis-Syrgkanis) recovering
  period-specific blips `theta_1..theta_m` for a linear SNMM, panel + single-series, with
  a joint sandwich variance and a gated EconML `DynamicDML` cross-check
- Time-series CV, HAC/Newey-West, synthetic macro controls, and validation helpers
- `dml_ts.validation.method_comparison`: DML and the classical methods on the same rows, for
  independent rows, series, impulse responses, panels and treatments in several periods

Do not describe this repo as production-grade. Do not describe `TemporalPLRDML` as
recursive dynamic g-estimation or as estimating period-specific `theta_t` — it is a
scalar estimator. The recursive dynamic g-estimator is the separate
`DynamicGEstimationDML` (constant-blip linear SNMM; heterogeneous `theta_t(X)` remains
future work). Do not claim CausalForestDML/BLP/policy-tree implementation, automatic
stationarity enforcement, or deployment readiness unless the code path being discussed
proves it.

## Required Commands

Use the repo venv explicitly:

```bash
venv/bin/python -m pytest --collect-only -q
venv/bin/python -m pytest -m tier1 --no-cov -q
venv/bin/python -m pytest -m "tier1 or tier2" --no-cov -q
venv/bin/python -m ruff check dml_ts/ test/ examples/
venv/bin/python -m ruff format --check dml_ts/ test/ examples/
venv/bin/python -m mypy dml_ts/ --ignore-missing-imports --no-strict-optional --explicit-package-bases
```

Examples:

```bash
for f in examples/*.py; do venv/bin/python "$f"; done
```

Docs:

```bash
venv/bin/python -m pip install -e ".[dev,docs]"
venv/bin/python -m sphinx -b html -W --keep-going docs/sphinx docs/sphinx/_build/html
```

Book:

```bash
lualatex -shell-escape main.tex
biber main
lualatex -shell-escape main.tex
lualatex -shell-escape main.tex
```

LuaLaTeX plus biber is the intended book toolchain. Fatal TeX errors are blocking.
Overfull/underfull boxes are currently reported but not yet blocking.

## Current Baseline

The current gate numbers (tests collected and passed by tier, coverage, book pages, docs and
web checks) are kept in one place only: [docs/CURRENT_STATUS.md](docs/CURRENT_STATUS.md),
section "Baseline", with the commit they were measured on. Re-measure with the commands under
"Required Commands" before quoting a number.

- Sphinx requires the docs dependencies
- Generated artifacts remain tracked until a separate cleanup decides whether to untrack
  or freeze them

## Source Layout

```text
dml_ts/dml/
  fwl.py                 FWL residualization baseline
  robinson.py            Robinson partially linear estimator
  double_ml.py           Cross-fitted i.i.d.-style PLR DML
  interactive.py         Cross-fitted AIPW for a 0/1 treatment
  cv_factory.py          Time-series CV helpers
  inference.py           HAC causal-layer helper (primitives via temporalcv)
  temporal_plr_dml.py    TemporalPLRDML, RollingWindowDML, PanelDML
  dynamic_g_estimation.py  DynamicGEstimationDML

dml_ts/data/                FRED loader, OJ loader, synthetic macro controls
dml_ts/validation/          DGPs and validation helpers (stationarity diagnostics
                            retired to temporalcv)
dml_ts/production/          Research/demo utilities only
examples/                Runnable public examples
docs/sphinx/             Sphinx docs
docs/audits/             Current audit evidence
docs/archive/            Superseded reports and plans
chapters/                LaTeX manuscript
```

## Methodology Rules

- Runtime behavior, tests, live APIs, logs, and primary literature outrank docs.
- `double_ml` stays cross-sectional/i.i.d.-style in this remediation pass.
- `TemporalPLRDML` uses temporal CV and excludes rows without valid out-of-fold
  temporal predictions.
- Stationarity, cointegration, overlap, and weak treatment residual variation are
  documented risks. This milestone may warn but should not block estimation on those
  diagnostics.
- Imports use the `dml_ts` package namespace (migrated from the former staged `src.*`
  namespace, 2026-06-01). Use `from dml_ts.<subpkg> import …`, or `from dml_ts import …`
  for the four hoisted headline estimators (`double_ml`, `TemporalPLRDML`,
  `RollingWindowDML`, `PanelDML`). Do not reintroduce `src.*` imports.

## Editing Rules

- Keep changes tightly scoped to truth cleanup, API/doc contract repair, examples,
  and gates.
- Do not restore archived status docs as current sources.
- Do not add compatibility aliases for the old `DynamicDML` names.
- Avoid new methodology claims unless they are backed by executable examples or tests.
