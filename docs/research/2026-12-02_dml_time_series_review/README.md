# Double machine learning for time series and related methods

> **Read this first.** This review is a map of 2 December 2026, written in one automated pass
> and not audited statement by statement. An [audit of 3 December 2026](../../audits/2026-12-03_literature_audit/README.md)
> checked its counts, its files and a sample of its statements; what it corrected and what is
> known to be wrong or unchecked is in [ERRATA.md](ERRATA.md). Of the 152 works with a cached
> full text, 67 have a note at the level of the abstract or of context only. Read the source
> before citing a statement from here. The full-text cache (`sources/`) is not in the repository.

**Review through 2 December 2026.** Start with [the literature review](review.md) for the findings and their implications for this manuscript. For acquisition, open [the original missing-paper DOI list](missing-before.md) or [the remaining full-text requests](still-missing.md).

| Holdings and retrieval | Works |
|---|---:|
| Distinct works included | 161 |
| Full text held before retrieval | 54 |
| Missing before retrieval | 107 |
| Newly obtained full texts | 98 |
| Full text in the cache now | 152 |
| Still missing a full text | 9 |

The local source collection (`sources/`, kept outside the repository) contains **152 PDFs and 102 original LaTeX sources** (100 archives and 2 single gzipped `.tex` files). A preprint or author manuscript counts as a full text. The manifest gives a provenance entry for each stored file, a SHA-256 for 205 of the 254 and a source URL for 242; [ERRATA.md](ERRATA.md), Part 2, says what was removed from this published copy. Working papers that later became journal articles count as one work. One conference work in progress is retained because recent local-projection research cites it. Its public evidence is described on its paper page.

## Read by question

| Question | Review |
|---|---|
| Which conditions justify forward, reverse, buffered or unsplit fitting on a single series? | [Single-series DML](topics/single-series-dml.md) |
| Which intervention does an impulse response represent? | [Impulse responses and temporal structure](topics/impulse-responses-and-temporal-structure.md) |
| How do unit effects and decisions over time change the estimator? | [Panels and longitudinal DML](topics/panel-and-longitudinal-dml.md) |
| What do overlapping outcomes and persistent scores do to uncertainty? | [Serial dependence and time-randomized experiments](topics/randomized-time-and-dependence.md) |
| How do policy timing, donors or adjustment variables define the comparison? | [Difference-in-differences](topics/difference-in-differences.md) · [Synthetic controls](topics/synthetic-controls.md) · [Temporal causal discovery](topics/temporal-causal-discovery.md) |

## Evidence and files

- [Paper index](papers/README.md) and [catalog CSV](catalog.csv). Each work has a note, local status, stable source, and publication, working-paper or preprint identifiers where verified.
- [DOI checks](doi-checks.csv). Registry metadata for all 239 identifiers. A missing publication DOI can coexist with a valid preprint DOI. Two works have no verified DOI of any kind and have stable primary-source links.
- [File manifest](artifact-manifest.csv) and [baseline holdings](baseline.csv). Paths in the file manifest are relative to this review. The baseline recorded local locations on the computer of the search and the SHA-256 of each file held there; both are removed from this published copy.
- [Search methods and limitations](search-log.md), [dated discovery results](openalex-search.csv), and [retrieval attempts](retrieval-log.csv). A request marked “retrieved” fetched a URL that could also be an abstract or landing page. The artifact manifest identifies the accepted documents.

The DOI lists describe a curated methods-and-applications corpus. [description of the local library removed] The search log records archive, access and indexing limits.
