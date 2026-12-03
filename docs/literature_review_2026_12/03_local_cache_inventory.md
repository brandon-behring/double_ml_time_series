# Local Full-Text Cache Inventory (Raw LaTeX & Verified PDFs)

All cached full-text papers live under the gitignored folder `docs/literature_review_2026_12/raw_papers/`.
Preference order enforced during caching: **(1) Raw arXiv LaTeX (`.tex`/`.bib`)** $\to$ **(2) PDF held before the search, identity checked** $\to$ **(3) Open-access PDF, identity checked**.

In this published copy the size of 18 PDFs and the SHA-256 prefix of 17 of them read `removed`; see [ERRATA](ERRATA.md), Part 2.

## Cache Summary

| Storage Tier | Count | Location |
|---|---:|---|
| Raw arXiv LaTeX Source Trees | **114** | `raw_papers/latex/<bibkey>__<arxiv_id>/` |
| Verified PDFs (arXiv PDF-only) | **2** | `raw_papers/pdf/<bibkey>.pdf` |
| Verified PDFs (held before the search) | **16** | `raw_papers/pdf/<bibkey>.pdf` |
| Verified PDFs (open-access PDFs retrieved in the search) | **4** | `raw_papers/pdf/<bibkey>.pdf` |
| **Total Cached Full-Text Works** | **136** | **`76.8%` of 177 works** |
| Not in this review's cache (see `02_missing_papers_doi_list.md`) | **41** | DOIs / ISBNs logged; DOIs re-checked at Crossref on 3 December 2026 |

---

## 1. Cached Raw LaTeX Sources (114 works)

