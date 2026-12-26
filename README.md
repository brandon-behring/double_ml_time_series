# Double Machine Learning For Time Series

Book-grade companion code for a Double Machine Learning manuscript. This repository is
not a deployable production package and does not currently expose a stable public API.

| Data | Question | Estimator |
|---|---|---|
| independent rows | one effect, partially linear model | `double_ml` |
| independent rows, 0/1 treatment | average effect, or its average over the treated | `double_ml_interactive` |
| one ordered series | one effect, given the history | `TemporalPLRDML` |
| one ordered series | the same in moving windows | `RollingWindowDML` |
| panel | one effect, with unit (and period) effects | `PanelDML` |
| treatments in several periods | the effect of each treatment on the final outcome | `DynamicGEstimationDML` |

Beside them stand teaching versions of FWL and of Robinson's estimator, time-series
cross-validation and HAC (Newey-West) standard errors through `temporalcv`, data generators with
known effects, and a [comparison with the classical methods](#dml-beside-other-methods).

`TemporalPLRDML` returns one number. It is not recursive dynamic g-estimation; that is
`DynamicGEstimationDML` (Lewis and Syrgkanis, linear structural nested mean model with a constant
effect per period). Causal forests, estimators of effect functions, policy trees and checks that
enforce stationarity are not implemented, and nothing here is meant for deployment.

## Current Status

Use [docs/CURRENT_STATUS.md](docs/CURRENT_STATUS.md) as the only current project-status
source. Older reports and roadmaps are archived under
[docs/archive/superseded_2026-05-02](docs/archive/superseded_2026-05-02/ARCHIVE_INDEX.md).

The current gate numbers (tests by tier, coverage, book pages, docs and web checks) are kept in
one place: [docs/CURRENT_STATUS.md](docs/CURRENT_STATUS.md), section "Baseline", with the
commit they were measured on.

The book is online at <https://dml.brandon-behring.dev>, and the documentation of the package at
<https://brandon-behring.github.io/double_ml_time_series/>. Building the documentation yourself needs
the optional docs dependencies.

## Installation

```bash
cd double_ml_time_series
venv/bin/python -m pip install -e ".[dev]"
```

For docs work:

```bash
venv/bin/python -m pip install -e ".[dev,docs]"
```

Quick import check:

```bash
venv/bin/python -c "from dml_ts.dml import double_ml, TemporalPLRDML, RollingWindowDML; print('OK')"
```

## Quick Starts

### Cross-Sectional PLR DML

`double_ml` is for independent rows: its folds are drawn at random.

```python
import numpy as np

from dml_ts import double_ml

rng = np.random.default_rng(42)
n = 500
X = rng.normal(size=(n, 5))
T = X[:, 0] + rng.normal(size=n)
Y = 2.0 * T + X[:, 1] ** 2 + rng.normal(size=n)

result = double_ml(Y, T, X, n_folds=5, model="ridge", random_state=42)

print(f"theta: {result.theta:.3f}")
print(f"95% CI: [{result.ci_lower:.3f}, {result.ci_upper:.3f}]")
```

### Temporal PLR DML

`TemporalPLRDML` is for one ordered series. It adds lagged treatments to the controls, and uses
standard errors that allow for autocorrelation. It trains on the past only, or with
`cv_strategy="two_sided"` on both sides of the scored periods. Earlier outcomes belong into `X` if the
treatment reacts to them.

```python
import numpy as np

from dml_ts import TemporalPLRDML

rng = np.random.default_rng(42)
n = 240
time_index = np.arange(n)
X = np.column_stack([rng.normal(size=n), np.sin(time_index / 12)])
T = 0.4 * X[:, 0] + rng.normal(size=n)
Y = 1.5 * T + X[:, 1] + rng.normal(size=n)

model = TemporalPLRDML(
    n_lags=2,
    model_y="ridge",
    model_t="ridge",
    n_splits=4,
    gap=2,
    hac_bandwidth=6,
    random_state=42,
)
result = model.fit(Y, T, X, time_index=time_index)

print(f"theta: {result.theta:.3f}")
print(f"HAC SE: {result.se:.3f}")
print(f"temporal CV rows dropped: {result.dropped_initial_rows}")
```

### Time-Series Cross-Validation

```python
import numpy as np

from temporalcv import TimeSeriesCrossValidator

X = np.arange(100).reshape(-1, 1)
cv = TimeSeriesCrossValidator(n_splits=5, gap=3, purge_length=2)

for train_idx, test_idx in cv.split(X):
    assert train_idx[-1] + 3 + 2 <= test_idx[0]
```

### Synthetic Macro Controls

```python
from dml_ts.data import create_synthetic_fred_data

macro = create_synthetic_fred_data(
    start_date="2018-01-01",
    end_date="2020-12-31",
    frequency="M",
    seed=42,
)

X_macro = macro.data.values
print(macro.data.columns.tolist())
```

Live FRED access uses `FREDLoader.get_macro_controls(...)` and requires a configured FRED
API key.

## DML Beside Other Methods

`dml_ts.validation.method_comparison` fits DML and the classical methods to the same data and returns
one table. In this design treatment and outcome jump where two controls are both above zero. The true
effect is 1:

```python
import numpy as np

from dml_ts.validation.comparison_designs import CROSS_SECTION
from dml_ts.validation.method_comparison import compare_cross_section, default_learners

d = CROSS_SECTION["interaction"](1000, np.random.default_rng(0))
boosting = {"boosting": default_learners()["boosting"]}
print(compare_cross_section(d.Y, d.T, d.X, truth=d.truth, learners=boosting))
```

```text
                      method estimate    se   95% interval  error covers
                 No controls    1.806 0.098 [1.614, 1.998] +0.806     no
           OLS, linear terms    1.428 0.087 [1.257, 1.599] +0.428     no
           OLS, spline terms    1.266 0.085 [1.100, 1.432] +0.266     no
   OLS, squares and products    1.301 0.084 [1.136, 1.466] +0.301     no
     Lasso, single selection    1.422 0.086 [1.253, 1.591] +0.422     no
     Lasso, double selection    1.422 0.086 [1.253, 1.591] +0.422     no
      Matching, 4 neighbours    1.276 0.097 [1.085, 1.467] +0.276     no
Inverse propensity weighting    1.374 0.083 [1.212, 1.537] +0.374     no
      AIPW, linear and logit    1.418 0.088 [1.246, 1.590] +0.418     no
           Boosting, plug-in    0.948                      -0.052
  Boosting, no cross-fitting    0.882 0.065 [0.756, 1.009] -0.118    yes
           DML-PLR, boosting    0.967 0.068 [0.834, 1.100] -0.033    yes
          DML-AIPW, boosting    1.004 0.072 [0.862, 1.145] +0.004    yes
```

There are functions for series, impulse responses, panels and treatments in several periods too,
and a script for each: `examples/example_compare_*.py`. The guide is
[docs/sphinx/user_guide/comparing_methods.rst](docs/sphinx/user_guide/comparing_methods.rst).

One dataset shows one draw. A study whose protocol was written before it ran repeats the comparison
on 400 datasets of each design. The effect is 1 on average, and the errors are root mean squared:

- **DML wins where its learner finds how the controls act, and a regression has no term for it.** In the
  design above the best regression has an error of 0.44, and DML with boosted trees 0.08. As they are
  set here the same trees miss other shapes: if treatment and outcome jump where two controls have the
  same sign, their error is 0.50 even with 4,000 rows. If they may go on for longer it is 0.06, and with
  the products of the controls as further columns 0.04 (`examples/example_compare_interactions.py`).
- **A regression is as good, or better, where its terms are right.** In the linear design linear terms
  have 0.07, and DML between 0.07 and 0.13. In a smooth design spline terms have 0.07, and DML at best
  0.10.
- **No learner is safe alone.** Trees fail on persistent time series, with errors of 0.20 to 0.69, and
  the lasso fails with interactions. A stack of the learners stays close to the best of them in most
  designs.
- **Nothing repairs a hidden confounder** except other information, such as an instrument
  (`examples/example_compare_instrument.py`).

The tables are in the guide and in Chapters 3 and 5 of the book; protocol, scripts and results are in
[docs/audits/2026-12-23_method_comparison](docs/audits/2026-12-23_method_comparison/README.md).

## Repository Map

```text
dml_ts/dml/
  fwl.py                 Linear residualization baseline
  robinson.py            Robinson partially linear estimator
  double_ml.py           Cross-fitted partially linear DML, independent rows
  interactive.py         Cross-fitted AIPW: average effect of a 0/1 treatment
  cv_factory.py          Time-series CV helpers
  inference.py           HAC causal-layer helper (primitives via temporalcv)
  temporal_plr_dml.py    TemporalPLRDML, RollingWindowDML, PanelDML
  dynamic_g_estimation.py  DynamicGEstimationDML

dml_ts/data/                FRED loader, OJ loader, synthetic macro data
dml_ts/validation/          DGPs, diagnostics, classical estimators, method comparison
dml_ts/production/          Research/demo pipeline utilities, not deployment guarantees
examples/                Runnable companion examples
chapters/                LaTeX manuscript chapters
figures/                 Figures of the book, drawn by the benchmark's figures.py
docs/sphinx/             Sphinx API/user docs
docs/audits/             Audit reports and evidence
docs/archive/            Superseded reports and roadmaps
```

## Verification Commands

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

Sphinx docs:

```bash
venv/bin/python -m sphinx -b html -W --keep-going docs/sphinx docs/sphinx/_build/html
```

Book:

```bash
lualatex -shell-escape main.tex
biber main
lualatex -shell-escape main.tex
lualatex -shell-escape main.tex
```

Fatal TeX errors are blocking. Overfull and underfull boxes are reported in this
milestone but are not yet blocking.

## Methodology Guardrails

- `double_ml` should be documented as cross-sectional/i.i.d.-style PLR DML.
- `TemporalPLRDML` should be documented as scalar temporal PLR DML, not recursive
  dynamic g-estimation.
- Temporal CV predictions are only used where true out-of-fold predictions exist; early
  uncovered rows are excluded and reported.
- Stationarity, cointegration, overlap, and weak treatment residual variation remain
  user responsibilities in this milestone. The code provides diagnostics and warnings,
  not blocking automatic enforcement.

## License

Personal research project. Not for distribution without an explicit release pass.
