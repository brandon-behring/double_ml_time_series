# Theme 1: Foundations — FWL, Neyman Orthogonality, Automatic Riesz Debiasing, Higher-Order Orthogonality, and Estimand Geometry

> **Scope & Corpus Status (December 2026 Review)**
> This theme synthesizes **26 foundational and frontier papers** (`T1_foundations`) spanning the intellectual arc from classical Frisch–Waugh–Lovell partialling-out (`1933`) through Robinson's partially linear model (`1988`), Neyman-orthogonal Double/Debiased Machine Learning (`2018`), Automatic Riesz Debiasing (`2022`), Orthogonal Statistical Learning (`2021–2023`), and the **2025–2026 theoretical frontier** on second-order orthogonality costs (`escanciano2026secondorder`), practitioner diagnostics (`ahrens2026introduction`), and continuous-treatment estimand geometry (`lal2026representative`, `schaper2025residualised`).
>
> **Cache Coverage:** **20 of 26 papers** have verified full text cached locally (`19` LaTeX source bundles under `../raw_papers/latex/` and `1` PDF at `../raw_papers/pdf/bang2005doublyrobust.pdf`). **6 classic pre-arXiv foundational papers** (`frisch1933partial`, `lovell1963seasonal`, `robinson1988rootn`, `neyman1959optimal`, `newey1990semiparametric`, `newey1994asymptotic`) are not in this review's cache; the first three are cached by the [other review of the same day](../../research/2026-12-02_dml_time_series_review/README.md). Their metadata are tracked in [02_missing_papers_doi_list.md](../02_missing_papers_doi_list.md).

---

## 1. Corpus Inventory & Metadata Verification