| Bibkey | Theme | Year | arXiv ID | DOI | `.tex` Files | Local Path | SHA-256 (prefix) |
|---|---|---:|---|---|---:|---|---|
| `ahrens2026introduction` | `T1_foundations` | 2026 | `2504.08324` | [10.1257/jel.20261758](https://doi.org/10.1257/jel.20261758) | 95 | `raw_papers/latex/ahrens2026introduction__2504.08324` | `e1cde43d1851` |
| `escanciano2026secondorder` | `T1_foundations` | 2026 | `2611.25702` | — | 1 | `raw_papers/latex/escanciano2026secondorder__2611.25702` | `4988dc2f67b2` |
| `lal2026representative` | `T1_foundations` | 2026 | `2506.07462` | — | 1 | `raw_papers/latex/lal2026representative__2506.07462` | `ee6183379f14` |
| `schaper2025residualised` | `T1_foundations` | 2025 | `2502.10301` | — | 1 | `raw_papers/latex/schaper2025residualised__2502.10301` | `275f2e990b18` |
| `kennedy2022semiparametric` | `T1_foundations` | 2024 | `2203.06469` | [10.1201/9781003216223-10](https://doi.org/10.1201/9781003216223-10) | 1 | `raw_papers/latex/kennedy2022semiparametric__2203.06469` | `e5dfd3fbf1d4` |
| `basu2023yule` | `T1_foundations` | 2023 | `2307.00369` | — | 1 | `raw_papers/latex/basu2023yule__2307.00369` | `028acfb0d35c` |
| `foster2023orthogonal` | `T1_foundations` | 2023 | `1901.09036` | [10.1214/23-AOS2258](https://doi.org/10.1214/23-AOS2258) | 1 | `raw_papers/latex/foster2023orthogonal__1901.09036` | `f7f70f657cb5` |
| `chernozhukov2022automatic` | `T1_foundations` | 2022 | `1809.05224` | [10.3982/ECTA18515](https://doi.org/10.3982/ECTA18515) | 1 | `raw_papers/latex/chernozhukov2022automatic__1809.05224` | `058406626020` |
| `chernozhukov2022locally` | `T1_foundations` | 2022 | `1608.00033` | [10.3982/ECTA16294](https://doi.org/10.3982/ECTA16294) | 1 | `raw_papers/latex/chernozhukov2022locally__1608.00033` | `10aa3124039c` |
| `chernozhukov2022locallyriesz` | `T1_foundations` | 2022 | `1802.08667` | [10.1093/ectj/utac002](https://doi.org/10.1093/ectj/utac002) | 1 | `raw_papers/latex/chernozhukov2022locallyriesz__1802.08667` | `f4fff2e4713c` |
| `chernozhukov2022riesznet` | `T1_foundations` | 2022 | `2110.03031` | — | 15 | `raw_papers/latex/chernozhukov2022riesznet__2110.03031` | `fb0911345fb1` |
| `ichimura2022influence` | `T1_foundations` | 2022 | `1508.01378` | [10.3982/QE826](https://doi.org/10.3982/QE826) | 1 | `raw_papers/latex/ichimura2022influence__1508.01378` | `b6244512a2be` |
| `ding2021frisch` | `T1_foundations` | 2021 | `2009.06621` | [10.1016/j.spl.2020.108945](https://doi.org/10.1016/j.spl.2020.108945) | 1 | `raw_papers/latex/ding2021frisch__2009.06621` | `091058538865` |
| `nie2021quasi` | `T1_foundations` | 2021 | `1712.04912` | [10.1093/biomet/asaa076](https://doi.org/10.1093/biomet/asaa076) | 13 | `raw_papers/latex/nie2021quasi__1712.04912` | `e429e8e73b28` |
| `athey2019grf` | `T1_foundations` | 2019 | `1610.01271` | [10.1214/18-AOS1709](https://doi.org/10.1214/18-AOS1709) | 3 | `raw_papers/latex/athey2019grf__1610.01271` | `ba9aaf315168` |
| `chernozhukov2018double` | `T1_foundations` | 2018 | `1608.00060` | [10.1111/ectj.12097](https://doi.org/10.1111/ectj.12097) | 1 | `raw_papers/latex/chernozhukov2018double__1608.00060` | `27c8ba4b2a17` |
| `mackey2018orthogonal` | `T1_foundations` | 2018 | `1711.00342` | — | 19 | `raw_papers/latex/mackey2018orthogonal__1711.00342` | `4d1045eeb3e4` |
| `wager2018estimation` | `T1_foundations` | 2018 | `1510.04342` | [10.1080/01621459.2017.1319839](https://doi.org/10.1080/01621459.2017.1319839) | 3 | `raw_papers/latex/wager2018estimation__1510.04342` | `38cd418aa4fb` |
| `belloni2014inference` | `T1_foundations` | 2014 | `1201.0224` | [10.1093/restud/rdt044](https://doi.org/10.1093/restud/rdt044) | 1 | `raw_papers/latex/belloni2014inference__1201.0224` | `70aebe879643` |
| `chen2026crossfittingfree` | `T2_single_series_dml` | 2026 | `2602.11333` | — | 1 | `raw_papers/latex/chen2026crossfittingfree__2602.11333` | `fde5dc5da334` |
| `ciganovic2026dmltimeseries` | `T2_single_series_dml` | 2026 | `2603.10999` | [10.1093/ectj/utag019](https://doi.org/10.1093/ectj/utag019) | 1 | `raw_papers/latex/ciganovic2026dmltimeseries__2603.10999` | `5ad410250aa8` |
| `gradina2026folddesign` | `T2_single_series_dml` | 2026 | `2612.01764` | — | 6 | `raw_papers/latex/gradina2026folddesign__2612.01764` | `d92499372524` |
| `lee2026spatialdml` | `T2_single_series_dml` | 2026 | `2608.22706` | — | 1 | `raw_papers/latex/lee2026spatialdml__2608.22706` | `361bba893c4f` |
| `tan2026causallag` | `T2_single_series_dml` | 2026 | `2610.05618` | — | 1 | `raw_papers/latex/tan2026causallag__2610.05618` | `7c566c50313c` |
| `uehara2026shift` | `T2_single_series_dml` | 2026 | `2605.00176` | — | 23 | `raw_papers/latex/uehara2026shift__2605.00176` | `bb9efda739ec` |
| `cao2025neighborhood` | `T2_single_series_dml` | 2025 | `2511.10995` | [10.2139/ssrn.5760045](https://doi.org/10.2139/ssrn.5760045) | 1 | `raw_papers/latex/cao2025neighborhood__2511.10995` | `7fe19d37cf50` |
| `dempsey2025stableclt` | `T2_single_series_dml` | 2025 | `2510.06524` | — | 1 | `raw_papers/latex/dempsey2025stableclt__2510.06524` | `e6072821b97a` |
| `brown2024dependentdnn` | `T2_single_series_dml` | 2024 | `2410.22574` | — | 1 | `raw_papers/latex/brown2024dependentdnn__2410.22574` | `07b335465845` |
| `angelis2023dmltemporal` | `T2_single_series_dml` | 2023 | `2311.06012` | — | 2 | `raw_papers/latex/angelis2023dmltemporal__2311.06012` | `ce9f90cf95c0` |
| `kitagawa2022policyts` | `T2_single_series_dml` | 2022 | `2205.03970` | — | 39 | `raw_papers/latex/kitagawa2022policyts__2205.03970` | `096bcb9046d8` |
| `brodersen2015causalimpact` | `T2_single_series_dml` | 2015 | `1506.00356` | [10.1214/14-AOAS788](https://doi.org/10.1214/14-AOAS788) | 1 | `raw_papers/latex/brodersen2015causalimpact__1506.00356` | `71c291551912` |
| `garriga2026orthogen` | `T3_dynamic_snmm` | 2026 | `2610.10210` | — | 3 | `raw_papers/latex/garriga2026orthogen__2610.10210` | `639029d5017f` |
| `poulos2026dr_rnn` | `T3_dynamic_snmm` | 2026 | `2611.08077` | — | 7 | `raw_papers/latex/poulos2026dr_rnn__2611.08077` | `c4dbc9673401` |
| `li2025adaptiveorth` | `T3_dynamic_snmm` | 2025 | `2511.02971` | — | 12 | `raw_papers/latex/li2025adaptiveorth__2511.02971` | `9fe4a4b47669` |
| `ma2025deepblip` | `T3_dynamic_snmm` | 2025 | `2511.14545` | — | 1 | `raw_papers/latex/ma2025deepblip__2511.14545` | `5766f35b3ed8` |
| `bradic2024highdimdynamic` | `T3_dynamic_snmm` | 2024 | `2110.04924` | [10.1214/24-AOS2352](https://doi.org/10.1214/24-AOS2352) | 2 | `raw_papers/latex/bradic2024highdimdynamic__2110.04924` | `0be50023c29f` |
| `bodory2022evaluating` | `T3_dynamic_snmm` | 2022 | `2012.00370` | [10.1093/ectj/utac018](https://doi.org/10.1093/ectj/utac018) | 1 | `raw_papers/latex/bodory2022evaluating__2012.00370` | `738cda352e67` |
| `chernozhukov2022adml` | `T3_dynamic_snmm` | 2022 | `2203.13887` | — | 19 | `raw_papers/latex/chernozhukov2022adml__2203.13887` | `917e98015b4d` |
| `melnychuk2022causaltransformer` | `T3_dynamic_snmm` | 2022 | `2204.07258` | — | 8 | `raw_papers/latex/melnychuk2022causaltransformer__2204.07258` | `ae363e62e1a8` |
| `shahn2022snmmparalleltrends` | `T3_dynamic_snmm` | 2022 | `2204.10291` | — | 1 | `raw_papers/latex/shahn2022snmmparalleltrends__2204.10291` | `bccf12dcbb69` |
| `battocchi2021longterm` | `T3_dynamic_snmm` | 2021 | `2103.08390` | — | 2 | `raw_papers/latex/battocchi2021longterm__2103.08390` | `3fff839c518b` |
| `lewis2021dynamic` | `T3_dynamic_snmm` | 2021 | `2002.07285` | — | 3 | `raw_papers/latex/lewis2021dynamic__2002.07285` | `9fef5871f1cb` |
| `li2020gnet` | `T3_dynamic_snmm` | 2021 | `2003.10551` | — | 11 | `raw_papers/latex/li2020gnet__2003.10551` | `5c2dc4394faf` |
| `bica2020crn` | `T3_dynamic_snmm` | 2020 | `2002.04083` | — | 4 | `raw_papers/latex/bica2020crn__2002.04083` | `61248968e1fe` |
| `vansteelandt2014snmm` | `T3_dynamic_snmm` | 2014 | `1503.01589` | [10.1214/14-STS493](https://doi.org/10.1214/14-STS493) | 1 | `raw_papers/latex/vansteelandt2014snmm__1503.01589` | `0c2624772d51` |
| `carlson2026potentialsystem` | `T4_irf_lp_iv` | 2026 | `2603.20394` | — | 1 | `raw_papers/latex/carlson2026potentialsystem__2603.20394` | `9af1d93f4c63` |
| `montielolea2026lpdoublerobust` | `T4_irf_lp_iv` | 2026 | `2405.09509` | — | 3 | `raw_papers/latex/montielolea2026lpdoublerobust__2405.09509` | `9f9e3e4fa019` |
| `yu2026dynamicivts` | `T4_irf_lp_iv` | 2026 | `2609.27531` | — | 6 | `raw_papers/latex/yu2026dynamicivts__2609.27531` | `405f4273368c` |
| `ballinari2025dmlirf` | `T4_irf_lp_iv` | 2025 | `2411.10009` | — | 1 | `raw_papers/latex/ballinari2025dmlirf__2411.10009` | `6a1ed2246c9d` |
| `kolesar2025nonlinear` | `T4_irf_lp_iv` | 2025 | `2411.10415` | — | 3 | `raw_papers/latex/kolesar2025nonlinear__2411.10415` | `354642ff4fef` |
| `rambachan2025causalts` | `T4_irf_lp_iv` | 2025 | `1903.01637` | — | 2 | `raw_papers/latex/rambachan2025causalts__1903.01637` | `54bd05e29a2f` |
| `adamek2024hdlp` | `T4_irf_lp_iv` | 2024 | `2209.03218` | [10.1093/ectj/utae012](https://doi.org/10.1093/ectj/utae012) | 1 | `raw_papers/latex/adamek2024hdlp__2209.03218` | `34b863ca06bc` |
| `montielolea2021lpinference` | `T4_irf_lp_iv` | 2021 | `2007.13888` | [10.3982/ECTA18756](https://doi.org/10.3982/ECTA18756) | 8 | `raw_papers/latex/montielolea2021lpinference__2007.13888` | `360ba236dd9e` |
| `baiardi2026paneliv` | `T5_panel_dml` | 2026 | `2603.20464` | — | 32 | `raw_papers/latex/baiardi2026paneliv__2603.20464` | `84e4ea8f14de` |
| `chen2026interactivefe` | `T5_panel_dml` | 2026 | `2608.01137` | — | 27 | `raw_papers/latex/chen2026interactivefe__2608.01137` | `80b49eb1bcaf` |
| `chen2026panelconfound` | `T5_panel_dml` | 2026 | `2611.14385` | — | 10 | `raw_papers/latex/chen2026panelconfound__2611.14385` | `fd4d5990b444` |
| `habibnia2026paneldml` | `T5_panel_dml` | 2026 | `2611.07249` | — | 1 | `raw_papers/latex/habibnia2026paneldml__2611.07249` | `f6b9296f9407` |
| `wu2026panelcont` | `T5_panel_dml` | 2026 | `2605.17910` | — | 1 | `raw_papers/latex/wu2026panelcont__2605.17910` | `7e77d3e263bb` |
| `arganaraz2025unobserved` | `T5_panel_dml` | 2025 | `2507.13788` | — | 1 | `raw_papers/latex/arganaraz2025unobserved__2507.13788` | `373d89cb6c78` |
| `clarke2025dmlpanel` | `T5_panel_dml` | 2026 | `2312.08174` | [10.1093/ectj/utaf011](https://doi.org/10.1093/ectj/utaf011) | 78 | `raw_papers/latex/clarke2025dmlpanel__2312.08174` | `2d29a72db7d7` |
| `arkhangelsky2024survey` | `T5_panel_dml` | 2024 | `2311.15458` | [10.1093/ectj/utae014](https://doi.org/10.1093/ectj/utae014) | 2 | `raw_papers/latex/arkhangelsky2024survey__2311.15458` | `69758051d31d` |
| `fuhr2024dmlpanel` | `T5_panel_dml` | 2024 | `2409.01266` | — | 7 | `raw_papers/latex/fuhr2024dmlpanel__2409.01266` | `be11f525f25f` |
| `emmenegger2023mixed` | `T5_panel_dml` | 2023 | `2108.13657` | [10.1111/sjos.12639](https://doi.org/10.1111/sjos.12639) | 1 | `raw_papers/latex/emmenegger2023mixed__2108.13657` | `ccf363f35c95` |
| `semenova2023orthoml` | `T5_panel_dml` | 2023 | `1712.09988` | [10.3982/QE1670](https://doi.org/10.3982/QE1670) | 2 | `raw_papers/latex/semenova2023orthoml__1712.09988` | `20ddd4a8b8e7` |
| `klosin2022panelapd` | `T5_panel_dml` | 2022 | `2207.08789` | — | 6 | `raw_papers/latex/klosin2022panelapd__2207.08789` | `836f1af8b885` |
| `athey2021matrixcompletion` | `T5_panel_dml` | 2021 | `1710.10251` | [10.1080/01621459.2021.1891924](https://doi.org/10.1080/01621459.2021.1891924) | 1 | `raw_papers/latex/athey2021matrixcompletion__1710.10251` | `68ffc99e410c` |
| `belloni2016highdimpanel` | `T5_panel_dml` | 2016 | `1411.6507` | [10.1080/07350015.2015.1102733](https://doi.org/10.1080/07350015.2015.1102733) | 1 | `raw_papers/latex/belloni2016highdimpanel__1411.6507` | `e4ab64adda5d` |
| `chiang2022multiwaydml` | `T6_cv_hac_inference` | 2022 | `1909.03489` | [10.1080/07350015.2021.1895815](https://doi.org/10.1080/07350015.2021.1895815) | 1 | `raw_papers/latex/chiang2022multiwaydml__1909.03489` | `098c626b52eb` |
| `zheng2019hvblockbibd` | `T6_cv_hac_inference` | 2019 | `1910.08904` | — | 2 | `raw_papers/latex/zheng2019hvblockbibd__1910.08904` | `9d92ad5b67c3` |
| `ham2026confidenceseq` | `T7_bridges_exp_did_drl` | 2026 | `2210.08639` | [10.1287/mnsc.2024.08235](https://doi.org/10.1287/mnsc.2024.08235) | 1 | `raw_papers/latex/ham2026confidenceseq__2210.08639` | `060dd0322fb7` |
| `hu2026spectral` | `T7_bridges_exp_did_drl` | 2026 | `2609.13698` | — | 1 | `raw_papers/latex/hu2026spectral__2609.13698` | `07a90399462d` |
| `huber2026didmediation` | `T7_bridges_exp_did_drl` | 2026 | `2602.23877` | — | 1 | `raw_papers/latex/huber2026didmediation__2602.23877` | `3c68bd6edd9d` |
| `liu2026randswitchback` | `T7_bridges_exp_did_drl` | 2026 | `2602.23257` | — | 1 | `raw_papers/latex/liu2026randswitchback__2602.23257` | `eff6e53b1797` |
| `raaschou2026drivdid` | `T7_bridges_exp_did_drl` | 2026 | `2605.03699` | — | 19 | `raw_papers/latex/raaschou2026drivdid__2605.03699` | `2b78feb48b53` |
| `uehara2026opereview` | `T7_bridges_exp_did_drl` | 2026 | `2212.06355` | [10.1214/25-STS985](https://doi.org/10.1214/25-STS985) | 2 | `raw_papers/latex/uehara2026opereview__2212.06355` | `d8eed44bebda` |
| `wu2026panelmediation` | `T7_bridges_exp_did_drl` | 2026 | `2610.21339` | — | 1 | `raw_papers/latex/wu2026panelmediation__2610.21339` | `54e15c2285b6` |
| `bach2025didsens` | `T7_bridges_exp_did_drl` | 2025 | `2510.09064` | — | 14 | `raw_papers/latex/bach2025didsens__2510.09064` | `6cb7c8e502bf` |
| `lin2025unifyingts` | `T7_bridges_exp_did_drl` | 2025 | `2510.22864` | — | 1 | `raw_papers/latex/lin2025unifyingts__2510.22864` | `0f4661c31854` |
| `missault2025switchback` | `T7_bridges_exp_did_drl` | 2025 | `2506.12654` | — | 23 | `raw_papers/latex/missault2025switchback__2506.12654` | `e218aa5b0b3f` |
| `vanderlaan2025semiparametricdrl` | `T7_bridges_exp_did_drl` | 2025 | `2501.06926` | — | 4 | `raw_papers/latex/vanderlaan2025semiparametricdrl__2501.06926` | `c1698fc4abec` |
| `zhang2025contdid` | `T7_bridges_exp_did_drl` | 2026 | `2408.10509` | [10.1093/ectj/utaf024](https://doi.org/10.1093/ectj/utaf024) | 1 | `raw_papers/latex/zhang2025contdid__2408.10509` | `369dd6282390` |
| `borusyak2024imputation` | `T7_bridges_exp_did_drl` | 2024 | `2108.12419` | [10.1093/restud/rdae007](https://doi.org/10.1093/restud/rdae007) | 1 | `raw_papers/latex/borusyak2024imputation__2108.12419` | `2c723766553e` |
| `haddad2024tvcontdid` | `T7_bridges_exp_did_drl` | 2024 | `2410.21105` | — | 1 | `raw_papers/latex/haddad2024tvcontdid__2410.21105` | `3d01b30a8b02` |
| `imbens2024longterm` | `T7_bridges_exp_did_drl` | 2025 | `2202.07234` | [10.1093/jrsssb/qkae095](https://doi.org/10.1093/jrsssb/qkae095) | 2 | `raw_papers/latex/imbens2024longterm__2202.07234` | `549295e3071a` |
| `shirakawa2024ltmletransformer` | `T7_bridges_exp_did_drl` | 2024 | `2404.04399` | — | 1 | `raw_papers/latex/shirakawa2024ltmletransformer__2404.04399` | `df33b1d077c3` |
| `wen2024carryover` | `T7_bridges_exp_did_drl` | 2024 | `2403.17285` | — | 1 | `raw_papers/latex/wen2024carryover__2403.17285` | `ebd32f9b0c93` |
| `xiong2024switchback` | `T7_bridges_exp_did_drl` | 2023 | `2406.06768` | [10.2139/ssrn.4626245](https://doi.org/10.2139/ssrn.4626245) | 11 | `raw_papers/latex/xiong2024switchback__2406.06768` | `5c5a18da587c` |
| `bojinov2023switchback` | `T7_bridges_exp_did_drl` | 2023 | `2009.00148` | [10.1287/mnsc.2022.4583](https://doi.org/10.1287/mnsc.2022.4583) | 1 | `raw_papers/latex/bojinov2023switchback__2009.00148` | `8d4ff4e9796d` |
| `diaz2023lmtp` | `T7_bridges_exp_did_drl` | 2023 | `2006.01366` | [10.1080/01621459.2021.1955691](https://doi.org/10.1080/01621459.2021.1955691) | 3 | `raw_papers/latex/diaz2023lmtp__2006.01366` | `0d02f9fb2d60` |
| `han2023popinterference` | `T7_bridges_exp_did_drl` | 2024 | `2103.00553` | [10.1016/j.jeconom.2023.105565](https://doi.org/10.1016/j.jeconom.2023.105565) | 1 | `raw_papers/latex/han2023popinterference__2103.00553` | `16a526be9d8a` |
| `hatamyar2023mldid` | `T7_bridges_exp_did_drl` | 2023 | `2310.11962` | — | 3 | `raw_papers/latex/hatamyar2023mldid__2310.11962` | `02b3d40ab7c0` |
| `roth2023trendingdid` | `T7_bridges_exp_did_drl` | 2023 | `2201.01194` | [10.1016/j.jeconom.2023.03.008](https://doi.org/10.1016/j.jeconom.2023.03.008) | 3 | `raw_papers/latex/roth2023trendingdid__2201.01194` | `9785b963fbfb` |
| `ying2023proximallong` | `T7_bridges_exp_did_drl` | 2023 | `2109.07030` | [10.1093/jrsssb/qkad020](https://doi.org/10.1093/jrsssb/qkad020) | 10 | `raw_papers/latex/ying2023proximallong__2109.07030` | `7178f45cdb58` |
| `athey2022design` | `T7_bridges_exp_did_drl` | 2022 | `1808.05293` | [10.1016/j.jeconom.2020.10.012](https://doi.org/10.1016/j.jeconom.2020.10.012) | 1 | `raw_papers/latex/athey2022design__1808.05293` | `906a2b01c8b9` |
| `hu2022switchbackmixing` | `T7_bridges_exp_did_drl` | 2022 | `2209.00197` | — | 1 | `raw_papers/latex/hu2022switchbackmixing__2209.00197` | `f0ac89786530` |
| `kallus2022cursehorizon` | `T7_bridges_exp_did_drl` | 2022 | `1909.05850` | [10.1287/opre.2021.2249](https://doi.org/10.1287/opre.2021.2249) | 4 | `raw_papers/latex/kallus2022cursehorizon__1909.05850` | `ae96be2eb4dd` |
| `rytgaard2022cttmle` | `T7_bridges_exp_did_drl` | 2022 | `2105.02088` | [10.1214/21-AOS2114](https://doi.org/10.1214/21-AOS2114) | 1 | `raw_papers/latex/rytgaard2022cttmle__2105.02088` | `091215410791` |
| `arkhangelsky2021sdid` | `T7_bridges_exp_did_drl` | 2021 | `1812.09970` | [10.1257/aer.20190159](https://doi.org/10.1257/aer.20190159) | 5 | `raw_papers/latex/arkhangelsky2021sdid__1812.09970` | `cdd75f37177d` |
| `bojinov2021panel` | `T7_bridges_exp_did_drl` | 2021 | `2003.09915` | [10.3982/QE1744](https://doi.org/10.3982/QE1744) | 2 | `raw_papers/latex/bojinov2021panel__2003.09915` | `f486b9a46088` |
| `callaway2021staggered` | `T7_bridges_exp_did_drl` | 2021 | `1803.09015` | [10.1016/j.jeconom.2020.12.001](https://doi.org/10.1016/j.jeconom.2020.12.001) | 1 | `raw_papers/latex/callaway2021staggered__1803.09015` | `964280b9374e` |
| `sun2021eventstudy` | `T7_bridges_exp_did_drl` | 2021 | `1804.05785` | [10.1016/j.jeconom.2020.09.006](https://doi.org/10.1016/j.jeconom.2020.09.006) | 3 | `raw_papers/latex/sun2021eventstudy__1804.05785` | `cbe606524a08` |
| `kallus2020doublerl` | `T7_bridges_exp_did_drl` | 2020 | `1908.08526` | — | 1 | `raw_papers/latex/kallus2020doublerl__1908.08526` | `2d98e7b7d39e` |
| `santanna2020drdid` | `T7_bridges_exp_did_drl` | 2020 | `1812.01723` | [10.1016/j.jeconom.2020.06.003](https://doi.org/10.1016/j.jeconom.2020.06.003) | 1 | `raw_papers/latex/santanna2020drdid__1812.01723` | `5dc50d1cee4a` |
| `bojinov2019time` | `T7_bridges_exp_did_drl` | 2019 | `1706.07840` | [10.1080/01621459.2018.1527225](https://doi.org/10.1080/01621459.2018.1527225) | 1 | `raw_papers/latex/bojinov2019time__1706.07840` | `4abef75386f8` |
| `ahrens2025modelaveraging` | `T8_software_sensitivity` | 2025 | `2401.01645` | [10.1002/jae.3103](https://doi.org/10.1002/jae.3103) | 128 | `raw_papers/latex/ahrens2025modelaveraging__2401.01645` | `c92c00d2a6e9` |
| `polselli2025xtdml` | `T8_software_sensitivity` | 2025 | `2512.15965` | — | 13 | `raw_papers/latex/polselli2025xtdml__2512.15965` | `8d928b57e3be` |
| `ahrens2024ddml` | `T8_software_sensitivity` | 2024 | `2301.09397` | [10.1177/1536867X241233641](https://doi.org/10.1177/1536867X241233641) | 253 | `raw_papers/latex/ahrens2024ddml__2301.09397` | `2a850b0c03df` |
| `bach2024doublemlr` | `T8_software_sensitivity` | 2024 | `2103.09603` | [10.18637/jss.v108.i03](https://doi.org/10.18637/jss.v108.i03) | 1 | `raw_papers/latex/bach2024doublemlr__2103.09603` | `8c4f4783213c` |
| `bach2024hyperparam` | `T8_software_sensitivity` | 2024 | `2402.04674` | — | 5 | `raw_papers/latex/bach2024hyperparam__2402.04674` | `b2b081bb3a2d` |
| `dorn2024sensitivity` | `T8_software_sensitivity` | 2025 | `2112.11449` | [10.1080/01621459.2024.2335588](https://doi.org/10.1080/01621459.2024.2335588) | 1 | `raw_papers/latex/dorn2024sensitivity__2112.11449` | `11eb33910e1f` |
| `bach2022doublemlpy` | `T8_software_sensitivity` | 2022 | `2104.03220` | — | 1 | `raw_papers/latex/bach2022doublemlpy__2104.03220` | `cd196db4b477` |
| `chernozhukov2022sensitivity` | `T8_software_sensitivity` | 2022 | `2112.13398` | [10.3386/w30302](https://doi.org/10.3386/w30302) | 1 | `raw_papers/latex/chernozhukov2022sensitivity__2112.13398` | `9a885719c999` |
| `chen2020causalml` | `T8_software_sensitivity` | 2020 | `2002.11631` | — | 1 | `raw_papers/latex/chen2020causalml__2002.11631` | `88031716dd80` |
| `dowhy2020` | `T8_software_sensitivity` | 2020 | `2011.04216` | — | 1 | `raw_papers/latex/dowhy2020__2011.04216` | `e3abe6483015` |

---

## 2. Cached Verified PDFs (22 works)

| Bibkey | Theme | Year | Origin | Size (KB) | DOI / arXiv | Local Path | SHA-256 (prefix) |
|---|---|---:|---|---:|---|---|---|
| `chernozhukov2024causalmlbook` | `B_books` | 2024 | `arxiv_pdf_only` | removed | `arXiv:2403.02467` | `raw_papers/pdf/chernozhukov2024causalmlbook.pdf` | `49de6708ca2e` |
| `wager2024causalinf` | `B_books` | 2024 | `local_machine_copy` | removed | — | `raw_papers/pdf/wager2024causalinf.pdf` | removed |
| `hernan2020causal` | `B_books` | 2020 | `local_machine_copy` | removed | ISBN `9781420076165` | `raw_papers/pdf/hernan2020causal.pdf` | removed |
| `imbens2015causal` | `B_books` | 2015 | `local_machine_copy` | removed | [10.1017/CBO9781139025751](https://doi.org/10.1017/CBO9781139025751) | `raw_papers/pdf/imbens2015causal.pdf` | removed |
| `rosenbaum2010design` | `B_books` | 2010 | `local_machine_copy` | removed | [10.1007/978-1-4419-1213-8](https://doi.org/10.1007/978-1-4419-1213-8) | `raw_papers/pdf/rosenbaum2010design.pdf` | removed |
| `angrist2009mostly` | `B_books` | 2009 | `local_machine_copy` | removed | [10.1515/9781400829828](https://doi.org/10.1515/9781400829828) | `raw_papers/pdf/angrist2009mostly.pdf` | removed |
| `pearl2009causality` | `B_books` | 2009 | `local_machine_copy` | removed | [10.1017/CBO9780511803161](https://doi.org/10.1017/CBO9780511803161) | `raw_papers/pdf/pearl2009causality.pdf` | removed |
| `davidson2003econometric` | `B_books` | 2004 | `local_machine_copy` | removed | ISBN `9780195123722` | `raw_papers/pdf/davidson2003econometric.pdf` | removed |
| `hamilton1994timeseries` | `B_books` | 1994 | `local_machine_copy` | removed | [10.1515/9780691218632](https://doi.org/10.1515/9780691218632) | `raw_papers/pdf/hamilton1994timeseries.pdf` | removed |
| `bang2005doublyrobust` | `T1_foundations` | 2005 | `local_machine_copy` | removed | [10.1111/j.1541-0420.2005.00377.x](https://doi.org/10.1111/j.1541-0420.2005.00377.x) | `raw_papers/pdf/bang2005doublyrobust.pdf` | removed |
| `naimi2017introduction` | `T3_dynamic_snmm` | 2016 | `open_access_pdf` | 294 | [10.1093/ije/dyw323](https://doi.org/10.1093/ije/dyw323) | `raw_papers/pdf/naimi2017introduction.pdf` | `97cf67dd706c` |
| `robins1994estimation` | `T3_dynamic_snmm` | 1994 | `local_machine_copy` | removed | [10.1080/01621459.1994.10476818](https://doi.org/10.1080/01621459.1994.10476818) | `raw_papers/pdf/robins1994estimation.pdf` | removed |
| `goncalves2026semiparametriclp` | `T4_irf_lp_iv` | 2026 | `local_machine_copy` | removed | [10.24149/wp2616](https://doi.org/10.24149/wp2616) | `raw_papers/pdf/goncalves2026semiparametriclp.pdf` | removed |
| `sharma2025pcredml` | `T5_panel_dml` | 2025 | `arxiv_pdf_only` | 369 | `arXiv:2506.23297` | `raw_papers/pdf/sharma2025pcredml.pdf` | `1eba1ea1b651` |
| `lazarus2018har` | `T6_cv_hac_inference` | 2018 | `local_machine_copy` | removed | [10.1080/07350015.2018.1506926](https://doi.org/10.1080/07350015.2018.1506926) | `raw_papers/pdf/lazarus2018har.pdf` | removed |
| `mueller2014hac` | `T6_cv_hac_inference` | 2014 | `open_access_pdf` | 291 | [10.1080/07350015.2014.931238](https://doi.org/10.1080/07350015.2014.931238) | `raw_papers/pdf/mueller2014hac.pdf` | `ab1d8da679d0` |
| `bergmeir2012cv` | `T6_cv_hac_inference` | 2012 | `local_machine_copy` | removed | [10.1016/j.ins.2011.12.028](https://doi.org/10.1016/j.ins.2011.12.028) | `raw_papers/pdf/bergmeir2012cv.pdf` | removed |
| `kiefer2005newasym` | `T6_cv_hac_inference` | 2005 | `open_access_pdf` | removed | [10.1017/S0266466605050565](https://doi.org/10.1017/S0266466605050565) | `raw_papers/pdf/kiefer2005newasym.pdf` | removed |
| `newey1994automatic` | `T6_cv_hac_inference` | 1994 | `open_access_pdf` | 2,375 | [10.2307/2297912](https://doi.org/10.2307/2297912) | `raw_papers/pdf/newey1994automatic.pdf` | `bfac243b94c8` |
| `andrews1991hac` | `T6_cv_hac_inference` | 1991 | `local_machine_copy` | removed | [10.2307/2938229](https://doi.org/10.2307/2938229) | `raw_papers/pdf/andrews1991hac.pdf` | removed |
| `newey1987simple` | `T6_cv_hac_inference` | 1987 | `local_machine_copy` | removed | [10.2307/1913610](https://doi.org/10.2307/1913610) | `raw_papers/pdf/newey1987simple.pdf` | removed |
| `said1984adf` | `T6_cv_hac_inference` | 1984 | `local_machine_copy` | removed | [10.1093/biomet/71.3.599](https://doi.org/10.1093/biomet/71.3.599) | `raw_papers/pdf/said1984adf.pdf` | removed |
