# Theme 2: DML for a Single Series and for Dependent Data

**What this theme answers.** Cross-fitting in i.i.d. DML works because training and evaluation folds are independent. With serial, spatial, network or multiway dependence they are not. The 2024–2026 literature offers five different repairs. This theme compares them and says which one `dml_ts` implements.

> **Evidence convention used in every file of this review.**
> **[R]** = read in the cached source (LaTeX or PDF under `../raw_papers/`); the `\label{}` keys are the ones in that `.tex` file, not printed theorem numbers.
> **[B]** = background or standard result that was *not* re-derived from a cached source here; verify before quoting.
> Full-text status for every paper is in [03_local_cache_inventory.md](../03_local_cache_inventory.md); papers not in this review's cache are in [02_missing_papers_doi_list.md](../02_missing_papers_doi_list.md).

## 1. The five repairs

| Repair | Papers (bibkey) | What is excluded or assumed | Cost |
|---|---|---|---|
| **A. Buffered / gap folds** (delete a buffer between train and test) | `semenova2023orthoml`, `ballinari2025dmlirf`, `yu2026dynamicivts` | Observations near the evaluation block are omitted from nuisance training. Yu requires buffer `b_T → ∞` with `b_T / n_h → 0` **[R]** `ass:cross-fitting` | Smaller training sets; buffer must be tuned to dependence |
| **B. Reverse cross-fitting (RCF)** | `ciganovic2026dmltimeseries` | Adjacent, non-overlapping blocks **[R]** `ass:blocks`. The auxiliary sample is the *larger side* of the series outside the block ("RCF drops the smaller side of the auxiliary sample"): folds in the first half are trained on later observations only, folds in the second half on earlier observations only, and the central fold of an odd `K` on both sides **[R]** `sec:mechanics`; **no buffers** | Needs conditions that make non-independence harmless (`ass:rate`); leans on time-reversibility |
| **C. Adjacent windows, no buffer** | `tan2026causallag` | Buffer `k_T = 0`; argues nuisance functions drift, so a buffer makes each fit staler **[R]** `rem:buffer`; relies on a martingale-difference innovation **[R]** `asm:main` (M) | Target is a *window-averaged* parameter |
| **D. No sample splitting** | `brown2024dependentdnn`, `cao2025neighborhood`, `chen2026crossfittingfree` | Replace independence by a stability or entropy condition on the learner | Conditions are learner-specific and harder to check |
| **E. Optimise the fold design** | `gradina2026folddesign` | Any *valid* split is allowed; choose the one that minimises plug-in variance | Applies to networks and panels of units; folds of time points in one series are not treated |

## 2. What each paper actually establishes

