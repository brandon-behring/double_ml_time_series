# Errata to the review of 161 works

This review was written in one automated pass on 2 December 2026. It was audited on
3 December 2026 ([audit record](../../audits/2026-12-03_literature_audit/README.md)) and landed
in the repository with the corrections below made in place. The uncorrected text is not in the
repository.

- Part 1 lists every statement that was corrected: what it said, what it says now, and the
  evidence.
- Part 2 lists what was changed for publication without changing a statement.
- Part 3 lists what is known to be wrong, unchecked or incomplete and was left as it is.

An independent integrity check of 3 December 2026 recomputed every count of the README,
compared all 254 cached files with their recorded SHA-256, opened every PDF and LaTeX source to
confirm that it is the catalogued work, resolved every relative link, and compared fourteen
groups of statements with the cached text. It found no file holding the wrong work and no
count that does not recompute. Parts 1 and 3 hold what it did find. Evidence given as a name
in code type, such as `yu-buffer-rate`, is an entry of the audit's
[source checks](../../audits/2026-12-03_literature_audit/source-checks.md).

## 1. Corrections

### 1.1 A note that cited a figure of a paper nobody obtained

- **Where:** `papers/pollutant2026proxy.md`; `review.md`, table of applications, row "London
  roadside air pollution"; `catalog.csv`, column `evidence` of `pollutant2026proxy`.
- **Was:** "Figure 2a identifies the two learners in this London roadside air-quality study.",
  with "Reading basis — primary source section or theorem"; the review cited "Dai et al.,
  Fig. 2".
- **Now:** the note and the row say that no copy was obtained and that their content is
  unverified; the reading basis reads "not established".
- **Evidence:** `retrieval-log.csv` records four requests for this work, each answered with
  HTTP 403; `still-missing.md` lists it; the manifest holds no file for it. Crossref holds no
  abstract for `10.1021/acsestair.5c00501` (3 December 2026). The description of two learners
  was left in the note, marked as unverified.

### 1.2 Three anchors that pointed at the wrong label

- **Where and was / now:**
  - `topics/single-series-dml.md`, row "Response to a potentially endogenous treatment": "Yu et
    al., Assumption 1 and Theorem 2" became "Assumptions 1 to 3, Algorithm 1 and Theorem 2".
    Assumption 1 is the validity of the instrument; the mixing condition is in Assumption 2 and
    the buffer in Algorithm 1 and Assumption 3.
  - The same file, row "Common partially linear slope": "Ciganovic et al., Remark 2.1" became
    "Section 2.1, Assumption 2.4 and Remark 2.1". The fold construction is in Section 2.1; the
    remark explains why adjacent blocks are admitted.
  - `topics/impulse-responses-and-temporal-structure.md`: "Kolesár and Plagborg-Møller, §3"
    became "§3.3 and §6.2 as numbered in arXiv:2411.10415". The link is to the journal DOI; the
    numbering was read in the preprint.
- **Evidence:** `yu-buffer`, `yu-buffer-rate`, `yu-two-sided`; `ciganovic-larger-side`,
  `ciganovic-fold-rule`, `ciganovic-not-independent`; `kolesar-negative-weights` (in the
  subsection "Identification with control variables", the third of section 3; the details are
  in the subsection of the same name in section 6).

### 1.3 Which version of Ciganovic, D'Amario and Tancioni was read

- **Where:** `review.md`, section "What changed in the recent literature".
- **Was:** "Ciganovic et al., July 2026 journal version".
- **Now:** "journal record", with the note that the text read was the arXiv v2 preprint of
  8 July 2026 and that the journal text was not read.
- **Evidence:** the manifest lists `2603.10999v2` as the only copy of this work.

### 1.4 The authors of two works

- **Where:** `catalog.csv` and the notes `papers/leeper2013foresight.md` and
  `papers/ramey2016shocks.md`.
- **Was:** the author fields "Leeper, Walker and Yang (2013)" and "Ramey (2016)".
- **Now:** "Eric M. Leeper, Todd B. Walker, Shu-Chun Susan Yang" and "Valerie A. Ramey".
- **Evidence:** the first pages of the two cached working papers (NBER 16951 and 21978).
  Crossref holds no author list for either DOI (3 December 2026).

### 1.5 Two counts

- **Where:** `README.md`; `search-log.md`.
- **Was:** "152 PDFs and 102 original LaTeX source archives"; "A SHA-256 comparison of 318
  retrieved PDF or source artifacts".
- **Now:** 102 LaTeX sources, of which 100 are archives and 2 are single gzipped `.tex` files
  (`chernozhukov2022locally`, `ichimura2022influence`); the figure 318 carries the note that the
  published files do not reproduce it.
- **Evidence:** `artifact-manifest.csv` (254 rows: 152 PDFs, 100 `source.tar.gz`, 2
  `source.tex.gz`); `retrieval-log.csv` has 307 rows marked "retrieved", many of them landing
  pages.

### 1.6 A link to a file that is not in the repository

