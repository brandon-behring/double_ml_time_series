# Missing Papers & DOI Acquisition Registry (December 2026)

This registry identifies every in-scope paper and book in the 177-work Temporal DML literature review that is **missing from this review's cache** after reconciling against:
- [description of the local library removed]
- Live open-access raw LaTeX (`arxiv.org/src/`) and open-access PDF endpoints

Every DOI listed below was re-checked for resolution and title against the Crossref API on 3 December 2026; one was wrong and is corrected (see [ERRATA](ERRATA.md)). (`registries/missing_papers_dois.csv` contains the identical machine-readable spreadsheet for batch Zotero/library import).

## Summary Counts

| Bucket | Count | Meaning |
|---|---:|---|
| **Part A — Not in This Review's Cache (Papers)** | **37** | Articles and chapters with no PDF and no LaTeX in this review's cache. The first version said "anywhere on this computer", which was false: 21 of the 37 are cached by the other review of the same day, 4 of them from copies held before either review (listed in [ERRATA](ERRATA.md)) |
| **Part B — Preprint Cached, Published VoR Missing** | **49** | Full text **cached** as raw arXiv LaTeX or preprint PDF in `raw_papers/`; the DOI of the published version is listed for the final typeset Version of Record |
| **Part C — Missing Reference Books** | **4** | Core textbooks not in this review's cache |

---

## Part A — Papers with no full-text copy in this review's cache

