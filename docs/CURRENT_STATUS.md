# Current Status

Last updated: 2026-12-03

This file is the canonical project-status source: one baseline and one roadmap. Historical
reports and roadmaps are in `docs/archive/`, older plans in `docs/plans/archive/`. The current audits are listed in
[`docs/audits/README.md`](audits/README.md); the first to read is the
[time-series DML audit of 2026-11-19](audits/2026-11-19_time_series_dml/README.md).

The repository is a book-grade companion to a Double Machine Learning manuscript. It is not
deployable production software and not a stable public package.

## Where the work stands

The November 2026 work was held in one uncommitted working copy and is being landed in reviewed pull requests ([plan](plans/active/2026-11-24_backlog_landing.md)). Part I, what does not depend on the panel estimator, is landed: its last pull requests, #82 and #89, merged on 2026-11-28. Part II, the panel estimator, ended with #100, merged on 2026-11-30: the redesigned `PanelDML`, its study under a frozen protocol, an independent challenge, and the owner's decision of 2026-11-29 on what is supported. #100 also opened Part III: Chapters 6 and 8 are recomputed with the new estimator. The paired stress study followed (#109), run under a protocol frozen before it and amended twice after its reviews. Beside them, the manuscript errata of #65 (#98, #106), FRED under pandas 3 (#99), the web scaffold (#101) and three pins of the input boundary (#102) are merged. What remains of Part III is held, recorded file by file in the plan.

### On `main`

