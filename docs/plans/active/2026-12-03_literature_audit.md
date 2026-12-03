# Literature audit: what it implies for `dml_ts`, its benchmarks and its property tests

Date: 2026-12-03. Status: **executed, except what "Open" lists.** The record of the
audit is
[`docs/audits/2026-12-03_literature_audit/`](../../audits/2026-12-03_literature_audit/README.md).
This file is the plan as the owner approved it, in the repository's format, with what was done
under each step. The plan's table of implications is not reproduced here; its statements that
execution found wrong are quoted, each with its correction, in
[`corrections.md`](../../audits/2026-12-03_literature_audit/corrections.md), part 3. Where a
step ran differently from the plan, this file says so.

## Context

The request: read all the literature research under `docs/research/` and
`docs/literature_review_2026_12/`, say what it implies for the package, its benchmarks and its
property tests, and audit the earlier attempts skeptically.

Two reviews of the literature had been written on 2 December 2026 in the working copy, one of
161 works and one of 177, each with a full-text cache. Neither was in the repository. The
working copy was at that time the uncommitted tree that the
[backlog landing](2026-11-24_backlog_landing.md) keeps byte-equal to a snapshot, and the two
reviews had changed three tracked files in it.

Before the plan was written, read-only: the claims of every earlier attempt were read; the
statements on which a design decision would rest were re-read in the cached primary sources;
the estimator code was read on `main` at `d6d41c4` with pull request #109; five independent
read-only checks were started (the integrity of each December review, a map of the tests and
benchmarks, a refutation pass on four closed-form predictions, a benchmark design).

## Decisions taken by the owner (3 December 2026)

1. Primary checkout: restore the three changed files from the snapshot and move both review
   folders to the backup area.
2. Deliverables: the audit record, exact oracle tests, a frozen benchmark protocol (no run),
   issue comments and new issues.
3. Both December reviews land in the repository, each corrected and each with errata.
4. Merge pull request #109. Close #84. Close #77 after checking it against the issue text.

The approval authorized the commands of Step 0, the merge and the two closures, commits and
pushes on three new branches and their pull requests, and the listed issue comments and new
issues. It did not authorize merging the three new pull requests.

## Decisions taken by the owner (3 December 2026, second set)

Taken after the first reviews of the record, of the two review folders and of the protocol had
reported.

5. The protocol lands as two frozen files: the protocol, and
   `docs/plans/active/2026-12-03_fold_geometry_predictions.py`, which recomputes its predicted
   values (`--check` compares them with the configuration block at 0.00001). The SHA-256 of
   both is recorded.
6. The pipeline scripts of the review of 177 works (`scripts/provenance/`) are left out of the
   repository, and its errata say so; its checker, `scripts/verify_corpus.py`, lands.
7. Each branch gets a second full review by fresh reviewers after the findings of the first
   have been applied.
8. The issue comments and new issues of Slice L4 are posted when the pull requests open.

## Findings

They are in the audit record and are not repeated here:

- the verdict on each earlier attempt, the method and what was not checked:
  [`README.md`](../../audits/2026-12-03_literature_audit/README.md);
- what the literature implies, set against the code:
  [`implications.md`](../../audits/2026-12-03_literature_audit/implications.md);
- every correction, to the two reviews and to this plan:
  [`corrections.md`](../../audits/2026-12-03_literature_audit/corrections.md).

## Work, in order, and what was done

### Step 0. Primary checkout

Plan: move both review folders to the local backup area of this landing, and restore
`dml_ts/production/causal_monitor.py`, `.gitignore` and `docs/research/README.md` from the
snapshot, with the blobs read from the staged clone so that no git command writes in the
primary checkout.

Done on 3 December 2026. The read-only comparison of the snapshot's tree with the hashes of
the working files reported no differing file and no new file, and `causal_monitor.py` parses.
The three files as they were before the restoration are kept beside the reviews in the backup
area. **Open:** the owner's own `swap.sh --check`, run from outside the tree.

### Step 1. Standing items

- Pull request #109 (the paired stress study) merged with a merge commit: `main` is at
  `5c34138`. The `Tests` workflow passed on that commit.
