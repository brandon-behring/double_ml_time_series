# Audit Reports

This directory holds current evidence-based audits for the repository.

## Current audits

- [2026-12-27 The learner defaults of 1.2.0: two studies](2026-12-27_learner_defaults/README.md)
  — why `RollingWindowDML` keeps the forest when four other estimators get `"ridge_boosting"`:
  under a rule fixed before the first fit, on the 100 series of Chapter 6's study of rolling
  windows, the new learner has the larger error (an RMSE of 0.180 against 0.135 over 700 windows).
  And a measured case of a limit of `"ridge_boosting"` and `"lasso"`: with 150 controls for 200
  rows the two penalties that they choose apart multiply the effect by 0.92 and 0.89. The two
  names without that limit are no remedy there: their intervals cover in 56% and 50% of the 48
  datasets.
- [2026-12-27 Candidates for two repairs: the too-short interval (#54) and few treated rows (#81)](2026-12-27_default_candidates/README.md)
  — two exploratory measurements with the default learner of 1.2.0, which fix no default and no
  printed number. With errors at an autocorrelation of 0.95 the default interval of
  `TemporalPLRDML` covers in 68.1% to 83.4% of 1,000 series when every default is kept. With one
  lag of the outcome and of the controls and two-sided folds it covers in 88.5% to 92.5%. Where
  few rows carry the treatment, none of 15 intervals reaches 90% in each of the 14 designs with
  white errors, 5 reach it in each of the 12 designs in which the estimator gives no warning, and
  none reaches it in each of the 4 designs with persistent errors.
- [2026-12-26 Fold geometry for one series](2026-12-26_fold_geometry/README.md)
  — when the way the folds are cut biases an estimate, and how often seven intervals cover on
  seventeen fold layouts: 625 rules, frozen before the script that judges them was written. None
  failed, and 21 are undetermined, 18 of them on the forest. Training rows can leak from either side
  of a scored row; for ridge on two controls the leak was small at 1,000 rows, and a buffer gained
  nothing. One deviation from the protocol: a trial of a test drew 16 samples with the master seed
  before the run.
- [2026-12-23 Double machine learning beside other methods](2026-12-23_method_comparison/README.md)
  — 28 cells of 400 simulated datasets under a protocol frozen before the run: independent rows,
  one series, impulse responses, a panel and treatments in several periods, each with
  regressions, selection, weighting, matching or autoregressions beside DML. The folder also holds
  the National Supported Work comparison, the small studies behind the tables of the book, and the
  scripts that write those tables and draw the figures. All 23 predictions held, but seven of them
  narrowly, and a pilot had shown the outcome of twelve in whole or in part.
- [2026-12-03 Literature audit](2026-12-03_literature_audit/README.md)
  — the two literature reviews of 2 December 2026 checked and corrected (27 corrections, each
  review with errata), 46 quotations from cached sources that a program checks against the
  cache, all 108 DOIs of one review queried at Crossref, and what the literature implies for
  the fold schemes, the HAC interval and the panel variance, by issue. Most statements of the
  two reviews were not checked. No study was run; one test of the audit's oracle pull request
  averages over 2,000 random treatment paths.
- [2026-11-30 Paired stress study of the estimators](2026-11-19_time_series_dml/10-property-tests-and-falsification.md)
  — four scenarios of 500 replications under a protocol frozen before the run and amended twice
  after its reviews; what the weekly check of it checks, and that it does not check the
  coverage of the HAC or the panel intervals.
- [2026-11-29 Chapters 6 and 8 recomputed with the redesigned PanelDML](2026-11-29_chapters_6_8/README.md)
  — the runs under a protocol frozen before them, every complete listing run as printed, and
  the output blocks, the tables and 65 phrases that quote numbers compared with the runs in
  both editions; the break test of Exercise 8.2 run again without the break.
- [2026-11-28 PanelDML study: three nuisance treatments against a frozen protocol](2026-11-28_paneldml_study/README.md)
  — two byte-identical runs (180,300 rows each) and an independent challenge. Not valid by the
  protocol's own rule, by one replication; no candidate would pass in any case. On
  2026-11-29 the owner decided what is supported: `basis_within` with a cross-validated
  linear learner.
- [2026-11-22 Mathematical review of assumptions, estimands, learners, folds and inference](2026-11-22_mathematical_review/README.md)
- [2026-11-22 ACIC coverage study across 3,200 known-effect datasets](2026-11-22_acic_coverage/README.md)
- [2026-11-21 Adversarial audit of estimands, learners, forward evaluation and uncertainty](2026-11-21_evaluation_methods/README.md)
- [2026-11-19 Time-series DML audit and empirical replications](2026-11-19_time_series_dml/README.md)
- [Classical benchmarks and time-forward validation in simulations and pricing experiments](2026-11-19_time_series_dml/README.md#classical-benchmarks-and-time-forward-validation)
- [When does DML earn its place? Adversarial review and matched comparisons](2026-11-19_time_series_dml/adversarial/README.md)
- [Rolling causal-effect forecasts, calibration and held-out evidence](2026-11-19_time_series_dml/rolling/README.md)
- [Prospective effect forecasts for cricket and the General Social Survey](2026-11-19_time_series_dml/prospective/README.md)

The collection covers the working checkout and committed main, the manuscript and
web edition, fresh verification results, the research ledgers, four public-data pilots, and ten [external published-result replays](2026-11-19_time_series_dml/11-external-replication-benchmarks.md). The [substantive reanalyses](2026-11-19_time_series_dml/12-historical-causal-questions.md) examine what those designs can teach about five historical causal questions. The [forward-validation study](2026-11-19_time_series_dml/13-forward-causal-validation.md) compares frozen effects with later experiments and checks what data were actually available. All 600 joint 401(k) refits completed on November 20. The opening
report orders the findings by manuscript revision, research
priority and software readiness.

The [public-data comparison](2026-11-19_time_series_dml/README.md#four-further-tests-with-public-research-data) adds results on retail recommendations, bracero exclusion, teacher pay and weatherization.

Not every file these folders refer to is in the repository, and the reports describe the
November working copy, not `main`. Fifteen files of these folders that call the redesigned
`PanelDML` or report numbers of the November working copy are held, recorded file by file in
the [plan](../plans/active/2026-11-24_backlog_landing.md). Which of them land and which are archived is
in the [roadmap review](../plans/active/2026-12-25_roadmap_review.md), section 10.3. One of them,
`insurance-rolling.csv`, is superseded by the rolling outputs of
[the Chapters 6 and 8 audit](2026-11-29_chapters_6_8/README.md), which also supersedes the
reports' claims about those chapters. Three files that reproduce a provider's rows
without a licence that grants redistribution are held and are listed, with the licences and
attributions of the files that are here, in [`DATA_SOURCES.md`](DATA_SOURCES.md). That note
also names four files that are here by the owner's decision although their sources state no
licence that grants redistribution.

## Scripts written for the learners of 1.1.4

Release 1.2.0 changes what the names `"ridge"` and `"lasso"` stand for, and which learner
`double_ml`, `double_ml_interactive`, `TemporalPLRDML` and `DynamicGEstimationDML` fit when none
is named (the changelog, "the learners behind the names"). The reports of the folders above state
the numbers of the learners of 1.1.4: `Ridge(alpha=1.0)` for `"ridge"`,
`Lasso(alpha=0.1, max_iter=2000)` for `"lasso"`, and the learner that is still named
`"random_forest"` where `double_ml` or `TemporalPLRDML` is called without a learner.

Two scripts whose study a test replays now pass the learners of 1.1.4 as objects:
`scripts/validate_falsification.py` (the paired stress study, Amendment 3 of its protocol) and
`2026-11-22_mathematical_review/checks.py`.

Fourteen scripts were left as they were written, and were not run again. Each names `"ridge"` or
`"lasso"`, or calls an estimator without a learner, and no test that runs here replays its fits:
either there is no such test, or the test needs data that are not in the repository. With
release 1.2.0 these scripts fit other learners than their reports describe.

- `2026-11-19_time_series_dml/`: `chapter5_check.py` (`"ridge"`, and `TemporalPLRDML` without a
  learner), `classical/impulse.py`, `external/questions/energy.py`,
  `external/sequential/italy.py`, `external/taxes_water/replay.py`, `pilots/bike.py`,
  `pilots/california.py` and `pilots/iflex_temporal.py`
- `2026-11-21_public_data_extensions/checks/bike_temporal_plr.py`
- `2026-11-28_errata_65/`: `checks.py` (`double_ml` without a learner) and
  `experiment_3_3_diagnosis.py` (`"ridge"`, and `double_ml` without a learner)
- `2026-11-28_paneldml_study/`: `few_treated_units.py` (`"ridge"` in `PanelDML`) and
  `supplementary_checks.py` (`"ridge"` and `"lasso"` in `PanelDML`)
- `scripts/mc_insurance_pricing.py` (`"ridge"` in `RollingWindowDML`)

The list was made from every call of an estimator in the scripts of these folders and of
`scripts/`. A script that runs the code of a listed script, or the listings of a chapter as
printed, follows what it runs: `2026-11-29_chapters_6_8/break_test_without_break.py` runs the
draws of `scripts/mc_insurance_pricing.py`, and several scripts of `2026-11-28_errata_65` and
`2026-11-29_chapters_6_8` run listings.

The studies behind the tables of the book (`2026-12-23_method_comparison/chapter_studies.py`) and
the listings of the chapters name `"ridge"` too. They wait for the stage in which the numbers of
the book are measured again, which the [plan](../plans/active/2026-12-24_follow_ups.md) records.

## Empirical and simulation checks

The [public-data experiments](2026-11-21_public_data_extensions/README.md) use bicycle demand, household electricity offers, ride counts and a repeated cooperation game to test recovery of known effects, treatment timing and inference under shared assignment. The collection includes the analysis scripts, reference estimates and input checksums.

The [checks behind the manuscript errata of issue #65](2026-11-28_errata_65/README.md) run the
corrected listings of Appendix A and of Chapters 1 and 3 as printed, check Chapter 10's
statements against the package, and trace the coverage of Experiment 3.3 with the default
forest (77% to 82%, against 93% to 95% with ridge) to a bias that depends on each dataset's
coefficients.

## Superseded Audits

- [2026-05-30 Repo Quality And Methodology Audit](2026-05-30_repo_quality_methodology_audit.md)
  records the May gates and remediation. Its single-chapter web baseline,
  pre-migration namespace and deferred dynamic estimator belong to that snapshot.
- [2026-05-02 Repo Quality And Methodology Audit](2026-05-02_repo_quality_methodology_audit.md)
  — the first truth-first audit (findings F1–F16). Superseded by the 2026-05-30 audit;
  kept in place for history and because web Chapter 1 provenance references its path.
  13 of its 16 findings are now CLOSED.

## Future Audit Rule

When a newer audit supersedes this one:

1. Add the new file as `YYYY-MM-DD_short_scope.md`.
2. Update this README's list of current audits.
3. State which older claims are still valid and which are superseded.
4. Keep command evidence, source links, unresolved questions, and assumptions in
   the audit itself.
