# Theme 7: Adjacent Bridges — Randomised Time-Series Designs, DiD with ML, and Double RL / Longitudinal TMLE

Evidence convention (see [Theme 2](02_single_series_dependent_dml.md)): **[R]** read in a cached source; **[B]** background, not re-verified here.

The repo's estimators (`TemporalPLRDML`, `PanelDML`, `DynamicGEstimationDML`) assume *selection on observables* with temporal structure. Three bodies of work attack the same causal question with a **different identifying device**. This theme says when to switch.

## 1. When to leave observational Temporal / Panel DML

| Situation | Method | Identifying device | Key papers |
|---|---|---|---|
| Assignment over time is *controlled* (price tests, promotions, switchbacks) | **Design-based inference** | Known randomisation probabilities | Pillar A below |
| One policy adopts at a date or in waves; treated and comparison groups follow parallel trends | **DiD / DiD-DML** | Conditional parallel trends | Pillar B below |
| A long Markov state process, long-horizon effects, or an instrument for the *state* | **Double RL / LTMLE / LMTP** | Sequential ignorability over trajectories, Markov structure | Pillar C below |
| Confounding is serially persistent but sequential ignorability is still credible | **Stay with** `TemporalPLRDML` / `DynamicGEstimationDML` | Selection on observables | Themes 2–5 |

## 2. Pillar A: time-series, switchback and panel experiments

