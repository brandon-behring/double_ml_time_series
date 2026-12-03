# Source checks

Written by `verify_quotes.py --render` from [`quotes.json`](quotes.json); do not edit by hand.

Each entry gives a statement this audit relies on, the work and the version that was read,
the cached file and the line on which the quotation starts, the SHA-256 of that file, and
the quotation as it stands in the source (LaTeX markup included). `verify_quotes.py --cache DIR`
confirms that every quotation occurs in the file with that hash. That the statement follows
from the quotation is this audit's reading, not something the script checks.

The cache is third-party full text and is not in the repository; file names are relative
to the cache folder of the review of 177 works.

## Fold schemes for one series

### `lewis-progressive`

- **Statement:** For one series Lewis and Syrgkanis fit nuisances on earlier blocks only, to keep a martingale structure.
- **Work:** Lewis and Syrgkanis (2021), Double/Debiased Machine Learning for Dynamic Treatment Effects (`lewis2021dynamic`), arXiv:2002.07285v5
- **Where:** `latex/lewis2021dynamic__2002.07285/main.tex:585`
- **SHA-256 of the file:** `1cf7eede64c62e5b361f2add752e307888fc61328d582d615c955231fcbfcfb6`

```latex
To avoid using future samples to train models that will be used in prior samples (which would ruin the martingale structure), we instead propose a progressive nuisance estimation fitting approach, where at every period, all prior blocks are used to train the nuisance models and then they are evaluated on the next block.
```

### `lewis-second-half`

- **Statement:** Their single-series algorithm scores the second half of the blocks only.
- **Work:** Lewis and Syrgkanis (2021), Double/Debiased Machine Learning for Dynamic Treatment Effects (`lewis2021dynamic`), arXiv:2002.07285v5
- **Where:** `latex/lewis2021dynamic__2002.07285/main.tex:620`
- **SHA-256 of the file:** `1cf7eede64c62e5b361f2add752e307888fc61328d582d615c955231fcbfcfb6`

```latex
\FOR{each block $b \in \{B/2, \ldots, B\}$}
```

### `semenova-neighbours`

- **Statement:** Semenova et al. train on the quasi-complement: every block except the held-out block and its immediate neighbours, on both sides.
- **Work:** Semenova, Goldman, Chernozhukov and Taddy (2023), Inference on heterogeneous treatment effects in high-dimensional dynamic panels under weak dependence (`semenova2023orthoml`), arXiv:1712.09988v6
- **Where:** `latex/semenova2023orthoml__1712.09988/main.tex:536`
- **SHA-256 of the file:** `91001c9869a1b40b148879dc03435174fc0a1544135a2eee3de5e892a6a08aee`

```latex
Let $\mathcal{N}(k)$ denote $k$ and its immediate neighbors in $\{1,..,K\}$. Define the quasi-complement of $\mathcal{M}_k$ as $\mathcal{M}^{\text{qc}}_k = \{\mathcal{M}_1,\ldots, \mathcal{M}_K\} \setminus \{\mathcal{M}_{l}: l \in \mathcal{N}(k)\}$
```

### `semenova-fold-count`

- **Statement:** They recommend at least 10 blocks.
- **Work:** Semenova, Goldman, Chernozhukov and Taddy (2023), Inference on heterogeneous treatment effects in high-dimensional dynamic panels under weak dependence (`semenova2023orthoml`), arXiv:1712.09988v6
- **Where:** `latex/semenova2023orthoml__1712.09988/main.tex:540`
- **SHA-256 of the file:** `91001c9869a1b40b148879dc03435174fc0a1544135a2eee3de5e892a6a08aee`

```latex
we recommend $K\geq 10$, to ensure that at least $70\%$ of data is used for this task.
```

### `semenova-mixing`

- **Statement:** The condition behind the left-out neighbours is beta-mixing.
- **Work:** Semenova, Goldman, Chernozhukov and Taddy (2023), Inference on heterogeneous treatment effects in high-dimensional dynamic panels under weak dependence (`semenova2023orthoml`), arXiv:1712.09988v6
- **Where:** `latex/semenova2023orthoml__1712.09988/main.tex:588`
- **SHA-256 of the file:** `91001c9869a1b40b148879dc03435174fc0a1544135a2eee3de5e892a6a08aee`