| Subject | State |
|---|---|
| Core numerics (#69, #74) | The "no treatment variation" check is relative to the treatment's size; a column vector as outcome or treatment is refused by `fwl_estimate`, `robinson_estimator`, `double_ml`, `TemporalPLRDML`, `RollingWindowDML`, `PanelDML` and `DynamicGEstimationDML`; series-mode `DynamicGEstimationDML` refuses lags that are not identified |
| Validation inference (#68, #78) | The bias test of the seven validators tests mean error across independent simulations; the six baselines also give a coverage verdict; the 401(k) comparison uses the published fivefold benchmarks |
| Applications (#80, #89) | The insurance pipeline scores held-out rows in the treatment's units; the insurance generator returns its rows in one product-major order; the sensitivity module's docstrings call its curve a log-gamma bias curve (its printed summary is still headed "Rosenbaum Bounds"); the orange-juice loader checks a pinned digest; the registry and the result store write atomically; `CausalMonitor`'s alerts follow the standard errors they are given (#64) |
| Input contract (#79, #82, #102, #100) | Every estimator, `PanelDML` included since #100, reads inputs by value and pairs them by position, refuses by name what a conversion would misread, and refuses two pandas inputs with different indexes (`as_validated_arrays`, `dml_ts/dml/_utils.py`); a one-field structured array is refused, which `main` read before #82. The EconML cross-check `fit_econml_reference` still converts its arguments itself |
| Continuous integration (#73, #94) | Installs from `uv.lock`; a weekly job with unpinned dependencies reports drift and blocks nothing; the nightly crons run off the hour, and on 2026-11-29 both fired and passed (tier 3 and tier 4) |
| Audits and Chapters 2 and 5 (#83, #87) | The four November audit folders with their tests, the effect-forecast module, both editions of Chapters 2 and 5, and the public-data experiments of 2026-11-21 |
| Manuscript errata (#98, #106) | Five errata of Appendix A and Chapters 1, 3 and 10, and two found while checking them; a script compares Chapter 3's quoted numbers with their runs, and Appendix A's PythonCall listing is run from Python (`docs/audits/2026-11-28_errata_65/`) |
| FRED and the web scaffold (#99, #101) | The default monthly macro call returns its rows under pandas 3; the web companion uses scaffold 4.26.2 |

### With #100 (merged on 2026-11-30 as `d6d41c4`) and after it

| Subject | State |
|---|---|
| `PanelDML` redesigned | `nuisance`, `model_y` and `model_t` are required; folds hold out whole units; unit-clustered inference by default; identifiers compared as given (#77); for a fixed `random_state` the result does not depend on the order of the rows. Supported: `nuisance="basis_within"` with a cross-validated linear learner. `"cre"` and `"first_difference"` warn on every fit that they are not validated |
| Chapters 6 and 8 recomputed | Both editions, from runs under a protocol frozen before them; every complete listing runs as printed, and the output blocks, the three tables and 65 phrases that quote numbers are checked against the runs (`docs/audits/2026-11-29_chapters_6_8/`; the prose outside those phrases is not) |
| Paired stress study (#109) | Four scenarios of 500 replications, the methods of a scenario on the same draws, under a protocol frozen before the run (`docs/plans/active/2026-11-30_falsification_protocol.md`, two amendments after its reviews); the weekly tier 4 job replays the archived seed and compares with the archive. Its check passes; it does not check that the HAC or the panel intervals cover at 95%, and they do not (424, 452 and 451 of 500; `docs/audits/2026-11-19_time_series_dml/10-property-tests-and-falsification.md`) |
| Literature audit of 3 December 2026 | The two literature reviews of 2 December 2026 are in the repository as maps, corrected in place, each with errata; the audit checked their counts, files and identifiers and a sample of their statements, and records 46 quotations from cached sources that a script checks against a local cache (`docs/audits/2026-12-03_literature_audit/`). It ran no study and changes no estimator; one test of its oracle pull request averages over 2,000 random treatment paths. What it implies for the fold schemes, the HAC interval, the estimand of the slope and the panel variance is set against the code by issue (#53, #54, #55, #110) |

### Open, and what follows from it

- **What the PanelDML study supports, and no more.** The study measured `basis_within` with a
  cross-validated linear learner on one control, six periods and 80 or 160 units: its 95%
  interval covered in 93 to 96% of 1,000 panels in each gating cell whose model holds (all but
  the cell with a unit-specific slope, below). The study is not valid by its own rule
  (one of thirty checks missed by one panel in a thousand), so these are measurements, not a
  pass. Outside it the estimator does worse, and the chapters print what it does:
  - with a slope of the controls that differs from unit to unit, which no treatment of this
    model removes, the interval covered in fewer than 1% of the panels;
  - Chapter 8's design (ten controls, 285 dictionary columns, ten products): `basis_within` is
    biased by +0.150 and covers in 69 of 200 panels, the unvalidated `cre` in 187, and the
    listing's estimate moves from -0.453 to -0.953 when only the fold seed changes;
  - Chapter 8's break test between two rolling windows rejects in about one draw in five with
    the break and without it (21.5% and 22.0% of 200 draws): its size is about 22%, not 5%,
    because the windows' standard errors are too small;
  - with few clusters the normal intervals can be too narrow, and the package offers no `t`
    critical values (Chapter 6's 40 units: 89 and 88 of 100; the study's 20 units: 89.2 to
    89.5%);
  - with unit and period effects the unit-clustered standard error can be too small for
    another reason: the scores of units in different folds are correlated. In the stress
    study's panel (24 units, 16 weeks) it averages 0.867 of the sampling SD and the intervals
    cover in 452 and 451 of 500, of which `t` critical values would recover 8 and 13 (#110);
  - nothing says so when a fit runs: `cre` and `first_difference` warn on every fit, and
    `basis_within` never does (#107).
- **Held for Part III**, recorded file by file in the plan: the audit files that call the
  redesigned estimator or report its numbers, the end-to-end review of 2026-11-22 and the
  second audit it reviews, five test files that need a held file, and one test of the
  minimum-wage case that expects a zero date-HAC standard error to be returned rather than
  refused. #100 lands the held publication test and recomputed versions of the held Chapter 6
  and 8 draws. Several landed audit reports link `09-panel-retail-insurance.md` of the 2026-11-19
  folder, a held report of the November working copy; `docs/audits/2026-11-29_chapters_6_8/`
  supersedes it for Chapters 6 and 8.
- **Held for their licence:** the rows of the Survey of Professional Forecasters and two
  receipts that embed them ([`DATA_SOURCES.md`](audits/DATA_SOURCES.md)).

### Known limits of what is on `main`

- `PanelDML` outside the study's design, above (with #100).
- **The archived cricket forecast replays only on some machines:** `GroupKFold` orders groups
  of equal size with an unstable sort. The issued forecast stands; the two tests that replay
  it are held (#86).
- The default interval of `TemporalPLRDML` is far too short when few scored rows carry the
  treatment's variation (#81), and under persistent scores (#54).
- The default learners are biased under persistent covariates (#51); with the lasso learner the
  estimate depends on the treatment's units. The validation gates cannot detect these failures
  (#56).
- Series-mode g-estimation returns direct effects, not blips, under feedback from treatment to
  state (#50).
- `FREDLoader`: in a daily frame, a series with no weekend rows repeats Friday's year-over-year
  change on some Mondays (the case of #62 that #99 did not repair); a lower-frequency value
  stands at FRED's date, so a week-ending series stands up to six days late and a quarter
  months before its publication (#104). The 401(k) default control list includes
  post-treatment wealth (#63).
- `fwl_residualize` reports an R² of NaN for data scaled to 1e-170 or 1e155, where the right
  value is about 0.51: the sums of squares underflow or overflow (#90). `double_ml` and
  `robinson_estimator` refuse at those scales. `fwl_vs_ols_comparison` reports a match for a
  wrong OLS slope at extreme treatment scales (#95).
- Open findings on the manuscript: #49, #57, #59, #65, #85, #97, #103, #105.

## Baseline

Gate on `b35a146` (`main` at `5c34138` plus the oracle tests of 3 December 2026; the commits
after it change this file, one docstring and one changelog sentence), in the locked environment (`uv sync --locked --all-extras`,
Python 3.13), under a 40 GiB memory scope. The last four rows (book, web, Chapters 6 and 8,
the paired stress study) were not re-run on this tree, which differs from the tree they were
run on (the paired stress study's pull request) in three test files and the changelog:

| Gate | Result |
| --- | --- |
| `ruff check`, `ruff format --check` | pass (154 files) |
| `mypy dml_ts/` | no issues in 46 source files |
| Test collection | 2,930 collected |
| Tier 1 | 740 passed, 2 skipped |
| Tier 1 + Tier 2, coverage | 2,714 passed, 6 skipped; coverage 87.11% (gate 70%) |
| Examples | 8 of 8 run |
| Doctests | 67 passed, 12 skipped |
| Sphinx `-W` | build succeeded |
| Book (`make`) | 201 pages, no fatal TeX errors; overfull and underfull boxes are reported, not blocking |
| Web (`npm run validate`) | 10 chapters, no errors |
| Drift guard | every ported chapter's recorded hash matches its `.tex` (the guard compares hashes, not content) |
| Chapters 6 and 8 (`docs/audits/2026-11-29_chapters_6_8/checks.py`) | 122 checks agree |
| Paired stress study (the weekly step's command) | recomputes the archived draws and summary byte for byte; its checks and the comparison with the archive pass |

Not run on this tree: tier 3 and tier 4 (nightly only; both passed on #100's head `2cae448` on
2026-11-30 in dispatched runs, 2,764 and 2,759 tests, before the stress study's tests joined
tier 1 and tier 2); the test
cases that replay external archives (`DML_TS_EXTERNAL_REPLAY=1`); `npm run build`.

## Roadmap

| Stage | Content | Gate |
|---|---|---|
| **Part II** | Done in #100: `PanelDML` rebuilt with the nuisance treatment a required argument, the study under its frozen protocol, the challenge; the owner's decision of 2026-11-29 on what is supported | merged on 2026-11-30 (`d6d41c4`) |
| Alongside Part II | Done: #65's errata (#98, #106), the web scaffold (#101), FRED under pandas 3 (#99). Next: #85, #57, #59 (the Chapter 7 parts), #49, #97, #103, #105; the comments of `main.tex` | one pull request each |
| **Part III** | Begun in #100 (Chapters 6 and 8 recomputed) and continued with the paired stress study (#109), run under a protocol frozen before it and amended twice after its reviews. Next: the held audits and tests; the end-to-end review | as planned |
| Close | A final conservation check against the snapshot; the mirror backups and the retired working copy removed; whether to release 1.2.0 | the owner |
| Methodology | #51, #50; then #81 and #54, #56, #52, #53, #55; then #61, #63, #44, #41, #42, #58, #66, #21, #70, #71, #86 | P1 first, then by what printed numbers depend on |
| Deferred | EconML heterogeneity examples as tested features; blocking stationarity, cointegration and overlap diagnostics, opt-in and built on temporalcv; heterogeneous `theta_t(X)`; book content expansion from a new baseline | after the methodology stage |

## History

From May to June 2026 the repository went through a truth-first remediation (2026-05-02:
overclaims removed, toolchains gated in CI), the web companion (`web/`, all ten chapters ported
by 2026-06-01, drift-guarded), the `dml_ts` namespace (2026-06-01), `DynamicGEstimationDML`
(2026-06-04) and the move onto temporalcv 2.2.0 (golden-neutral, 1.1.3 and 1.1.4). Its decisions are in the [2026-05-30 audit](audits/2026-05-30_repo_quality_methodology_audit.md), the CHANGELOG and `docs/archive/`; its last baseline (2026-06-14: 851 tests collected, a 209-page book) is in the version of this file before 2026-11-27 (`git show c84ce72:docs/CURRENT_STATUS.md`). The web companion's working notes are in `web/CLAUDE.md` and
`web/UPSTREAM_ISSUES.md`.

## Canonical References

- Current audits: the November 2026 folders listed in `docs/audits/README.md`
- Data sources, licences and held files: `docs/audits/DATA_SOURCES.md`
- Superseded audits: `docs/audits/2026-05-30_repo_quality_methodology_audit.md`,
  `docs/audits/2026-05-02_repo_quality_methodology_audit.md`
- Historical status and reports: `docs/archive/`; older plans: `docs/plans/archive/`
- Active plans: `docs/plans/active/`
- Web companion: `web/CLAUDE.md`, `web/UPSTREAM_ISSUES.md`

## Working Rules

- Runtime behavior, tests, examples, build logs and primary literature outrank old roadmaps or
  status files.
- Public snippets in README, Sphinx, examples and chapters either execute under documented
  dependencies or are labeled as conceptual.
- The current temporal estimator is scalar temporal PLR DML, not recursive dynamic
  g-estimation.
- "Production" language means book-companion production concepts unless code is explicitly
  tested as deployable software.
- LaTeX `chapters/*.tex` is canonical book content; the `web/` MDX is a parallel port,
  drift-guarded against it.
