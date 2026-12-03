# Theme 4: Causal Impulse Responses, Local Projections and Time-Series IV

**What this theme answers.** When does a regression coefficient on a time series have causal meaning, and which 2024–2026 results make it possible to estimate dynamic effects with machine-learned nuisances? Evidence convention: **[R]** read in a cached source, **[B]** background not re-verified here (see [Theme 2](02_single_series_dependent_dml.md) for the full convention).

## 1. Estimands first: what is an impulse response, causally?

| Framework | Paper | Core objects **[R]** | Key restriction |
|---|---|---|---|
| Direct potential outcome system | `rambachan2025causalts` (arXiv:1903.01637, revised 2025) | Assignment `W_t`; potential outcome `Y_t(w_{1:t})`; impulse causal effect `Y_{t+h}(w) − Y_{t+h}(w')`; *filtered treatment effect* conditional on the history | Non-anticipating potential outcomes; sequentially probabilistic assignment `0 < P(W_t = w | F_{t-1}) < 1` |
| Potential system | `carlson2026potentialsystem` (arXiv:2603.20394) | Data `D_t = (X_t, A_t, Y_t)`; sequential assignment mechanism `A_t = α_t(D_{1:t-1}, X_t, V_t)`; potential features and outcomes over assignment paths | Non-interference across time (`CP.1a`); features may act as confounders or instruments |

Both papers give conditions under which familiar *predictive* quantities (IRF, local projection, LP-IV) have nonparametric causal content. The practical message for a DML estimator: **state the intervention, the conditioning history, the horizon and the counterfactual future assignment policy before fitting** — forecast fit does not tell you which estimand you have.

## 2. How much do linear estimators assume?

- **Kolesár & Plagborg-Møller (`kolesar2025nonlinear`) [R]**: VARs and linear LPs onto *observed* shocks or proxies identify *weighted averages* of causal effects "regardless of the extent of nonlinearities". By contrast, identification that exploits heteroskedasticity or non-Gaussianity of latent shocks is "highly sensitive to departures from linearity".
- **Montiel Olea, Plagborg-Møller, Qian & Wolf (`montielolea2026lpdoublerobust`) [R]**: under local VAR misspecification the conventional LP interval keeps correct coverage even when the misspecification is detectable with probability approaching one, a "double robustness" property "analogous to that of popular partially linear regression estimators". The VAR interval has robust coverage "if, and only if" the lag length is so large that it is as wide as the LP interval.
- **Montiel Olea & Plagborg-Møller (`montielolea2021lpinference`)**: *Local Projection Inference is Simpler and More Robust Than You Think*, *Econometrica* ([10.3982/ECTA18756](https://doi.org/10.3982/ECTA18756)); LaTeX cached. Only the abstract's opening was read for this review, so the specific result is **[B]**.
- **Adamek, Smeekes & Wilms (`adamek2024hdlp`) [R]**: high-dimensional LPs via the desparsified lasso with the impulse-response parameter *unpenalised*; uniform asymptotic normality over sparse parameter sets (`thm:Inference`).

**Why this matters for DML.** The "double robustness" of LP is the same *partialling-out* logic as the PLR score. It supplies a time-series reason to expect the residualised-regression structure in `TemporalPLRDML` to be benign, while the Kolesár–Plagborg-Møller result warns that, with nonlinear effects, the scalar slope is a *weighted* average whose weights you do not choose.

## 3. DML estimators for dynamic effects

| Paper | Treatment / target | Dependence handling | Notable conditions **[R]** |
|---|---|---|---|
| `ballinari2025dmlirf` | Discrete treatments; horizon-`h` ATE | Temporal folds with omitted observations between estimation and inference samples | Time-invariant IRF (`ass:time_invariance`); CIA + SUTVA (`ass:identification`); weak stationarity + positive long-run variance (`ass:oracle`); nuisance risk decay (`ass:risk_decay`); a "richness" condition `E[Y_{t+h}|X_t, D_t, past Z] = E[Y_{t+h}|X_t, D_t]` (`ass:X_richness`) |
| `yu2026dynamicivts` | One-time intervention, horizon-specific response matrix, **with an instrument** | **Buffered block cross-fitting**; geometric β-mixing | Conditional IV exclusion and *aggregate residualised relevance* (`ass:iv`); `b_T → ∞`, `b_T/n_h → 0` (`ass:cross-fitting`); `σ_min(Ā_{h,T}) ≥ σ_A` (`ass:average-relevance`); linear response restriction (otherwise the IV estimand is "local or weighted", LATE-like) |
| `ciganovic2026dmltimeseries` | Scalar PLR, plus residualised LPs | Reverse cross-fitting | See Theme 2 |

- **Yu et al.** report non-asymptotic error bounds, asymptotic normality at each fixed horizon, and a way to verify nuisance-rate conditions from learner-specific prediction guarantees under dependence. Their application uses 468 months and 1,464 lagged FRED-MD controls: an instrumented monetary tightening lowers housing starts at medium horizons, with sensitivity checks **[R]**.
- **Ballinari & Wehrli** note IRF estimates are built from *out-of-sample* predictions, so fixed-effect and event dummies used in a linear benchmark are dropped **[R]**.

## 4. Semiparametric local projections without the orthogonal score
`goncalves2026semiparametriclp` (Dallas Fed WP 2616, [10.24149/wp2616](https://doi.org/10.24149/wp2616)) is cached as a PDF. Only its title page was read for this review; it is listed as relevant background but not characterised.

## 5. Applied anchors (mostly not in this review's cache)
Jordà (2005, `jorda2005lp`), Angrist–Jordà–Kuersteiner (2018, `angrist2018semiparametric`), Stock–Watson (2018, `stock2018identification`), Plagborg-Møller–Wolf (2021, `plagborgmoller2021lpvar`), Romer–Romer (`romer2004new`), Mertens–Ravn (`mertens2013dynamic`), McCracken–Ng FRED-MD (`mccracken2016fredmd`), Croushore–Stark real-time data (`croushore2001realtime`). **None is in this review's cache**; DOIs are in [02_missing_papers_doi_list.md](../02_missing_papers_doi_list.md). Statements about these papers in this review are **[B]**.

## 6. Connection to this repository
- `TemporalPLRDML` estimates a **scalar** PLR slope with lagged-treatment controls; it is *not* a horizon-`h` IRF estimator and *not* IV. The closest published object is Ballinari–Wehrli at horizon 0 with a homogeneous binary treatment, and Yu et al. when an instrument is available.
- Chapters 5, 7 and 8 should state the potential-system quantities of §1 explicitly. The November audit's plan is to compare a structurally exogenous shock with a treatment that responds to private demand information; forecast fit can stay high in both cases ([05-literature.md](../../audits/2026-11-19_time_series_dml/05-literature.md)).
- Suggested first experiment: horizon 0, exogenous homogeneous treatment, compare `TemporalPLRDML` to Ballinari–Wehrli; then add unmeasured confounding plus a valid instrument and compare to Yu et al., retaining first-stage diagnostics.

## 7. Open questions
1. Yu et al. need an *average* residualised first stage to be bounded away from zero. How should a practitioner diagnose weak-IV in a single series with high-dimensional controls?
2. Ballinari–Wehrli assume a time-invariant IRF. What does the estimator return under structural change, and does Tan et al.'s window-averaged target (Theme 2) give the right interpretation?
3. Kolesár–Plagborg-Møller show LP weights are not chosen by the analyst; can DML-based weighting recover a *policy-relevant* weighted average?
