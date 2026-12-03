# Theme 6: Temporal Cross-Fitting Geometry and Dependence-Robust Inference

Evidence convention (see [Theme 2](02_single_series_dependent_dml.md)): **[R]** read in a cached source; **[B]** background, not re-verified here. Two layers matter for a time-series DML estimate: (i) **how the sample is split** to fit nuisances, and (ii) **how the variance of the final score average is estimated**. They interact: a split that leaves residual dependence between folds changes what the HAC estimator must absorb.

## 1. Splitting geometries

| Geometry | Source | Rule | Status in corpus |
|---|---|---|---|
| `h`-block CV | `burman1994hblock` | Remove `h` observations either side of each validation point | **Not in this review's cache** (DOI in [02_missing](../02_missing_papers_doi_list.md)); **[B]** |
| `hv`-block CV | `racine2000hvblock`; correction `zheng2019hvblockbibd` | `h`-block plus a validation block of `2v+1` | Racine: not in this review's cache. Zheng **[R]**: the note "corrects a mistake" in Racine (2000): Racine implied consistency in Shao's sense by speculating `hv` is a balanced incomplete block design, which "is not the case", so "the theoretical consistency of `hv` remains an open question" |
| Blocked CV for AR prediction | `bergmeir2018note`, `bergmeir2012cv` | **[B]** from titles: whether standard CV is valid for autoregressive prediction vs. blocked/out-of-sample variants | 2012 paper cached (first page read); 2018 note: not in this review's cache |
| Purged / embargoed walk-forward | `deprado2018advances` | **[B]** Purge training labels overlapping the test window, add an embargo | Book not in this review's cache (see [04](../04_legacy_ledger_corrections.md) §3); implemented in `temporalcv` |
| Buffered block cross-fitting | `yu2026dynamicivts`, `ballinari2025dmlirf`, `semenova2023orthoml` | Omit observations between estimation and inference samples | **[R]**, [Theme 2](02_single_series_dependent_dml.md) |
| Reverse cross-fitting | `ciganovic2026dmltimeseries` | Adjacent blocks; auxiliary = the larger side of the series outside the block; no buffers | **[R]** |
| Multiway cross-fitting | `chiang2022multiwaydml` | Split along each clustering dimension | **[R]**: "novel multiway cross fitting algorithm" with a multiway cluster-robust standard error |
| Optimised fold design | `gradina2026folddesign` | Balanced maximum cut | **[R]** |

**Implication.** No cached source proves that a *particular* gap width is correct for DML. Buffer rules are asymptotic (`b_T → ∞`, `b_T/n → 0` in Yu et al.); finite-sample tuning is an open problem the repo should treat as an experiment, not a default.

## 2. Variance estimation regimes

| Method | Source | What the cached text says |
|---|---|---|
| Newey–West HAC | `newey1987simple` | Cached PDF, identity verified; title: "A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix" **[R]** |
| Optimal bandwidth | `newey1994automatic`, `andrews1991hac` | `newey1994automatic` cached as a scanned PDF (no text layer); Andrews (1991) cached and identified by its title page **[R]**. The Andrews–Monahan (1992) paper is **not in this review's cache**. |
| Fixed-`b` asymptotics | `kiefer2005newasym` | **[R]** bandwidth modelled "as a fixed proportion of the sample size", giving a distribution theory that "explicitly captures the choice of bandwidth and kernel"; "smaller bandwidths lead to tests with higher power but greater size distortions"; the cached copy is the CAE Working Paper #05-08, not the journal version |
| HAR practice rules | `lazarus2018har` | **[R]** larger-than-usual truncation plus Kiefer–Vogelsang fixed-`b` critical values "can substantially reduce size distortions, at only a modest cost in (size-adjusted) power"; if Newey–West is used, recommend truncation `S = 1.3 T^{1/2}` with (nonstandard) fixed-`b` critical values; for single restrictions, the equal-weighted cosine (EWC) test |
| Strong persistence | `mueller2014hac` | **[R]** HAC "perform[s] poorly in small samples under pronounced autocorrelations"; derives tests valid when long-run behaviour is approximated by a stationary Gaussian AR(1) with coefficient arbitrarily close to one |
| Panel HAR | `driscoll1998consistent`, `vogelsang2012panelhar` | Not in this review's cache; **[B]** |
| Multiway clustering | `chiang2022multiwaydml` | **[R]** multiway cluster-robust SE; applied to demand data, giving larger two-way cluster-robust standard errors for the price coefficient than non-robust ones |
| Lag-martingale CLT | `dempsey2025stableclt` | **[R]** stable CLTs for arrays whose terms are mean-zero given a lagged filtration |

## 3. Stationarity diagnostics
`said1984adf` (augmented Dickey–Fuller, cached, identity verified), `dickey1979distribution`, `phillips1988testing`, `kwiatkowski1992kpss` (the last three are not in this review's cache). In this repo stationarity diagnostics are *warnings, not gates*, and were retired to `temporalcv` ([CURRENT_STATUS.md](../../CURRENT_STATUS.md)).

## 4. Connection to this repository
- `TemporalPLRDML` uses forward-only temporal CV with a `gap` and HAC standard errors via `temporalcv.newey_west_se`; `PurgedWalkForward` is used with `embargo_pct=0`; temporalcv 2.2.0 fixed a `CombinatorialPurgedCV` embargo-leakage bug and deprecated `PurgedKFold(shuffle=True)`, and the move onto that release is reported **golden-neutral** for `dml_ts` ([CHANGELOG.md](../../../CHANGELOG.md), which holds the two changes; [CURRENT_STATUS.md](../../CURRENT_STATUS.md)).
- The November audit's first proposed experiment is exactly the Müller / Lazarus question: with independent AR(1) treatment residuals and outcome errors of coefficients `a`, `b` and zero treatment lags, the oracle score has lag-`k` autocorrelation `(ab)^k` and long-run variance multiplier `(1+ab)/(1−ab)`; compare bandwidth zero, the implemented automatic bandwidth, and a fixed grid on identical scores ([05-literature.md](../../audits/2026-11-19_time_series_dml/05-literature.md)). The audit also reports that holding each forward fit fixed, the HAC adjustment changed coverage from 89.5% to 88.5% for the chapter example and from 60.5% to 89.0% for persistent influence scores, in 200 draws ([audit README](../../audits/2026-11-19_time_series_dml/README.md); [04-reproducibility.md](../../audits/2026-11-19_time_series_dml/04-reproducibility.md)). A later run of a persistent-score design with 500 draws (30 November 2026) found 62.6% at lag zero and 84.8% with HAC: the HAC interval gains coverage and still falls short of the nominal rate ([property tests and falsification](../../audits/2026-11-19_time_series_dml/10-property-tests-and-falsification.md)).
- The Lazarus et al. rule `S = 1.3 T^{1/2}` with fixed-`b` critical values is a **concrete candidate default to benchmark** against the repo's automatic bandwidth. It is a recommendation for t-tests in time-series regression, not a proven rule for DML scores; whether it transfers is an empirical question.

## 5. Open questions
1. With a buffer, is the *remaining* dependence in the score still well-approximated by HAC, or should the bandwidth shrink with the buffer?
2. Does the Zheng (2019) correction matter for model *selection* of nuisance learners in `dml_ts`, or only for Racine's consistency claim?
3. Fixed-`b` critical values are derived for t-tests in linear regression. Do they remain accurate for an average of cross-fitted scores?