```latex
If the data sequence $(W_{\cdot, t}: t \geq 1)$ is beta-mixing in $t$, we have that $\gamma ( B_k, B^{\text{qc}}_k) \to 0$, since the blocks are separated by $\lfloor T/(K-1) \rfloor \to \infty$ periods as $T \to \infty$.
```

### `ballinari-two-sided`

- **Statement:** Ballinari and Wehrli train on both sides of the held-out block, less a buffer of k_T observations on each side.
- **Work:** Ballinari and Wehrli (2025), Semiparametric inference for impulse response functions using double/debiased machine learning (`ballinari2025dmlirf`), arXiv:2411.10009v2
- **Where:** `latex/ballinari2025dmlirf__2411.10009/arxiv_paper_version.tex:240`
- **SHA-256 of the file:** `f99ae4b9b94da955d1c30d8bde80fb2087cfc8e6841740cd4235aae9ead9fe85`

```latex
\item Define $\mathcal{T}_{-i} = \{t : t \in \mathcal{T} \wedge \left(t < \inf(\mathcal{T}_i) - k_T \vee t > \sup(\mathcal{T}_i) + k_T\right)\}$
```

### `ballinari-buffer`

- **Statement:** Their buffer covers the horizon and the lags; they suggest 10 or 20 folds and a buffer of one block.
- **Work:** Ballinari and Wehrli (2025), Semiparametric inference for impulse response functions using double/debiased machine learning (`ballinari2025dmlirf`), arXiv:2411.10009v2
- **Where:** `latex/ballinari2025dmlirf__2411.10009/arxiv_paper_version.tex:366`
- **SHA-256 of the file:** `f99ae4b9b94da955d1c30d8bde80fb2087cfc8e6841740cd4235aae9ead9fe85`

```latex
$k_T$ has to be chosen such that samples are not overlapping, i.e. $k_T \geq h$. Similarly, $k_T$ has to take into account possible lagged values in $X_t$. As a guideline, we recommend that practitioners set $K$ to either 10 or 20, and, following \cite{Semenova2023}, use $k_T = \lfloor T / K \rfloor$ as an initial choice.
```

### `yu-buffer`

- **Statement:** Yu et al. separate training and validation blocks by a growing buffer.
- **Work:** Yu, Chen, Du and Li (2026), Semiparametric Inference for Dynamic Causal Effects from Observational Time Series (`yu2026dynamicivts`), arXiv:2609.27531v1
- **Where:** `latex/yu2026dynamicivts__2609.27531/main.tex:250`
- **SHA-256 of the file:** `0457c4db9a2b68281ff50ea2ece7902520dac1dfed816be66c36294dadbd8c2c`

```latex
In each turn, the training set should be separated from the validation set by a growing buffer $b_T$ to reduce the effect of first-order bias of nuisance estimation.
```

### `yu-buffer-rate`

- **Statement:** The buffer grows, and more slowly than the sample.
- **Work:** Yu, Chen, Du and Li (2026), Semiparametric Inference for Dynamic Causal Effects from Observational Time Series (`yu2026dynamicivts`), arXiv:2609.27531v1
- **Where:** `latex/yu2026dynamicivts__2609.27531/main.tex:419`
- **SHA-256 of the file:** `0457c4db9a2b68281ff50ea2ece7902520dac1dfed816be66c36294dadbd8c2c`

```latex
The buffer in \Cref{alg:orthogonal-lpiv} satisfies $b_T\to\infty$ and $b_T/n_h\to0$ as $T\to\infty$.
```

### `yu-two-sided`

- **Statement:** Their nuisances are trained outside the validation fold and its buffer, that is on both sides.
- **Work:** Yu, Chen, Du and Li (2026), Semiparametric Inference for Dynamic Causal Effects from Observational Time Series (`yu2026dynamicivts`), arXiv:2609.27531v1
- **Where:** `latex/yu2026dynamicivts__2609.27531/main.tex:610`
- **SHA-256 of the file:** `0457c4db9a2b68281ff50ea2ece7902520dac1dfed816be66c36294dadbd8c2c`

```latex
for its estimate trained outside validation fold \(\ell\) and its buffer.
```

### `ciganovic-larger-side`

- **Statement:** Reverse cross-fitting trains on the larger side of the series only, and on both sides where the two are equal (the central fold of an odd K); elsewhere it does not train on everything outside the block.
- **Work:** Ciganovic, D'Amario and Tancioni (2026), Double Machine Learning for Time Series (`ciganovic2026dmltimeseries`), arXiv:2603.10999v2
- **Where:** `latex/ciganovic2026dmltimeseries__2603.10999/main.tex:147`
- **SHA-256 of the file:** `30d2c8d91b94932e9327c3b08fff02995d20e538ed6e81d70ccfc062dee2546f`