### Reverse Cross-Fitting — `ciganovic2026dmltimeseries`
- Abstract **[R]**: regularised nuisance estimation plus Reverse Cross-Fitting, "a deterministic scheme [that] exploits time reversibility to use time-reversed auxiliary blocks and, unlike neighbor-deletion designs, avoids buffer blocks, thereby improving sample usage". Published in *The Econometrics Journal* ([10.1093/ectj/utag019](https://doi.org/10.1093/ectj/utag019)); full LaTeX cached.
- Conditions **[R]**: finite long-run variance (`ass:LRV`); an invariance principle for the oracle score (`ass:FCLT`); Gateaux-differentiable, Neyman-orthogonal score with a quadratic remainder (`ass:smooth`); fold-wise nuisance error `o_p(T^{-1/4})` together with a *conditional-stability* condition (`ass:rate`); fixed fold count `K` (`rem:Kfixed`).
- Key remark **[R]** `remark:non-independence`: RCF "does not require the auxiliary and main blocks to be independent"; `ass:rate` is what makes that permissible.
- Tuning result **[R]**: in high dimensions "predictive tuning metrics do not minimize bias in the causal score", so the authors propose a calibration rule aimed at a "Goldilocks zone". This matters for any repo that tunes nuisance learners by out-of-sample MSE.
- Also extends to residualised local projections (application: dynamic effects of higher Tier 1 regulatory capital).

### Discrete-treatment IRFs — `ballinari2025dmlirf`
- Estimator for the impulse response function with multiple discrete treatments assigned over time, allowing fully nonparametric nuisance relations **[R]**.
- Identification **[R]** `thm:identification`: under time-invariance of the IRF (`ass:time_invariance`) and conditional independence plus SUTVA (`ass:identification`), the horizon-`h` ATE equals `E[Y_{t+h}(1) − Y_{t+h}(0)]`.
- Oracle CLT **[R]** `thm:oracle` requires weak stationarity and a positive long-run variance (`ass:oracle`). Folds are cut along the temporal dimension; "the primary distinction lies in the selection of observations omitted between the estimation and inference samples".
- Practical points **[R]**: recommends propensity-score trimming (Crump et al.) when overlap is weak; drops monthly fixed-effect dummies and event dummies in the application *because IRF estimates come from out-of-sample predictions*.

### No splitting under dependence — `cao2025neighborhood`, `chen2026crossfittingfree`, `brown2024dependentdnn`
- **Cao & Leung [R]**: neighbour-deletion cross-fitting "can result in exceedingly small training fold sizes, particularly with network data". They extend Chen–Syrgkanis–Austern-style stability to *neighbourhood stability* so DML is valid *without* cross-fitting on a general metric space. Their `\beta_n(r)` mixing coefficient is close to, but not the same as, the usual `β_{1,∞}(r)`.
- **Chen et al. [R]**: two-step debiased GMM under general multiway clustering without cross-fitting, via orthogonal moments plus a localisation-based empirical-process argument. Cross-fitting "can be statistically inefficient" when the effective sample size is the number of independent clusters (`thm:gmm`: asymptotic linearity and normality).
- **Brown [R]**: partially linear model, strictly stationary β-mixing data with geometric decay `β(j) ≤ C' e^{-C j}`, DNN-sieve nuisances; no sample splitting; `√n` normality (`thrm:inf`), using DNN rates from a companion paper.

### Fold design — `gradina2026folddesign`
- **[R]** Under fold-mean nuisances and a regressor i.i.d. across units, the variance is exactly *affine* in one partition statistic (the same-fold mass of the contracted noise covariance, `thm:reduction`). Consequence: the best valid split is a **balanced maximum cut** on any graph, *not* a neighbour-keeping minimum cut (`cor:cut`). On cycles with delayed network interference the authors prove an exact threshold law and compute optimal patterns by a dynamic program.

### Local, adaptive targets — `tan2026causallag`
- **[R]** ORACLE-VARX: DML for confounders, adaptive lag selection, and Benjamini–Hochberg control of directed edges. In each rolling window the debiased coefficients are asymptotically normal around a *window-averaged target* (`thm:dml-var`); if the window length `T_w = o(T^{2/3})` the target can be replaced by its value at the window centre.
- Not a general PLR result; it is a causal-discovery pipeline. Cite for the adjacent-window argument only.

### Probability tools — `dempsey2025stableclt`
- **[R]** Defines *lag-p martingale difference* sequences (`def:lag-martingale`: `E(X_{nk} | X_{n,k-p-1}) = 0`) and proves stable CLTs via martingale–coboundary decomposition, with application to time-averaged effects in switchback designs. Useful when scores are only conditionally mean-zero given a lagged filtration, which is exactly the situation Chapter 5's HAC discussion worries about.

## 3. Comparison on the dimensions that matter for `dml_ts`

| Property | Buffered (A) | RCF (B) | Adjacent (C) | No split (D) |
|---|---|---|---|---|
| Uses future data to fit nuisances | **Yes** (two-sided: both sides of the block, less the buffer or the neighbouring blocks) | **Yes** in the first half of the folds, no in the second half | No (forward rolling window) | n/a |
| Needs reversibility-type assumption | No | **Yes** | No | No |
| Rows lost to buffers | Yes | No | No | No |
| Tunable knob | buffer width | fold count `K` | window length | learner stability |
| Natural for real-time forecasting use | No (two-sided) | **No** | Yes | Depends |

## 4. Connection to this repository

- `TemporalPLRDML` is a **scalar PLR estimator** with forward temporal CV, a `gap`, exclusion of rows lacking a valid out-of-fold prediction, and HAC inference ([CLAUDE.md](../../../CLAUDE.md)). By default it trains on earlier rows only (an expanding window) with `gap=0` (`dml_ts/dml/temporal_plr_dml.py`, the constructor's defaults). Among the designs of the tables above, that layout is nearest to the forward, adjacent windows of design (C). It is not design (A), whose three published forms are all two-sided, not RCF and not no-split. It differs from (C) as well: an expanding and not a rolling training window, a scalar target, and a HAC variance where Tan et al. use the classical OLS variance. The tables have no row for the progressive scheme of Lewis and Syrgkanis for one series, whose training rule (all earlier blocks, no buffer) the default shares; the default scores every block after the first, where they score the second half.
- The November audit already proposes the decisive comparison: run the past-only fit against Ciganovic–D'Amario–Tancioni on a reversible DGP, then on asymmetric innovations or with an omitted persistent state, reporting sample use and bias ([05-literature.md](../../audits/2026-11-19_time_series_dml/05-literature.md)). Nothing here changes that plan. Gradina (2026) is not a reason to extend it to one series: that paper designs folds of units for networks and panels of independent clusters, and does not treat folds of time points in a single series (see [ERRATA](../ERRATA.md)).
- The Ciganovic tuning result bears on `model_y` / `model_t` selection in Chapter 5. Ballinari and Wehrli recommend the opposite, selection by predictive loss, so the question is contested ([Theme 8](08_software_and_benchmarks.md#2-tuning-learners-for-causal-estimation), section 2).

## 5. Open questions
1. RCF's guarantee is stated for reversible dynamics. How badly does bias grow under mild time-irreversibility (asymmetric shocks, leverage effects)?
2. Cao–Leung and Chen et al. give rates under stability or entropy conditions. Which common sklearn learners satisfy them? Stability of bagged trees is treated in `cao2025neighborhood` (`pbag`); boosting and lasso are not covered there.
3. Is the Gradina balanced-max-cut result robust when treatment is a *persistent* time series (violating i.i.d. regressor across units)?

## 6. Papers not in this review's cache
None in this theme; all 12 `T2_single_series_dml` works have cached LaTeX. Classic HAC references that complement it are in [Theme 6](06_temporal_cv_and_hac_inference.md).
