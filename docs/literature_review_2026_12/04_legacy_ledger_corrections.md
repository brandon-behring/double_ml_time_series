# Legacy Ledger Corrections, Identity Check of the Cache & 2025–2026 Publication Upgrades

This report reconciles every identifier error, duplicate key, rejected candidate copy, and preprint-to-journal publication upgrade found when auditing the repository's prior literature metadata ([bibliography.bib](../../bibliography.bib), May 2026 [docs/research/bib_ledger.yml](../research/bib_ledger.yml), [docs/research/books_to_acquire.md](../research/books_to_acquire.md), and November 2026 [05-literature.md](../audits/2026-11-19_time_series_dml/05-literature.md)) against live **Crossref**, **OpenAlex**, **arXiv**, and an identity check of the candidate copies on **2026-12-02**.

---

## 1. Broken, Wrong-Work, or Mismatched Identifiers Repaired

All six historical identifier errors flagged in the November 2026 audit are resolved in `registries/corpus_master.json` and `registries/temporal_dml_2026.bib`:

| Bibkey | Legacy Stored Identifier | Verified Defect | Corrected Canonical Identifier (Crossref / arXiv Verified) |
|---|---|---|---|
| `ding2021frisch` | `https://arxiv.org/abs/2106.02087` | Points to an unrelated software-engineering paper (*Unsupervised Learning of General-Purpose Embeddings for Code Changes*) | **DOI:** [`10.1016/j.spl.2020.108945`](https://doi.org/10.1016/j.spl.2020.108945) (*Statistics & Probability Letters*, 2021) · **Correct arXiv:** [`2009.06621`](https://arxiv.org/abs/2009.06621) *(raw LaTeX now cached)* |
| `kiefer2005newasym` | `10.1017/S0266466605050516` | Resolves to a different *Econometric Theory* article (*Violating Ignorability of Treatment by Controlling for Too Many Factors*) | **DOI:** [`10.1017/S0266466605050565`](https://doi.org/10.1017/S0266466605050565) (*Econometric Theory* 21(6), 2005) |
| `bojinov2019time` | `10.1080/01621459.2018.1554455` | HTTP 404 on DOI registry | **DOI:** [`10.1080/01621459.2018.1527225`](https://doi.org/10.1080/01621459.2018.1527225) (*JASA* 114(528), 2019) · **arXiv:** [`1706.07840`](https://arxiv.org/abs/1706.07840) *(raw LaTeX now cached)* |
| `croushore2001realtime` | `ssrn.244554` | Points to Croushore & Stark's forecasting working paper (*Does Data Vintage Matter for Forecasting?*) rather than the 2001 *Journal of Econometrics* dataset paper | **DOI:** [`10.1016/S0304-4076(01)00072-0`](https://doi.org/10.1016/S0304-4076(01)00072-0) (*Journal of Econometrics* 105(1), 2001, pp. 111–130) |
| `neyman1959optimal` | `https://www.jstor.org/stable/i285003` | Resolves to the March 1972 issue of *TESOL Quarterly* | 1959 book chapter in *Probability and Statistics: The Harald Cramér Volume* (Almqvist & Wiksell, pp. 213–234; **no Crossref DOI**; note that `10.1214/aoms/1177698617` is a different 1967 paper by Buhler & Puri and must not be substituted) |
| `lewis2021dynamic` | Subtitle *"via g-Estimation"* in root `bibliography.bib` NeurIPS entry | NeurIPS 2021 proceedings title omits *"via g-Estimation"*; the longer arXiv preprint (`2002.07285`) carries the subtitle | Distinguish proceedings title (*Double/Debiased Machine Learning for Dynamic Treatment Effects*, NeurIPS 34, 2021) from preprint (`arXiv:2002.07285`, raw LaTeX cached) |
| `imai2019fixedeffects` | Key `imai2023should` / year `2021` in root `bibliography.bib` | *AJPS* 63(2) unit-FE paper was published in **2019** (early view / issue); *Political Analysis* 2021 is their separate TWFE paper (`10.1017/pan.2020.33`) | Separated cleanly into `imai2019fixedeffects` (`10.1111/ajps.12417`) and `imai2021twfe` (`10.1017/pan.2020.33`) |

---

## 2. Duplicate Entries Consolidated from May 2026 `bib_ledger.yml`

The May 2026 paper ledger (`163` rows) contained six duplicated work pairs under alias keys. In `docs/literature_review_2026_12/`, each work has exactly one canonical bibkey:

| Canonical Bibkey (`temporal_dml_2026.bib`) | Retired Alias Keys in `docs/research/bib_ledger.yml` | Canonical Work Identity |
|---|---|---|
| `chernozhukov2022locally` | `chernozhukov2022locally`, `chernozhukov2022locallyrobust` | Econometrica 90(4), 2022 · `10.3982/ECTA16294` · `arXiv:1608.00033` |
| `clarke2025dmlpanel` | `clarke2024doublemlpanel`, `clarke2024dmlpanel` | The Econometrics Journal, 2025 · `10.1093/ectj/utaf011` · `arXiv:2312.08174` |
| `fuhr2024dmlpanel` | `fuhr2024dmlpaneldata`, `fuhr2024panelpitfalls` | `arXiv:2409.01266` |
| `athey2022design` | `athey2022design`, `athey2018staggeredadoption` | Journal of Econometrics 226(1), 2022 · `10.1016/j.jeconom.2020.10.012` · `arXiv:1808.05293` |
| `belloni2016highdimpanel` | `belloni2016highdimpanel`, `belloni2016inference` | JBES 34(4), 2016 · `10.1080/07350015.2015.1102733` · `arXiv:1411.6507` |
| `lewis2021dynamic` | `lewis2020dynamic`, `lewis2021dynamicneurips` | NeurIPS 2021 + `arXiv:2002.07285` |
| `chernozhukov2018double` | `chernozhukov2018double`, `chernozhukov2017double` | The Econometrics Journal 21(1), 2018 · `10.1111/ectj.12097` · `arXiv:1608.00060` |

---

## 3. Candidate Copies Rejected by the Identity Check

[description of the local library removed]

A first-pass copy step matched candidate files to works by author and title tokens in the file name. Reading the first pages of each cached file (`pdftotext`) and comparing the title of every arXiv identifier with the arXiv API showed that **matching by file name is unreliable**. The candidates for the following works were rejected and removed from `raw_papers/`; the works moved to the missing list in [02_missing_papers_doi_list.md](02_missing_papers_doi_list.md).

| Bibkey | What the rejected candidate was | Outcome |
|---|---|---|
| `deprado2018advances` | an unrelated data-science/engineering book | Missing (ISBN-13 `9781119482086`) |
| `vandervaart2000asymptotic` | a different *Springer Texts in Statistics* volume that only cites van der Vaart (1998) | Missing (DOI `10.1017/CBO9780511802256`) |
| `rosenbaum2002observational` | Rosenbaum's 2025 *Introduction to the Theory of Observational Studies*, a different book | Missing (DOI `10.1007/978-1-4757-3692-2`) |
| `dechaisemartin2020twfe` | *Floyd-Warshall Reinforcement Learning* | Missing (DOI `10.1257/aer.20181169`) |
| `mertens2013dynamic` | only the *online appendix* of the AER article, from an OpenAlex open-access link | Missing (DOI `10.1257/aer.103.4.1212`) |
| `andrews1992improved` | Andrews (1991), not Andrews & Monahan (1992) | Missing (DOI `10.2307/2951574`) |
| `rambachan2023honestdid` | the paper at arXiv `1907.01667`, an identifier entered in error: a group-theory paper, *Simplicial complexity of surface groups*. No arXiv preprint of this article was found | arXiv ID removed; Missing (DOI `10.1093/restud/rdad018`, re-checked at Crossref on 3 December 2026) |

"Missing" in this table means not in this review's cache. Three of the seven (`mertens2013dynamic`, `andrews1992improved`, `rambachan2023honestdid`) are cached by the [other review of the same day](../research/2026-12-02_dml_time_series_review/README.md); see [ERRATA](ERRATA.md) 1.10.

**Verified correct and cached:** `rosenbaum2010design` is cached as the **2nd edition (2020)** of *Design of Observational Studies* (ISBN 9783030464042), not the 2010 first edition. Hamilton, Pearl, Imbens & Rubin, Angrist & Pischke, Hernán & Robins, Davidson & MacKinnon, Wager and the CausalML book were confirmed by first-page text.

**Revised book accounting.** The May 2026 `books_to_acquire.md` listed 8 books to acquire. Of these, this review's cache holds Angrist & Pischke, Pearl and Imbens & Rubin, and Rosenbaum's *Design* in a later edition; **van der Vaart, López de Prado, Rosenbaum (2002) and Bickel et al. are not in it**.

**Identity checks.** `scripts/verify_corpus.py` runs a coarse title-token check on every cached file that has a text layer (PDF first pages; LaTeX `\\title`/document head); the one scan without a text layer, `newey1994automatic`, is counted and not compared. The check catches *unrelated* files, as in the table above, but **not near-topic swaps** (a negative test showed a different local-projections title can still pass against a local-projections paper). Separately, on 2026-12-02 every arXiv ID's title was compared against the arXiv API once (not part of the script); that check is how the `rambachan2023honestdid` error was found.

---

## 4. Preprint-to-Journal Upgrades Recorded Through December 2026

Several influential works indexed only as preprints in the May 2026 dossier (or discovered via arXiv) now have journal Version-of-Record DOIs (re-checked at Crossref on 3 December 2026; one of them, that of `adamek2024hdlp`, was wrong and is corrected, see [ERRATA](ERRATA.md) 1.6):

| Bibkey | Prior Status | Published Journal & DOI (re-checked at Crossref on 3 December 2026) |
|---|---|---|
| `ciganovic2026dmltimeseries` | `arXiv:2603.10999` (Mar 2026) | *The Econometrics Journal* (July 2026) · [`10.1093/ectj/utag019`](https://doi.org/10.1093/ectj/utag019) |
| `ahrens2026introduction` | `arXiv:2504.08324` (Apr 2025) | *Journal of Economic Literature* (2026) · [`10.1257/jel.20261758`](https://doi.org/10.1257/jel.20261758) |
| `clarke2025dmlpanel` | `arXiv:2312.08174` (Dec 2023) | *The Econometrics Journal* (2025) · [`10.1093/ectj/utaf011`](https://doi.org/10.1093/ectj/utaf011) |
| `zhang2025contdid` | `arXiv:2408.10509` (Aug 2024) | *The Econometrics Journal* (2025) · [`10.1093/ectj/utaf024`](https://doi.org/10.1093/ectj/utaf024) |
| `ham2026confidenceseq` | `arXiv:2210.08639` (Oct 2022) | *Management Science* (2026) · [`10.1287/mnsc.2024.08235`](https://doi.org/10.1287/mnsc.2024.08235) |
| `uehara2026opereview` | `arXiv:2212.06355` (Dec 2022) | *Statistical Science* (2026) · [`10.1214/25-STS985`](https://doi.org/10.1214/25-STS985) |
| `adamek2024hdlp` | `arXiv:2209.03218` (2022/2024) | *The Econometrics Journal* (2024) · [`10.1093/ectj/utae012`](https://doi.org/10.1093/ectj/utae012) |
| `arkhangelsky2024survey` | `arXiv:2311.15458` / NBER w31942 | *The Econometrics Journal* (2024) · [`10.1093/ectj/utae014`](https://doi.org/10.1093/ectj/utae014) |
| `bradic2024highdimdynamic` | `arXiv:2110.04924` (Oct 2021) | *The Annals of Statistics* (2024) · [`10.1214/24-AOS2352`](https://doi.org/10.1214/24-AOS2352) |
| `semenova2023orthoml` | `arXiv:1712.09988` (2017/2022) | *Quantitative Economics* (2023) · [`10.3982/QE1670`](https://doi.org/10.3982/QE1670) |
| `chernozhukov2022locallyriesz` | `arXiv:1802.08667` (2018) | *The Econometrics Journal* (2022) · [`10.1093/ectj/utac002`](https://doi.org/10.1093/ectj/utac002) |
| `rytgaard2022cttmle` | `arXiv:2105.02088` (2021) | *The Annals of Statistics* (2022) · [`10.1214/21-AOS2114`](https://doi.org/10.1214/21-AOS2114) |
| `ahrens2025modelaveraging` | `arXiv:2401.01645` (2024) | *Journal of Applied Econometrics* (2025) · [`10.1002/jae.3103`](https://doi.org/10.1002/jae.3103) |
| `borusyak2024imputation` | `arXiv:2108.12419` (2021) | *Review of Economic Studies* (2024) · [`10.1093/restud/rdae007`](https://doi.org/10.1093/restud/rdae007) |
| `bodory2022evaluating` | `arXiv:2012.00370` (2020) | *The Econometrics Journal* (2022) · [`10.1093/ectj/utac018`](https://doi.org/10.1093/ectj/utac018) |
| `emmenegger2023mixed` | `arXiv:2108.13657` (2021) | *Scandinavian Journal of Statistics* (2023) · [`10.1111/sjos.12639`](https://doi.org/10.1111/sjos.12639) |
| `dorn2024sensitivity` | `arXiv:2112.11449` (2021) | *JASA* (2024) · [`10.1080/01621459.2024.2335588`](https://doi.org/10.1080/01621459.2024.2335588) |
| `imbens2024longterm` | `arXiv:2202.07234` (2022) | *JRSS-B* (2024) · [`10.1093/jrsssb/qkae095`](https://doi.org/10.1093/jrsssb/qkae095) |
| `ying2023proximallong` | `arXiv:2109.07030` (2021) | *JRSS-B* (2023) · [`10.1093/jrsssb/qkad020`](https://doi.org/10.1093/jrsssb/qkad020) |
