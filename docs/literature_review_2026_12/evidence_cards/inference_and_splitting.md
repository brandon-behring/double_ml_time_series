# Evidence Cards: Inference, Splitting, Tooling and Sensitivity

Each card records what was **read in the cached source** (LaTeX or PDF), locating labels where applicable, and what was *not* checked. Quotes are copied from the source. Synthesis: [Theme 6](../themes/06_temporal_cv_and_hac_inference.md) and [Theme 8](../themes/08_software_and_benchmarks.md).

---

## A. Inference and splitting

### 1. `mueller2014hac` — Müller
- **Source:** `raw_papers/pdf/mueller2014hac.pdf` (author's copy, title page and abstract read) · [10.1080/07350015.2014.931238](https://doi.org/10.1080/07350015.2014.931238)
- **Text:** "these corrections perform poorly in small samples under pronounced autocorrelations … I then derive inference that remains valid under a specific form of strong dependence … long-run properties can be approximated by a stationary Gaussian AR(1) model, with coefficient arbitrarily close to one … tests that come close to maximizing a weighted average power criterion."
- **Not checked:** the test statistics, power numbers.

### 2. `lazarus2018har` — Lazarus, Lewis, Stock & Watson
- **Source:** `raw_papers/pdf/lazarus2018har.pdf` (July 14, 2018 working version, abstract read) · [10.1080/07350015.2018.1506926](https://doi.org/10.1080/07350015.2018.1506926)
- **Text:** "using a larger-than-usual truncation parameter to estimate the long-run variance, combined with Kiefer–Vogelsang (2002, 2005) fixed-`b` critical values, can substantially reduce size distortions, at only a modest cost in (size-adjusted) power"; "If Newey–West tests are used, we recommend the truncation parameter rule `S = 1.3 T^{1/2}` and (nonstandard) fixed-`b` critical values"; for tests of a single restriction, the equal-weighted cosine (EWC) test.
- **Not checked:** the loss function used to derive the rule; multivariate recommendations.

### 3. `kiefer2005newasym` — Kiefer & Vogelsang
- **Source:** `raw_papers/pdf/kiefer2005newasym.pdf` (CAE Working Paper #05-08; not the journal version) · [10.1017/S0266466605050565](https://doi.org/10.1017/S0266466605050565)
- **Text:** "The bandwidth of the covariance matrix estimator is modeled as a fixed proportion of the sample size"; this yields a distribution theory that "explicitly captures the choice of bandwidth and kernel", unlike traditional asymptotics where the limit "do[es] not depend on the bandwidth or kernel"; "Smaller bandwidths lead to tests with higher power but greater size distortions and large bandwidths lead to tests with lower power but less size distortions."

### 4. `chiang2022multiwaydml` — Chiang, Kato, Ma & Sasaki
- **Source:** `chiang2022multiwaydml__1909.03489/draft_2020_03_04.tex` · [10.1080/07350015.2021.1895815](https://doi.org/10.1080/07350015.2021.1895815)
- **Text:** "a novel multiway cross fitting algorithm and a multiway DML estimator based on this algorithm … a multiway cluster robust standard error formula"; applied to market-share data for demand analysis, "we obtain larger two-way cluster robust standard errors for the price coefficient than non-robust ones".
- **Not checked:** the theorem's conditions and the number-of-clusters requirement.

### 5. `zheng2019hvblockbibd` — Zheng
- **Source:** `zheng2019hvblockbibd__1910.08904/hv-block.tex` · arXiv:1910.08904 (title: *hv-Block Cross Validation is not a BIBD: a Note on the Paper by Jeff Racine (2000)*)
- **Text:** the note "corrects a mistake" in Racine (2000): "In his paper, he implied that the therein proposed `hv` cross-validation is consistent in the sense of" Shao (1993); he relied on "the speculation that `hv` is a balanced incomplete block design (BIBD). This note demonstrates that this is not the case, and thus the theoretical consistency of `hv` remains an open question".

### 6. `dempsey2025stableclt` — Dempsey & Huch
See [single_series_and_irf.md](single_series_and_irf.md) card 9.

### 7. Cached but not read beyond title/identity
`newey1987simple` (first page verified), `andrews1991hac` (first page verified), `newey1994automatic` (scanned, no text layer), `said1984adf` (first page verified), `bergmeir2012cv` (first page verified). **Not in this review's cache:** `racine2000hvblock`, `burman1994hblock`, `bergmeir2018note`, `andrews1992improved`, `driscoll1998consistent`, `vogelsang2012panelhar`, `sun2008optimal`, `kiefer2002bartlett`.

---

## B. Tooling and benchmarks

### 8. `bach2024hyperparam` — Bach, Schacht, Chernozhukov, Klaassen & Spindler
- **Source:** `bach2024hyperparam__2402.04674/main_arxiv_20240206.tex` (5 `.tex`) · arXiv:2402.04674
- **Text:** "extensive simulation study using data from the 2019 Atlantic Causal Inference Conference Data Challenge"; they "assess the importance of data splitting schemes for tuning ML learners within Double Machine Learning" and investigate how choice of ML methods and hyperparameters, "including recent AutoML frameworks", affects estimation performance.
- **Not checked:** the quantitative conclusions.

### 9. `ahrens2025modelaveraging` — Ahrens, Hansen, Schaffer & Wiemann
- **Source:** `ahrens2025modelaveraging__2401.01645/paper_applied.tex` (128 `.tex`) · [10.1002/jae.3103](https://doi.org/10.1002/jae.3103)
- **Text:** pairs DDML with stacking; "short-stacking exploits the cross-fitting step of DDML to substantially reduce the computational burden and pooled stacking enforces common stacking weights over cross-fitting folds"; DDML with stacking "is more robust to partially unknown functional forms than common alternative approaches based on single pre-selected learners".

### 10. `ahrens2024ddml` — Ahrens, Hansen, Schaffer & Wiemann
- **Source:** `ahrens2024ddml__2301.09397/paper_sj.tex` (253 `.tex`) · [10.1177/1536867X241233641](https://doi.org/10.1177/1536867X241233641)
- **Text:** Stata package `ddml`; "Estimators of causal parameters for five different econometric models"; "We recommend using DDML in combination with stacking".

### 11. `bach2022doublemlpy` / `bach2024doublemlr` — DoubleML
- **Sources:** `bach2022doublemlpy__2104.03220/manuscript_doubleml_py_pkg.tex`; `bach2024doublemlr__2103.09603/v108i03.tex` · [10.18637/jss.v108.i03](https://doi.org/10.18637/jss.v108.i03) (R, *JSS*)
- **Text (Python):** "an open-source Python library implementing the double machine learning framework of Chernozhukov et al. (2018) for a variety of causal models"; "object-oriented implementation … provides a high flexibility in terms of model specifications".
- **Not checked:** the R paper's abstract was empty in the extract; its feature list is **[B]**.

### 12. `polselli2025xtdml` — Polselli
- **Source:** `polselli2025xtdml__2512.15965/main_jss.tex` (13 `.tex`) · arXiv:2512.15965. Title: *xtdml: Double Machine Learning Estimation to Static Panel Data Models with Fixed Effects in R*. No abstract text was extracted; **content not read**.

### 13. `chernozhukov2022sensitivity` — Chernozhukov, Cinelli, Newey, Sharma & Syrgkanis
- **Source:** `chernozhukov2022sensitivity__2112.13398/main.tex` · [10.3386/w30302](https://doi.org/10.3386/w30302)
- **Text:** "a general theory of omitted variable bias for a wide range of common causal parameters, including average treatment effects, average causal derivatives, and policy effects from covariate shifts"; "plausibility judgments on the maximum explanatory power of omitted variables are sufficient to bound the bias"; inference methods that "leverage modern machine learning algorithms".

### 14. `dorn2024sensitivity` — Dorn, Guo & Kallus
- **Source:** `dorn2024sensitivity__2112.11449/mainv2_arxiv.tex` · [10.1080/01621459.2024.2335588](https://doi.org/10.1080/01621459.2024.2335588)
- **Text:** bounds on the ATE when "omitted confounders could not change the odds of treatment for any unit by more than a fixed factor"; "sharp partial identification bounds" via distributionally robust optimisation; estimators with "several novel robustness properties", the first being "double sharpness".

### 15. `dowhy2020`, `chen2020causalml`
- **Sources:** `dowhy2020__2011.04216/dowhy-main.tex`; `chen2020causalml__2002.11631/main.tex`.
- **Text:** DoWhy is "built with causal assumptions as its first-class citizens"; CausalML is "a Python implementation of algorithms related to causal inference and machine learning".

---

**Not in this review's cache for this theme:** `cinelli2020omitted`, `vanderweele2017evalue`, Rosenbaum (2002; the 2nd edition of *Design of Observational Studies* is cached but not read). EconML has no paper; it is software.