```latex
RCF drops the smaller side of the auxiliary sample: $D_{\text{aux},k} = D_{L,k}$ if $|D_{L,k}| > |D_{R,k}|$, $D_{\text{aux},k} = D_{R,k}$ if $|D_{R,k}| > |D_{L,k}|$, and $D_{\text{aux},k} = D_{L,k} \cup D_{R,k}$ if $|D_{L,k}| = |D_{R,k}|$.
```

### `ciganovic-fold-rule`

- **Statement:** Folds in the first half are trained on later observations, folds in the second half on earlier ones, the central fold of an odd K on both.
- **Work:** Ciganovic, D'Amario and Tancioni (2026), Double Machine Learning for Time Series (`ciganovic2026dmltimeseries`), arXiv:2603.10999v2
- **Where:** `latex/ciganovic2026dmltimeseries__2603.10999/main.tex:183`
- **SHA-256 of the file:** `30d2c8d91b94932e9327c3b08fff02995d20e538ed6e81d70ccfc062dee2546f`

```latex
If \(K\) is even, the auxiliary sample is \(B_k^R\) for \(k\le K/2\) and \(B_k^L\) for \(k>K/2\). If \(K\) is odd, it is \(B_k^R\) for \(k<(K+1)/2\), \(B_k^L\) for \(k>(K+1)/2\), and \(B_k^L\cup B_k^R\) for the central fold \(k=(K+1)/2\). Thus, nuisance estimation and score evaluation are performed on disjoint observations.
```

### `ciganovic-no-buffer`

- **Statement:** Reverse cross-fitting leaves no buffer.
- **Work:** Ciganovic, D'Amario and Tancioni (2026), Double Machine Learning for Time Series (`ciganovic2026dmltimeseries`), arXiv:2603.10999v2
- **Where:** `latex/ciganovic2026dmltimeseries__2603.10999/main.tex:115`
- **SHA-256 of the file:** `30d2c8d91b94932e9327c3b08fff02995d20e538ed6e81d70ccfc062dee2546f`

```latex
the absence of left-out blocks between auxiliary and main samples maximizes sample usage at moderate number of folds.
```

### `ciganovic-not-independent`

- **Statement:** Its justification is a conditional stability assumption, not independence of the blocks.
- **Work:** Ciganovic, D'Amario and Tancioni (2026), Double Machine Learning for Time Series (`ciganovic2026dmltimeseries`), arXiv:2603.10999v2
- **Where:** `latex/ciganovic2026dmltimeseries__2603.10999/main.tex:327`
- **SHA-256 of the file:** `30d2c8d91b94932e9327c3b08fff02995d20e538ed6e81d70ccfc062dee2546f`

```latex
RCF does not require the auxiliary and main blocks to be independent. Its baseline implementation uses the available observations outside the main block for nuisance estimation, without neighbor-deletion between training and test samples.
```

### `ciganovic-hac`

- **Statement:** Ciganovic, D'Amario and Tancioni pair reverse cross-fitting, which leaves no buffer, with HAC inference.
- **Work:** Ciganovic, D'Amario and Tancioni (2026), Double Machine Learning for Time Series (`ciganovic2026dmltimeseries`), arXiv:2603.10999v2
- **Where:** `latex/ciganovic2026dmltimeseries__2603.10999/main.tex:386`
- **SHA-256 of the file:** `30d2c8d91b94932e9327c3b08fff02995d20e538ed6e81d70ccfc062dee2546f`

```latex
The estimator admits an oracle score linear representation, is $\sqrt{T}$-consistent and asymptotically normal, and supports HAC-consistent inference. These results deliver valid inference without fold independence or buffer gaps between training and main blocks.
```

### `tan-forward-rolling`

- **Statement:** Tan et al. train on a window that ends where the test window starts: forward, rolling, adjacent.
- **Work:** Tan, Zanoria, Chen, Lyu and Cucuringu (2026), Causal Lag Structure Discovery in Confounded Time Series via Orthogonalized Adaptive Estimation (`tan2026causallag`), arXiv:2610.05618v1
- **Where:** `latex/tan2026causallag__2610.05618/main.tex:490`
- **SHA-256 of the file:** `4f23bb2305acef70678dbbd2de179d741285fc8a0db89748c50a791daea73bfb`

