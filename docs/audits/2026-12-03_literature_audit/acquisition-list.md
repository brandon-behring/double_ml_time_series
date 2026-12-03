# Acquisition list

By title, neither December review holds a work on inference with few clusters, on cluster
variance beyond Chiang, Kato, Ma and Sasaki, or on the block bootstrap
([`implications.md`](implications.md), section 10, gives the search); one title of the review
of 161 works, on small samples and short panels, is a candidate that was not read. This list
names 35 works to obtain and read before any text of the repository cites that literature.

**None of these works was read for this audit.** The list was drawn up from memory of the
field, and memory was wrong about three of the 33 DOIs first tried. Each entry was therefore
checked against Crossref on 3 December 2026: the DOI resolves, and the title, authors, year and
venue below are Crossref's. The check says that the work exists as described. It says nothing
about what the work shows or whether it applies here.

- The machine-readable record is [`acquisition-checks.csv`](acquisition-checks.csv), with the
  title similarity and how each DOI was found.
- None of the 35 is in `bibliography.bib`, in `docs/research/bib_ledger.yml`, or in the
  registry or the catalogue of either December review (searched by DOI and by title).
- The list is a starting point and is not a survey: a search of the literature may add works
  and drop some of these.
- Crossref's year is the year of first publication it records, which can precede the issue.

## Few clusters (15)

Inference with few clusters. Bears on #110 and #81: the PanelDML study has a cell of 20 units and the stress study's panel has 24, and `PanelDML` applies a normal critical value to a CR1 variance.

