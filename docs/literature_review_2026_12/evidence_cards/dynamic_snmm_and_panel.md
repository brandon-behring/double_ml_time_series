# Evidence Cards: Dynamic Treatment (SNMM / g-estimation) and Panel DML

Each card records what was **read in the cached source**, the `\label{}` keys locating it (not printed theorem numbers), and what was *not* checked. Quotes are copied from the source. Synthesis: [Theme 3](../themes/03_dynamic_regimes_snmm_gestimation.md) and [Theme 5](../themes/05_panel_dml_fixed_effects.md).

---

## A. Dynamic treatment

### 1. `lewis2021dynamic` — Lewis & Syrgkanis
- **Source:** `lewis2021dynamic__2002.07285/main.tex` (3 `.tex`) · arXiv:2002.07285 · NeurIPS 2021 (proceedings title omits "via g-Estimation")
- **Claim:** "a Neyman orthogonal (locally robust) cross-fitted version of `g`-estimation in the dynamic treatment regime", applying to non-linear dynamic treatment models known as Structural Nested Mean Models.
- **`thm:id`:** for all `t ∈ {1..m}`, `E[ Ȳ_t − ψ_t' T_t − μ' B^{m−t} X_t | T_t, X_t ] = 0`.
- **`thm:mse`:** bounded variables and nuisance ranges, plus `E[Cov(T_t, T_t | X_t)] ⪰ λ I`.
- **`thm:normality`:** asymptotic normality over a sequence of bounded data-generating families.
- **Not checked:** rate exponents, the form of the orthogonal moment, simulation tables.

### 2. `chernozhukov2022adml` — Chernozhukov, Newey, Singh & Syrgkanis
- **Source:** `chernozhukov2022adml__2203.13887/main.tex` (19 `.tex`) · arXiv:2203.13887
- **Claim:** many models "have recursive identification formulas": pre- and post-treatment covariates both required (surrogate outcomes, dynamic DiD, time-varying regimes, mediation, evolving state variables).
- **Labels:** `assumption:existence` (a Riesz representer `a_t(H_t)` with finite variance exists for each `t`); `assumption:nonlinear-existence` (differentiable time-varying formula); `theorem:nonlinear-orthogonality` (orthogonal moment for the nonlinear recursion).
- **Not checked:** the algorithm and rate conditions.