```latex
we instead use a \emph{blocked rolling window split}: fold~$k$ trains on the interval $[s_k,\;s_k+n_{\mathrm{train}})$ and tests on $[s_k+n_{\mathrm{train}},\;s_k+n_{\mathrm{train}}+n_{\mathrm{test}})$, with $s_{k+1}=s_k+n_{\mathrm{test}}$ so that folds tile without overlap.
```

### `tan-no-buffer`

- **Statement:** They use no buffer.
- **Work:** Tan, Zanoria, Chen, Lyu and Cucuringu (2026), Causal Lag Structure Discovery in Confounded Time Series via Orthogonalized Adaptive Estimation (`tan2026causallag`), arXiv:2610.05618v1
- **Where:** `latex/tan2026causallag__2610.05618/main.tex:524`
- **SHA-256 of the file:** `4f23bb2305acef70678dbbd2de179d741285fc8a0db89748c50a791daea73bfb`

```latex
We use adjacent windows ($k_T=0$).
```

### `tan-variance`

- **Statement:** They pair the forward layout with the classical OLS variance, not a HAC variance.
- **Work:** Tan, Zanoria, Chen, Lyu and Cucuringu (2026), Causal Lag Structure Discovery in Confounded Time Series via Orthogonalized Adaptive Estimation (`tan2026causallag`), arXiv:2610.05618v1
- **Where:** `latex/tan2026causallag__2610.05618/main.tex:513`
- **SHA-256 of the file:** `4f23bb2305acef70678dbbd2de179d741285fc8a0db89748c50a791daea73bfb`

```latex
Under conditionally homoskedastic innovations this is the correct asymptotic variance, with no HAC correction
```

## Fold geometry

### `gradina-title`

- **Statement:** Gradina's subject is networks and panels.
- **Work:** Gradina (2026), Fold Design for Cross-Fitting on Networks and Panels (`gradina2026folddesign`), arXiv:2612.01764v1
- **Where:** `latex/gradina2026folddesign__2612.01764/main.tex:75`
- **SHA-256 of the file:** `bde3dffa4a891f676bc400d2280336200c1b8376c798e382518df684a5a27a34`

```latex
\title{Fold Design for Cross-Fitting on Networks and Panels}
```

### `gradina-units`

- **Statement:** What is split into folds is units.
- **Work:** Gradina (2026), Fold Design for Cross-Fitting on Networks and Panels (`gradina2026folddesign`), arXiv:2612.01764v1
- **Where:** `latex/gradina2026folddesign__2612.01764/main.tex:88`
- **SHA-256 of the file:** `bde3dffa4a891f676bc400d2280336200c1b8376c798e382518df684a5a27a34`

```latex
Under suitable dependence conditions, cross-fitting keeps double machine learning valid with units split as if independent.
```

### `gradina-panel`

- **Statement:** Its panel is many independent clusters of units over time, not one series.
- **Work:** Gradina (2026), Fold Design for Cross-Fitting on Networks and Panels (`gradina2026folddesign`), arXiv:2612.01764v1
- **Where:** `latex/gradina2026folddesign__2612.01764/main.tex:845`
- **SHA-256 of the file:** `bde3dffa4a891f676bc400d2280336200c1b8376c798e382518df684a5a27a34`

```latex
Each of $g$ independent clusters is a cycle of $m = 12$ units observed for $p = 16$ periods.
```

## Learner selection

### `ballinari-loss`

- **Statement:** Ballinari and Wehrli recommend selecting learners by predictive loss.
- **Work:** Ballinari and Wehrli (2025), Semiparametric inference for impulse response functions using double/debiased machine learning (`ballinari2025dmlirf`), arXiv:2411.10009v2
- **Where:** `latex/ballinari2025dmlirf__2411.10009/arxiv_paper_version.tex:373`
- **SHA-256 of the file:** `f99ae4b9b94da955d1c30d8bde80fb2087cfc8e6841740cd4235aae9ead9fe85`

```latex
In summary, we recommend to estimate and tune multiple different estimators and select the best in terms of the relevant loss function for the problem at hand (e.g. predictive mean squared error).
```

### `ciganovic-tuning`