- **Where:** `topics/randomized-time-and-dependence.md`.
- **Was:** a link "Source-checked comparison" to
  `docs/audits/2026-11-22_end_to_end_review/literature.md`.
- **Now:** plain text that names the end-to-end review of 22 November 2026.
- **Evidence:** that review is not on `main`.

### 1.7 Where the copies were retrieved from, and what the manifest records

- **Where:** `search-log.md`, "How the corpus was assembled", item "Caching"; `README.md`, the
  paragraph under the table of holdings.
- **Was:** "retrieval followed publisher and author pages, arXiv, Unpaywall and OpenAlex
  repository locations, institutional archives, and available archived author copies";
  "Existing paths and accepted retrievals are available separately"; "Each stored file has a
  SHA-256 and provenance record."
- **Now:** the search log adds "and, for six works, other third-party pages" and says that
  prior holdings and accepted retrievals are listed separately. The README says that the
  manifest gives a provenance entry for each stored file, a SHA-256 for 205 of the 254 and a
  source URL for 242.
- **Evidence:** `artifact-manifest.csv`. The source of six of its files was a page that
  belongs neither to a publisher, to arXiv, to an author nor to a working-paper repository
  (Part 2 names them). Six further rows, with the provenance "Prior local copy", never had a
  source URL. The 49 missing SHA-256 values and the paths of `baseline.csv` are removals of
  Part 2.

### 1.8 The size of the May ledger

- **Where:** `search-log.md`, opening of "How the corpus was assembled".
- **Was:** "The project began with 201 ledger entries".
- **Now:** "174 ledger entries".
- **Evidence:** the link points to `docs/research/bib_ledger.yml`, which holds 174 entries under
  `entries` at `main` `5c34138` and at `d6d41c4`, the commit on which the review was written.
  The figure 201 is the count of an uncommitted working copy of that file, from which the
  review was written; no committed version on `main` holds 201.

## 2. Changes made for publication

- **Local paths removed.** `baseline.csv` held 103 paths and `artifact-manifest.csv` 48 prior
  paths on the computer of the search; each now reads `[local path removed]`.
- **Hashes and sizes of files held before the search removed.** Every value of the `sha256`
  column of `baseline.csv` (103 rows) reads `[removed]`. In `artifact-manifest.csv` the
  `bytes` and `sha256` values read `[removed]` in 49 rows: the 48 rows whose file is a copy
  held before the search (the rows with a prior path) and the PDF row of
  `brodersen2015causalimpact`, whose SHA-256 equals a value removed from the registry of the
  review of 177 works. The manifest keeps the SHA-256 of the other 205 files. The values
  were removed after the independent integrity check named above had compared all 254. A
  search of this folder for each removed SHA-256, its first twelve digits and each removed
  size found none on 3 December 2026. One removed value remains in the repository outside
  this folder: the audit's source checks (`source-checks.md`, and `quotes.json`, from which
  that page is written) record the SHA-256 of the cached manuscript of `lazarus2018har`.