### 3. `bradic2024highdimdynamic` — Bradic, Ji & Zhang
- **Source:** `bradic2024highdimdynamic__2110.04924/arxiv.tex` · [10.1214/24-AOS2352](https://doi.org/10.1214/24-AOS2352)
- **Setting:** two sequential exposure times, `N` samples, `d ≫ N` confounders.
- **Labels:** `assumption_1` sequential ignorability `Y(a_1,a_2) ⊥ A_1 | S_1` and `Y(a_1,a_2) ⊥ A_2 | S, A_1 = a_1`; `thm:DR-mu` doubly robust representation of the first-time conditional mean (holds if either `ν_a^* = ν_a` or `ρ_a^* = ρ_a`); `thm:dr_theta` for the dynamic treatment effect when all four nuisance models are correctly specified, with ℓ1-regularised linear/logistic nuisances.

### 4. `bodory2022evaluating` — Bodory, Huber & Lafférs
- **Source:** `bodory2022evaluating__2012.00370/DMLdyntreat20210130.tex` · [10.1093/ectj/utac018](https://doi.org/10.1093/ectj/utac018)
- **Status:** LaTeX cached; no abstract environment in the file and no theorem text was read for this review. **Not characterised.**

### 5. `ma2025deepblip` — Ma, Frauen & Feuerriegel
- **Source:** `ma2025deepblip__2511.14545/DeepBlip-arxiv.tex` · arXiv:2511.14545
- **Claim:** SNMMs "break the joint effect of treatment sequences over time into localized, time-specific blip effects"; neural frameworks for SNMMs were lacking because "their inherently sequential g-estimation scheme prevents end-to-end, gradient-based training"; DeepBlip is "the first neural framework for SNMMs".
- **Identification:** adjustment via blip functions, citing Theorem 3.1 of Robins (2004), under sequential ignorability.

### 6. `shahn2022snmmparalleltrends` — Shahn, Dukes, Shamsunder, Richardson, Tchetgen Tchetgen & Robins
- **Source:** `shahn2022snmmparalleltrends__2204.10291/main.tex` · arXiv:2204.10291
- **Claim:** SNMMs, "previously only known to be nonparametrically identified under a no unobserved confounding assumption, are also identified under a modified version of the parallel trends assumption typically used to justify time-varying DiD methods".
- **Labels:** `standard_id` (identification via consistency, positivity, parallel trends: `γ*` is identified from the joint distribution of `(L̄_{K−1}, Ā_{K−1}, Ȳ_K)` as the unique solution of …); `theorem_est` (estimation conditions, differentiability uniformly in nuisances).

### 7. `vansteelandt2014snmm` — Vansteelandt & Joffe
- **Source:** `vansteelandt2014snmm__1503.01589/sts493.tex` · [10.1214/14-STS493](https://doi.org/10.1214/14-STS493)
- **Claim:** SNMs and g-estimation "have considerable advantages over the other methods developed for estimating such joint effects" but have been used infrequently; the paper provides an overview.

---

## B. Panel DML

### 8. `clarke2025dmlpanel` — Clarke & Polselli
- **Source:** `clarke2025dmlpanel__2312.08174/main_arxiv.tex` (78 `.tex`) · [10.1093/ectj/utaf011](https://doi.org/10.1093/ectj/utaf011)
- **Claim:** "extensions of the well-known correlated random effects, within-group and first-difference estimators from linear to nonlinear panel models, specifically Robinson's partially linear regression model with fixed effects and unspecified nonlinear confounding."
- **Assumption labels:** `item:asm_feedback` (no feedback to predictors: `X_it ⊥ L_{t−1}(Y_i, D_i) | L_{t−1}(X_i), ξ_i`); `item:asm_nolags` (static panel); `item:asm_selection_fe` (selection on observables and omitted time-invariant variables).

### 9. `fuhr2024dmlpanel` — Fuhr & Papies
- **Source:** `fuhr2024dmlpanel__2409.01266/main.tex` (7 `.tex`) · arXiv:2409.01266
- **Claim:** adapting DML to panel data with unobserved heterogeneity is "challenging because DML's cross-fitting procedure assumes independent data" (abstract text truncated in the extract).
- **Not checked:** the proposed remedies and simulation results.

### 10. `semenova2023orthoml` — Semenova, Goldman, Chernozhukov & Taddy
- **Source:** `semenova2023orthoml__1712.09988/main.tex` · [10.3982/QE1670](https://doi.org/10.3982/QE1670)
- **Claim:** CATE with a high-dimensional parameter in homogeneous cross-sectional and unit-heterogeneous dynamic panels; "orthogonalization, where we partial out the controls and unit effects … and take the cross-fitted residuals", using "a novel generic cross-fitting method we design for weakly dependent time series and panel data".
- **Labels:** `ass:sampling` (model APLM; units independent across `i`; β-mixing); `ass:identification` (population covariance of treatment residuals `Q` bounded between `C_min` and `C_max`); `ass:subgauss` (sub-Gaussian treatment residuals conditional on controls).

### 11. `baiardi2026paneliv` — Baiardi, Clarke, Naghi & Polselli
- **Source:** `baiardi2026paneliv__2603.20464/main.tex` (32 `.tex`) · arXiv:2603.20464
- **Claim:** "Standard instrumental variables (IV) estimators, such as two-stage least squares (2SLS), become unreliable when instrument validity requires flexibly conditioning on many covariates with potentially non-linear effects."
- **Labels:** `prop:score` Neyman-orthogonal score for panel-IV DML; `prop:dml` asymptotic distribution under regularity conditions `item:a`–`item:e`; `item:asm_feedback` no feedback from outcome and treatment to predictors and instruments given omitted variables.

### 12. `chen2026panelconfound` — Chen, Ma & Yu (FA-DML)
- **Source:** `chen2026panelconfound__2611.14385/main.tex` · arXiv:2611.14385
- **Claim:** flexible adjustment for observed covariates "can leave correlated factor components in treatment and outcome residuals, invalidating standard double/debiased machine learning"; FA-DML estimates factor spaces from first-stage residuals with "a feasible double projection with three-fold, unit-level cross-fitting".
- **Labels:** `thm:CLT`; `proposition:denominator` (the denominator converges to `κ_0`); `proposition:R2` (remainder `o_p(1)`).

### 13. `chen2026interactivefe` — Chen, Polselli & Clarke (panel DML-IFE)
- **Source:** `chen2026interactivefe__2608.01137/main.tex` (27 `.tex`) · arXiv:2608.01137
- **Claim:** DML estimator for the high-dimensional partially linear panel model with interactive fixed effects, combining "projection-based defactorisation of the data".
- **Labels:** `item:asm_separability` (`Y_it = θ_0 V_it + l̃_0(X_it, ξ_it) + U_it`); `item:asm_latent` (latent factor model for fixed effects).

### 14. `wu2026panelcont` — Wu, Sun & Xiao
- **Source:** `wu2026panelcont__2605.17910/main.tex` · arXiv:2605.17910
- **Claim:** DML for average derivative effects in nonparametric panel models with two-way fixed effects; "introduces a cross-fitting scheme to restore independence after eliminating time fixed effects"; "a penalized GMM debiasing term enables automatic debiased machine learning with endogeneity"; contemporaneous, dynamic and aggregated effects.

### 15. `klosin2022panelapd` — Klosin & Vilgalys
- **Source:** `klosin2022panelapd__2207.08789/main.tex` (6 `.tex`) · arXiv:2207.08789
- **Claim:** when the treatment–outcome relationship is nonlinear, TWFE "is misspecified and potentially biased for the average partial derivative"; automatic DML consistent for the APD with additive unit effects and nonlinearities; asymptotic normality (Assumptions `assump:mild_mean_square`, `assump:interaction_rate`).

### 16. `belloni2016highdimpanel` — Belloni, Chernozhukov, Hansen & Kozbur
- **Source:** `belloni2016highdimpanel__1411.6507/HDFE_11_20v2_arxiv.tex` · [10.1080/07350015.2015.1102733](https://doi.org/10.1080/07350015.2015.1102733)
- **Claim:** panel models with additive unobserved individual heterogeneity where regressors may outnumber the sample; individual effects treated as nuisance; theorems for cluster-lasso rates (`ClusterLassoRates`), IV and inference (`theorem:inference`) uniformly over laws that are i.i.d. across `i`.

### 17. `habibnia2026paneldml` — Habibnia, Maasoumi & Shah
- **Source:** `habibnia2026paneldml__2611.07249/main.tex` · arXiv:2611.07249
- **Claim:** under common treatment timing, "we characterize identification and nuisance restrictions and derive exact bank-level representations of specified 'within' and 'first-difference' scores".
- **Labels:** `ass:consistency` (no cross-bank interference), `ass:noanticipation`, `ass:pt` (conditional parallel trends `E[H_i(0) | G_i = 1, Z_i] = E[H_i(0) | G_i = 0, Z_i]`).

---

**Coverage note.** 17 cards. Cached but *not* characterised in this file (abstract/theorem text not read): `emmenegger2023mixed`, `arganaraz2025unobserved` (the cached LaTeX is `RevisionSept2026.tex`), `sharma2025pcredml` (PDF only), `li2025adaptiveorth`, `garriga2026orthogen`, `arkhangelsky2024survey`.