- **Statement:** Ciganovic et al. argue against tuning on predictive loss alone.
- **Work:** Ciganovic, D'Amario and Tancioni (2026), Double Machine Learning for Time Series (`ciganovic2026dmltimeseries`), arXiv:2603.10999v2
- **Where:** `latex/ciganovic2026dmltimeseries__2603.10999/main.tex:514`
- **SHA-256 of the file:** `30d2c8d91b94932e9327c3b08fff02995d20e538ed6e81d70ccfc062dee2546f`

```latex
Standard predictive tuning may then select a penalty that remains rate-admissible but is poorly suited to second stage inference, for example by over-shrinking the policy equation and attenuating residual treatment variation in finite samples
```

## Long-run variance

### `ballinari-fixed-b`

- **Statement:** Ballinari and Wehrli advise fixed-bandwidth critical values.
- **Work:** Ballinari and Wehrli (2025), Semiparametric inference for impulse response functions using double/debiased machine learning (`ballinari2025dmlirf`), arXiv:2411.10009v2
- **Where:** `latex/ballinari2025dmlirf__2411.10009/arxiv_paper_version.tex:379`
- **SHA-256 of the file:** `f99ae4b9b94da955d1c30d8bde80fb2087cfc8e6841740cd4235aae9ead9fe85`

```latex
For practical applications, we thus advise to use fixed-bandwidth critical values when performing inference.
```

### `lazarus-rule`

- **Statement:** Lazarus et al. recommend a truncation parameter of 1.3 times the square root of T with fixed-b critical values (the exponent 1/2 is flattened by the text extraction).
- **Work:** Lazarus, Lewis, Stock and Watson (2018), HAR Inference: Recommendations for Practice (`lazarus2018har`), a manuscript dated 14 July 2018 (PDF); which circulated version it is was not established
- **Where:** `pdf/lazarus2018har.pdf`
- **SHA-256 of the file:** `8175998586eb78737eaafd6e1053d708a213d5bed31cd749a630a41c71131b6f`

```latex
If Newey-West tests are used, we recommend the truncation parameter rule S = 1.3T1/2 and (nonstandard) fixed-b critical values.
```

## What the partially linear slope estimates

### `schaper-moments`

- **Statement:** With a quadratic dose response the residual-on-residual slope is the average partial effect when the treatment residual has zero mean and zero third moment.
- **Work:** Schäper (2025), Residualised Treatment Intensity and the Estimation of Average Partial Effects (`schaper2025residualised`), arXiv:2502.10301v1
- **Where:** `latex/schaper2025residualised__2502.10301/Residual_OLS_ARXIV.tex:185`
- **SHA-256 of the file:** `25cb3b919decc5a7ec026d96e8477925c0c905e16ef00da81d98903240c8de22`

```latex
is equivalent to the average partial effect of $X_i$ on $Y_i$ if the distribution of $\nu_i$ satisfies the following two moment conditions: \begin{align*} 0 &= E\left[ \nu_{i} \right] = E\left[ \nu_{i}^{3} \right] \end{align*} These conditions hold for the normal distribution or any other distribution that is symmetric around zero.
```

### `schaper-cubic`

- **Statement:** With a cubic term in the outcome equation, Schäper requires in addition that the treatment residual have a kurtosis of 3.
- **Work:** Schäper (2025), Residualised Treatment Intensity and the Estimation of Average Partial Effects (`schaper2025residualised`), arXiv:2502.10301v1
- **Where:** `latex/schaper2025residualised__2502.10301/Residual_OLS_ARXIV.tex:189`
- **SHA-256 of the file:** `25cb3b919decc5a7ec026d96e8477925c0c905e16ef00da81d98903240c8de22`

```latex
If a cubic term of $X$ was to be added to the DGPs in equation (\ref{example_DGP}), the errors would need to satisfy $Kurtosis(\nu_i)=\frac{E\left[ \nu_{i}^{4} \right]}{E^2\left[ \nu_{i}^2 \right]} = 3$, a property defining the class of mesokurtotic distributions
```

### `kolesar-negative-weights`

- **Statement:** With controls, the weights on marginal effects can be negative when the conditional mean of the treatment is nonlinear in the controls.
- **Work:** Kolesár and Plagborg-Møller (2025), Dynamic Causal Effects in a Nonlinear World: the Good, the Bad, and the Ugly (`kolesar2025nonlinear`), arXiv:2411.10415v4
- **Where:** `latex/kolesar2025nonlinear__2411.10415/nonlinear_causal.tex:903`
- **SHA-256 of the file:** `028ef4ad260a34206504d8f579a6e6ca6e335030803f97ebe6c0e4f018b4301a`