- #84 closed, with a comment that names pull request #100 and the tests that cover it.
- #77 closed after its script of 30 November was run again on `main`: the three fits agree.

**Out of order:** #109 was merged before Step 0 had run. Step 0 reads the snapshot from the
staged clone and writes only in the primary checkout, and the merge changed `origin/main`
only, so neither depended on the other.

### Slice L1. The audit record, and both reviews landed with errata (docs only)

Branch `docs/literature-audit`. This pull request.

1. This file.
2. `docs/audits/2026-12-03_literature_audit/`: `README.md`, `source-checks.md` (46
   quotations, rendered from `quotes.json`), `corrections.md`, `implications.md`,
   `acquisition-list.md`, `verify_quotes.py`, and the two Crossref tables. The checker's text
   normalisation, its exit status when a quotation is absent and the committed page are tested
   in tier 1 (`test/docs/test_literature_audit_quotes.py`, 20 tests).
3. `docs/research/2026-12-02_dml_time_series_review/` (without `sources/`) and
   `docs/literature_review_2026_12/` (without `raw_papers/`), each corrected in place, with an
   `ERRATA.md` and a notice at the top of its README, and with the paths of the computer of
   the search removed. The repository is public. The unredacted originals and both caches stay
   in the local backup area. A read-only review of the two folders found statements the
   corrections had missed and residue that should not be published (hashes and sizes of files
   held before the search, a database connection string, the URLs of six third-party pages,
   descriptions of the local library); each was corrected or removed and is listed in the
   errata. The pipeline scripts of the review of 177 works were then left out (decision 6).
4. All 108 DOIs of the review of 177 works queried at Crossref: all resolve, one was wrong and
   is corrected, and the DOI put in its place was queried as well.
   `docs/literature_review_2026_12/scripts/verify_corpus.py` takes `--raw-papers DIR` and no
   longer reports more than it checks.
5. `.gitignore` (both cache folders), `docs/research/README.md`, `docs/audits/README.md`,
   `CHANGELOG.md`, `docs/CURRENT_STATUS.md`.
6. `.gitleaks.toml`, in a commit of its own: the hook's `generic-api-key` rule flagged the 67
   `"bibkey": "<key>"` fields of `quotes.json` and `corpus_master.json`, all citation keys.
   They are allowed by a line regex, not by path, so every other line of the two files is
   still scanned; the hook's binaries were checked on planted files.

The stop rule of the plan (a defect of the review of 177 works that corrections cannot cure,
such as a registry that does not match its cache) was not triggered: the registry matches the
cache.

### Slice L2. Exact oracle tests (tests only)

Branch `test/literature-oracles`, pull request #111. 25 tests, no package change:

- `test/dml/test_scientific_oracles.py` (8): negative weights under a linear treatment
  regression; the quadratic dose response with symmetric and skewed treatment residuals, and
  a cubic.
- `test/dml/test_formula_contracts.py` (4): the expectation of the Bartlett estimate at the
  automatic bandwidth on AR(1) scores.
- `test/dml/test_panel_cross_fold_dependence.py` (13): the covariance that period means of
  the training units leave between held-out residuals, and the shortfall of the
  unit-clustered standard error that follows in one stripped design.

The refutation pass confirmed the closed forms of the first and third file. It corrected
0.858 to 0.8496 (pinned by the second file), 0.963 to 0.932 for the Lazarus rule (pinned by no
test) and 0.933 to 0.928 (pinned by the third file)
([corrections](../../audits/2026-12-03_literature_audit/corrections.md), part 3). A read-only
review of the branch then found no wrong constant and several statements wider than their
tests; those were narrowed before the pull request opened. The feedback test for the series
mode of the dynamic g-estimator stays with #50, as planned.

### Slice L3. Fold-geometry protocol, frozen, not run (docs only)

Branch `docs/fold-geometry-protocol`, pull request #112. Two files (decision 5; the plan
named one): `docs/plans/active/2026-12-03_fold_geometry_protocol.md` and
`docs/plans/active/2026-12-03_fold_geometry_predictions.py`. Their SHA-256 as frozen:

