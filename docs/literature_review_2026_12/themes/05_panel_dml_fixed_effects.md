# Theme 5: Panel DML with Unobserved Heterogeneity

Evidence convention (see [Theme 2](02_single_series_dependent_dml.md)): **[R]** read in a cached source; **[B]** background not re-verified here.

## 1. The core difficulty

DML assumes cross-fitting can be done as if observations were independent. In panels, units are usually independent across `i` but dependent over `t`, and unobserved unit (or time) effects `ξ_i` confound treatment and outcome. The literature adapts three classical linear devices to nonlinear nuisance fitting: **within-group (WG)**, **first-difference (FD)** and **correlated random effects / Mundlak (CRE)**, then moves to richer heterogeneity: **two-way**, **interactive fixed effects**, **instruments**, **continuous treatments**.

## 2. Map of the corpus

| Setting | Paper (bibkey) | Heterogeneity handled | Splitting |
|---|---|---|---|
| Static panel, additive unit effects | `clarke2025dmlpanel` | Extends CRE, WG, FD to partially linear model with nonlinear confounding | Whole-unit folds **[R]** |
| Same, with pitfalls | `fuhr2024dmlpanel` | Unobserved heterogeneity; shows where naive DML breaks | Cross-fitting "assumes independent data" **[R]** |
| Dynamic panel, CATE | `semenova2023orthoml` | Partial out controls *and unit effects*; CATE with interactions | "Novel generic cross-fitting method … for weakly dependent time series and panel data"; units independent, β-mixing in `t` **[R]** |
| High-dim, additive unit effect | `belloni2016highdimpanel` | Individual effects as nuisance; cluster-lasso rates | i.i.d. across `i` **[R]** |
| Mixed effects, repeated measures | `emmenegger2023mixed` | Random effects with nonparametric part | Grouped observations **[R]** |
| Panel IV | `baiardi2026paneliv` | Static FE plus endogenous treatment and instruments | Neyman-orthogonal panel-IV score (`prop:score`) **[R]** |
| Continuous treatment, TWFE | `wu2026panelcont`, `klosin2022panelapd` | Average derivative with two-way (Wu) / additive unit (Klosin–Vilgalys) effects | Wu: cross-fitting scheme "to restore independence after eliminating time fixed effects" **[R]** |
| Interactive fixed effects | `chen2026interactivefe`, `chen2026panelconfound` | Latent factors | Projection-based defactorisation; FA-DML uses three-fold, unit-level cross-fitting **[R]** |
| Nonlinear unit effects (CRE variants) | `sharma2025pcredml` | P-CRE-DML for non-linear panels | PDF only; **[B]** |
| Unobserved heterogeneity, orthogonal moments | `arganaraz2025unobserved` | Nonparametric heterogeneity; moments robust to its distribution "under additional support conditions" | **[R, partial]** |
| Common-timing policy application | `habibnia2026paneldml` | "within" and "first-difference" scores for a bank regulation; overlap | **[R]** |
| Survey | `arkhangelsky2024survey` | Causal models for longitudinal and panel data | Review **[R, abstract only]** |

## 3. Key findings from the sources