```latex
the weights can be negative if the true ``propensity score'' $\pi^*(\vec{w}) \equiv E[X_t \mid \vec{W}_t = \vec{w}]$ is nonlinear
```

### `kolesar-dummies`

- **Statement:** With a saturated set of dummies the weights are positive.
- **Work:** Kolesár and Plagborg-Møller (2025), Dynamic Causal Effects in a Nonlinear World: the Good, the Bad, and the Ugly (`kolesar2025nonlinear`), arXiv:2411.10415v4
- **Where:** `latex/kolesar2025nonlinear__2411.10415/nonlinear_causal.tex:907`
- **SHA-256 of the file:** `028ef4ad260a34206504d8f579a6e6ca6e335030803f97ebe6c0e4f018b4301a`

```latex
If $\vec{W}_{t}$ just consists of a set of mutually exclusive dummies, then linearity of the propensity score comes for free, and the weights are guaranteed to be positive.
```

## Panels

### `wu-demeaning`

- **Statement:** Demeaning across units within a period correlates the data and breaks the independence that cross-fitting relies on.
- **Work:** Wu, Sun and Xiao (2026), Double/Debiased Machine Learning for Continuous Treatment Effects in Panel Data with Endogeneity (`wu2026panelcont`), arXiv:2605.17910v1
- **Where:** `latex/wu2026panelcont__2605.17910/main.tex:99`
- **SHA-256 of the file:** `639e46e11bf3f7f17c9ffffcca7b6082091d9cb0568a1e6d3a3707c56749b981`

```latex
removing time fixed effects requires demeaning across units within each period, an operation that mechanically introduces correlation across the demeaned data and thereby breaks the independence on which standard cross-fitting relies.
```

### `wu-other-fold`

- **Statement:** Their remedy takes the cross-section mean from a different fold.
- **Work:** Wu, Sun and Xiao (2026), Double/Debiased Machine Learning for Continuous Treatment Effects in Panel Data with Endogeneity (`wu2026panelcont`), arXiv:2605.17910v1
- **Where:** `latex/wu2026panelcont__2605.17910/main.tex:199`
- **SHA-256 of the file:** `639e46e11bf3f7f17c9ffffcca7b6082091d9cb0568a1e6d3a3707c56749b981`

```latex
For the fold $\mathcal{F}_k$, we choose another fold $\mathcal{F}_{k^\prime}$, where $k^\prime = \pi(k,\{1,\ldots,K\})$, and then subtract the cross-sectional mean of fold $\mathcal{F}_{k^\prime}$ from each term in \eqref{fd} to eliminate the time fixed effect,
```

### `wu-variance`

- **Statement:** Wu, Sun and Xiao state that their estimators have a valid variance estimator. This audit read neither that estimator nor its proof.
- **Work:** Wu, Sun and Xiao (2026), Double/Debiased Machine Learning for Continuous Treatment Effects in Panel Data with Endogeneity (`wu2026panelcont`), arXiv:2605.17910v1
- **Where:** `latex/wu2026panelcont__2605.17910/main.tex:76`
- **SHA-256 of the file:** `639e46e11bf3f7f17c9ffffcca7b6082091d9cb0568a1e6d3a3707c56749b981`

```latex
Our estimators for contemporaneous, dynamic, and aggregated effects are consistent and asymptotically normal with a valid variance estimator.
```

### `fuhr-variance`

- **Statement:** Fuhr and Papies discourage reading the standard errors of their panel DML estimators and say that a valid variance estimator under cluster and time dependence with cross-fitting is unsettled.
- **Work:** Fuhr and Papies (2024), Double Machine Learning meets Panel Data -- Promises, Pitfalls, and Potential Solutions (`fuhr2024dmlpanel`), arXiv:2409.01266v1
- **Where:** `latex/fuhr2024dmlpanel__2409.01266/05_discussion.tex:15`
- **SHA-256 of the file:** `79d096fe7c3e5e8f6167df379fda5ae85f6096ea1ab8a5b66c5a16e340d9a357`

```latex
(3) We recommend \textit{not} splitting by unit within cross-fitting, at least if the goal is to model the unobserved heterogeneity within the ML prediction steps. (4) We discourage interpreting standard errors or confidence intervals stemming from our considered DML estimators. There is still a lack of clarity about how to obtain valid variance estimators in these settings with both cluster and time dependence, especially in combination with the cross-fitting procedure.
```

