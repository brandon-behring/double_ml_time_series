# Evidence Cards: Randomised Time-Series Designs, DiD with ML, Double RL / LTMLE

Each card records what was **read in the cached source** (abstract and, where noted, assumption text) and what was *not*. Theorem statements for most of these papers were **not** read for this review; cards therefore record estimands and headline claims, with quotes copied from the source. Synthesis: [Theme 7](../themes/07_bridges_experiments_did_drl.md).

---

## A. Randomised time-series and panel designs

### 1. `bojinov2019time` — Bojinov & Shephard
- **Source:** `bojinov2019time__1706.07840/cause20170718.tex` · [10.1080/01621459.2018.1527225](https://doi.org/10.1080/01621459.2018.1527225)
- "We define causal estimands for experiments on single time series, extending the potential outcome framework to dealing with temporal data … exact randomization based `p`-values for testing causal effects, without imposing stringent assumptions. We further derive a general central limit theorem that can be used to conduct conservative tests and build confidence intervals for causal effects."
- **Not read:** the CLT's conditions, the three generalisations listed at the end of the abstract.

### 2. `bojinov2021panel` — Bojinov, Rambachan & Shephard
- **Source:** `bojinov2021panel__2003.09915/PanelCausalityDraft-QESubmission-April2021-revised.tex` (2 `.tex`) · [10.3982/QE1744](https://doi.org/10.3982/QE1744)
- "we randomly assign units to different interventions, measuring their outcomes, and repeating the procedure in several periods … finite population dynamic causal effects that capture the relative effectiveness of alternative treatment paths … a nonparametric estimator that is unbiased over the randomization distribution and derive its finite population limiting distribution as either the sample size or the duration of the experiment increases."

### 3. `hu2022switchbackmixing` — Hu & Wager
- **Source:** `hu2022switchbackmixing__2209.00197/main.tex` · arXiv:2209.00197
- Switchbacks "are vulnerable to bias from temporal carryovers"; in Markovian systems mixing at a geometric rate "standard switchback designs suffer considerably from carryover bias: their estimation error decays as `T^{-1/3}` … whereas in the absence of carryovers a faster rate of `T^{-1/2}` would have been possible"; burn-in periods enable "errors that decay as `log(T)^{1/2} T^{-1/2}`".

### 4. `wen2024carryover` — Wen, Shi, Yang, Tang & Zhu
- **Source:** `wen2024carryover__2403.17285/ICML_accepted.tex` · arXiv:2403.17285
- The effectiveness of switchback designs "depends crucially on (i) the size of the carryover effect and (ii) the auto-correlations among reward errors over time"; the findings "are estimator-agnostic, i.e., they apply to most RL estimators"; a workflow for practitioners is provided.

### 5. `lin2025unifyingts` — Lin & Ding
- **Source:** `lin2025unifyingts__2510.22864/Time.tex` · arXiv:2510.22864
- Treatment effects "can be consistently estimated using ordinary least squares with an appropriately specified working model and transformed regressors"; the analysis allows "a diverging number of treatment effects simultaneously"; "asymptotically, the heteroskedasticity and autocorrelation consistent variance estimators provide conservative estimates of the true, design-based variances"; the design-based framework "allows for misspecification of the regression model".

### 6. `liu2026randswitchback` — Liu & Zhong
- **Source:** `liu2026randswitchback__2602.23257/paper.tex` · arXiv:2602.23257
- Conditional randomisation test for the null of no total treatment effect, addressing experiments with few randomised blocks and effects that persist after assignment changes (abstract is commented out in the LaTeX; read from the comment).

---

## B. DiD and ML

### 7. `santanna2020drdid` — Sant'Anna & Zhao
- **Source:** `santanna2020drdid__1812.01723/dr-did-joe-final.tex` · [10.1016/j.jeconom.2020.06.003](https://doi.org/10.1016/j.jeconom.2020.06.003)
- Doubly robust ATT estimators for DiD, "consistent if either (but not necessarily both) a propensity score or outcome regression working models are correctly specified"; "we also derive the semiparametric efficiency bound for the ATT in DID designs when either panel or repeated cross-section data are available".

### 8. `callaway2021staggered` — Callaway & Sant'Anna
- **Source:** `callaway2021staggered__1803.09015/Callaway_SantAnna_2020.tex` · [10.1016/j.jeconom.2020.12.001](https://doi.org/10.1016/j.jeconom.2020.12.001)
- DiD with "(i) multiple time periods, (ii) variation in treatment timing, and (iii) when the 'parallel trends assumption' holds potentially only after conditioning on observed covariates"; a family of causal parameters is identified "even if differences in observed characteristics create non-parallel outcome dynamics".

### 9. `sun2021eventstudy` — Sun & Abraham
- **Source:** `sun2021eventstudy__1804.05785/event_studies_paper.tex` (3 `.tex`) · [10.1016/j.jeconom.2020.09.006](https://doi.org/10.1016/j.jeconom.2020.09.006)
- With variation in treatment timing, "the coefficient on a given lead or lag can be contaminated by effects from other periods, and apparent pretrends can arise solely from treatment effects heterogeneity"; proposes "an alternative estimator that is free of contamination".

### 10. `borusyak2024imputation` — Borusyak, Jaravel & Spiess
- **Source:** `borusyak2024imputation__2108.12419/ms.tex` · [10.1093/restud/rdae007](https://doi.org/10.1093/restud/rdae007)
- "conventional regression-based estimators fail to provide unbiased estimates of relevant estimands absent strong restrictions on treatment-effect homogeneity"; the efficient estimator "takes an intuitive 'imputation' form when treatment-effect heterogeneity is unrestricted".

### 11. `zhang2025contdid` — Zhang
- **Source:** `zhang2025contdid__2408.10509/main.tex` · [10.1093/ectj/utaf024](https://doi.org/10.1093/ectj/utaf024)
- "the average treatment effect on the treated (ATT) at any level of treatment intensity is identified under a conditional parallel trends assumption"; estimating it requires "infinite-dimensional nuisance parameters, particularly the conditional density of the continuous treatment, which can introduce substantial bias"; DML estimators with asymptotic normality, consistent variance estimators and "uniform confidence bands based on a multiplier bootstrap"; application to the 1983 Medicare Prospective Payment System reform.

### 12. `haddad2024tvcontdid` — Haddad, Huber, Medina-Reyes & Zhang
- **Source:** `haddad2024tvcontdid__2410.21105/JASA-template.tex` · arXiv:2410.21105
- DiD for "time-varying continuous treatments across multiple periods", comparing "distinct non-zero treatment intensities"; identification via a conditional parallel-trends assumption "that accounts for observed covariates and past treatment histories"; allows lagged treatment effects.

### 13. `bach2025didsens` — Bach, Klaassen, Kueck, Mattes & Spindler
- **Source:** `bach2025didsens__2510.09064/main.tex` (14 `.tex`) · arXiv:2510.09064
- A sensitivity analysis for DiD that "assesses the robustness of DiD estimates to violations of this assumption due to unobservable confounders", where "this assumption" is the conditional parallel trends assumption of the preceding sentence; uses Riesz representation.

### 14. `raaschou2026drivdid` — Raaschou-Pedersen
- **Source:** `raaschou2026drivdid__2605.03699/main.tex` (19 `.tex`) · arXiv:2605.03699
- Local average treatment effect on the treated in instrumented DiD with covariates and staggered instrument exposure: derives the efficient influence function in panel and repeated-cross-section settings, for never-exposed and not-yet-exposed controls, and builds doubly robust estimators from it.

---

## C. Double RL, LTMLE and relatives

### 15. `kallus2020doublerl` — Kallus & Uehara
- **Source:** `kallus2020doublerl__1908.08526/DRL-MDP.tex` · arXiv:1908.08526 (JMLR version: no DOI recorded)
- "We consider for the first time the semiparametric efficiency limits of OPE in Markov decision processes (MDPs), where actions, rewards, and states are memoryless … DRL is efficient when both components are estimated at fourth-root rates and is also doubly robust when only one component is consistent."

### 16. `vanderlaan2025semiparametricdrl` — van der Laan, Hubbard, Tran, Kallus & Bibaut
- **Source:** `vanderlaan2025semiparametricdrl__2501.06926/main.tex` (4 `.tex`) · arXiv:2501.06926
- Fully nonparametric DRL "can be unstable when intertemporal overlap is weak and occupancy ratios are high-dimensional"; develops semiparametric DRL for continuous linear functionals of the infinite-horizon `Q`-function; "we define the estimand through weighted Bellman-residual minimization. The resulting projection target remains meaningful under misspecification and recovers the original functional under correct specification."

### 17. `diaz2023lmtp` — Díaz, Williams, Hoffman & Schenck
- **Source:** `diaz2023lmtp__2006.01366/paper_arxiv.tex` (3 `.tex`) · [10.1080/01621459.2021.1955691](https://doi.org/10.1080/01621459.2021.1955691)
- With continuous or multi-valued treatments, fixed-value counterfactuals "may be of little practical interest"; longitudinal modified treatment policies "yield effects of immediate practical relevance".

### 18. `ying2023proximallong` — Ying, Miao, Shi & Tchetgen Tchetgen
- **Source:** `ying2023proximallong__2109.07030/main.tex` (10 `.tex`) · [10.1093/jrsssb/qkad020](https://doi.org/10.1093/jrsssb/qkad020)
- The sequential randomisation assumption "is often criticized as it requires one to accurately measure all confounders"; the paper treats covariates as proxies (proximal framework) for joint effects of time-varying treatments.

### 19. `imbens2024longterm` — Imbens, Kallus, Mao & Wang
- **Source:** `imbens2024longterm__2202.07234/paper_arxiv_final.tex` (2 `.tex`) · [10.1093/jrsssb/qkae095](https://doi.org/10.1093/jrsssb/qkae095)
- Combines short-term experimental data with long-term observational data "subject to unobserved confounding"; targets *persistent* confounding.

### 20. `wu2026panelmediation` — Wu & Xiao
- **Source:** `wu2026panelmediation__2610.21339/arxiv.tex` · arXiv:2610.21339 (Oct 2026)
- DML for causal mediation in panels with two-way fixed effects; "history-specific direct, indirect, and total effects" identified "under a sequential conditional independence assumption given unit effects, allowing arbitrary time-invariant confounding".

---

**Cached but not characterised:** `hu2026spectral`, `xiong2024switchback`, `missault2025switchback`, `bojinov2023switchback`, `han2023popinterference`, `ham2026confidenceseq`, `arkhangelsky2021sdid`, `roth2023trendingdid`, `hatamyar2023mldid`, `huber2026didmediation`, `kallus2022cursehorizon`, `uehara2026opereview`, `rytgaard2022cttmle`, `shirakawa2024ltmletransformer`.
**Not in this review's cache:** `chang2020diddml`, `rambachan2023honestdid`, `dechaisemartin2020twfe`, `vanderlaan2012ltmle`.
