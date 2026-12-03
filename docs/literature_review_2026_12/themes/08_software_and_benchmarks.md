# Theme 8: Software, Tuning and Sensitivity Analysis

Evidence convention (see [Theme 2](02_single_series_dependent_dml.md)): **[R]** read in a cached source; **[B]** background, not re-verified here.

## 1. Software landscape

| Tool | Language | Source | Scope **[R]** unless marked |
|---|---|---|---|
| **DoubleML** (Python) | Python | `bach2022doublemlpy` | "open-source Python library implementing the double machine learning framework of Chernozhukov et al. (2018) for a variety of causal models"; object-oriented, flexible model specification |
| **DoubleML** (R) | R | `bach2024doublemlr` (*JSS* 108(3), [10.18637/jss.v108.i03](https://doi.org/10.18637/jss.v108.i03)) | Same framework in R; abstract not extracted, so feature list is **[B]** |
| **ddml** | Stata | `ahrens2024ddml` (*Stata Journal*, [10.1177/1536867X241233641](https://doi.org/10.1177/1536867X241233641)) | "Estimators of causal parameters for five different econometric models"; recommended with stacking |
| **xtdml** | R | `polselli2025xtdml` | Title: DML for *static* panel models with fixed effects (pairs with `clarke2025dmlpanel`). Content not read |
| **DoWhy** | Python | `dowhy2020` | "built with causal assumptions as its first-class citizens"; emphasises specifying and testing assumptions, not only estimating |
| **CausalML** | Python | `chen2020causalml` | "a Python implementation of algorithms related to causal inference and machine learning" |
| **EconML** (`DynamicDML`) | Python | no cached paper (software) | Used by this repo as a *gated cross-check* for `DynamicGEstimationDML` ([CLAUDE.md](../../../CLAUDE.md)); behaviour not verified in this review |
| **dml_ts + temporalcv** | Python | this repo | `TemporalPLRDML`, `RollingWindowDML`, `PanelDML`, `DynamicGEstimationDML`; HAC, splitters and stationarity helpers from `temporalcv` 2.2.0 |

**Gap noted.** None of the cached packages' papers describes temporal cross-fitting with buffers, reverse cross-fitting or HAC inference on the DML score. DoubleML's panel support is **[B]** and was not checked; `xtdml` is static-panel only. `dml_ts` implements forward temporal cross-fitting with HAC inference; whether the other packages now offer such features was not checked in this review.

## 2. Tuning learners for causal estimation
- **Bach, Schacht, Chernozhukov, Klaassen & Spindler (`bach2024hyperparam`) [R]**: an extensive simulation on the 2019 ACIC Data Challenge studying "data splitting schemes for tuning ML learners within Double Machine Learning" and how ML methods and hyperparameters, "including recent AutoML frameworks", affect performance. The cached abstract does not state the conclusions; the paper's *question* (does predictive accuracy of nuisances track causal accuracy?) is what matters.
- **Ciganovic et al. (`ciganovic2026dmltimeseries`) [R]**: in high dimensions "predictive tuning metrics do not minimize bias in the causal score" (Theme 2). Whether Bach et al. agree is not established here: their conclusions were not read (see the entry above). Ballinari & Wehrli (`ballinari2025dmlirf`) recommend the opposite of Ciganovic et al.: "estimate and tune multiple different estimators and select the best in terms of the relevant loss function for the problem at hand (e.g. predictive mean squared error)". How to select learners for the causal score is contested.
- **Ahrens et al. (`ahrens2025modelaveraging`) [R]**: stacking, *short-stacking* (reuses the cross-fitting step to cut computation) and *pooled stacking* (common weights across folds); more robust "to partially unknown functional forms than common alternative approaches based on single pre-selected learners".
- Whether short-stacking is valid under temporal dependence is **not addressed** in the cached papers.

## 3. Sensitivity to unmeasured confounding

| Method | Source | Statement |
|---|---|---|
| OVB for ML-estimated causal parameters | `chernozhukov2022sensitivity` **[R]** | Plausibility judgments on the maximum explanatory power of omitted variables suffice to bound the bias; covers ATE, average causal derivatives, covariate-shift policy effects |
| Odds-ratio bounded confounding | `dorn2024sensitivity` **[R]** | Sharp partial-identification ATE bounds if omitted confounders cannot change the odds of treatment by more than a fixed factor; "doubly valid/doubly sharp" estimators |
| DiD sensitivity | `bach2025didsens` **[R]** | Sensitivity of conditional parallel trends via Riesz representation |
| Classic OVB / E-value | `cinelli2020omitted`, `vanderweele2017evalue` | **Not in this review's cache** |
| Rosenbaum bounds | Rosenbaum (2002/2010) | The 2nd edition (2020) of *Design of Observational Studies* is cached; the 2002 book is not in this review's cache. Not read. |

The repo has a `dml_ts/sensitivity/` package containing `rosenbaum.py`, with tests in `test/sensitivity/test_rosenbaum.py`. No cached paper evaluates sensitivity analysis *with serial dependence*; that is open.

## 4. Connection to this repository
- Candidate additions the literature motivates (none is claimed as implemented): (i) a causal-score-aware tuning diagnostic per Ciganovic; (ii) short-stacking as an optional learner combiner, tested for temporal validity first; (iii) Chernozhukov et al. OVB bounds beside the existing Rosenbaum module.
- The CLAUDE.md rule applies: "Avoid new methodology claims unless they are backed by executable examples or tests."
