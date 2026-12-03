# Theme 3: Dynamic Treatment Regimes, Structural Nested Models and Recursive g-Estimation

Evidence convention (see [Theme 2](02_single_series_dependent_dml.md)): **[R]** read in a cached source; **[B]** background not re-verified here.

## 1. The estimand family

Dynamic treatment problems ask for the effect of a *sequence* of treatments when earlier treatments affect later covariates. Four modelling families appear in the corpus:

| Family | Idea | Representative papers |
|---|---|---|
| **Structural nested mean models (SNMM) / g-estimation** | Model period-specific "blip" effects `ψ_t`; peel effects off recursively | `lewis2021dynamic`, `vansteelandt2014snmm`, `ma2025deepblip`, `shahn2022snmmparalleltrends` |
| **Recursive Riesz / automatic debiasing of nested functionals** | Learn a Riesz representer per period instead of deriving each score by hand | `chernozhukov2022adml` |
| **Doubly robust sequential-ignorability estimators** | IPW/DR estimating equations over treatment histories | `bodory2022evaluating`, `bradic2024highdimdynamic`, `li2025adaptiveorth` |
| **Generative / neural counterfactual sequence models** | Predict potential-outcome distributions over time | `garriga2026orthogen`, `bica2020crn`, `melnychuk2022causaltransformer`, `li2020gnet`, `poulos2026dr_rnn` |

Foundational g-methods papers (`robins1986newapproach`, `robins2000marginal`, `murphy2003dtr`) and the epidemiology primer `naimi2017introduction` are classics; `robins1994estimation` (cached PDF) and `naimi2017introduction` (cached open-access PDF) were verified by reading their first page; the rest are **not in this review's cache** (see [02_missing_papers_doi_list.md](../02_missing_papers_doi_list.md)).

## 2. SNMM and g-estimation in the DML era

**Lewis & Syrgkanis (`lewis2021dynamic`, NeurIPS 2021; arXiv:2002.07285)** — a *Neyman-orthogonal, cross-fitted version of g-estimation*, applying to a general class of non-linear dynamic treatment models, SNMMs **[R]**, with ML controlling for high-dimensional confounders.
- Identification (`thm:id`): conditional moment restrictions for every `t ∈ {1..m}` of the form `E[ Ȳ_t − ψ_t' T_t − μ' B^{m−t} X_t | T_t, X_t ] = 0`, where `Ȳ_t` is the outcome with later effects removed. This is the *peeling* structure the repo implements.
- Finite-sample bound (`thm:mse`) assumes bounded variables and nuisance ranges and a minimum-eigenvalue condition `E[Cov(T_t, T_t | X_t)] ⪰ λ I` — the vector analogue of the requirement that treatment residual variation be bounded away from zero (this review's paraphrase, not a quotation).
- Asymptotic normality (`thm:normality`) over a sequence of bounded data-generating families.

**Vansteelandt & Joffe (`vansteelandt2014snmm`)** — review of SNMs and g-estimation and why they are under-used **[R]**.

**Shahn et al. (`shahn2022snmmparalleltrends`)** — SNMMs "previously only known to be nonparametrically identified under a no unobserved confounding assumption, are also identified under a modified version of the parallel trends assumption" used by time-varying DiD **[R]** (`standard_id`). This links Theme 3 to the DiD bridge in [Theme 7](07_bridges_experiments_did_drl.md).

**DeepBlip (`ma2025deepblip`)** — the first neural framework for SNMMs; sequential g-estimation "prevents end-to-end, gradient-based training", which DeepBlip overcomes **[R]**. Uses Robins (2004) blip-function identification (cited as Theorem 3.1).

**Battocchi et al. (`battocchi2021longterm`)** — long-term effects of novel treatments (EconML team); cached, not characterised here.

## 3. Automatic debiasing for dynamics

**Chernozhukov, Newey, Singh & Syrgkanis (`chernozhukov2022adml`)** **[R]**: many models have *recursive* identification formulas where both pre- and post-treatment covariates are needed (surrogates, dynamic DiD, time-varying regimes, mediation, evolving state variables in structural models).
- For each period `t` a Riesz representer `a_t(H_t)` with finite variance is assumed to exist (`assumption:existence`); a nonlinear version requires differentiability of the time-varying formula (`assumption:nonlinear-existence`) and yields an orthogonal moment (`theorem:nonlinear-orthogonality`).
- Practical value: the same recursion can be applied without hand-deriving the correction term in each period.

## 4. Doubly robust dynamic effects

- **Bradic, Ji & Zhang (`bradic2024highdimdynamic`, *Annals of Statistics*, [10.1214/24-AOS2352](https://doi.org/10.1214/24-AOS2352)) [R]**: two exposure times, `d ≫ N`; a new doubly robust representation for the *first-time conditional mean* (`thm:DR-mu`), combined with a standard DR identification of the dynamic treatment effect, with ℓ1-regularised linear and logistic nuisances (`thm:dr_theta`).
- **Bodory, Huber & Lafférs (`bodory2022evaluating`, *Econometrics Journal*, [10.1093/ectj/utac018](https://doi.org/10.1093/ectj/utac018))**: weighted dynamic treatment effects by DML under sequential ignorability. The cached LaTeX has no abstract environment, so the specific estimator is **[B]**.
- **Li, Resa & Zubizarreta (`li2025adaptiveorth`) [R, partial]**: weighting-based estimator for time-varying treatments; theory conditions on weight balance and a regularly-varying tail for the propensity near zero (`thin`). Abstract not machine-readable in the cached file.

## 5. Neural sequence models (context only)
`garriga2026orthogen` (generative recursive g-computation for conditional distributional potential outcomes), `bica2020crn`, `melnychuk2022causaltransformer`, `li2020gnet`, `poulos2026dr_rnn` (doubly robust, recurrent nets, multivalued regimes). **[R]** only for `garriga2026orthogen` (recursive g-computation identification `prop:recursive-gcomp-identification`). These deliver predictions of counterfactual trajectories, not the orthogonal inference this repo provides.

## 6. Connection to this repository

- `DynamicGEstimationDML` is the **constant-blip linear SNMM** version of Lewis–Syrgkanis: recursive peeling for period-specific `θ_1..θ_m`, panel and single-series, with a joint coupled-stage sandwich variance and a gated EconML `DynamicDML` cross-check ([CLAUDE.md](../../../CLAUDE.md), [CURRENT_STATUS.md](../../CURRENT_STATUS.md)). Heterogeneous `θ_t(X)` is explicit **future work**.
- `TemporalPLRDML` is **not** this estimator. It estimates a single scalar with lagged-treatment controls.
- Gaps the literature points to: (i) heterogeneous blips would invoke Nie–Wager/Foster–Syrgkanis ([Theme 1](01_foundations_orthogonality_riesz.md)); (ii) a nested-Riesz (AutoDML) alternative would remove hand-derived scores; (iii) identification under parallel trends (`shahn2022snmmparalleltrends`) would extend the design space beyond sequential ignorability.
- The repo's November audit asks for joint covariance and coordinate-specific coverage when claiming several periods ([05-literature.md](../../audits/2026-11-19_time_series_dml/05-literature.md)); Lewis–Syrgkanis' joint asymptotic normality (`thm:normality`) is the right theoretical anchor.

## 7. Open questions
1. How sensitive is recursive peeling to *misspecified* later-period nuisance fits? Errors compound through `B^{m−t}`-type terms.
2. Does a nested-Riesz estimator beat hand-derived scores in finite samples when `m ≥ 3`?
3. Shahn et al. relax ignorability to a parallel-trends variant; does DML-based SNMM estimation retain orthogonality under that identification?