| Paper | What it establishes **[R]** |
|---|---|
| `bojinov2019time` (*JASA*, [10.1080/01621459.2018.1527225](https://doi.org/10.1080/01621459.2018.1527225)) | Causal estimands for experiments on a *single* time series; "exact randomization based p-values for testing causal effects, without imposing stringent assumptions"; a general CLT for conservative tests and intervals |
| `bojinov2021panel` (*QE*, [10.3982/QE1744](https://doi.org/10.3982/QE1744)) | Panel experiments: finite-population dynamic causal effects for treatment paths; a nonparametric estimator "unbiased over the randomization distribution" with a finite-population limiting distribution as the sample size or the number of periods grows |
| `bojinov2023switchback` (*Management Science*, [10.1287/mnsc.2022.4583](https://doi.org/10.1287/mnsc.2022.4583)) | Switchback design and analysis (LaTeX cached; abstract not extracted) |
| `hu2022switchbackmixing` | In Markovian systems mixing geometrically, standard switchbacks suffer carryover bias: error decays as `T^{-1/3}` rather than `T^{-1/2}`; burn-in periods can restore `log(T)^{1/2} T^{-1/2}` |
| `wen2024carryover` | Effectiveness of switchback designs "depends crucially on (i) the size of the carryover effect and (ii) the auto-correlations among reward errors over time"; findings are estimator-agnostic across RL estimators |
| `lin2025unifyingts` | Regression-based estimators in time-series experiments: OLS with a working model and transformed regressors consistently estimates treatment effects; HAC variance estimators are asymptotically *conservative* for the design-based variance; the design-based framework permits regression misspecification |
| `liu2026randswitchback` | A conditional randomisation test for no total treatment effect, built for few randomised blocks and persistent effects |
| `han2023popinterference` (*J. Econometrics*) | Population interference in panel experiments |
| `ham2026confidenceseq` (*Management Science*) | Design-based confidence sequences for sequential monitoring ("peeking") in panel experiments |
| `hu2026spectral`, `xiong2024switchback`, `missault2025switchback` | Random-duration switchbacks; data-driven empirical-Bayes switchback designs; multiple-unit switchbacks. Cached but **not characterised** here |
| `dempsey2025stableclt` | Stable CLTs for lag martingales; application to time-averaged effects in switchbacks (Theme 2) |

**Why it matters here.** A randomised assignment gives a benchmark whose meaning comes from the design, not from nuisance modelling. The November audit ranks this as the most productive addition: create a known assignment schedule, compare the same-period contrast with PLR under independent assignment and zero carryover, then introduce carryover and use a sustained-history contrast; compare PLR only when the imposed response model makes the targets coincide ([05-literature.md](../../audits/2026-11-19_time_series_dml/05-literature.md)).

## 3. Pillar B: DiD, staggered adoption and continuous treatments

| Paper | Contribution **[R]** |
|---|---|
| `santanna2020drdid` | Doubly robust ATT in DiD, consistent if *either* the propensity score or the outcome regression is correct; semiparametric efficiency bound for panel and repeated cross-sections |
| `callaway2021staggered` | Identification and inference with multiple periods, staggered timing, and parallel trends holding only conditionally on covariates |
| `sun2021eventstudy` | In TWFE leads/lags regressions with staggered timing, a coefficient "can be contaminated by effects from other periods" and "apparent pretrends can arise solely from treatment effects heterogeneity"; proposes a contamination-free estimator |
| `borusyak2024imputation` | Conventional regression estimators fail for staggered adoption without homogeneity; the efficient estimator takes an "imputation" form |
| `arkhangelsky2021sdid` | Synthetic DiD combining DiD and synthetic-control insights |
| `roth2023trendingdid` | Synthesis of recent DiD econometrics with practical recommendations |
| `zhang2025contdid` (*Econometrics J.*, [10.1093/ectj/utaf024](https://doi.org/10.1093/ectj/utaf024)) | Continuous DiD: ATT at any treatment intensity identified under conditional parallel trends; the conditional density of a continuous treatment is a hard nuisance; DML estimators with asymptotic normality, variance estimators, and uniform bands by multiplier bootstrap; Medicare PPS (1983) application |
| `haddad2024tvcontdid` | Time-varying continuous treatments across periods, allowing lagged treatment effects and conditioning on past treatment histories |
| `hatamyar2023mldid` | ML-DiD for time-varying CATT in staggered adoption |
| `bach2025didsens` | Sensitivity analysis for conditional parallel trends via Riesz representation |
| `huber2026didmediation`, `raaschou2026drivdid` | DiD with mediation; doubly robust *instrumented* DiD with an efficient influence function, staggered instrument exposure |
| `chang2020diddml`, `rambachan2023honestdid`, `dechaisemartin2020twfe` | **Not in this review's cache**; DOIs in [02_missing](../02_missing_papers_doi_list.md). (No arXiv preprint of `rambachan2023honestdid` was found; an arXiv ID entered in error was removed. See [04](../04_legacy_ledger_corrections.md).) |

Link to Theme 3: `shahn2022snmmparalleltrends` shows SNMMs are identified under a parallel-trends variant, so DiD and g-estimation share an identification route.

## 4. Pillar C: Double RL, longitudinal TMLE and relatives

| Paper | Contribution **[R]** |
|---|---|
| `kallus2020doublerl` | Efficiency limits of off-policy evaluation in MDPs; the DRL estimator "is efficient when both components are estimated at fourth-root rates and is also doubly robust when only one component is consistent" |
| `kallus2022cursehorizon` (*Operations Research*) | Breaking the curse of horizon with DRL (abstract not extracted) |
| `vanderlaan2025semiparametricdrl` | DRL for long-term causal inference when intertemporal overlap is weak; semiparametric restrictions on the infinite-horizon `Q`-function; target defined by weighted Bellman-residual minimisation so it "remains meaningful under misspecification" |
| `uehara2026opereview` (*Statistical Science*) | Review of off-policy evaluation: efficiency bounds, estimators, properties |
| `diaz2023lmtp` (*JASA*) | Longitudinal modified treatment policies: effects of "immediate practical relevance" for continuous or multi-valued treatments |
| `rytgaard2022cttmle` (*Annals of Statistics*) | Continuous-time TMLE for time-varying interventions at subject-specific times |
| `shirakawa2024ltmletransformer` | Deep LTMLE: transformer plus TMLE bias correction for dynamic policies |
| `ying2023proximallong` (*JRSS-B*) | Proximal causal inference for time-varying treatments when the sequential randomisation assumption fails because covariates are only proxies |
| `imbens2024longterm` (*JRSS-B*) | Combines short-term experiments with long-term observational data under *persistent* confounding |
| `wu2026panelmediation` | DML for mediation in panels with two-way fixed effects; history-specific direct, indirect and total effects under sequential conditional independence given unit effects |
| `vanderlaan2012ltmle` | Classic LTMLE; **not in this review's cache** |

## 5. Connection to this repository
- The November audit identifies three first comparisons: the Chapter 5 variance claim, a *randomised reference*, and a retail-panel stress test ([05-literature.md](../../audits/2026-11-19_time_series_dml/05-literature.md)). Pillar A supplies the randomised reference; Pillar B is the right comparator when one policy adopts at one date.
- None of these methods is implemented in `dml_ts`. The README and CLAUDE.md prohibit claiming CausalForestDML/BLP/policy-tree or production readiness; likewise, this review does **not** claim `dml_ts` implements DiD, switchback inference, or DRL.
- Pillar B's continuous-treatment DML (`zhang2025contdid`) is the one most directly related to this repo's PLR core: it replaces a constant-slope assumption with identified ATT at each intensity.

## 6. Open questions
1. Under switchback with carryover, does the PLR slope with lagged-treatment controls recover the design-based sustained-history contrast? (Hu–Wager's carryover-bias rates raise this question; no cached paper answers it for PLR.)
2. Can DML-estimated nuisances improve design-based variance (regression adjustment) without breaking randomisation validity?
3. For persistent confounding with a short experiment, would the Imbens–Kallus–Mao–Wang data-combination approach improve the repo's pricing application?