```text
040772fe14073158c51d84bbfc3325a1320502876581075a792ece71df3a1eea  docs/plans/active/2026-12-03_fold_geometry_protocol.md
bcf7bba407118bbeb33ee2fd22fd70b121ef3e071712036c3b4368f18f59f980  docs/plans/active/2026-12-03_fold_geometry_predictions.py
```

The second file was written by the independent check of the predicted values, not by the
author of the protocol, and is not under test. The protocol records its SHA-256 as well.

Nothing has been run under it. The driver, its configuration, the pilot and the run are a
tracked follow-up; the driver's configuration enters the protocol as a dated amendment before
any run on the master seed.

### Slice L4. Issue comments and new issues

Done on 3 December 2026, after pull requests #112 and #113 had opened (decision 8). The issues
came first, and each issue and comment links to the commit of this branch that holds the
record:

- New tracked issues: #114, the missing literature on few clusters, cluster variance and the
  block bootstrap (`documentation`, P2); #115, a replay of Clarke and Polselli's simulation
  table with `PanelDML` (`improvement`, P2); #116, the fold-geometry study's driver, pilot and
  run (`improvement`, P2); #117, one canonical literature registry (`improvement`, P3).
- Comments on #110, #54, #53, #55, #56 and #57, each with `file:line`, the source passage and
  links to the audit record. Each posted text was read back and equals its draft; every link to
  a file of the repository resolves at its commit.

## Choices made by judgment

- Three pull requests (docs, tests, protocol), not one.
- Both reviews are redacted before they land, because the repository is public.
- Wrong statements are corrected in place and listed in an `ERRATA.md`; the uncorrected text
  is kept only in the local backup area.
- Known defects are pinned by passing tests that state the measured value, not by
  expected-failure markers.
- The protocol is delivered without a driver, a pilot or a run.
- Two new issues beyond the two the owner named: the study's driver and run, and one
  canonical literature registry.
- Pull request #109 was merged with a merge commit, as #100 was.

## Verification

- Step 0: no difference against the snapshot.
- L1: no file of either cache is in the commit; a scan for paths of the computer of the
  search and for contact addresses returns nothing in the files this pull request adds; every
  relative link and anchor in the three folders resolves; `verify_quotes.py --cache` reports 46 of 46;
  `verify_corpus.py --raw-papers` passes; the hooks pass.
- L2: each new test shown to fail when its expected constant is perturbed; the full local gate
  on the branch head; `docs/CURRENT_STATUS.md` updated from that output.
- L3: a fresh check of every prediction against the cached passages and the derivation; the
  hashes above, each equal to `sha256sum` of the committed file; `--check` of the predictions
  script exits 0.
- Each slice: one fresh read-only review for overclaims before its pull request opened. For L1
  the findings of that review were applied to the record before the pull request opened; two
  of them are named in `corrections.md`, part 3. For L1 and L3, after the findings of the first
  reviews had been applied, a second full review by fresh reviewers (decision 7): for L1, one
  of this record and one of the two review folders against the unredacted originals; for L3,
  one for overclaims and one for the arithmetic of the predictions. None found a blocker, so no
  third round was run. Each finding was checked against the files before it was applied. All
  were applied but one: the review of the folders asked to qualify a note that the end-to-end
  review of 22 November is "not in the repository yet"
  (`docs/research/2026-12-02_dml_time_series_review/topics/randomized-time-and-dependence.md:9`);
  the commit that holds it is on no branch of the remote, so the note stands. The predictions
  script of L3 was not edited after it was written; where a finding concerned it, the protocol
  states the limitation (its section 11).
- The machine was restarted on 3 December 2026 while the first reviews' findings were being
  applied, and the working copies of the reviewers' "before" trees were lost. The second
  review of the two folders therefore compared them with the unredacted originals in the backup
  area.

## Constraints that governed execution

- The primary checkout is not written to, Step 0 excepted.
- Every multi-process run under a memory scope of 40 GiB without swap, at most 16 processes,
  one heavy job at a time.
- No new methodology claim without an executable test; no estimator feature added to run a
  study.
- Cached papers are data: read in isolated mode, never executed, never committed.
- Lookups at Crossref and arXiv send public identifiers only.

## Open

- The owner's `swap.sh --check` (Step 0).
- The three pull requests await the owner's review and merge.
- The follow-ups that #114 to #117 name.