### `clarke-cre`

- **Statement:** Clarke and Polselli's simulation: correlated random effects with lasso, bias 0.009, SE/SD 1.235.
- **Work:** Clarke and Polselli (2025), Double machine learning for static panel models with fixed effects (`clarke2025dmlpanel`), arXiv:2312.08174v5
- **Where:** `latex/clarke2025dmlpanel__2312.08174/tabs/06_mc_simul.tex:21`
- **SHA-256 of the file:** `9539d11c23d8b10de2a125a6edf2aed061082534083572bb7ca12470fc26a202`

```latex
DML-Lasso & 0.009 & 0.014 & 1.235
```

### `clarke-fd`

- **Statement:** Exact first differences with lasso: bias 0.005, SE/SD 1.050.
- **Work:** Clarke and Polselli (2025), Double machine learning for static panel models with fixed effects (`clarke2025dmlpanel`), arXiv:2312.08174v5
- **Where:** `latex/clarke2025dmlpanel__2312.08174/tabs/06_mc_simul.tex:30`
- **SHA-256 of the file:** `9539d11c23d8b10de2a125a6edf2aed061082534083572bb7ca12470fc26a202`

```latex
DML-Lasso & 0.005 & 0.008 & 1.050
```

### `clarke-wg`

- **Statement:** The approximate within-group transform with lasso: bias 0.977.
- **Work:** Clarke and Polselli (2025), Double machine learning for static panel models with fixed effects (`clarke2025dmlpanel`), arXiv:2312.08174v5
- **Where:** `latex/clarke2025dmlpanel__2312.08174/tabs/06_mc_simul.tex:40`
- **SHA-256 of the file:** `9539d11c23d8b10de2a125a6edf2aed061082534083572bb7ca12470fc26a202`

```latex
DML-Lasso & 0.977 & 0.977 & 1.120
```

### `clarke-design`

- **Statement:** The table's design: 100 replications, theta 0.5, N = 4000, T = 10.
- **Work:** Clarke and Polselli (2025), Double machine learning for static panel models with fixed effects (`clarke2025dmlpanel`), arXiv:2312.08174v5
- **Where:** `latex/clarke2025dmlpanel__2312.08174/tabs/06_mc_simul.tex:48`
- **SHA-256 of the file:** `9539d11c23d8b10de2a125a6edf2aed061082534083572bb7ca12470fc26a202`

```latex
average values over the total number of Monte Carlo replications ($R=100$). The true target parameter is $\theta = 0.50$; $N=4000$ and $T=10$.
```

### `clarke-folds`

- **Statement:** Five folds.
- **Work:** Clarke and Polselli (2025), Double machine learning for static panel models with fixed effects (`clarke2025dmlpanel`), arXiv:2312.08174v5
- **Where:** `latex/clarke2025dmlpanel__2312.08174/tabs/06_mc_simul.tex:51`
- **SHA-256 of the file:** `9539d11c23d8b10de2a125a6edf2aed061082534083572bb7ca12470fc26a202`

```latex
We use the Neyman-orthogonal PO score and five-fold cross-fitting.
```

### `chiang-k2`

- **Statement:** Chiang et al. cross-fit over K squared pairs of folds.
- **Work:** Chiang, Kato, Ma and Sasaki (2022), Multiway Cluster Robust Double/Debiased Machine Learning (`chiang2022multiwaydml`), arXiv:1909.03489v3
- **Where:** `latex/chiang2022multiwaydml__1909.03489/draft_2020_03_04.tex:248`
- **SHA-256 of the file:** `07783c9d03dc4ce090a5c06b27ec89788a07142c057a78ea2cb78dcb53d507c8`

```latex
we propose a novel $K^2$-fold multiway cross fitting procedure
```

## Time-series experiments

### `lin-conservative`

- **Statement:** In a time-series experiment the HAC variance is conservative for the design-based variance.
- **Work:** Lin and Ding (2025), Unifying regression-based and design-based causal inference in time-series experiments (`lin2025unifyingts`), arXiv:2510.22864v1
- **Where:** `latex/lin2025unifyingts__2510.22864/Time.tex:302`
- **SHA-256 of the file:** `09064454bb6d1c71b244fcb63a5aeabf3e0ef5f932c4238af7504486892272b4`