- **Clarke & Polselli (`clarke2025dmlpanel`, *Econometrics Journal*, [10.1093/ectj/utaf011](https://doi.org/10.1093/ectj/utaf011)) [R]**: "extensions of the well-known correlated random effects, within-group and first-difference estimators from linear to nonlinear panel models, specifically Robinson's partially linear regression model with fixed effects and unspecified nonlinear confounding". Its assumptions include *no feedback to predictors* (`item:asm_feedback`), a *static panel* with no outcome or treatment lags (`item:asm_nolags`), and selection on observables and omitted time-invariant variables (`item:asm_selection_fe`). Dynamic panels are therefore outside its scope.
- **Fuhr & Papies (`fuhr2024dmlpanel`) [R]**: adapting DML to panel data "in the presence of unobserved heterogeneity" is "challenging because DML's cross-fitting procedure assumes independent data". Authors verified against arXiv: Fuhr and Papies (two authors).
- **Semenova et al. (`semenova2023orthoml`, *Quantitative Economics*, [10.3982/QE1670](https://doi.org/10.3982/QE1670)) [R]**: orthogonalise by partialling out controls and unit effects, then take cross-fitted residuals; sampling assumption (`ass:sampling`): units independent across `i`, β-mixing over `t`. Its application (price elasticities from grocery scanner data) is a panel counterpart of Chapter 4's cross-sectional elasticity example.
- **Panel IV (`baiardi2026paneliv`) [R]**: standard IV estimators such as 2SLS "become unreliable when instrument validity requires flexibly conditioning on many covariates with potentially non-linear effects"; supplies an orthogonal score for static FE with IV and a no-feedback assumption (`item:asm_feedback`).
- **Continuous treatments.** TWFE is misspecified for the average partial derivative when the effect is nonlinear (Klosin–Vilgalys, **[R]**); Wu et al. extend to endogenous treatments with a penalised-GMM debiasing term and contemporaneous, dynamic and aggregated effects **[R]**.
- **Interactive fixed effects.** Flexible adjustment for observed covariates "can leave correlated factor components in treatment and outcome residuals, invalidating standard double/debiased machine learning" (Chen–Ma–Yu, `chen2026panelconfound`, **[R]**); both Chen papers add defactorisation or double projection and unit-level folds.

## 4. Comparison of the three classical transformations

| Transformation | Removes | Needs | Typical failure |
|---|---|---|---|
| Within-group | time-invariant `ξ_i` | strict exogeneity | Nickell-type bias in dynamic models **[B]** |
| First-difference | time-invariant `ξ_i`, with one-period dependence | weaker than WG in dynamics | Noisier; differences of ML residuals **[B]** |
| CRE / Mundlak | `ξ_i` via unit means of covariates | correct specification of the `ξ_i | X̄_i` relation | Biased when `ξ_i` enters nonlinearly with covariates (Fuhr–Papies pitfall) |

Habibnia et al. (`habibnia2026paneldml`) derive exact bank-level representations of the "within" and "first-difference" scores under a common treatment timing and study transformation-induced specification bias and weak overlap **[R]**.

## 5. Connection to this repository
- `PanelDML` ([CLAUDE.md](../../../CLAUDE.md)) is a companion estimator. As redesigned it requires its nuisance learners to be named, holds out whole units and clusters by unit by default ([CURRENT_STATUS.md](../../CURRENT_STATUS.md)). In the repository's stress study of 30 November 2026 (24 units, 16 weeks, 500 panels with shocks shared by all units in a week), unit-clustered intervals covered the true slope in **243 of 500** panels with unit effects alone and in **452 of 500** once week effects were absorbed as well; two-way clustering of that second fit covered in **451 of 500** ([property tests and falsification](../../audits/2026-11-19_time_series_dml/10-property-tests-and-falsification.md)). The gain comes from absorbing the week effects; the run says nothing about two-way clustering where the shocks remain in the scores, and neither interval reaches the nominal rate. Multiway cluster-robust DML (`chiang2022multiwaydml`; [Theme 6](06_temporal_cv_and_hac_inference.md)) is the published treatment of such shocks.
- The November audit proposed comparing first differences, correlated random effects and the repository's panel splits of that date (pre-demeaned and positional) on identical panels, including a nonlinear confounder whose distribution depends on the unit effect ([05-literature.md](../../audits/2026-11-19_time_series_dml/05-literature.md)). `PanelDML` has since been redesigned: it holds out whole units and no longer demeans the controls before the learners see them ([CURRENT_STATUS.md](../../CURRENT_STATUS.md); the class docstring in `dml_ts/dml/temporal_plr_dml.py`). The Clarke–Polselli and Fuhr–Papies papers are the right references for that test.
- No cached paper covers *dynamic* panels with *lagged outcomes* and nonlinear unit effects beyond Semenova et al.; this is a gap.

## 6. Open questions
1. Static-panel results require no feedback (`asm_feedback`). How large is the bias if lagged outcomes drive treatment?
2. Interactive-FE methods estimate factor spaces. How many factors can `PanelDML` tolerate before FA-DML is needed?
3. When both unit and week shocks matter, should folds be cut by unit, by time, or by both (compare with Gradina's max-cut result in Theme 2)?
