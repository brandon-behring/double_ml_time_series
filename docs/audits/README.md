# Audit Reports

This directory holds current evidence-based audits for the repository.

## Current audits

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
