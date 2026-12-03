# Taxonomy and Comparison Matrix

A side-by-side view of the estimators and designs in this review. **Every cell is limited to what was read in the cached source** (see the evidence cards); "—" means *not read for this review*, not "not addressed by the paper". Data geometry: `T` = one long series, `N×T` = panel.

## 1. Estimators with machine-learned nuisances

| Paper (bibkey) | Target | Geometry | Dependence | Splitting rule | Score / identification | Nuisance condition | Variance | Relation to `dml_ts` |
|---|---|---|---|---|---|---|---|---|
| `chernozhukov2018double` | PLR, IRM, IV | i.i.d. | independence | `K`-fold random | Neyman-orthogonal scores | product rate (`o_p(n^{-1/4})` each) | plug-in | `double_ml`, cross-sectional |
| `ciganovic2026dmltimeseries` | scalar PLR; residualised LP | `T` | FCLT for the oracle score, finite LRV | adjacent blocks; auxiliary = the larger side of the series outside the block; **no buffer** | orthogonal score, quadratic remainder | `o_p(T^{-1/4})` + conditional stability | HAC | alternative to the repo's forward folds |
| `ballinari2025dmlirf` | horizon-`h` ATE, discrete treatment | `T` | weak stationarity | temporal folds, observations omitted between samples | CIA + SUTVA; time-invariant IRF | risk-decay (`ass:risk_decay`) | long-run variance | related; repo is a scalar PLR, not an IRF |
| `yu2026dynamicivts` | response matrix with IV | `T` | geometric β-mixing | **buffered** block, `b_T → ∞`, `b_T/n_h → 0` | conditional IV exclusion; average relevance | learner-specific nuisance rates | dependence-robust | not implemented |
| `brown2024dependentdnn` | scalar PLR | `T` | β-mixing, geometric | **none** | PLR | DNN-sieve rates | — | not implemented |
| `cao2025neighborhood` | DML | metric space | weak dependence | **none** (neighbourhood stability) | — | learner stability | — | not implemented |
| `chen2026crossfittingfree` | debiased GMM | multiway clusters | multiway | **none** | orthogonal moments | entropy/localisation | cluster | not implemented |
| `gradina2026folddesign` | plug-in variance of cross-fit PLR | networks, panels | delayed interference | any valid split; **max-cut** is optimal | PLR with fold-mean nuisances | — | — | not applicable to one series (see [ERRATA](ERRATA.md) 1.4) |
| `tan2026causallag` | lag coefficients, FDR | `T` (rolling) | martingale differences | adjacent windows | DML residuals | — | OLS SE, BH | not implemented |
| `lewis2021dynamic` | period-specific blips `ψ_t` | `N×T` or `T` | sequential ignorability | cross-fit for a panel; for one series, progressive fitting on earlier blocks only, the second half of the blocks scored (`alg:block-sr`) | conditional moment restrictions (`thm:id`) | bounded; eigenvalue condition | joint normality | **`DynamicGEstimationDML`** (constant-blip, linear) |
| `chernozhukov2022adml` | nested functionals | longitudinal | sequential | cross-fit | recursive Riesz representers | existence of `a_t(H_t)` | — | not implemented |
| `bradic2024highdimdynamic` | 2-period DTE, `d ≫ N` | `N` units | — | — | DR representation | ℓ1 nuisances | — | not implemented |
| `semenova2023orthoml` | high-dim CATE in dynamic panels | `N×T` | units independent, β-mixing in `t` | neighbours-left-out (NLO) cross-fitting over blocks of time (`K ≥ 3`; the authors recommend `K ≥ 10`) | partial out controls and unit effects | — | — | its application (price elasticities from grocery scanner data) is a panel counterpart of Chapter 4's cross-sectional elasticity example |
| `clarke2025dmlpanel` | static-panel PLR | `N×T` | no feedback, static | whole-unit folds | CRE / WG / FD | — | — | `PanelDML` comparator |
| `baiardi2026paneliv` | static-panel IV | `N×T` | no feedback | — | Neyman-orthogonal panel-IV score | — | — | not implemented |
| `chen2026panelconfound` | PLR with latent factors | `N×T` | factor structure | three-fold unit-level | double projection | — | — | not implemented |

## 2. Inference tools

| Tool | Source | Regime | Statement read in source |
|---|---|---|---|
| Newey–West / Andrews HAC | `newey1987simple`, `andrews1991hac` | stationary, weak dependence | titles only (both PDFs are cached in full; they were not read for this table) |
| Fixed-`b` | `kiefer2005newasym` | bandwidth ∝ sample size | smaller bandwidth: more power, more size distortion |
| HAR practice | `lazarus2018har` | time-series regression | `S = 1.3 T^{1/2}` with fixed-`b` critical values; EWC for single restrictions |
| Strong persistence | `mueller2014hac` | AR(1) near unit root | HAC performs poorly; alternative tests |
| Multiway cluster | `chiang2022multiwaydml` | multiway clustering | multiway cross-fitting and SE |
| Lag-martingale CLT | `dempsey2025stableclt` | lagged-filtration mean zero | stable CLT |

## 3. Bridges (different identifying device)

| Paper | Identifying device | Estimand |
|---|---|---|
| `bojinov2019time`, `bojinov2021panel` | known randomisation | exact tests; unbiased design-based path contrasts |
| `hu2022switchbackmixing` | randomisation + Markov mixing | carryover bias rates `T^{-1/3}` vs `T^{-1/2}` |
| `santanna2020drdid`, `callaway2021staggered` | conditional parallel trends | ATT, group-time effects |
| `zhang2025contdid`, `haddad2024tvcontdid` | conditional parallel trends | ATT at each intensity (continuous, time-varying) |
| `kallus2020doublerl`, `vanderlaan2025semiparametricdrl` | Markov structure + overlap | policy value, long-term effects |
| `diaz2023lmtp`, `rytgaard2022cttmle` | sequential ignorability over trajectories | modified-treatment-policy effects; continuous-time TMLE |
| `ying2023proximallong` | proxies for unmeasured confounders | joint effects of time-varying treatments |

## 4. Reading guide
- For the choice of a **splitting rule** for a persistent single series, [Theme 2](themes/02_single_series_dependent_dml.md) lays out buffered, reverse, adjacent and no-split options and their trade-offs.
- For an **estimand that is a horizon-`h` effect or uses an instrument**, start with [Theme 4](themes/04_impulse_responses_local_proj_iv.md).
- Where **randomisation** is possible, or one policy adopts at one date, see [Theme 7](themes/07_bridges_experiments_did_drl.md).