| Priority | Bibkey | Year | Authors | Title | Venue | DOI | Theme |
|---|---|---:|---|---|---|---|---|
| `high` | `newey1994asymptotic` | 1994 | Newey, Whitney K. | The Asymptotic Variance of Semiparametric Estimators | Econometrica | [10.2307/2951752](https://doi.org/10.2307/2951752) | `T1_foundations` |
| `high` | `robinson1988rootn` | 1988 | Robinson, P. M. | Root-N-Consistent Semiparametric Regression | Econometrica | [10.2307/1912705](https://doi.org/10.2307/1912705) | `T1_foundations` |
| `high` | `robins2000marginal` | 2000 | Robins, James M.; Hernán, Miguel Ángel; Brumback, Babette | Marginal Structural Models and Causal Inference in Epidemiology | Epidemiology | [10.1097/00001648-200009000-00011](https://doi.org/10.1097/00001648-200009000-00011) | `T3_dynamic_snmm` |
| `high` | `robins1986newapproach` | 1986 | Robins, James | A new approach to causal inference in mortality studies with a sustained exposure period—application to control of the healthy worker survivor effect | Mathematical Modelling | [10.1016/0270-0255(86)90088-6](https://doi.org/10.1016/0270-0255(86)90088-6) | `T3_dynamic_snmm` |
| `high` | `plagborgmoller2021lpvar` | 2021 | Plagborg-Møller, Mikkel; Wolf, Christian K. | Local Projections and VARs Estimate the Same Impulse Responses | Econometrica | [10.3982/ECTA17813](https://doi.org/10.3982/ECTA17813) | `T4_irf_lp_iv` |
| `high` | `angrist2018semiparametric` | 2018 | Angrist, Joshua D.; Jordà, Òscar; Kuersteiner, Guido M. | Semiparametric Estimates of Monetary Policy Effects: String Theory Revisited | Journal of Business & Economic Statistics | [10.1080/07350015.2016.1204919](https://doi.org/10.1080/07350015.2016.1204919) | `T4_irf_lp_iv` |
| `high` | `stock2018identification` | 2018 | Stock, James H.; Watson, Mark W. | Identification and Estimation of Dynamic Causal Effects in Macroeconomics Using External Instruments | The Economic Journal | [10.1111/ecoj.12593](https://doi.org/10.1111/ecoj.12593) | `T4_irf_lp_iv` |
| `high` | `jorda2005lp` | 2005 | Jordà, Òscar | Estimation and Inference of Impulse Responses by Local Projections | American Economic Review | [10.1257/0002828053828518](https://doi.org/10.1257/0002828053828518) | `T4_irf_lp_iv` |
| `high` | `bergmeir2018note` | 2018 | Bergmeir, Christoph; Hyndman, Rob J.; Koo, Bonsoo | A note on the validity of cross-validation for evaluating autoregressive time series prediction | Computational Statistics & Data Analysis | [10.1016/j.csda.2017.11.003](https://doi.org/10.1016/j.csda.2017.11.003) | `T6_cv_hac_inference` |
| `high` | `racine2000hvblock` | 2000 | Racine, Jeff | Consistent cross-validatory model-selection for dependent data: hv-block cross-validation | Journal of Econometrics | [10.1016/S0304-4076(00)00030-0](https://doi.org/10.1016/S0304-4076(00)00030-0) | `T6_cv_hac_inference` |
| `high` | `driscoll1998consistent` | 1998 | Driscoll, John C.; Kraay, Aart C. | Consistent Covariance Matrix Estimation with Spatially Dependent Panel Data | Review of Economics and Statistics | [10.1162/003465398557825](https://doi.org/10.1162/003465398557825) | `T6_cv_hac_inference` |
| `high` | `chang2020diddml` | 2020 | Chang, Neng-Chieh | Double/debiased machine learning for difference-in-differences models | The Econometrics Journal | [10.1093/ectj/utaa001](https://doi.org/10.1093/ectj/utaa001) | `T7_bridges_exp_did_drl` |
| `high` | `vanderlaan2012ltmle` | 2012 | van der Laan, Mark J.; Gruber, Susan | Targeted Minimum Loss Based Estimation of Causal Effects of Multiple Time Point Interventions | The International Journal of Biostatistics | [10.1515/1557-4679.1370](https://doi.org/10.1515/1557-4679.1370) | `T7_bridges_exp_did_drl` |
| `medium` | `newey1990semiparametric` | 1990 | Newey, Whitney K. | Semiparametric Efficiency Bounds | Journal of Applied Econometrics | [10.1002/jae.3950050202](https://doi.org/10.1002/jae.3950050202) | `T1_foundations` |
| `medium` | `murphy2003dtr` | 2003 | Murphy, S. A. | Optimal dynamic treatment regimes | Journal of the Royal Statistical Society Series B: Statistical Methodology | [10.1111/1467-9868.00389](https://doi.org/10.1111/1467-9868.00389) | `T3_dynamic_snmm` |
| `medium` | `imai2021twfe` | 2021 | Imai, Kosuke; Kim, In Song | On the Use of Two-Way Fixed Effects Regression Models for Causal Inference with Panel Data | Political Analysis | [10.1017/pan.2020.33](https://doi.org/10.1017/pan.2020.33) | `T5_panel_dml` |
| `medium` | `imai2019fixedeffects` | 2019 | Imai, Kosuke; Kim, In Song | When Should We Use Unit Fixed Effects Regression Models for Causal Inference with Longitudinal Data? | American Journal of Political Science | [10.1111/ajps.12417](https://doi.org/10.1111/ajps.12417) | `T5_panel_dml` |
| `medium` | `vogelsang2012panelhar` | 2012 | Vogelsang, Timothy J. | Heteroskedasticity, autocorrelation, and spatial correlation robust inference in linear panel models with fixed-effects | Journal of Econometrics | [10.1016/j.jeconom.2011.10.001](https://doi.org/10.1016/j.jeconom.2011.10.001) | `T6_cv_hac_inference` |
| `medium` | `sun2008optimal` | 2008 | Sun, Yixiao; Phillips, Peter C. B.; Jin, Sainan | Optimal Bandwidth Selection in Heteroskedasticity-Autocorrelation Robust Testing | Econometrica | [10.1111/j.0012-9682.2008.00822.x](https://doi.org/10.1111/j.0012-9682.2008.00822.x) | `T6_cv_hac_inference` |
| `medium` | `kiefer2002bartlett` | 2002 | Kiefer, Nicholas M.; Vogelsang, Timothy J. | Heteroskedasticity-Autocorrelation Robust Standard Errors Using the Bartlett Kernel without Truncation | Econometrica | [10.1111/1468-0262.00366](https://doi.org/10.1111/1468-0262.00366) | `T6_cv_hac_inference` |
| `medium` | `burman1994hblock` | 1994 | Burman, Prabir; Chow, Edmond; Nolan, Deborah | A cross-validatory method for dependent data | Biometrika | [10.1093/biomet/81.2.351](https://doi.org/10.1093/biomet/81.2.351) | `T6_cv_hac_inference` |
| `medium` | `andrews1992improved` | 1992 | Andrews, Donald W. K.; Monahan, J. Christopher | An Improved Heteroskedasticity and Autocorrelation Consistent Covariance Matrix Estimator | Econometrica | [10.2307/2951574](https://doi.org/10.2307/2951574) | `T6_cv_hac_inference` |
| `medium` | `rambachan2023honestdid` | 2023 | Rambachan, Ashesh; Roth, Jonathan | A More Credible Approach to Parallel Trends | Review of Economic Studies | [10.1093/restud/rdad018](https://doi.org/10.1093/restud/rdad018) | `T7_bridges_exp_did_drl` |
| `medium` | `dechaisemartin2020twfe` | 2020 | de Chaisemartin, Clément; D'Haultfœuille, Xavier | Two-Way Fixed Effects Estimators with Heterogeneous Treatment Effects | American Economic Review | [10.1257/aer.20181169](https://doi.org/10.1257/aer.20181169) | `T7_bridges_exp_did_drl` |
| `medium` | `cinelli2020omitted` | 2020 | Cinelli, Carlos; Hazlett, Chad | Making Sense of Sensitivity: Extending Omitted Variable Bias | Journal of the Royal Statistical Society Series B: Statistical Methodology | [10.1111/rssb.12348](https://doi.org/10.1111/rssb.12348) | `T8_software_sensitivity` |
| `reference` | `lovell1963seasonal` | 1963 | Lovell, Michael C. | Seasonal Adjustment of Economic Time Series and Multiple Regression Analysis | Journal of the American Statistical Association | [10.1080/01621459.1963.10480682](https://doi.org/10.1080/01621459.1963.10480682) | `T1_foundations` |
| `reference` | `neyman1959optimal` | 1959 | Neyman, Jerzy | Optimal Asymptotic Tests of Composite Statistical Hypotheses | Probability and Statistics: The Harald Cramér Volume (Almqvist & Wiksell, pp. 213-234) | *(No Crossref DOI — 1959 Cramér volume chapter)* | `T1_foundations` |
| `reference` | `frisch1933partial` | 1933 | Frisch, Ragnar; Waugh, Frederick V. | Partial Time Regressions as Compared with Individual Trends | Econometrica | [10.2307/1907330](https://doi.org/10.2307/1907330) | `T1_foundations` |
| `reference` | `mccracken2016fredmd` | 2016 | McCracken, Michael W.; Ng, Serena | FRED-MD: A Monthly Database for Macroeconomic Research | Journal of Business & Economic Statistics | [10.1080/07350015.2015.1086655](https://doi.org/10.1080/07350015.2015.1086655) | `T4_irf_lp_iv` |
| `reference` | `mertens2013dynamic` | 2013 | Mertens, Karel; Ravn, Morten O. | The Dynamic Effects of Personal and Corporate Income Tax Changes in the United States | American Economic Review | [10.1257/aer.103.4.1212](https://doi.org/10.1257/aer.103.4.1212) | `T4_irf_lp_iv` |
| `reference` | `romer2004new` | 2004 | Romer, Christina D.; Romer, David H. | A New Measure of Monetary Shocks: Derivation and Implications | American Economic Review | [10.1257/0002828042002651](https://doi.org/10.1257/0002828042002651) | `T4_irf_lp_iv` |
| `reference` | `croushore2001realtime` | 2001 | Croushore, Dean; Stark, Tom | A real-time data set for macroeconomists | Journal of Econometrics | [10.1016/S0304-4076(01)00072-0](https://doi.org/10.1016/S0304-4076(01)00072-0) | `T4_irf_lp_iv` |
| `reference` | `angrist2000whiting` | 2000 | Angrist, Joshua D.; Graddy, Kathryn; Imbens, Guido W. | The Interpretation of Instrumental Variables Estimators in Simultaneous Equations Models with an Application to the Demand for Fish | Review of Economic Studies | [10.1111/1467-937X.00141](https://doi.org/10.1111/1467-937X.00141) | `T4_irf_lp_iv` |
| `reference` | `kwiatkowski1992kpss` | 1992 | Kwiatkowski, Denis; Phillips, Peter C. B.; Schmidt, Peter; Shin, Yongcheol | Testing the null hypothesis of stationarity against the alternative of a unit root | Journal of Econometrics | [10.1016/0304-4076(92)90104-Y](https://doi.org/10.1016/0304-4076(92)90104-Y) | `T6_cv_hac_inference` |
| `reference` | `phillips1988testing` | 1988 | Phillips, Peter C. B.; Perron, Pierre | Testing for a unit root in time series regression | Biometrika | [10.1093/biomet/75.2.335](https://doi.org/10.1093/biomet/75.2.335) | `T6_cv_hac_inference` |
| `reference` | `dickey1979distribution` | 1979 | Dickey, David A.; Fuller, Wayne A. | Distribution of the Estimators for Autoregressive Time Series with a Unit Root | Journal of the American Statistical Association | [10.1080/01621459.1979.10482531](https://doi.org/10.1080/01621459.1979.10482531) | `T6_cv_hac_inference` |
| `reference` | `vanderweele2017evalue` | 2017 | VanderWeele, Tyler J.; Ding, Peng | Sensitivity Analysis in Observational Research: Introducing the E-Value | Annals of Internal Medicine | [10.7326/M16-2607](https://doi.org/10.7326/M16-2607) | `T8_software_sensitivity` |

### Copy-Paste Plain DOI List (Part A — Ready for Institutional Resolver / Zotero)

```text
10.2307/2951752  # newey1994asymptotic (1994)
10.2307/1912705  # robinson1988rootn (1988)
10.1097/00001648-200009000-00011  # robins2000marginal (2000)
10.1016/0270-0255(86)90088-6  # robins1986newapproach (1986)
10.3982/ECTA17813  # plagborgmoller2021lpvar (2021)
10.1080/07350015.2016.1204919  # angrist2018semiparametric (2018)
10.1111/ecoj.12593  # stock2018identification (2018)
10.1257/0002828053828518  # jorda2005lp (2005)
10.1016/j.csda.2017.11.003  # bergmeir2018note (2018)
10.1016/S0304-4076(00)00030-0  # racine2000hvblock (2000)
10.1162/003465398557825  # driscoll1998consistent (1998)
10.1093/ectj/utaa001  # chang2020diddml (2020)
10.1515/1557-4679.1370  # vanderlaan2012ltmle (2012)
10.1002/jae.3950050202  # newey1990semiparametric (1990)
10.1111/1467-9868.00389  # murphy2003dtr (2003)
10.1017/pan.2020.33  # imai2021twfe (2021)
10.1111/ajps.12417  # imai2019fixedeffects (2019)
10.1016/j.jeconom.2011.10.001  # vogelsang2012panelhar (2012)
10.1111/j.0012-9682.2008.00822.x  # sun2008optimal (2008)
10.1111/1468-0262.00366  # kiefer2002bartlett (2002)
10.1093/biomet/81.2.351  # burman1994hblock (1994)
10.2307/2951574  # andrews1992improved (1992)
10.1093/restud/rdad018  # rambachan2023honestdid (2023)
10.1257/aer.20181169  # dechaisemartin2020twfe (2020)
10.1111/rssb.12348  # cinelli2020omitted (2020)
10.1080/01621459.1963.10480682  # lovell1963seasonal (1963)
10.2307/1907330  # frisch1933partial (1933)
10.1080/07350015.2015.1086655  # mccracken2016fredmd (2016)
10.1257/aer.103.4.1212  # mertens2013dynamic (2013)
10.1257/0002828042002651  # romer2004new (2004)
10.1016/S0304-4076(01)00072-0  # croushore2001realtime (2001)
10.1111/1467-937X.00141  # angrist2000whiting (2000)
10.1016/0304-4076(92)90104-Y  # kwiatkowski1992kpss (1992)
10.1093/biomet/75.2.335  # phillips1988testing (1988)
10.1080/01621459.1979.10482531  # dickey1979distribution (1979)
10.7326/M16-2607  # vanderweele2017evalue (2017)
```

---

## Part B — Preprint Cached Locally, Published Journal Version-of-Record (VoR) DOI

The cache holds the complete text of every paper below in `raw_papers/latex/` (raw `.tex`) or `raw_papers/pdf/`, as a preprint or working paper. The DOIs are for the final published pagination and for edits made after acceptance.

| Priority | Bibkey | Year | Authors | Title | Journal | Published VoR DOI | Local Cache |
|---|---|---:|---|---|---|---|---|
| `high` | `ahrens2026introduction` | 2026 | Ahrens, Achim; Chernozhukov, Victor; Hansen, Christian; Kozbur, Damian; Schaffer, Mark; Wiemann, Thomas | An Introduction to Double/Debiased Machine Learning | Journal of Economic Literature | [10.1257/jel.20261758](https://doi.org/10.1257/jel.20261758) | `latex` (`arXiv:2504.08324`) |
| `high` | `foster2023orthogonal` | 2023 | Foster, Dylan J.; Syrgkanis, Vasilis | Orthogonal Statistical Learning | The Annals of Statistics | [10.1214/23-AOS2258](https://doi.org/10.1214/23-AOS2258) | `latex` (`arXiv:1901.09036`) |
| `high` | `chernozhukov2022locally` | 2022 | Chernozhukov, Victor; Escanciano, Juan Carlos; Ichimura, Hidehiko; Newey, Whitney K.; Robins, James M. | Locally Robust Semiparametric Estimation | Econometrica | [10.3982/ECTA16294](https://doi.org/10.3982/ECTA16294) | `latex` (`arXiv:1608.00033`) |
| `high` | `chernozhukov2022automatic` | 2022 | Chernozhukov, Victor; Newey, Whitney K; Singh, Rahul | Automatic Debiased Machine Learning of Causal and Structural Effects | Econometrica | [10.3982/ECTA18515](https://doi.org/10.3982/ECTA18515) | `latex` (`arXiv:1809.05224`) |
| `high` | `chernozhukov2018double` | 2018 | Chernozhukov, Victor; Chetverikov, Denis; Demirer, Mert; Duflo, Esther; Hansen, Christian; Newey, Whitney; Robins, James | Double/debiased machine learning for treatment and structural parameters | The Econometrics Journal | [10.1111/ectj.12097](https://doi.org/10.1111/ectj.12097) | `latex` (`arXiv:1608.00060`) |
| `high` | `belloni2014inference` | 2014 | Belloni, Alexandre; Chernozhukov, Victor; Hansen, Christian | Inference on Treatment Effects after Selection among High-Dimensional Controls | The Review of Economic Studies | [10.1093/restud/rdt044](https://doi.org/10.1093/restud/rdt044) | `latex` (`arXiv:1201.0224`) |
| `high` | `ciganovic2026dmltimeseries` | 2026 | Ciganovic, Milos; D'Amario, Federico; Tancioni, Massimiliano | Double Machine Learning for Time Series | The Econometrics Journal | [10.1093/ectj/utag019](https://doi.org/10.1093/ectj/utag019) | `latex` (`arXiv:2603.10999`) |
| `high` | `bradic2024highdimdynamic` | 2024 | Bradic, Jelena; Ji, Weijie; Zhang, Yuqian | High-dimensional inference for dynamic treatment effects | The Annals of Statistics | [10.1214/24-AOS2352](https://doi.org/10.1214/24-AOS2352) | `latex` (`arXiv:2110.04924`) |
| `high` | `bodory2022evaluating` | 2022 | Bodory, Hugo; Huber, Martin; Lafférs, Lukáš | Evaluating (weighted) dynamic treatment effects by double machine learning | The Econometrics Journal | [10.1093/ectj/utac018](https://doi.org/10.1093/ectj/utac018) | `latex` (`arXiv:2012.00370`) |
| `high` | `vansteelandt2014snmm` | 2014 | Vansteelandt, Stijn; Joffe, Marshall | Structural Nested Models and G-estimation: The Partially Realized Promise | Statistical Science | [10.1214/14-STS493](https://doi.org/10.1214/14-STS493) | `latex` (`arXiv:1503.01589`) |
| `high` | `adamek2024hdlp` | 2024 | Adamek, Robert; Smeekes, Stephan; Wilms, Ines | Local Projection Inference in High Dimensions | The Econometrics Journal | [10.1093/ectj/utae012](https://doi.org/10.1093/ectj/utae012) | `latex` (`arXiv:2209.03218`) |
| `high` | `montielolea2021lpinference` | 2021 | Montiel Olea, José Luis; Plagborg-Møller, Mikkel | Local Projection Inference is Simpler and More Robust Than You Think | Econometrica | [10.3982/ECTA18756](https://doi.org/10.3982/ECTA18756) | `latex` (`arXiv:2007.13888`) |
| `high` | `clarke2025dmlpanel` | 2026 | Clarke, Paul S.; Polselli, Annalivia | Double machine learning for static panel models with fixed effects | Econometrics Journal | [10.1093/ectj/utaf011](https://doi.org/10.1093/ectj/utaf011) | `latex` (`arXiv:2312.08174`) |
| `high` | `arkhangelsky2024survey` | 2024 | Arkhangelsky, Dmitry; Imbens, Guido | Causal Models for Longitudinal and Panel Data: A Survey | The Econometrics Journal | [10.1093/ectj/utae014](https://doi.org/10.1093/ectj/utae014) | `latex` (`arXiv:2311.15458`) |
| `high` | `semenova2023orthoml` | 2023 | Semenova, Vira; Goldman, Matt; Chernozhukov, Victor; Taddy, Matt | Inference on heterogeneous treatment effects in high-dimensional dynamic panels under weak dependence | Quantitative Economics | [10.3982/QE1670](https://doi.org/10.3982/QE1670) | `latex` (`arXiv:1712.09988`) |
| `high` | `emmenegger2023mixed` | 2023 | Emmenegger, Corinne; Bühlmann, Peter | Double machine learning for partially linear mixed-effects models with repeated measurements | Scandinavian Journal of Statistics | [10.1111/sjos.12639](https://doi.org/10.1111/sjos.12639) | `latex` (`arXiv:2108.13657`) |
| `high` | `belloni2016highdimpanel` | 2016 | Belloni, Alexandre; Chernozhukov, Victor; Hansen, Christian; Kozbur, Damian | Inference in High-Dimensional Panel Models With an Application to Gun Control | Journal of Business & Economic Statistics | [10.1080/07350015.2015.1102733](https://doi.org/10.1080/07350015.2015.1102733) | `latex` (`arXiv:1411.6507`) |
| `high` | `chiang2022multiwaydml` | 2022 | Chiang, Harold D.; Kato, Kengo; Ma, Yukun; Sasaki, Yuya | Multiway Cluster Robust Double/Debiased Machine Learning | Journal of Business & Economic Statistics | [10.1080/07350015.2021.1895815](https://doi.org/10.1080/07350015.2021.1895815) | `latex` (`arXiv:1909.03489`) |
| `high` | `ham2026confidenceseq` | 2026 | Ham, Dae Woong; Lindon, Michael; Tingley, Martin; Bojinov, Iavor | Design-Based Confidence Sequences: A General Approach to Risk Mitigation in Panel Experiments | Management Science | [10.1287/mnsc.2024.08235](https://doi.org/10.1287/mnsc.2024.08235) | `latex` (`arXiv:2210.08639`) |
| `high` | `uehara2026opereview` | 2026 | Uehara, Masatoshi; Shi, Chengchun; Kallus, Nathan | A Review of Off-Policy Evaluation in Reinforcement Learning | Statistical Science | [10.1214/25-STS985](https://doi.org/10.1214/25-STS985) | `latex` (`arXiv:2212.06355`) |
| `high` | `zhang2025contdid` | 2026 | Zhang, Lucas Z. | Continuous difference-in-differences with double/debiased machine learning | Econometrics Journal | [10.1093/ectj/utaf024](https://doi.org/10.1093/ectj/utaf024) | `latex` (`arXiv:2408.10509`) |
| `high` | `imbens2024longterm` | 2025 | Imbens, Guido; Kallus, Nathan; Mao, Xiaojie; Wang, Yuhao | Long-term causal inference under persistent confounding via data combination | Journal of the Royal Statistical Society Series B: Statistical Methodology | [10.1093/jrsssb/qkae095](https://doi.org/10.1093/jrsssb/qkae095) | `latex` (`arXiv:2202.07234`) |
| `high` | `bojinov2023switchback` | 2023 | Bojinov, Iavor; Simchi-Levi, David; Zhao, Jinglong | Design and Analysis of Switchback Experiments | Management Science | [10.1287/mnsc.2022.4583](https://doi.org/10.1287/mnsc.2022.4583) | `latex` (`arXiv:2009.00148`) |
| `high` | `diaz2023lmtp` | 2023 | Díaz, Iván; Williams, Nicholas; Hoffman, Katherine L.; Schenck, Edward J. | Nonparametric Causal Effects Based on Longitudinal Modified Treatment Policies | Journal of the American Statistical Association | [10.1080/01621459.2021.1955691](https://doi.org/10.1080/01621459.2021.1955691) | `latex` (`arXiv:2006.01366`) |
| `high` | `kallus2022cursehorizon` | 2022 | Kallus, Nathan; Uehara, Masatoshi | Efficiently Breaking the Curse of Horizon in Off-Policy Evaluation with Double Reinforcement Learning | Operations Research | [10.1287/opre.2021.2249](https://doi.org/10.1287/opre.2021.2249) | `latex` (`arXiv:1909.05850`) |
| `high` | `bojinov2021panel` | 2021 | Bojinov, Iavor; Rambachan, Ashesh; Shephard, Neil | Panel Experiments and Dynamic Causal Effects: A Finite Population Perspective | Quantitative Economics | [10.3982/QE1744](https://doi.org/10.3982/QE1744) | `latex` (`arXiv:2003.09915`) |
| `high` | `callaway2021staggered` | 2021 | Callaway, Brantly; Sant'Anna, Pedro H. C. | Difference-in-Differences with multiple time periods | Journal of Econometrics | [10.1016/j.jeconom.2020.12.001](https://doi.org/10.1016/j.jeconom.2020.12.001) | `latex` (`arXiv:1803.09015`) |
| `high` | `arkhangelsky2021sdid` | 2021 | Arkhangelsky, Dmitry; Athey, Susan; Hirshberg, David A.; Imbens, Guido W.; Wager, Stefan | Synthetic Difference-in-Differences | American Economic Review | [10.1257/aer.20190159](https://doi.org/10.1257/aer.20190159) | `latex` (`arXiv:1812.09970`) |
| `high` | `santanna2020drdid` | 2020 | Sant'Anna, Pedro H. C.; Zhao, Jun B. | Doubly robust difference-in-differences estimators | Journal of Econometrics | [10.1016/j.jeconom.2020.06.003](https://doi.org/10.1016/j.jeconom.2020.06.003) | `latex` (`arXiv:1812.01723`) |
| `high` | `bojinov2019time` | 2019 | Bojinov, Iavor; Shephard, Neil | Time Series Experiments and Causal Estimands: Exact Randomization Tests and Trading | Journal of the American Statistical Association | [10.1080/01621459.2018.1527225](https://doi.org/10.1080/01621459.2018.1527225) | `latex` (`arXiv:1706.07840`) |
| `high` | `ahrens2025modelaveraging` | 2025 | Ahrens, Achim; Hansen, Christian B.; Schaffer, Mark E.; Wiemann, Thomas | Model Averaging and Double Machine Learning | Journal of Applied Econometrics | [10.1002/jae.3103](https://doi.org/10.1002/jae.3103) | `latex` (`arXiv:2401.01645`) |
| `medium` | `kennedy2022semiparametric` | 2024 | Kennedy, Edward H. | Semiparametric Doubly Robust Targeted Double Machine Learning: A Review | Handbook of Statistical Methods for Precision Medicine | [10.1201/9781003216223-10](https://doi.org/10.1201/9781003216223-10) | `latex` (`arXiv:2203.06469`) |
| `medium` | `ichimura2022influence` | 2022 | Ichimura, Hidehiko; Newey, Whitney K. | The Influence Function of Semiparametric Estimators | Quantitative Economics | [10.3982/QE826](https://doi.org/10.3982/QE826) | `latex` (`arXiv:1508.01378`) |
| `medium` | `chernozhukov2022locallyriesz` | 2022 | Chernozhukov, Victor; Newey, Whitney; Singh, Rahul | De-Biased Machine Learning of Global and Local Parameters Using Regularized Riesz Representers | The Econometrics Journal | [10.1093/ectj/utac002](https://doi.org/10.1093/ectj/utac002) | `latex` (`arXiv:1802.08667`) |
| `medium` | `ding2021frisch` | 2021 | Ding, Peng | The Frisch-Waugh-Lovell Theorem for Standard Errors | Statistics & Probability Letters | [10.1016/j.spl.2020.108945](https://doi.org/10.1016/j.spl.2020.108945) | `latex` (`arXiv:2009.06621`) |
| `medium` | `nie2021quasi` | 2021 | Nie, Xinkun; Wager, Stefan | Quasi-Oracle Estimation of Heterogeneous Treatment Effects | Biometrika | [10.1093/biomet/asaa076](https://doi.org/10.1093/biomet/asaa076) | `latex` (`arXiv:1712.04912`) |
| `medium` | `athey2019grf` | 2019 | Athey, Susan; Tibshirani, Julie; Wager, Stefan | Generalized Random Forests | The Annals of Statistics | [10.1214/18-AOS1709](https://doi.org/10.1214/18-AOS1709) | `latex` (`arXiv:1610.01271`) |
| `medium` | `wager2018estimation` | 2018 | Wager, Stefan; Athey, Susan | Estimation and Inference of Heterogeneous Treatment Effects using Random Forests | Journal of the American Statistical Association | [10.1080/01621459.2017.1319839](https://doi.org/10.1080/01621459.2017.1319839) | `latex` (`arXiv:1510.04342`) |
| `medium` | `athey2021matrixcompletion` | 2021 | Athey, Susan; Bayati, Mohsen; Doudchenko, Nikolay; Imbens, Guido; Khosravi, Khashayar | Matrix Completion Methods for Causal Panel Data Models | Journal of the American Statistical Association | [10.1080/01621459.2021.1891924](https://doi.org/10.1080/01621459.2021.1891924) | `latex` (`arXiv:1710.10251`) |
| `medium` | `borusyak2024imputation` | 2024 | Borusyak, Kirill; Jaravel, Xavier; Spiess, Jann | Revisiting Event-Study Designs: Robust and Efficient Estimation | Review of Economic Studies | [10.1093/restud/rdae007](https://doi.org/10.1093/restud/rdae007) | `latex` (`arXiv:2108.12419`) |
| `medium` | `han2023popinterference` | 2024 | Han, Kevin; Bojinov, Iavor; Basse, Guillaume | Population interference in panel experiments | Journal of Econometrics | [10.1016/j.jeconom.2023.105565](https://doi.org/10.1016/j.jeconom.2023.105565) | `latex` (`arXiv:2103.00553`) |
| `medium` | `roth2023trendingdid` | 2023 | Roth, Jonathan; Sant'Anna, Pedro H. C.; Bilinski, Alyssa; Poe, John | What's trending in difference-in-differences? A synthesis of the recent econometrics literature | Journal of Econometrics | [10.1016/j.jeconom.2023.03.008](https://doi.org/10.1016/j.jeconom.2023.03.008) | `latex` (`arXiv:2201.01194`) |
| `medium` | `ying2023proximallong` | 2023 | Ying, Andrew; Miao, Wang; Shi, Xu; Tchetgen Tchetgen, Eric J. | Proximal causal inference for complex longitudinal studies | Journal of the Royal Statistical Society Series B: Statistical Methodology | [10.1093/jrsssb/qkad020](https://doi.org/10.1093/jrsssb/qkad020) | `latex` (`arXiv:2109.07030`) |
| `medium` | `athey2022design` | 2022 | Athey, Susan; Imbens, Guido | Design-based analysis in Difference-In-Differences settings with staggered adoption | Journal of Econometrics | [10.1016/j.jeconom.2020.10.012](https://doi.org/10.1016/j.jeconom.2020.10.012) | `latex` (`arXiv:1808.05293`) |
| `medium` | `rytgaard2022cttmle` | 2022 | Rytgaard, Helene C.; Gerds, Thomas A.; van der Laan, Mark J. | Continuous-time targeted minimum loss-based estimation of intervention-specific mean outcomes | The Annals of Statistics | [10.1214/21-AOS2114](https://doi.org/10.1214/21-AOS2114) | `latex` (`arXiv:2105.02088`) |
| `medium` | `sun2021eventstudy` | 2021 | Sun, Liyang; Abraham, Sarah | Estimating dynamic treatment effects in event studies with heterogeneous treatment effects | Journal of Econometrics | [10.1016/j.jeconom.2020.09.006](https://doi.org/10.1016/j.jeconom.2020.09.006) | `latex` (`arXiv:1804.05785`) |
| `medium` | `ahrens2024ddml` | 2024 | Ahrens, Achim; Hansen, Christian B.; Schaffer, Mark E.; Wiemann, Thomas | ddml: Double/debiased machine learning in Stata | The Stata Journal: Promoting communications on statistics and Stata | [10.1177/1536867X241233641](https://doi.org/10.1177/1536867X241233641) | `latex` (`arXiv:2301.09397`) |
| `medium` | `dorn2024sensitivity` | 2025 | Dorn, Jacob; Guo, Kevin; Kallus, Nathan | Doubly-Valid/Doubly-Sharp Sensitivity Analysis for Causal Inference with Unmeasured Confounding | Journal of the American Statistical Association | [10.1080/01621459.2024.2335588](https://doi.org/10.1080/01621459.2024.2335588) | `latex` (`arXiv:2112.11449`) |
| `reference` | `brodersen2015causalimpact` | 2015 | Brodersen, Kay H.; Gallusser, Fabian; Koehler, Jim; Remy, Nicolas; Scott, Steven L. | Inferring causal impact using Bayesian structural time-series models | The Annals of Applied Statistics | [10.1214/14-AOAS788](https://doi.org/10.1214/14-AOAS788) | `latex` (`arXiv:1506.00356`) |

---

## Part C — Reference Books Not in This Review's Cache

Books are listed here when this review's cache holds no verified copy. Every cached copy was checked by reading its first pages (see `04_legacy_ledger_corrections.md` §3 for candidates rejected because the file was a different book). Books cached: `angrist2009mostly`, `chernozhukov2024causalmlbook`, `davidson2003econometric`, `hamilton1994timeseries`, `hernan2020causal`, `imbens2015causal`, `pearl2009causality`, `rosenbaum2010design`, `wager2024causalinf`. The cached Rosenbaum copy is the **2nd edition (2020)** of *Design of Observational Studies*.

| Priority | Bibkey | Year | Authors | Title | Publisher | DOI / ISBN-13 |
|---|---|---:|---|---|---|---|
| `high` | `deprado2018advances` | 2018 | López de Prado, Marcos | Advances in Financial Machine Learning | John Wiley & Sons | ISBN-13: `9781119482086` |
| `high` | `vandervaart2000asymptotic` | 1998 | van der Vaart, A. W. | Asymptotic Statistics | Cambridge University Press | DOI: [10.1017/CBO9780511802256](https://doi.org/10.1017/CBO9780511802256) |
| `medium` | `bickel1998efficient` | 1998 | Bickel, Peter J.; Klaassen, Chris A. J.; Ritov, Ya'acov; Wellner, Jon A. | Efficient and Adaptive Estimation for Semiparametric Models | Springer | ISBN-13: `9780387984735` |
| `reference` | `rosenbaum2002observational` | 2002 | Rosenbaum, Paul R. | Observational Studies (2nd ed.) | Springer | DOI: [10.1007/978-1-4757-3692-2](https://doi.org/10.1007/978-1-4757-3692-2) |