| Authors | Year | Title | Venue | DOI | Read |
|---|---:|---|---|---|---|
| Cameron; Gelbach; Miller | 2008 | Bootstrap-Based Improvements for Inference with Clustered Errors | Review of Economics and Statistics | [10.1162/rest.90.3.414](https://doi.org/10.1162/rest.90.3.414) | not read |
| Colin Cameron; Miller | 2015 | A Practitioner’s Guide to Cluster-Robust Inference | Journal of Human Resources | [10.3368/jhr.50.2.317](https://doi.org/10.3368/jhr.50.2.317) | not read |
| Imbens; Kolesár | 2016 | Robust Standard Errors in Small Samples: Some Practical Advice | Review of Economics and Statistics | [10.1162/rest_a_00552](https://doi.org/10.1162/rest_a_00552) | not read |
| Pustejovsky; Tipton | 2017 | Small-Sample Methods for Cluster-Robust Variance Estimation and Hypothesis Testing in Fixed Effects Models | Journal of Business & Economic Statistics | [10.1080/07350015.2016.1247004](https://doi.org/10.1080/07350015.2016.1247004) | not read |
| MacKinnon; Nielsen; Webb | 2023 | Cluster-robust inference: A guide to empirical practice | Journal of Econometrics | [10.1016/j.jeconom.2022.04.001](https://doi.org/10.1016/j.jeconom.2022.04.001) | not read |
| Canay; Romano; Shaikh | 2017 | Randomization Tests Under an Approximate Symmetry Assumption | Econometrica | [10.3982/ecta13081](https://doi.org/10.3982/ecta13081) | not read |
| Ibragimov; Müller | 2010 | t -Statistic Based Correlation and Heterogeneity Robust Inference | Journal of Business & Economic Statistics | [10.1198/jbes.2009.08046](https://doi.org/10.1198/jbes.2009.08046) | not read |
| Conley; Taber | 2011 | Inference with “Difference in Differences” with a Small Number of Policy Changes | Review of Economics and Statistics | [10.1162/rest_a_00049](https://doi.org/10.1162/rest_a_00049) | not read |
| Canay; Santos; Shaikh | 2021 | The Wild Bootstrap with a “Small” Number of “Large” Clusters | The Review of Economics and Statistics | [10.1162/rest_a_00887](https://doi.org/10.1162/rest_a_00887) | not read |
| Hansen; Lee | 2019 | Asymptotic theory for clustered samples | Journal of Econometrics | [10.1016/j.jeconom.2019.02.001](https://doi.org/10.1016/j.jeconom.2019.02.001) | not read |
| Bester; Conley; Hansen | 2011 | Inference with dependent data using cluster covariance estimators | Journal of Econometrics | [10.1016/j.jeconom.2011.01.007](https://doi.org/10.1016/j.jeconom.2011.01.007) | not read |
| Carter; Schnepel; Steigerwald | 2017 | Asymptotic Behavior of a t-Test Robust to Cluster Heterogeneity | The Review of Economics and Statistics | [10.1162/rest_a_00639](https://doi.org/10.1162/rest_a_00639) | not read |
| Abadie; Athey; Imbens; Wooldridge | 2022 | When Should You Adjust Standard Errors for Clustering? | The Quarterly Journal of Economics | [10.1093/qje/qjac038](https://doi.org/10.1093/qje/qjac038) | not read |
| Djogbenou; MacKinnon; Nielsen | 2019 | Asymptotic theory and wild bootstrap inference with clustered errors | Journal of Econometrics | [10.1016/j.jeconom.2019.04.035](https://doi.org/10.1016/j.jeconom.2019.04.035) | not read |
| Roodman; Nielsen; MacKinnon; Webb | 2019 | Fast and wild: Bootstrap inference in Stata using boottest | The Stata Journal: Promoting communications on statistics and Stata | [10.1177/1536867x19830877](https://doi.org/10.1177/1536867x19830877) | not read |

## Cluster variance in panels and multiway arrays (9)

Cluster variance in panels and multiway arrays. Bears on #110. Whether any of these treats a variance under cross-fitting with period effects estimated on the training folds is not known, because none was read; that question is the search to make when they are read. A work that is already cached, Wu, Sun and Xiao, states a variance estimator for panel estimators with changed folds (`wu-variance` in the [source checks](source-checks.md)); that estimator was not read either.

| Authors | Year | Title | Venue | DOI | Read |
|---|---:|---|---|---|---|
| Menzel | 2021 | Bootstrap With Cluster‐Dependence in Two or More Dimensions | Econometrica | [10.3982/ecta15383](https://doi.org/10.3982/ecta15383) | not read |
| Davezies; D’Haultfœuille; Guyonvarch | 2021 | Empirical process results for exchangeable arrays | The Annals of Statistics | [10.1214/20-aos1981](https://doi.org/10.1214/20-aos1981) | not read |
| MacKinnon; Nielsen; Webb | 2019 | Wild Bootstrap and Asymptotic Inference With Multiway Clustering | Journal of Business & Economic Statistics | [10.1080/07350015.2019.1677473](https://doi.org/10.1080/07350015.2019.1677473) | not read |
| Arellano | 1987 | PRACTITIONERS’ CORNER: Computing Robust Standard Errors for Within‐groups Estimators * | Oxford Bulletin of Economics and Statistics | [10.1111/j.1468-0084.1987.mp49004006.x](https://doi.org/10.1111/j.1468-0084.1987.mp49004006.x) | not read |
| Hansen | 2007 | Asymptotic properties of a robust variance matrix estimator for panel data when is large (as Crossref gives it; a letter is missing) | Journal of Econometrics | [10.1016/j.jeconom.2006.10.009](https://doi.org/10.1016/j.jeconom.2006.10.009) | not read |
| Stock; Watson | 2008 | Heteroskedasticity-Robust Standard Errors for Fixed Effects Panel Data Regression | Econometrica | [10.1111/j.0012-9682.2008.00821.x](https://doi.org/10.1111/j.0012-9682.2008.00821.x) | not read |
| Thompson | 2011 | Simple formulas for standard errors that cluster by both firm and time | Journal of Financial Economics | [10.1016/j.jfineco.2010.08.016](https://doi.org/10.1016/j.jfineco.2010.08.016) | not read |
| Cameron; Gelbach; Miller | 2011 | Robust Inference With Multiway Clustering | Journal of Business & Economic Statistics | [10.1198/jbes.2010.07136](https://doi.org/10.1198/jbes.2010.07136) | not read |
| Chiang; Hansen; Sasaki | 2026 | Standard Errors for Two-Way Clustering with Serially Correlated Time Effects | Review of Economics and Statistics | [10.1162/rest_a_01507](https://doi.org/10.1162/rest_a_01507) | not read |

## Block bootstrap (11)

The block bootstrap and its relatives. Bears on #81 and on any interval for one series that does not rest on a kernel estimate.

| Authors | Year | Title | Venue | DOI | Read |
|---|---:|---|---|---|---|
| Kunsch | 1989 | The Jackknife and the Bootstrap for General Stationary Observations | The Annals of Statistics | [10.1214/aos/1176347265](https://doi.org/10.1214/aos/1176347265) | not read |
| Politis; Romano | 1994 | The Stationary Bootstrap | Journal of the American Statistical Association | [10.1080/01621459.1994.10476870](https://doi.org/10.1080/01621459.1994.10476870) | not read |
| Politis; White | 2004 | Automatic Block-Length Selection for the Dependent Bootstrap | Econometric Reviews | [10.1081/etc-120028836](https://doi.org/10.1081/etc-120028836) | not read |
| Patton; Politis; White | 2009 | Correction to “Automatic Block-Length Selection for the Dependent Bootstrap” by D. Politis and H. White | Econometric Reviews | [10.1080/07474930802459016](https://doi.org/10.1080/07474930802459016) | not read |
| Lahiri | 1999 | Theoretical comparisons of block bootstrap methods | The Annals of Statistics | [10.1214/aos/1018031117](https://doi.org/10.1214/aos/1018031117) | not read |
| Lahiri | 2003 | Resampling Methods for Dependent Data | Springer Series in Statistics | [10.1007/978-1-4757-3803-2](https://doi.org/10.1007/978-1-4757-3803-2) | not read |
| Gonçalves | 2011 | THE MOVING BLOCKS BOOTSTRAP FOR PANEL LINEAR REGRESSION MODELS WITH INDIVIDUAL FIXED EFFECTS | Econometric Theory | [10.1017/s0266466610000630](https://doi.org/10.1017/s0266466610000630) | not read |
| Shao | 2010 | The Dependent Wild Bootstrap | Journal of the American Statistical Association | [10.1198/jasa.2009.tm08744](https://doi.org/10.1198/jasa.2009.tm08744) | not read |
| Paparoditis; Politis | 2001 | Tapered block bootstrap | Biometrika | [10.1093/biomet/88.4.1105](https://doi.org/10.1093/biomet/88.4.1105) | not read |
| Hall; Horowitz; Jing | 1995 | On blocking rules for the bootstrap with dependent data | Biometrika | [10.1093/biomet/82.3.561](https://doi.org/10.1093/biomet/82.3.561) | not read |
| Gonçalves; White | 2004 | Maximum likelihood and the bootstrap for nonlinear dynamic models | Journal of Econometrics | [10.1016/s0304-4076(03)00204-5](https://doi.org/10.1016/s0304-4076(03)00204-5) | not read |
