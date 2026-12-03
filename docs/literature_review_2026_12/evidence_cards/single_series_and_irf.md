# Evidence Cards: Single-Series, Dependent-Data and Impulse-Response Papers

Each card records what was **read in the cached source** (file path under `../raw_papers/latex/`), the `\label{}` keys that locate each statement in that `.tex`, and what was *not* checked. Quoted text is copied from the source; everything else is a paraphrase. Labels are LaTeX keys, not printed theorem numbers. Synthesis is in [Theme 2](../themes/02_single_series_dependent_dml.md) and [Theme 4](../themes/04_impulse_responses_local_proj_iv.md).

---

### 1. `ciganovic2026dmltimeseries` — Ciganovic, D'Amario & Tancioni
- **Source:** `ciganovic2026dmltimeseries__2603.10999/main.tex` · [10.1093/ectj/utag019](https://doi.org/10.1093/ectj/utag019) · arXiv:2603.10999
- **Claim:** Reverse Cross-Fitting (RCF) "exploits time reversibility to use time-reversed auxiliary blocks and, unlike neighbor-deletion designs, avoids buffer blocks, thereby improving sample usage."
- **Conditions (labels):** `ass:LRV` finite long-run variance `Σ` (`Σ_h ‖Γ(h)‖ < ∞`); `ass:FCLT` functional CLT for the oracle score `ψ*_t` in `D([0,1];R^d)` with covariance kernel `(u∧v)Σ`; `ass:smooth` Gateaux differentiability and Neyman orthogonality with quadratic remainder; `ass:rate` fold-wise `‖η̂^{(k)} − η_0‖_{L2} = o_p(T^{-1/4})`, `sup_k ‖η̂^{(k)}‖_{L2} = O_p(1)`, plus a conditional-stability bound given the σ-field of the auxiliary blocks; `ass:blocks` adjacent, non-overlapping blocks covering `{1..T}` up to `O(1)` edge corrections, auxiliary sample excludes `B_k`; `rem:Kfixed` `K` fixed in the asymptotics.
- **Remark `remark:non-independence`:** RCF "does not require the auxiliary and main blocks to be independent".
- **Empirical:** simulations include misspecification, heteroskedasticity and state dependence; high-dimensional tuning: "predictive tuning metrics do not minimize bias in the causal score" → calibration rule targeting a "Goldilocks zone"; extension to residualised local projections (Tier 1 capital application).
- **Not checked:** simulation tables, the exact statement of the main theorem, the LP extension's conditions.

### 2. `ballinari2025dmlirf` — Ballinari & Wehrli
- **Source:** `ballinari2025dmlirf__2411.10009/arxiv_paper_version.tex` · arXiv:2411.10009 (no published DOI recorded)
- **Estimand:** horizon-`h` ATE `θ_0^{(h)} = E[E[Y_{t+h}|D_t=1,X_t] − E[Y_{t+h}|D_t=0,X_t]]`, assumed constant over `t` (`ass:time_invariance`).
- **Identification (`thm:identification`):** under `ass:time_invariance` and `ass:identification` (conditional independence `Y_{t+h}(1),Y_{t+h}(0) ⊥ D_t | X_t`, SUTVA), `θ_0^{(h)} = E[Y_{t+h}(1) − Y_{t+h}(0)]`.
- **Oracle (`thm:oracle`):** `√T(θ̃^{(h)} − θ_0^{(h)})` for the oracle average of the score, under weak stationarity and positive long-run variance `V_0^{(h)}` (`ass:oracle`, with moment index `β > 2`).
- **Nuisance conditions:** `ass:risk_decay` (shrinking realisation set, rates `r_{μ,T}`, `δ_T`); `ass:X_richness`.
- **Design:** data "partitioned into folds along the temporal dimension"; "the primary distinction lies in the selection of observations omitted between the estimation and inference samples". Recommends propensity-score trimming (Crump et al.) when overlap is a concern; drops monthly fixed-effect and event dummies because estimates "are based on out-of-sample predictions".
- **Not checked:** exact rate exponents, gap-width rule, Monte Carlo coverage numbers.

### 3. `yu2026dynamicivts` — Yu, Chen, Du & Li
- **Source:** `yu2026dynamicivts__2609.27531/main.tex` · arXiv:2609.27531 (Sept 2026)
- **Setting:** single serially dependent series, one-time intervention, horizon-specific causal response matrix, debiased ML + IV via **buffered block cross-fitting**, **geometric β-mixing**.
- **Conditions (labels):** `ass:iv` conditional exclusion `E[ε_{t+h} | Z_t, U_t] = 0` and aggregate residualised relevance; `ass:estimation-primitive` time-invariant conditional means, mixing and tails; `ass:cross-fitting` buffer `b_T → ∞`, `b_T/n_h → 0`; `ass:average-relevance` `σ_min(Ā_{h,T}) ≥ σ_A > 0` for `T ≥ T_0`.
- **Results (labels):** `prop:identification` population identification via `M_{h,t} = E[Ỹ_{t+h} Z̃_t^T]`; `thm:orthogonal-estimation` orthogonal estimation with a linear expansion under nuisance-rate conditions (`cond:nuisance-rate`, `cond:sg-nuisance-error`).
- **Interpretation caveat (remark):** without the linear-response restriction the IV estimand "would generally have a local or weighted interpretation analogous to LATE-type estimands".
- **Empirical:** 468 months, 1,464 lagged FRED-MD controls; an instrumented policy tightening lowers housing starts at medium horizons, with sensitivity checks.
- **Not checked:** the algorithm's exact buffer rule, simulation settings, the learner-specific guarantees.

### 4. `cao2025neighborhood` — Cao & Leung
- **Source:** `cao2025neighborhood__2511.10995/DML_NS.tex` · arXiv:2511.10995 (SSRN [10.2139/ssrn.5760045](https://doi.org/10.2139/ssrn.5760045))
- **Claim:** neighbour-deletion cross-fitting "can result in exceedingly small training fold sizes, particularly with network data"; they establish validity of DML *without* cross-fitting under *neighbourhood stability*, extending Chen–Syrgkanis–Austern.
- **Locator labels:** main result `tns`; sufficient conditions for stability in `pbag` (bagging) and `pSGD` (SGD); `preg` (regularised ERM with convex Lipschitz loss); coupling lemma `lcoup` (Viennet 1997, Lemma 5.1).
- **Not checked:** the stated rate, mixing-coefficient requirements inside `tns`.

### 5. `chen2026crossfittingfree` — Chen & Chiang
- **Source:** `chen2026crossfittingfree__2602.11333/main.tex` · arXiv:2602.11333
- **Claim:** two-step debiased GMM with general multiway clustering and no cross-fitting, via orthogonal moments and a localisation-based empirical-process approach; "novel global and local maximal inequalities for separately exchangeable empirical processes".
- **Locator labels:** `assu:gmm_reg` regularity; `thm:gmm` asymptotic linearity and normality; remarks on cluster-size heterogeneity (`rem:cluster_heterogeneity_normal`) and alternative asymptotics (`rem:intuition`); stochastic order governed by the smallest cluster dimension.
- **Not checked:** rate conditions inside `assu:gmm_reg`.

### 6. `brown2024dependentdnn` — Brown
- **Source:** `brown2024dependentdnn__2410.22574/main_PLM.tex` · arXiv:2410.22574
- **Setting:** partially linear regression; strictly stationary β-mixing with `β(j) ≤ C' e^{-C j}` (`as:data`); DNN sieve nuisances; **no sample splitting**; `√n`-normality (`thrm:inf`) using DNN rates from a companion paper (cited as `brown_statistical_2024`, "Theorem 4", `cor:DNNinf`).
- **Identification-type condition (`as:inf`):** `E[(T_t − f_T^0(X_t))^2] > 0` and `X_t` continuously distributed.
- **Not checked:** rate exponents and architecture bounds.

### 7. `gradina2026folddesign` — Gradina
- **Source:** `gradina2026folddesign__2612.01764/main.tex` (6 `.tex` files) · arXiv:2612.01764 (1 Dec 2026)
- **Claim:** with fold-mean nuisances and a regressor i.i.d. across units, the variance is exactly affine in one partition statistic with positive slope for every fold count (`thm:reduction`); the minimising design is "a balanced maximum cut on any graph, not a neighbour-keeping minimum cut" (`cor:cut`). On cycles under delayed network interference: an exact threshold law, optimal patterns via minimum-mean cycles of a de Bruijn graph, dynamic program polynomial in cycle length.
- **Other labels:** `lem:valid` designs selected independently of the outcome noise; `prop:expected` expected ratio; `prop:firstorder` first-order result for any linear smoother; `rem:asymmetric` different smoothers for `T` and `Y`.
- **Not checked:** applicability when the regressor is a persistent time series.

### 8. `tan2026causallag` — Tan, Zanoria, Chen, Lyu & Cucuringu
- **Source:** `tan2026causallag__2610.05618/main.tex` · arXiv:2610.05618
- **Claim:** in each rolling window, debiased coefficients are asymptotically normal around a *window-averaged target* (`thm:dml-var`); if `T_w = o(T^{2/3})` the target may be replaced by its value at the window centre. Uses adjacent windows (`k_T = 0`), arguing buffers make nuisance fits staler (`rem:buffer`).
- **Assumption (M):** `E[ε_t | F_{t-1}] = 0`.
- **Scope:** a causal-discovery pipeline (ORACLE-VARX); not a general PLR theorem.

### 9. `dempsey2025stableclt` — Dempsey & Huch
- **Source:** `dempsey2025stableclt__2510.06524/main-2026-09-28.tex` · arXiv:2510.06524
- **Definition `def:lag-martingale`:** `(X_{nk})` is a lag-`p` martingale difference sequence if `E(X_{nk} | X_{n,k-p-1}) = 0`. `prop:lag-relationships`: a lag-`p` martingale is also lag-`q` for `q > p`. `thm:basic-clt` stable CLT for lag martingale arrays, via martingale–coboundary decomposition; applied to time-averaged treatment effects in switchback designs.

### 10. `rambachan2025causalts` — Rambachan & Shephard
- **Source:** `rambachan2025causalts__1903.01637/NonparametricIdentification-Causality-Draft.tex` · arXiv:1903.01637 (revised 2025)
- **Framework:** direct potential outcome system (`defn: potential outcome system`) built from assignment/potential-outcome processes, non-anticipation, observability of the output, and sequentially probabilistic assignment `0 < P(W_t = w | F_{t-1}) < 1`.
- **Estimands (`defn:impulse, filtered, average causal effect`):** impulse causal effect `Y_{t+h}(w) − Y_{t+h}(w')`; filtered treatment effect conditional on `F_{t-1}`.
- **Claim:** gives conditions under which IRF, generalised IRF, local projection and LP-IV have a nonparametric causal interpretation.

### 11. `carlson2026potentialsystem` — Carlson & Shephard
- **Source:** `carlson2026potentialsystem__2603.20394/main_arxiv.tex` · arXiv:2603.20394
- **Framework:** "potential system": data `D_t = (X_t, A_t, Y_t)` (`DGP.1`), sequential assignment mechanism `A_t = α_t(D_{1:t-1}, X_t, V_t)` (`DGP.2`), counterfactual process over assignment paths (`CP.1`), non-interference across time (`CP.1a`), linking assumption `LP`. Features can be confounders or instruments.

### 12. `montielolea2026lpdoublerobust` — Montiel Olea, Plagborg-Møller, Qian & Wolf
- **Source:** `montielolea2026lpdoublerobust__2405.09509/lp_varithmetic.tex` · arXiv:2405.09509 (v4, Jan 2026)
- **Claim:** under locally misspecified VAR, "the conventional local projection (LP) confidence interval has correct coverage even when the misspecification is so large that it can be detected with probability approaching 1", via a "double robustness" property "analogous to that of popular partially linear regression estimators"; the VAR interval is robust "if, and only if," its lag length makes it as wide as the LP interval.

### 13. `kolesar2025nonlinear` — Kolesár & Plagborg-Møller
- **Source:** `kolesar2025nonlinear__2411.10415/nonlinear_causal.tex` · arXiv:2411.10415 (v4, Aug 2025)
- **Claim:** VARs and linear LPs onto observed shocks or proxies "identify weighted averages of causal effects regardless of the extent of nonlinearities"; heteroskedasticity- or non-Gaussianity-based identification "are highly sensitive to departures from linearity".

### 14. `adamek2024hdlp` — Adamek, Smeekes & Wilms
- **Source:** `adamek2024hdlp__2209.03218/main.tex` · [10.1093/ectj/utae012](https://doi.org/10.1093/ectj/utae012)
- **Claim:** desparsified lasso for high-dimensional LPs with the impulse-response parameter unpenalised; uniform asymptotic normality (`thm:Inference`) under `ass:DGP` (moment exponents `m̄ > m > 2`), `ass:Sparsity` (`ℓ_r` ball, `0 ≤ r < 1`), `ass:Eigenvalue`, `ass:HFinite` (`H ≤ C`), `ass:asymptoticrates`; compatibility lemma `lma:compatibility`.

---

**Coverage note.** 14 cards. For two further cached papers, `escanciano2026secondorder` and `lal2026representative`, see [Theme 1](../themes/01_foundations_orthogonality_riesz.md).
