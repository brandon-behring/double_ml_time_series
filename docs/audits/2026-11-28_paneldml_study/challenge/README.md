# The independent challenge of the PanelDML study (2026-11-29)

These scripts and outputs were written by a fresh agent that was given the frozen protocol,
the harness and the draws of run 1, and none of the study author's conclusions. Its task was
to recompute every verdict from the draws with code of its own and to check the harness
against the protocol. They are kept as it left them, with one change: the path of the study
folder on the machine that ran the study is replaced by the environment variable
`PANELDML_STUDY_DIR` in the scripts, and by `$PANELDML_STUDY_DIR` in the outputs. The scripts
are not linted or formatted to the repository's rules.

`PANELDML_STUDY_DIR` must hold what the study's README describes under "How it is run":

```text
export-branch-fdae411/   git archive fdae411 (arms A, B, C, T; the harness)
export-branch-5d7b79c/   git archive 5d7b79c (the pilot's package; used by b7 only)
export-main-55073a7/     git archive 55073a7 dml_ts (arm Z)
export-snapshot/         git archive refs/snapshots/backlog-2026-11-24 dml_ts (arm S)
run1/draws.csv.gz        results/draws.csv.gz of this study
pilot/                   the pilot's files (b7 only)
challenge/               where the scripts write
```

A script that imports a package needs `PYTHONPATH` set to the export it names; the working
directory alone is not enough, and each such script asserts where `dml_ts` came from.

| Script | What it does | Output |
|---|---|---|
| `a1_describe.py` | Describes the draws file: rows, keys, missing values, the coverage flag recomputed | `a1_describe.txt` |
| `a2_verdicts.py` | Verdicts from the protocol's section 4 alone, with the counts behind each check and a list of every check within 3 Monte Carlo standard errors of its threshold | `a2_verdicts.txt`, `a2_table.csv`, `a2_verdicts.json` |
| `a3_compare_report.py` | Its table against `report.md`, row by row | `a3_compare_report.txt` |
| `b1_data.py` | The harness's panels against a generator written from the protocol's text; the two readings of the two-way cell | `b1_data.txt` |
| `b2_seeds.py` | The seed of every (cell, size, replication) against the protocol's construction | `b2_seeds.txt` |
| `b3_refit.py` | 86 direct refits through the three packages against the stored draws | `b3_refit_*.txt` |
| `b4_oracle_mc.py` and the other `b4_*` | The true-nuisance arms: a noise-only oracle against the stored rows, 1,000,000 replications at each size, later replications of the study's own seed scheme | `b4_*.txt`, `b4_*.json` |
| `b6_interactive.py` | The interactive cell: the limit of each transform's bias by formula and on 400,000 units, and the candidates on growing panels | `b6_interactive.txt` |
| `b7_pilot_vs_run.py` | The pilot's rows against run 1's: what the package's change between them moved | `b7_pilot_vs_run.txt` |
| `b8_candidate_mc.py` | Candidate A with ridge on 20,000 fresh two-way panels at each size | `b8_twoway_*.txt` |
| `b9_misc.py` | The two-way truth without the period effect; a sample of fits with warnings shown; how often the validity rule fails a correct study | `b9_misc.txt` |

The study's author re-ran the findings that the study's README uses (the verdicts, the
noise-only oracle, the 1,000,000 replications and candidate A's 20,000 panels with another
seed, the interactive limits, the pilot comparison, the data checks, and the failure rate
of the validity rule). The re-runs gave the same numbers, or numbers within Monte Carlo
error where the seed was changed; the README quotes both.