| `bibkey` | Verified Authors (Year) | Venue | DOI / arXiv | Cache Status |
| :--- | :--- | :--- | :--- | :--- |
| `frisch1933partial` | Ragnar Frisch & Frederick V. Waugh (1933) | *Econometrica* | [10.2307/1907330](https://doi.org/10.2307/1907330) | Missing — see `../02_missing_papers_doi_list.md` |
| `neyman1959optimal` | Jerzy Neyman (1959) | *Harald Cramér Volume* | Book chapter (no DOI) | Missing — see `../02_missing_papers_doi_list.md` |
| `lovell1963seasonal` | Michael C. Lovell (1963) | *JASA* | [10.1080/01621459.1963.10480682](https://doi.org/10.1080/01621459.1963.10480682) | Missing — see `../02_missing_papers_doi_list.md` |
| `robinson1988rootn` | Peter M. Robinson (1988) | *Econometrica* | [10.2307/1912705](https://doi.org/10.2307/1912705) | Missing — see `../02_missing_papers_doi_list.md` |
| `newey1990semiparametric` | Whitney K. Newey (1990) | *J. Appl. Econom.* | [10.1002/jae.3950050202](https://doi.org/10.1002/jae.3950050202) | Missing — see `../02_missing_papers_doi_list.md` |
| `newey1994asymptotic` | Whitney K. Newey (1994) | *Econometrica* | [10.2307/2951752](https://doi.org/10.2307/2951752) | Missing — see `../02_missing_papers_doi_list.md` |
| `bang2005doublyrobust` | Heejung Bang & James M. Robins (2005) | *Biometrics* | [10.1111/j.1541-0420.2005.00377.x](https://doi.org/10.1111/j.1541-0420.2005.00377.x) | `raw_papers/pdf/bang2005doublyrobust.pdf` |
| `belloni2014inference` | Alexandre Belloni, Victor Chernozhukov & Christian Hansen (2014) | *Rev. Econ. Stud.* | [10.1093/restud/rdt044](https://doi.org/10.1093/restud/rdt044) / `arXiv:1201.0224` | `raw_papers/latex/belloni2014inference__1201.0224/` |
| `chernozhukov2018double` | Victor Chernozhukov, Denis Chetverikov, Mert Demirer, Esther Duflo, Christian Hansen, Whitney Newey & James Robins (2018) | *Econometrics J.* | [10.1111/ectj.12097](https://doi.org/10.1111/ectj.12097) / `arXiv:1608.00060` | `raw_papers/latex/chernozhukov2018double__1608.00060/` |
| `mackey2018orthogonal` | Lester Mackey, Vasilis Syrgkanis & Ilias Zadik (2018) | *ICML (PMLR 80)* | `arXiv:1711.00342` | `raw_papers/latex/mackey2018orthogonal__1711.00342/` |
| `wager2018estimation` | Stefan Wager & Susan Athey (2018) | *JASA* | [10.1080/01621459.2017.1319839](https://doi.org/10.1080/01621459.2017.1319839) / `arXiv:1510.04342` | `raw_papers/latex/wager2018estimation__1510.04342/` |
| `athey2019grf` | Susan Athey, Julie Tibshirani & Stefan Wager (2019) | *Ann. Stat.* | [10.1214/18-AOS1709](https://doi.org/10.1214/18-AOS1709) / `arXiv:1610.01271` | `raw_papers/latex/athey2019grf__1610.01271/` |
| `ding2021frisch` | Peng Ding (2021) | *Statist. Probab. Lett.* | [10.1016/j.spl.2020.108945](https://doi.org/10.1016/j.spl.2020.108945) / `arXiv:2009.06621` | `raw_papers/latex/ding2021frisch__2009.06621/` |
| `nie2021quasi` | Xinkun Nie & Stefan Wager (2021) | *Biometrika* | [10.1093/biomet/asaa076](https://doi.org/10.1093/biomet/asaa076) / `arXiv:1712.04912` | `raw_papers/latex/nie2021quasi__1712.04912/` |
| `chernozhukov2022locally` | Victor Chernozhukov, Juan Carlos Escanciano, Hidehiko Ichimura, Whitney K. Newey & James M. Robins (2022) | *Econometrica* | [10.3982/ECTA16294](https://doi.org/10.3982/ECTA16294) / `arXiv:1608.00033` | `raw_papers/latex/chernozhukov2022locally__1608.00033/` |
| `ichimura2022influence` | Hidehiko Ichimura & Whitney K. Newey (2022) | *Quant. Econ.* | [10.3982/QE826](https://doi.org/10.3982/QE826) / `arXiv:1508.01378` | `raw_papers/latex/ichimura2022influence__1508.01378/` |
| `chernozhukov2022automatic` | Victor Chernozhukov, Whitney K. Newey & Rahul Singh (2022) | *Econometrica* | [10.3982/ECTA18515](https://doi.org/10.3982/ECTA18515) / `arXiv:1809.05224` | `raw_papers/latex/chernozhukov2022automatic__1809.05224/` |
| `chernozhukov2022locallyriesz` | Victor Chernozhukov, Whitney K. Newey & Rahul Singh (2022) | *Econometrics J.* | [10.1093/ectj/utac002](https://doi.org/10.1093/ectj/utac002) / `arXiv:1802.08667` | `raw_papers/latex/chernozhukov2022locallyriesz__1802.08667/` |
| `chernozhukov2022riesznet` | Victor Chernozhukov, Whitney Newey, Víctor Quintas-Martínez & Vasilis Syrgkanis (2022) | *ICML (PMLR 162)* | `arXiv:2110.03031` | `raw_papers/latex/chernozhukov2022riesznet__2110.03031/` |
| `basu2023yule` | Deepankar Basu (2023) | *arXiv preprint* | `arXiv:2307.00369` | `raw_papers/latex/basu2023yule__2307.00369/` |
| `foster2023orthogonal` | Dylan J. Foster & Vasilis Syrgkanis (2023) | *Ann. Stat.* | [10.1214/23-AOS2258](https://doi.org/10.1214/23-AOS2258) / `arXiv:1901.09036` | `raw_papers/latex/foster2023orthogonal__1901.09036/` |
| `kennedy2022semiparametric` | Edward H. Kennedy (2024; arXiv 2022) | *Handbook of Stat. Methods for Precision Medicine* | [10.1201/9781003216223-10](https://doi.org/10.1201/9781003216223-10) / `arXiv:2203.06469` | `raw_papers/latex/kennedy2022semiparametric__2203.06469/` |
| `schaper2025residualised` | Julius Schäper (2025) | *arXiv preprint* | `arXiv:2502.10301` | `raw_papers/latex/schaper2025residualised__2502.10301/` |
| `ahrens2026introduction` | Achim Ahrens, Victor Chernozhukov, Christian Hansen, Damian Kozbur, Mark Schaffer & Thomas Wiemann (2026) | *J. Econ. Lit.* | [10.1257/jel.20261758](https://doi.org/10.1257/jel.20261758) / `arXiv:2504.08324` | `raw_papers/latex/ahrens2026introduction__2504.08324/` |
| `lal2026representative` | Apoorva Lal & Winston Chou (2026) | *arXiv preprint* | `arXiv:2506.07462` | `raw_papers/latex/lal2026representative__2506.07462/` |
| `escanciano2026secondorder` | Juan Carlos Escanciano & Joël R. Terschuur (2026)[^bib_et] | *arXiv preprint* | `arXiv:2611.25702` | `raw_papers/latex/escanciano2026secondorder__2611.25702/` |

[^bib_et]: Metadata verification note: the cached source `raw_papers/latex/escanciano2026secondorder__2611.25702/Cost_2DML_November.tex` (dated November 2026) lists second author **Joël R. Terschuur** (Technical University of Munich), and `registries/temporal_dml_2026.bib` lists the same name (`Terschuur, Joël R.`); the unverified name `Terschuur, Julian` survives only in the registry's `authors_original_unverified` field. The canonical `bibkey` `escanciano2026secondorder` is preserved throughout.

---

## 2. From Frisch–Waugh–Lovell to Robinson's Partially Linear Model and Post-Double-Selection

The algebraic backbone of modern semiparametric causal inference begins with the observation that linear confounding can be eliminated by orthogonal projection. In a time-series detrending problem, `frisch1933partial` proved that regressing $Y$ on $(D, X)$ yields the identical slope $\hat\theta$ as regressing the residualized outcome $M_X Y$ on the residualized regressor $M_X D$, where $M_X = I - X(X^\top X)^{-1} X^\top$. `lovell1963seasonal` extended this projection identity to seasonal adjustment and general linear transformations. Modern re-examinations sharpen both the historical and inferential consequences of this theorem: `basu2023yule` traces the algebraic equivalence back to Yule (1907), while `ding2021frisch` establishes exact finite-sample equivalences and discrepancies for variance estimation—showing that although the point estimate from residual-on-residual OLS equals full OLS, the residualized regression generally alters both the Eicker–Huber–White sandwich variance and leverage factors unless degrees-of-freedom and residual structures are aligned.

`robinson1988rootn` generalized linear partialling-out to the semiparametric **Partially Linear Regression (PLR)** model:
$$
Y = \theta_0 D + g_0(X) + \varepsilon, \qquad \mathbb{E}[\varepsilon \mid D, X] = 0,
$$
$$
D = m_0(X) + V, \qquad \mathbb{E}[V \mid X] = 0.
$$
Taking conditional expectations given $X$ gives $\ell_0(X) := \mathbb{E}[Y \mid X] = \theta_0 m_0(X) + g_0(X)$ and eliminates $g_0(X)$:
$$
Y - \ell_0(X) = \theta_0 \bigl(D - m_0(X)\bigr) + \varepsilon.
$$
Using Nadaraya–Watson kernel estimators with trimming for $\ell_0(X)$ and $m_0(X)$, `robinson1988rootn` proved that $\hat\theta$ achieves $\sqrt{n}$-asymptotic normality even though both nuisance functions converge at slower nonparametric rates. Crucially, the naive single-residualization score
$$
\psi_{\text{naive}}(W; \theta, g) = \bigl(Y - \theta D - g(X)\bigr) D
$$
fails when $g_0(X)$ is estimated via regularized high-dimensional or machine-learning methods, because its first-order Gateaux derivative in direction $h = g - g_0$ is $-\mathbb{E}[h(X) D] = -\mathbb{E}[h(X) m_0(X)] \neq 0$. By contrast, Robinson's partialling-out score
$$
\psi_{\text{PLR}}(W; \theta, \eta) = \bigl(Y - \ell(X) - \theta (D - m(X))\bigr)\bigl(D - m(X)\bigr), \qquad \eta = (\ell, m),
$$
exhibits a **zero first-order derivative** with respect to $\eta$ at $\eta_0 = (\ell_0, m_0)$, leaving only the second-order product bias $\mathbb{E}[(\hat\ell(X)-\ell_0(X))(\hat m(X)-m_0(X))]$ (or equivalently $-\mathbb{E}[(\hat g(X)-g_0(X))(\hat m(X)-m_0(X))]$).

In high-dimensional linear models ($p \gg n$), `belloni2014inference` translated this double-residualization insight into **Post-Double-Selection (PDS)** Lasso: selecting controls that predict *either* $Y$ *or* $D$ (the union of active sets) before running post-selection OLS. Doing so eliminates the Leeb–Pötscher non-uniformity distortion caused by omitting controls that have small coefficients in the outcome equation yet strong correlation with $D$, achieving uniformly valid $\sqrt{n}$-inference across sparse high-dimensional parameter spaces.

---

## 3. Neyman Orthogonality, Cross-Fitting, and the DML Blueprint

### 3.1 Semiparametric Tangent-Space Roots
The modern DML framework synthesizes two classic semiparametric traditions:
1. **Orthogonalized / Locally Robust Scores:** Originating in `neyman1959optimal`'s $C(\alpha)$ test for parametric nuisance immunity, generalized to semiparametric efficiency bounds in `newey1990semiparametric` and two-step semiparametric asymptotic variance formulas in `newey1994asymptotic`, and crystallized in biostatistics through doubly robust AIPW estimators in `bang2005doublyrobust`.
2. **Sample Splitting / Cross-Fitting:** Controlling empirical-process ("overfitting") bias without requiring the nuisance estimator $\hat\eta$ to belong to a Donsker class (whose metric entropy grows too slowly to include random forests, boosted trees, or deep neural networks).

### 3.2 The Canonical DML Architecture (`chernozhukov2018double`)
Let $\theta_0 \in \Theta \subset \mathbb{R}^{d_\theta}$ satisfy $\mathbb{E}[\psi(W; \theta_0, \eta_0)] = 0$. The score $\psi$ is **Neyman-orthogonal** at $\eta_0$ over a realization set $\mathcal{T}_n$ if its Gateaux derivative vanishes:
$$
\partial_r \mathbb{E}\bigl[\psi\bigl(W; \theta_0, \eta_0 + r(\eta - \eta_0)\bigr)\bigr]\Big|_{r=0} = 0 \qquad \forall \eta \in \mathcal{T}_n.
$$
With $K$-fold cross-fitting partitioning $\{1,\dots,n\}$ randomly into $(I_k)_{k=1}^K$ and fitting $\hat\eta_k$ on $I_k^c$, `chernozhukov2018double` defines the **DML1** (fold-averaged) and **DML2** (pooled-score) estimators. Under linear Neyman-orthogonal scores $\psi(W;\theta,\eta) = \psi^a(W;\eta)\theta + \psi^b(W;\eta)$ (Assumptions 3.1–3.2), **Theorem 3.1** establishes asymptotic linearity and $\sqrt{n}$-normality:
$$
\sqrt{n}\, \sigma^{-1} (\tilde\theta_0 - \theta_0) \overset{d}{\to} \mathcal{N}(0, I_{d_\theta}), \qquad \sigma^2 = J_0^{-1} \mathbb{E}[\psi(W;\theta_0,\eta_0)\psi(W;\theta_0,\eta_0)^\top] (J_0^{-1})^\top,
$$
uniformly over $P \in \mathcal{P}_n$, with **Theorem 3.2** establishing consistent plug-in variance estimation, **Theorem 3.3** extending the result to nonlinear orthogonal scores, and **Theorem 4.1** specializing to the PLR model under the **product-rate condition**:
$$
\|\hat\ell - \ell_0\|_{P,2} \cdot \|\hat m - m_0\|_{P,2} = o_p(n^{-1/2}) \quad \text{(e.g., } o_p(n^{-1/4}) \text{ each)}.
$$

### 3.3 Practitioner Blueprint & Finite-Sample Diagnostics (`ahrens2026introduction`)
The 2026 *Journal of Economic Literature* review by `ahrens2026introduction` codifies the practical state of the art and clarifies why **both** orthogonality and cross-fitting are indispensable:

- **Isolating Overfitting Bias (Many-Instrument IV Simulation, Sec. 4.1, Table 1, $n=1000, p=200$, 6 active instruments):** All five methods use a Neyman-orthogonal linear IV score, isolating cross-fitting. Without cross-fitting, 2SLS (bias `0.3228`) and Boosted Trees (bias `0.3738`) suffer **0.00% coverage** of nominal 95% CIs. Adding 5-fold cross-fitting restores nominal coverage for Split-Sample IV (`0.9380`, SD `0.1725`) and DML with Boosted Trees (`0.9590`, bias `-0.0201`, SD `0.1075`, close to infeasible Oracle IV SD `0.0773`).
- **Isolating Regularization Bias (401(k) Calibrated ATE Simulation, Sec. 4.2, Table 2, $n=9915$, 10k reps):** With random-forest nuisances ($K=10$), only DML (AIPW + cross-fitting) delivers low bias (`47.3` on ATE `6,889`) and nominal feasible coverage (`0.945`). Removing cross-fitting (`AIPW`) triples bias (`142.0`) and drops feasible coverage to `0.911`; removing Neyman orthogonality (cross-fitted RA or IPW) inflates bias >12x (`594.9` and `756.4`) and collapses coverage to `0.834` and `0.851` even using infeasible oracle SDs.
- **Sample-Split Randomness & Median Aggregation (Sec. 5, HRS Hospitalization Staggered DiD):** In finite samples (e.g., group-9 hospitalization cohort with 176 treated / 228 untreated), estimates vary by ~30% of an SE across random splits. `ahrens2026introduction` recommends repeating cross-fitting $S$ times and summarizing via `chernozhukov2018double` median aggregation:
  $$
  \hat\theta^{\text{median}} = \text{median}(\{\hat\theta_s\}_{s=1}^S), \qquad \widehat{\text{s.e.}}^{\text{median}} = \sqrt{\text{median}\bigl(\{\widehat{\text{s.e.}}_s^2 + (\hat\theta_s - \hat\theta^{\text{median}})^2\}_{s=1}^S\bigr)}.
  $$
- **Learner Sensitivity & Stacking (Sec. 6, MTurk Monopsony with Text Controls):** Revisiting Dube et al. (2020), seemingly reasonable ML learners yield substantively divergent labor-supply elasticity estimates; practitioners should run multi-learner sensitivity checks, cross-validated stacking/SuperLearner ensembles, and out-of-fold predictive diagnostics.
- **Dependence Caveat (`Remark 1`, `rem: dependence`):** Random partitioning holds for i.i.d. cross-sections and fixed-$T$ panels (partitioned by unit $i$, preserving full within-unit trajectories). Dependent time-series and multiway-clustered settings explicitly require structured/buffered cross-fitting or cross-fitting-free theory—the exact subject of Theme 2.

---

## 4. Locally Robust Moments, Efficient Influence Functions, and Automatic Riesz Debiasing

When target parameters go beyond PLR or binary ATE—for instance, average policy effects, average derivatives, continuous shift interventions, or counterfactual distributions—deriving Neyman-orthogonal scores manually becomes tedious and error-prone. A unified geometric framework resolves this via **influence functions** and **Riesz representers**:

1. **Influence-Function Geometry (`ichimura2022influence`, `kennedy2022semiparametric`, `chernozhukov2022locally`):**
   For a pathwise differentiable functional $\theta(P)$ with first-order von Mises expansion $\theta(\hat P) - \theta(P_0) = -\int \varphi(w;\hat P)\,dP_0(w) + R_2(\hat P, P_0)$, adding the mean-zero influence function $\varphi$ to the plug-in estimator removes first-order bias and yields a locally robust moment with second-order remainder $R_2$. For any linear functional of a conditional expectation $\gamma_0(X) = \mathbb{E}[Y \mid X]$,
   $$
   \theta_0 = \mathbb{E}\bigl[m(W, \gamma_0)\bigr],
   $$
   where $m(W, \gamma)$ is linear in $\gamma$ and mean-square continuous ($\mathbb{E}[m(W,\gamma)^2] \le C \|\gamma\|_2^2$), the **Riesz Representation Theorem** guarantees a unique square-integrable **Riesz representer** $\alpha_0(X)$ such that $\mathbb{E}[m(W, \gamma)] = \mathbb{E}[\alpha_0(X)\gamma(X)]$ for all $\gamma \in L_2$. The **locally robust / doubly robust orthogonal score** (`chernozhukov2022locally`, `chernozhukov2022automatic`) is universally:
   $$
   \psi(W; \theta, \gamma, \alpha) = m(W, \gamma) - \theta + \alpha(X)\bigl(Y - \gamma(X)\bigr).
   $$
   Its bias under nuisance errors $(\hat\gamma - \gamma_0, \hat\alpha - \alpha_0)$ is exact and bilinear:
   $$
   \mathbb{E}[\psi(W; \theta_0, \hat\gamma, \hat\alpha)] = -\mathbb{E}\bigl[(\hat\alpha(X) - \alpha_0(X))(\hat\gamma(X) - \gamma_0(X))\bigr].
   $$

2. **Automatic Debiased Machine Learning (Auto-DML) (`chernozhukov2022automatic`, `chernozhukov2022locallyriesz`, `chernozhukov2022riesznet`):**
   Historically, constructing $\hat\alpha$ required deriving a closed-form expression (e.g., inverse propensity score $D/e_0(X) - (1-D)/(1-e_0(X))$ for binary ATE, or score $-f'_{X|Z}(x|z)/f_{X|Z}(x|z)$ for average derivatives) and inverting noisy density estimates. Auto-DML avoids density inversion entirely by noting that $\alpha_0$ uniquely minimizes the **Riesz loss**:
   $$
   \alpha_0 = \arg\min_{\alpha \in L_2} \mathbb{E}\bigl[\alpha(X)^2 - 2 m(W, \alpha)\bigr],
   $$
   since $\mathbb{E}[(\alpha(X) - \alpha_0(X))^2] = \mathbb{E}[\alpha(X)^2 - 2\alpha(X)\alpha_0(X) + \alpha_0(X)^2] = \mathbb{E}[\alpha(X)^2 - 2 m(W, \alpha)] + \text{const}$.
   - `chernozhukov2022automatic` implements **minimum-distance Lasso** (Dantzig-type regularized Riesz estimation) over rich dictionaries $b(X)$ with cross-fitting, proving $\sqrt{n}$-normality without knowing $\alpha_0$'s analytical form.
   - `chernozhukov2022locallyriesz` extends regularized Riesz estimation to both global and localized functionals (e.g., local average derivatives, conditional effects).
   - `chernozhukov2022riesznet` trains neural networks (`RieszNet`, with multi-task shared representations for $\gamma$ and $\alpha$) and random forests (`ForestRiesz`) directly on the empirical Riesz loss.

> **Bridge to Time-Series IRFs (Theme 4):** This Riesz architecture directly underpins two landmark 2025–2026 macroeconometric papers: `kolesar2025nonlinear` (Lemma `theorem:rr-covariates`, eq. `eq:doubly_robust_moment`) characterizes every linear and nonlinear local-projection estimand via its implicit Riesz representer, and `goncalves2026semiparametriclp` (Prop. 4.2) constructs the doubly robust density-ratio shift representer $\alpha_0(x,z) = [f_{x|z}(x-\delta|z) - f_{x|z}(x|z)]/f_{x|z}(x|z)$ for nonparametric impulse responses.

---

## 5. Orthogonal Statistical Learning and Heterogeneous Effects (CATE)

When the target is not a scalar parameter $\theta_0$ but a **functional target** such as the Conditional Average Treatment Effect $\tau_0(x) = \mathbb{E}[Y(1) - Y(0) \mid X = x]$, Neyman orthogonality extends from moment equations to **risk minimization**:

- **R-Learner (`nie2021quasi`):** Generalizes Robinson's partialling-out to heterogeneous effects by minimizing the cross-fitted **R-loss**:
  $$
  \hat\tau(\cdot) = \arg\min_{\tau \in \mathcal{T}} \left\{ \frac{1}{n} \sum_{i=1}^n \Bigl[\bigl(Y_i - \hat\ell^{(-k)}(X_i)\bigr) - \tau(X_i)\bigl(D_i - \hat m^{(-k)}(X_i)\bigr)\Bigr]^2 + \Lambda_n(\tau) \right\}.
  $$
  `nie2021quasi` proves a **quasi-oracle excess-risk bound**: as long as nuisance errors decay faster than $n^{-1/4}$, the R-learner achieves the same convergence rate as an oracle knowing $(\ell_0, m_0)$, even when $\tau_0$ is far smoother/sparser than the confounding baseline $g_0$.
- **Orthogonal Statistical Learning (`foster2023orthogonal`):** Formalizes Neyman-orthogonal population losses $L_D(\theta, g)$ satisfying $D_g D_\theta L_D(\theta_0, g_0)[\theta - \theta_0, g - g_0] = 0$, proving universal **fourth-order nuisance immunity** in excess risk:
  $$
  \text{ExcessRisk}(\hat\theta) \lesssim \text{Rate}(\Theta) + \|\hat g - g_0\|^4,
  $$
  unifying R-learner, DR-learner, continuous-treatment CATE, and dynamic policy learning.
- **Honest Causal Forests & GRF (`wager2018estimation`, `athey2019grf`):** `wager2018estimation` establishes pointwise asymptotic normality and valid variance estimation for **honest** random forests (using separate subsamples for tree-split structure and leaf estimation). `athey2019grf` generalizes this to **Generalized Random Forests (GRF)** solving local moment equations $\sum_i \alpha_i(x)\psi_{\theta(x),\nu(x)}(O_i) = 0$ via gradient-based splitting, subsuming `CausalForestDML` (combining R-learner orthogonalization with honest local weights) as well as instrumental-variable and quantile forests.

---

## 6. 2018–2026 Frontier I: Higher-Order Orthogonality and Its Fundamental Statistical Cost

A central vulnerability of first-order DML is the $n^{-1/4}$ nuisance-rate barrier: when covariates are high-dimensional or regression functions have low smoothness ($s \le q/2$ in dimension $q$), the quadratic remainder $\sqrt{n}\|\hat\ell-\ell_0\|_2 \|\hat m-m_0\|_2$ diverges and first-order DML confidence intervals undercover badly. Two landmark papers characterize exactly when second-order orthogonality can—and cannot—break this barrier.

### 6.1 One-Observation Higher-Order Orthogonality & the Gaussian Treatment Barrier (`mackey2018orthogonal`)
`mackey2018orthogonal` defines **$S$-orthogonality** (and canonical **$k$-orthogonality**, vanishing of all mixed nuisance derivatives up to order $k$) for one-observation Z-estimation scores $m(Z, \theta, h(X))$.

- **Faster Rate Tolerance (`Theorem 1` `thm:orth`, `Corollary 1` `cor:korth`):** Under $k$-orthogonality, $\sqrt{n}$-asymptotic normality only requires each nuisance component to converge at rate
  $$
  \|\hat h_i - h_{0,i}\|_{L_{2(k+1)}} = o_p\bigl(n^{-\frac{1}{2(k+1)}}\bigr) \quad \text{(e.g., } o_p(n^{-1/6}) \text{ for } k=2\text{)}.
  $$
- **The Gaussian Treatment Barrier (`Theorem 3` `thm:limitations`, `Proposition 1` `prop:deg`):** In the PLR model $Y = \theta_0 T + f_0(X) + \varepsilon$, $T = g_0(X) + \eta$, if the treatment noise $\eta \mid X$ is **conditionally Gaussian**, then by Stein's lemma *every* twice-differentiable 2-orthogonal one-observation moment satisfies $\mathbb{E}[\nabla_\theta m(Z,\theta_0,h_0(X))] = 0$ (complete loss of identification/non-degeneracy), making $\sqrt{n}$-consistent 2-orthogonal Z-estimation impossible.
- **Power Under Non-Gaussian Treatments (`Theorems 4–5` `thm:h1`, `thm:unknown2`):** Conversely, whenever $\eta \mid X$ is non-Gaussian—so $\mathbb{E}[\eta^{r+1}] \neq r \mathbb{E}[\mathbb{E}[\eta^2|X]\mathbb{E}[\eta^{r-1}|X]]$ for some integer $r \ge 2$ (`Lemma 2` `MGFgaussian`)—an explicit polynomial residual moment
  $$
  m\bigl(Z,\theta, q, g, \mu_{r-1}, \mu_r\bigr) = \bigl(Y - q(X) - \theta(T - g(X))\bigr)\Bigl((T-g(X))^r - \mu_r(X) - r(T-g(X))\mu_{r-1}(X)\Bigr)
  $$
  is non-degenerate and $S$-orthogonal (2-orthogonal when $\mu_r(X) = \mathbb{E}[\eta^r|X]$ is known), accommodating high-dimensional nuisance errors decaying slower than $n^{-1/4}$.

### 6.2 Pairwise U-Statistic Orthogonality and the Cost Theorem (`escanciano2026secondorder`)
In a major November 2026 advance, `escanciano2026secondorder` analyzes second-order orthogonality **without** imposing distributional non-Gaussianity restrictions, using symmetric degenerate pairwise U-statistic corrections (in the lineage of Robins et al. 2008/2017 HOIFs):
$$
\Psi(W_i, W_j, \lambda) = \frac{\phi(W_i,\lambda) + \phi(W_j,\lambda)}{2} - k(W_i, W_j, \lambda), \qquad \mathbb{E}[k_0(W_i,W_j)\mid W_i] = 0.
$$
Because $\phi_0$ and the degenerate kernel $k_0$ are orthogonal, the exact oracle variance splits cleanly:
$$
\mathrm{Var}(\mathbb{P}_n \phi_0 - \mathbb{U}_n k_0) = \frac{\mathbb{E}[\phi_0^2]}{n} + \frac{2\,\mathbb{E}[k_0^2]}{n(n-1)}.
$$
- **Curvature Matching & Existence = Finite Cost (`Lemma 1` `lem:pathwise`, `Theorem 1` `thm:cost`):** Let $B_\phi(h,g) = \frac{1}{2}\mathbb{E}[\phi u_{h,g}]$ denote the quadratic nuisance curvature of $\phi$ and $(\mathcal{R}k)(h,g) = \mathbb{E}[k(W_i,W_j)s_h(W_i)s_g(W_j)]$. Second-order orthogonality holds iff $\mathcal{R}k = B_\phi$. By Riesz representation on $L_2(P_0^2)$, a finite-variance exact correction $k \in \mathcal{K}$ exists **if and only if** the squared correction cost $c_\phi^2 = \min_{\mathcal{R}k=B_\phi}\mathbb{E}[k^2] < \infty$, with spectral representation $c_\phi^2 = \sum_{j,l} b_{jl}^2 / (I_{\eta,j} I_{\eta,l})$ (`Proposition 1` `prop:spectral`).
- **Impossibility in the PLM with Continuous Controls (`Proposition 2` `prop:support`, `Corollary 1` `cor:plm-impossible`):** Whenever a nuisance score block has conditional structure $s_h(W) = R(W)^\top h(X)$ and pointwise curvature $B_\phi(h,g) = \mathbb{E}[h(X)^\top C_\phi(X) g(X)]$, an exact $L_2$ correction exists iff $C_\phi = 0$ a.s. on the nonatomic part of $P_{0,X}$. In the semiparametric PLM with nonatomic covariates $X$, **every relevant first-order orthogonal moment $\phi = \varepsilon r(D,X)$ has $C_\phi \neq 0$ and therefore infinite correction cost ($c_\phi = \infty$)**. Exact second-order debiasing is unattainable at finite variance!
- **Joint Choice of Moment and Correction (`Theorem 2` `thm:joint`, `Theorem 3` `thm:limit`, `Proposition 4` `prop:frontier`):** When correction costs differ across moments (e.g., binary logit conditional likelihood vs unrestricted efficiency, or DiD with covariate exclusions), the first-order efficient moment $\phi_{\text{eff}}$ is generally **not** second-order optimal:
  $$
  V_{2,n}^* = \frac{1}{n I_{2,n}} = \frac{1}{n I_1} + \frac{1}{n}\min_{a \in \mathcal{A},\,\mathcal{R}k = B_{\phi_{\text{eff}}} + B_a}\left\{\|a\|^2 + \frac{2}{n-1}\|k\|^2\right\}.
  $$
  Allowing remaining relative curvature $\|C_{\text{eff}} + La - M\|_{\text{op}} \le \delta$ yields a unique variance–bias frontier solved by **eigenvalue soft-thresholding** (`Proposition 4`).
- **Automatic Approximate Debiasing — ADA (`Procedure 1`, `Theorems 4–5` `thm:auto-inference`, `thm:nonneg-inference`, `Corollary 3` `cor:plm`):** For the PLM (where exact correction is impossible), `escanciano2026secondorder` introduces all-pairs cross-fitting (splitting into $L$ groups and $B = L(L+1)/2$ pair blocks so each pair $(i,j)$ uses fits trained on $I_b^c$ excluding both $i$ and $j$), constructs candidate kernels $K_{ij,\tau} = p(X_i)^\top \widehat{M}_{b,\tau} p(X_j)$ from both **Ridge** and **Selected Projection (LAR)** families, enforces a variance-inflation budget $\widehat\sigma_\tau^{\star 2} \le c\,\widehat\sigma_{f,\text{base}}^{\star 2}$, and picks the candidate capturing the largest normalized cross-pair residual energy $\widehat{Q}_{a,\tau}$.
  - *Rate gain (`Corollary 3(b)`):* With nested tensor-product B-splines in $q$ dimensions, ADA achieves oracle-equivalent inference whenever Hölder smoothness $s > (1+\sqrt{17})q/16 \approx 0.32q$ (down from $s > q/2$ for first-order DML, and approaching $s > q/4$ if the Gram matrix $G_0$ is known).
  - *Empirical/MC impact (Table 1, $n\in\{500,1000\}$):* Across nonparametric oscillating (`A`, `Local`, `Sparse`, `Two`) and sparse linear (`C1`) PLM designs, standard 5-fold DML 95% coverage collapses to **32–80%**, whereas **ADA restores coverage to 94–97%** and reduces RMSE by **24–47%** relative to DML (failing only in an ultra-rough stress test `Rough` at 74–84% where oscillations exceed dictionary capacity).

| Dimension | First-Order DML (`chernozhukov2018double`) | Non-Gaussian 2-Orthogonal (`mackey2018orthogonal`) | Pairwise U-Stat / ADA (`escanciano2026secondorder`) |
| :--- | :--- | :--- | :--- |
| **Estimating Object** | 1-observation score $\mathbb{P}_n \psi$ | 1-observation higher-moment score $\mathbb{P}_n m$ | Pairwise U-stat $\mathbb{P}_n \phi - \mathbb{U}_n k$ |
| **Distributional Assumption on $T\mid X$** | None (finite moments) | **Requires non-Gaussian $\eta\mid X$** (fails under Gaussianity, Thm. 3) | None (arbitrary semiparametric law) |
| **Exact 2nd-Order Orthogonality in Continuous-Control PLM** | No | Yes if $\eta\mid X$ non-Gaussian & $\mathbb{E}[\eta^r\mid X]$ handled | **Impossible at finite variance** ($c_\phi=\infty$, Cor. 1); uses variance-budgeted approx. |
| **Nuisance Rate / Smoothness Threshold** | $o_p(n^{-1/4})$ each; Hölder $s > q/2$ | $o_p(n^{-1/6})$ in $L_6$ (for $k=2$) | $s > 0.32q$ (est. Gram) / $s > q/4$ (known Gram); valid even with non-negligible $O(n^{-1})$ correction variance (Thm. 5) |
| **Cross-Fitting Geometry** | $K$-fold observation split | $K$-fold observation split | All-pairs block split ($B=L(L+1)/2$ or $L(2L-1)$) excluding both $i$ and $j$ |

---

## 7. 2018–2026 Frontier II: Target Estimand Pathology of PLR/RORR Under Heterogeneity and Continuous Treatments

Even when nuisance estimation is *exact* (zero estimation error), a pivotal 2025–2026 literature warns that Robinson's PLR residuals-on-residuals regression (RORR) can target an unrepresentative or off-support causal parameter once treatment effects are heterogeneous or dose-response curves are nonlinear.

### 7.1 Off-Support Curvature Bias and Coarsened AIPW (`lal2026representative`)
Consider a continuous or integer-valued treatment with a nonlinear dose-response function $Y_i = f(T_i) + g(X_i) + e_i$, $T_i = h(X_i) + u_i$ under unconfoundedness. By the mean value theorem, `lal2026representative` proves (**Proposition 1** `prop:many`) that the probability limit of PLR/RORR is:
$$
\tilde\theta_{\text{RORR}} = \frac{\mathbb{E}[(T_i - h(X_i)) f(T_i)]}{\mathbb{E}[(T_i - h(X_i))^2]} = \mathbb{E}\bigl[\omega_i f'(T_i^*)\bigr], \qquad \omega_i = \frac{(T_i - h(X_i))^2}{\mathbb{E}[(T_i - h(X_i))^2]},
$$
where **$T_i^*$ lies strictly between the observed treatment $T_i$ and its conditional mean $h(X_i)$**—potentially an unobserved or even unrealizable treatment value! Relative to the **Average Causal Derivative (ACD)** $\mathbb{E}[f'(T_i)]$, the asymptotic bias decomposes into two distinct terms:
$$
\tilde\theta_{\text{RORR}} - \mathbb{E}[f'(T_i)] = \underbrace{\mathbb{E}\bigl[\omega_i (f'(T_i^*) - f'(T_i))\bigr]}_{\text{Curvature / off-support bias } A,\; |A|\le L\kappa} + \underbrace{\mathrm{Cov}\bigl(\omega_i, f'(T_i)\bigr)}_{\text{Cond.-variance weighting bias } B},
$$
where $\kappa = \mathbb{E}[|T_i - h(X_i)|^3]/\mathbb{E}[(T_i - h(X_i))^2]$ and $L$ is the Lipschitz constant of $f'$. Under empirically ubiquitous **diminishing returns** ($f'' < 0$) and **right-skewed / zero-inflated treatments**, RORR shifts effective weight rightward onto flat regions of the dose-response curve, creating severe downward bias:
- *Numerical Poisson-log example (Table 1):* True ACD is `0.365`; RORR converges to `0.247` (`-32%` bias even at $N = 10^6$).
- *Netflix empirical application ($N = 4,324,101$ test users, Table 3):* Estimating the effect of `Feature A Usage Rate` on 28-day platform visits, RORR reports `0.021` (SE `0.001`), whereas Coarsened AIPW estimates `0.788` (SE `0.011`)—a **~38–40x discrepancy** because Feature A is zero-inflated with steep positive gains from 0 to low usage and negative slopes at high usage.

To recover the representative ACD without unstable continuous conditional density ratios, `lal2026representative` proposes **Coarsened AIPW**: partition $\mathcal{T}$ into $K$ bins $S_k$ of width $\ell$ (MSE-optimal $K \asymp N^{1/5}$), form cross-fitted bin-level AIPW counterfactual means $\hat\psi_k$, and compute the marginal-distribution-weighted finite difference $\hat\psi = \sum_{k=1}^{K-1} w_k (\hat\psi_{k+1} - \hat\psi_k)/(\bar t_{k+1} - \bar t_k)$. **Theorem 1** (`thrm:aipw`) proves $\hat\psi \overset{p}{\to} \mathbb{E}[f'(T_i)]$ as $N\to\infty, K\to\infty, \ell\to 0$ under uniform bin consistency and positivity $p_k(x)\ge \epsilon \ell$.

### 7.2 When Does PLR-DML *Exactly* Recover the Average Partial Effect? (`schaper2025residualised`)
Complementing `lal2026representative`, `schaper2025residualised` establishes the exact distributional boundary where residualized OLS (R-OLS) and PLR-DML **do** recover the unweighted Average Partial Effect $\mathbb{E}[\partial_{X_i} Y_i]$ despite arbitrary non-additive confounding $Y_i = \sum_{m=0}^M X_i^m g_m(Z_i) + \varepsilon_i$, $X_i = r(Z_i) + \nu_i$ ($\nu_i \perp Z_i$, Assumption 1).

- **Generalized Stein's Lemma (`Theorem 1` `thm:main`, `Lemma 3` `lemma:weights_ROLS`):** The residualized slope $\beta = \mathrm{Cov}(\nu_i, Y_i)/\mathrm{Var}(\nu_i)$ decomposes as a weighted sum of polynomial APEs with weights
  $$
  w_p = \frac{\mathbb{E}[\nu_i^{p+2}] - \mathbb{E}[\nu_i]\mathbb{E}[\nu_i^{p+1}]}{(p+1)\mathrm{Var}(\nu_i)\mathbb{E}[\nu_i^p]}.
  $$
  These weights equal unity for all $0 \le p \le M-1$—so $\beta = \mathbb{E}[\partial_{X_i} Y_i]$ exactly—if and only if $\nu_i$ matches the Gaussian moment recursion up to order $M+1$ (**Assumption 2**): $\mathbb{E}[\nu_i] = 0$ and $\mathbb{E}[\nu_i^{p+2}] = (p+1)\mathbb{E}[\nu_i^2]\mathbb{E}[\nu_i^p]$. For example:
  - $M=1$ (linear in $X$, arbitrary $X \cdot g_1(Z)$ interaction): requires only $\mathbb{E}[\nu_i] = 0$ (and $\nu_i \perp Z_i$, ensuring homoskedastic residual variance).
  - $M=2$ (quadratic in $X$): requires zero skewness ($\mathbb{E}[\nu_i] = \mathbb{E}[\nu_i^3] = 0$).
  - $M=3$ (cubic in $X$): additionally requires mesokurtosis ($\text{Kurt}(\nu_i) = 3$).
  - $M\to\infty$ (nonparametric smooth $g(X,Z)$): requires $\nu_i \sim \mathcal{N}(0, \sigma_\nu^2)$.
- **DML Robustness Over R-OLS (`Lemmas 1–2` `lemma:DML_convergence`, `lemma:DML_APE`):** Naive cross-fitted R-OLS suffers bias $\sqrt{n}\mathbb{E}[(r(Z_i)-\hat r(Z_i))Y_i]/\mathbb{E}[\nu_i^2]$, demanding $\hat r$ converge faster than $n^{-1/2}$. Replacing R-OLS with the standard PLR-DML score restores the product-rate requirement $\varphi_r + \varphi_\ell > 1/2$ and $\sqrt{n}$-asymptotic normality for the **APE** even though the PLR functional form is misspecified.
- **IV Caveat (`Theorem 2` `thm:IV`, Appendix E):** Extending Stein's lemma to endogenous treatments with an instrument $W_i$ requires exceedingly restrictive moment identities tying $W_i$ to $r(W_i, Z_i)$ and $\zeta_i$, which fail for virtually all non-Gaussian or nonlinear first stages.

### 7.3 Unified Synthesis: What Does PLR-DML Estimate Under Nonlinearity?

| DGP Regime | Treatment Residual $\nu = T - \mathbb{E}[T\mid X]$ | PLR-DML Probability Limit | Negative Weights Possible? | Remedy When Target Is Unweighted ATE/ACD |
| :--- | :--- | :--- | :--- | :--- |
| **Correct PLR** ($Y = \theta T + g(X) + \varepsilon$) | Any ($\mathrm{Var}(\nu)>0$) | Exact $\theta_0$ | No | PLR-DML is optimal (or ADA if $s \le q/2$) |
| **Heterogeneous binary $T$** ($Y = \theta(X)T + g(X)+\varepsilon$) | Bernoulli($e(X)$) | $\frac{\mathbb{E}[e(X)(1-e(X))\theta(X)]}{\mathbb{E}[e(X)(1-e(X))]}$ (overlap-weighted) | No (if $e(X)$ correctly modeled); **Yes** if linear misspecified (`kolesar2025nonlinear`, Prop. 6) | AIPW (`chernozhukov2018double`, `ballinari2025dmlirf`) |
| **Nonlinear $f(T)$ + skewed $\nu$** (`lal2026representative`) | Non-Gaussian / skewed / heteroskedastic | $\mathbb{E}[\omega_i f'(T_i^*)]$ (off-support $T_i^*$ & variance-weighted) | No if $\mathbb{E}[T\mid X]$ exact; severe attenuation if $f''<0$, right-skewed | Coarsened AIPW (`lal2026representative`) or density-ratio Riesz (`goncalves2026semiparametriclp`, `chernozhukov2022automatic`) |
| **Nonlinear $g(T,X)$ + Gaussian $\nu \perp X$** (`schaper2025residualised`, `kolesar2025nonlinear`) | $\nu \sim \mathcal{N}(0,\sigma_\nu^2)$ independent of $X$ | **Exact unweighted APE** $\mathbb{E}[\partial_T g(T,X)]$ | No | Standard PLR-DML already identifies exact APE; diagnose residual skewness/kurtosis via Lemma 3 |

---

## 8. Failure Modes and Explicit Ties to `dml_ts` and Manuscript Chapters

### 8.1 Core Failure Modes to Guard Against
1. **Regularization Bias (Non-Orthogonal Plug-In):** Using single residualization (`(Y - g(X) - θD)D`) or naive ML regression adjustment yields $O(n^{-\varphi})$ bias that dominates $O(n^{-1/2})$ sampling error (`chernozhukov2018double`, `ahrens2026introduction`).
2. **Overfitting / Non-Donsker Bias (No Cross-Fitting):** Fitting flexible learners (random forests, GBDT, neural nets) on the same sample used to evaluate the score destroys empirical-process equicontinuity, collapsing coverage to 0% in high-dimensional IV (`ahrens2026introduction`, Table 1) unless specialized stability or VC-localization bounds are proven (Theme 2).
3. **Slow Nuisance Rates ($s \le q/2$):** First-order DML undercovers (32–80%) when both $\hat\ell$ and $\hat m$ fail $o_p(n^{-1/4})$ jointly; exact second-order correction has infinite variance in continuous-control PLR, requiring variance-budgeted pairwise corrections such as ADA (`escanciano2026secondorder`).
4. **Target Estimand Drift Under Nonlinearity:** Applying scalar PLR/RORR to right-skewed continuous treatments (e.g., prices, ad spend, policy shocks) with diminishing returns estimates an off-support variance-weighted derivative rather than the ACD/APE (`lal2026representative`) unless treatment residuals satisfy normal moment matching (`schaper2025residualised`).
5. **Sample-Split Instability & Learner Sensitivity:** Single-split estimates with small $n$ or unstable learners can fluctuate substantially; multiple splits with median aggregation and cross-learner diagnostics are essential (`ahrens2026introduction`).

### 8.2 Mapping to `dml_ts` Implementation and Manuscript Chapters 1–10

| Book Chapter / Repo Component | Current Implementation / Coverage | Direct Link to Theme 1 Literature & Upgrade Path |
| :--- | :--- | :--- |
| **Chapter 1** (*Potential Outcomes and FWL*) & `dml_ts/dml/fwl.py`, `robinson.py` | Derives FWL partialling-out and Robinson's PLR score; implements linear FWL and Robinson residualization. | Cite `frisch1933partial`, `lovell1963seasonal`, `robinson1988rootn`, `ding2021frisch` (finite-sample variance caveats), and `basu2023yule`. |
| **Chapter 2** (*Neyman Orthogonality and DML*) & `dml_ts/dml/double_ml.py` (`double_ml`) | Implements i.i.d. $K$-fold cross-fitted PLR DML (`double_ml(Y, T, X, n_folds=5)`) with influence-function SE. | Anchor in `chernozhukov2018double` (Thms. 3.1, 3.2, 4.1) and `ahrens2026introduction` (regularization vs overfitting decomposition; median aggregation across repeated splits). Add clear subsection on Riesz representation (`chernozhukov2022automatic`, `chernozhukov2022locally`) and the second-order cost frontier (`mackey2018orthogonal`, `escanciano2026secondorder`). |
| **Chapter 3** (*Validation Framework*) & **Chapter 4** (*Cross-Sectional Price Elasticity*) | Validates DML convergence, nuisance $R^2$, and Oster/sensitivity diagnostics on continuous price treatments. | Integrate `lal2026representative` (check whether right-skewed prices + nonlinear demand bias PLR/RORR away from ACD; contrast with coarsened AIPW) and `schaper2025residualised` (diagnostic check of treatment-residual skewness/kurtosis via Lemma 3 to verify APE identification). |
| **Chapter 5** (*Temporal PLR DML*) & `TemporalPLRDML` | Scalar PLR estimator (`Y_t = θ T_t + g(X_t, T_{t-1:t-L}) + ε_t`) using forward temporal CV (`temporalcv`) and Bartlett/Parzen/QS HAC inference. *(Not recursive dynamic g-estimation.)* | Inherits all PLR target-estimand caveats of `lal2026representative` / `schaper2025residualised` and first-order product-rate requirements of `chernozhukov2018double`, now coupled with serial-dependence requirements analyzed in Theme 2. |
| **Chapter 6** (*Panel DML, Rolling Windows, Dynamic G-Estimation*) & `DynamicGEstimationDML` | Implements Lewis–Syrgkanis recursive backward peeling for constant-blip linear SNMM (`θ_1..θ_m`) plus `RollingWindowDML` and `PanelDML`. | Constant-blip linear SNMM corresponds to a sequence of linear orthogonal moments (`chernozhukov2018double` Thm. 3.1); future extension to heterogeneous $\theta_t(X)$ directly invokes `nie2021quasi` / `foster2023orthogonal`. |
| **Chapter 9** (*Heterogeneity Analysis*) | Covers CATE, `CausalForestDML`, BLP, and Policy Trees conceptually and via external EconML workflows *(no native local `dml_ts` implementation of CausalForestDML/BLP/policy trees)*. | Directly grounded in `wager2018estimation`, `athey2019grf`, `nie2021quasi`, and `foster2023orthogonal`, plus `lal2026representative` on distinguishing covariate-driven CATE heterogeneity from dose-response nonlinearity. |