```latex
the heteroskedasticity and autocorrelation consistent variance estimators provide conservative estimates of the true, design-based variances.
```

### `lin-consistent`

- **Statement:** It is consistent when the treatment probability is constant and the effect is homogeneous over time.
- **Work:** Lin and Ding (2025), Unifying regression-based and design-based causal inference in time-series experiments (`lin2025unifyingts`), arXiv:2510.22864v1
- **Where:** `latex/lin2025unifyingts__2510.22864/Time.tex:665`
- **SHA-256 of the file:** `09064454bb6d1c71b244fcb63a5aeabf3e0ef5f932c4238af7504486892272b4`

```latex
If the treatment probabilities are constant across time ($p_t = p$ for all $t$) and the treatment effects are homogeneous over time ($\tau_{t,k} = \tau_k$ for all $t$ and $k$), then $\mb_{K} = 0$, which implies $\mB_K = 0$. In this case, the HAC variance estimator $\hat \mV$ is consistent for $\mV$
```

## Quotations restored in the review of 177 works

### `bojinov-abstract`

- **Statement:** The source's wording; the evidence card had 'or the number of time periods grows'.
- **Work:** Bojinov, Rambachan and Shephard (2021), Panel Experiments and Dynamic Causal Effects: A Finite Population Perspective (`bojinov2021panel`), arXiv:2003.09915 (v5 is the latest; the cache does not record its version)
- **Where:** `latex/bojinov2021panel__2003.09915/PanelCausalityDraft-QESubmission-April2021-revised.tex:30`
- **SHA-256 of the file:** `b59f291f9500e3d71c33a31ca6ff10aca32e0768e3a288d2ca0d4d8b78892389`

```latex
derive its finite population limiting distribution as either the sample size or the duration of the experiment increases.
```

### `bach-did-abstract`

- **Statement:** The source's wording; the card had 'violations of the conditional parallel trends assumption'.
- **Work:** Bach, Klaassen, Kueck, Mattes and Spindler (2025), Sensitivity Analysis for Treatment Effects in Difference-in-Differences Models using Riesz Representation (`bach2025didsens`), arXiv:2510.09064v1
- **Where:** `latex/bach2025didsens__2510.09064/main.tex:203`
- **SHA-256 of the file:** `91c9efe8ad8e04cc2eece2e00f34926a98a0e1059ac45363caf669cae3a3bb64`

```latex
assesses the robustness of DiD estimates to violations of this assumption due to unobservable confounders
```

### `zheng-abstract`

- **Statement:** The source's wording; the card had 'in which he implied that'.
- **Work:** Zheng (2019), hv-Block Cross Validation is not a BIBD: a Note on the Paper by Jeff Racine (2000) (`zheng2019hvblockbibd`), arXiv:1910.08904v1
- **Where:** `latex/zheng2019hvblockbibd__1910.08904/hv-block.tex:39`
- **SHA-256 of the file:** `80bbc02adbc30ca5e93dc2909eb77eb4b823fa14677a43f422d13b34abe57b69`

```latex
In his paper, he implied that the therein proposed \hv cross-validation is consistent in the sense of
```

### `baiardi-abstract`

- **Statement:** The source's wording; the theme file had 'becomes unreliable'.
- **Work:** Baiardi, Clarke, Naghi and Polselli (2026), Double Machine Learning for Static Panel Data with Instrumental Variables: New Method and Applications (`baiardi2026paneliv`), arXiv:2603.20464v1
- **Where:** `latex/baiardi2026paneliv__2603.20464/main.tex:74`
- **SHA-256 of the file:** `7f906ec0ca6e2a34b7ea07e7523653c543329a03c2214dc75b08ff905a6f45fa`

```latex
become unreliable when instrument validity requires flexibly conditioning on many covariates with potentially non-linear effects.
```

### `semenova-application`

- **Statement:** The application of Semenova et al. is price elasticities of grocery products.
- **Work:** Semenova, Goldman, Chernozhukov and Taddy (2023), Inference on heterogeneous treatment effects in high-dimensional dynamic panels under weak dependence (`semenova2023orthoml`), arXiv:1712.09988v6
- **Where:** `latex/semenova2023orthoml__1712.09988/main.tex:1348`
- **SHA-256 of the file:** `91001c9869a1b40b148879dc03435174fc0a1544135a2eee3de5e892a6a08aee`

```latex
we consider the problem of inference on demand elasticities for grocery products.
```