- **Descriptions of the local library removed.** `search-log.md` (section "Local holdings
  audit") no longer describes the folders, caches and backups that were searched, the number
  of files in them or any file found there, and `README.md` no longer describes the storage
  that the inventory covered; each passage reads `[description of the local library removed]`.
  One caveat of the removed passages is kept in general terms: the search was not exhaustive,
  and some archives and storage locations were only spot-checked or not searched in full.
  The definition of the baseline, the acceptance rule for HTML copies and the sentence on the
  318 artifacts (1.5) were kept. The table of holdings in `README.md` says "held before
  retrieval" and "in the cache now" where it said "already on this computer" and "available
  locally now".
- **URLs of third-party pages removed.** For six works the cached PDF was retrieved from a
  page that belongs neither to a publisher, to arXiv, to an author nor to a working-paper
  repository: `frisch1933partial`, `robinson1988rootn`, `robins1986newapproach`,
  `robins2000marginal`, `jorda2005lp` and `newey1994automatic`. The `source_url` of their six
  rows in `artifact-manifest.csv` and the URL of two rows of `retrieval-log.csv`
  (`robins2000marginal`, `newey1994automatic`) read `[third-party page; URL removed]`. The
  `provenance` note of `frisch1933partial` no longer describes where the scan came from. The
  DOIs of the six works in `catalog.csv` are unchanged.
- **Links into the cache replaced by plain text.** 254 links from the notes and one from the
  README pointed into `sources/`; each now names the file and says that it is in the local
  cache.
- **Notices added.** The "Read this first" notice at the head of `README.md`, and the sentence
  under "Evidence and files" that the baseline's local locations and hashes are removed.
- **The cache is not in the repository.** `sources/` (152 PDFs and 102 LaTeX sources of third
  parties, 500.5 MB) is ignored by git. The hashes of `artifact-manifest.csv` identify 205 of
  its 254 files.

## 3. Known and left as it is

- **Reading depth.** Of the 152 works with a cached full text, 67 have a note at the level of
  the abstract or of context only (the `evidence` column of `catalog.csv` and the "Reading
  basis" line of each of those notes say so). Of the 85 notes that `catalog.csv` labels
  "Primary source section or theorem", six give no numbered section, theorem, assumption,
  algorithm or equation in their evidence section (a pattern search of 3 December 2026):
  `stolp_regularized`, `runge_pcmci`, `aerosols_discovery` and `ship_dml` cite a table, a
  figure or an appendix only; `precip2026wildfire` names a Methods subsection by its title;
  `montielolea2026varithmetic` refers to "section and theorem numbers above" and gives none.
- **The retrieval log is not a faithful record of acquisition.** For `newey1994automatic`,
  `griliches1986errors` and `murphy2003dtr` the only log line for the source that the manifest
  names says "PDF did not pass title/author check". The independent check read the first page
  of each by OCR and found the right work. The sources of eighteen newly cached files never
  appear as "retrieved" in the log, nor do those of two works that the catalogue marks as
  already held and that were fetched again (`goncalves2026semiparametriclp`,
  `semenova2018orthoml`). The log also keeps the URLs of requests that failed or
  were rejected, among them requests to archive and third-party pages; they record attempts,
  not copies.
- **Two kept source URLs rest on a judgement that nobody else checked.** The URL of
  `mertens2013dynamic` points to the paper archive of a conference and was judged a
  repository; that of `vogelsang2012heteroskedasticity` is a file-hosting link that the
  manifest's version note describes as linked from the author's page, and was judged an
  author's page.
- **Anchors numbered from a preprint behind a journal link.** Fifteen citations in `review.md`
  and the topic files link a journal DOI and give section, theorem or algorithm numbers that
  were read in the cached preprint: Ciganovic et al. §2 and §5; Semenova et al. §3; Clarke and
  Polselli, Algorithm 5.1; Kolesár and Plagborg-Møller (1.2); Lal and Chou §§2–4; Bodory et
  al. §§2–4; Bradic et al., Algorithms 1–2; Sant'Anna and Zhao; Callaway et al.; Ben-Michael et
  al.; Arkhangelsky et al.; Athey et al.; Chernozhukov, Wüthrich and Zhu; Viviano and Bradic.
- **Versions.** The cached PDF of `tiedemann2024elasticities` is arXiv v1, the cited and the
  cached LaTeX version is v2 (the note says so). At least 21 works that the catalogue cites
  by the DOI of a published version are cached in an earlier one (recount of 3 December 2026:
  the first two pages of the 51 cached PDFs that are not arXiv files, read with `pdftotext`,
  and the `version` column of the manifest). Fourteen carry a working-paper designation on
  those pages: `romer2004new`, `cloyne2013discretionary`, `stock2018identification`,
  `jorda2024localprojections`, `ramey2016shocks`, `christiano1987aggregation`,
  `jacobson2023aggregation`, `leeper2013foresight`, `ramey2011timing`, `angrist2018string`,
  `driscoll1998consistent`, `kiefer2005newasym`, `hirth2024hourly` and `callaway_summaries`.
  For three the manifest says so: `lovell1963seasonal`, `murphy2003dtr` and
  `vogelsang2012heteroskedasticity`. Four are manuscripts dated before or in the year of
  publication, with no series name: `breitung2002aggregation` (January 2001),
  `mertens2013dynamic` (August 2011), `plagborgmoller2021lpvar` (October 2020) and
  `lazarus2018har` (July 2018). The scans `griliches1986errors` and `andrews1992improved`
  were reported as working papers by the independent check; without a text layer the recount
  could not confirm them. The first version of this item said "sixteen", a count that the
  recount does not reproduce. Forty-four rows of the manifest give the version as "See primary
  copy" and twenty-three as "Local copy, see first page".
- **Files without a usable text layer.** `andrews1992improved`, `griliches1986errors`,
  `lovell1963seasonal` and `newey1994automatic` are scans; the text layer of `murphy2003dtr` is
  damaged. Their content beyond the first page was not checked.
- **`mueller2014hac`.** The last page of the cached PDF carries the DOI
  `10.1080/07350015.2014.926816`. Crossref gives that DOI as N. M. Kiefer's "Comment" in the
  same issue; the catalogue's DOI, `…931238`, is the article's (3 December 2026).
- **Replaced copies.** For six works marked "Already held" the cached PDF is a newly fetched
  copy, not the one held before: `chernozhukov2026longstory`, `bodory2022evaluating`,
  `goncalves2026semiparametriclp`, `brodersen2015causalimpact`, `sun_abraham`,
  `abadie_california`.
- **DOI checks.** `doi-checks.csv` (239 identifiers) was not queried again as a whole. 65 of
  its DOIs are shared with the review of 177 works as corrected (64 before that review's DOI
  of Adamek, Smeekes and Wilms was corrected to the one this review already had) and were
  re-checked at Crossref on 3 December 2026; for all 65 the registered title agrees.
- **What the review does not use.** It names the audits of 19 and 22 November 2026 as starting
  points and links the literature page of the second; it does not mention that review's
  simulations or the issues filed from it (#50 to #58).
