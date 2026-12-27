# Fold geometry: every rule and every cell

Of 625 rules 604 passed, 0 failed, 21 are undetermined and 0 unreadable. Of the 106 at-risk rules on which the support of the derivation rests, 106 passed; the derivation is **supported**. Deviations from the protocol: one, of sections 8 and 11: before the run, a trial of a test drew 16 samples with the master seed; it printed names of columns and no estimate (amendment 1).

Written by `scripts/validate_fold_geometry.py evaluate` from the stored draws. Do not edit. The protocol is `docs/plans/active/2026-12-03_fold_geometry_protocol.md`.

## Support of the derivation

A failed control of the driver touches every rule. A replicate in law that failed without its original touches every rule on the same layout, whatever the number of folds, and every rule of D2. What is touched stays undecided until the failure is explained. Chance is not an explanation, and nothing is explained here. If every such failure were explained, the derivation would be supported.

- Failed at-risk rules: none.
- Unreadable at-risk rules: none.
- Unexplained failures of controls and replicates: none.

## Rules by prediction

| Prediction | Kind | Rules | Pass | Fail | Undetermined | Unreadable |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| P1 | control of the driver | 255 | 255 | 0 | 0 | 0 |
| P2a | at risk | 24 | 24 | 0 | 0 | 0 |
| P2a | replicate in law | 4 | 4 | 0 | 0 | 0 |
| P2b | at risk | 18 | 18 | 0 | 0 | 0 |
| P2b | replicate in law | 6 | 6 | 0 | 0 | 0 |
| P3 | at risk | 20 | 20 | 0 | 0 | 0 |
| P5 | at risk | 12 | 12 | 0 | 0 | 0 |
| P6a | forecast not derived | 54 | 51 | 0 | 3 | 0 |
| P6a | replicate in law | 10 | 10 | 0 | 0 | 0 |
| P6b | forecast not derived | 9 | 9 | 0 | 0 | 0 |
| P6b | replicate in law | 3 | 3 | 0 | 0 | 0 |
| P7 | forecast not derived | 15 | 0 | 0 | 15 | 0 |
| P7 | replicate in law | 3 | 0 | 0 | 3 | 0 |
| P8 | at risk | 28 | 28 | 0 | 0 | 0 |
| P8 | replicate in law | 8 | 8 | 0 | 0 | 0 |
| P4 | at risk | 4 | 4 | 0 | 0 | 0 |
| P4 | replicate in law | 4 | 4 | 0 | 0 | 0 |
| P9a | positive control | 15 | 15 | 0 | 0 | 0 |
| P9b | forecast not derived | 10 | 10 | 0 | 0 | 0 |
| P9c | restated from the archive | 10 | 10 | 0 | 0 | 0 |
| P10a | arithmetical sign | 12 | 12 | 0 | 0 | 0 |
| P10b | forecast not derived | 6 | 6 | 0 | 0 | 0 |
| H, ridge | forecast not derived | 94 | 94 | 0 | 0 | 0 |
| H, counterexample | at risk | 1 | 1 | 0 | 0 | 0 |

## Immateriality read as a whole

A pass is a cell that is shown immaterial, a fail one that is shown material. What an unexplained failure touches stays undecided here too, and the last column is the reading if every such failure were explained.

| Prediction | Pass | Fail | Undetermined | Unreadable | Reading | If explained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P6a | 61 | 0 | 3 | 0 | not decided | not decided |
| P7 | 0 | 0 | 18 | 0 | not decided | not decided |
| H, ridge | 94 | 0 | 0 | 0 | holds | holds |

## Failed or unreadable controls of the driver and replicates in law

None.

## Other failed or unreadable rules

None.

## Undetermined rules

**Study A, D1_rho95, 1000 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P6a | forecast not derived | M | ridge | F5 | -0.00069 | 0.00026 | 0.03313 | - | +0.00166 | undetermined |
| P6a | forecast not derived | M | ridge | F10 | -0.00089 | 0.00027 | 0.03184 | - | +0.00159 | undetermined |
| P6a | forecast not derived | M | ridge | F20 | -0.00151 | 0.00029 | 0.03127 | - | +0.00156 | undetermined |

**Study F, D1_rho80, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P7 | forecast not derived | M | forest | F5 | -0.00110 | 0.00169 | 0.05603 | - | +0.00280 | undetermined |
| P7 | forecast not derived | M | forest | F10 | -0.00083 | 0.00159 | 0.05492 | - | +0.00275 | undetermined |
| P7 | forecast not derived | M | forest | P10 | -0.00225 | 0.00177 | 0.06771 | - | +0.00339 | undetermined |
| P7 | forecast not derived | M | forest | R10 | -0.00358 | 0.00130 | 0.04995 | - | +0.00250 | undetermined |
| P7 | forecast not derived | M | forest | T10 | -0.00199 | 0.00118 | 0.04917 | - | +0.00246 | undetermined |
| P7 | forecast not derived | M | forest | N10 | -0.00130 | 0.00132 | 0.05030 | - | +0.00252 | undetermined |

**Study F, D1_rho95, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P7 | forecast not derived | M | forest | F5 | -0.00154 | 0.00164 | 0.05371 | - | +0.00269 | undetermined |
| P7 | forecast not derived | M | forest | F10 | -0.00222 | 0.00151 | 0.04973 | - | +0.00249 | undetermined |
| P7 | forecast not derived | M | forest | P10 | -0.00054 | 0.00177 | 0.06501 | - | +0.00325 | undetermined |
| P7 | forecast not derived | M | forest | R10 | -0.00039 | 0.00124 | 0.04672 | - | +0.00234 | undetermined |
| P7 | forecast not derived | M | forest | T10 | -0.00133 | 0.00121 | 0.04575 | - | +0.00229 | undetermined |
| P7 | forecast not derived | M | forest | N10 | +0.00013 | 0.00124 | 0.04693 | - | +0.00235 | undetermined |

**Study F, D2, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P7 | forecast not derived | M | forest | F5 | -0.00163 | 0.00163 | 0.05817 | - | +0.00291 | undetermined |
| P7 | forecast not derived | M | forest | F10 | -0.00206 | 0.00151 | 0.05198 | - | +0.00260 | undetermined |
| P7 | forecast not derived | M | forest | P10 | -0.00015 | 0.00179 | 0.06781 | - | +0.00339 | undetermined |
| P7 | replicate in law | M | forest | R10 | -0.00044 | 0.00133 | 0.04994 | - | +0.00250 | undetermined |
| P7 | replicate in law | M | forest | T10 | -0.00072 | 0.00123 | 0.04751 | - | +0.00238 | undetermined |
| P7 | replicate in law | M | forest | N10 | +0.00003 | 0.00135 | 0.05016 | - | +0.00251 | undetermined |

## Every rule

The rules are Z (no leak detected), M (immaterial), S (negative), V (value), C (not shown miscalibrated), U (under-covering). The statistic of P10b is the ratio of the two mean standard errors, minus 1. The bound is what the statistic is compared with; for V and P4 it is what its distance from the predicted value, or from 0, is compared with. Rule M compares the statistic plus and minus four Monte Carlo standard errors (MCSE). The threshold of materiality is 0.05 SD for the leak of one arm (rule M) and 0.10 SD for the difference of two arms.

**Study A, D0, 1000 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P1 | control of the driver | Z | ridge | F5 | +0.00032 | 0.00024 | 0.03569 | - | +0.00095 | pass |
| P1 | control of the driver | Z | ridge | F10 | +0.00053 | 0.00025 | 0.03417 | - | +0.00099 | pass |
| P1 | control of the driver | Z | ridge | F20 | +0.00019 | 0.00026 | 0.03358 | - | +0.00105 | pass |
| P1 | control of the driver | Z | ridge | P5 | -0.00006 | 0.00020 | 0.04557 | - | +0.00091 | pass |
| P1 | control of the driver | Z | ridge | P10 | -0.00003 | 0.00019 | 0.04556 | - | +0.00091 | pass |
| P1 | control of the driver | Z | ridge | P20 | +0.00001 | 0.00019 | 0.04555 | - | +0.00091 | pass |
| P1 | control of the driver | Z | ridge | R5 | -0.00004 | 0.00015 | 0.03261 | - | +0.00065 | pass |
| P1 | control of the driver | Z | ridge | R10 | -0.00002 | 0.00015 | 0.03249 | - | +0.00065 | pass |
| P1 | control of the driver | Z | ridge | R20 | -0.00001 | 0.00014 | 0.03244 | - | +0.00065 | pass |
| P1 | control of the driver | Z | ridge | T5 | +0.00004 | 0.00013 | 0.03260 | - | +0.00065 | pass |
| P1 | control of the driver | Z | ridge | T10 | +0.00011 | 0.00012 | 0.03254 | - | +0.00065 | pass |
| P1 | control of the driver | Z | ridge | T20 | +0.00010 | 0.00012 | 0.03248 | - | +0.00065 | pass |
| P1 | control of the driver | Z | ridge | Tb10 | +0.00008 | 0.00012 | 0.03255 | - | +0.00065 | pass |
| P1 | control of the driver | Z | ridge | Tb20 | +0.00010 | 0.00012 | 0.03251 | - | +0.00065 | pass |
| P1 | control of the driver | Z | ridge | N10 | -0.00000 | 0.00014 | 0.03263 | - | +0.00065 | pass |
| P1 | control of the driver | Z | ridge | N20 | +0.00008 | 0.00013 | 0.03257 | - | +0.00065 | pass |
| P1 | control of the driver | Z | ridge | IS | +0.00009 | 0.00011 | 0.03249 | - | +0.00065 | pass |
| P1 | control of the driver | Z | tknn5 | F5 | +0.00448 | 0.00325 | 0.08209 | - | +0.01300 | pass |
| P1 | control of the driver | Z | tknn5 | F10 | +0.00146 | 0.00239 | 0.06178 | - | +0.00955 | pass |
| P1 | control of the driver | Z | tknn5 | F20 | -0.00097 | 0.00179 | 0.05110 | - | +0.00717 | pass |
| P1 | control of the driver | Z | tknn5 | P5 | -0.00135 | 0.00335 | 0.09048 | - | +0.01340 | pass |
| P1 | control of the driver | Z | tknn5 | P10 | -0.00255 | 0.00248 | 0.07175 | - | +0.00991 | pass |
| P1 | control of the driver | Z | tknn5 | P20 | -0.00021 | 0.00203 | 0.06467 | - | +0.00811 | pass |
| P1 | control of the driver | Z | tknn5 | R5 | +0.00017 | 0.00303 | 0.07355 | - | +0.01212 | pass |
| P1 | control of the driver | Z | tknn5 | R10 | -0.00149 | 0.00239 | 0.06300 | - | +0.00958 | pass |
| P1 | control of the driver | Z | tknn5 | R20 | -0.00163 | 0.00179 | 0.05077 | - | +0.00718 | pass |
| P1 | control of the driver | Z | tknn5 | T5 | +0.00060 | 0.00266 | 0.06747 | - | +0.01065 | pass |
| P1 | control of the driver | Z | tknn5 | T10 | +0.00253 | 0.00182 | 0.05294 | - | +0.00729 | pass |
| P1 | control of the driver | Z | tknn5 | T20 | -0.00056 | 0.00144 | 0.04496 | - | +0.00576 | pass |
| P1 | control of the driver | Z | tknn5 | Tb10 | +0.00155 | 0.00194 | 0.05216 | - | +0.00777 | pass |
| P1 | control of the driver | Z | tknn5 | Tb20 | +0.00033 | 0.00147 | 0.04494 | - | +0.00588 | pass |
| P1 | control of the driver | Z | tknn5 | N10 | +0.00137 | 0.00202 | 0.05543 | - | +0.00807 | pass |
| P1 | control of the driver | Z | tknn5 | N20 | -0.00156 | 0.00141 | 0.04550 | - | +0.00563 | pass |
| P1 | control of the driver | Z | tknn5 | IS | -0.00079 | 0.00092 | 0.03947 | - | +0.00370 | pass |
| P1 | control of the driver | Z | tknn20 | F5 | +0.00003 | 0.00104 | 0.04152 | - | +0.00417 | pass |
| P1 | control of the driver | Z | tknn20 | F10 | -0.00020 | 0.00082 | 0.03855 | - | +0.00329 | pass |
| P1 | control of the driver | Z | tknn20 | F20 | -0.00009 | 0.00069 | 0.03637 | - | +0.00275 | pass |
| P1 | control of the driver | Z | tknn20 | P5 | +0.00100 | 0.00107 | 0.05162 | - | +0.00429 | pass |
| P1 | control of the driver | Z | tknn20 | P10 | -0.00038 | 0.00091 | 0.05009 | - | +0.00365 | pass |
| P1 | control of the driver | Z | tknn20 | P20 | +0.00103 | 0.00078 | 0.04867 | - | +0.00312 | pass |
| P1 | control of the driver | Z | tknn20 | R5 | -0.00053 | 0.00095 | 0.03906 | - | +0.00379 | pass |
| P1 | control of the driver | Z | tknn20 | R10 | -0.00041 | 0.00078 | 0.03644 | - | +0.00312 | pass |
| P1 | control of the driver | Z | tknn20 | R20 | -0.00075 | 0.00065 | 0.03490 | - | +0.00261 | pass |
| P1 | control of the driver | Z | tknn20 | T5 | +0.00018 | 0.00088 | 0.03820 | - | +0.00353 | pass |
| P1 | control of the driver | Z | tknn20 | T10 | +0.00018 | 0.00069 | 0.03566 | - | +0.00275 | pass |
| P1 | control of the driver | Z | tknn20 | T20 | -0.00040 | 0.00060 | 0.03499 | - | +0.00241 | pass |
| P1 | control of the driver | Z | tknn20 | Tb10 | +0.00038 | 0.00067 | 0.03545 | - | +0.00270 | pass |
| P1 | control of the driver | Z | tknn20 | Tb20 | -0.00027 | 0.00061 | 0.03534 | - | +0.00243 | pass |
| P1 | control of the driver | Z | tknn20 | N10 | -0.00014 | 0.00073 | 0.03594 | - | +0.00290 | pass |
| P1 | control of the driver | Z | tknn20 | N20 | +0.00030 | 0.00058 | 0.03527 | - | +0.00233 | pass |
| P1 | control of the driver | Z | tknn20 | IS | -0.00039 | 0.00046 | 0.03382 | - | +0.00185 | pass |
| P9a | positive control | C | ridge | F5, lag0 | 947.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | F5, default | 938.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | F5, cosine_t | 944.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | P10, lag0 | 948.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | P10, default | 941.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | P10, cosine_t | 945.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | R10, lag0 | 948.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | R10, default | 941.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | R10, cosine_t | 948.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | T10, lag0 | 945.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | T10, default | 941.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | T10, cosine_t | 949.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | N10, lag0 | 945.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | N10, default | 939.0 | - | - | - | 922 to 973 | pass |
| P9a | positive control | C | ridge | N10, cosine_t | 945.0 | - | - | - | 922 to 973 | pass |
| P10b | forecast not derived | ratio | ridge | T10, nw94_per_fold | -0.00562 | - | - | - | +0.05000 | pass |
| P10b | forecast not derived | ratio | ridge | R10, nw94_per_fold | -0.00553 | - | - | - | +0.05000 | pass |
| P10b | forecast not derived | ratio | ridge | N10, nw94_per_fold | -0.00562 | - | - | - | +0.05000 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | +0.00002 | 0.00001 | 0.03254 | - | +0.00325 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | +0.00000 | 0.00001 | 0.03248 | - | +0.00325 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | +0.00012 | 0.00007 | 0.03254 | - | +0.00325 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | +0.00004 | 0.00004 | 0.03248 | - | +0.00325 | pass |

**Study A, D3_rho80, 1000 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P1 | control of the driver | Z | ridge | F5 | +0.00002 | 0.00143 | 0.07842 | - | +0.00570 | pass |
| P1 | control of the driver | Z | ridge | F10 | +0.00046 | 0.00145 | 0.07794 | - | +0.00579 | pass |
| P1 | control of the driver | Z | ridge | F20 | -0.00049 | 0.00142 | 0.07551 | - | +0.00570 | pass |
| P1 | control of the driver | Z | ridge | P5 | +0.00006 | 0.00124 | 0.09828 | - | +0.00498 | pass |
| P1 | control of the driver | Z | ridge | P10 | -0.00008 | 0.00121 | 0.09792 | - | +0.00483 | pass |
| P1 | control of the driver | Z | ridge | P20 | +0.00003 | 0.00118 | 0.09756 | - | +0.00472 | pass |
| P1 | control of the driver | Z | ridge | R5 | -0.00114 | 0.00092 | 0.07378 | - | +0.00367 | pass |
| P1 | control of the driver | Z | ridge | R10 | -0.00026 | 0.00094 | 0.07362 | - | +0.00376 | pass |
| P1 | control of the driver | Z | ridge | R20 | -0.00027 | 0.00090 | 0.07313 | - | +0.00361 | pass |
| P1 | control of the driver | Z | ridge | T5 | -0.00111 | 0.00083 | 0.07291 | - | +0.00334 | pass |
| P1 | control of the driver | Z | ridge | T10 | -0.00089 | 0.00076 | 0.07218 | - | +0.00306 | pass |
| P1 | control of the driver | Z | ridge | T20 | -0.00082 | 0.00073 | 0.07166 | - | +0.00293 | pass |
| P1 | control of the driver | Z | ridge | Tb10 | -0.00089 | 0.00078 | 0.07243 | - | +0.00311 | pass |
| P1 | control of the driver | Z | ridge | Tb20 | -0.00094 | 0.00074 | 0.07202 | - | +0.00297 | pass |
| P1 | control of the driver | Z | ridge | N10 | -0.00130 | 0.00091 | 0.07387 | - | +0.00366 | pass |
| P1 | control of the driver | Z | ridge | N20 | -0.00101 | 0.00079 | 0.07260 | - | +0.00315 | pass |
| P1 | control of the driver | Z | ridge | IS | -0.00059 | 0.00070 | 0.06979 | - | +0.00280 | pass |
| P1 | control of the driver | Z | tknn5 | F5 | +0.00312 | 0.00842 | 0.19068 | - | +0.03368 | pass |
| P1 | control of the driver | Z | tknn5 | F10 | +0.00339 | 0.00620 | 0.15732 | - | +0.02479 | pass |
| P1 | control of the driver | Z | tknn5 | F20 | -0.00668 | 0.00497 | 0.12781 | - | +0.01989 | pass |
| P1 | control of the driver | Z | tknn5 | P5 | -0.00742 | 0.00842 | 0.20190 | - | +0.03367 | pass |
| P1 | control of the driver | Z | tknn5 | P10 | -0.00357 | 0.00641 | 0.16457 | - | +0.02563 | pass |
| P1 | control of the driver | Z | tknn5 | P20 | -0.00229 | 0.00544 | 0.14524 | - | +0.02177 | pass |
| P1 | control of the driver | Z | tknn5 | R5 | -0.00980 | 0.00790 | 0.18484 | - | +0.03158 | pass |
| P1 | control of the driver | Z | tknn5 | R10 | -0.00879 | 0.00614 | 0.14889 | - | +0.02457 | pass |
| P1 | control of the driver | Z | tknn5 | R20 | -0.00374 | 0.00468 | 0.12300 | - | +0.01870 | pass |
| P1 | control of the driver | Z | tknn5 | T5 | -0.01290 | 0.00744 | 0.17537 | - | +0.02975 | pass |
| P1 | control of the driver | Z | tknn5 | T10 | -0.00770 | 0.00531 | 0.12709 | - | +0.02122 | pass |
| P1 | control of the driver | Z | tknn5 | T20 | -0.00271 | 0.00385 | 0.10318 | - | +0.01539 | pass |
| P1 | control of the driver | Z | tknn5 | Tb10 | -0.00817 | 0.00514 | 0.13839 | - | +0.02054 | pass |
| P1 | control of the driver | Z | tknn5 | Tb20 | -0.00619 | 0.00425 | 0.12034 | - | +0.01700 | pass |
| P1 | control of the driver | Z | tknn5 | N10 | -0.00452 | 0.00584 | 0.14945 | - | +0.02336 | pass |
| P1 | control of the driver | Z | tknn5 | N20 | -0.00297 | 0.00447 | 0.12287 | - | +0.01787 | pass |
| P1 | control of the driver | Z | tknn5 | IS | +0.00260 | 0.00259 | 0.03688 | - | +0.01037 | pass |
| P1 | control of the driver | Z | tknn20 | F5 | +0.01104 | 0.00531 | 0.14261 | - | +0.02125 | pass |
| P1 | control of the driver | Z | tknn20 | F10 | +0.00047 | 0.00429 | 0.12084 | - | +0.01715 | pass |
| P1 | control of the driver | Z | tknn20 | F20 | -0.00296 | 0.00358 | 0.10812 | - | +0.01433 | pass |
| P1 | control of the driver | Z | tknn20 | P5 | -0.00202 | 0.00577 | 0.15755 | - | +0.02310 | pass |
| P1 | control of the driver | Z | tknn20 | P10 | -0.00870 | 0.00475 | 0.14322 | - | +0.01898 | pass |
| P1 | control of the driver | Z | tknn20 | P20 | -0.00636 | 0.00408 | 0.13660 | - | +0.01630 | pass |
| P1 | control of the driver | Z | tknn20 | R5 | +0.00442 | 0.00513 | 0.13260 | - | +0.02051 | pass |
| P1 | control of the driver | Z | tknn20 | R10 | -0.00232 | 0.00440 | 0.12145 | - | +0.01761 | pass |
| P1 | control of the driver | Z | tknn20 | R20 | -0.00291 | 0.00343 | 0.10501 | - | +0.01370 | pass |
| P1 | control of the driver | Z | tknn20 | T5 | +0.00320 | 0.00473 | 0.12501 | - | +0.01891 | pass |
| P1 | control of the driver | Z | tknn20 | T10 | -0.00410 | 0.00380 | 0.11314 | - | +0.01520 | pass |
| P1 | control of the driver | Z | tknn20 | T20 | -0.00229 | 0.00323 | 0.10648 | - | +0.01291 | pass |
| P1 | control of the driver | Z | tknn20 | Tb10 | +0.00317 | 0.00394 | 0.11830 | - | +0.01574 | pass |
| P1 | control of the driver | Z | tknn20 | Tb20 | -0.00240 | 0.00339 | 0.11068 | - | +0.01358 | pass |
| P1 | control of the driver | Z | tknn20 | N10 | +0.00359 | 0.00396 | 0.11661 | - | +0.01583 | pass |
| P1 | control of the driver | Z | tknn20 | N20 | +0.00072 | 0.00342 | 0.11089 | - | +0.01368 | pass |
| P1 | control of the driver | Z | tknn20 | IS | +0.00079 | 0.00258 | 0.05413 | - | +0.01032 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00007 | 0.00007 | 0.07218 | - | +0.00722 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00002 | 0.00007 | 0.07166 | - | +0.00717 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | +0.00025 | 0.00038 | 0.07218 | - | +0.00722 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | +0.00007 | 0.00023 | 0.07166 | - | +0.00717 | pass |

**Study A, D3_rho95, 1000 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P1 | control of the driver | Z | ridge | F5 | +0.00160 | 0.00419 | 0.16968 | - | +0.01675 | pass |
| P1 | control of the driver | Z | ridge | F10 | +0.00003 | 0.00407 | 0.15937 | - | +0.01628 | pass |
| P1 | control of the driver | Z | ridge | F20 | -0.00016 | 0.00390 | 0.15101 | - | +0.01562 | pass |
| P1 | control of the driver | Z | ridge | P5 | +0.00168 | 0.00394 | 0.21031 | - | +0.01576 | pass |
| P1 | control of the driver | Z | ridge | P10 | +0.00198 | 0.00383 | 0.20731 | - | +0.01533 | pass |
| P1 | control of the driver | Z | ridge | P20 | +0.00186 | 0.00375 | 0.20518 | - | +0.01502 | pass |
| P1 | control of the driver | Z | ridge | R5 | -0.00128 | 0.00280 | 0.15960 | - | +0.01119 | pass |
| P1 | control of the driver | Z | ridge | R10 | -0.00041 | 0.00278 | 0.15888 | - | +0.01113 | pass |
| P1 | control of the driver | Z | ridge | R20 | -0.00012 | 0.00267 | 0.15557 | - | +0.01069 | pass |
| P1 | control of the driver | Z | ridge | T5 | -0.00102 | 0.00259 | 0.15611 | - | +0.01037 | pass |
| P1 | control of the driver | Z | ridge | T10 | -0.00106 | 0.00232 | 0.15050 | - | +0.00928 | pass |
| P1 | control of the driver | Z | ridge | T20 | -0.00072 | 0.00227 | 0.14693 | - | +0.00906 | pass |
| P1 | control of the driver | Z | ridge | Tb10 | -0.00076 | 0.00235 | 0.15170 | - | +0.00941 | pass |
| P1 | control of the driver | Z | ridge | Tb20 | -0.00069 | 0.00228 | 0.14879 | - | +0.00911 | pass |
| P1 | control of the driver | Z | ridge | N10 | +0.00055 | 0.00284 | 0.16072 | - | +0.01134 | pass |
| P1 | control of the driver | Z | ridge | N20 | -0.00076 | 0.00243 | 0.15404 | - | +0.00972 | pass |
| P1 | control of the driver | Z | ridge | IS | -0.00100 | 0.00223 | 0.14219 | - | +0.00890 | pass |
| P1 | control of the driver | Z | tknn5 | F5 | +0.00989 | 0.01087 | 0.26556 | - | +0.04348 | pass |
| P1 | control of the driver | Z | tknn5 | F10 | -0.01096 | 0.00854 | 0.22540 | - | +0.03415 | pass |
| P1 | control of the driver | Z | tknn5 | F20 | +0.00716 | 0.00675 | 0.16676 | - | +0.02700 | pass |
| P1 | control of the driver | Z | tknn5 | P5 | +0.00107 | 0.01170 | 0.28607 | - | +0.04681 | pass |
| P1 | control of the driver | Z | tknn5 | P10 | -0.00057 | 0.00921 | 0.24047 | - | +0.03685 | pass |
| P1 | control of the driver | Z | tknn5 | P20 | -0.00426 | 0.00770 | 0.18108 | - | +0.03079 | pass |
| P1 | control of the driver | Z | tknn5 | R5 | -0.01417 | 0.01061 | 0.25253 | - | +0.04244 | pass |
| P1 | control of the driver | Z | tknn5 | R10 | -0.00503 | 0.00831 | 0.20460 | - | +0.03323 | pass |
| P1 | control of the driver | Z | tknn5 | R20 | -0.00833 | 0.00667 | 0.16722 | - | +0.02667 | pass |
| P1 | control of the driver | Z | tknn5 | T5 | -0.00378 | 0.00978 | 0.23723 | - | +0.03913 | pass |
| P1 | control of the driver | Z | tknn5 | T10 | -0.00097 | 0.00746 | 0.17567 | - | +0.02985 | pass |
| P1 | control of the driver | Z | tknn5 | T20 | -0.00409 | 0.00611 | 0.13356 | - | +0.02446 | pass |
| P1 | control of the driver | Z | tknn5 | Tb10 | -0.00132 | 0.00747 | 0.19124 | - | +0.02987 | pass |
| P1 | control of the driver | Z | tknn5 | Tb20 | +0.00696 | 0.00669 | 0.17337 | - | +0.02675 | pass |
| P1 | control of the driver | Z | tknn5 | N10 | -0.00771 | 0.00839 | 0.23501 | - | +0.03358 | pass |
| P1 | control of the driver | Z | tknn5 | N20 | -0.01022 | 0.00685 | 0.19773 | - | +0.02740 | pass |
| P1 | control of the driver | Z | tknn5 | IS | +0.00107 | 0.00482 | 0.05199 | - | +0.01929 | pass |
| P1 | control of the driver | Z | tknn20 | F5 | -0.00303 | 0.01004 | 0.25296 | - | +0.04016 | pass |
| P1 | control of the driver | Z | tknn20 | F10 | -0.00159 | 0.00789 | 0.20660 | - | +0.03156 | pass |
| P1 | control of the driver | Z | tknn20 | F20 | +0.00933 | 0.00645 | 0.16382 | - | +0.02579 | pass |
| P1 | control of the driver | Z | tknn20 | P5 | -0.00948 | 0.01055 | 0.28026 | - | +0.04220 | pass |
| P1 | control of the driver | Z | tknn20 | P10 | -0.00079 | 0.00860 | 0.23897 | - | +0.03439 | pass |
| P1 | control of the driver | Z | tknn20 | P20 | -0.00345 | 0.00736 | 0.18601 | - | +0.02942 | pass |
| P1 | control of the driver | Z | tknn20 | R5 | -0.01631 | 0.00902 | 0.23140 | - | +0.03610 | pass |
| P1 | control of the driver | Z | tknn20 | R10 | -0.00987 | 0.00765 | 0.20035 | - | +0.03061 | pass |
| P1 | control of the driver | Z | tknn20 | R20 | -0.00366 | 0.00654 | 0.16963 | - | +0.02616 | pass |
| P1 | control of the driver | Z | tknn20 | T5 | -0.00748 | 0.00817 | 0.21443 | - | +0.03267 | pass |
| P1 | control of the driver | Z | tknn20 | T10 | -0.00171 | 0.00681 | 0.17857 | - | +0.02723 | pass |
| P1 | control of the driver | Z | tknn20 | T20 | +0.00592 | 0.00636 | 0.16226 | - | +0.02545 | pass |
| P1 | control of the driver | Z | tknn20 | Tb10 | -0.00175 | 0.00716 | 0.20334 | - | +0.02863 | pass |
| P1 | control of the driver | Z | tknn20 | Tb20 | +0.00949 | 0.00667 | 0.18119 | - | +0.02667 | pass |
| P1 | control of the driver | Z | tknn20 | N10 | -0.00885 | 0.00781 | 0.22940 | - | +0.03122 | pass |
| P1 | control of the driver | Z | tknn20 | N20 | -0.00731 | 0.00662 | 0.20434 | - | +0.02649 | pass |
| P1 | control of the driver | Z | tknn20 | IS | -0.00103 | 0.00525 | 0.06445 | - | +0.02098 | pass |
| P9c | restated from the archive | U | ridge | F5, lag0 | 307.0 | - | - | - | below 500.0 | pass |
| P9c | restated from the archive | U | ridge | F5, default | 700.0 | - | - | - | below 850.0 | pass |
| P9c | restated from the archive | U | ridge | P10, lag0 | 310.0 | - | - | - | below 500.0 | pass |
| P9c | restated from the archive | U | ridge | P10, default | 656.0 | - | - | - | below 850.0 | pass |
| P9c | restated from the archive | U | ridge | R10, lag0 | 315.0 | - | - | - | below 500.0 | pass |
| P9c | restated from the archive | U | ridge | R10, default | 686.0 | - | - | - | below 850.0 | pass |
| P9c | restated from the archive | U | ridge | T10, lag0 | 314.0 | - | - | - | below 500.0 | pass |
| P9c | restated from the archive | U | ridge | T10, default | 702.0 | - | - | - | below 850.0 | pass |
| P9c | restated from the archive | U | ridge | N10, lag0 | 291.0 | - | - | - | below 500.0 | pass |
| P9c | restated from the archive | U | ridge | N10, default | 684.0 | - | - | - | below 850.0 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00016 | 0.00014 | 0.15050 | - | +0.01505 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00001 | 0.00013 | 0.14693 | - | +0.01469 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00088 | 0.00111 | 0.15050 | - | +0.01505 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00036 | 0.00059 | 0.14693 | - | +0.01469 | pass |

**Study A, D4, 1000 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P1 | control of the driver | Z | ridge | F5 | +0.00055 | 0.00055 | 0.03650 | - | +0.00221 | pass |
| P1 | control of the driver | Z | ridge | F10 | +0.00027 | 0.00055 | 0.03474 | - | +0.00219 | pass |
| P1 | control of the driver | Z | ridge | F20 | +0.00000 | 0.00055 | 0.03390 | - | +0.00222 | pass |
| P1 | control of the driver | Z | ridge | P5 | +0.00017 | 0.00048 | 0.04591 | - | +0.00194 | pass |
| P1 | control of the driver | Z | ridge | P10 | +0.00021 | 0.00047 | 0.04587 | - | +0.00187 | pass |
| P1 | control of the driver | Z | ridge | P20 | +0.00028 | 0.00046 | 0.04587 | - | +0.00184 | pass |
| P1 | control of the driver | Z | ridge | R5 | -0.00013 | 0.00035 | 0.03279 | - | +0.00138 | pass |
| P1 | control of the driver | Z | ridge | R10 | +0.00010 | 0.00035 | 0.03255 | - | +0.00141 | pass |
| P1 | control of the driver | Z | ridge | R20 | +0.00010 | 0.00034 | 0.03247 | - | +0.00135 | pass |
| P1 | control of the driver | Z | ridge | T5 | +0.00007 | 0.00031 | 0.03264 | - | +0.00124 | pass |
| P1 | control of the driver | Z | ridge | T10 | +0.00018 | 0.00029 | 0.03249 | - | +0.00114 | pass |
| P1 | control of the driver | Z | ridge | T20 | +0.00012 | 0.00028 | 0.03245 | - | +0.00111 | pass |
| P1 | control of the driver | Z | ridge | Tb10 | +0.00015 | 0.00029 | 0.03248 | - | +0.00115 | pass |
| P1 | control of the driver | Z | ridge | Tb20 | +0.00011 | 0.00028 | 0.03247 | - | +0.00111 | pass |
| P1 | control of the driver | Z | ridge | N10 | +0.00001 | 0.00034 | 0.03269 | - | +0.00137 | pass |
| P1 | control of the driver | Z | ridge | N20 | +0.00006 | 0.00030 | 0.03249 | - | +0.00119 | pass |
| P1 | control of the driver | Z | ridge | IS | +0.00004 | 0.00026 | 0.03237 | - | +0.00106 | pass |
| P1 | control of the driver | Z | tknn5 | F5 | +0.00005 | 0.00421 | 0.09985 | - | +0.01685 | pass |
| P1 | control of the driver | Z | tknn5 | F10 | -0.00216 | 0.00341 | 0.08123 | - | +0.01363 | pass |
| P1 | control of the driver | Z | tknn5 | F20 | -0.00018 | 0.00248 | 0.06383 | - | +0.00992 | pass |
| P1 | control of the driver | Z | tknn5 | P5 | -0.00104 | 0.00459 | 0.10995 | - | +0.01837 | pass |
| P1 | control of the driver | Z | tknn5 | P10 | -0.00084 | 0.00365 | 0.09086 | - | +0.01460 | pass |
| P1 | control of the driver | Z | tknn5 | P20 | +0.00090 | 0.00297 | 0.07913 | - | +0.01189 | pass |
| P1 | control of the driver | Z | tknn5 | R5 | +0.00271 | 0.00411 | 0.09666 | - | +0.01644 | pass |
| P1 | control of the driver | Z | tknn5 | R10 | -0.00036 | 0.00339 | 0.08101 | - | +0.01355 | pass |
| P1 | control of the driver | Z | tknn5 | R20 | -0.00151 | 0.00260 | 0.06557 | - | +0.01041 | pass |
| P1 | control of the driver | Z | tknn5 | T5 | +0.00252 | 0.00371 | 0.08864 | - | +0.01484 | pass |
| P1 | control of the driver | Z | tknn5 | T10 | -0.00149 | 0.00268 | 0.06847 | - | +0.01071 | pass |
| P1 | control of the driver | Z | tknn5 | T20 | -0.00147 | 0.00207 | 0.05590 | - | +0.00827 | pass |
| P1 | control of the driver | Z | tknn5 | Tb10 | -0.00123 | 0.00275 | 0.06912 | - | +0.01099 | pass |
| P1 | control of the driver | Z | tknn5 | Tb20 | -0.00139 | 0.00214 | 0.05697 | - | +0.00854 | pass |
| P1 | control of the driver | Z | tknn5 | N10 | -0.00187 | 0.00295 | 0.07251 | - | +0.01181 | pass |
| P1 | control of the driver | Z | tknn5 | N20 | -0.00103 | 0.00217 | 0.05996 | - | +0.00869 | pass |
| P1 | control of the driver | Z | tknn5 | IS | -0.00256 | 0.00243 | 0.07794 | - | +0.00973 | pass |
| P1 | control of the driver | Z | tknn20 | F5 | +0.00198 | 0.00214 | 0.05515 | - | +0.00857 | pass |
| P1 | control of the driver | Z | tknn20 | F10 | -0.00009 | 0.00169 | 0.05059 | - | +0.00676 | pass |
| P1 | control of the driver | Z | tknn20 | F20 | +0.00061 | 0.00134 | 0.04463 | - | +0.00536 | pass |
| P1 | control of the driver | Z | tknn20 | P5 | -0.00111 | 0.00236 | 0.06841 | - | +0.00943 | pass |
| P1 | control of the driver | Z | tknn20 | P10 | +0.00094 | 0.00193 | 0.06104 | - | +0.00771 | pass |
| P1 | control of the driver | Z | tknn20 | P20 | +0.00079 | 0.00165 | 0.05823 | - | +0.00658 | pass |
| P1 | control of the driver | Z | tknn20 | R5 | -0.00227 | 0.00199 | 0.05375 | - | +0.00797 | pass |
| P1 | control of the driver | Z | tknn20 | R10 | -0.00041 | 0.00168 | 0.04878 | - | +0.00673 | pass |
| P1 | control of the driver | Z | tknn20 | R20 | -0.00035 | 0.00134 | 0.04318 | - | +0.00536 | pass |
| P1 | control of the driver | Z | tknn20 | T5 | -0.00083 | 0.00184 | 0.05079 | - | +0.00734 | pass |
| P1 | control of the driver | Z | tknn20 | T10 | -0.00045 | 0.00147 | 0.04544 | - | +0.00586 | pass |
| P1 | control of the driver | Z | tknn20 | T20 | -0.00049 | 0.00129 | 0.04391 | - | +0.00514 | pass |
| P1 | control of the driver | Z | tknn20 | Tb10 | +0.00128 | 0.00145 | 0.04669 | - | +0.00579 | pass |
| P1 | control of the driver | Z | tknn20 | Tb20 | -0.00025 | 0.00126 | 0.04384 | - | +0.00503 | pass |
| P1 | control of the driver | Z | tknn20 | N10 | -0.00071 | 0.00150 | 0.04501 | - | +0.00598 | pass |
| P1 | control of the driver | Z | tknn20 | N20 | -0.00055 | 0.00136 | 0.04668 | - | +0.00543 | pass |
| P1 | control of the driver | Z | tknn20 | IS | +0.00025 | 0.00125 | 0.04456 | - | +0.00501 | pass |
| P9b | forecast not derived | C | ridge | F5, lag0 | 934.0 | - | - | - | 922 to 973 | pass |
| P9b | forecast not derived | C | ridge | P10, lag0 | 943.0 | - | - | - | 922 to 973 | pass |
| P9b | forecast not derived | C | ridge | R10, lag0 | 944.0 | - | - | - | 922 to 973 | pass |
| P9b | forecast not derived | C | ridge | T10, lag0 | 941.0 | - | - | - | 922 to 973 | pass |
| P9b | forecast not derived | C | ridge | N10, lag0 | 942.0 | - | - | - | 922 to 973 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00000 | 0.00003 | 0.03249 | - | +0.00325 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00001 | 0.00003 | 0.03245 | - | +0.00325 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | +0.00006 | 0.00016 | 0.03249 | - | +0.00325 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | +0.00003 | 0.00009 | 0.03245 | - | +0.00325 | pass |

**Study A, D5, 1000 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P1 | control of the driver | Z | ridge | F5 | +0.00005 | 0.00092 | 0.03961 | - | +0.00368 | pass |
| P1 | control of the driver | Z | ridge | F10 | +0.00084 | 0.00092 | 0.03798 | - | +0.00368 | pass |
| P1 | control of the driver | Z | ridge | F20 | +0.00094 | 0.00095 | 0.03626 | - | +0.00379 | pass |
| P1 | control of the driver | Z | ridge | P5 | -0.00068 | 0.00082 | 0.04725 | - | +0.00330 | pass |
| P1 | control of the driver | Z | ridge | P10 | -0.00042 | 0.00078 | 0.04641 | - | +0.00313 | pass |
| P1 | control of the driver | Z | ridge | P20 | -0.00025 | 0.00077 | 0.04580 | - | +0.00306 | pass |
| P1 | control of the driver | Z | ridge | R5 | -0.00029 | 0.00062 | 0.03548 | - | +0.00249 | pass |
| P1 | control of the driver | Z | ridge | R10 | -0.00033 | 0.00061 | 0.03518 | - | +0.00246 | pass |
| P1 | control of the driver | Z | ridge | R20 | -0.00012 | 0.00058 | 0.03438 | - | +0.00233 | pass |
| P1 | control of the driver | Z | ridge | T5 | +0.00019 | 0.00056 | 0.03449 | - | +0.00222 | pass |
| P1 | control of the driver | Z | ridge | T10 | +0.00049 | 0.00050 | 0.03347 | - | +0.00200 | pass |
| P1 | control of the driver | Z | ridge | T20 | +0.00065 | 0.00048 | 0.03270 | - | +0.00192 | pass |
| P1 | control of the driver | Z | ridge | Tb10 | +0.00055 | 0.00051 | 0.03375 | - | +0.00203 | pass |
| P1 | control of the driver | Z | ridge | Tb20 | +0.00060 | 0.00049 | 0.03319 | - | +0.00194 | pass |
| P1 | control of the driver | Z | ridge | N10 | +0.00034 | 0.00061 | 0.03537 | - | +0.00246 | pass |
| P1 | control of the driver | Z | ridge | N20 | +0.00060 | 0.00052 | 0.03413 | - | +0.00209 | pass |
| P1 | control of the driver | Z | ridge | IS | +0.00083 | 0.00046 | 0.03030 | - | +0.00183 | pass |
| P1 | control of the driver | Z | tknn5 | F5 | +0.01004 | 0.00705 | 0.15668 | - | +0.02820 | pass |
| P1 | control of the driver | Z | tknn5 | F10 | -0.00446 | 0.00523 | 0.11425 | - | +0.02091 | pass |
| P1 | control of the driver | Z | tknn5 | F20 | -0.00288 | 0.00396 | 0.08384 | - | +0.01583 | pass |
| P1 | control of the driver | Z | tknn5 | P5 | +0.00085 | 0.00759 | 0.16229 | - | +0.03035 | pass |
| P1 | control of the driver | Z | tknn5 | P10 | +0.00328 | 0.00570 | 0.11675 | - | +0.02280 | pass |
| P1 | control of the driver | Z | tknn5 | P20 | +0.00630 | 0.00415 | 0.07534 | - | +0.01659 | pass |
| P1 | control of the driver | Z | tknn5 | R5 | +0.01245 | 0.00667 | 0.14839 | - | +0.02669 | pass |
| P1 | control of the driver | Z | tknn5 | R10 | +0.00563 | 0.00534 | 0.11486 | - | +0.02138 | pass |
| P1 | control of the driver | Z | tknn5 | R20 | +0.00791 | 0.00394 | 0.08102 | - | +0.01576 | pass |
| P1 | control of the driver | Z | tknn5 | T5 | +0.00776 | 0.00601 | 0.12872 | - | +0.02403 | pass |
| P1 | control of the driver | Z | tknn5 | T10 | +0.00453 | 0.00427 | 0.08978 | - | +0.01710 | pass |
| P1 | control of the driver | Z | tknn5 | T20 | +0.00515 | 0.00302 | 0.05686 | - | +0.01207 | pass |
| P1 | control of the driver | Z | tknn5 | Tb10 | -0.00124 | 0.00462 | 0.10206 | - | +0.01849 | pass |
| P1 | control of the driver | Z | tknn5 | Tb20 | +0.00112 | 0.00337 | 0.07782 | - | +0.01347 | pass |
| P1 | control of the driver | Z | tknn5 | N10 | +0.01215 | 0.00517 | 0.12359 | - | +0.02069 | pass |
| P1 | control of the driver | Z | tknn5 | N20 | +0.00230 | 0.00379 | 0.10027 | - | +0.01515 | pass |
| P1 | control of the driver | Z | tknn5 | IS | +0.00098 | 0.00162 | 0.00817 | - | +0.00649 | pass |
| P1 | control of the driver | Z | tknn20 | F5 | +0.00431 | 0.00396 | 0.09572 | - | +0.01586 | pass |
| P1 | control of the driver | Z | tknn20 | F10 | -0.00284 | 0.00306 | 0.07648 | - | +0.01224 | pass |
| P1 | control of the driver | Z | tknn20 | F20 | -0.00336 | 0.00244 | 0.06258 | - | +0.00976 | pass |
| P1 | control of the driver | Z | tknn20 | P5 | -0.00225 | 0.00429 | 0.11014 | - | +0.01716 | pass |
| P1 | control of the driver | Z | tknn20 | P10 | -0.00333 | 0.00323 | 0.08500 | - | +0.01294 | pass |
| P1 | control of the driver | Z | tknn20 | P20 | -0.00119 | 0.00262 | 0.06127 | - | +0.01046 | pass |
| P1 | control of the driver | Z | tknn20 | R5 | +0.00289 | 0.00381 | 0.09155 | - | +0.01523 | pass |
| P1 | control of the driver | Z | tknn20 | R10 | -0.00038 | 0.00301 | 0.07806 | - | +0.01202 | pass |
| P1 | control of the driver | Z | tknn20 | R20 | -0.00059 | 0.00231 | 0.05985 | - | +0.00926 | pass |
| P1 | control of the driver | Z | tknn20 | T5 | +0.00088 | 0.00341 | 0.08098 | - | +0.01363 | pass |
| P1 | control of the driver | Z | tknn20 | T10 | -0.00059 | 0.00247 | 0.06537 | - | +0.00989 | pass |
| P1 | control of the driver | Z | tknn20 | T20 | -0.00080 | 0.00196 | 0.05064 | - | +0.00783 | pass |
| P1 | control of the driver | Z | tknn20 | Tb10 | -0.00276 | 0.00272 | 0.07433 | - | +0.01087 | pass |
| P1 | control of the driver | Z | tknn20 | Tb20 | -0.00167 | 0.00221 | 0.06155 | - | +0.00883 | pass |
| P1 | control of the driver | Z | tknn20 | N10 | +0.00477 | 0.00290 | 0.08334 | - | +0.01162 | pass |
| P1 | control of the driver | Z | tknn20 | N20 | -0.00108 | 0.00237 | 0.07544 | - | +0.00947 | pass |
| P1 | control of the driver | Z | tknn20 | IS | +0.00148 | 0.00162 | 0.01307 | - | +0.00647 | pass |
| P9b | forecast not derived | C | ridge | F5, lag0 | 930.0 | - | - | - | 922 to 973 | pass |
| P9b | forecast not derived | C | ridge | P10, lag0 | 946.0 | - | - | - | 922 to 973 | pass |
| P9b | forecast not derived | C | ridge | R10, lag0 | 926.0 | - | - | - | 922 to 973 | pass |
| P9b | forecast not derived | C | ridge | T10, lag0 | 936.0 | - | - | - | 922 to 973 | pass |
| P9b | forecast not derived | C | ridge | N10, lag0 | 926.0 | - | - | - | 922 to 973 | pass |
| P10b | forecast not derived | ratio | ridge | T10, nw94_per_fold | -0.00957 | - | - | - | +0.05000 | pass |
| P10b | forecast not derived | ratio | ridge | R10, nw94_per_fold | -0.01052 | - | - | - | +0.05000 | pass |
| P10b | forecast not derived | ratio | ridge | N10, nw94_per_fold | -0.00910 | - | - | - | +0.05000 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | +0.00001 | 0.00005 | 0.03347 | - | +0.00335 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | +0.00005 | 0.00005 | 0.03270 | - | +0.00327 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | +0.00020 | 0.00027 | 0.03347 | - | +0.00335 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | +0.00000 | 0.00015 | 0.03270 | - | +0.00327 | pass |

**Study B, D1_rho80, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2a | at risk | S | tknn5 | F20 | -0.02315 | 0.00081 | 0.09083 | - | -0.00325 | pass |
| P2a | at risk | S | tknn5 | P20 | -0.03365 | 0.00094 | 0.11592 | - | -0.00374 | pass |
| P2a | at risk | S | tknn5 | R20 | -0.02328 | 0.00076 | 0.08812 | - | -0.00305 | pass |
| P2a | at risk | S | tknn5 | T20 | -0.03505 | 0.00075 | 0.08984 | - | -0.00299 | pass |
| P3 | at risk | V | tknn5 | F20 | -0.02315 | 0.00081 | 0.09083 | -0.02591 | +0.00843 | pass |
| P3 | at risk | V | tknn5 | P20 | -0.03365 | 0.00094 | 0.11592 | -0.03639 | +0.01102 | pass |
| P3 | at risk | V | tknn5 | R20 | -0.02328 | 0.00076 | 0.08812 | -0.02402 | +0.00785 | pass |
| P3 | at risk | V | tknn5 | T20 | -0.03505 | 0.00075 | 0.08984 | -0.03604 | +0.01020 | pass |
| P5 | at risk | V | tknn5 | Tb20 | -0.00894 | 0.00068 | 0.08377 | -0.00932 | +0.00456 | pass |
| P5 | at risk | V | tknn5 | N20 | -0.00412 | 0.00076 | 0.09068 | -0.00368 | +0.00377 | pass |
| P8 | at risk | V | tknn5 | F20 | +0.02453 | 0.00084 | 0.08406 | +0.02626 | +0.00861 | pass |
| P8 | at risk | V | tknn5 | P20 | +0.02519 | 0.00106 | 0.10574 | +0.02626 | +0.00948 | pass |
| P8 | at risk | V | tknn5 | R20 | +0.02645 | 0.00079 | 0.07913 | +0.02626 | +0.00842 | pass |
| P8 | at risk | V | tknn5 | T20 | +0.02247 | 0.00075 | 0.07476 | +0.02251 | +0.00749 | pass |
| P8 | at risk | V | tknn5 | Tb20 | +0.02240 | 0.00075 | 0.07503 | +0.02181 | +0.00736 | pass |
| P8 | at risk | V | tknn5 | N20 | +0.02340 | 0.00075 | 0.07474 | +0.02253 | +0.00750 | pass |

**Study B, D1_rho80, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2a | at risk | S | tknn5 | F20 | -0.01097 | 0.00063 | 0.06230 | - | -0.00253 | pass |
| P2a | at risk | S | tknn5 | P20 | -0.02094 | 0.00072 | 0.07778 | - | -0.00289 | pass |
| P2a | at risk | S | tknn5 | R20 | -0.00983 | 0.00062 | 0.06175 | - | -0.00249 | pass |
| P2a | at risk | S | tknn5 | T20 | -0.01934 | 0.00053 | 0.05752 | - | -0.00210 | pass |
| P3 | at risk | V | tknn5 | F20 | -0.01097 | 0.00063 | 0.06230 | -0.01157 | +0.00484 | pass |
| P3 | at risk | V | tknn5 | P20 | -0.02094 | 0.00072 | 0.07778 | -0.02016 | +0.00692 | pass |
| P3 | at risk | V | tknn5 | R20 | -0.00983 | 0.00062 | 0.06175 | -0.01066 | +0.00462 | pass |
| P3 | at risk | V | tknn5 | T20 | -0.01934 | 0.00053 | 0.05752 | -0.01930 | +0.00596 | pass |
| P5 | at risk | V | tknn5 | Tb20 | -0.00407 | 0.00053 | 0.05797 | -0.00321 | +0.00277 | pass |
| P5 | at risk | V | tknn5 | N20 | +0.00059 | 0.00055 | 0.05956 | -0.00007 | +0.00220 | pass |
| P8 | at risk | V | tknn5 | F20 | +0.02584 | 0.00059 | 0.05902 | +0.02626 | +0.00761 | pass |
| P8 | at risk | V | tknn5 | P20 | +0.02706 | 0.00073 | 0.07275 | +0.02626 | +0.00816 | pass |
| P8 | at risk | V | tknn5 | R20 | +0.02565 | 0.00057 | 0.05744 | +0.02626 | +0.00755 | pass |
| P8 | at risk | V | tknn5 | T20 | +0.02471 | 0.00052 | 0.05152 | +0.02459 | +0.00698 | pass |
| P8 | at risk | V | tknn5 | Tb20 | +0.02511 | 0.00052 | 0.05194 | +0.02458 | +0.00699 | pass |
| P8 | at risk | V | tknn5 | N20 | +0.02425 | 0.00052 | 0.05190 | +0.02477 | +0.00703 | pass |

**Study B, D1_rho95, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2a | at risk | S | tknn5 | F20 | -0.01515 | 0.00082 | 0.09070 | - | -0.00327 | pass |
| P2a | at risk | S | tknn5 | P20 | -0.01588 | 0.00094 | 0.11843 | - | -0.00374 | pass |
| P2a | at risk | S | tknn5 | R20 | -0.01505 | 0.00076 | 0.08740 | - | -0.00306 | pass |
| P2a | at risk | S | tknn5 | T20 | -0.01570 | 0.00074 | 0.08880 | - | -0.00298 | pass |
| P3 | at risk | V | tknn5 | F20 | -0.01515 | 0.00082 | 0.09070 | -0.01539 | +0.00634 | pass |
| P3 | at risk | V | tknn5 | P20 | -0.01588 | 0.00094 | 0.11843 | -0.01696 | +0.00713 | pass |
| P3 | at risk | V | tknn5 | R20 | -0.01505 | 0.00076 | 0.08740 | -0.01503 | +0.00607 | pass |
| P3 | at risk | V | tknn5 | T20 | -0.01570 | 0.00074 | 0.08880 | -0.01691 | +0.00636 | pass |
| P5 | at risk | V | tknn5 | Tb20 | -0.01256 | 0.00068 | 0.08449 | -0.01240 | +0.00519 | pass |
| P5 | at risk | V | tknn5 | N20 | -0.01037 | 0.00076 | 0.09079 | -0.00997 | +0.00503 | pass |

**Study B, D1_rho95, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2a | at risk | S | tknn5 | F20 | -0.01082 | 0.00063 | 0.06389 | - | -0.00254 | pass |
| P2a | at risk | S | tknn5 | P20 | -0.01351 | 0.00070 | 0.07871 | - | -0.00280 | pass |
| P2a | at risk | S | tknn5 | R20 | -0.01053 | 0.00061 | 0.06230 | - | -0.00245 | pass |
| P2a | at risk | S | tknn5 | T20 | -0.01285 | 0.00052 | 0.05861 | - | -0.00208 | pass |
| P3 | at risk | V | tknn5 | F20 | -0.01082 | 0.00063 | 0.06389 | -0.01126 | +0.00479 | pass |
| P3 | at risk | V | tknn5 | P20 | -0.01351 | 0.00070 | 0.07871 | -0.01417 | +0.00564 | pass |
| P3 | at risk | V | tknn5 | R20 | -0.01053 | 0.00061 | 0.06230 | -0.01080 | +0.00461 | pass |
| P3 | at risk | V | tknn5 | T20 | -0.01285 | 0.00052 | 0.05861 | -0.01388 | +0.00486 | pass |
| P5 | at risk | V | tknn5 | Tb20 | -0.00900 | 0.00052 | 0.05861 | -0.00919 | +0.00393 | pass |
| P5 | at risk | V | tknn5 | N20 | -0.00391 | 0.00053 | 0.05919 | -0.00374 | +0.00287 | pass |

**Study B, D2, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2a | at risk | S | tknn5 | F20 | -0.02405 | 0.00083 | 0.08974 | - | -0.00332 | pass |
| P2a | at risk | S | tknn5 | P20 | -0.03526 | 0.00095 | 0.11565 | - | -0.00381 | pass |
| P2a | replicate in law | S | tknn5 | R20 | -0.02176 | 0.00077 | 0.08755 | - | -0.00310 | pass |
| P2a | replicate in law | S | tknn5 | T20 | -0.03517 | 0.00074 | 0.08977 | - | -0.00298 | pass |
| P8 | at risk | V | tknn5 | F20 | +0.02433 | 0.00084 | 0.08380 | +0.02626 | +0.00860 | pass |
| P8 | at risk | V | tknn5 | P20 | +0.02385 | 0.00105 | 0.10483 | +0.02626 | +0.00945 | pass |
| P8 | replicate in law | V | tknn5 | R20 | +0.02370 | 0.00079 | 0.07861 | +0.02626 | +0.00840 | pass |
| P8 | replicate in law | V | tknn5 | T20 | +0.02086 | 0.00074 | 0.07369 | +0.02251 | +0.00745 | pass |
| P8 | replicate in law | V | tknn5 | Tb20 | +0.02034 | 0.00074 | 0.07390 | +0.02181 | +0.00732 | pass |
| P8 | replicate in law | V | tknn5 | N20 | +0.02095 | 0.00074 | 0.07389 | +0.02253 | +0.00746 | pass |

**Study B, D2, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2a | at risk | S | tknn5 | F20 | -0.01051 | 0.00063 | 0.06239 | - | -0.00252 | pass |
| P2a | at risk | S | tknn5 | P20 | -0.02002 | 0.00071 | 0.07837 | - | -0.00286 | pass |
| P2a | replicate in law | S | tknn5 | R20 | -0.01058 | 0.00063 | 0.06234 | - | -0.00253 | pass |
| P2a | replicate in law | S | tknn5 | T20 | -0.01886 | 0.00053 | 0.05742 | - | -0.00214 | pass |
| P8 | at risk | V | tknn5 | F20 | +0.02505 | 0.00058 | 0.05850 | +0.02626 | +0.00759 | pass |
| P8 | at risk | V | tknn5 | P20 | +0.02468 | 0.00072 | 0.07230 | +0.02626 | +0.00814 | pass |
| P8 | replicate in law | V | tknn5 | R20 | +0.02553 | 0.00057 | 0.05690 | +0.02626 | +0.00753 | pass |
| P8 | replicate in law | V | tknn5 | T20 | +0.02383 | 0.00051 | 0.05142 | +0.02459 | +0.00697 | pass |
| P8 | replicate in law | V | tknn5 | Tb20 | +0.02405 | 0.00052 | 0.05160 | +0.02458 | +0.00698 | pass |
| P8 | replicate in law | V | tknn5 | N20 | +0.02420 | 0.00052 | 0.05182 | +0.02477 | +0.00703 | pass |

**Study B, D1_rho00, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2a | at risk | S | tknn5 | F20 | -0.00756 | 0.00074 | 0.08178 | - | -0.00297 | pass |
| P2a | at risk | S | tknn5 | P20 | -0.01403 | 0.00084 | 0.10565 | - | -0.00336 | pass |
| P2a | at risk | S | tknn5 | R20 | -0.00853 | 0.00069 | 0.07908 | - | -0.00276 | pass |
| P2a | at risk | S | tknn5 | T20 | -0.01374 | 0.00066 | 0.08046 | - | -0.00264 | pass |
| P3 | at risk | V | tknn5 | F20 | -0.00756 | 0.00074 | 0.08178 | -0.00741 | +0.00445 | pass |
| P3 | at risk | V | tknn5 | P20 | -0.01403 | 0.00084 | 0.10565 | -0.01333 | +0.00602 | pass |
| P3 | at risk | V | tknn5 | R20 | -0.00853 | 0.00069 | 0.07908 | -0.00667 | +0.00409 | pass |
| P3 | at risk | V | tknn5 | T20 | -0.01374 | 0.00066 | 0.08046 | -0.01267 | +0.00518 | pass |
| P5 | at risk | V | tknn5 | Tb20 | +0.00012 | 0.00061 | 0.07577 | +0.00000 | +0.00245 | pass |
| P5 | at risk | V | tknn5 | N20 | -0.00150 | 0.00069 | 0.08215 | +0.00000 | +0.00275 | pass |
| P8 | at risk | V | tknn5 | F20 | +0.05432 | 0.00076 | 0.07584 | +0.05333 | +0.01370 | pass |
| P8 | at risk | V | tknn5 | P20 | +0.05254 | 0.00096 | 0.09578 | +0.05333 | +0.01450 | pass |
| P8 | at risk | V | tknn5 | R20 | +0.05419 | 0.00071 | 0.07079 | +0.05333 | +0.01350 | pass |
| P8 | at risk | V | tknn5 | T20 | +0.04908 | 0.00067 | 0.06652 | +0.04853 | +0.01237 | pass |
| P8 | at risk | V | tknn5 | Tb20 | +0.04876 | 0.00067 | 0.06750 | +0.04813 | +0.01233 | pass |
| P8 | at risk | V | tknn5 | N20 | +0.05037 | 0.00068 | 0.06751 | +0.04907 | +0.01251 | pass |

**Study A, D1_rho00, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | at risk | S | tknn5 | IS | -0.17191 | 0.00186 | 0.07011 | - | -0.00744 | pass |
| P2b | at risk | S | tknn20 | IS | -0.04455 | 0.00101 | 0.06252 | - | -0.00403 | pass |
| P6b | forecast not derived | S | ridge | IS | -0.00984 | 0.00051 | 0.06097 | - | -0.00204 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00097 | 0.00015 | 0.06185 | - | +0.00619 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00167 | 0.00017 | 0.06160 | - | +0.00616 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00190 | 0.00035 | 0.06185 | - | +0.00619 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00201 | 0.00023 | 0.06160 | - | +0.00616 | pass |

**Study A, D1_rho00, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | at risk | S | tknn5 | IS | -0.17083 | 0.00116 | 0.04451 | - | -0.00463 | pass |
| P2b | at risk | S | tknn20 | IS | -0.04163 | 0.00063 | 0.04153 | - | -0.00252 | pass |
| P6b | forecast not derived | S | ridge | IS | -0.00426 | 0.00021 | 0.04023 | - | -0.00086 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00022 | 0.00004 | 0.04022 | - | +0.00402 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00032 | 0.00004 | 0.04029 | - | +0.00403 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00083 | 0.00013 | 0.04022 | - | +0.00402 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00059 | 0.00008 | 0.04029 | - | +0.00403 | pass |

**Study A, D1_rho00, 1000 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | at risk | S | tknn5 | IS | -0.17222 | 0.00082 | 0.03214 | - | -0.00330 | pass |
| P2b | at risk | S | tknn20 | IS | -0.04030 | 0.00043 | 0.02933 | - | -0.00172 | pass |
| P6a | forecast not derived | M | ridge | F5 | -0.00040 | 0.00023 | 0.03133 | - | +0.00157 | pass |
| P6a | forecast not derived | M | ridge | F10 | -0.00010 | 0.00024 | 0.03020 | - | +0.00151 | pass |
| P6a | forecast not derived | M | ridge | F20 | -0.00014 | 0.00024 | 0.02969 | - | +0.00148 | pass |
| P6a | forecast not derived | M | ridge | P5 | -0.00001 | 0.00019 | 0.04046 | - | +0.00202 | pass |
| P6a | forecast not derived | M | ridge | P10 | -0.00008 | 0.00018 | 0.04041 | - | +0.00202 | pass |
| P6a | forecast not derived | M | ridge | P20 | -0.00011 | 0.00018 | 0.04037 | - | +0.00202 | pass |
| P6a | forecast not derived | M | ridge | R5 | -0.00005 | 0.00014 | 0.02872 | - | +0.00144 | pass |
| P6a | forecast not derived | M | ridge | R10 | +0.00008 | 0.00014 | 0.02877 | - | +0.00144 | pass |
| P6a | forecast not derived | M | ridge | R20 | +0.00004 | 0.00013 | 0.02874 | - | +0.00144 | pass |
| P6a | forecast not derived | M | ridge | T5 | -0.00012 | 0.00013 | 0.02863 | - | +0.00143 | pass |
| P6a | forecast not derived | M | ridge | T10 | -0.00013 | 0.00011 | 0.02865 | - | +0.00143 | pass |
| P6a | forecast not derived | M | ridge | T20 | -0.00016 | 0.00011 | 0.02863 | - | +0.00143 | pass |
| P6a | forecast not derived | M | ridge | Tb10 | -0.00014 | 0.00011 | 0.02865 | - | +0.00143 | pass |
| P6a | forecast not derived | M | ridge | Tb20 | -0.00012 | 0.00011 | 0.02864 | - | +0.00143 | pass |
| P6a | forecast not derived | M | ridge | N10 | -0.00006 | 0.00014 | 0.02872 | - | +0.00144 | pass |
| P6a | forecast not derived | M | ridge | N20 | -0.00012 | 0.00012 | 0.02866 | - | +0.00143 | pass |
| P6b | forecast not derived | S | ridge | IS | -0.00213 | 0.00010 | 0.02858 | - | -0.00040 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00002 | 0.00001 | 0.02865 | - | +0.00286 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00006 | 0.00001 | 0.02863 | - | +0.00286 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00032 | 0.00007 | 0.02865 | - | +0.00286 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00018 | 0.00004 | 0.02863 | - | +0.00286 | pass |

**Study A, D1_rho80, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | at risk | S | tknn5 | IS | -0.07607 | 0.00214 | 0.08815 | - | -0.00855 | pass |
| P2b | at risk | S | tknn20 | IS | -0.04455 | 0.00118 | 0.07355 | - | -0.00473 | pass |
| P6b | forecast not derived | S | ridge | IS | -0.00865 | 0.00061 | 0.07122 | - | -0.00244 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00188 | 0.00017 | 0.07161 | - | +0.00716 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00311 | 0.00039 | 0.07161 | - | +0.00716 | pass |

**Study A, D1_rho80, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | at risk | S | tknn5 | IS | -0.07710 | 0.00132 | 0.05403 | - | -0.00526 | pass |
| P2b | at risk | S | tknn20 | IS | -0.04356 | 0.00072 | 0.04616 | - | -0.00286 | pass |
| P6b | forecast not derived | S | ridge | IS | -0.00322 | 0.00024 | 0.04456 | - | -0.00096 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00027 | 0.00004 | 0.04474 | - | +0.00447 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00052 | 0.00004 | 0.04467 | - | +0.00447 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00070 | 0.00015 | 0.04474 | - | +0.00447 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00059 | 0.00009 | 0.04467 | - | +0.00447 | pass |

**Study A, D1_rho80, 1000 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | at risk | S | tknn5 | IS | -0.07547 | 0.00094 | 0.03820 | - | -0.00377 | pass |
| P2b | at risk | S | tknn20 | IS | -0.04336 | 0.00050 | 0.03267 | - | -0.00201 | pass |
| P6a | forecast not derived | M | ridge | F5 | +0.00023 | 0.00026 | 0.03504 | - | +0.00175 | pass |
| P6a | forecast not derived | M | ridge | F10 | +0.00028 | 0.00026 | 0.03345 | - | +0.00167 | pass |
| P6a | forecast not derived | M | ridge | F20 | +0.00014 | 0.00027 | 0.03274 | - | +0.00164 | pass |
| P6a | forecast not derived | M | ridge | P5 | +0.00025 | 0.00021 | 0.04435 | - | +0.00222 | pass |
| P6a | forecast not derived | M | ridge | P10 | +0.00021 | 0.00020 | 0.04433 | - | +0.00222 | pass |
| P6a | forecast not derived | M | ridge | P20 | +0.00010 | 0.00020 | 0.04432 | - | +0.00222 | pass |
| P6a | forecast not derived | M | ridge | R5 | -0.00001 | 0.00016 | 0.03162 | - | +0.00158 | pass |
| P6a | forecast not derived | M | ridge | R10 | +0.00005 | 0.00016 | 0.03167 | - | +0.00158 | pass |
| P6a | forecast not derived | M | ridge | R20 | -0.00002 | 0.00015 | 0.03162 | - | +0.00158 | pass |
| P6a | forecast not derived | M | ridge | T5 | -0.00003 | 0.00015 | 0.03149 | - | +0.00157 | pass |
| P6a | forecast not derived | M | ridge | T10 | -0.00008 | 0.00013 | 0.03151 | - | +0.00158 | pass |
| P6a | forecast not derived | M | ridge | T20 | -0.00017 | 0.00013 | 0.03146 | - | +0.00157 | pass |
| P6a | forecast not derived | M | ridge | Tb10 | +0.00000 | 0.00013 | 0.03150 | - | +0.00158 | pass |
| P6a | forecast not derived | M | ridge | Tb20 | -0.00001 | 0.00013 | 0.03147 | - | +0.00157 | pass |
| P6a | forecast not derived | M | ridge | N10 | +0.00002 | 0.00016 | 0.03155 | - | +0.00158 | pass |
| P6a | forecast not derived | M | ridge | N20 | +0.00004 | 0.00014 | 0.03153 | - | +0.00158 | pass |
| P6b | forecast not derived | S | ridge | IS | -0.00183 | 0.00012 | 0.03142 | - | -0.00049 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00009 | 0.00001 | 0.03151 | - | +0.00315 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00016 | 0.00002 | 0.03146 | - | +0.00315 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00033 | 0.00008 | 0.03151 | - | +0.00315 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00025 | 0.00005 | 0.03146 | - | +0.00315 | pass |
| H, counterexample | at risk | negative and material | tknn5 | T20 - N20 | -0.00962 | 0.00101 | 0.04517 | -0.01023 | -0.00452 | pass |

**Study A, D1_rho95, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | at risk | S | tknn5 | IS | -0.02028 | 0.00207 | 0.08761 | - | -0.00826 | pass |
| P2b | at risk | S | tknn20 | IS | -0.01858 | 0.00113 | 0.07522 | - | -0.00453 | pass |
| P6b | forecast not derived | S | ridge | IS | -0.00577 | 0.00061 | 0.07226 | - | -0.00244 | pass |

**Study A, D1_rho95, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | at risk | S | tknn5 | IS | -0.01924 | 0.00134 | 0.05398 | - | -0.00535 | pass |
| P2b | at risk | S | tknn20 | IS | -0.01898 | 0.00066 | 0.04649 | - | -0.00263 | pass |
| P6b | forecast not derived | S | ridge | IS | -0.00232 | 0.00024 | 0.04490 | - | -0.00095 | pass |

**Study A, D1_rho95, 1000 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | at risk | S | tknn5 | IS | -0.02082 | 0.00092 | 0.03624 | - | -0.00367 | pass |
| P2b | at risk | S | tknn20 | IS | -0.01954 | 0.00048 | 0.03115 | - | -0.00192 | pass |
| P6a | forecast not derived | M | ridge | F5 | -0.00069 | 0.00026 | 0.03313 | - | +0.00166 | undetermined |
| P6a | forecast not derived | M | ridge | F10 | -0.00089 | 0.00027 | 0.03184 | - | +0.00159 | undetermined |
| P6a | forecast not derived | M | ridge | F20 | -0.00151 | 0.00029 | 0.03127 | - | +0.00156 | undetermined |
| P6a | forecast not derived | M | ridge | P5 | -0.00046 | 0.00022 | 0.04307 | - | +0.00215 | pass |
| P6a | forecast not derived | M | ridge | P10 | -0.00054 | 0.00021 | 0.04308 | - | +0.00215 | pass |
| P6a | forecast not derived | M | ridge | P20 | -0.00069 | 0.00021 | 0.04307 | - | +0.00215 | pass |
| P6a | forecast not derived | M | ridge | R5 | -0.00029 | 0.00016 | 0.03010 | - | +0.00151 | pass |
| P6a | forecast not derived | M | ridge | R10 | -0.00028 | 0.00016 | 0.03006 | - | +0.00150 | pass |
| P6a | forecast not derived | M | ridge | R20 | -0.00039 | 0.00016 | 0.03002 | - | +0.00150 | pass |
| P6a | forecast not derived | M | ridge | T5 | -0.00025 | 0.00015 | 0.03007 | - | +0.00150 | pass |
| P6a | forecast not derived | M | ridge | T10 | -0.00032 | 0.00013 | 0.03001 | - | +0.00150 | pass |
| P6a | forecast not derived | M | ridge | T20 | -0.00047 | 0.00013 | 0.02997 | - | +0.00150 | pass |
| P6a | forecast not derived | M | ridge | Tb10 | -0.00023 | 0.00014 | 0.03005 | - | +0.00150 | pass |
| P6a | forecast not derived | M | ridge | Tb20 | -0.00032 | 0.00013 | 0.03000 | - | +0.00150 | pass |
| P6a | forecast not derived | M | ridge | N10 | -0.00020 | 0.00016 | 0.03013 | - | +0.00151 | pass |
| P6a | forecast not derived | M | ridge | N20 | -0.00014 | 0.00014 | 0.03003 | - | +0.00150 | pass |
| P6b | forecast not derived | S | ridge | IS | -0.00131 | 0.00012 | 0.02993 | - | -0.00050 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00011 | 0.00001 | 0.03001 | - | +0.00300 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00033 | 0.00007 | 0.03001 | - | +0.00300 | pass |

**Study A, D2, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | replicate in law | S | tknn5 | IS | -0.07400 | 0.00207 | 0.08554 | - | -0.00828 | pass |
| P2b | replicate in law | S | tknn20 | IS | -0.04191 | 0.00114 | 0.07496 | - | -0.00455 | pass |
| P6b | replicate in law | S | ridge | IS | -0.00823 | 0.00061 | 0.07296 | - | -0.00243 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00166 | 0.00017 | 0.07343 | - | +0.00734 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00248 | 0.00039 | 0.07343 | - | +0.00734 | pass |

**Study A, D2, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | replicate in law | S | tknn5 | IS | -0.07627 | 0.00131 | 0.05291 | - | -0.00522 | pass |
| P2b | replicate in law | S | tknn20 | IS | -0.04266 | 0.00070 | 0.04442 | - | -0.00282 | pass |
| P6b | replicate in law | S | ridge | IS | -0.00372 | 0.00025 | 0.04363 | - | -0.00098 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00032 | 0.00004 | 0.04385 | - | +0.00438 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00061 | 0.00004 | 0.04386 | - | +0.00439 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00080 | 0.00015 | 0.04385 | - | +0.00438 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00084 | 0.00009 | 0.04386 | - | +0.00439 | pass |

**Study A, D2, 1000 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2b | replicate in law | S | tknn5 | IS | -0.07287 | 0.00095 | 0.03944 | - | -0.00381 | pass |
| P2b | replicate in law | S | tknn20 | IS | -0.04246 | 0.00049 | 0.03313 | - | -0.00196 | pass |
| P6a | forecast not derived | M | ridge | F5 | -0.00009 | 0.00025 | 0.03387 | - | +0.00169 | pass |
| P6a | forecast not derived | M | ridge | F10 | -0.00020 | 0.00027 | 0.03305 | - | +0.00165 | pass |
| P6a | forecast not derived | M | ridge | F20 | -0.00020 | 0.00027 | 0.03254 | - | +0.00163 | pass |
| P6a | forecast not derived | M | ridge | P5 | -0.00012 | 0.00021 | 0.04432 | - | +0.00222 | pass |
| P6a | forecast not derived | M | ridge | P10 | -0.00015 | 0.00020 | 0.04431 | - | +0.00222 | pass |
| P6a | forecast not derived | M | ridge | P20 | -0.00023 | 0.00020 | 0.04433 | - | +0.00222 | pass |
| P6a | replicate in law | M | ridge | R5 | -0.00012 | 0.00016 | 0.03190 | - | +0.00159 | pass |
| P6a | replicate in law | M | ridge | R10 | -0.00016 | 0.00016 | 0.03184 | - | +0.00159 | pass |
| P6a | replicate in law | M | ridge | R20 | -0.00018 | 0.00015 | 0.03182 | - | +0.00159 | pass |
| P6a | replicate in law | M | ridge | T5 | -0.00009 | 0.00014 | 0.03184 | - | +0.00159 | pass |
| P6a | replicate in law | M | ridge | T10 | -0.00012 | 0.00013 | 0.03178 | - | +0.00159 | pass |
| P6a | replicate in law | M | ridge | T20 | -0.00018 | 0.00012 | 0.03178 | - | +0.00159 | pass |
| P6a | replicate in law | M | ridge | Tb10 | -0.00004 | 0.00013 | 0.03178 | - | +0.00159 | pass |
| P6a | replicate in law | M | ridge | Tb20 | -0.00005 | 0.00012 | 0.03177 | - | +0.00159 | pass |
| P6a | replicate in law | M | ridge | N10 | -0.00011 | 0.00016 | 0.03182 | - | +0.00159 | pass |
| P6a | replicate in law | M | ridge | N20 | -0.00007 | 0.00013 | 0.03175 | - | +0.00159 | pass |
| P6b | replicate in law | S | ridge | IS | -0.00176 | 0.00011 | 0.03180 | - | -0.00046 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00010 | 0.00001 | 0.03178 | - | +0.00318 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00016 | 0.00001 | 0.03178 | - | +0.00318 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00026 | 0.00007 | 0.03178 | - | +0.00318 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00024 | 0.00004 | 0.03178 | - | +0.00318 | pass |

**Study B, D1_rho00, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P5 | at risk | V | tknn5 | Tb20 | -0.00074 | 0.00047 | 0.05254 | +0.00000 | +0.00189 | pass |
| P5 | at risk | V | tknn5 | N20 | -0.00002 | 0.00049 | 0.05389 | +0.00000 | +0.00197 | pass |
| P8 | at risk | V | tknn5 | F20 | +0.05227 | 0.00053 | 0.05340 | +0.05333 | +0.01280 | pass |
| P8 | at risk | V | tknn5 | P20 | +0.05182 | 0.00066 | 0.06559 | +0.05333 | +0.01329 | pass |
| P8 | at risk | V | tknn5 | R20 | +0.05242 | 0.00052 | 0.05201 | +0.05333 | +0.01275 | pass |
| P8 | at risk | V | tknn5 | T20 | +0.05080 | 0.00047 | 0.04703 | +0.05141 | +0.01216 | pass |
| P8 | at risk | V | tknn5 | Tb20 | +0.05047 | 0.00047 | 0.04670 | +0.05141 | +0.01215 | pass |
| P8 | at risk | V | tknn5 | N20 | +0.05094 | 0.00048 | 0.04795 | +0.05163 | +0.01224 | pass |

**Study F, D1_rho80, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P7 | forecast not derived | M | forest | F5 | -0.00110 | 0.00169 | 0.05603 | - | +0.00280 | undetermined |
| P7 | forecast not derived | M | forest | F10 | -0.00083 | 0.00159 | 0.05492 | - | +0.00275 | undetermined |
| P7 | forecast not derived | M | forest | P10 | -0.00225 | 0.00177 | 0.06771 | - | +0.00339 | undetermined |
| P7 | forecast not derived | M | forest | R10 | -0.00358 | 0.00130 | 0.04995 | - | +0.00250 | undetermined |
| P7 | forecast not derived | M | forest | T10 | -0.00199 | 0.00118 | 0.04917 | - | +0.00246 | undetermined |
| P7 | forecast not derived | M | forest | N10 | -0.00130 | 0.00132 | 0.05030 | - | +0.00252 | undetermined |

**Study F, D1_rho95, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P7 | forecast not derived | M | forest | F5 | -0.00154 | 0.00164 | 0.05371 | - | +0.00269 | undetermined |
| P7 | forecast not derived | M | forest | F10 | -0.00222 | 0.00151 | 0.04973 | - | +0.00249 | undetermined |
| P7 | forecast not derived | M | forest | P10 | -0.00054 | 0.00177 | 0.06501 | - | +0.00325 | undetermined |
| P7 | forecast not derived | M | forest | R10 | -0.00039 | 0.00124 | 0.04672 | - | +0.00234 | undetermined |
| P7 | forecast not derived | M | forest | T10 | -0.00133 | 0.00121 | 0.04575 | - | +0.00229 | undetermined |
| P7 | forecast not derived | M | forest | N10 | +0.00013 | 0.00124 | 0.04693 | - | +0.00235 | undetermined |

**Study F, D2, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P7 | forecast not derived | M | forest | F5 | -0.00163 | 0.00163 | 0.05817 | - | +0.00291 | undetermined |
| P7 | forecast not derived | M | forest | F10 | -0.00206 | 0.00151 | 0.05198 | - | +0.00260 | undetermined |
| P7 | forecast not derived | M | forest | P10 | -0.00015 | 0.00179 | 0.06781 | - | +0.00339 | undetermined |
| P7 | replicate in law | M | forest | R10 | -0.00044 | 0.00133 | 0.04994 | - | +0.00250 | undetermined |
| P7 | replicate in law | M | forest | T10 | -0.00072 | 0.00123 | 0.04751 | - | +0.00238 | undetermined |
| P7 | replicate in law | M | forest | N10 | +0.00003 | 0.00135 | 0.05016 | - | +0.00251 | undetermined |

**Study B, D2 against D1_rho80, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P4 | at risk | direction | tknn5 | F20 | -0.00090 | 0.00116 | - | -0.02591 | +0.00723 | pass |
| P4 | at risk | direction | tknn5 | P20 | -0.00160 | 0.00133 | - | -0.03639 | +0.00898 | pass |
| P4 | replicate in law | direction | tknn5 | R20 | +0.00152 | 0.00109 | - | -0.02402 | +0.00675 | pass |
| P4 | replicate in law | direction | tknn5 | T20 | -0.00012 | 0.00106 | - | -0.03604 | +0.00782 | pass |

**Study B, D2 against D1_rho80, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P4 | at risk | direction | tknn5 | F20 | +0.00046 | 0.00089 | - | -0.01157 | +0.00473 | pass |
| P4 | at risk | direction | tknn5 | P20 | +0.00092 | 0.00102 | - | -0.02016 | +0.00608 | pass |
| P4 | replicate in law | direction | tknn5 | R20 | -0.00074 | 0.00089 | - | -0.01066 | +0.00461 | pass |
| P4 | replicate in law | direction | tknn5 | T20 | +0.00048 | 0.00075 | - | -0.01930 | +0.00493 | pass |

**Study A, D3_rho80, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P10a | arithmetical sign | S | ridge | T20, per_fold_pooled_bandwidth | -0.00633 | 0.00020 | - | - | -0.00079 | pass |
| P10a | arithmetical sign | S | ridge | R20, per_fold_pooled_bandwidth | -0.00679 | 0.00020 | - | - | -0.00081 | pass |
| P10a | arithmetical sign | S | ridge | N20, per_fold_pooled_bandwidth | -0.00825 | 0.00022 | - | - | -0.00086 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | +0.00056 | 0.00063 | 0.16910 | - | +0.01691 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00056 | 0.00065 | 0.16350 | - | +0.01635 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | +0.00098 | 0.00160 | 0.16910 | - | +0.01691 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00047 | 0.00096 | 0.16350 | - | +0.01635 | pass |

**Study A, D3_rho80, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P10a | arithmetical sign | S | ridge | T20, per_fold_pooled_bandwidth | -0.00237 | 0.00009 | - | - | -0.00035 | pass |
| P10a | arithmetical sign | S | ridge | R20, per_fold_pooled_bandwidth | -0.00245 | 0.00009 | - | - | -0.00035 | pass |
| P10a | arithmetical sign | S | ridge | N20, per_fold_pooled_bandwidth | -0.00279 | 0.00009 | - | - | -0.00037 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | +0.00010 | 0.00017 | 0.10078 | - | +0.01008 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00005 | 0.00019 | 0.09934 | - | +0.00993 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | +0.00005 | 0.00078 | 0.10078 | - | +0.01008 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00034 | 0.00045 | 0.09934 | - | +0.00993 | pass |

**Study A, D3_rho95, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P10a | arithmetical sign | S | ridge | T20, per_fold_pooled_bandwidth | -0.01670 | 0.00033 | - | - | -0.00131 | pass |
| P10a | arithmetical sign | S | ridge | R20, per_fold_pooled_bandwidth | -0.01721 | 0.00034 | - | - | -0.00137 | pass |
| P10a | arithmetical sign | S | ridge | N20, per_fold_pooled_bandwidth | -0.01940 | 0.00035 | - | - | -0.00138 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00048 | 0.00090 | 0.31748 | - | +0.03175 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00020 | 0.00089 | 0.30281 | - | +0.03028 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00201 | 0.00265 | 0.31748 | - | +0.03175 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00026 | 0.00141 | 0.30281 | - | +0.03028 | pass |

**Study A, D3_rho95, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P10a | arithmetical sign | S | ridge | T20, per_fold_pooled_bandwidth | -0.00828 | 0.00016 | - | - | -0.00066 | pass |
| P10a | arithmetical sign | S | ridge | R20, per_fold_pooled_bandwidth | -0.00844 | 0.00017 | - | - | -0.00067 | pass |
| P10a | arithmetical sign | S | ridge | N20, per_fold_pooled_bandwidth | -0.00938 | 0.00017 | - | - | -0.00068 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | +0.00028 | 0.00031 | 0.20391 | - | +0.02039 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | +0.00016 | 0.00029 | 0.19733 | - | +0.01973 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | +0.00094 | 0.00172 | 0.20391 | - | +0.02039 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | +0.00089 | 0.00082 | 0.19733 | - | +0.01973 | pass |

**Study A, D0, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00008 | 0.00015 | 0.07429 | - | +0.00743 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00021 | 0.00018 | 0.07383 | - | +0.00738 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00025 | 0.00039 | 0.07429 | - | +0.00743 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00035 | 0.00025 | 0.07383 | - | +0.00738 | pass |

**Study A, D0, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00004 | 0.00004 | 0.04296 | - | +0.00430 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00000 | 0.00004 | 0.04290 | - | +0.00429 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00017 | 0.00013 | 0.04296 | - | +0.00430 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00009 | 0.00008 | 0.04290 | - | +0.00429 | pass |

**Study A, D4, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00013 | 0.00030 | 0.08266 | - | +0.00827 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | -0.00038 | 0.00035 | 0.08217 | - | +0.00822 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00055 | 0.00077 | 0.08266 | - | +0.00827 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | -0.00036 | 0.00049 | 0.08217 | - | +0.00822 | pass |

**Study A, D4, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00013 | 0.00008 | 0.04606 | - | +0.00461 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | +0.00006 | 0.00008 | 0.04592 | - | +0.00459 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00014 | 0.00033 | 0.04606 | - | +0.00461 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | +0.00001 | 0.00019 | 0.04592 | - | +0.00459 | pass |

**Study A, D5, 200 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | -0.00044 | 0.00043 | 0.07890 | - | +0.00789 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | +0.00019 | 0.00044 | 0.07171 | - | +0.00717 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | -0.00123 | 0.00115 | 0.07890 | - | +0.00789 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | +0.00031 | 0.00065 | 0.07171 | - | +0.00717 | pass |

**Study A, D5, 500 rows**

| Prediction | Kind | Rule | Learner | Arm | Statistic | MCSE | SD | Predicted | Bound | Outcome |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - Tb10 | +0.00003 | 0.00011 | 0.04877 | - | +0.00488 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - Tb20 | +0.00004 | 0.00012 | 0.04652 | - | +0.00465 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T10 - N10 | +0.00024 | 0.00050 | 0.04877 | - | +0.00488 | pass |
| H, ridge | forecast not derived | M at 0.10 SD | ridge | T20 - N20 | +0.00028 | 0.00029 | 0.04652 | - | +0.00465 | pass |

## Every cell

Bias of the estimate and of its twin; the leak, their mean paired difference, with its Monte Carlo standard error; the standard deviation of the estimate; the failed fits of the estimate and of its twin. An interval's column holds its mean standard error and how many intervals cover out of the attempted fits. A star says that 0.95 lies outside the exact binomial 95% interval of that coverage, and a number with an f counts failed intervals. If every interval covered in exactly 95%, about one in 24 would have a star: no interval is called calibrated or miscalibrated, and none is ranked, on these columns. In the column of `fixed_b` the first count takes its critical value from Table I, and the second from the recalled cubic. `nw94_pooled` is not the procedure that Newey and West recommend, which includes prewhitening. `summary.csv` also holds the Monte Carlo standard error of every mean, the coverage over the successful fits, which differs from the one over the attempted fits in 0 cells, and the columns that are description only.

### Study A, D0, 200 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | -0.0024 | -0.0022 | -0.00017 | 0.00151 | 0.0869 | 0 and 0 | 0.0771, 910* | 0.0761, 892* | 0.0760, 894* | 0.0767, 911* | 0.0729, 916* and 919 | 0.0752, 893* | 0.0745, 887* |
| ridge | F10 | -0.0019 | -0.0031 | +0.00115 | 0.00163 | 0.0822 | 0 and 0 | 0.0741, 907* | 0.0737, 900* | 0.0737, 900* | 0.0748, 926* | 0.0711, 921* and 924 | 0.0730, 900* | 0.0722, 897* |
| ridge | F20 | -0.0026 | -0.0034 | +0.00081 | 0.00127 | 0.0804 | 0 and 0 | 0.0741, 913* | 0.0734, 904* | 0.0734, 906* | 0.0742, 928* | 0.0702, 920* and 924 | 0.0727, 908* | 0.0712, 899* |
| ridge | P5 | -0.0022 | -0.0037 | +0.00150 | 0.00111 | 0.1003 | 0 and 0 | 0.0989, 932* | 0.0964, 925* | 0.0963, 924* | 0.0966, 950 | 0.0909, 947 and 949 | 0.0937, 910* | 0.0952, 916* |
| ridge | P10 | -0.0025 | -0.0037 | +0.00115 | 0.00103 | 0.0999 | 0 and 0 | 0.0989, 933* | 0.0965, 922* | 0.0964, 920* | 0.0966, 949 | 0.0909, 949 and 951 | 0.0938, 909* | 0.0944, 920* |
| ridge | P20 | -0.0025 | -0.0039 | +0.00137 | 0.00099 | 0.0997 | 0 and 0 | 0.0989, 935* | 0.0964, 921* | 0.0963, 920* | 0.0965, 949 | 0.0908, 952 and 954 | 0.0938, 910* | 0.0932, 920* |
| ridge | R5 | -0.0022 | -0.0025 | +0.00029 | 0.00086 | 0.0757 | 0 and 0 | 0.0699, 920* | 0.0690, 914* | 0.0690, 915* | 0.0691, 929* | 0.0660, 927* and 931 | 0.0684, 909* | 0.0679, 910* |
| ridge | R10 | -0.0017 | -0.0023 | +0.00058 | 0.00086 | 0.0750 | 0 and 0 | 0.0699, 925* | 0.0691, 917* | 0.0691, 912* | 0.0693, 931* | 0.0662, 928* and 928 | 0.0684, 913* | 0.0679, 911* |
| ridge | R20 | -0.0020 | -0.0023 | +0.00026 | 0.00080 | 0.0745 | 0 and 0 | 0.0700, 922* | 0.0691, 915* | 0.0691, 914* | 0.0693, 931* | 0.0662, 929* and 931 | 0.0684, 911* | 0.0672, 908* |
| ridge | T5 | -0.0028 | -0.0028 | +0.00009 | 0.00075 | 0.0748 | 0 and 0 | 0.0700, 926* | 0.0690, 916* | 0.0690, 913* | 0.0690, 931* | 0.0659, 930* and 930 | 0.0684, 909* | 0.0678, 907* |
| ridge | T10 | -0.0026 | -0.0027 | +0.00003 | 0.00066 | 0.0743 | 0 and 0 | 0.0700, 927* | 0.0690, 919* | 0.0690, 916* | 0.0691, 930* | 0.0660, 925* and 930 | 0.0684, 910* | 0.0679, 910* |
| ridge | T20 | -0.0028 | -0.0026 | -0.00018 | 0.00061 | 0.0738 | 0 and 0 | 0.0700, 926* | 0.0690, 913* | 0.0691, 911* | 0.0692, 934* | 0.0661, 931* and 931 | 0.0685, 909* | 0.0672, 906* |
| ridge | Tb10 | -0.0026 | -0.0028 | +0.00030 | 0.00071 | 0.0745 | 0 and 0 | 0.0700, 925* | 0.0690, 913* | 0.0690, 911* | 0.0691, 930* | 0.0659, 926* and 928 | 0.0684, 910* | 0.0679, 912* |
| ridge | Tb20 | -0.0026 | -0.0027 | +0.00010 | 0.00067 | 0.0742 | 0 and 0 | 0.0700, 930* | 0.0690, 915* | 0.0690, 913* | 0.0691, 932* | 0.0660, 927* and 930 | 0.0684, 911* | 0.0672, 914* |
| ridge | N10 | -0.0024 | -0.0031 | +0.00068 | 0.00085 | 0.0754 | 0 and 0 | 0.0699, 920* | 0.0689, 913* | 0.0690, 913* | 0.0690, 927* | 0.0659, 926* and 926 | 0.0683, 911* | 0.0679, 909* |
| ridge | N20 | -0.0025 | -0.0030 | +0.00052 | 0.00071 | 0.0746 | 0 and 0 | 0.0700, 924* | 0.0690, 916* | 0.0690, 914* | 0.0691, 924* | 0.0660, 926* and 926 | 0.0683, 909* | 0.0671, 905* |
| ridge | IS | -0.0026 | -0.0027 | +0.00008 | 0.00054 | 0.0731 | 0 and 0 | 0.0700, 929* | 0.0691, 919* | 0.0691, 917* | 0.0693, 936 | 0.0661, 934* and 935 | 0.0685, 912* | 0.0685, 912* |
| tknn5 | F5 | -0.0005 | -0.0042 | +0.00367 | 0.00378 | 0.1174 | 0 and 0 | 0.0770, 796* | 0.0784, 809* | 0.0785, 808* | 0.0827, 863* | 0.0796, 864* and 868 | 0.0780, 805* | 0.0763, 794* |
| tknn5 | F10 | -0.0042 | -0.0028 | -0.00136 | 0.00300 | 0.0972 | 0 and 0 | 0.0737, 846* | 0.0767, 863* | 0.0770, 863* | 0.0834, 916* | 0.0797, 912* and 917 | 0.0765, 859* | 0.0734, 846* |
| tknn5 | F20 | -0.0056 | -0.0023 | -0.00330 | 0.00249 | 0.0922 | 0 and 0 | 0.0738, 880* | 0.0768, 886* | 0.0771, 883* | 0.0836, 932* | 0.0788, 923* and 929 | 0.0766, 886* | 0.0722, 870* |
| tknn5 | P5 | +0.0013 | -0.0032 | +0.00445 | 0.00390 | 0.1303 | 0 and 0 | 0.0983, 854* | 0.0993, 853* | 0.0996, 856* | 0.1054, 903* | 0.0991, 901* and 906 | 0.0982, 844* | 0.0964, 843* |
| tknn5 | P10 | -0.0034 | -0.0036 | +0.00023 | 0.00315 | 0.1182 | 0 and 0 | 0.0988, 894* | 0.1000, 897* | 0.1003, 894* | 0.1074, 928* | 0.1000, 923* and 925 | 0.0986, 884* | 0.0961, 886* |
| tknn5 | P20 | -0.0051 | -0.0041 | -0.00099 | 0.00285 | 0.1162 | 0 and 0 | 0.0988, 893* | 0.1003, 896* | 0.1005, 898* | 0.1076, 941 | 0.1000, 930* and 932 | 0.0991, 887* | 0.0941, 875* |
| tknn5 | R5 | -0.0016 | -0.0030 | +0.00141 | 0.00356 | 0.1099 | 0 and 0 | 0.0697, 796* | 0.0720, 810* | 0.0723, 810* | 0.0775, 873* | 0.0750, 871* and 872 | 0.0719, 807* | 0.0698, 797* |
| tknn5 | R10 | -0.0008 | -0.0006 | -0.00019 | 0.00275 | 0.0977 | 0 and 0 | 0.0699, 830* | 0.0727, 845* | 0.0730, 846* | 0.0794, 894* | 0.0764, 890* and 896 | 0.0726, 845* | 0.0696, 830* |
| tknn5 | R20 | -0.0036 | -0.0029 | -0.00069 | 0.00231 | 0.0882 | 0 and 0 | 0.0700, 875* | 0.0730, 891* | 0.0733, 891* | 0.0797, 931* | 0.0759, 930* and 931 | 0.0729, 893* | 0.0687, 867* |
| tknn5 | T5 | -0.0021 | -0.0024 | +0.00038 | 0.00317 | 0.1036 | 0 and 0 | 0.0699, 807* | 0.0726, 828* | 0.0729, 829* | 0.0791, 886* | 0.0764, 886* and 892 | 0.0726, 833* | 0.0701, 814* |
| tknn5 | T10 | -0.0043 | -0.0014 | -0.00292 | 0.00245 | 0.0937 | 0 and 0 | 0.0699, 848* | 0.0734, 854* | 0.0737, 855* | 0.0818, 906* | 0.0776, 901* and 904 | 0.0736, 856* | 0.0693, 836* |
| tknn5 | T20 | -0.0053 | -0.0035 | -0.00178 | 0.00224 | 0.0913 | 0 and 0 | 0.0699, 862* | 0.0744, 881* | 0.0747, 881* | 0.0833, 934* | 0.0788, 925* and 930 | 0.0747, 882* | 0.0681, 853* |
| tknn5 | Tb10 | -0.0043 | -0.0019 | -0.00239 | 0.00246 | 0.0941 | 0 and 0 | 0.0699, 856* | 0.0713, 855* | 0.0716, 857* | 0.0748, 893* | 0.0727, 900* and 906 | 0.0711, 855* | 0.0693, 845* |
| tknn5 | Tb20 | -0.0060 | -0.0005 | -0.00546 | 0.00209 | 0.0862 | 0 and 0 | 0.0698, 880* | 0.0704, 882* | 0.0706, 881* | 0.0738, 919* | 0.0711, 916* and 920 | 0.0697, 875* | 0.0680, 869* |
| tknn5 | N10 | -0.0014 | -0.0044 | +0.00298 | 0.00268 | 0.0949 | 0 and 0 | 0.0701, 846* | 0.0717, 855* | 0.0719, 857* | 0.0739, 888* | 0.0708, 884* and 887 | 0.0714, 852* | 0.0696, 845* |
| tknn5 | N20 | -0.0019 | -0.0012 | -0.00063 | 0.00235 | 0.0921 | 0 and 0 | 0.0699, 855* | 0.0707, 850* | 0.0709, 852* | 0.0715, 884* | 0.0707, 896* and 899 | 0.0700, 846* | 0.0681, 842* |
| tknn5 | IS | -0.0008 | -0.0010 | +0.00011 | 0.00210 | 0.0870 | 0 and 0 | 0.0702, 871* | 0.0794, 909* | 0.0806, 913* | 0.0831, 940 | 0.0786, 931* and 934 | 0.0787, 901* | 0.0787, 901* |
| tknn20 | F5 | -0.0017 | -0.0013 | -0.00042 | 0.00195 | 0.0918 | 0 and 0 | 0.0771, 887* | 0.0765, 876* | 0.0765, 875* | 0.0776, 903* | 0.0739, 903* and 908 | 0.0756, 875* | 0.0749, 870* |
| tknn20 | F10 | -0.0019 | -0.0026 | +0.00071 | 0.00185 | 0.0842 | 0 and 0 | 0.0740, 901* | 0.0739, 897* | 0.0740, 901* | 0.0754, 918* | 0.0719, 919* and 922 | 0.0732, 896* | 0.0723, 886* |
| tknn20 | F20 | -0.0020 | -0.0031 | +0.00102 | 0.00148 | 0.0821 | 0 and 0 | 0.0740, 914* | 0.0736, 907* | 0.0736, 906* | 0.0745, 931* | 0.0708, 927* and 928 | 0.0729, 902* | 0.0713, 899* |
| tknn20 | P5 | -0.0006 | -0.0035 | +0.00291 | 0.00195 | 0.1073 | 0 and 0 | 0.0990, 919* | 0.0969, 915* | 0.0969, 910* | 0.0977, 944 | 0.0918, 932* and 937 | 0.0945, 901* | 0.0957, 909* |
| tknn20 | P10 | -0.0023 | -0.0030 | +0.00066 | 0.00171 | 0.1035 | 0 and 0 | 0.0988, 925* | 0.0968, 917* | 0.0968, 912* | 0.0977, 943 | 0.0917, 940 and 943 | 0.0944, 904* | 0.0945, 916* |
| tknn20 | P20 | -0.0020 | -0.0032 | +0.00116 | 0.00156 | 0.1018 | 0 and 0 | 0.0989, 929* | 0.0968, 915* | 0.0967, 915* | 0.0971, 945 | 0.0914, 945 and 947 | 0.0944, 909* | 0.0933, 918* |
| tknn20 | R5 | -0.0014 | -0.0027 | +0.00126 | 0.00156 | 0.0837 | 0 and 0 | 0.0701, 891* | 0.0695, 880* | 0.0696, 874* | 0.0701, 903* | 0.0671, 898* and 902 | 0.0688, 874* | 0.0683, 873* |
| tknn20 | R10 | -0.0006 | -0.0020 | +0.00133 | 0.00152 | 0.0814 | 0 and 0 | 0.0701, 902* | 0.0696, 890* | 0.0696, 891* | 0.0704, 926* | 0.0674, 918* and 919 | 0.0690, 890* | 0.0683, 893* |
| tknn20 | R20 | -0.0020 | -0.0020 | -0.00005 | 0.00129 | 0.0780 | 0 and 0 | 0.0700, 910* | 0.0695, 907* | 0.0696, 908* | 0.0701, 926* | 0.0671, 924* and 926 | 0.0689, 906* | 0.0674, 899* |
| tknn20 | T5 | -0.0017 | -0.0034 | +0.00167 | 0.00149 | 0.0832 | 0 and 0 | 0.0701, 893* | 0.0694, 888* | 0.0694, 887* | 0.0699, 902* | 0.0672, 908* and 911 | 0.0688, 881* | 0.0682, 881* |
| tknn20 | T10 | -0.0024 | -0.0010 | -0.00137 | 0.00138 | 0.0815 | 0 and 0 | 0.0700, 898* | 0.0694, 892* | 0.0694, 890* | 0.0705, 918* | 0.0678, 915* and 918 | 0.0688, 893* | 0.0681, 885* |
| tknn20 | T20 | -0.0053 | -0.0023 | -0.00295 | 0.00120 | 0.0782 | 0 and 0 | 0.0699, 919* | 0.0694, 902* | 0.0694, 903* | 0.0713, 932* | 0.0682, 932* and 936 | 0.0687, 903* | 0.0672, 892* |
| tknn20 | Tb10 | -0.0022 | -0.0019 | -0.00022 | 0.00137 | 0.0813 | 0 and 0 | 0.0700, 909* | 0.0692, 899* | 0.0692, 901* | 0.0691, 913* | 0.0666, 912* and 914 | 0.0687, 899* | 0.0680, 901* |
| tknn20 | Tb20 | -0.0027 | -0.0015 | -0.00119 | 0.00132 | 0.0796 | 0 and 0 | 0.0700, 915* | 0.0691, 898* | 0.0691, 895* | 0.0689, 918* | 0.0665, 919* and 925 | 0.0685, 896* | 0.0672, 899* |
| tknn20 | N10 | -0.0014 | -0.0035 | +0.00218 | 0.00154 | 0.0819 | 0 and 0 | 0.0700, 901* | 0.0693, 893* | 0.0694, 893* | 0.0699, 908* | 0.0663, 903* and 909 | 0.0688, 888* | 0.0682, 884* |
| tknn20 | N20 | -0.0014 | -0.0027 | +0.00126 | 0.00141 | 0.0820 | 0 and 0 | 0.0701, 897* | 0.0691, 897* | 0.0692, 897* | 0.0687, 906* | 0.0664, 910* and 915 | 0.0686, 895* | 0.0673, 887* |
| tknn20 | IS | -0.0035 | -0.0031 | -0.00040 | 0.00105 | 0.0746 | 0 and 0 | 0.0701, 921* | 0.0698, 912* | 0.0699, 913* | 0.0713, 943 | 0.0680, 943 and 945 | 0.0692, 912* | 0.0692, 912* |

### Study A, D0, 500 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0023 | +0.0011 | +0.00120 | 0.00052 | 0.0485 | 0 and 0 | 0.0488, 951 | 0.0483, 947 | 0.0483, 947 | 0.0482, 952 | 0.0468, 953 and 954 | 0.0481, 945 | 0.0481, 949 |
| ridge | F10 | +0.0019 | +0.0016 | +0.00034 | 0.00051 | 0.0458 | 0 and 0 | 0.0469, 946 | 0.0466, 945 | 0.0466, 945 | 0.0467, 950 | 0.0453, 949 and 949 | 0.0465, 942 | 0.0461, 943 |
| ridge | F20 | +0.0016 | +0.0012 | +0.00031 | 0.00048 | 0.0453 | 0 and 0 | 0.0464, 949 | 0.0462, 944 | 0.0461, 945 | 0.0462, 954 | 0.0449, 955 and 956 | 0.0460, 941 | 0.0454, 944 |
| ridge | P5 | +0.0028 | +0.0024 | +0.00033 | 0.00041 | 0.0643 | 0 and 0 | 0.0626, 939 | 0.0617, 940 | 0.0617, 941 | 0.0614, 945 | 0.0592, 944 and 946 | 0.0613, 936 | 0.0611, 941 |
| ridge | P10 | +0.0027 | +0.0025 | +0.00022 | 0.00039 | 0.0642 | 0 and 0 | 0.0626, 940 | 0.0617, 942 | 0.0617, 941 | 0.0614, 944 | 0.0592, 945 and 948 | 0.0613, 937 | 0.0610, 938 |
| ridge | P20 | +0.0027 | +0.0024 | +0.00028 | 0.00038 | 0.0642 | 0 and 0 | 0.0626, 940 | 0.0617, 942 | 0.0617, 941 | 0.0614, 944 | 0.0592, 945 and 947 | 0.0613, 939 | 0.0603, 936 |
| ridge | R5 | +0.0018 | +0.0018 | +0.00003 | 0.00029 | 0.0430 | 0 and 0 | 0.0445, 959 | 0.0442, 955 | 0.0442, 955 | 0.0442, 956 | 0.0429, 957 and 958 | 0.0441, 954 | 0.0438, 955 |
| ridge | R10 | +0.0018 | +0.0017 | +0.00009 | 0.00029 | 0.0431 | 0 and 0 | 0.0445, 959 | 0.0442, 959 | 0.0442, 957 | 0.0442, 959 | 0.0429, 957 and 958 | 0.0441, 958 | 0.0437, 954 |
| ridge | R20 | +0.0018 | +0.0017 | +0.00004 | 0.00028 | 0.0430 | 0 and 0 | 0.0445, 961 | 0.0442, 962 | 0.0442, 960 | 0.0442, 958 | 0.0429, 958 and 960 | 0.0441, 957 | 0.0436, 955 |
| ridge | T5 | +0.0018 | +0.0017 | +0.00009 | 0.00026 | 0.0431 | 0 and 0 | 0.0445, 958 | 0.0442, 956 | 0.0442, 957 | 0.0442, 959 | 0.0429, 956 and 957 | 0.0441, 953 | 0.0438, 953 |
| ridge | T10 | +0.0018 | +0.0017 | +0.00004 | 0.00023 | 0.0430 | 0 and 0 | 0.0445, 960 | 0.0442, 956 | 0.0442, 955 | 0.0442, 958 | 0.0429, 956 and 958 | 0.0441, 954 | 0.0437, 956 |
| ridge | T20 | +0.0017 | +0.0017 | +0.00002 | 0.00022 | 0.0429 | 0 and 0 | 0.0445, 960 | 0.0442, 958 | 0.0442, 957 | 0.0442, 958 | 0.0429, 958 and 961 | 0.0441, 958 | 0.0436, 955 |
| ridge | Tb10 | +0.0018 | +0.0017 | +0.00009 | 0.00024 | 0.0429 | 0 and 0 | 0.0445, 960 | 0.0442, 955 | 0.0442, 954 | 0.0442, 958 | 0.0429, 958 and 958 | 0.0441, 954 | 0.0437, 954 |
| ridge | Tb20 | +0.0017 | +0.0017 | +0.00002 | 0.00023 | 0.0429 | 0 and 0 | 0.0445, 960 | 0.0442, 956 | 0.0442, 955 | 0.0442, 958 | 0.0429, 960 and 960 | 0.0441, 956 | 0.0436, 956 |
| ridge | N10 | +0.0019 | +0.0017 | +0.00026 | 0.00029 | 0.0433 | 0 and 0 | 0.0445, 958 | 0.0442, 956 | 0.0442, 955 | 0.0442, 958 | 0.0429, 953 and 957 | 0.0441, 956 | 0.0437, 956 |
| ridge | N20 | +0.0018 | +0.0017 | +0.00015 | 0.00025 | 0.0430 | 0 and 0 | 0.0445, 959 | 0.0442, 954 | 0.0442, 954 | 0.0442, 959 | 0.0429, 955 and 956 | 0.0441, 953 | 0.0436, 954 |
| ridge | IS | +0.0016 | +0.0017 | -0.00004 | 0.00021 | 0.0428 | 0 and 0 | 0.0445, 960 | 0.0442, 958 | 0.0442, 958 | 0.0442, 958 | 0.0429, 960 and 963 | 0.0441, 957 | 0.0441, 957 |
| tknn5 | F5 | +0.0035 | -0.0011 | +0.00457 | 0.00337 | 0.0867 | 0 and 0 | 0.0485, 727* | 0.0509, 750* | 0.0510, 752* | 0.0547, 808* | 0.0553, 822* and 824 | 0.0510, 751* | 0.0495, 737* |
| tknn5 | F10 | -0.0001 | +0.0014 | -0.00153 | 0.00256 | 0.0717 | 0 and 0 | 0.0468, 810* | 0.0498, 839* | 0.0499, 838* | 0.0546, 877* | 0.0552, 890* and 892 | 0.0501, 840* | 0.0477, 825* |
| tknn5 | F20 | +0.0004 | +0.0019 | -0.00155 | 0.00196 | 0.0624 | 0 and 0 | 0.0465, 854* | 0.0497, 873* | 0.0499, 874* | 0.0551, 919* | 0.0543, 925* and 929 | 0.0500, 870* | 0.0467, 850* |
| tknn5 | P5 | +0.0040 | +0.0003 | +0.00373 | 0.00351 | 0.1008 | 0 and 0 | 0.0624, 783* | 0.0646, 792* | 0.0648, 792* | 0.0692, 841* | 0.0681, 855* and 858 | 0.0642, 791* | 0.0629, 781* |
| tknn5 | P10 | +0.0049 | +0.0021 | +0.00285 | 0.00276 | 0.0884 | 0 and 0 | 0.0624, 840* | 0.0653, 855* | 0.0654, 859* | 0.0710, 901* | 0.0692, 897* and 899 | 0.0649, 857* | 0.0623, 839* |
| tknn5 | P20 | +0.0047 | +0.0026 | +0.00209 | 0.00226 | 0.0795 | 0 and 0 | 0.0623, 876* | 0.0655, 889* | 0.0657, 890* | 0.0713, 930* | 0.0685, 924* and 926 | 0.0651, 887* | 0.0615, 866* |
| tknn5 | R5 | +0.0023 | +0.0012 | +0.00112 | 0.00309 | 0.0829 | 0 and 0 | 0.0445, 719* | 0.0471, 738* | 0.0472, 738* | 0.0515, 799* | 0.0527, 821* and 827 | 0.0474, 742* | 0.0460, 726* |
| tknn5 | R10 | +0.0021 | -0.0012 | +0.00331 | 0.00245 | 0.0702 | 0 and 0 | 0.0444, 781* | 0.0474, 813* | 0.0475, 815* | 0.0523, 868* | 0.0534, 883* and 885 | 0.0478, 814* | 0.0454, 789* |
| tknn5 | R20 | +0.0026 | -0.0007 | +0.00337 | 0.00198 | 0.0610 | 0 and 0 | 0.0445, 851* | 0.0480, 871* | 0.0481, 873* | 0.0537, 923* | 0.0536, 929* and 931 | 0.0484, 877* | 0.0448, 845* |
| tknn5 | T5 | +0.0024 | -0.0002 | +0.00262 | 0.00283 | 0.0792 | 0 and 0 | 0.0445, 736* | 0.0475, 775* | 0.0476, 775* | 0.0524, 836* | 0.0536, 856* and 858 | 0.0479, 775* | 0.0462, 757* |
| tknn5 | T10 | +0.0020 | -0.0015 | +0.00351 | 0.00206 | 0.0654 | 0 and 0 | 0.0445, 824* | 0.0480, 853* | 0.0481, 857* | 0.0538, 909* | 0.0538, 920* and 922 | 0.0485, 855* | 0.0455, 835* |
| tknn5 | T20 | +0.0023 | -0.0009 | +0.00316 | 0.00165 | 0.0569 | 0 and 0 | 0.0444, 881* | 0.0484, 918* | 0.0486, 918* | 0.0542, 948 | 0.0526, 948 and 950 | 0.0490, 919* | 0.0446, 879* |
| tknn5 | Tb10 | +0.0014 | +0.0050 | -0.00363 | 0.00209 | 0.0632 | 0 and 0 | 0.0445, 834* | 0.0471, 855* | 0.0472, 857* | 0.0512, 894* | 0.0518, 905* and 906 | 0.0471, 855* | 0.0453, 840* |
| tknn5 | Tb20 | +0.0040 | +0.0014 | +0.00259 | 0.00169 | 0.0575 | 0 and 0 | 0.0445, 858* | 0.0468, 879* | 0.0469, 881* | 0.0500, 911* | 0.0501, 919* and 925 | 0.0468, 874* | 0.0447, 860* |
| tknn5 | N10 | +0.0022 | -0.0012 | +0.00340 | 0.00218 | 0.0661 | 0 and 0 | 0.0446, 807* | 0.0474, 837* | 0.0475, 839* | 0.0519, 888* | 0.0515, 900* and 906 | 0.0477, 843* | 0.0457, 825* |
| tknn5 | N20 | +0.0012 | +0.0001 | +0.00110 | 0.00168 | 0.0591 | 0 and 0 | 0.0445, 855* | 0.0469, 878* | 0.0471, 879* | 0.0485, 910* | 0.0479, 910* and 912 | 0.0469, 878* | 0.0447, 856* |
| tknn5 | IS | +0.0017 | +0.0012 | +0.00059 | 0.00131 | 0.0514 | 0 and 0 | 0.0444, 914* | 0.0513, 949 | 0.0518, 953 | 0.0531, 964* | 0.0511, 963 and 964 | 0.0509, 947 | 0.0509, 947 |
| tknn20 | F5 | +0.0023 | +0.0011 | +0.00111 | 0.00117 | 0.0550 | 0 and 0 | 0.0488, 922* | 0.0487, 916* | 0.0487, 917* | 0.0489, 922* | 0.0477, 927* and 928 | 0.0485, 912* | 0.0483, 913* |
| tknn20 | F10 | +0.0006 | +0.0016 | -0.00102 | 0.00098 | 0.0509 | 0 and 0 | 0.0469, 924* | 0.0469, 922* | 0.0469, 921* | 0.0474, 936 | 0.0463, 936 and 936 | 0.0468, 920* | 0.0462, 917* |
| tknn20 | F20 | +0.0017 | +0.0016 | +0.00004 | 0.00088 | 0.0485 | 0 and 0 | 0.0464, 940 | 0.0465, 937 | 0.0465, 937 | 0.0470, 950 | 0.0460, 954 and 955 | 0.0464, 936 | 0.0455, 932* |
| tknn20 | P5 | +0.0037 | +0.0039 | -0.00018 | 0.00130 | 0.0717 | 0 and 0 | 0.0626, 911* | 0.0621, 906* | 0.0621, 904* | 0.0622, 926* | 0.0602, 922* and 925 | 0.0617, 904* | 0.0613, 903* |
| tknn20 | P10 | +0.0035 | +0.0032 | +0.00028 | 0.00114 | 0.0680 | 0 and 0 | 0.0626, 926* | 0.0619, 926* | 0.0620, 927* | 0.0621, 943 | 0.0600, 940 and 941 | 0.0616, 925* | 0.0611, 920* |
| tknn20 | P20 | +0.0028 | +0.0029 | -0.00010 | 0.00099 | 0.0674 | 0 and 0 | 0.0626, 932* | 0.0620, 927* | 0.0620, 926* | 0.0619, 939 | 0.0598, 942 and 945 | 0.0616, 927* | 0.0604, 919* |
| tknn20 | R5 | +0.0016 | +0.0030 | -0.00139 | 0.00109 | 0.0501 | 0 and 0 | 0.0445, 923* | 0.0445, 911* | 0.0445, 911* | 0.0448, 928* | 0.0439, 927* and 930 | 0.0444, 911* | 0.0440, 908* |
| tknn20 | R10 | +0.0013 | +0.0033 | -0.00201 | 0.00094 | 0.0484 | 0 and 0 | 0.0445, 929* | 0.0445, 933* | 0.0445, 929* | 0.0449, 937 | 0.0441, 945 and 947 | 0.0444, 930* | 0.0439, 925* |
| tknn20 | R20 | +0.0019 | +0.0019 | +0.00006 | 0.00080 | 0.0467 | 0 and 0 | 0.0445, 945 | 0.0445, 942 | 0.0445, 941 | 0.0449, 947 | 0.0440, 951 and 951 | 0.0443, 938 | 0.0437, 936 |
| tknn20 | T5 | +0.0016 | +0.0027 | -0.00115 | 0.00101 | 0.0496 | 0 and 0 | 0.0445, 921* | 0.0445, 919* | 0.0445, 917* | 0.0450, 931* | 0.0442, 934* and 936 | 0.0444, 918* | 0.0441, 915* |
| tknn20 | T10 | +0.0023 | +0.0023 | +0.00001 | 0.00087 | 0.0483 | 0 and 0 | 0.0445, 933* | 0.0445, 931* | 0.0446, 931* | 0.0450, 943 | 0.0444, 951 and 951 | 0.0444, 927* | 0.0439, 928* |
| tknn20 | T20 | +0.0021 | +0.0015 | +0.00063 | 0.00082 | 0.0472 | 0 and 0 | 0.0445, 935* | 0.0445, 934* | 0.0445, 933* | 0.0456, 948 | 0.0449, 951 and 953 | 0.0443, 932* | 0.0436, 931* |
| tknn20 | Tb10 | +0.0022 | +0.0025 | -0.00024 | 0.00087 | 0.0473 | 0 and 0 | 0.0445, 936 | 0.0445, 935* | 0.0445, 935* | 0.0447, 953 | 0.0438, 953 and 953 | 0.0444, 935* | 0.0439, 927* |
| tknn20 | Tb20 | +0.0021 | +0.0017 | +0.00035 | 0.00079 | 0.0468 | 0 and 0 | 0.0446, 933* | 0.0444, 933* | 0.0444, 935* | 0.0443, 936 | 0.0437, 939 and 939 | 0.0443, 933* | 0.0437, 926* |
| tknn20 | N10 | +0.0019 | +0.0018 | +0.00010 | 0.00088 | 0.0488 | 0 and 0 | 0.0445, 921* | 0.0445, 918* | 0.0445, 918* | 0.0447, 932* | 0.0436, 931* and 932 | 0.0443, 916* | 0.0438, 913* |
| tknn20 | N20 | +0.0016 | +0.0025 | -0.00086 | 0.00084 | 0.0481 | 0 and 0 | 0.0445, 927* | 0.0444, 934* | 0.0444, 935* | 0.0445, 939 | 0.0431, 945 and 946 | 0.0442, 933* | 0.0437, 924* |
| tknn20 | IS | +0.0017 | +0.0015 | +0.00021 | 0.00067 | 0.0440 | 0 and 0 | 0.0444, 954 | 0.0447, 952 | 0.0447, 952 | 0.0456, 958 | 0.0442, 961 and 962 | 0.0445, 948 | 0.0445, 948 |

### Study A, D0, 1000 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | -0.0002 | -0.0005 | +0.00032 | 0.00024 | 0.0357 | 0 and 0 | 0.0346, 947 | 0.0343, 938 | 0.0342, 938 | 0.0343, 944 | 0.0335, 940 and 942 | 0.0342, 940 | 0.0342, 940 |
| ridge | F10 | +0.0000 | -0.0005 | +0.00053 | 0.00025 | 0.0342 | 0 and 0 | 0.0332, 946 | 0.0330, 940 | 0.0329, 942 | 0.0330, 945 | 0.0322, 948 and 948 | 0.0329, 942 | 0.0328, 943 |
| ridge | F20 | +0.0000 | -0.0001 | +0.00019 | 0.00026 | 0.0336 | 0 and 0 | 0.0325, 950 | 0.0323, 949 | 0.0323, 948 | 0.0323, 950 | 0.0316, 948 and 949 | 0.0322, 948 | 0.0319, 945 |
| ridge | P5 | -0.0013 | -0.0013 | -0.00006 | 0.00020 | 0.0456 | 0 and 0 | 0.0446, 947 | 0.0441, 939 | 0.0441, 940 | 0.0441, 943 | 0.0427, 948 and 949 | 0.0440, 937 | 0.0437, 942 |
| ridge | P10 | -0.0013 | -0.0013 | -0.00003 | 0.00019 | 0.0456 | 0 and 0 | 0.0446, 948 | 0.0441, 941 | 0.0441, 941 | 0.0441, 945 | 0.0428, 948 and 948 | 0.0440, 937 | 0.0436, 936 |
| ridge | P20 | -0.0013 | -0.0013 | +0.00001 | 0.00019 | 0.0455 | 0 and 0 | 0.0446, 948 | 0.0441, 940 | 0.0441, 941 | 0.0441, 945 | 0.0428, 946 and 949 | 0.0440, 937 | 0.0436, 934* |
| ridge | R5 | -0.0001 | -0.0001 | -0.00004 | 0.00015 | 0.0326 | 0 and 0 | 0.0315, 947 | 0.0313, 944 | 0.0313, 942 | 0.0312, 949 | 0.0306, 947 and 947 | 0.0312, 943 | 0.0312, 945 |
| ridge | R10 | -0.0001 | -0.0001 | -0.00002 | 0.00015 | 0.0325 | 0 and 0 | 0.0315, 948 | 0.0313, 941 | 0.0313, 941 | 0.0312, 948 | 0.0306, 947 and 947 | 0.0312, 944 | 0.0311, 944 |
| ridge | R20 | -0.0001 | -0.0001 | -0.00001 | 0.00014 | 0.0324 | 0 and 0 | 0.0315, 950 | 0.0313, 941 | 0.0313, 940 | 0.0312, 949 | 0.0306, 948 and 949 | 0.0312, 942 | 0.0310, 942 |
| ridge | T5 | -0.0001 | -0.0001 | +0.00004 | 0.00013 | 0.0326 | 0 and 0 | 0.0315, 946 | 0.0313, 944 | 0.0313, 943 | 0.0312, 948 | 0.0306, 948 and 951 | 0.0312, 943 | 0.0312, 942 |
| ridge | T10 | -0.0000 | -0.0001 | +0.00011 | 0.00012 | 0.0325 | 0 and 0 | 0.0315, 945 | 0.0313, 941 | 0.0313, 940 | 0.0312, 949 | 0.0306, 949 and 949 | 0.0312, 936 | 0.0311, 939 |
| ridge | T20 | +0.0000 | -0.0001 | +0.00010 | 0.00012 | 0.0325 | 0 and 0 | 0.0315, 948 | 0.0313, 941 | 0.0313, 941 | 0.0312, 947 | 0.0306, 949 and 949 | 0.0312, 941 | 0.0310, 938 |
| ridge | Tb10 | -0.0000 | -0.0001 | +0.00008 | 0.00012 | 0.0326 | 0 and 0 | 0.0315, 946 | 0.0313, 942 | 0.0313, 941 | 0.0312, 947 | 0.0306, 948 and 948 | 0.0312, 939 | 0.0311, 939 |
| ridge | Tb20 | +0.0000 | -0.0001 | +0.00010 | 0.00012 | 0.0325 | 0 and 0 | 0.0315, 947 | 0.0313, 941 | 0.0313, 940 | 0.0312, 948 | 0.0306, 948 and 949 | 0.0312, 941 | 0.0310, 937 |
| ridge | N10 | -0.0001 | -0.0001 | -0.00000 | 0.00014 | 0.0326 | 0 and 0 | 0.0315, 945 | 0.0313, 939 | 0.0313, 938 | 0.0312, 945 | 0.0306, 946 and 946 | 0.0312, 942 | 0.0311, 938 |
| ridge | N20 | -0.0000 | -0.0001 | +0.00008 | 0.00013 | 0.0326 | 0 and 0 | 0.0315, 945 | 0.0313, 939 | 0.0313, 938 | 0.0312, 948 | 0.0306, 948 and 950 | 0.0312, 941 | 0.0310, 937 |
| ridge | IS | +0.0000 | -0.0001 | +0.00009 | 0.00011 | 0.0325 | 0 and 0 | 0.0315, 946 | 0.0313, 939 | 0.0313, 939 | 0.0312, 948 | 0.0306, 948 and 949 | 0.0312, 937 | 0.0312, 937 |
| tknn5 | F5 | +0.0014 | -0.0031 | +0.00448 | 0.00325 | 0.0821 | 0 and 0 | 0.0344, 603* | 0.0368, 624* | 0.0369, 624* | 0.0404, 671* | 0.0422, 702* and 703 | 0.0372, 629* | 0.0358, 615* |
| tknn5 | F10 | -0.0005 | -0.0020 | +0.00146 | 0.00239 | 0.0618 | 0 and 0 | 0.0332, 709* | 0.0360, 748* | 0.0361, 748* | 0.0402, 815* | 0.0421, 845* and 845 | 0.0364, 753* | 0.0342, 732* |
| tknn5 | F20 | -0.0009 | +0.0001 | -0.00097 | 0.00179 | 0.0511 | 0 and 0 | 0.0324, 787* | 0.0354, 840* | 0.0355, 841* | 0.0400, 889* | 0.0415, 896* and 899 | 0.0359, 846* | 0.0332, 808* |
| tknn5 | P5 | -0.0005 | +0.0008 | -0.00135 | 0.00335 | 0.0905 | 0 and 0 | 0.0444, 683* | 0.0466, 696* | 0.0467, 695* | 0.0508, 760* | 0.0520, 782* and 784 | 0.0469, 704* | 0.0457, 689* |
| tknn5 | P10 | -0.0003 | +0.0023 | -0.00255 | 0.00248 | 0.0718 | 0 and 0 | 0.0445, 774* | 0.0475, 801* | 0.0476, 802* | 0.0527, 867* | 0.0538, 881* and 882 | 0.0478, 806* | 0.0455, 783* |
| tknn5 | P20 | -0.0008 | -0.0006 | -0.00021 | 0.00203 | 0.0647 | 0 and 0 | 0.0445, 820* | 0.0476, 850* | 0.0478, 851* | 0.0535, 904* | 0.0533, 919* and 922 | 0.0480, 850* | 0.0447, 815* |
| tknn5 | R5 | +0.0025 | +0.0023 | +0.00017 | 0.00303 | 0.0736 | 0 and 0 | 0.0314, 621* | 0.0337, 660* | 0.0337, 659* | 0.0373, 719* | 0.0394, 744* and 746 | 0.0341, 659* | 0.0328, 643* |
| tknn5 | R10 | +0.0006 | +0.0020 | -0.00149 | 0.00239 | 0.0630 | 0 and 0 | 0.0315, 674* | 0.0343, 722* | 0.0344, 723* | 0.0387, 798* | 0.0412, 832* and 833 | 0.0348, 723* | 0.0329, 703* |
| tknn5 | R20 | +0.0001 | +0.0017 | -0.00163 | 0.00179 | 0.0508 | 0 and 0 | 0.0316, 791* | 0.0347, 819* | 0.0348, 819* | 0.0396, 883* | 0.0414, 907* and 908 | 0.0353, 825* | 0.0325, 797* |
| tknn5 | T5 | +0.0025 | +0.0019 | +0.00060 | 0.00266 | 0.0675 | 0 and 0 | 0.0314, 654* | 0.0339, 689* | 0.0340, 691* | 0.0379, 766* | 0.0401, 797* and 797 | 0.0344, 696* | 0.0329, 674* |
| tknn5 | T10 | +0.0021 | -0.0004 | +0.00253 | 0.00182 | 0.0529 | 0 and 0 | 0.0315, 758* | 0.0346, 804* | 0.0347, 806* | 0.0394, 873* | 0.0411, 903* and 905 | 0.0352, 809* | 0.0330, 782* |
| tknn5 | T20 | +0.0005 | +0.0011 | -0.00056 | 0.00144 | 0.0450 | 0 and 0 | 0.0315, 836* | 0.0349, 861* | 0.0350, 867* | 0.0399, 915* | 0.0397, 920* and 920 | 0.0355, 867* | 0.0323, 839* |
| tknn5 | Tb10 | -0.0005 | -0.0021 | +0.00155 | 0.00194 | 0.0522 | 0 and 0 | 0.0315, 759* | 0.0342, 795* | 0.0343, 797* | 0.0385, 855* | 0.0404, 879* and 880 | 0.0345, 798* | 0.0329, 776* |
| tknn5 | Tb20 | -0.0010 | -0.0013 | +0.00033 | 0.00147 | 0.0449 | 0 and 0 | 0.0315, 811* | 0.0342, 844* | 0.0342, 847* | 0.0381, 899* | 0.0387, 916* and 919 | 0.0343, 841* | 0.0323, 820* |
| tknn5 | N10 | +0.0017 | +0.0004 | +0.00137 | 0.00202 | 0.0554 | 0 and 0 | 0.0315, 737* | 0.0341, 777* | 0.0341, 777* | 0.0382, 842* | 0.0398, 870* and 873 | 0.0345, 772* | 0.0329, 759* |
| tknn5 | N20 | -0.0005 | +0.0011 | -0.00156 | 0.00141 | 0.0455 | 0 and 0 | 0.0316, 831* | 0.0342, 858* | 0.0343, 862* | 0.0382, 905* | 0.0378, 913* and 914 | 0.0344, 863* | 0.0324, 841* |
| tknn5 | IS | -0.0004 | +0.0004 | -0.00079 | 0.00092 | 0.0395 | 0 and 0 | 0.0316, 879* | 0.0368, 926* | 0.0370, 928* | 0.0378, 942 | 0.0367, 943 and 945 | 0.0365, 921* | 0.0365, 921* |
| tknn20 | F5 | -0.0002 | -0.0002 | +0.00003 | 0.00104 | 0.0415 | 0 and 0 | 0.0347, 899* | 0.0346, 900* | 0.0346, 900* | 0.0351, 915* | 0.0346, 916* and 917 | 0.0346, 896* | 0.0345, 896* |
| tknn20 | F10 | -0.0006 | -0.0004 | -0.00020 | 0.00082 | 0.0386 | 0 and 0 | 0.0332, 909* | 0.0333, 909* | 0.0333, 911* | 0.0338, 920* | 0.0334, 930* and 930 | 0.0332, 908* | 0.0330, 906* |
| tknn20 | F20 | -0.0004 | -0.0004 | -0.00009 | 0.00069 | 0.0364 | 0 and 0 | 0.0325, 927* | 0.0326, 925* | 0.0326, 924* | 0.0331, 930* | 0.0328, 940 and 940 | 0.0325, 926* | 0.0320, 923* |
| tknn20 | P5 | -0.0013 | -0.0023 | +0.00100 | 0.00107 | 0.0516 | 0 and 0 | 0.0446, 910* | 0.0444, 905* | 0.0444, 905* | 0.0449, 917* | 0.0438, 922* and 924 | 0.0442, 903* | 0.0440, 907* |
| tknn20 | P10 | -0.0013 | -0.0009 | -0.00038 | 0.00091 | 0.0501 | 0 and 0 | 0.0446, 919* | 0.0445, 918* | 0.0445, 918* | 0.0452, 928* | 0.0441, 924* and 924 | 0.0444, 917* | 0.0439, 913* |
| tknn20 | P20 | -0.0010 | -0.0020 | +0.00103 | 0.00078 | 0.0487 | 0 and 0 | 0.0446, 931* | 0.0444, 927* | 0.0444, 926* | 0.0450, 933* | 0.0440, 932* and 938 | 0.0443, 927* | 0.0437, 925* |
| tknn20 | R5 | -0.0005 | +0.0001 | -0.00053 | 0.00095 | 0.0391 | 0 and 0 | 0.0316, 889* | 0.0316, 890* | 0.0316, 890* | 0.0320, 904* | 0.0317, 907* and 908 | 0.0315, 891* | 0.0314, 889* |
| tknn20 | R10 | -0.0005 | -0.0001 | -0.00041 | 0.00078 | 0.0364 | 0 and 0 | 0.0315, 901* | 0.0316, 898* | 0.0316, 898* | 0.0320, 905* | 0.0318, 916* and 920 | 0.0315, 897* | 0.0313, 895* |
| tknn20 | R20 | -0.0002 | +0.0006 | -0.00075 | 0.00065 | 0.0349 | 0 and 0 | 0.0316, 922* | 0.0316, 923* | 0.0316, 923* | 0.0322, 929* | 0.0319, 939 and 939 | 0.0316, 920* | 0.0312, 917* |
| tknn20 | T5 | -0.0005 | -0.0006 | +0.00018 | 0.00088 | 0.0382 | 0 and 0 | 0.0315, 904* | 0.0316, 900* | 0.0316, 900* | 0.0321, 913* | 0.0318, 916* and 919 | 0.0315, 900* | 0.0314, 900* |
| tknn20 | T10 | -0.0001 | -0.0003 | +0.00018 | 0.00069 | 0.0357 | 0 and 0 | 0.0315, 913* | 0.0316, 910* | 0.0316, 910* | 0.0321, 927* | 0.0319, 931* and 934 | 0.0316, 913* | 0.0312, 912* |
| tknn20 | T20 | -0.0002 | +0.0002 | -0.00040 | 0.00060 | 0.0350 | 0 and 0 | 0.0316, 922* | 0.0317, 915* | 0.0317, 915* | 0.0324, 928* | 0.0322, 937 and 937 | 0.0316, 913* | 0.0311, 913* |
| tknn20 | Tb10 | -0.0002 | -0.0005 | +0.00038 | 0.00067 | 0.0355 | 0 and 0 | 0.0315, 915* | 0.0316, 911* | 0.0316, 909* | 0.0319, 921* | 0.0317, 927* and 927 | 0.0315, 912* | 0.0312, 909* |
| tknn20 | Tb20 | -0.0002 | +0.0001 | -0.00027 | 0.00061 | 0.0353 | 0 and 0 | 0.0315, 909* | 0.0315, 908* | 0.0315, 910* | 0.0315, 918* | 0.0314, 922* and 923 | 0.0315, 911* | 0.0311, 909* |
| tknn20 | N10 | -0.0002 | -0.0001 | -0.00014 | 0.00073 | 0.0359 | 0 and 0 | 0.0316, 913* | 0.0316, 919* | 0.0316, 920* | 0.0321, 929* | 0.0316, 940 and 940 | 0.0315, 914* | 0.0313, 910* |
| tknn20 | N20 | +0.0005 | +0.0002 | +0.00030 | 0.00058 | 0.0353 | 0 and 0 | 0.0316, 911* | 0.0315, 912* | 0.0315, 912* | 0.0318, 923* | 0.0311, 926* and 926 | 0.0315, 913* | 0.0311, 906* |
| tknn20 | IS | +0.0002 | +0.0006 | -0.00039 | 0.00046 | 0.0338 | 0 and 0 | 0.0316, 929* | 0.0318, 931* | 0.0318, 931* | 0.0324, 942 | 0.0317, 945 and 946 | 0.0317, 930* | 0.0317, 930* |

### Study A, D1_rho00, 200 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0140 | +0.0128 | +0.00122 | 0.00142 | 0.0737 | 0 and 0 | 0.0687, 928* | 0.0680, 916* | 0.0681, 918* | 0.0687, 933* | 0.0657, 940 and 943 | 0.0672, 919* | 0.0669, 918* |
| ridge | F10 | +0.0141 | +0.0156 | -0.00150 | 0.00152 | 0.0705 | 0 and 0 | 0.0662, 928* | 0.0663, 926* | 0.0664, 928* | 0.0678, 948 | 0.0645, 944 and 949 | 0.0657, 925* | 0.0648, 916* |
| ridge | F20 | +0.0116 | +0.0139 | -0.00234 | 0.00121 | 0.0675 | 0 and 0 | 0.0662, 941 | 0.0657, 934* | 0.0657, 932* | 0.0667, 948 | 0.0633, 952 and 953 | 0.0650, 931* | 0.0637, 933* |
| ridge | P5 | +0.0082 | +0.0084 | -0.00015 | 0.00100 | 0.0907 | 0 and 0 | 0.0879, 934* | 0.0856, 920* | 0.0857, 917* | 0.0858, 935* | 0.0812, 937 and 939 | 0.0833, 908* | 0.0844, 917* |
| ridge | P10 | +0.0073 | +0.0080 | -0.00074 | 0.00094 | 0.0904 | 0 and 0 | 0.0879, 935* | 0.0856, 922* | 0.0856, 919* | 0.0857, 935* | 0.0811, 937 and 940 | 0.0833, 911* | 0.0835, 918* |
| ridge | P20 | +0.0063 | +0.0079 | -0.00161 | 0.00091 | 0.0902 | 0 and 0 | 0.0879, 937 | 0.0855, 927* | 0.0856, 920* | 0.0855, 939 | 0.0810, 938 and 943 | 0.0832, 913* | 0.0824, 923* |
| ridge | R5 | +0.0067 | +0.0066 | +0.00008 | 0.00073 | 0.0627 | 0 and 0 | 0.0624, 948 | 0.0617, 943 | 0.0617, 944 | 0.0617, 955 | 0.0591, 954 and 957 | 0.0611, 937 | 0.0608, 938 |
| ridge | R10 | +0.0076 | +0.0074 | +0.00018 | 0.00077 | 0.0631 | 0 and 0 | 0.0624, 951 | 0.0616, 939 | 0.0617, 939 | 0.0617, 950 | 0.0590, 948 and 950 | 0.0611, 932* | 0.0607, 937 |
| ridge | R20 | +0.0067 | +0.0070 | -0.00025 | 0.00072 | 0.0627 | 0 and 0 | 0.0624, 953 | 0.0616, 938 | 0.0617, 941 | 0.0616, 951 | 0.0590, 951 and 954 | 0.0610, 936 | 0.0599, 933* |
| ridge | T5 | +0.0056 | +0.0056 | -0.00000 | 0.00065 | 0.0626 | 0 and 0 | 0.0624, 953 | 0.0616, 944 | 0.0617, 945 | 0.0617, 955 | 0.0591, 951 and 955 | 0.0610, 942 | 0.0607, 940 |
| ridge | T10 | +0.0047 | +0.0048 | -0.00006 | 0.00060 | 0.0619 | 0 and 0 | 0.0625, 953 | 0.0616, 947 | 0.0617, 945 | 0.0617, 957 | 0.0590, 956 and 957 | 0.0610, 944 | 0.0607, 945 |
| ridge | T20 | +0.0036 | +0.0043 | -0.00064 | 0.00056 | 0.0616 | 0 and 0 | 0.0625, 957 | 0.0616, 954 | 0.0616, 955 | 0.0616, 958 | 0.0590, 960 and 961 | 0.0610, 952 | 0.0599, 941 |
| ridge | Tb10 | +0.0057 | +0.0051 | +0.00059 | 0.00064 | 0.0622 | 0 and 0 | 0.0624, 953 | 0.0616, 945 | 0.0616, 946 | 0.0616, 957 | 0.0590, 954 and 957 | 0.0610, 941 | 0.0606, 943 |
| ridge | Tb20 | +0.0053 | +0.0047 | +0.00063 | 0.00060 | 0.0620 | 0 and 0 | 0.0624, 954 | 0.0616, 948 | 0.0616, 950 | 0.0616, 955 | 0.0590, 958 and 959 | 0.0610, 944 | 0.0599, 938 |
| ridge | N10 | +0.0066 | +0.0064 | +0.00018 | 0.00073 | 0.0630 | 0 and 0 | 0.0624, 948 | 0.0616, 938 | 0.0616, 939 | 0.0616, 955 | 0.0590, 950 and 956 | 0.0609, 936 | 0.0606, 938 |
| ridge | N20 | +0.0056 | +0.0051 | +0.00048 | 0.00063 | 0.0622 | 0 and 0 | 0.0624, 951 | 0.0616, 950 | 0.0616, 947 | 0.0616, 958 | 0.0590, 957 and 959 | 0.0610, 944 | 0.0599, 938 |
| ridge | IS | -0.0058 | +0.0040 | -0.00984 | 0.00051 | 0.0610 | 0 and 0 | 0.0625, 959 | 0.0615, 952 | 0.0614, 950 | 0.0614, 958 | 0.0588, 956 and 961 | 0.0608, 946 | 0.0608, 946 |
| tknn5 | F5 | +0.0521 | +0.0485 | +0.00359 | 0.00329 | 0.1015 | 0 and 0 | 0.0680, 760* | 0.0703, 780* | 0.0707, 780* | 0.0747, 838* | 0.0722, 827* and 832 | 0.0700, 778* | 0.0683, 762* |
| tknn5 | F10 | +0.0465 | +0.0515 | -0.00500 | 0.00284 | 0.0852 | 0 and 0 | 0.0657, 818* | 0.0689, 831* | 0.0693, 833* | 0.0752, 891* | 0.0719, 890* and 898 | 0.0688, 832* | 0.0657, 809* |
| tknn5 | F20 | +0.0428 | +0.0532 | -0.01034 | 0.00229 | 0.0799 | 0 and 0 | 0.0658, 837* | 0.0685, 857* | 0.0688, 862* | 0.0744, 918* | 0.0703, 916* and 920 | 0.0683, 857* | 0.0647, 836* |
| tknn5 | P5 | +0.0439 | +0.0482 | -0.00436 | 0.00356 | 0.1188 | 0 and 0 | 0.0873, 823* | 0.0877, 826* | 0.0882, 825* | 0.0922, 887* | 0.0872, 877* and 880 | 0.0863, 821* | 0.0857, 815* |
| tknn5 | P10 | +0.0403 | +0.0526 | -0.01238 | 0.00298 | 0.1099 | 0 and 0 | 0.0871, 859* | 0.0881, 854* | 0.0886, 851* | 0.0946, 910* | 0.0885, 910* and 911 | 0.0872, 850* | 0.0845, 842* |
| tknn5 | P20 | +0.0368 | +0.0547 | -0.01790 | 0.00257 | 0.1038 | 0 and 0 | 0.0876, 872* | 0.0884, 876* | 0.0888, 876* | 0.0945, 923* | 0.0881, 921* and 924 | 0.0872, 865* | 0.0835, 854* |
| tknn5 | R5 | +0.0474 | +0.0522 | -0.00477 | 0.00309 | 0.0942 | 0 and 0 | 0.0620, 755* | 0.0644, 783* | 0.0648, 780* | 0.0694, 846* | 0.0671, 844* and 847 | 0.0642, 786* | 0.0626, 766* |
| tknn5 | R10 | +0.0468 | +0.0502 | -0.00348 | 0.00261 | 0.0854 | 0 and 0 | 0.0622, 800* | 0.0648, 816* | 0.0651, 818* | 0.0706, 872* | 0.0679, 872* and 874 | 0.0647, 818* | 0.0622, 801* |
| tknn5 | R20 | +0.0427 | +0.0525 | -0.00984 | 0.00217 | 0.0774 | 0 and 0 | 0.0623, 826* | 0.0652, 851* | 0.0656, 851* | 0.0717, 907* | 0.0681, 897* and 902 | 0.0651, 849* | 0.0614, 824* |
| tknn5 | T5 | +0.0461 | +0.0526 | -0.00653 | 0.00279 | 0.0897 | 0 and 0 | 0.0621, 781* | 0.0649, 804* | 0.0653, 809* | 0.0706, 864* | 0.0681, 864* and 867 | 0.0648, 801* | 0.0628, 785* |
| tknn5 | T10 | +0.0414 | +0.0512 | -0.00976 | 0.00230 | 0.0803 | 0 and 0 | 0.0624, 813* | 0.0655, 835* | 0.0658, 833* | 0.0728, 899* | 0.0693, 890* and 896 | 0.0656, 835* | 0.0620, 814* |
| tknn5 | T20 | +0.0325 | +0.0486 | -0.01606 | 0.00203 | 0.0793 | 0 and 0 | 0.0623, 831* | 0.0665, 857* | 0.0668, 861* | 0.0747, 926* | 0.0705, 921* and 923 | 0.0669, 856* | 0.0609, 828* |
| tknn5 | Tb10 | +0.0484 | +0.0468 | +0.00156 | 0.00244 | 0.0820 | 0 and 0 | 0.0622, 790* | 0.0642, 813* | 0.0645, 817* | 0.0670, 857* | 0.0653, 862* and 867 | 0.0638, 808* | 0.0620, 794* |
| tknn5 | Tb20 | +0.0457 | +0.0448 | +0.00090 | 0.00193 | 0.0733 | 0 and 0 | 0.0623, 839* | 0.0635, 846* | 0.0638, 845* | 0.0668, 889* | 0.0642, 889* and 889 | 0.0627, 842* | 0.0611, 834* |
| tknn5 | N10 | +0.0498 | +0.0509 | -0.00112 | 0.00241 | 0.0819 | 0 and 0 | 0.0623, 787* | 0.0641, 805* | 0.0644, 805* | 0.0661, 846* | 0.0637, 845* and 846 | 0.0637, 800* | 0.0621, 786* |
| tknn5 | N20 | +0.0451 | +0.0484 | -0.00328 | 0.00217 | 0.0797 | 0 and 0 | 0.0620, 814* | 0.0629, 825* | 0.0631, 828* | 0.0633, 846* | 0.0628, 857* and 858 | 0.0622, 823* | 0.0607, 809* |
| tknn5 | IS | -0.1184 | +0.0536 | -0.17191 | 0.00186 | 0.0701 | 0 and 0 | 0.0618, 510* | 0.0662, 562* | 0.0664, 560* | 0.0685, 641* | 0.0648, 624* and 629 | 0.0657, 553* | 0.0657, 553* |
| tknn20 | F5 | +0.0237 | +0.0212 | +0.00255 | 0.00173 | 0.0770 | 0 and 0 | 0.0684, 910* | 0.0680, 900* | 0.0681, 903* | 0.0692, 923* | 0.0661, 925* and 928 | 0.0673, 894* | 0.0667, 896* |
| tknn20 | F10 | +0.0229 | +0.0230 | -0.00006 | 0.00178 | 0.0740 | 0 and 0 | 0.0661, 894* | 0.0666, 899* | 0.0667, 898* | 0.0684, 929* | 0.0652, 922* and 924 | 0.0660, 894* | 0.0649, 889* |
| tknn20 | F20 | +0.0193 | +0.0223 | -0.00306 | 0.00146 | 0.0698 | 0 and 0 | 0.0661, 926* | 0.0659, 921* | 0.0660, 918* | 0.0670, 934* | 0.0638, 940 and 941 | 0.0652, 916* | 0.0638, 912* |
| tknn20 | P5 | +0.0201 | +0.0178 | +0.00228 | 0.00175 | 0.0962 | 0 and 0 | 0.0878, 912* | 0.0860, 907* | 0.0861, 905* | 0.0867, 932* | 0.0819, 926* and 929 | 0.0838, 898* | 0.0847, 904* |
| tknn20 | P10 | +0.0171 | +0.0180 | -0.00099 | 0.00155 | 0.0940 | 0 and 0 | 0.0877, 918* | 0.0860, 912* | 0.0862, 911* | 0.0866, 930* | 0.0818, 931* and 934 | 0.0839, 903* | 0.0837, 900* |
| tknn20 | P20 | +0.0150 | +0.0194 | -0.00444 | 0.00142 | 0.0922 | 0 and 0 | 0.0878, 922* | 0.0858, 916* | 0.0860, 910* | 0.0861, 935* | 0.0814, 931* and 935 | 0.0836, 899* | 0.0827, 904* |
| tknn20 | R5 | +0.0187 | +0.0199 | -0.00118 | 0.00142 | 0.0690 | 0 and 0 | 0.0623, 908* | 0.0620, 908* | 0.0621, 912* | 0.0624, 929* | 0.0601, 927* and 931 | 0.0615, 905* | 0.0610, 900* |
| tknn20 | R10 | +0.0191 | +0.0188 | +0.00033 | 0.00134 | 0.0685 | 0 and 0 | 0.0623, 911* | 0.0620, 909* | 0.0621, 909* | 0.0624, 929* | 0.0600, 932* and 932 | 0.0614, 908* | 0.0608, 903* |
| tknn20 | R20 | +0.0169 | +0.0190 | -0.00210 | 0.00116 | 0.0656 | 0 and 0 | 0.0624, 926* | 0.0620, 925* | 0.0622, 927* | 0.0624, 943 | 0.0599, 939 and 943 | 0.0614, 926* | 0.0601, 916* |
| tknn20 | T5 | +0.0176 | +0.0193 | -0.00174 | 0.00135 | 0.0695 | 0 and 0 | 0.0625, 904* | 0.0621, 910* | 0.0622, 909* | 0.0624, 925* | 0.0603, 926* and 927 | 0.0616, 905* | 0.0610, 898* |
| tknn20 | T10 | +0.0158 | +0.0178 | -0.00199 | 0.00133 | 0.0690 | 0 and 0 | 0.0625, 906* | 0.0620, 907* | 0.0621, 908* | 0.0628, 928* | 0.0606, 925* and 928 | 0.0614, 906* | 0.0608, 901* |
| tknn20 | T20 | +0.0124 | +0.0180 | -0.00561 | 0.00120 | 0.0666 | 0 and 0 | 0.0624, 921* | 0.0620, 920* | 0.0621, 919* | 0.0636, 945 | 0.0611, 949 and 949 | 0.0615, 919* | 0.0601, 907* |
| tknn20 | Tb10 | +0.0180 | +0.0177 | +0.00024 | 0.00128 | 0.0677 | 0 and 0 | 0.0624, 914* | 0.0620, 907* | 0.0620, 909* | 0.0616, 919* | 0.0595, 926* and 929 | 0.0614, 905* | 0.0609, 906* |
| tknn20 | Tb20 | +0.0176 | +0.0174 | +0.00025 | 0.00128 | 0.0678 | 0 and 0 | 0.0624, 917* | 0.0619, 913* | 0.0620, 913* | 0.0616, 925* | 0.0597, 925* and 928 | 0.0613, 914* | 0.0601, 904* |
| tknn20 | N10 | +0.0196 | +0.0195 | +0.00005 | 0.00136 | 0.0690 | 0 and 0 | 0.0623, 910* | 0.0619, 903* | 0.0620, 903* | 0.0624, 918* | 0.0594, 916* and 921 | 0.0613, 900* | 0.0608, 895* |
| tknn20 | N20 | +0.0174 | +0.0179 | -0.00050 | 0.00130 | 0.0689 | 0 and 0 | 0.0624, 903* | 0.0618, 908* | 0.0619, 907* | 0.0609, 918* | 0.0592, 924* and 924 | 0.0612, 906* | 0.0601, 893* |
| tknn20 | IS | -0.0249 | +0.0196 | -0.04455 | 0.00101 | 0.0625 | 0 and 0 | 0.0625, 926* | 0.0615, 919* | 0.0614, 918* | 0.0627, 942 | 0.0599, 931* and 933 | 0.0610, 913* | 0.0610, 913* |

### Study A, D1_rho00, 500 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0062 | +0.0064 | -0.00021 | 0.00049 | 0.0447 | 0 and 0 | 0.0437, 934* | 0.0432, 933* | 0.0432, 934* | 0.0432, 937 | 0.0418, 937 and 938 | 0.0430, 929* | 0.0429, 936 |
| ridge | F10 | +0.0060 | +0.0064 | -0.00042 | 0.00050 | 0.0423 | 0 and 0 | 0.0420, 939 | 0.0416, 937 | 0.0416, 937 | 0.0418, 944 | 0.0405, 941 and 942 | 0.0415, 936 | 0.0411, 937 |
| ridge | F20 | +0.0063 | +0.0067 | -0.00049 | 0.00049 | 0.0422 | 0 and 0 | 0.0416, 938 | 0.0412, 930* | 0.0413, 931* | 0.0414, 943 | 0.0402, 941 and 944 | 0.0412, 930* | 0.0406, 929* |
| ridge | P5 | +0.0043 | +0.0040 | +0.00027 | 0.00039 | 0.0552 | 0 and 0 | 0.0561, 952 | 0.0550, 943 | 0.0550, 944 | 0.0549, 954 | 0.0529, 953 and 954 | 0.0547, 947 | 0.0545, 943 |
| ridge | P10 | +0.0041 | +0.0040 | +0.00004 | 0.00037 | 0.0553 | 0 and 0 | 0.0561, 954 | 0.0550, 945 | 0.0550, 944 | 0.0549, 952 | 0.0529, 951 and 953 | 0.0547, 947 | 0.0544, 947 |
| ridge | P20 | +0.0038 | +0.0039 | -0.00010 | 0.00037 | 0.0552 | 0 and 0 | 0.0561, 952 | 0.0550, 943 | 0.0550, 944 | 0.0548, 954 | 0.0529, 953 and 954 | 0.0547, 948 | 0.0538, 946 |
| ridge | R5 | +0.0028 | +0.0027 | +0.00010 | 0.00029 | 0.0406 | 0 and 0 | 0.0399, 942 | 0.0394, 937 | 0.0394, 937 | 0.0395, 942 | 0.0383, 945 and 946 | 0.0393, 936 | 0.0390, 938 |
| ridge | R10 | +0.0030 | +0.0028 | +0.00025 | 0.00029 | 0.0405 | 0 and 0 | 0.0399, 946 | 0.0394, 936 | 0.0394, 935* | 0.0395, 942 | 0.0383, 945 and 947 | 0.0393, 934* | 0.0389, 937 |
| ridge | R20 | +0.0028 | +0.0027 | +0.00014 | 0.00028 | 0.0405 | 0 and 0 | 0.0399, 944 | 0.0394, 936 | 0.0394, 937 | 0.0394, 941 | 0.0383, 940 and 943 | 0.0393, 935* | 0.0388, 940 |
| ridge | T5 | +0.0022 | +0.0024 | -0.00019 | 0.00026 | 0.0404 | 0 and 0 | 0.0399, 945 | 0.0394, 938 | 0.0394, 936 | 0.0394, 943 | 0.0383, 946 and 948 | 0.0393, 937 | 0.0391, 937 |
| ridge | T10 | +0.0018 | +0.0020 | -0.00020 | 0.00023 | 0.0402 | 0 and 0 | 0.0399, 944 | 0.0393, 937 | 0.0393, 937 | 0.0394, 943 | 0.0383, 947 and 951 | 0.0393, 940 | 0.0389, 940 |
| ridge | T20 | +0.0015 | +0.0018 | -0.00031 | 0.00022 | 0.0403 | 0 and 0 | 0.0399, 943 | 0.0393, 938 | 0.0393, 938 | 0.0394, 942 | 0.0382, 945 and 947 | 0.0393, 939 | 0.0388, 938 |
| ridge | Tb10 | +0.0020 | +0.0021 | -0.00005 | 0.00024 | 0.0402 | 0 and 0 | 0.0399, 945 | 0.0394, 937 | 0.0393, 937 | 0.0394, 940 | 0.0383, 947 and 948 | 0.0393, 938 | 0.0389, 940 |
| ridge | Tb20 | +0.0018 | +0.0020 | -0.00011 | 0.00023 | 0.0403 | 0 and 0 | 0.0399, 943 | 0.0393, 938 | 0.0393, 938 | 0.0394, 943 | 0.0383, 946 and 947 | 0.0393, 938 | 0.0388, 942 |
| ridge | N10 | +0.0026 | +0.0027 | -0.00006 | 0.00029 | 0.0406 | 0 and 0 | 0.0399, 946 | 0.0394, 937 | 0.0393, 938 | 0.0394, 940 | 0.0383, 941 and 943 | 0.0393, 938 | 0.0389, 938 |
| ridge | N20 | +0.0021 | +0.0022 | -0.00005 | 0.00024 | 0.0403 | 0 and 0 | 0.0399, 945 | 0.0394, 937 | 0.0393, 936 | 0.0394, 941 | 0.0383, 946 and 948 | 0.0393, 940 | 0.0388, 939 |
| ridge | IS | -0.0026 | +0.0017 | -0.00426 | 0.00021 | 0.0402 | 0 and 0 | 0.0399, 946 | 0.0393, 938 | 0.0393, 937 | 0.0394, 948 | 0.0382, 949 and 950 | 0.0392, 940 | 0.0392, 940 |
| tknn5 | F5 | +0.0447 | +0.0499 | -0.00520 | 0.00296 | 0.0776 | 0 and 0 | 0.0434, 688* | 0.0457, 716* | 0.0458, 717* | 0.0489, 762* | 0.0492, 770* and 775 | 0.0458, 715* | 0.0444, 701* |
| tknn5 | F10 | +0.0524 | +0.0503 | +0.00214 | 0.00230 | 0.0659 | 0 and 0 | 0.0418, 677* | 0.0450, 703* | 0.0452, 706* | 0.0496, 785* | 0.0500, 806* and 807 | 0.0454, 711* | 0.0430, 681* |
| tknn5 | F20 | +0.0485 | +0.0531 | -0.00462 | 0.00184 | 0.0577 | 0 and 0 | 0.0413, 704* | 0.0446, 737* | 0.0448, 742* | 0.0498, 820* | 0.0490, 830* and 836 | 0.0448, 741* | 0.0418, 705* |
| tknn5 | P5 | +0.0527 | +0.0525 | +0.00022 | 0.00310 | 0.0884 | 0 and 0 | 0.0558, 744* | 0.0579, 751* | 0.0581, 751* | 0.0617, 809* | 0.0607, 820* and 825 | 0.0577, 748* | 0.0564, 741* |
| tknn5 | P10 | +0.0485 | +0.0554 | -0.00695 | 0.00242 | 0.0774 | 0 and 0 | 0.0559, 776* | 0.0585, 797* | 0.0588, 798* | 0.0633, 853* | 0.0618, 859* and 861 | 0.0583, 793* | 0.0560, 784* |
| tknn5 | P20 | +0.0455 | +0.0535 | -0.00799 | 0.00207 | 0.0723 | 0 and 0 | 0.0559, 791* | 0.0590, 818* | 0.0593, 818* | 0.0646, 893* | 0.0619, 882* and 886 | 0.0587, 818* | 0.0553, 792* |
| tknn5 | R5 | +0.0512 | +0.0470 | +0.00421 | 0.00290 | 0.0775 | 0 and 0 | 0.0396, 613* | 0.0421, 643* | 0.0422, 644* | 0.0459, 711* | 0.0469, 731* and 736 | 0.0424, 644* | 0.0411, 630* |
| tknn5 | R10 | +0.0485 | +0.0495 | -0.00101 | 0.00226 | 0.0652 | 0 and 0 | 0.0396, 671* | 0.0424, 695* | 0.0426, 694* | 0.0467, 765* | 0.0475, 788* and 790 | 0.0428, 698* | 0.0407, 683* |
| tknn5 | R20 | +0.0467 | +0.0513 | -0.00460 | 0.00174 | 0.0558 | 0 and 0 | 0.0397, 715* | 0.0427, 759* | 0.0429, 759* | 0.0475, 820* | 0.0473, 833* and 836 | 0.0430, 764* | 0.0402, 719* |
| tknn5 | T5 | +0.0502 | +0.0473 | +0.00294 | 0.00257 | 0.0717 | 0 and 0 | 0.0397, 643* | 0.0423, 676* | 0.0425, 679* | 0.0465, 730* | 0.0475, 762* and 765 | 0.0427, 680* | 0.0412, 663* |
| tknn5 | T10 | +0.0464 | +0.0489 | -0.00248 | 0.00187 | 0.0586 | 0 and 0 | 0.0397, 700* | 0.0430, 728* | 0.0431, 731* | 0.0481, 820* | 0.0480, 828* and 832 | 0.0434, 731* | 0.0408, 709* |
| tknn5 | T20 | +0.0435 | +0.0495 | -0.00599 | 0.00143 | 0.0521 | 0 and 0 | 0.0398, 728* | 0.0433, 780* | 0.0434, 781* | 0.0483, 860* | 0.0469, 863* and 865 | 0.0437, 779* | 0.0401, 732* |
| tknn5 | Tb10 | +0.0502 | +0.0506 | -0.00039 | 0.00185 | 0.0583 | 0 and 0 | 0.0397, 679* | 0.0425, 719* | 0.0426, 721* | 0.0467, 790* | 0.0471, 806* and 813 | 0.0426, 718* | 0.0408, 693* |
| tknn5 | Tb20 | +0.0488 | +0.0494 | -0.00055 | 0.00152 | 0.0533 | 0 and 0 | 0.0398, 706* | 0.0421, 739* | 0.0423, 746* | 0.0451, 794* | 0.0452, 814* and 817 | 0.0421, 735* | 0.0402, 719* |
| tknn5 | N10 | +0.0510 | +0.0503 | +0.00070 | 0.00196 | 0.0605 | 0 and 0 | 0.0397, 666* | 0.0424, 707* | 0.0426, 708* | 0.0465, 770* | 0.0462, 780* and 784 | 0.0426, 712* | 0.0409, 676* |
| tknn5 | N20 | +0.0495 | +0.0490 | +0.00049 | 0.00154 | 0.0534 | 0 and 0 | 0.0397, 690* | 0.0421, 728* | 0.0423, 733* | 0.0436, 768* | 0.0430, 776* and 779 | 0.0422, 737* | 0.0401, 696* |
| tknn5 | IS | -0.1181 | +0.0527 | -0.17083 | 0.00116 | 0.0445 | 0 and 0 | 0.0394, 183* | 0.0427, 218* | 0.0428, 221* | 0.0442, 289* | 0.0426, 274* and 284 | 0.0425, 218* | 0.0425, 218* |
| tknn20 | F5 | +0.0187 | +0.0195 | -0.00088 | 0.00113 | 0.0498 | 0 and 0 | 0.0437, 878* | 0.0436, 886* | 0.0436, 885* | 0.0439, 901* | 0.0428, 903* and 904 | 0.0434, 880* | 0.0432, 881* |
| tknn20 | F10 | +0.0197 | +0.0186 | +0.00109 | 0.00097 | 0.0466 | 0 and 0 | 0.0420, 901* | 0.0421, 900* | 0.0422, 900* | 0.0429, 919* | 0.0418, 917* and 920 | 0.0420, 898* | 0.0414, 898* |
| tknn20 | F20 | +0.0191 | +0.0203 | -0.00127 | 0.00086 | 0.0458 | 0 and 0 | 0.0415, 888* | 0.0417, 888* | 0.0417, 887* | 0.0423, 907* | 0.0414, 909* and 912 | 0.0416, 885* | 0.0407, 882* |
| tknn20 | P5 | +0.0199 | +0.0200 | -0.00008 | 0.00124 | 0.0604 | 0 and 0 | 0.0561, 927* | 0.0556, 923* | 0.0557, 922* | 0.0560, 927* | 0.0541, 930* and 934 | 0.0553, 922* | 0.0550, 919* |
| tknn20 | P10 | +0.0186 | +0.0199 | -0.00136 | 0.00107 | 0.0599 | 0 and 0 | 0.0560, 929* | 0.0554, 921* | 0.0555, 921* | 0.0557, 934* | 0.0539, 935* and 935 | 0.0551, 924* | 0.0546, 918* |
| tknn20 | P20 | +0.0174 | +0.0195 | -0.00205 | 0.00097 | 0.0584 | 0 and 0 | 0.0560, 927* | 0.0554, 927* | 0.0555, 927* | 0.0555, 940 | 0.0538, 935* and 938 | 0.0551, 927* | 0.0540, 921* |
| tknn20 | R5 | +0.0183 | +0.0182 | +0.00005 | 0.00104 | 0.0461 | 0 and 0 | 0.0399, 883* | 0.0398, 881* | 0.0398, 881* | 0.0402, 895* | 0.0394, 896* and 901 | 0.0397, 883* | 0.0394, 874* |
| tknn20 | R10 | +0.0181 | +0.0186 | -0.00050 | 0.00090 | 0.0447 | 0 and 0 | 0.0399, 881* | 0.0400, 886* | 0.0400, 887* | 0.0406, 909* | 0.0398, 911* and 913 | 0.0399, 883* | 0.0394, 876* |
| tknn20 | R20 | +0.0171 | +0.0180 | -0.00086 | 0.00080 | 0.0444 | 0 and 0 | 0.0398, 901* | 0.0398, 896* | 0.0399, 896* | 0.0403, 916* | 0.0396, 922* and 922 | 0.0398, 896* | 0.0391, 890* |
| tknn20 | T5 | +0.0173 | +0.0176 | -0.00031 | 0.00098 | 0.0457 | 0 and 0 | 0.0399, 893* | 0.0398, 891* | 0.0398, 892* | 0.0403, 906* | 0.0395, 902* and 906 | 0.0397, 892* | 0.0393, 888* |
| tknn20 | T10 | +0.0167 | +0.0173 | -0.00068 | 0.00084 | 0.0455 | 0 and 0 | 0.0399, 892* | 0.0398, 895* | 0.0399, 896* | 0.0404, 908* | 0.0399, 913* and 916 | 0.0397, 892* | 0.0393, 884* |
| tknn20 | T20 | +0.0148 | +0.0172 | -0.00234 | 0.00078 | 0.0454 | 0 and 0 | 0.0398, 895* | 0.0397, 900* | 0.0398, 899* | 0.0408, 918* | 0.0403, 929* and 932 | 0.0397, 899* | 0.0390, 889* |
| tknn20 | Tb10 | +0.0175 | +0.0173 | +0.00026 | 0.00085 | 0.0447 | 0 and 0 | 0.0398, 891* | 0.0398, 893* | 0.0398, 894* | 0.0400, 914* | 0.0393, 917* and 920 | 0.0397, 889* | 0.0392, 891* |
| tknn20 | Tb20 | +0.0168 | +0.0167 | +0.00011 | 0.00074 | 0.0443 | 0 and 0 | 0.0398, 907* | 0.0397, 898* | 0.0397, 896* | 0.0398, 915* | 0.0393, 922* and 922 | 0.0396, 896* | 0.0390, 893* |
| tknn20 | N10 | +0.0175 | +0.0183 | -0.00080 | 0.00085 | 0.0444 | 0 and 0 | 0.0399, 895* | 0.0397, 889* | 0.0397, 887* | 0.0399, 906* | 0.0388, 909* and 910 | 0.0395, 888* | 0.0392, 886* |
| tknn20 | N20 | +0.0180 | +0.0167 | +0.00129 | 0.00080 | 0.0444 | 0 and 0 | 0.0398, 900* | 0.0397, 898* | 0.0397, 897* | 0.0400, 903* | 0.0386, 905* and 906 | 0.0396, 899* | 0.0390, 896* |
| tknn20 | IS | -0.0233 | +0.0184 | -0.04163 | 0.00063 | 0.0415 | 0 and 0 | 0.0398, 902* | 0.0394, 901* | 0.0394, 898* | 0.0404, 909* | 0.0391, 905* and 907 | 0.0393, 892* | 0.0393, 892* |

### Study A, D1_rho00, 1000 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0020 | +0.0024 | -0.00040 | 0.00023 | 0.0313 | 0 and 0 | 0.0310, 946 | 0.0307, 944 | 0.0307, 944 | 0.0307, 947 | 0.0300, 945 and 946 | 0.0307, 941 | 0.0306, 941 |
| ridge | F10 | +0.0026 | +0.0027 | -0.00010 | 0.00024 | 0.0302 | 0 and 0 | 0.0297, 947 | 0.0295, 938 | 0.0295, 939 | 0.0295, 945 | 0.0288, 947 and 947 | 0.0295, 940 | 0.0294, 941 |
| ridge | F20 | +0.0031 | +0.0033 | -0.00014 | 0.00024 | 0.0297 | 0 and 0 | 0.0291, 944 | 0.0289, 936 | 0.0289, 938 | 0.0289, 943 | 0.0283, 942 and 942 | 0.0289, 935* | 0.0286, 933* |
| ridge | P5 | +0.0015 | +0.0015 | -0.00001 | 0.00019 | 0.0405 | 0 and 0 | 0.0398, 939 | 0.0394, 935* | 0.0394, 935* | 0.0393, 939 | 0.0380, 944 and 944 | 0.0392, 935* | 0.0391, 937 |
| ridge | P10 | +0.0014 | +0.0015 | -0.00008 | 0.00018 | 0.0404 | 0 and 0 | 0.0398, 940 | 0.0394, 935* | 0.0394, 935* | 0.0393, 938 | 0.0380, 944 and 945 | 0.0392, 935* | 0.0389, 935* |
| ridge | P20 | +0.0013 | +0.0014 | -0.00011 | 0.00018 | 0.0404 | 0 and 0 | 0.0398, 940 | 0.0394, 937 | 0.0394, 936 | 0.0392, 940 | 0.0380, 943 and 946 | 0.0392, 936 | 0.0389, 935* |
| ridge | R5 | +0.0006 | +0.0007 | -0.00005 | 0.00014 | 0.0287 | 0 and 0 | 0.0282, 947 | 0.0280, 944 | 0.0280, 944 | 0.0279, 949 | 0.0274, 948 and 949 | 0.0280, 949 | 0.0279, 944 |
| ridge | R10 | +0.0008 | +0.0007 | +0.00008 | 0.00014 | 0.0288 | 0 and 0 | 0.0282, 948 | 0.0280, 944 | 0.0280, 944 | 0.0279, 947 | 0.0274, 949 and 950 | 0.0280, 947 | 0.0278, 943 |
| ridge | R20 | +0.0007 | +0.0006 | +0.00004 | 0.00013 | 0.0287 | 0 and 0 | 0.0282, 949 | 0.0280, 944 | 0.0280, 944 | 0.0279, 948 | 0.0274, 947 and 949 | 0.0280, 946 | 0.0277, 942 |
| ridge | T5 | +0.0004 | +0.0005 | -0.00012 | 0.00013 | 0.0286 | 0 and 0 | 0.0282, 949 | 0.0280, 948 | 0.0280, 947 | 0.0279, 952 | 0.0274, 950 and 950 | 0.0280, 950 | 0.0279, 946 |
| ridge | T10 | +0.0003 | +0.0004 | -0.00013 | 0.00011 | 0.0286 | 0 and 0 | 0.0282, 950 | 0.0280, 944 | 0.0280, 945 | 0.0279, 951 | 0.0274, 950 and 950 | 0.0280, 947 | 0.0278, 945 |
| ridge | T20 | +0.0002 | +0.0003 | -0.00016 | 0.00011 | 0.0286 | 0 and 0 | 0.0282, 947 | 0.0280, 943 | 0.0280, 944 | 0.0279, 951 | 0.0274, 950 and 951 | 0.0280, 946 | 0.0277, 942 |
| ridge | Tb10 | +0.0003 | +0.0004 | -0.00014 | 0.00011 | 0.0286 | 0 and 0 | 0.0282, 950 | 0.0280, 944 | 0.0280, 944 | 0.0279, 950 | 0.0274, 949 and 952 | 0.0280, 947 | 0.0278, 945 |
| ridge | Tb20 | +0.0002 | +0.0003 | -0.00012 | 0.00011 | 0.0286 | 0 and 0 | 0.0282, 949 | 0.0280, 944 | 0.0280, 944 | 0.0279, 948 | 0.0274, 950 and 950 | 0.0280, 945 | 0.0277, 944 |
| ridge | N10 | +0.0006 | +0.0007 | -0.00006 | 0.00014 | 0.0287 | 0 and 0 | 0.0282, 948 | 0.0280, 945 | 0.0280, 944 | 0.0279, 947 | 0.0274, 948 and 948 | 0.0280, 946 | 0.0278, 947 |
| ridge | N20 | +0.0003 | +0.0005 | -0.00012 | 0.00012 | 0.0287 | 0 and 0 | 0.0282, 950 | 0.0280, 948 | 0.0280, 949 | 0.0279, 950 | 0.0274, 951 and 951 | 0.0280, 949 | 0.0277, 944 |
| ridge | IS | -0.0019 | +0.0002 | -0.00213 | 0.00010 | 0.0286 | 0 and 0 | 0.0282, 954 | 0.0280, 948 | 0.0280, 948 | 0.0279, 949 | 0.0274, 948 and 950 | 0.0280, 949 | 0.0280, 949 |
| tknn5 | F5 | +0.0491 | +0.0486 | +0.00053 | 0.00284 | 0.0721 | 0 and 0 | 0.0307, 558* | 0.0330, 587* | 0.0331, 586* | 0.0360, 634* | 0.0377, 656* and 660 | 0.0333, 589* | 0.0321, 574* |
| tknn5 | F10 | +0.0496 | +0.0526 | -0.00302 | 0.00213 | 0.0587 | 0 and 0 | 0.0297, 540* | 0.0324, 570* | 0.0325, 571* | 0.0361, 643* | 0.0379, 696* and 697 | 0.0327, 575* | 0.0309, 553* |
| tknn5 | F20 | +0.0549 | +0.0499 | +0.00496 | 0.00163 | 0.0474 | 0 and 0 | 0.0290, 513* | 0.0323, 562* | 0.0324, 564* | 0.0366, 663* | 0.0380, 702* and 707 | 0.0327, 568* | 0.0302, 532* |
| tknn5 | P5 | +0.0495 | +0.0491 | +0.00040 | 0.00293 | 0.0803 | 0 and 0 | 0.0397, 607* | 0.0418, 634* | 0.0420, 637* | 0.0451, 690* | 0.0459, 713* and 713 | 0.0421, 631* | 0.0410, 626* |
| tknn5 | P10 | +0.0493 | +0.0519 | -0.00256 | 0.00222 | 0.0646 | 0 and 0 | 0.0397, 638* | 0.0423, 669* | 0.0425, 670* | 0.0463, 744* | 0.0472, 776* and 777 | 0.0426, 675* | 0.0407, 653* |
| tknn5 | P20 | +0.0493 | +0.0517 | -0.00240 | 0.00179 | 0.0566 | 0 and 0 | 0.0397, 671* | 0.0428, 716* | 0.0430, 718* | 0.0478, 786* | 0.0474, 795* and 796 | 0.0430, 721* | 0.0402, 681* |
| tknn5 | R5 | +0.0511 | +0.0470 | +0.00406 | 0.00280 | 0.0693 | 0 and 0 | 0.0281, 486* | 0.0305, 516* | 0.0306, 519* | 0.0339, 582* | 0.0359, 632* and 633 | 0.0310, 521* | 0.0297, 508* |
| tknn5 | R10 | +0.0496 | +0.0491 | +0.00041 | 0.00214 | 0.0575 | 0 and 0 | 0.0281, 543* | 0.0308, 576* | 0.0309, 578* | 0.0345, 646* | 0.0367, 682* and 684 | 0.0313, 580* | 0.0296, 559* |
| tknn5 | R20 | +0.0493 | +0.0509 | -0.00162 | 0.00158 | 0.0467 | 0 and 0 | 0.0281, 555* | 0.0311, 611* | 0.0312, 615* | 0.0351, 687* | 0.0368, 722* and 723 | 0.0315, 613* | 0.0291, 570* |
| tknn5 | T5 | +0.0506 | +0.0473 | +0.00339 | 0.00243 | 0.0618 | 0 and 0 | 0.0281, 511* | 0.0308, 547* | 0.0309, 549* | 0.0345, 607* | 0.0366, 657* and 659 | 0.0313, 552* | 0.0298, 537* |
| tknn5 | T10 | +0.0509 | +0.0497 | +0.00117 | 0.00174 | 0.0482 | 0 and 0 | 0.0281, 530* | 0.0313, 582* | 0.0314, 585* | 0.0356, 673* | 0.0373, 722* and 726 | 0.0319, 596* | 0.0298, 554* |
| tknn5 | T20 | +0.0488 | +0.0498 | -0.00099 | 0.00125 | 0.0409 | 0 and 0 | 0.0281, 555* | 0.0315, 620* | 0.0316, 622* | 0.0360, 744* | 0.0359, 758* and 759 | 0.0321, 634* | 0.0291, 572* |
| tknn5 | Tb10 | +0.0497 | +0.0510 | -0.00138 | 0.00171 | 0.0482 | 0 and 0 | 0.0281, 535* | 0.0309, 586* | 0.0310, 586* | 0.0348, 670* | 0.0366, 707* and 708 | 0.0313, 590* | 0.0297, 561* |
| tknn5 | Tb20 | +0.0507 | +0.0527 | -0.00192 | 0.00129 | 0.0412 | 0 and 0 | 0.0281, 532* | 0.0309, 593* | 0.0310, 595* | 0.0345, 678* | 0.0351, 700* and 702 | 0.0311, 592* | 0.0292, 555* |
| tknn5 | N10 | +0.0515 | +0.0495 | +0.00207 | 0.00180 | 0.0502 | 0 and 0 | 0.0281, 523* | 0.0309, 572* | 0.0310, 575* | 0.0348, 658* | 0.0362, 695* and 696 | 0.0313, 583* | 0.0297, 558* |
| tknn5 | N20 | +0.0504 | +0.0481 | +0.00230 | 0.00135 | 0.0431 | 0 and 0 | 0.0282, 550* | 0.0309, 597* | 0.0310, 597* | 0.0345, 682* | 0.0340, 681* and 682 | 0.0311, 600* | 0.0292, 565* |
| tknn5 | IS | -0.1199 | +0.0523 | -0.17222 | 0.00082 | 0.0321 | 0 and 0 | 0.0280, 22* | 0.0308, 36* | 0.0308, 36* | 0.0315, 49* | 0.0306, 50* and 50 | 0.0305, 36* | 0.0305, 36* |
| tknn20 | F5 | +0.0177 | +0.0174 | +0.00025 | 0.00099 | 0.0385 | 0 and 0 | 0.0309, 862* | 0.0311, 855* | 0.0311, 853* | 0.0314, 872* | 0.0310, 872* and 874 | 0.0310, 851* | 0.0308, 856* |
| tknn20 | F10 | +0.0182 | +0.0185 | -0.00036 | 0.00076 | 0.0341 | 0 and 0 | 0.0298, 865* | 0.0300, 868* | 0.0300, 867* | 0.0304, 882* | 0.0301, 889* and 891 | 0.0299, 869* | 0.0296, 863* |
| tknn20 | F20 | +0.0190 | +0.0182 | +0.00079 | 0.00065 | 0.0326 | 0 and 0 | 0.0291, 867* | 0.0294, 873* | 0.0294, 874* | 0.0298, 889* | 0.0296, 895* and 896 | 0.0293, 873* | 0.0288, 867* |
| tknn20 | P5 | +0.0184 | +0.0183 | +0.00014 | 0.00105 | 0.0460 | 0 and 0 | 0.0398, 888* | 0.0398, 891* | 0.0398, 891* | 0.0400, 893* | 0.0391, 896* and 899 | 0.0396, 890* | 0.0394, 891* |
| tknn20 | P10 | +0.0182 | +0.0199 | -0.00165 | 0.00084 | 0.0443 | 0 and 0 | 0.0398, 894* | 0.0398, 890* | 0.0399, 893* | 0.0402, 914* | 0.0392, 919* and 921 | 0.0397, 892* | 0.0393, 885* |
| tknn20 | P20 | +0.0178 | +0.0188 | -0.00107 | 0.00075 | 0.0431 | 0 and 0 | 0.0399, 910* | 0.0399, 908* | 0.0399, 910* | 0.0403, 917* | 0.0394, 918* and 919 | 0.0397, 905* | 0.0391, 906* |
| tknn20 | R5 | +0.0171 | +0.0167 | +0.00043 | 0.00091 | 0.0348 | 0 and 0 | 0.0282, 860* | 0.0284, 862* | 0.0284, 862* | 0.0287, 878* | 0.0285, 885* and 886 | 0.0283, 860* | 0.0282, 859* |
| tknn20 | R10 | +0.0175 | +0.0170 | +0.00043 | 0.00074 | 0.0326 | 0 and 0 | 0.0282, 862* | 0.0284, 864* | 0.0285, 866* | 0.0288, 875* | 0.0286, 879* and 881 | 0.0284, 863* | 0.0281, 858* |
| tknn20 | R20 | +0.0174 | +0.0179 | -0.00055 | 0.00060 | 0.0319 | 0 and 0 | 0.0282, 872* | 0.0285, 871* | 0.0285, 871* | 0.0289, 887* | 0.0287, 898* and 898 | 0.0284, 871* | 0.0280, 864* |
| tknn20 | T5 | +0.0171 | +0.0167 | +0.00033 | 0.00082 | 0.0341 | 0 and 0 | 0.0282, 855* | 0.0284, 865* | 0.0284, 866* | 0.0288, 881* | 0.0286, 891* and 891 | 0.0283, 861* | 0.0282, 858* |
| tknn20 | T10 | +0.0173 | +0.0169 | +0.00041 | 0.00063 | 0.0317 | 0 and 0 | 0.0282, 867* | 0.0285, 876* | 0.0285, 877* | 0.0290, 899* | 0.0289, 907* and 908 | 0.0284, 872* | 0.0281, 869* |
| tknn20 | T20 | +0.0169 | +0.0174 | -0.00049 | 0.00057 | 0.0320 | 0 and 0 | 0.0282, 862* | 0.0285, 867* | 0.0285, 868* | 0.0292, 893* | 0.0292, 909* and 910 | 0.0284, 867* | 0.0279, 858* |
| tknn20 | Tb10 | +0.0174 | +0.0172 | +0.00021 | 0.00065 | 0.0327 | 0 and 0 | 0.0282, 870* | 0.0284, 864* | 0.0284, 863* | 0.0286, 882* | 0.0285, 884* and 886 | 0.0283, 862* | 0.0281, 865* |
| tknn20 | Tb20 | +0.0174 | +0.0173 | +0.00014 | 0.00054 | 0.0321 | 0 and 0 | 0.0282, 870* | 0.0284, 873* | 0.0284, 872* | 0.0284, 875* | 0.0285, 891* and 891 | 0.0283, 870* | 0.0279, 867* |
| tknn20 | N10 | +0.0169 | +0.0171 | -0.00024 | 0.00067 | 0.0326 | 0 and 0 | 0.0282, 870* | 0.0284, 878* | 0.0284, 879* | 0.0288, 894* | 0.0284, 900* and 900 | 0.0284, 875* | 0.0281, 872* |
| tknn20 | N20 | +0.0169 | +0.0169 | +0.00005 | 0.00059 | 0.0319 | 0 and 0 | 0.0282, 867* | 0.0284, 871* | 0.0284, 871* | 0.0286, 877* | 0.0280, 876* and 876 | 0.0283, 867* | 0.0279, 869* |
| tknn20 | IS | -0.0231 | +0.0172 | -0.04030 | 0.00043 | 0.0293 | 0 and 0 | 0.0282, 860* | 0.0283, 862* | 0.0283, 860* | 0.0289, 875* | 0.0282, 871* and 875 | 0.0282, 858* | 0.0282, 858* |

### Study A, D1_rho80, 200 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0073 | +0.0075 | -0.00020 | 0.00164 | 0.0828 | 0 and 0 | 0.0759, 921* | 0.0750, 917* | 0.0750, 915* | 0.0760, 936 | 0.0724, 932* and 936 | 0.0741, 916* | 0.0736, 914* |
| ridge | F10 | +0.0064 | +0.0076 | -0.00120 | 0.00180 | 0.0818 | 0 and 0 | 0.0731, 921* | 0.0732, 919* | 0.0732, 918* | 0.0750, 945 | 0.0713, 944 and 947 | 0.0726, 918* | 0.0713, 916* |
| ridge | F20 | +0.0035 | +0.0080 | -0.00455 | 0.00139 | 0.0777 | 0 and 0 | 0.0730, 934* | 0.0724, 928* | 0.0724, 927* | 0.0737, 939 | 0.0699, 943 and 945 | 0.0717, 927* | 0.0701, 927* |
| ridge | P5 | +0.0012 | +0.0017 | -0.00046 | 0.00117 | 0.1033 | 0 and 0 | 0.0967, 919* | 0.0942, 907* | 0.0942, 907* | 0.0940, 942 | 0.0890, 932* and 933 | 0.0918, 890* | 0.0929, 904* |
| ridge | P10 | +0.0001 | +0.0013 | -0.00120 | 0.00111 | 0.1029 | 0 and 0 | 0.0967, 921* | 0.0942, 911* | 0.0942, 910* | 0.0940, 940 | 0.0890, 935* and 937 | 0.0918, 895* | 0.0920, 904* |
| ridge | P20 | -0.0015 | +0.0012 | -0.00271 | 0.00108 | 0.1029 | 0 and 0 | 0.0967, 924* | 0.0942, 908* | 0.0942, 909* | 0.0940, 942 | 0.0890, 933* and 936 | 0.0918, 894* | 0.0912, 906* |
| ridge | R5 | +0.0054 | +0.0054 | +0.00004 | 0.00088 | 0.0730 | 0 and 0 | 0.0692, 932* | 0.0682, 924* | 0.0682, 921* | 0.0686, 948 | 0.0655, 942 and 947 | 0.0675, 917* | 0.0671, 912* |
| ridge | R10 | +0.0050 | +0.0058 | -0.00080 | 0.00088 | 0.0724 | 0 and 0 | 0.0692, 934* | 0.0682, 923* | 0.0681, 921* | 0.0685, 944 | 0.0653, 945 and 946 | 0.0675, 925* | 0.0670, 919* |
| ridge | R20 | +0.0037 | +0.0055 | -0.00187 | 0.00082 | 0.0720 | 0 and 0 | 0.0692, 936 | 0.0682, 927* | 0.0681, 922* | 0.0684, 943 | 0.0653, 946 and 946 | 0.0675, 926* | 0.0662, 921* |
| ridge | T5 | +0.0044 | +0.0047 | -0.00038 | 0.00080 | 0.0724 | 0 and 0 | 0.0692, 929* | 0.0682, 922* | 0.0682, 924* | 0.0687, 948 | 0.0655, 944 and 945 | 0.0675, 917* | 0.0671, 918* |
| ridge | T10 | +0.0027 | +0.0044 | -0.00163 | 0.00071 | 0.0716 | 0 and 0 | 0.0692, 931* | 0.0682, 922* | 0.0682, 920* | 0.0686, 944 | 0.0655, 944 and 946 | 0.0675, 921* | 0.0670, 922* |
| ridge | T20 | +0.0009 | +0.0041 | -0.00314 | 0.00065 | 0.0712 | 0 and 0 | 0.0693, 936 | 0.0682, 929* | 0.0682, 924* | 0.0685, 946 | 0.0654, 946 and 947 | 0.0675, 928* | 0.0663, 924* |
| ridge | Tb10 | +0.0046 | +0.0045 | +0.00012 | 0.00074 | 0.0719 | 0 and 0 | 0.0692, 935* | 0.0682, 926* | 0.0682, 926* | 0.0686, 948 | 0.0654, 947 and 948 | 0.0676, 924* | 0.0670, 927* |
| ridge | Tb20 | +0.0040 | +0.0041 | -0.00009 | 0.00070 | 0.0717 | 0 and 0 | 0.0692, 932* | 0.0682, 926* | 0.0682, 924* | 0.0686, 948 | 0.0654, 946 and 948 | 0.0676, 921* | 0.0663, 922* |
| ridge | N10 | +0.0058 | +0.0053 | +0.00054 | 0.00086 | 0.0728 | 0 and 0 | 0.0692, 932* | 0.0682, 923* | 0.0682, 922* | 0.0686, 947 | 0.0654, 942 and 945 | 0.0675, 921* | 0.0670, 917* |
| ridge | N20 | +0.0047 | +0.0046 | +0.00016 | 0.00073 | 0.0719 | 0 and 0 | 0.0692, 931* | 0.0682, 926* | 0.0682, 924* | 0.0686, 947 | 0.0654, 946 and 947 | 0.0675, 921* | 0.0662, 921* |
| ridge | IS | -0.0044 | +0.0042 | -0.00865 | 0.00061 | 0.0712 | 0 and 0 | 0.0693, 936 | 0.0682, 928* | 0.0682, 928* | 0.0685, 944 | 0.0654, 942 and 942 | 0.0676, 923* | 0.0676, 923* |
| tknn5 | F5 | +0.0127 | +0.0206 | -0.00792 | 0.00387 | 0.1158 | 0 and 0 | 0.0752, 806* | 0.0777, 808* | 0.0780, 811* | 0.0829, 869* | 0.0801, 868* and 869 | 0.0771, 807* | 0.0754, 798* |
| tknn5 | F10 | +0.0100 | +0.0189 | -0.00890 | 0.00319 | 0.0979 | 0 and 0 | 0.0729, 857* | 0.0765, 867* | 0.0769, 871* | 0.0839, 929* | 0.0801, 922* and 922 | 0.0764, 860* | 0.0728, 853* |
| tknn5 | F20 | -0.0005 | +0.0192 | -0.01976 | 0.00259 | 0.0894 | 0 and 0 | 0.0728, 884* | 0.0759, 894* | 0.0762, 895* | 0.0829, 935* | 0.0781, 923* and 926 | 0.0757, 893* | 0.0714, 877* |
| tknn5 | P5 | +0.0066 | +0.0201 | -0.01344 | 0.00393 | 0.1269 | 0 and 0 | 0.0958, 858* | 0.0962, 858* | 0.0966, 857* | 0.1013, 907* | 0.0957, 899* and 902 | 0.0951, 848* | 0.0937, 843* |
| tknn5 | P10 | -0.0008 | +0.0192 | -0.02000 | 0.00340 | 0.1234 | 0 and 0 | 0.0964, 870* | 0.0976, 876* | 0.0980, 877* | 0.1048, 924* | 0.0979, 915* and 916 | 0.0967, 865* | 0.0935, 859* |
| tknn5 | P20 | -0.0137 | +0.0204 | -0.03413 | 0.00299 | 0.1169 | 0 and 0 | 0.0967, 887* | 0.0979, 889* | 0.0983, 890* | 0.1040, 926* | 0.0971, 915* and 917 | 0.0966, 878* | 0.0923, 866* |
| tknn5 | R5 | +0.0125 | +0.0239 | -0.01141 | 0.00355 | 0.1061 | 0 and 0 | 0.0689, 794* | 0.0711, 802* | 0.0713, 804* | 0.0769, 873* | 0.0741, 868* and 874 | 0.0709, 804* | 0.0691, 792* |
| tknn5 | R10 | +0.0116 | +0.0269 | -0.01529 | 0.00282 | 0.0926 | 0 and 0 | 0.0688, 858* | 0.0713, 871* | 0.0715, 875* | 0.0776, 909* | 0.0748, 911* and 913 | 0.0712, 867* | 0.0682, 853* |
| tknn5 | R20 | +0.0028 | +0.0259 | -0.02307 | 0.00245 | 0.0873 | 0 and 0 | 0.0691, 861* | 0.0720, 879* | 0.0722, 878* | 0.0789, 928* | 0.0749, 921* and 923 | 0.0719, 880* | 0.0676, 857* |
| tknn5 | T5 | +0.0118 | +0.0228 | -0.01101 | 0.00316 | 0.0982 | 0 and 0 | 0.0688, 829* | 0.0714, 830* | 0.0716, 831* | 0.0782, 902* | 0.0750, 889* and 891 | 0.0713, 829* | 0.0692, 824* |
| tknn5 | T10 | +0.0007 | +0.0232 | -0.02250 | 0.00252 | 0.0872 | 0 and 0 | 0.0690, 868* | 0.0721, 877* | 0.0723, 879* | 0.0800, 927* | 0.0761, 919* and 927 | 0.0722, 876* | 0.0682, 860* |
| tknn5 | T20 | -0.0123 | +0.0214 | -0.03374 | 0.00235 | 0.0875 | 0 and 0 | 0.0693, 864* | 0.0732, 875* | 0.0734, 874* | 0.0821, 931* | 0.0776, 919* and 923 | 0.0735, 871* | 0.0671, 845* |
| tknn5 | Tb10 | +0.0134 | +0.0208 | -0.00748 | 0.00262 | 0.0902 | 0 and 0 | 0.0685, 850* | 0.0703, 852* | 0.0706, 855* | 0.0739, 907* | 0.0719, 906* and 908 | 0.0701, 853* | 0.0679, 846* |
| tknn5 | Tb20 | +0.0125 | +0.0191 | -0.00660 | 0.00210 | 0.0822 | 0 and 0 | 0.0687, 893* | 0.0699, 887* | 0.0702, 887* | 0.0738, 934* | 0.0711, 928* and 930 | 0.0694, 884* | 0.0672, 874* |
| tknn5 | N10 | +0.0244 | +0.0265 | -0.00207 | 0.00276 | 0.0939 | 0 and 0 | 0.0687, 831* | 0.0708, 847* | 0.0711, 847* | 0.0740, 890* | 0.0706, 885* and 887 | 0.0706, 848* | 0.0685, 836* |
| tknn5 | N20 | +0.0167 | +0.0227 | -0.00602 | 0.00239 | 0.0919 | 0 and 0 | 0.0687, 859* | 0.0695, 858* | 0.0697, 855* | 0.0704, 884* | 0.0697, 886* and 889 | 0.0688, 846* | 0.0670, 847* |
| tknn5 | IS | -0.0490 | +0.0271 | -0.07607 | 0.00214 | 0.0882 | 0 and 0 | 0.0697, 825* | 0.0785, 864* | 0.0796, 868* | 0.0822, 894* | 0.0778, 884* and 885 | 0.0778, 857* | 0.0778, 857* |
| tknn20 | F5 | +0.0123 | +0.0158 | -0.00354 | 0.00207 | 0.0875 | 0 and 0 | 0.0758, 902* | 0.0752, 900* | 0.0752, 904* | 0.0765, 920* | 0.0731, 924* and 930 | 0.0743, 896* | 0.0738, 894* |
| tknn20 | F10 | +0.0112 | +0.0159 | -0.00464 | 0.00200 | 0.0838 | 0 and 0 | 0.0729, 909* | 0.0732, 911* | 0.0733, 910* | 0.0751, 939 | 0.0716, 935* and 941 | 0.0727, 911* | 0.0712, 901* |
| tknn20 | F20 | +0.0053 | +0.0164 | -0.01113 | 0.00158 | 0.0790 | 0 and 0 | 0.0729, 935* | 0.0726, 924* | 0.0726, 921* | 0.0738, 942 | 0.0702, 949 and 949 | 0.0719, 925* | 0.0701, 916* |
| tknn20 | P5 | +0.0057 | +0.0140 | -0.00833 | 0.00188 | 0.1082 | 0 and 0 | 0.0965, 910* | 0.0942, 899* | 0.0943, 897* | 0.0942, 922* | 0.0891, 916* and 923 | 0.0918, 882* | 0.0927, 894* |
| tknn20 | P10 | +0.0026 | +0.0129 | -0.01031 | 0.00176 | 0.1061 | 0 and 0 | 0.0966, 919* | 0.0944, 912* | 0.0944, 907* | 0.0941, 932* | 0.0893, 926* and 931 | 0.0920, 899* | 0.0920, 904* |
| tknn20 | P20 | -0.0028 | +0.0123 | -0.01505 | 0.00172 | 0.1050 | 0 and 0 | 0.0967, 920* | 0.0945, 908* | 0.0945, 908* | 0.0938, 935* | 0.0892, 930* and 930 | 0.0921, 894* | 0.0914, 905* |
| tknn20 | R5 | +0.0127 | +0.0181 | -0.00549 | 0.00157 | 0.0790 | 0 and 0 | 0.0691, 903* | 0.0685, 901* | 0.0685, 900* | 0.0695, 921* | 0.0665, 922* and 924 | 0.0680, 896* | 0.0674, 896* |
| tknn20 | R10 | +0.0106 | +0.0180 | -0.00737 | 0.00149 | 0.0778 | 0 and 0 | 0.0691, 914* | 0.0683, 902* | 0.0683, 903* | 0.0692, 924* | 0.0663, 923* and 926 | 0.0677, 902* | 0.0670, 897* |
| tknn20 | R20 | +0.0064 | +0.0180 | -0.01155 | 0.00132 | 0.0750 | 0 and 0 | 0.0691, 926* | 0.0683, 913* | 0.0683, 916* | 0.0688, 932* | 0.0659, 937 and 940 | 0.0678, 917* | 0.0663, 912* |
| tknn20 | T5 | +0.0112 | +0.0172 | -0.00601 | 0.00153 | 0.0783 | 0 and 0 | 0.0690, 914* | 0.0684, 909* | 0.0684, 908* | 0.0692, 929* | 0.0665, 923* and 925 | 0.0677, 905* | 0.0672, 904* |
| tknn20 | T10 | +0.0037 | +0.0148 | -0.01118 | 0.00144 | 0.0786 | 0 and 0 | 0.0691, 918* | 0.0684, 905* | 0.0684, 903* | 0.0695, 927* | 0.0670, 924* and 928 | 0.0678, 901* | 0.0670, 903* |
| tknn20 | T20 | -0.0042 | +0.0148 | -0.01894 | 0.00130 | 0.0748 | 0 and 0 | 0.0692, 918* | 0.0685, 914* | 0.0685, 917* | 0.0704, 937 | 0.0675, 935* and 936 | 0.0680, 910* | 0.0664, 908* |
| tknn20 | Tb10 | +0.0125 | +0.0149 | -0.00238 | 0.00140 | 0.0786 | 0 and 0 | 0.0690, 912* | 0.0683, 902* | 0.0683, 902* | 0.0685, 917* | 0.0659, 921* and 922 | 0.0677, 901* | 0.0669, 897* |
| tknn20 | Tb20 | +0.0089 | +0.0123 | -0.00335 | 0.00133 | 0.0777 | 0 and 0 | 0.0690, 913* | 0.0682, 903* | 0.0682, 903* | 0.0682, 927* | 0.0659, 924* and 927 | 0.0676, 904* | 0.0663, 901* |
| tknn20 | N10 | +0.0149 | +0.0165 | -0.00160 | 0.00153 | 0.0791 | 0 and 0 | 0.0690, 907* | 0.0683, 905* | 0.0682, 901* | 0.0692, 922* | 0.0655, 924* and 927 | 0.0676, 894* | 0.0671, 897* |
| tknn20 | N20 | +0.0130 | +0.0149 | -0.00187 | 0.00140 | 0.0794 | 0 and 0 | 0.0690, 904* | 0.0681, 908* | 0.0681, 906* | 0.0677, 916* | 0.0655, 915* and 917 | 0.0674, 897* | 0.0661, 897* |
| tknn20 | IS | -0.0250 | +0.0196 | -0.04455 | 0.00118 | 0.0736 | 0 and 0 | 0.0696, 915* | 0.0688, 912* | 0.0687, 910* | 0.0702, 935* | 0.0670, 925* and 927 | 0.0682, 908* | 0.0682, 908* |

### Study A, D1_rho80, 500 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0043 | +0.0050 | -0.00066 | 0.00054 | 0.0490 | 0 and 0 | 0.0482, 940 | 0.0478, 932* | 0.0478, 931* | 0.0479, 939 | 0.0463, 944 and 944 | 0.0476, 934* | 0.0475, 936 |
| ridge | F10 | +0.0044 | +0.0059 | -0.00146 | 0.00056 | 0.0477 | 0 and 0 | 0.0463, 931* | 0.0461, 929* | 0.0461, 931* | 0.0463, 943 | 0.0448, 944 and 946 | 0.0460, 934* | 0.0454, 925* |
| ridge | F20 | +0.0042 | +0.0058 | -0.00156 | 0.00052 | 0.0467 | 0 and 0 | 0.0459, 930* | 0.0456, 935* | 0.0456, 935* | 0.0458, 945 | 0.0443, 943 and 944 | 0.0454, 936 | 0.0449, 925* |
| ridge | P5 | +0.0034 | +0.0030 | +0.00039 | 0.00042 | 0.0616 | 0 and 0 | 0.0621, 944 | 0.0613, 939 | 0.0613, 940 | 0.0614, 953 | 0.0588, 954 and 956 | 0.0610, 938 | 0.0606, 938 |
| ridge | P10 | +0.0031 | +0.0029 | +0.00016 | 0.00040 | 0.0616 | 0 and 0 | 0.0621, 945 | 0.0613, 941 | 0.0613, 941 | 0.0614, 953 | 0.0588, 956 and 958 | 0.0610, 937 | 0.0607, 938 |
| ridge | P20 | +0.0026 | +0.0029 | -0.00034 | 0.00039 | 0.0615 | 0 and 0 | 0.0621, 945 | 0.0613, 941 | 0.0613, 938 | 0.0614, 952 | 0.0588, 957 and 959 | 0.0610, 938 | 0.0599, 938 |
| ridge | R5 | +0.0025 | +0.0022 | +0.00032 | 0.00031 | 0.0451 | 0 and 0 | 0.0440, 940 | 0.0436, 936 | 0.0436, 935* | 0.0436, 945 | 0.0422, 949 and 950 | 0.0435, 938 | 0.0432, 934* |
| ridge | R10 | +0.0025 | +0.0023 | +0.00020 | 0.00031 | 0.0451 | 0 and 0 | 0.0440, 941 | 0.0436, 940 | 0.0436, 940 | 0.0436, 944 | 0.0422, 948 and 949 | 0.0435, 939 | 0.0431, 933* |
| ridge | R20 | +0.0022 | +0.0022 | +0.00005 | 0.00030 | 0.0450 | 0 and 0 | 0.0440, 940 | 0.0436, 942 | 0.0436, 941 | 0.0436, 948 | 0.0422, 949 and 952 | 0.0435, 939 | 0.0430, 934* |
| ridge | T5 | +0.0022 | +0.0019 | +0.00032 | 0.00028 | 0.0449 | 0 and 0 | 0.0440, 945 | 0.0436, 939 | 0.0436, 938 | 0.0436, 951 | 0.0422, 951 and 952 | 0.0435, 939 | 0.0432, 937 |
| ridge | T10 | +0.0018 | +0.0017 | +0.00012 | 0.00026 | 0.0447 | 0 and 0 | 0.0440, 948 | 0.0436, 943 | 0.0436, 943 | 0.0436, 946 | 0.0422, 951 and 952 | 0.0435, 945 | 0.0431, 942 |
| ridge | T20 | +0.0014 | +0.0016 | -0.00012 | 0.00025 | 0.0447 | 0 and 0 | 0.0440, 946 | 0.0436, 943 | 0.0436, 942 | 0.0436, 950 | 0.0422, 953 and 955 | 0.0435, 945 | 0.0430, 938 |
| ridge | Tb10 | +0.0020 | +0.0017 | +0.00032 | 0.00026 | 0.0447 | 0 and 0 | 0.0440, 948 | 0.0436, 942 | 0.0436, 942 | 0.0436, 947 | 0.0422, 950 and 953 | 0.0435, 942 | 0.0431, 939 |
| ridge | Tb20 | +0.0020 | +0.0016 | +0.00032 | 0.00025 | 0.0447 | 0 and 0 | 0.0440, 942 | 0.0436, 943 | 0.0436, 944 | 0.0436, 947 | 0.0422, 952 and 954 | 0.0435, 942 | 0.0430, 938 |
| ridge | N10 | +0.0025 | +0.0021 | +0.00034 | 0.00031 | 0.0451 | 0 and 0 | 0.0440, 940 | 0.0436, 937 | 0.0436, 938 | 0.0436, 951 | 0.0422, 951 and 951 | 0.0435, 935* | 0.0431, 934* |
| ridge | N20 | +0.0020 | +0.0018 | +0.00023 | 0.00027 | 0.0448 | 0 and 0 | 0.0440, 941 | 0.0436, 936 | 0.0436, 936 | 0.0436, 949 | 0.0422, 954 and 954 | 0.0435, 945 | 0.0430, 937 |
| ridge | IS | -0.0017 | +0.0015 | -0.00322 | 0.00024 | 0.0446 | 0 and 0 | 0.0440, 943 | 0.0436, 945 | 0.0436, 945 | 0.0436, 952 | 0.0422, 956 and 959 | 0.0435, 936 | 0.0435, 936 |
| tknn5 | F5 | +0.0207 | +0.0266 | -0.00595 | 0.00333 | 0.0872 | 0 and 0 | 0.0476, 702* | 0.0503, 734* | 0.0505, 734* | 0.0544, 788* | 0.0547, 804* and 806 | 0.0506, 735* | 0.0489, 711* |
| tknn5 | F10 | +0.0236 | +0.0263 | -0.00265 | 0.00253 | 0.0708 | 0 and 0 | 0.0460, 763* | 0.0493, 806* | 0.0495, 809* | 0.0541, 870* | 0.0546, 888* and 890 | 0.0496, 808* | 0.0471, 773* |
| tknn5 | F20 | +0.0137 | +0.0253 | -0.01152 | 0.00203 | 0.0619 | 0 and 0 | 0.0458, 855* | 0.0491, 879* | 0.0493, 879* | 0.0549, 927* | 0.0540, 932* and 935 | 0.0494, 879* | 0.0460, 859* |
| tknn5 | P5 | +0.0207 | +0.0282 | -0.00756 | 0.00348 | 0.0977 | 0 and 0 | 0.0615, 763* | 0.0641, 792* | 0.0643, 792* | 0.0690, 848* | 0.0675, 853* and 860 | 0.0639, 790* | 0.0623, 777* |
| tknn5 | P10 | +0.0142 | +0.0289 | -0.01471 | 0.00274 | 0.0846 | 0 and 0 | 0.0616, 842* | 0.0648, 862* | 0.0651, 864* | 0.0705, 915* | 0.0686, 913* and 917 | 0.0646, 861* | 0.0619, 848* |
| tknn5 | P20 | +0.0072 | +0.0268 | -0.01961 | 0.00238 | 0.0777 | 0 and 0 | 0.0621, 873* | 0.0655, 895* | 0.0657, 896* | 0.0716, 932* | 0.0683, 927* and 929 | 0.0651, 891* | 0.0613, 869* |
| tknn5 | R5 | +0.0178 | +0.0253 | -0.00756 | 0.00329 | 0.0833 | 0 and 0 | 0.0434, 700* | 0.0462, 720* | 0.0463, 721* | 0.0506, 789* | 0.0514, 799* and 800 | 0.0466, 723* | 0.0451, 710* |
| tknn5 | R10 | +0.0195 | +0.0277 | -0.00824 | 0.00267 | 0.0732 | 0 and 0 | 0.0436, 721* | 0.0469, 761* | 0.0470, 763* | 0.0518, 836* | 0.0528, 857* and 859 | 0.0472, 764* | 0.0448, 741* |
| tknn5 | R20 | +0.0143 | +0.0276 | -0.01328 | 0.00201 | 0.0620 | 0 and 0 | 0.0438, 826* | 0.0473, 862* | 0.0475, 867* | 0.0531, 911* | 0.0527, 920* and 921 | 0.0477, 866* | 0.0443, 834* |
| tknn5 | T5 | +0.0183 | +0.0250 | -0.00671 | 0.00288 | 0.0777 | 0 and 0 | 0.0435, 720* | 0.0465, 750* | 0.0466, 752* | 0.0512, 812* | 0.0520, 824* and 828 | 0.0469, 752* | 0.0453, 736* |
| tknn5 | T10 | +0.0166 | +0.0248 | -0.00823 | 0.00213 | 0.0650 | 0 and 0 | 0.0439, 801* | 0.0476, 838* | 0.0478, 839* | 0.0535, 902* | 0.0533, 909* and 911 | 0.0482, 843* | 0.0451, 815* |
| tknn5 | T20 | +0.0050 | +0.0249 | -0.01996 | 0.00164 | 0.0577 | 0 and 0 | 0.0439, 864* | 0.0480, 897* | 0.0481, 900* | 0.0536, 935* | 0.0520, 941 and 943 | 0.0485, 902* | 0.0443, 872* |
| tknn5 | Tb10 | +0.0227 | +0.0255 | -0.00279 | 0.00208 | 0.0672 | 0 and 0 | 0.0437, 774* | 0.0466, 803* | 0.0468, 803* | 0.0511, 854* | 0.0516, 867* and 868 | 0.0468, 808* | 0.0448, 787* |
| tknn5 | Tb20 | +0.0205 | +0.0226 | -0.00219 | 0.00166 | 0.0588 | 0 and 0 | 0.0437, 835* | 0.0462, 851* | 0.0463, 851* | 0.0491, 890* | 0.0491, 900* and 901 | 0.0461, 850* | 0.0440, 834* |
| tknn5 | N10 | +0.0224 | +0.0265 | -0.00420 | 0.00229 | 0.0676 | 0 and 0 | 0.0436, 774* | 0.0465, 800* | 0.0466, 802* | 0.0510, 850* | 0.0504, 866* and 867 | 0.0467, 801* | 0.0447, 784* |
| tknn5 | N20 | +0.0231 | +0.0265 | -0.00334 | 0.00171 | 0.0588 | 0 and 0 | 0.0437, 820* | 0.0464, 839* | 0.0466, 839* | 0.0481, 867* | 0.0475, 872* and 875 | 0.0464, 841* | 0.0441, 826* |
| tknn5 | IS | -0.0499 | +0.0272 | -0.07710 | 0.00132 | 0.0540 | 0 and 0 | 0.0445, 756* | 0.0512, 832* | 0.0517, 834* | 0.0527, 852* | 0.0508, 848* and 850 | 0.0508, 832* | 0.0508, 832* |
| tknn20 | F5 | +0.0149 | +0.0171 | -0.00223 | 0.00127 | 0.0554 | 0 and 0 | 0.0480, 893* | 0.0481, 893* | 0.0481, 893* | 0.0487, 911* | 0.0474, 911* and 915 | 0.0479, 891* | 0.0476, 891* |
| tknn20 | F10 | +0.0150 | +0.0182 | -0.00318 | 0.00105 | 0.0519 | 0 and 0 | 0.0461, 897* | 0.0463, 900* | 0.0464, 901* | 0.0471, 912* | 0.0459, 916* and 918 | 0.0462, 899* | 0.0455, 889* |
| tknn20 | F20 | +0.0124 | +0.0178 | -0.00541 | 0.00092 | 0.0496 | 0 and 0 | 0.0457, 906* | 0.0459, 909* | 0.0459, 908* | 0.0465, 930* | 0.0454, 934* and 938 | 0.0457, 906* | 0.0449, 903* |
| tknn20 | P5 | +0.0149 | +0.0173 | -0.00238 | 0.00141 | 0.0688 | 0 and 0 | 0.0619, 912* | 0.0614, 909* | 0.0615, 910* | 0.0618, 929* | 0.0595, 929* and 931 | 0.0612, 912* | 0.0607, 910* |
| tknn20 | P10 | +0.0134 | +0.0172 | -0.00389 | 0.00126 | 0.0681 | 0 and 0 | 0.0618, 918* | 0.0615, 910* | 0.0615, 912* | 0.0620, 933* | 0.0597, 924* and 925 | 0.0612, 911* | 0.0606, 911* |
| tknn20 | P20 | +0.0094 | +0.0174 | -0.00792 | 0.00105 | 0.0644 | 0 and 0 | 0.0620, 937 | 0.0615, 930* | 0.0615, 928* | 0.0616, 939 | 0.0592, 941 and 943 | 0.0611, 927* | 0.0599, 923* |
| tknn20 | R5 | +0.0145 | +0.0169 | -0.00241 | 0.00117 | 0.0525 | 0 and 0 | 0.0438, 887* | 0.0440, 887* | 0.0440, 887* | 0.0446, 904* | 0.0436, 905* and 907 | 0.0439, 884* | 0.0435, 880* |
| tknn20 | R10 | +0.0148 | +0.0172 | -0.00240 | 0.00100 | 0.0502 | 0 and 0 | 0.0439, 903* | 0.0439, 903* | 0.0440, 903* | 0.0445, 916* | 0.0435, 922* and 924 | 0.0438, 900* | 0.0432, 903* |
| tknn20 | R20 | +0.0132 | +0.0168 | -0.00360 | 0.00090 | 0.0487 | 0 and 0 | 0.0438, 911* | 0.0440, 916* | 0.0440, 919* | 0.0445, 922* | 0.0436, 933* and 935 | 0.0439, 911* | 0.0431, 905* |
| tknn20 | T5 | +0.0151 | +0.0170 | -0.00185 | 0.00111 | 0.0523 | 0 and 0 | 0.0439, 881* | 0.0440, 882* | 0.0440, 882* | 0.0446, 904* | 0.0437, 908* and 911 | 0.0438, 881* | 0.0435, 876* |
| tknn20 | T10 | +0.0134 | +0.0161 | -0.00270 | 0.00092 | 0.0504 | 0 and 0 | 0.0439, 900* | 0.0439, 899* | 0.0440, 903* | 0.0444, 907* | 0.0439, 913* and 915 | 0.0438, 896* | 0.0432, 897* |
| tknn20 | T20 | +0.0079 | +0.0145 | -0.00657 | 0.00089 | 0.0496 | 0 and 0 | 0.0439, 912* | 0.0439, 917* | 0.0440, 917* | 0.0450, 928* | 0.0444, 935* and 938 | 0.0439, 916* | 0.0431, 909* |
| tknn20 | Tb10 | +0.0157 | +0.0167 | -0.00099 | 0.00096 | 0.0500 | 0 and 0 | 0.0438, 901* | 0.0440, 896* | 0.0440, 897* | 0.0442, 904* | 0.0433, 913* and 914 | 0.0439, 896* | 0.0432, 898* |
| tknn20 | Tb20 | +0.0136 | +0.0152 | -0.00156 | 0.00084 | 0.0489 | 0 and 0 | 0.0438, 910* | 0.0439, 909* | 0.0439, 910* | 0.0438, 920* | 0.0432, 926* and 927 | 0.0438, 906* | 0.0431, 904* |
| tknn20 | N10 | +0.0157 | +0.0158 | -0.00009 | 0.00098 | 0.0511 | 0 and 0 | 0.0438, 895* | 0.0438, 892* | 0.0438, 893* | 0.0440, 909* | 0.0427, 906* and 908 | 0.0437, 895* | 0.0431, 884* |
| tknn20 | N20 | +0.0153 | +0.0152 | +0.00009 | 0.00087 | 0.0491 | 0 and 0 | 0.0438, 909* | 0.0438, 908* | 0.0438, 909* | 0.0441, 911* | 0.0425, 912* and 914 | 0.0437, 905* | 0.0430, 897* |
| tknn20 | IS | -0.0255 | +0.0180 | -0.04356 | 0.00072 | 0.0462 | 0 and 0 | 0.0442, 901* | 0.0441, 895* | 0.0441, 895* | 0.0450, 910* | 0.0436, 911* and 912 | 0.0440, 896* | 0.0440, 896* |

### Study A, D1_rho80, 1000 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0020 | +0.0018 | +0.00023 | 0.00026 | 0.0350 | 0 and 0 | 0.0342, 942 | 0.0340, 942 | 0.0340, 943 | 0.0339, 953 | 0.0332, 955 and 956 | 0.0339, 942 | 0.0339, 944 |
| ridge | F10 | +0.0023 | +0.0020 | +0.00028 | 0.00026 | 0.0334 | 0 and 0 | 0.0328, 948 | 0.0327, 943 | 0.0327, 943 | 0.0325, 948 | 0.0320, 949 and 951 | 0.0326, 946 | 0.0325, 940 |
| ridge | F20 | +0.0028 | +0.0026 | +0.00014 | 0.00027 | 0.0327 | 0 and 0 | 0.0321, 949 | 0.0320, 945 | 0.0320, 944 | 0.0320, 954 | 0.0314, 954 and 954 | 0.0319, 943 | 0.0315, 943 |
| ridge | P5 | +0.0015 | +0.0012 | +0.00025 | 0.00021 | 0.0443 | 0 and 0 | 0.0440, 942 | 0.0436, 947 | 0.0436, 947 | 0.0436, 948 | 0.0423, 959 and 959 | 0.0435, 947 | 0.0432, 945 |
| ridge | P10 | +0.0014 | +0.0012 | +0.00021 | 0.00020 | 0.0443 | 0 and 0 | 0.0440, 941 | 0.0436, 948 | 0.0436, 947 | 0.0436, 950 | 0.0423, 957 and 959 | 0.0435, 946 | 0.0431, 939 |
| ridge | P20 | +0.0013 | +0.0012 | +0.00010 | 0.00020 | 0.0443 | 0 and 0 | 0.0440, 946 | 0.0436, 947 | 0.0436, 946 | 0.0436, 949 | 0.0423, 956 and 958 | 0.0435, 949 | 0.0430, 938 |
| ridge | R5 | +0.0011 | +0.0011 | -0.00001 | 0.00016 | 0.0316 | 0 and 0 | 0.0312, 953 | 0.0310, 950 | 0.0310, 952 | 0.0309, 955 | 0.0303, 956 and 956 | 0.0309, 950 | 0.0309, 950 |
| ridge | R10 | +0.0013 | +0.0012 | +0.00005 | 0.00016 | 0.0317 | 0 and 0 | 0.0312, 951 | 0.0310, 950 | 0.0310, 949 | 0.0309, 957 | 0.0303, 955 and 956 | 0.0309, 948 | 0.0307, 947 |
| ridge | R20 | +0.0012 | +0.0012 | -0.00002 | 0.00015 | 0.0316 | 0 and 0 | 0.0312, 952 | 0.0310, 950 | 0.0310, 950 | 0.0309, 956 | 0.0303, 958 and 958 | 0.0309, 951 | 0.0306, 944 |
| ridge | T5 | +0.0009 | +0.0010 | -0.00003 | 0.00015 | 0.0315 | 0 and 0 | 0.0312, 955 | 0.0310, 950 | 0.0310, 951 | 0.0309, 957 | 0.0303, 960 and 962 | 0.0309, 950 | 0.0309, 951 |
| ridge | T10 | +0.0008 | +0.0009 | -0.00008 | 0.00013 | 0.0315 | 0 and 0 | 0.0312, 954 | 0.0310, 952 | 0.0310, 952 | 0.0309, 957 | 0.0303, 959 and 960 | 0.0309, 952 | 0.0307, 949 |
| ridge | T20 | +0.0007 | +0.0008 | -0.00017 | 0.00013 | 0.0315 | 0 and 0 | 0.0312, 954 | 0.0310, 953 | 0.0310, 952 | 0.0309, 957 | 0.0303, 959 and 960 | 0.0309, 952 | 0.0306, 950 |
| ridge | Tb10 | +0.0009 | +0.0009 | +0.00000 | 0.00013 | 0.0315 | 0 and 0 | 0.0312, 954 | 0.0310, 952 | 0.0310, 952 | 0.0309, 954 | 0.0303, 958 and 961 | 0.0309, 952 | 0.0307, 949 |
| ridge | Tb20 | +0.0008 | +0.0008 | -0.00001 | 0.00013 | 0.0315 | 0 and 0 | 0.0312, 956 | 0.0310, 953 | 0.0310, 952 | 0.0309, 957 | 0.0303, 958 and 960 | 0.0309, 953 | 0.0306, 950 |
| ridge | N10 | +0.0011 | +0.0011 | +0.00002 | 0.00016 | 0.0315 | 0 and 0 | 0.0312, 955 | 0.0310, 951 | 0.0310, 951 | 0.0309, 955 | 0.0303, 958 and 958 | 0.0309, 951 | 0.0307, 948 |
| ridge | N20 | +0.0009 | +0.0009 | +0.00004 | 0.00014 | 0.0315 | 0 and 0 | 0.0312, 954 | 0.0310, 952 | 0.0310, 952 | 0.0309, 955 | 0.0303, 957 and 957 | 0.0309, 951 | 0.0306, 946 |
| ridge | IS | -0.0010 | +0.0008 | -0.00183 | 0.00012 | 0.0314 | 0 and 0 | 0.0312, 955 | 0.0310, 952 | 0.0310, 952 | 0.0309, 956 | 0.0303, 958 and 959 | 0.0309, 952 | 0.0309, 952 |
| tknn5 | F5 | +0.0242 | +0.0242 | +0.00007 | 0.00328 | 0.0811 | 0 and 0 | 0.0339, 591* | 0.0366, 622* | 0.0367, 620* | 0.0402, 667* | 0.0422, 707* and 710 | 0.0371, 625* | 0.0356, 612* |
| tknn5 | F10 | +0.0217 | +0.0249 | -0.00316 | 0.00247 | 0.0617 | 0 and 0 | 0.0325, 679* | 0.0357, 712* | 0.0357, 712* | 0.0400, 790* | 0.0422, 825* and 826 | 0.0363, 726* | 0.0338, 693* |
| tknn5 | F20 | +0.0217 | +0.0247 | -0.00305 | 0.00180 | 0.0518 | 0 and 0 | 0.0320, 746* | 0.0355, 794* | 0.0356, 800* | 0.0404, 866* | 0.0421, 883* and 884 | 0.0362, 805* | 0.0331, 763* |
| tknn5 | P5 | +0.0212 | +0.0233 | -0.00208 | 0.00342 | 0.0872 | 0 and 0 | 0.0437, 685* | 0.0462, 713* | 0.0463, 717* | 0.0502, 755* | 0.0512, 774* and 779 | 0.0466, 719* | 0.0452, 697* |
| tknn5 | P10 | +0.0212 | +0.0274 | -0.00621 | 0.00251 | 0.0709 | 0 and 0 | 0.0437, 749* | 0.0469, 777* | 0.0470, 776* | 0.0518, 846* | 0.0528, 866* and 868 | 0.0473, 780* | 0.0449, 755* |
| tknn5 | P20 | +0.0178 | +0.0273 | -0.00947 | 0.00198 | 0.0609 | 0 and 0 | 0.0438, 803* | 0.0472, 846* | 0.0474, 848* | 0.0529, 896* | 0.0525, 907* and 908 | 0.0476, 849* | 0.0442, 810* |
| tknn5 | R5 | +0.0204 | +0.0210 | -0.00062 | 0.00307 | 0.0756 | 0 and 0 | 0.0309, 567* | 0.0335, 595* | 0.0336, 597* | 0.0374, 669* | 0.0397, 706* and 708 | 0.0341, 610* | 0.0326, 586* |
| tknn5 | R10 | +0.0224 | +0.0252 | -0.00276 | 0.00249 | 0.0617 | 0 and 0 | 0.0310, 649* | 0.0342, 692* | 0.0343, 694* | 0.0386, 774* | 0.0411, 819* and 824 | 0.0349, 700* | 0.0328, 675* |
| tknn5 | R20 | +0.0206 | +0.0275 | -0.00697 | 0.00183 | 0.0517 | 0 and 0 | 0.0310, 717* | 0.0345, 778* | 0.0346, 778* | 0.0395, 857* | 0.0413, 881* and 881 | 0.0352, 789* | 0.0321, 732* |
| tknn5 | T5 | +0.0210 | +0.0217 | -0.00073 | 0.00277 | 0.0691 | 0 and 0 | 0.0308, 609* | 0.0337, 650* | 0.0338, 649* | 0.0379, 707* | 0.0403, 742* and 746 | 0.0344, 647* | 0.0327, 634* |
| tknn5 | T10 | +0.0212 | +0.0237 | -0.00249 | 0.00194 | 0.0537 | 0 and 0 | 0.0311, 712* | 0.0346, 763* | 0.0347, 767* | 0.0395, 841* | 0.0413, 869* and 869 | 0.0354, 780* | 0.0329, 736* |
| tknn5 | T20 | +0.0152 | +0.0257 | -0.01049 | 0.00147 | 0.0452 | 0 and 0 | 0.0311, 781* | 0.0349, 841* | 0.0350, 843* | 0.0401, 912* | 0.0399, 923* and 925 | 0.0357, 849* | 0.0321, 798* |
| tknn5 | Tb10 | +0.0246 | +0.0248 | -0.00018 | 0.00195 | 0.0546 | 0 and 0 | 0.0310, 686* | 0.0340, 732* | 0.0341, 734* | 0.0385, 806* | 0.0405, 838* and 841 | 0.0345, 740* | 0.0327, 714* |
| tknn5 | Tb20 | +0.0236 | +0.0240 | -0.00040 | 0.00148 | 0.0458 | 0 and 0 | 0.0310, 769* | 0.0341, 816* | 0.0342, 816* | 0.0383, 862* | 0.0390, 881* and 882 | 0.0345, 820* | 0.0321, 784* |
| tknn5 | N10 | +0.0241 | +0.0232 | +0.00086 | 0.00213 | 0.0562 | 0 and 0 | 0.0309, 683* | 0.0340, 721* | 0.0341, 721* | 0.0385, 794* | 0.0401, 829* and 831 | 0.0346, 729* | 0.0327, 704* |
| tknn5 | N20 | +0.0249 | +0.0236 | +0.00130 | 0.00148 | 0.0448 | 0 and 0 | 0.0310, 759* | 0.0340, 803* | 0.0341, 804* | 0.0381, 871* | 0.0376, 872* and 873 | 0.0344, 806* | 0.0320, 777* |
| tknn5 | IS | -0.0496 | +0.0259 | -0.07547 | 0.00094 | 0.0382 | 0 and 0 | 0.0314, 616* | 0.0366, 702* | 0.0369, 710* | 0.0375, 740* | 0.0366, 736* and 736 | 0.0364, 695* | 0.0364, 695* |
| tknn20 | F5 | +0.0165 | +0.0168 | -0.00034 | 0.00112 | 0.0420 | 0 and 0 | 0.0341, 862* | 0.0343, 860* | 0.0343, 860* | 0.0347, 882* | 0.0344, 882* and 882 | 0.0342, 859* | 0.0341, 856* |
| tknn20 | F10 | +0.0150 | +0.0165 | -0.00141 | 0.00089 | 0.0372 | 0 and 0 | 0.0327, 887* | 0.0329, 885* | 0.0329, 885* | 0.0333, 899* | 0.0331, 908* and 908 | 0.0328, 883* | 0.0325, 882* |
| tknn20 | F20 | +0.0153 | +0.0167 | -0.00136 | 0.00076 | 0.0364 | 0 and 0 | 0.0320, 888* | 0.0324, 893* | 0.0324, 896* | 0.0329, 897* | 0.0327, 907* and 908 | 0.0323, 887* | 0.0317, 881* |
| tknn20 | P5 | +0.0149 | +0.0183 | -0.00343 | 0.00122 | 0.0518 | 0 and 0 | 0.0439, 890* | 0.0439, 888* | 0.0439, 889* | 0.0444, 902* | 0.0435, 913* and 915 | 0.0438, 891* | 0.0434, 887* |
| tknn20 | P10 | +0.0145 | +0.0183 | -0.00377 | 0.00099 | 0.0482 | 0 and 0 | 0.0439, 910* | 0.0439, 909* | 0.0439, 908* | 0.0445, 925* | 0.0437, 929* and 931 | 0.0438, 913* | 0.0432, 904* |
| tknn20 | P20 | +0.0134 | +0.0173 | -0.00390 | 0.00087 | 0.0472 | 0 and 0 | 0.0439, 920* | 0.0440, 921* | 0.0440, 922* | 0.0445, 936 | 0.0437, 938 and 939 | 0.0439, 915* | 0.0431, 916* |
| tknn20 | R5 | +0.0159 | +0.0181 | -0.00219 | 0.00106 | 0.0397 | 0 and 0 | 0.0310, 851* | 0.0313, 854* | 0.0313, 855* | 0.0319, 869* | 0.0318, 883* and 884 | 0.0312, 853* | 0.0311, 852* |
| tknn20 | R10 | +0.0160 | +0.0175 | -0.00151 | 0.00086 | 0.0361 | 0 and 0 | 0.0311, 862* | 0.0314, 865* | 0.0314, 865* | 0.0320, 888* | 0.0319, 897* and 900 | 0.0313, 864* | 0.0309, 862* |
| tknn20 | R20 | +0.0148 | +0.0179 | -0.00315 | 0.00071 | 0.0340 | 0 and 0 | 0.0311, 901* | 0.0314, 905* | 0.0314, 904* | 0.0319, 914* | 0.0318, 920* and 920 | 0.0313, 904* | 0.0307, 900* |
| tknn20 | T5 | +0.0153 | +0.0173 | -0.00203 | 0.00093 | 0.0380 | 0 and 0 | 0.0310, 866* | 0.0313, 873* | 0.0313, 874* | 0.0319, 885* | 0.0318, 893* and 895 | 0.0312, 872* | 0.0311, 867* |
| tknn20 | T10 | +0.0144 | +0.0168 | -0.00237 | 0.00074 | 0.0352 | 0 and 0 | 0.0310, 885* | 0.0313, 892* | 0.0313, 892* | 0.0320, 907* | 0.0320, 923* and 923 | 0.0313, 890* | 0.0309, 890* |
| tknn20 | T20 | +0.0116 | +0.0160 | -0.00445 | 0.00067 | 0.0351 | 0 and 0 | 0.0311, 896* | 0.0314, 907* | 0.0314, 909* | 0.0322, 918* | 0.0323, 929* and 930 | 0.0313, 902* | 0.0307, 894* |
| tknn20 | Tb10 | +0.0165 | +0.0163 | +0.00023 | 0.00075 | 0.0356 | 0 and 0 | 0.0310, 875* | 0.0313, 891* | 0.0313, 891* | 0.0316, 909* | 0.0316, 914* and 915 | 0.0312, 888* | 0.0309, 881* |
| tknn20 | Tb20 | +0.0160 | +0.0153 | +0.00073 | 0.00066 | 0.0354 | 0 and 0 | 0.0310, 878* | 0.0312, 884* | 0.0312, 884* | 0.0312, 887* | 0.0314, 907* and 909 | 0.0311, 881* | 0.0307, 875* |
| tknn20 | N10 | +0.0161 | +0.0163 | -0.00014 | 0.00077 | 0.0368 | 0 and 0 | 0.0311, 859* | 0.0314, 869* | 0.0314, 868* | 0.0318, 879* | 0.0314, 892* and 894 | 0.0313, 862* | 0.0309, 861* |
| tknn20 | N20 | +0.0158 | +0.0157 | +0.00011 | 0.00068 | 0.0347 | 0 and 0 | 0.0310, 885* | 0.0312, 884* | 0.0313, 884* | 0.0316, 896* | 0.0310, 902* and 902 | 0.0312, 884* | 0.0307, 881* |
| tknn20 | IS | -0.0259 | +0.0175 | -0.04336 | 0.00050 | 0.0327 | 0 and 0 | 0.0313, 851* | 0.0315, 858* | 0.0315, 858* | 0.0320, 871* | 0.0314, 866* and 867 | 0.0314, 860* | 0.0314, 860* |

### Study A, D1_rho95, 200 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0039 | +0.0045 | -0.00064 | 0.00154 | 0.0831 | 0 and 0 | 0.0776, 922* | 0.0763, 919* | 0.0762, 919* | 0.0769, 930* | 0.0733, 933* and 935 | 0.0754, 912* | 0.0751, 914* |
| ridge | F10 | +0.0018 | +0.0048 | -0.00299 | 0.00163 | 0.0823 | 0 and 0 | 0.0746, 919* | 0.0739, 914* | 0.0739, 914* | 0.0751, 931* | 0.0716, 931* and 932 | 0.0733, 905* | 0.0725, 911* |
| ridge | F20 | +0.0008 | +0.0051 | -0.00427 | 0.00130 | 0.0779 | 0 and 0 | 0.0745, 930* | 0.0735, 920* | 0.0734, 921* | 0.0743, 943 | 0.0705, 939 and 942 | 0.0728, 919* | 0.0713, 918* |
| ridge | P5 | +0.0025 | +0.0056 | -0.00303 | 0.00117 | 0.1018 | 0 and 0 | 0.0988, 950 | 0.0957, 931* | 0.0957, 927* | 0.0952, 936 | 0.0901, 945 and 948 | 0.0930, 914* | 0.0946, 925* |
| ridge | P10 | +0.0018 | +0.0054 | -0.00368 | 0.00110 | 0.1015 | 0 and 0 | 0.0988, 948 | 0.0957, 930* | 0.0956, 927* | 0.0951, 937 | 0.0900, 945 and 948 | 0.0930, 914* | 0.0938, 926* |
| ridge | P20 | +0.0013 | +0.0055 | -0.00420 | 0.00107 | 0.1012 | 0 and 0 | 0.0988, 951 | 0.0957, 930* | 0.0956, 927* | 0.0951, 937 | 0.0900, 946 and 950 | 0.0930, 921* | 0.0929, 930* |
| ridge | R5 | +0.0035 | +0.0054 | -0.00184 | 0.00086 | 0.0742 | 0 and 0 | 0.0703, 924* | 0.0689, 920* | 0.0689, 920* | 0.0688, 932* | 0.0659, 933* and 935 | 0.0683, 919* | 0.0678, 915* |
| ridge | R10 | +0.0024 | +0.0057 | -0.00330 | 0.00086 | 0.0741 | 0 and 0 | 0.0703, 927* | 0.0690, 921* | 0.0690, 923* | 0.0688, 939 | 0.0658, 933* and 937 | 0.0684, 917* | 0.0680, 919* |
| ridge | R20 | +0.0017 | +0.0056 | -0.00384 | 0.00081 | 0.0736 | 0 and 0 | 0.0704, 935* | 0.0690, 924* | 0.0690, 923* | 0.0688, 940 | 0.0659, 938 and 940 | 0.0684, 926* | 0.0674, 920* |
| ridge | T5 | +0.0030 | +0.0049 | -0.00185 | 0.00077 | 0.0734 | 0 and 0 | 0.0703, 932* | 0.0689, 917* | 0.0689, 919* | 0.0687, 931* | 0.0658, 930* and 931 | 0.0682, 917* | 0.0679, 917* |
| ridge | T10 | +0.0017 | +0.0050 | -0.00328 | 0.00070 | 0.0729 | 0 and 0 | 0.0704, 935* | 0.0690, 926* | 0.0689, 926* | 0.0688, 934* | 0.0658, 936 and 938 | 0.0683, 924* | 0.0680, 921* |
| ridge | T20 | +0.0006 | +0.0048 | -0.00415 | 0.00066 | 0.0724 | 0 and 0 | 0.0704, 943 | 0.0690, 932* | 0.0690, 931* | 0.0688, 941 | 0.0659, 938 and 939 | 0.0683, 930* | 0.0673, 923* |
| ridge | Tb10 | +0.0027 | +0.0051 | -0.00242 | 0.00072 | 0.0730 | 0 and 0 | 0.0704, 934* | 0.0690, 925* | 0.0690, 922* | 0.0687, 930* | 0.0658, 933* and 937 | 0.0683, 923* | 0.0680, 920* |
| ridge | Tb20 | +0.0018 | +0.0049 | -0.00304 | 0.00069 | 0.0726 | 0 and 0 | 0.0704, 937 | 0.0690, 929* | 0.0690, 928* | 0.0687, 937 | 0.0658, 934* and 937 | 0.0683, 926* | 0.0673, 918* |
| ridge | N10 | +0.0038 | +0.0051 | -0.00122 | 0.00083 | 0.0741 | 0 and 0 | 0.0703, 934* | 0.0689, 923* | 0.0689, 926* | 0.0687, 934* | 0.0657, 930* and 931 | 0.0682, 921* | 0.0679, 917* |
| ridge | N20 | +0.0024 | +0.0050 | -0.00252 | 0.00072 | 0.0729 | 0 and 0 | 0.0703, 937 | 0.0690, 923* | 0.0689, 923* | 0.0687, 932* | 0.0658, 934* and 936 | 0.0683, 924* | 0.0673, 918* |
| ridge | IS | -0.0009 | +0.0049 | -0.00577 | 0.00061 | 0.0723 | 0 and 0 | 0.0704, 941 | 0.0689, 933* | 0.0689, 934* | 0.0687, 942 | 0.0658, 940 and 940 | 0.0682, 932* | 0.0682, 932* |
| tknn5 | F5 | +0.0000 | +0.0031 | -0.00303 | 0.00373 | 0.1124 | 0 and 0 | 0.0772, 834* | 0.0787, 839* | 0.0790, 839* | 0.0834, 882* | 0.0807, 893* and 897 | 0.0783, 835* | 0.0766, 826* |
| tknn5 | F10 | -0.0007 | +0.0066 | -0.00737 | 0.00313 | 0.1007 | 0 and 0 | 0.0743, 846* | 0.0770, 854* | 0.0772, 852* | 0.0837, 904* | 0.0801, 904* and 908 | 0.0769, 852* | 0.0737, 845* |
| tknn5 | F20 | -0.0047 | +0.0077 | -0.01239 | 0.00263 | 0.0925 | 0 and 0 | 0.0744, 879* | 0.0773, 898* | 0.0775, 900* | 0.0842, 932* | 0.0794, 934* and 936 | 0.0770, 894* | 0.0726, 870* |
| tknn5 | P5 | -0.0076 | +0.0033 | -0.01091 | 0.00398 | 0.1318 | 0 and 0 | 0.0981, 861* | 0.0981, 862* | 0.0985, 858* | 0.1018, 891* | 0.0966, 899* and 899 | 0.0961, 843* | 0.0960, 846* |
| tknn5 | P10 | -0.0071 | +0.0053 | -0.01240 | 0.00343 | 0.1232 | 0 and 0 | 0.0986, 887* | 0.0986, 871* | 0.0990, 871* | 0.1039, 912* | 0.0975, 915* and 917 | 0.0971, 869* | 0.0952, 870* |
| tknn5 | P20 | -0.0065 | +0.0083 | -0.01480 | 0.00300 | 0.1181 | 0 and 0 | 0.0985, 889* | 0.0990, 880* | 0.0994, 882* | 0.1051, 923* | 0.0982, 920* and 922 | 0.0975, 874* | 0.0938, 872* |
| tknn5 | R5 | -0.0005 | +0.0097 | -0.01019 | 0.00344 | 0.1056 | 0 and 0 | 0.0700, 810* | 0.0717, 811* | 0.0719, 809* | 0.0769, 865* | 0.0745, 869* and 872 | 0.0715, 813* | 0.0697, 805* |
| tknn5 | R10 | -0.0030 | +0.0072 | -0.01014 | 0.00284 | 0.0972 | 0 and 0 | 0.0703, 848* | 0.0725, 855* | 0.0728, 857* | 0.0787, 903* | 0.0758, 900* and 905 | 0.0723, 849* | 0.0696, 838* |
| tknn5 | R20 | -0.0049 | +0.0076 | -0.01257 | 0.00248 | 0.0905 | 0 and 0 | 0.0704, 875* | 0.0729, 874* | 0.0731, 871* | 0.0795, 923* | 0.0753, 921* and 926 | 0.0727, 872* | 0.0688, 860* |
| tknn5 | T5 | +0.0009 | +0.0079 | -0.00694 | 0.00315 | 0.1005 | 0 and 0 | 0.0702, 834* | 0.0723, 843* | 0.0726, 844* | 0.0782, 893* | 0.0757, 888* and 890 | 0.0722, 836* | 0.0700, 830* |
| tknn5 | T10 | -0.0020 | +0.0072 | -0.00918 | 0.00250 | 0.0915 | 0 and 0 | 0.0703, 861* | 0.0733, 867* | 0.0736, 866* | 0.0810, 939 | 0.0772, 926* and 930 | 0.0734, 868* | 0.0696, 851* |
| tknn5 | T20 | -0.0057 | +0.0080 | -0.01363 | 0.00236 | 0.0904 | 0 and 0 | 0.0703, 878* | 0.0746, 891* | 0.0748, 889* | 0.0837, 944 | 0.0789, 941 and 946 | 0.0750, 892* | 0.0684, 863* |
| tknn5 | Tb10 | +0.0014 | +0.0116 | -0.01017 | 0.00261 | 0.0920 | 0 and 0 | 0.0698, 862* | 0.0709, 866* | 0.0711, 864* | 0.0740, 898* | 0.0720, 902* and 907 | 0.0705, 864* | 0.0689, 856* |
| tknn5 | Tb20 | -0.0036 | +0.0096 | -0.01312 | 0.00213 | 0.0875 | 0 and 0 | 0.0703, 877* | 0.0709, 880* | 0.0711, 881* | 0.0744, 912* | 0.0717, 911* and 919 | 0.0701, 877* | 0.0685, 875* |
| tknn5 | N10 | +0.0041 | +0.0081 | -0.00403 | 0.00262 | 0.0952 | 0 and 0 | 0.0703, 865* | 0.0717, 862* | 0.0719, 862* | 0.0736, 888* | 0.0708, 883* and 887 | 0.0712, 859* | 0.0695, 853* |
| tknn5 | N20 | -0.0003 | +0.0083 | -0.00852 | 0.00235 | 0.0894 | 0 and 0 | 0.0700, 859* | 0.0701, 860* | 0.0702, 858* | 0.0702, 893* | 0.0697, 897* and 899 | 0.0694, 860* | 0.0680, 850* |
| tknn5 | IS | -0.0097 | +0.0106 | -0.02028 | 0.00207 | 0.0876 | 0 and 0 | 0.0701, 878* | 0.0784, 907* | 0.0795, 910* | 0.0812, 939 | 0.0770, 933* and 935 | 0.0775, 902* | 0.0775, 902* |
| tknn20 | F5 | +0.0033 | +0.0066 | -0.00323 | 0.00192 | 0.0874 | 0 and 0 | 0.0776, 914* | 0.0765, 904* | 0.0765, 903* | 0.0775, 928* | 0.0740, 927* and 930 | 0.0756, 896* | 0.0751, 898* |
| tknn20 | F10 | -0.0006 | +0.0070 | -0.00752 | 0.00185 | 0.0857 | 0 and 0 | 0.0745, 911* | 0.0741, 897* | 0.0741, 899* | 0.0756, 919* | 0.0722, 918* and 920 | 0.0736, 898* | 0.0726, 896* |
| tknn20 | F20 | -0.0024 | +0.0079 | -0.01039 | 0.00150 | 0.0801 | 0 and 0 | 0.0745, 923* | 0.0737, 922* | 0.0736, 921* | 0.0744, 933* | 0.0708, 928* and 933 | 0.0729, 911* | 0.0715, 911* |
| tknn20 | P5 | +0.0001 | +0.0092 | -0.00911 | 0.00183 | 0.1074 | 0 and 0 | 0.0987, 936 | 0.0958, 919* | 0.0958, 915* | 0.0956, 923* | 0.0906, 936 and 938 | 0.0930, 899* | 0.0948, 917* |
| tknn20 | P10 | -0.0028 | +0.0091 | -0.01185 | 0.00165 | 0.1051 | 0 and 0 | 0.0988, 934* | 0.0959, 917* | 0.0959, 914* | 0.0955, 936 | 0.0904, 936 and 940 | 0.0932, 904* | 0.0940, 914* |
| tknn20 | P20 | -0.0041 | +0.0089 | -0.01307 | 0.00157 | 0.1038 | 0 and 0 | 0.0989, 942 | 0.0959, 932* | 0.0959, 925* | 0.0951, 935* | 0.0902, 944 and 948 | 0.0929, 911* | 0.0931, 920* |
| tknn20 | R5 | +0.0027 | +0.0095 | -0.00682 | 0.00154 | 0.0786 | 0 and 0 | 0.0701, 919* | 0.0691, 909* | 0.0692, 907* | 0.0695, 931* | 0.0667, 926* and 929 | 0.0685, 906* | 0.0680, 905* |
| tknn20 | R10 | +0.0007 | +0.0099 | -0.00925 | 0.00141 | 0.0787 | 0 and 0 | 0.0702, 916* | 0.0691, 902* | 0.0691, 904* | 0.0696, 927* | 0.0666, 927* and 929 | 0.0684, 904* | 0.0681, 901* |
| tknn20 | R20 | -0.0022 | +0.0094 | -0.01163 | 0.00125 | 0.0762 | 0 and 0 | 0.0705, 927* | 0.0694, 929* | 0.0694, 928* | 0.0694, 933* | 0.0665, 936 and 939 | 0.0688, 921* | 0.0676, 918* |
| tknn20 | T5 | +0.0022 | +0.0085 | -0.00622 | 0.00150 | 0.0791 | 0 and 0 | 0.0702, 917* | 0.0690, 901* | 0.0691, 901* | 0.0692, 925* | 0.0666, 918* and 923 | 0.0684, 897* | 0.0679, 896* |
| tknn20 | T10 | -0.0016 | +0.0099 | -0.01145 | 0.00139 | 0.0798 | 0 and 0 | 0.0701, 914* | 0.0689, 903* | 0.0689, 902* | 0.0695, 922* | 0.0670, 925* and 928 | 0.0683, 899* | 0.0679, 898* |
| tknn20 | T20 | -0.0054 | +0.0091 | -0.01450 | 0.00133 | 0.0768 | 0 and 0 | 0.0704, 926* | 0.0693, 917* | 0.0693, 917* | 0.0707, 938 | 0.0678, 939 and 940 | 0.0687, 916* | 0.0674, 916* |
| tknn20 | Tb10 | +0.0013 | +0.0082 | -0.00696 | 0.00138 | 0.0797 | 0 and 0 | 0.0702, 912* | 0.0689, 906* | 0.0689, 901* | 0.0684, 914* | 0.0660, 914* and 914 | 0.0683, 904* | 0.0679, 893* |
| tknn20 | Tb20 | -0.0022 | +0.0083 | -0.01053 | 0.00132 | 0.0780 | 0 and 0 | 0.0703, 919* | 0.0690, 913* | 0.0690, 912* | 0.0685, 919* | 0.0663, 922* and 925 | 0.0683, 911* | 0.0673, 909* |
| tknn20 | N10 | +0.0044 | +0.0073 | -0.00299 | 0.00141 | 0.0789 | 0 and 0 | 0.0703, 917* | 0.0691, 913* | 0.0691, 911* | 0.0692, 923* | 0.0659, 925* and 927 | 0.0683, 907* | 0.0681, 904* |
| tknn20 | N20 | -0.0001 | +0.0072 | -0.00730 | 0.00141 | 0.0805 | 0 and 0 | 0.0703, 906* | 0.0689, 896* | 0.0689, 897* | 0.0680, 907* | 0.0659, 911* and 913 | 0.0683, 897* | 0.0673, 890* |
| tknn20 | IS | -0.0077 | +0.0109 | -0.01858 | 0.00113 | 0.0752 | 0 and 0 | 0.0706, 931* | 0.0696, 923* | 0.0696, 922* | 0.0707, 939 | 0.0675, 941 and 942 | 0.0691, 922* | 0.0691, 922* |

### Study A, D1_rho95, 500 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0025 | +0.0030 | -0.00042 | 0.00055 | 0.0494 | 0 and 0 | 0.0487, 953 | 0.0484, 938 | 0.0484, 939 | 0.0483, 955 | 0.0468, 946 and 947 | 0.0482, 941 | 0.0481, 939 |
| ridge | F10 | +0.0027 | +0.0040 | -0.00128 | 0.00059 | 0.0477 | 0 and 0 | 0.0469, 950 | 0.0466, 942 | 0.0466, 942 | 0.0466, 954 | 0.0453, 947 and 951 | 0.0465, 942 | 0.0460, 945 |
| ridge | F20 | +0.0021 | +0.0036 | -0.00154 | 0.00054 | 0.0470 | 0 and 0 | 0.0464, 956 | 0.0461, 948 | 0.0461, 948 | 0.0461, 955 | 0.0448, 952 and 952 | 0.0460, 950 | 0.0454, 950 |
| ridge | P5 | +0.0014 | +0.0015 | -0.00012 | 0.00044 | 0.0618 | 0 and 0 | 0.0626, 951 | 0.0617, 942 | 0.0618, 942 | 0.0616, 945 | 0.0592, 951 and 955 | 0.0614, 941 | 0.0611, 944 |
| ridge | P10 | +0.0010 | +0.0015 | -0.00049 | 0.00042 | 0.0617 | 0 and 0 | 0.0626, 949 | 0.0617, 941 | 0.0618, 942 | 0.0616, 947 | 0.0592, 951 and 953 | 0.0614, 940 | 0.0611, 942 |
| ridge | P20 | +0.0007 | +0.0016 | -0.00095 | 0.00041 | 0.0617 | 0 and 0 | 0.0626, 949 | 0.0617, 941 | 0.0617, 942 | 0.0616, 946 | 0.0592, 949 and 951 | 0.0614, 938 | 0.0604, 938 |
| ridge | R5 | +0.0029 | +0.0030 | -0.00007 | 0.00033 | 0.0455 | 0 and 0 | 0.0445, 950 | 0.0441, 943 | 0.0441, 942 | 0.0439, 948 | 0.0427, 949 and 952 | 0.0440, 941 | 0.0437, 944 |
| ridge | R10 | +0.0026 | +0.0030 | -0.00039 | 0.00032 | 0.0454 | 0 and 0 | 0.0445, 952 | 0.0441, 945 | 0.0441, 946 | 0.0439, 950 | 0.0426, 951 and 952 | 0.0440, 944 | 0.0436, 942 |
| ridge | R20 | +0.0023 | +0.0030 | -0.00075 | 0.00031 | 0.0453 | 0 and 0 | 0.0445, 954 | 0.0441, 944 | 0.0441, 944 | 0.0439, 946 | 0.0426, 950 and 950 | 0.0440, 942 | 0.0435, 942 |
| ridge | T5 | +0.0027 | +0.0029 | -0.00017 | 0.00030 | 0.0453 | 0 and 0 | 0.0445, 946 | 0.0441, 940 | 0.0441, 942 | 0.0439, 947 | 0.0427, 953 and 955 | 0.0440, 938 | 0.0437, 938 |
| ridge | T10 | +0.0022 | +0.0027 | -0.00055 | 0.00027 | 0.0451 | 0 and 0 | 0.0445, 950 | 0.0441, 944 | 0.0441, 944 | 0.0439, 946 | 0.0426, 950 and 952 | 0.0440, 943 | 0.0436, 944 |
| ridge | T20 | +0.0017 | +0.0027 | -0.00106 | 0.00025 | 0.0450 | 0 and 0 | 0.0445, 951 | 0.0441, 944 | 0.0441, 945 | 0.0439, 946 | 0.0426, 950 and 951 | 0.0440, 943 | 0.0435, 944 |
| ridge | Tb10 | +0.0024 | +0.0028 | -0.00033 | 0.00027 | 0.0451 | 0 and 0 | 0.0445, 947 | 0.0441, 942 | 0.0441, 944 | 0.0439, 944 | 0.0426, 951 and 952 | 0.0440, 942 | 0.0436, 943 |
| ridge | Tb20 | +0.0021 | +0.0028 | -0.00065 | 0.00026 | 0.0450 | 0 and 0 | 0.0445, 950 | 0.0441, 944 | 0.0441, 945 | 0.0439, 944 | 0.0426, 949 and 951 | 0.0440, 942 | 0.0435, 946 |
| ridge | N10 | +0.0031 | +0.0028 | +0.00029 | 0.00032 | 0.0454 | 0 and 0 | 0.0445, 948 | 0.0441, 941 | 0.0441, 941 | 0.0439, 949 | 0.0427, 953 and 956 | 0.0440, 941 | 0.0436, 941 |
| ridge | N20 | +0.0027 | +0.0027 | +0.00000 | 0.00027 | 0.0451 | 0 and 0 | 0.0445, 950 | 0.0441, 944 | 0.0441, 945 | 0.0439, 947 | 0.0426, 951 and 952 | 0.0440, 945 | 0.0435, 944 |
| ridge | IS | +0.0004 | +0.0028 | -0.00232 | 0.00024 | 0.0449 | 0 and 0 | 0.0445, 951 | 0.0441, 943 | 0.0441, 946 | 0.0438, 944 | 0.0426, 943 and 950 | 0.0440, 945 | 0.0440, 945 |
| tknn5 | F5 | +0.0032 | +0.0041 | -0.00098 | 0.00326 | 0.0881 | 0 and 0 | 0.0484, 724* | 0.0509, 740* | 0.0510, 741* | 0.0549, 809* | 0.0553, 822* and 823 | 0.0511, 743* | 0.0495, 731* |
| tknn5 | F10 | +0.0014 | +0.0086 | -0.00717 | 0.00264 | 0.0743 | 0 and 0 | 0.0466, 786* | 0.0495, 805* | 0.0496, 804* | 0.0543, 861* | 0.0550, 887* and 890 | 0.0497, 805* | 0.0475, 788* |
| tknn5 | F20 | -0.0018 | +0.0062 | -0.00796 | 0.00200 | 0.0612 | 0 and 0 | 0.0464, 860* | 0.0497, 887* | 0.0498, 888* | 0.0553, 931* | 0.0545, 937 and 938 | 0.0499, 888* | 0.0466, 861* |
| tknn5 | P5 | -0.0031 | +0.0049 | -0.00799 | 0.00347 | 0.0985 | 0 and 0 | 0.0624, 795* | 0.0645, 811* | 0.0647, 814* | 0.0690, 872* | 0.0677, 879* and 883 | 0.0642, 804* | 0.0629, 799* |
| tknn5 | P10 | -0.0064 | +0.0047 | -0.01104 | 0.00267 | 0.0863 | 0 and 0 | 0.0626, 849* | 0.0652, 860* | 0.0654, 862* | 0.0708, 911* | 0.0690, 915* and 919 | 0.0649, 858* | 0.0624, 850* |
| tknn5 | P20 | -0.0061 | +0.0068 | -0.01292 | 0.00227 | 0.0795 | 0 and 0 | 0.0625, 877* | 0.0653, 888* | 0.0655, 888* | 0.0711, 923* | 0.0681, 921* and 926 | 0.0650, 886* | 0.0616, 869* |
| tknn5 | R5 | +0.0045 | +0.0072 | -0.00275 | 0.00335 | 0.0877 | 0 and 0 | 0.0442, 690* | 0.0468, 723* | 0.0469, 722* | 0.0510, 772* | 0.0523, 798* and 802 | 0.0471, 728* | 0.0457, 711* |
| tknn5 | R10 | +0.0008 | +0.0069 | -0.00605 | 0.00253 | 0.0723 | 0 and 0 | 0.0443, 773* | 0.0472, 794* | 0.0473, 795* | 0.0520, 853* | 0.0531, 874* and 876 | 0.0475, 794* | 0.0452, 781* |
| tknn5 | R20 | -0.0026 | +0.0075 | -0.01010 | 0.00199 | 0.0628 | 0 and 0 | 0.0443, 822* | 0.0475, 851* | 0.0476, 853* | 0.0531, 913* | 0.0528, 928* and 930 | 0.0477, 853* | 0.0445, 827* |
| tknn5 | T5 | +0.0024 | +0.0051 | -0.00274 | 0.00297 | 0.0797 | 0 and 0 | 0.0442, 737* | 0.0471, 760* | 0.0472, 762* | 0.0517, 814* | 0.0529, 830* and 831 | 0.0474, 761* | 0.0458, 748* |
| tknn5 | T10 | -0.0011 | +0.0066 | -0.00763 | 0.00207 | 0.0641 | 0 and 0 | 0.0444, 827* | 0.0479, 864* | 0.0481, 865* | 0.0536, 907* | 0.0536, 914* and 918 | 0.0483, 869* | 0.0454, 842* |
| tknn5 | T20 | -0.0058 | +0.0068 | -0.01263 | 0.00165 | 0.0580 | 0 and 0 | 0.0444, 867* | 0.0484, 897* | 0.0485, 898* | 0.0539, 944 | 0.0524, 942 and 944 | 0.0489, 902* | 0.0446, 864* |
| tknn5 | Tb10 | +0.0029 | +0.0089 | -0.00597 | 0.00210 | 0.0658 | 0 and 0 | 0.0443, 812* | 0.0471, 835* | 0.0472, 837* | 0.0513, 887* | 0.0519, 899* and 900 | 0.0472, 838* | 0.0453, 818* |
| tknn5 | Tb20 | -0.0001 | +0.0074 | -0.00744 | 0.00169 | 0.0587 | 0 and 0 | 0.0445, 865* | 0.0468, 883* | 0.0469, 884* | 0.0500, 917* | 0.0500, 921* and 923 | 0.0467, 880* | 0.0447, 866* |
| tknn5 | N10 | +0.0075 | +0.0064 | +0.00116 | 0.00227 | 0.0671 | 0 and 0 | 0.0442, 816* | 0.0469, 837* | 0.0471, 837* | 0.0512, 879* | 0.0510, 893* and 894 | 0.0471, 840* | 0.0453, 824* |
| tknn5 | N20 | +0.0056 | +0.0066 | -0.00103 | 0.00172 | 0.0583 | 0 and 0 | 0.0443, 860* | 0.0466, 874* | 0.0467, 874* | 0.0480, 896* | 0.0475, 899* and 904 | 0.0466, 873* | 0.0445, 868* |
| tknn5 | IS | -0.0103 | +0.0089 | -0.01924 | 0.00134 | 0.0540 | 0 and 0 | 0.0446, 886* | 0.0512, 922* | 0.0518, 923* | 0.0526, 934* | 0.0507, 929* and 932 | 0.0508, 917* | 0.0508, 917* |
| tknn20 | F5 | +0.0043 | +0.0066 | -0.00236 | 0.00120 | 0.0550 | 0 and 0 | 0.0487, 921* | 0.0486, 911* | 0.0486, 912* | 0.0489, 921* | 0.0477, 921* and 923 | 0.0484, 911* | 0.0482, 912* |
| tknn20 | F10 | +0.0032 | +0.0089 | -0.00569 | 0.00106 | 0.0510 | 0 and 0 | 0.0469, 924* | 0.0468, 924* | 0.0468, 920* | 0.0472, 934* | 0.0463, 937 and 937 | 0.0466, 921* | 0.0461, 918* |
| tknn20 | F20 | +0.0006 | +0.0083 | -0.00779 | 0.00093 | 0.0500 | 0 and 0 | 0.0464, 931* | 0.0464, 924* | 0.0464, 922* | 0.0469, 938 | 0.0458, 936 and 937 | 0.0463, 921* | 0.0454, 921* |
| tknn20 | P5 | +0.0017 | +0.0074 | -0.00573 | 0.00136 | 0.0687 | 0 and 0 | 0.0625, 921* | 0.0619, 921* | 0.0619, 922* | 0.0621, 926* | 0.0599, 935* and 939 | 0.0616, 921* | 0.0612, 917* |
| tknn20 | P10 | -0.0004 | +0.0079 | -0.00830 | 0.00118 | 0.0666 | 0 and 0 | 0.0626, 934* | 0.0620, 928* | 0.0620, 929* | 0.0623, 933* | 0.0601, 934* and 936 | 0.0616, 930* | 0.0612, 924* |
| tknn20 | P20 | -0.0030 | +0.0077 | -0.01070 | 0.00101 | 0.0642 | 0 and 0 | 0.0627, 939 | 0.0620, 930* | 0.0620, 927* | 0.0621, 938 | 0.0599, 944 and 946 | 0.0616, 927* | 0.0606, 929* |
| tknn20 | R5 | +0.0064 | +0.0093 | -0.00285 | 0.00118 | 0.0528 | 0 and 0 | 0.0444, 901* | 0.0444, 892* | 0.0444, 891* | 0.0446, 906* | 0.0437, 912* and 916 | 0.0443, 892* | 0.0439, 897* |
| tknn20 | R10 | +0.0041 | +0.0086 | -0.00445 | 0.00100 | 0.0504 | 0 and 0 | 0.0444, 923* | 0.0444, 917* | 0.0444, 919* | 0.0448, 935* | 0.0438, 935* and 937 | 0.0442, 916* | 0.0437, 910* |
| tknn20 | R20 | +0.0008 | +0.0089 | -0.00812 | 0.00086 | 0.0487 | 0 and 0 | 0.0444, 930* | 0.0443, 922* | 0.0444, 922* | 0.0447, 935* | 0.0438, 934* and 938 | 0.0442, 923* | 0.0435, 922* |
| tknn20 | T5 | +0.0052 | +0.0080 | -0.00286 | 0.00104 | 0.0510 | 0 and 0 | 0.0444, 914* | 0.0444, 914* | 0.0444, 914* | 0.0447, 924* | 0.0439, 926* and 927 | 0.0442, 912* | 0.0439, 908* |
| tknn20 | T10 | +0.0014 | +0.0076 | -0.00627 | 0.00090 | 0.0496 | 0 and 0 | 0.0444, 919* | 0.0444, 919* | 0.0444, 919* | 0.0447, 932* | 0.0442, 936 and 937 | 0.0443, 918* | 0.0437, 914* |
| tknn20 | T20 | -0.0031 | +0.0078 | -0.01087 | 0.00087 | 0.0495 | 0 and 0 | 0.0445, 924* | 0.0445, 927* | 0.0445, 927* | 0.0454, 930* | 0.0448, 933* and 933 | 0.0443, 925* | 0.0436, 920* |
| tknn20 | Tb10 | +0.0031 | +0.0081 | -0.00502 | 0.00090 | 0.0493 | 0 and 0 | 0.0444, 920* | 0.0442, 918* | 0.0442, 919* | 0.0441, 921* | 0.0433, 927* and 928 | 0.0441, 918* | 0.0436, 909* |
| tknn20 | Tb20 | +0.0007 | +0.0072 | -0.00648 | 0.00082 | 0.0484 | 0 and 0 | 0.0445, 929* | 0.0443, 925* | 0.0443, 926* | 0.0440, 932* | 0.0433, 933* and 933 | 0.0441, 922* | 0.0436, 924* |
| tknn20 | N10 | +0.0089 | +0.0080 | +0.00088 | 0.00094 | 0.0508 | 0 and 0 | 0.0444, 917* | 0.0443, 910* | 0.0443, 908* | 0.0443, 915* | 0.0432, 919* and 920 | 0.0442, 911* | 0.0437, 906* |
| tknn20 | N20 | +0.0057 | +0.0068 | -0.00106 | 0.00087 | 0.0494 | 0 and 0 | 0.0445, 918* | 0.0442, 913* | 0.0442, 913* | 0.0442, 924* | 0.0427, 920* and 922 | 0.0441, 912* | 0.0436, 910* |
| tknn20 | IS | -0.0091 | +0.0099 | -0.01898 | 0.00066 | 0.0465 | 0 and 0 | 0.0446, 928* | 0.0447, 923* | 0.0447, 923* | 0.0454, 948 | 0.0440, 943 and 946 | 0.0446, 922* | 0.0446, 922* |

### Study A, D1_rho95, 1000 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | -0.0012 | -0.0005 | -0.00069 | 0.00026 | 0.0331 | 0 and 0 | 0.0345, 960 | 0.0342, 955 | 0.0342, 957 | 0.0341, 962 | 0.0333, 965* and 966 | 0.0342, 956 | 0.0341, 953 |
| ridge | F10 | -0.0013 | -0.0004 | -0.00089 | 0.00027 | 0.0318 | 0 and 0 | 0.0331, 963 | 0.0329, 958 | 0.0329, 959 | 0.0329, 958 | 0.0322, 965* and 966 | 0.0329, 961 | 0.0327, 960 |
| ridge | F20 | -0.0016 | -0.0001 | -0.00151 | 0.00029 | 0.0313 | 0 and 0 | 0.0324, 959 | 0.0322, 958 | 0.0322, 958 | 0.0323, 960 | 0.0316, 964* and 966 | 0.0322, 957 | 0.0318, 954 |
| ridge | P5 | -0.0024 | -0.0020 | -0.00046 | 0.00022 | 0.0431 | 0 and 0 | 0.0444, 958 | 0.0439, 950 | 0.0439, 950 | 0.0437, 955 | 0.0423, 954 and 955 | 0.0437, 948 | 0.0436, 951 |
| ridge | P10 | -0.0025 | -0.0020 | -0.00054 | 0.00021 | 0.0431 | 0 and 0 | 0.0444, 957 | 0.0439, 950 | 0.0439, 950 | 0.0436, 956 | 0.0423, 953 and 954 | 0.0437, 945 | 0.0435, 953 |
| ridge | P20 | -0.0027 | -0.0020 | -0.00069 | 0.00021 | 0.0431 | 0 and 0 | 0.0444, 958 | 0.0439, 951 | 0.0439, 952 | 0.0436, 955 | 0.0423, 954 and 955 | 0.0437, 947 | 0.0435, 951 |
| ridge | R5 | -0.0013 | -0.0011 | -0.00029 | 0.00016 | 0.0301 | 0 and 0 | 0.0314, 962 | 0.0312, 961 | 0.0312, 961 | 0.0312, 959 | 0.0305, 961 and 964 | 0.0312, 960 | 0.0311, 962 |
| ridge | R10 | -0.0014 | -0.0011 | -0.00028 | 0.00016 | 0.0301 | 0 and 0 | 0.0314, 961 | 0.0312, 960 | 0.0312, 962 | 0.0312, 956 | 0.0305, 959 and 960 | 0.0312, 958 | 0.0310, 959 |
| ridge | R20 | -0.0015 | -0.0011 | -0.00039 | 0.00016 | 0.0300 | 0 and 0 | 0.0314, 962 | 0.0312, 960 | 0.0312, 961 | 0.0312, 957 | 0.0305, 959 and 959 | 0.0312, 959 | 0.0309, 957 |
| ridge | T5 | -0.0014 | -0.0012 | -0.00025 | 0.00015 | 0.0301 | 0 and 0 | 0.0314, 961 | 0.0312, 960 | 0.0312, 961 | 0.0311, 960 | 0.0305, 960 and 960 | 0.0312, 959 | 0.0311, 957 |
| ridge | T10 | -0.0016 | -0.0013 | -0.00032 | 0.00013 | 0.0300 | 0 and 0 | 0.0314, 964* | 0.0312, 962 | 0.0312, 962 | 0.0311, 959 | 0.0305, 961 and 961 | 0.0312, 959 | 0.0310, 960 |
| ridge | T20 | -0.0018 | -0.0013 | -0.00047 | 0.00013 | 0.0300 | 0 and 0 | 0.0314, 963 | 0.0312, 960 | 0.0312, 959 | 0.0311, 960 | 0.0304, 962 and 962 | 0.0312, 957 | 0.0309, 958 |
| ridge | Tb10 | -0.0015 | -0.0013 | -0.00023 | 0.00014 | 0.0300 | 0 and 0 | 0.0314, 965* | 0.0312, 963 | 0.0312, 962 | 0.0311, 959 | 0.0304, 959 and 961 | 0.0312, 960 | 0.0310, 959 |
| ridge | Tb20 | -0.0016 | -0.0013 | -0.00032 | 0.00013 | 0.0300 | 0 and 0 | 0.0314, 964* | 0.0312, 959 | 0.0312, 960 | 0.0311, 960 | 0.0304, 959 and 961 | 0.0312, 958 | 0.0309, 957 |
| ridge | N10 | -0.0013 | -0.0011 | -0.00020 | 0.00016 | 0.0301 | 0 and 0 | 0.0314, 961 | 0.0312, 962 | 0.0312, 962 | 0.0311, 960 | 0.0304, 961 and 963 | 0.0312, 961 | 0.0310, 957 |
| ridge | N20 | -0.0014 | -0.0012 | -0.00014 | 0.00014 | 0.0300 | 0 and 0 | 0.0314, 963 | 0.0312, 963 | 0.0312, 963 | 0.0311, 958 | 0.0304, 959 and 959 | 0.0312, 960 | 0.0308, 958 |
| ridge | IS | -0.0026 | -0.0013 | -0.00131 | 0.00012 | 0.0299 | 0 and 0 | 0.0314, 962 | 0.0312, 958 | 0.0312, 958 | 0.0312, 960 | 0.0305, 959 and 960 | 0.0312, 958 | 0.0312, 958 |
| tknn5 | F5 | +0.0022 | +0.0061 | -0.00394 | 0.00323 | 0.0776 | 0 and 0 | 0.0344, 633* | 0.0367, 667* | 0.0368, 665* | 0.0401, 723* | 0.0419, 748* and 751 | 0.0370, 675* | 0.0358, 653* |
| tknn5 | F10 | -0.0002 | +0.0028 | -0.00296 | 0.00234 | 0.0579 | 0 and 0 | 0.0329, 739* | 0.0356, 775* | 0.0357, 776* | 0.0396, 826* | 0.0416, 857* and 858 | 0.0360, 782* | 0.0339, 752* |
| tknn5 | F20 | -0.0020 | +0.0082 | -0.01021 | 0.00185 | 0.0489 | 0 and 0 | 0.0323, 794* | 0.0356, 830* | 0.0357, 831* | 0.0404, 898* | 0.0420, 912* and 915 | 0.0362, 837* | 0.0333, 806* |
| tknn5 | P5 | +0.0036 | +0.0034 | +0.00020 | 0.00330 | 0.0845 | 0 and 0 | 0.0442, 701* | 0.0464, 724* | 0.0465, 723* | 0.0502, 790* | 0.0514, 803* and 806 | 0.0466, 729* | 0.0455, 716* |
| tknn5 | P10 | -0.0005 | +0.0026 | -0.00304 | 0.00257 | 0.0723 | 0 and 0 | 0.0443, 766* | 0.0470, 793* | 0.0471, 793* | 0.0517, 856* | 0.0529, 872* and 873 | 0.0472, 796* | 0.0451, 778* |
| tknn5 | P20 | -0.0071 | +0.0046 | -0.01171 | 0.00196 | 0.0616 | 0 and 0 | 0.0443, 843* | 0.0473, 859* | 0.0474, 859* | 0.0526, 904* | 0.0523, 912* and 916 | 0.0475, 859* | 0.0446, 843* |
| tknn5 | R5 | +0.0053 | +0.0056 | -0.00030 | 0.00295 | 0.0722 | 0 and 0 | 0.0313, 626* | 0.0336, 652* | 0.0337, 651* | 0.0373, 710* | 0.0394, 751* and 752 | 0.0341, 658* | 0.0327, 647* |
| tknn5 | R10 | +0.0051 | +0.0076 | -0.00245 | 0.00233 | 0.0593 | 0 and 0 | 0.0314, 710* | 0.0341, 747* | 0.0342, 747* | 0.0384, 802* | 0.0408, 836* and 838 | 0.0347, 755* | 0.0328, 731* |
| tknn5 | R20 | +0.0004 | +0.0061 | -0.00578 | 0.00174 | 0.0498 | 0 and 0 | 0.0314, 782* | 0.0345, 832* | 0.0345, 834* | 0.0392, 895* | 0.0410, 917* and 918 | 0.0349, 835* | 0.0323, 796* |
| tknn5 | T5 | +0.0048 | +0.0044 | +0.00037 | 0.00259 | 0.0665 | 0 and 0 | 0.0314, 669* | 0.0339, 708* | 0.0339, 708* | 0.0378, 761* | 0.0400, 796* and 797 | 0.0344, 710* | 0.0329, 689* |
| tknn5 | T10 | +0.0018 | +0.0057 | -0.00386 | 0.00183 | 0.0505 | 0 and 0 | 0.0315, 774* | 0.0345, 816* | 0.0345, 818* | 0.0391, 880* | 0.0409, 908* and 908 | 0.0350, 821* | 0.0329, 788* |
| tknn5 | T20 | -0.0040 | +0.0058 | -0.00978 | 0.00140 | 0.0429 | 0 and 0 | 0.0315, 850* | 0.0348, 887* | 0.0349, 889* | 0.0398, 939 | 0.0397, 943 and 945 | 0.0354, 894* | 0.0323, 862* |
| tknn5 | Tb10 | +0.0010 | +0.0038 | -0.00276 | 0.00200 | 0.0528 | 0 and 0 | 0.0313, 754* | 0.0342, 792* | 0.0342, 794* | 0.0386, 853* | 0.0406, 883* and 884 | 0.0346, 799* | 0.0329, 779* |
| tknn5 | Tb20 | -0.0015 | +0.0056 | -0.00702 | 0.00149 | 0.0451 | 0 and 0 | 0.0314, 832* | 0.0341, 868* | 0.0342, 868* | 0.0380, 913* | 0.0387, 925* and 925 | 0.0343, 869* | 0.0323, 845* |
| tknn5 | N10 | +0.0072 | +0.0065 | +0.00071 | 0.00199 | 0.0539 | 0 and 0 | 0.0314, 742* | 0.0341, 777* | 0.0341, 779* | 0.0382, 851* | 0.0397, 879* and 879 | 0.0344, 787* | 0.0328, 758* |
| tknn5 | N20 | +0.0056 | +0.0060 | -0.00041 | 0.00151 | 0.0434 | 0 and 0 | 0.0314, 839* | 0.0341, 879* | 0.0342, 878* | 0.0382, 916* | 0.0376, 923* and 924 | 0.0344, 879* | 0.0322, 857* |
| tknn5 | IS | -0.0141 | +0.0067 | -0.02082 | 0.00092 | 0.0362 | 0 and 0 | 0.0316, 884* | 0.0367, 936 | 0.0370, 942 | 0.0377, 947 | 0.0366, 949 and 949 | 0.0365, 936 | 0.0365, 936 |
| tknn20 | F5 | +0.0044 | +0.0061 | -0.00167 | 0.00111 | 0.0420 | 0 and 0 | 0.0344, 880* | 0.0344, 885* | 0.0344, 886* | 0.0347, 902* | 0.0343, 911* and 912 | 0.0343, 882* | 0.0342, 884* |
| tknn20 | F10 | +0.0028 | +0.0062 | -0.00345 | 0.00084 | 0.0356 | 0 and 0 | 0.0331, 940 | 0.0332, 937 | 0.0332, 937 | 0.0337, 943 | 0.0334, 946 and 946 | 0.0331, 938 | 0.0328, 939 |
| tknn20 | F20 | +0.0005 | +0.0066 | -0.00618 | 0.00071 | 0.0348 | 0 and 0 | 0.0324, 937 | 0.0326, 943 | 0.0326, 942 | 0.0332, 943 | 0.0329, 942 and 943 | 0.0326, 943 | 0.0320, 934* |
| tknn20 | P5 | +0.0029 | +0.0056 | -0.00264 | 0.00116 | 0.0509 | 0 and 0 | 0.0444, 914* | 0.0442, 907* | 0.0442, 908* | 0.0445, 925* | 0.0436, 927* and 930 | 0.0441, 907* | 0.0439, 912* |
| tknn20 | P10 | +0.0002 | +0.0061 | -0.00589 | 0.00093 | 0.0491 | 0 and 0 | 0.0444, 921* | 0.0442, 920* | 0.0442, 920* | 0.0444, 924* | 0.0435, 933* and 933 | 0.0440, 917* | 0.0436, 913* |
| tknn20 | P20 | -0.0025 | +0.0060 | -0.00854 | 0.00079 | 0.0471 | 0 and 0 | 0.0444, 929* | 0.0442, 921* | 0.0442, 921* | 0.0444, 937 | 0.0435, 941 and 943 | 0.0440, 919* | 0.0435, 917* |
| tknn20 | R5 | +0.0030 | +0.0054 | -0.00236 | 0.00098 | 0.0381 | 0 and 0 | 0.0314, 889* | 0.0314, 885* | 0.0315, 883* | 0.0319, 895* | 0.0315, 901* and 901 | 0.0314, 886* | 0.0313, 885* |
| tknn20 | R10 | +0.0027 | +0.0068 | -0.00407 | 0.00082 | 0.0353 | 0 and 0 | 0.0314, 920* | 0.0315, 925* | 0.0315, 924* | 0.0320, 929* | 0.0318, 934* and 935 | 0.0314, 923* | 0.0312, 925* |
| tknn20 | R20 | +0.0005 | +0.0072 | -0.00673 | 0.00066 | 0.0337 | 0 and 0 | 0.0314, 935* | 0.0315, 933* | 0.0315, 932* | 0.0319, 936 | 0.0317, 947 and 947 | 0.0315, 934* | 0.0310, 931* |
| tknn20 | T5 | +0.0024 | +0.0057 | -0.00329 | 0.00092 | 0.0371 | 0 and 0 | 0.0314, 909* | 0.0315, 900* | 0.0315, 901* | 0.0319, 916* | 0.0316, 917* and 917 | 0.0314, 899* | 0.0313, 899* |
| tknn20 | T10 | +0.0008 | +0.0062 | -0.00539 | 0.00071 | 0.0343 | 0 and 0 | 0.0314, 920* | 0.0316, 921* | 0.0316, 922* | 0.0321, 931* | 0.0320, 942 and 942 | 0.0315, 921* | 0.0312, 922* |
| tknn20 | T20 | -0.0026 | +0.0059 | -0.00850 | 0.00061 | 0.0334 | 0 and 0 | 0.0314, 930* | 0.0315, 931* | 0.0316, 933* | 0.0323, 939 | 0.0322, 944 and 944 | 0.0315, 928* | 0.0310, 921* |
| tknn20 | Tb10 | +0.0024 | +0.0063 | -0.00389 | 0.00071 | 0.0344 | 0 and 0 | 0.0314, 925* | 0.0314, 921* | 0.0315, 923* | 0.0317, 926* | 0.0315, 932* and 932 | 0.0314, 922* | 0.0311, 919* |
| tknn20 | Tb20 | +0.0003 | +0.0059 | -0.00565 | 0.00064 | 0.0337 | 0 and 0 | 0.0314, 934* | 0.0314, 930* | 0.0314, 930* | 0.0314, 928* | 0.0313, 938 and 941 | 0.0313, 929* | 0.0309, 927* |
| tknn20 | N10 | +0.0056 | +0.0060 | -0.00039 | 0.00076 | 0.0349 | 0 and 0 | 0.0314, 918* | 0.0315, 922* | 0.0315, 922* | 0.0319, 930* | 0.0314, 938 and 938 | 0.0314, 922* | 0.0311, 916* |
| tknn20 | N20 | +0.0046 | +0.0061 | -0.00155 | 0.00066 | 0.0340 | 0 and 0 | 0.0314, 930* | 0.0314, 927* | 0.0315, 927* | 0.0319, 932* | 0.0310, 934* and 935 | 0.0314, 930* | 0.0309, 922* |
| tknn20 | IS | -0.0125 | +0.0070 | -0.01954 | 0.00048 | 0.0312 | 0 and 0 | 0.0315, 932* | 0.0318, 935* | 0.0318, 935* | 0.0324, 944 | 0.0316, 949 and 950 | 0.0317, 936 | 0.0317, 936 |

### Study A, D2, 200 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0081 | +0.0097 | -0.00164 | 0.00158 | 0.0832 | 0 and 0 | 0.0761, 917* | 0.0750, 913* | 0.0751, 915* | 0.0762, 930* | 0.0724, 933* and 935 | 0.0743, 903* | 0.0737, 909* |
| ridge | F10 | +0.0065 | +0.0088 | -0.00235 | 0.00168 | 0.0815 | 0 and 0 | 0.0729, 915* | 0.0725, 910* | 0.0726, 908* | 0.0740, 932* | 0.0701, 934* and 937 | 0.0719, 902* | 0.0712, 910* |
| ridge | F20 | +0.0045 | +0.0083 | -0.00376 | 0.00137 | 0.0787 | 0 and 0 | 0.0730, 923* | 0.0721, 914* | 0.0722, 916* | 0.0732, 939 | 0.0691, 935* and 941 | 0.0715, 911* | 0.0701, 902* |
| ridge | P5 | +0.0083 | +0.0090 | -0.00070 | 0.00119 | 0.1030 | 0 and 0 | 0.0973, 928* | 0.0945, 915* | 0.0944, 913* | 0.0951, 938 | 0.0896, 940 and 941 | 0.0918, 905* | 0.0935, 909* |
| ridge | P10 | +0.0070 | +0.0087 | -0.00171 | 0.00113 | 0.1029 | 0 and 0 | 0.0973, 932* | 0.0945, 914* | 0.0945, 913* | 0.0951, 939 | 0.0896, 937 and 939 | 0.0919, 906* | 0.0926, 911* |
| ridge | P20 | +0.0055 | +0.0086 | -0.00317 | 0.00109 | 0.1028 | 0 and 0 | 0.0973, 928* | 0.0945, 916* | 0.0944, 913* | 0.0949, 939 | 0.0895, 936 and 939 | 0.0917, 904* | 0.0916, 909* |
| ridge | R5 | +0.0041 | +0.0046 | -0.00047 | 0.00088 | 0.0743 | 0 and 0 | 0.0689, 919* | 0.0676, 917* | 0.0676, 920* | 0.0679, 935* | 0.0648, 935* and 937 | 0.0669, 913* | 0.0666, 912* |
| ridge | R10 | +0.0036 | +0.0048 | -0.00119 | 0.00087 | 0.0742 | 0 and 0 | 0.0689, 922* | 0.0676, 922* | 0.0676, 922* | 0.0679, 936 | 0.0647, 937 and 942 | 0.0669, 914* | 0.0669, 916* |
| ridge | R20 | +0.0023 | +0.0044 | -0.00207 | 0.00082 | 0.0739 | 0 and 0 | 0.0690, 927* | 0.0676, 922* | 0.0676, 922* | 0.0678, 936 | 0.0647, 936 and 941 | 0.0669, 913* | 0.0661, 917* |
| ridge | T5 | +0.0030 | +0.0038 | -0.00075 | 0.00078 | 0.0737 | 0 and 0 | 0.0689, 929* | 0.0676, 922* | 0.0676, 922* | 0.0679, 935* | 0.0647, 938 and 941 | 0.0669, 920* | 0.0666, 920* |
| ridge | T10 | +0.0020 | +0.0033 | -0.00135 | 0.00071 | 0.0734 | 0 and 0 | 0.0690, 930* | 0.0676, 926* | 0.0676, 927* | 0.0678, 939 | 0.0647, 943 and 945 | 0.0669, 921* | 0.0669, 922* |
| ridge | T20 | +0.0002 | +0.0031 | -0.00289 | 0.00067 | 0.0734 | 0 and 0 | 0.0690, 931* | 0.0676, 931* | 0.0675, 931* | 0.0677, 939 | 0.0646, 941 and 941 | 0.0668, 920* | 0.0660, 919* |
| ridge | Tb10 | +0.0036 | +0.0037 | -0.00006 | 0.00074 | 0.0733 | 0 and 0 | 0.0689, 928* | 0.0676, 924* | 0.0676, 925* | 0.0679, 941 | 0.0648, 939 and 940 | 0.0670, 918* | 0.0669, 921* |
| ridge | Tb20 | +0.0030 | +0.0035 | -0.00055 | 0.00071 | 0.0734 | 0 and 0 | 0.0689, 931* | 0.0676, 928* | 0.0676, 928* | 0.0678, 938 | 0.0647, 942 and 945 | 0.0669, 919* | 0.0660, 920* |
| ridge | N10 | +0.0044 | +0.0042 | +0.00025 | 0.00086 | 0.0743 | 0 and 0 | 0.0689, 924* | 0.0676, 917* | 0.0676, 918* | 0.0678, 930* | 0.0647, 930* and 932 | 0.0669, 915* | 0.0668, 913* |
| ridge | N20 | +0.0037 | +0.0036 | +0.00001 | 0.00074 | 0.0735 | 0 and 0 | 0.0689, 929* | 0.0676, 923* | 0.0676, 927* | 0.0678, 939 | 0.0647, 938 and 942 | 0.0669, 919* | 0.0660, 916* |
| ridge | IS | -0.0055 | +0.0027 | -0.00823 | 0.00061 | 0.0730 | 0 and 0 | 0.0691, 930* | 0.0675, 929* | 0.0675, 927* | 0.0677, 938 | 0.0646, 938 and 939 | 0.0668, 925* | 0.0668, 925* |
| tknn5 | F5 | +0.0163 | +0.0260 | -0.00971 | 0.00376 | 0.1120 | 0 and 0 | 0.0757, 805* | 0.0780, 818* | 0.0784, 820* | 0.0836, 877* | 0.0804, 875* and 878 | 0.0778, 818* | 0.0758, 813* |
| tknn5 | F10 | +0.0147 | +0.0235 | -0.00878 | 0.00318 | 0.1012 | 0 and 0 | 0.0723, 825* | 0.0754, 839* | 0.0758, 842* | 0.0821, 895* | 0.0783, 889* and 892 | 0.0753, 838* | 0.0722, 819* |
| tknn5 | F20 | +0.0054 | +0.0229 | -0.01755 | 0.00257 | 0.0932 | 0 and 0 | 0.0725, 855* | 0.0755, 870* | 0.0759, 871* | 0.0820, 921* | 0.0771, 921* and 925 | 0.0752, 864* | 0.0712, 850* |
| tknn5 | P5 | +0.0133 | +0.0237 | -0.01045 | 0.00399 | 0.1343 | 0 and 0 | 0.0965, 832* | 0.0971, 831* | 0.0974, 833* | 0.1025, 890* | 0.0967, 879* and 884 | 0.0958, 822* | 0.0947, 828* |
| tknn5 | P10 | +0.0054 | +0.0245 | -0.01916 | 0.00328 | 0.1248 | 0 and 0 | 0.0968, 847* | 0.0975, 861* | 0.0978, 858* | 0.1045, 911* | 0.0976, 902* and 904 | 0.0966, 847* | 0.0936, 836* |
| tknn5 | P20 | -0.0069 | +0.0293 | -0.03620 | 0.00293 | 0.1178 | 0 and 0 | 0.0971, 891* | 0.0975, 888* | 0.0979, 889* | 0.1041, 928* | 0.0969, 923* and 924 | 0.0962, 875* | 0.0924, 875* |
| tknn5 | R5 | +0.0182 | +0.0251 | -0.00686 | 0.00336 | 0.1050 | 0 and 0 | 0.0686, 793* | 0.0709, 804* | 0.0712, 803* | 0.0770, 869* | 0.0745, 868* and 874 | 0.0708, 803* | 0.0688, 790* |
| tknn5 | R10 | +0.0090 | +0.0213 | -0.01224 | 0.00285 | 0.0960 | 0 and 0 | 0.0688, 845* | 0.0714, 857* | 0.0717, 858* | 0.0781, 909* | 0.0751, 898* and 901 | 0.0714, 852* | 0.0685, 842* |
| tknn5 | R20 | +0.0007 | +0.0224 | -0.02167 | 0.00237 | 0.0918 | 0 and 0 | 0.0689, 854* | 0.0713, 861* | 0.0716, 864* | 0.0784, 913* | 0.0742, 907* and 910 | 0.0713, 857* | 0.0674, 841* |
| tknn5 | T5 | +0.0149 | +0.0249 | -0.01005 | 0.00315 | 0.0992 | 0 and 0 | 0.0687, 826* | 0.0713, 838* | 0.0716, 837* | 0.0782, 892* | 0.0753, 892* and 893 | 0.0713, 833* | 0.0689, 823* |
| tknn5 | T10 | +0.0002 | +0.0206 | -0.02041 | 0.00259 | 0.0960 | 0 and 0 | 0.0687, 840* | 0.0719, 859* | 0.0722, 857* | 0.0801, 908* | 0.0759, 910* and 915 | 0.0720, 860* | 0.0681, 837* |
| tknn5 | T20 | -0.0152 | +0.0212 | -0.03642 | 0.00234 | 0.0924 | 0 and 0 | 0.0690, 846* | 0.0730, 861* | 0.0733, 866* | 0.0825, 925* | 0.0773, 918* and 923 | 0.0734, 867* | 0.0670, 822* |
| tknn5 | Tb10 | +0.0177 | +0.0238 | -0.00606 | 0.00258 | 0.0943 | 0 and 0 | 0.0687, 843* | 0.0703, 851* | 0.0706, 852* | 0.0739, 891* | 0.0718, 890* and 893 | 0.0701, 846* | 0.0681, 836* |
| tknn5 | Tb20 | +0.0104 | +0.0195 | -0.00913 | 0.00215 | 0.0877 | 0 and 0 | 0.0687, 872* | 0.0692, 869* | 0.0694, 869* | 0.0727, 910* | 0.0700, 906* and 910 | 0.0686, 869* | 0.0669, 862* |
| tknn5 | N10 | +0.0238 | +0.0221 | +0.00170 | 0.00264 | 0.0940 | 0 and 0 | 0.0684, 827* | 0.0700, 838* | 0.0703, 837* | 0.0728, 876* | 0.0698, 867* and 874 | 0.0697, 835* | 0.0679, 823* |
| tknn5 | N20 | +0.0170 | +0.0224 | -0.00538 | 0.00237 | 0.0919 | 0 and 0 | 0.0687, 844* | 0.0693, 844* | 0.0696, 842* | 0.0700, 865* | 0.0693, 873* and 881 | 0.0687, 842* | 0.0670, 826* |
| tknn5 | IS | -0.0503 | +0.0237 | -0.07400 | 0.00207 | 0.0855 | 0 and 0 | 0.0695, 821* | 0.0778, 873* | 0.0789, 879* | 0.0812, 900* | 0.0768, 907* and 907 | 0.0771, 866* | 0.0771, 866* |
| tknn20 | F5 | +0.0148 | +0.0182 | -0.00339 | 0.00205 | 0.0880 | 0 and 0 | 0.0760, 892* | 0.0755, 891* | 0.0756, 889* | 0.0771, 928* | 0.0734, 923* and 925 | 0.0748, 885* | 0.0741, 887* |
| tknn20 | F10 | +0.0112 | +0.0174 | -0.00616 | 0.00190 | 0.0839 | 0 and 0 | 0.0728, 906* | 0.0728, 898* | 0.0729, 903* | 0.0748, 927* | 0.0710, 925* and 930 | 0.0721, 892* | 0.0712, 897* |
| tknn20 | F20 | +0.0072 | +0.0168 | -0.00966 | 0.00163 | 0.0803 | 0 and 0 | 0.0729, 919* | 0.0725, 916* | 0.0726, 911* | 0.0737, 935* | 0.0698, 935* and 938 | 0.0718, 912* | 0.0703, 905* |
| tknn20 | P5 | +0.0146 | +0.0203 | -0.00564 | 0.00195 | 0.1097 | 0 and 0 | 0.0970, 900* | 0.0951, 895* | 0.0951, 890* | 0.0963, 927* | 0.0908, 918* and 922 | 0.0928, 884* | 0.0937, 888* |
| tknn20 | P10 | +0.0109 | +0.0194 | -0.00848 | 0.00181 | 0.1078 | 0 and 0 | 0.0972, 918* | 0.0952, 908* | 0.0953, 908* | 0.0961, 931* | 0.0906, 928* and 929 | 0.0929, 898* | 0.0928, 900* |
| tknn20 | P20 | +0.0058 | +0.0202 | -0.01443 | 0.00168 | 0.1056 | 0 and 0 | 0.0973, 915* | 0.0950, 909* | 0.0950, 910* | 0.0953, 932* | 0.0901, 926* and 929 | 0.0926, 901* | 0.0919, 899* |
| tknn20 | R5 | +0.0118 | +0.0162 | -0.00434 | 0.00160 | 0.0819 | 0 and 0 | 0.0686, 896* | 0.0678, 885* | 0.0678, 892* | 0.0686, 921* | 0.0658, 918* and 921 | 0.0672, 880* | 0.0667, 886* |
| tknn20 | R10 | +0.0097 | +0.0157 | -0.00595 | 0.00150 | 0.0804 | 0 and 0 | 0.0688, 907* | 0.0681, 896* | 0.0682, 895* | 0.0689, 924* | 0.0660, 925* and 931 | 0.0675, 890* | 0.0670, 892* |
| tknn20 | R20 | +0.0053 | +0.0152 | -0.00987 | 0.00130 | 0.0779 | 0 and 0 | 0.0689, 914* | 0.0680, 908* | 0.0681, 911* | 0.0686, 934* | 0.0656, 930* and 934 | 0.0676, 900* | 0.0662, 900* |
| tknn20 | T5 | +0.0098 | +0.0160 | -0.00620 | 0.00153 | 0.0809 | 0 and 0 | 0.0688, 905* | 0.0678, 899* | 0.0678, 900* | 0.0684, 918* | 0.0658, 920* and 922 | 0.0672, 891* | 0.0667, 897* |
| tknn20 | T10 | +0.0041 | +0.0144 | -0.01029 | 0.00148 | 0.0816 | 0 and 0 | 0.0689, 894* | 0.0679, 889* | 0.0679, 889* | 0.0688, 919* | 0.0662, 913* and 919 | 0.0672, 889* | 0.0669, 884* |
| tknn20 | T20 | -0.0049 | +0.0130 | -0.01793 | 0.00133 | 0.0803 | 0 and 0 | 0.0690, 908* | 0.0679, 900* | 0.0679, 899* | 0.0699, 926* | 0.0669, 921* and 926 | 0.0673, 895* | 0.0661, 896* |
| tknn20 | Tb10 | +0.0112 | +0.0142 | -0.00300 | 0.00143 | 0.0792 | 0 and 0 | 0.0688, 903* | 0.0679, 893* | 0.0679, 892* | 0.0678, 915* | 0.0654, 920* and 924 | 0.0672, 888* | 0.0669, 890* |
| tknn20 | Tb20 | +0.0083 | +0.0132 | -0.00487 | 0.00138 | 0.0795 | 0 and 0 | 0.0689, 907* | 0.0678, 897* | 0.0678, 894* | 0.0677, 917* | 0.0653, 920* and 924 | 0.0672, 891* | 0.0661, 886* |
| tknn20 | N10 | +0.0137 | +0.0155 | -0.00184 | 0.00156 | 0.0816 | 0 and 0 | 0.0686, 897* | 0.0676, 887* | 0.0676, 887* | 0.0685, 918* | 0.0649, 909* and 912 | 0.0670, 886* | 0.0667, 887* |
| tknn20 | N20 | +0.0111 | +0.0138 | -0.00267 | 0.00148 | 0.0801 | 0 and 0 | 0.0689, 905* | 0.0679, 895* | 0.0679, 894* | 0.0674, 913* | 0.0652, 920* and 922 | 0.0673, 889* | 0.0661, 889* |
| tknn20 | IS | -0.0259 | +0.0160 | -0.04191 | 0.00114 | 0.0750 | 0 and 0 | 0.0692, 902* | 0.0680, 892* | 0.0679, 890* | 0.0694, 921* | 0.0661, 923* and 926 | 0.0674, 890* | 0.0674, 890* |

### Study A, D2, 500 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0021 | +0.0034 | -0.00128 | 0.00057 | 0.0488 | 0 and 0 | 0.0481, 939 | 0.0477, 941 | 0.0478, 940 | 0.0478, 954 | 0.0463, 950 and 952 | 0.0476, 935* | 0.0473, 934* |
| ridge | F10 | +0.0034 | +0.0041 | -0.00073 | 0.00061 | 0.0468 | 0 and 0 | 0.0462, 941 | 0.0460, 940 | 0.0460, 940 | 0.0459, 941 | 0.0447, 943 and 944 | 0.0458, 938 | 0.0452, 937 |
| ridge | F20 | +0.0022 | +0.0043 | -0.00204 | 0.00056 | 0.0461 | 0 and 0 | 0.0457, 949 | 0.0455, 950 | 0.0455, 949 | 0.0454, 951 | 0.0442, 950 and 952 | 0.0453, 948 | 0.0447, 943 |
| ridge | P5 | +0.0012 | +0.0020 | -0.00077 | 0.00045 | 0.0623 | 0 and 0 | 0.0620, 937 | 0.0611, 936 | 0.0610, 934* | 0.0612, 953 | 0.0588, 951 and 954 | 0.0609, 934* | 0.0604, 935* |
| ridge | P10 | +0.0009 | +0.0018 | -0.00090 | 0.00044 | 0.0622 | 0 and 0 | 0.0620, 940 | 0.0610, 936 | 0.0610, 935* | 0.0612, 956 | 0.0588, 953 and 954 | 0.0609, 933* | 0.0604, 937 |
| ridge | P20 | +0.0005 | +0.0018 | -0.00127 | 0.00043 | 0.0622 | 0 and 0 | 0.0620, 941 | 0.0610, 935* | 0.0610, 937 | 0.0612, 957 | 0.0588, 953 and 955 | 0.0609, 934* | 0.0597, 934* |
| ridge | R5 | +0.0009 | +0.0011 | -0.00027 | 0.00032 | 0.0441 | 0 and 0 | 0.0438, 948 | 0.0435, 940 | 0.0435, 940 | 0.0434, 943 | 0.0423, 948 and 949 | 0.0433, 941 | 0.0430, 939 |
| ridge | R10 | +0.0009 | +0.0013 | -0.00042 | 0.00033 | 0.0442 | 0 and 0 | 0.0438, 947 | 0.0435, 944 | 0.0435, 943 | 0.0434, 952 | 0.0423, 954 and 955 | 0.0434, 944 | 0.0429, 939 |
| ridge | R20 | +0.0006 | +0.0012 | -0.00057 | 0.00031 | 0.0442 | 0 and 0 | 0.0438, 947 | 0.0435, 942 | 0.0435, 941 | 0.0434, 950 | 0.0423, 955 and 955 | 0.0434, 943 | 0.0428, 940 |
| ridge | T5 | +0.0006 | +0.0008 | -0.00021 | 0.00030 | 0.0440 | 0 and 0 | 0.0438, 950 | 0.0435, 940 | 0.0435, 938 | 0.0434, 945 | 0.0422, 950 and 951 | 0.0433, 941 | 0.0430, 938 |
| ridge | T10 | +0.0003 | +0.0006 | -0.00032 | 0.00027 | 0.0438 | 0 and 0 | 0.0438, 950 | 0.0435, 942 | 0.0435, 942 | 0.0434, 950 | 0.0423, 955 and 956 | 0.0433, 944 | 0.0429, 939 |
| ridge | T20 | -0.0001 | +0.0005 | -0.00063 | 0.00026 | 0.0439 | 0 and 0 | 0.0438, 950 | 0.0435, 942 | 0.0435, 942 | 0.0434, 947 | 0.0422, 951 and 953 | 0.0433, 946 | 0.0428, 942 |
| ridge | Tb10 | +0.0006 | +0.0007 | -0.00008 | 0.00028 | 0.0439 | 0 and 0 | 0.0438, 949 | 0.0435, 943 | 0.0435, 942 | 0.0434, 950 | 0.0423, 952 and 955 | 0.0433, 944 | 0.0429, 941 |
| ridge | Tb20 | +0.0005 | +0.0006 | -0.00004 | 0.00027 | 0.0439 | 0 and 0 | 0.0438, 950 | 0.0435, 943 | 0.0435, 943 | 0.0434, 949 | 0.0422, 952 and 953 | 0.0433, 947 | 0.0428, 942 |
| ridge | N10 | +0.0011 | +0.0012 | -0.00009 | 0.00033 | 0.0442 | 0 and 0 | 0.0438, 948 | 0.0435, 938 | 0.0435, 938 | 0.0434, 945 | 0.0422, 950 and 952 | 0.0433, 937 | 0.0429, 941 |
| ridge | N20 | +0.0008 | +0.0007 | +0.00004 | 0.00028 | 0.0439 | 0 and 0 | 0.0438, 950 | 0.0435, 942 | 0.0435, 942 | 0.0434, 949 | 0.0423, 955 and 956 | 0.0433, 942 | 0.0428, 942 |
| ridge | IS | -0.0033 | +0.0004 | -0.00372 | 0.00025 | 0.0436 | 0 and 0 | 0.0438, 950 | 0.0435, 945 | 0.0435, 945 | 0.0434, 949 | 0.0422, 950 and 951 | 0.0434, 948 | 0.0434, 948 |
| tknn5 | F5 | +0.0187 | +0.0220 | -0.00327 | 0.00322 | 0.0876 | 0 and 0 | 0.0478, 724* | 0.0509, 747* | 0.0510, 748* | 0.0552, 804* | 0.0559, 822* and 828 | 0.0512, 746* | 0.0493, 733* |
| tknn5 | F10 | +0.0173 | +0.0223 | -0.00499 | 0.00243 | 0.0718 | 0 and 0 | 0.0460, 785* | 0.0491, 813* | 0.0493, 815* | 0.0537, 850* | 0.0543, 873* and 877 | 0.0493, 815* | 0.0470, 798* |
| tknn5 | F20 | +0.0133 | +0.0237 | -0.01043 | 0.00201 | 0.0621 | 0 and 0 | 0.0454, 838* | 0.0490, 873* | 0.0492, 876* | 0.0547, 918* | 0.0538, 920* and 920 | 0.0492, 879* | 0.0459, 844* |
| tknn5 | P5 | +0.0202 | +0.0201 | +0.00008 | 0.00340 | 0.0986 | 0 and 0 | 0.0616, 770* | 0.0642, 785* | 0.0644, 784* | 0.0688, 848* | 0.0675, 850* and 853 | 0.0639, 784* | 0.0624, 771* |
| tknn5 | P10 | +0.0150 | +0.0195 | -0.00456 | 0.00267 | 0.0849 | 0 and 0 | 0.0616, 832* | 0.0649, 851* | 0.0651, 851* | 0.0708, 901* | 0.0691, 898* and 900 | 0.0646, 846* | 0.0618, 837* |
| tknn5 | P20 | +0.0045 | +0.0246 | -0.02004 | 0.00221 | 0.0749 | 0 and 0 | 0.0618, 899* | 0.0650, 910* | 0.0652, 912* | 0.0714, 945 | 0.0684, 939 and 943 | 0.0647, 913* | 0.0610, 891* |
| tknn5 | R5 | +0.0195 | +0.0207 | -0.00115 | 0.00315 | 0.0814 | 0 and 0 | 0.0433, 710* | 0.0460, 738* | 0.0461, 740* | 0.0502, 793* | 0.0512, 810* and 813 | 0.0463, 739* | 0.0449, 726* |
| tknn5 | R10 | +0.0206 | +0.0208 | -0.00019 | 0.00251 | 0.0727 | 0 and 0 | 0.0435, 750* | 0.0468, 781* | 0.0470, 783* | 0.0519, 837* | 0.0530, 851* and 852 | 0.0472, 783* | 0.0447, 755* |
| tknn5 | R20 | +0.0152 | +0.0224 | -0.00719 | 0.00200 | 0.0616 | 0 and 0 | 0.0435, 823* | 0.0471, 853* | 0.0473, 857* | 0.0528, 903* | 0.0526, 915* and 918 | 0.0475, 854* | 0.0439, 828* |
| tknn5 | T5 | +0.0187 | +0.0220 | -0.00323 | 0.00288 | 0.0754 | 0 and 0 | 0.0433, 728* | 0.0462, 772* | 0.0463, 773* | 0.0508, 826* | 0.0517, 845* and 851 | 0.0466, 772* | 0.0450, 755* |
| tknn5 | T10 | +0.0157 | +0.0227 | -0.00703 | 0.00208 | 0.0636 | 0 and 0 | 0.0436, 796* | 0.0473, 835* | 0.0475, 837* | 0.0532, 901* | 0.0529, 897* and 898 | 0.0478, 836* | 0.0448, 819* |
| tknn5 | T20 | +0.0035 | +0.0215 | -0.01793 | 0.00173 | 0.0578 | 0 and 0 | 0.0436, 857* | 0.0478, 888* | 0.0479, 889* | 0.0534, 927* | 0.0518, 926* and 928 | 0.0483, 890* | 0.0440, 858* |
| tknn5 | Tb10 | +0.0227 | +0.0221 | +0.00062 | 0.00214 | 0.0638 | 0 and 0 | 0.0435, 779* | 0.0465, 815* | 0.0467, 818* | 0.0509, 860* | 0.0514, 883* and 885 | 0.0467, 815* | 0.0447, 798* |
| tknn5 | Tb20 | +0.0193 | +0.0219 | -0.00258 | 0.00170 | 0.0585 | 0 and 0 | 0.0436, 830* | 0.0463, 855* | 0.0464, 857* | 0.0495, 901* | 0.0497, 913* and 913 | 0.0463, 860* | 0.0441, 838* |
| tknn5 | N10 | +0.0242 | +0.0214 | +0.00278 | 0.00221 | 0.0669 | 0 and 0 | 0.0434, 783* | 0.0466, 815* | 0.0467, 814* | 0.0510, 861* | 0.0506, 872* and 873 | 0.0467, 814* | 0.0447, 797* |
| tknn5 | N20 | +0.0248 | +0.0228 | +0.00199 | 0.00176 | 0.0603 | 0 and 0 | 0.0436, 799* | 0.0464, 823* | 0.0466, 824* | 0.0482, 867* | 0.0477, 861* and 864 | 0.0465, 824* | 0.0440, 803* |
| tknn5 | IS | -0.0513 | +0.0249 | -0.07627 | 0.00131 | 0.0529 | 0 and 0 | 0.0443, 747* | 0.0509, 814* | 0.0514, 814* | 0.0526, 845* | 0.0507, 843* and 845 | 0.0505, 811* | 0.0505, 811* |
| tknn20 | F5 | +0.0141 | +0.0155 | -0.00146 | 0.00131 | 0.0564 | 0 and 0 | 0.0479, 882* | 0.0481, 883* | 0.0481, 882* | 0.0485, 897* | 0.0473, 900* and 904 | 0.0479, 884* | 0.0475, 878* |
| tknn20 | F10 | +0.0134 | +0.0159 | -0.00252 | 0.00108 | 0.0521 | 0 and 0 | 0.0460, 901* | 0.0462, 900* | 0.0463, 900* | 0.0468, 907* | 0.0458, 920* and 921 | 0.0461, 901* | 0.0454, 895* |
| tknn20 | F20 | +0.0097 | +0.0163 | -0.00660 | 0.00098 | 0.0500 | 0 and 0 | 0.0455, 915* | 0.0458, 918* | 0.0458, 920* | 0.0463, 930* | 0.0455, 928* and 929 | 0.0456, 915* | 0.0448, 908* |
| tknn20 | P5 | +0.0139 | +0.0165 | -0.00256 | 0.00142 | 0.0688 | 0 and 0 | 0.0618, 917* | 0.0614, 909* | 0.0614, 908* | 0.0620, 924* | 0.0598, 926* and 927 | 0.0611, 907* | 0.0607, 908* |
| tknn20 | P10 | +0.0108 | +0.0149 | -0.00416 | 0.00125 | 0.0679 | 0 and 0 | 0.0617, 920* | 0.0613, 920* | 0.0613, 919* | 0.0618, 932* | 0.0597, 936 and 939 | 0.0610, 922* | 0.0604, 916* |
| tknn20 | P20 | +0.0071 | +0.0153 | -0.00825 | 0.00105 | 0.0649 | 0 and 0 | 0.0618, 936 | 0.0613, 928* | 0.0613, 927* | 0.0617, 941 | 0.0596, 942 and 944 | 0.0610, 929* | 0.0597, 926* |
| tknn20 | R5 | +0.0144 | +0.0136 | +0.00075 | 0.00114 | 0.0507 | 0 and 0 | 0.0436, 905* | 0.0437, 902* | 0.0438, 902* | 0.0442, 918* | 0.0434, 921* and 925 | 0.0436, 904* | 0.0432, 897* |
| tknn20 | R10 | +0.0140 | +0.0156 | -0.00160 | 0.00101 | 0.0501 | 0 and 0 | 0.0437, 909* | 0.0439, 908* | 0.0439, 908* | 0.0444, 914* | 0.0436, 917* and 919 | 0.0437, 910* | 0.0432, 908* |
| tknn20 | R20 | +0.0112 | +0.0152 | -0.00396 | 0.00091 | 0.0487 | 0 and 0 | 0.0436, 917* | 0.0437, 914* | 0.0438, 915* | 0.0443, 922* | 0.0435, 924* and 925 | 0.0436, 916* | 0.0429, 912* |
| tknn20 | T5 | +0.0137 | +0.0138 | -0.00014 | 0.00104 | 0.0498 | 0 and 0 | 0.0436, 894* | 0.0438, 899* | 0.0438, 899* | 0.0443, 916* | 0.0435, 915* and 917 | 0.0436, 893* | 0.0432, 893* |
| tknn20 | T10 | +0.0111 | +0.0146 | -0.00353 | 0.00092 | 0.0491 | 0 and 0 | 0.0437, 915* | 0.0438, 913* | 0.0439, 913* | 0.0443, 929* | 0.0438, 929* and 932 | 0.0437, 914* | 0.0431, 909* |
| tknn20 | T20 | +0.0051 | +0.0130 | -0.00788 | 0.00091 | 0.0492 | 0 and 0 | 0.0436, 911* | 0.0437, 909* | 0.0437, 907* | 0.0447, 928* | 0.0441, 925* and 926 | 0.0435, 905* | 0.0428, 901* |
| tknn20 | Tb10 | +0.0144 | +0.0151 | -0.00075 | 0.00094 | 0.0492 | 0 and 0 | 0.0436, 898* | 0.0438, 897* | 0.0438, 896* | 0.0438, 908* | 0.0432, 914* and 916 | 0.0436, 897* | 0.0430, 891* |
| tknn20 | Tb20 | +0.0118 | +0.0129 | -0.00110 | 0.00088 | 0.0483 | 0 and 0 | 0.0437, 918* | 0.0437, 910* | 0.0437, 911* | 0.0436, 916* | 0.0432, 927* and 929 | 0.0436, 909* | 0.0429, 913* |
| tknn20 | N10 | +0.0155 | +0.0146 | +0.00096 | 0.00099 | 0.0515 | 0 and 0 | 0.0436, 886* | 0.0438, 886* | 0.0438, 888* | 0.0442, 902* | 0.0432, 905* and 907 | 0.0437, 890* | 0.0431, 884* |
| tknn20 | N20 | +0.0146 | +0.0151 | -0.00054 | 0.00090 | 0.0506 | 0 and 0 | 0.0437, 893* | 0.0438, 888* | 0.0438, 888* | 0.0441, 903* | 0.0428, 904* and 907 | 0.0436, 891* | 0.0429, 883* |
| tknn20 | IS | -0.0270 | +0.0157 | -0.04266 | 0.00070 | 0.0444 | 0 and 0 | 0.0441, 900* | 0.0441, 893* | 0.0441, 892* | 0.0451, 901* | 0.0438, 913* and 914 | 0.0441, 892* | 0.0441, 892* |

### Study A, D2, 1000 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0003 | +0.0004 | -0.00009 | 0.00025 | 0.0339 | 0 and 0 | 0.0342, 946 | 0.0340, 940 | 0.0340, 940 | 0.0340, 938 | 0.0331, 942 and 944 | 0.0339, 940 | 0.0339, 941 |
| ridge | F10 | +0.0015 | +0.0017 | -0.00020 | 0.00027 | 0.0331 | 0 and 0 | 0.0328, 943 | 0.0327, 941 | 0.0327, 941 | 0.0327, 945 | 0.0319, 950 and 951 | 0.0326, 939 | 0.0325, 935* |
| ridge | F20 | +0.0020 | +0.0022 | -0.00020 | 0.00027 | 0.0325 | 0 and 0 | 0.0321, 944 | 0.0320, 937 | 0.0320, 937 | 0.0320, 940 | 0.0313, 939 and 940 | 0.0319, 938 | 0.0316, 935* |
| ridge | P5 | -0.0022 | -0.0021 | -0.00012 | 0.00021 | 0.0443 | 0 and 0 | 0.0440, 954 | 0.0435, 947 | 0.0435, 946 | 0.0435, 953 | 0.0422, 950 and 952 | 0.0434, 945 | 0.0432, 947 |
| ridge | P10 | -0.0023 | -0.0022 | -0.00015 | 0.00020 | 0.0443 | 0 and 0 | 0.0440, 952 | 0.0435, 945 | 0.0435, 944 | 0.0435, 952 | 0.0422, 948 and 950 | 0.0434, 944 | 0.0431, 946 |
| ridge | P20 | -0.0024 | -0.0022 | -0.00023 | 0.00020 | 0.0443 | 0 and 0 | 0.0440, 951 | 0.0435, 946 | 0.0435, 945 | 0.0435, 952 | 0.0422, 947 and 949 | 0.0434, 945 | 0.0430, 947 |
| ridge | R5 | +0.0005 | +0.0007 | -0.00012 | 0.00016 | 0.0319 | 0 and 0 | 0.0312, 947 | 0.0309, 940 | 0.0309, 940 | 0.0308, 946 | 0.0301, 946 and 947 | 0.0308, 941 | 0.0308, 944 |
| ridge | R10 | +0.0005 | +0.0007 | -0.00016 | 0.00016 | 0.0318 | 0 and 0 | 0.0312, 947 | 0.0309, 942 | 0.0309, 941 | 0.0308, 946 | 0.0301, 945 and 945 | 0.0309, 940 | 0.0307, 940 |
| ridge | R20 | +0.0004 | +0.0006 | -0.00018 | 0.00015 | 0.0318 | 0 and 0 | 0.0312, 950 | 0.0309, 943 | 0.0309, 943 | 0.0308, 948 | 0.0301, 946 and 947 | 0.0309, 940 | 0.0306, 941 |
| ridge | T5 | +0.0004 | +0.0005 | -0.00009 | 0.00014 | 0.0318 | 0 and 0 | 0.0312, 945 | 0.0309, 940 | 0.0309, 941 | 0.0308, 945 | 0.0301, 946 and 946 | 0.0308, 940 | 0.0308, 944 |
| ridge | T10 | +0.0002 | +0.0003 | -0.00012 | 0.00013 | 0.0318 | 0 and 0 | 0.0312, 946 | 0.0309, 942 | 0.0309, 941 | 0.0308, 950 | 0.0301, 949 and 950 | 0.0309, 943 | 0.0307, 946 |
| ridge | T20 | +0.0001 | +0.0003 | -0.00018 | 0.00012 | 0.0318 | 0 and 0 | 0.0312, 947 | 0.0309, 945 | 0.0309, 945 | 0.0308, 947 | 0.0301, 948 and 950 | 0.0309, 945 | 0.0306, 945 |
| ridge | Tb10 | +0.0003 | +0.0004 | -0.00004 | 0.00013 | 0.0318 | 0 and 0 | 0.0312, 949 | 0.0309, 942 | 0.0309, 941 | 0.0308, 949 | 0.0301, 946 and 948 | 0.0309, 944 | 0.0307, 946 |
| ridge | Tb20 | +0.0003 | +0.0003 | -0.00005 | 0.00012 | 0.0318 | 0 and 0 | 0.0312, 950 | 0.0309, 943 | 0.0309, 943 | 0.0308, 948 | 0.0301, 950 and 951 | 0.0309, 943 | 0.0305, 944 |
| ridge | N10 | +0.0005 | +0.0006 | -0.00011 | 0.00016 | 0.0318 | 0 and 0 | 0.0312, 947 | 0.0309, 943 | 0.0309, 944 | 0.0308, 944 | 0.0301, 944 and 945 | 0.0309, 943 | 0.0307, 941 |
| ridge | N20 | +0.0003 | +0.0004 | -0.00007 | 0.00013 | 0.0318 | 0 and 0 | 0.0312, 949 | 0.0309, 944 | 0.0309, 945 | 0.0308, 949 | 0.0301, 948 and 949 | 0.0309, 946 | 0.0305, 944 |
| ridge | IS | -0.0016 | +0.0002 | -0.00176 | 0.00011 | 0.0318 | 0 and 0 | 0.0312, 942 | 0.0309, 946 | 0.0309, 947 | 0.0308, 945 | 0.0301, 946 and 946 | 0.0309, 946 | 0.0309, 946 |
| tknn5 | F5 | +0.0191 | +0.0244 | -0.00532 | 0.00337 | 0.0799 | 0 and 0 | 0.0340, 590* | 0.0368, 630* | 0.0368, 630* | 0.0404, 688* | 0.0423, 728* and 732 | 0.0373, 643* | 0.0358, 615* |
| tknn5 | F10 | +0.0201 | +0.0265 | -0.00640 | 0.00240 | 0.0635 | 0 and 0 | 0.0326, 678* | 0.0358, 709* | 0.0358, 710* | 0.0401, 770* | 0.0422, 798* and 800 | 0.0363, 713* | 0.0339, 693* |
| tknn5 | F20 | +0.0216 | +0.0275 | -0.00585 | 0.00179 | 0.0514 | 0 and 0 | 0.0320, 753* | 0.0354, 798* | 0.0355, 799* | 0.0402, 862* | 0.0416, 883* and 885 | 0.0360, 800* | 0.0330, 768* |
| tknn5 | P5 | +0.0181 | +0.0269 | -0.00880 | 0.00334 | 0.0860 | 0 and 0 | 0.0435, 697* | 0.0458, 727* | 0.0459, 729* | 0.0498, 778* | 0.0509, 799* and 801 | 0.0461, 731* | 0.0449, 718* |
| tknn5 | P10 | +0.0159 | +0.0258 | -0.00989 | 0.00252 | 0.0710 | 0 and 0 | 0.0436, 771* | 0.0464, 789* | 0.0465, 790* | 0.0511, 850* | 0.0521, 869* and 869 | 0.0466, 792* | 0.0445, 776* |
| tknn5 | P20 | +0.0118 | +0.0258 | -0.01402 | 0.00198 | 0.0612 | 0 and 0 | 0.0438, 829* | 0.0469, 856* | 0.0470, 854* | 0.0525, 906* | 0.0522, 910* and 916 | 0.0471, 855* | 0.0441, 827* |
| tknn5 | R5 | +0.0220 | +0.0281 | -0.00610 | 0.00314 | 0.0772 | 0 and 0 | 0.0308, 571* | 0.0334, 602* | 0.0335, 603* | 0.0373, 648* | 0.0394, 688* and 688 | 0.0340, 606* | 0.0325, 588* |
| tknn5 | R10 | +0.0206 | +0.0280 | -0.00744 | 0.00246 | 0.0629 | 0 and 0 | 0.0308, 633* | 0.0338, 675* | 0.0339, 676* | 0.0383, 751* | 0.0406, 799* and 801 | 0.0345, 681* | 0.0324, 652* |
| tknn5 | R20 | +0.0185 | +0.0279 | -0.00938 | 0.00177 | 0.0498 | 0 and 0 | 0.0309, 736* | 0.0342, 798* | 0.0342, 800* | 0.0390, 861* | 0.0407, 889* and 892 | 0.0348, 809* | 0.0319, 758* |
| tknn5 | T5 | +0.0215 | +0.0280 | -0.00649 | 0.00274 | 0.0683 | 0 and 0 | 0.0308, 600* | 0.0337, 643* | 0.0337, 643* | 0.0378, 707* | 0.0401, 749* and 751 | 0.0343, 644* | 0.0326, 618* |
| tknn5 | T10 | +0.0201 | +0.0280 | -0.00785 | 0.00192 | 0.0538 | 0 and 0 | 0.0309, 710* | 0.0343, 756* | 0.0344, 756* | 0.0392, 836* | 0.0410, 860* and 862 | 0.0351, 765* | 0.0326, 729* |
| tknn5 | T20 | +0.0140 | +0.0261 | -0.01207 | 0.00140 | 0.0436 | 0 and 0 | 0.0309, 819* | 0.0346, 870* | 0.0347, 870* | 0.0396, 929* | 0.0393, 932* and 932 | 0.0352, 878* | 0.0319, 838* |
| tknn5 | Tb10 | +0.0244 | +0.0251 | -0.00068 | 0.00200 | 0.0541 | 0 and 0 | 0.0310, 689* | 0.0341, 735* | 0.0342, 735* | 0.0388, 806* | 0.0408, 847* and 848 | 0.0347, 739* | 0.0328, 710* |
| tknn5 | Tb20 | +0.0235 | +0.0246 | -0.00113 | 0.00148 | 0.0454 | 0 and 0 | 0.0310, 767* | 0.0340, 810* | 0.0341, 811* | 0.0382, 869* | 0.0389, 879* and 879 | 0.0344, 814* | 0.0320, 780* |
| tknn5 | N10 | +0.0238 | +0.0264 | -0.00255 | 0.00202 | 0.0560 | 0 and 0 | 0.0309, 679* | 0.0339, 724* | 0.0339, 728* | 0.0382, 791* | 0.0398, 821* and 822 | 0.0344, 732* | 0.0326, 706* |
| tknn5 | N20 | +0.0248 | +0.0255 | -0.00071 | 0.00147 | 0.0455 | 0 and 0 | 0.0309, 753* | 0.0339, 802* | 0.0340, 802* | 0.0380, 854* | 0.0373, 864* and 866 | 0.0342, 800* | 0.0319, 770* |
| tknn5 | IS | -0.0477 | +0.0252 | -0.07287 | 0.00095 | 0.0394 | 0 and 0 | 0.0315, 618* | 0.0366, 711* | 0.0369, 716* | 0.0375, 739* | 0.0364, 738* and 740 | 0.0363, 701* | 0.0363, 701* |
| tknn20 | F5 | +0.0140 | +0.0154 | -0.00139 | 0.00115 | 0.0419 | 0 and 0 | 0.0341, 871* | 0.0344, 876* | 0.0344, 874* | 0.0349, 887* | 0.0344, 891* and 891 | 0.0343, 873* | 0.0341, 867* |
| tknn20 | F10 | +0.0148 | +0.0168 | -0.00195 | 0.00091 | 0.0388 | 0 and 0 | 0.0327, 861* | 0.0331, 871* | 0.0331, 870* | 0.0337, 888* | 0.0334, 895* and 897 | 0.0330, 870* | 0.0326, 863* |
| tknn20 | F20 | +0.0140 | +0.0172 | -0.00318 | 0.00075 | 0.0359 | 0 and 0 | 0.0320, 903* | 0.0323, 906* | 0.0323, 906* | 0.0329, 920* | 0.0326, 920* and 923 | 0.0323, 908* | 0.0317, 899* |
| tknn20 | P5 | +0.0119 | +0.0126 | -0.00073 | 0.00123 | 0.0520 | 0 and 0 | 0.0439, 890* | 0.0438, 897* | 0.0438, 898* | 0.0444, 908* | 0.0434, 920* and 923 | 0.0437, 892* | 0.0433, 893* |
| tknn20 | P10 | +0.0101 | +0.0127 | -0.00255 | 0.00096 | 0.0492 | 0 and 0 | 0.0439, 914* | 0.0439, 917* | 0.0440, 918* | 0.0446, 931* | 0.0436, 930* and 933 | 0.0438, 914* | 0.0432, 909* |
| tknn20 | P20 | +0.0087 | +0.0130 | -0.00435 | 0.00087 | 0.0478 | 0 and 0 | 0.0439, 928* | 0.0439, 924* | 0.0439, 924* | 0.0445, 933* | 0.0436, 931* and 933 | 0.0438, 921* | 0.0431, 922* |
| tknn20 | R5 | +0.0145 | +0.0161 | -0.00153 | 0.00107 | 0.0406 | 0 and 0 | 0.0310, 856* | 0.0312, 860* | 0.0312, 858* | 0.0317, 883* | 0.0314, 890* and 890 | 0.0311, 859* | 0.0310, 860* |
| tknn20 | R10 | +0.0147 | +0.0161 | -0.00138 | 0.00090 | 0.0386 | 0 and 0 | 0.0310, 859* | 0.0313, 860* | 0.0313, 860* | 0.0319, 883* | 0.0316, 883* and 884 | 0.0312, 861* | 0.0309, 853* |
| tknn20 | R20 | +0.0138 | +0.0161 | -0.00234 | 0.00069 | 0.0354 | 0 and 0 | 0.0311, 880* | 0.0313, 884* | 0.0313, 886* | 0.0319, 911* | 0.0317, 909* and 911 | 0.0312, 887* | 0.0307, 881* |
| tknn20 | T5 | +0.0143 | +0.0164 | -0.00215 | 0.00094 | 0.0384 | 0 and 0 | 0.0310, 867* | 0.0312, 862* | 0.0313, 863* | 0.0318, 882* | 0.0316, 888* and 890 | 0.0312, 862* | 0.0310, 864* |
| tknn20 | T10 | +0.0138 | +0.0167 | -0.00288 | 0.00075 | 0.0365 | 0 and 0 | 0.0311, 890* | 0.0313, 886* | 0.0313, 887* | 0.0320, 908* | 0.0319, 915* and 916 | 0.0313, 888* | 0.0309, 886* |
| tknn20 | T20 | +0.0107 | +0.0161 | -0.00542 | 0.00063 | 0.0349 | 0 and 0 | 0.0311, 911* | 0.0313, 910* | 0.0313, 909* | 0.0321, 919* | 0.0321, 927* and 928 | 0.0312, 910* | 0.0307, 905* |
| tknn20 | Tb10 | +0.0157 | +0.0167 | -0.00097 | 0.00076 | 0.0365 | 0 and 0 | 0.0310, 872* | 0.0313, 871* | 0.0313, 871* | 0.0317, 885* | 0.0315, 895* and 900 | 0.0312, 870* | 0.0309, 870* |
| tknn20 | Tb20 | +0.0143 | +0.0152 | -0.00099 | 0.00066 | 0.0356 | 0 and 0 | 0.0311, 891* | 0.0313, 887* | 0.0313, 888* | 0.0314, 896* | 0.0314, 905* and 905 | 0.0312, 887* | 0.0307, 883* |
| tknn20 | N10 | +0.0155 | +0.0161 | -0.00057 | 0.00080 | 0.0378 | 0 and 0 | 0.0310, 857* | 0.0312, 858* | 0.0312, 859* | 0.0317, 876* | 0.0311, 882* and 882 | 0.0311, 858* | 0.0308, 855* |
| tknn20 | N20 | +0.0151 | +0.0151 | -0.00001 | 0.00065 | 0.0349 | 0 and 0 | 0.0311, 889* | 0.0312, 894* | 0.0312, 893* | 0.0316, 909* | 0.0308, 908* and 908 | 0.0311, 894* | 0.0306, 885* |
| tknn20 | IS | -0.0263 | +0.0162 | -0.04246 | 0.00049 | 0.0331 | 0 and 0 | 0.0313, 860* | 0.0315, 860* | 0.0315, 860* | 0.0320, 881* | 0.0312, 873* and 875 | 0.0314, 861* | 0.0314, 861* |

### Study A, D3_rho80, 200 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0050 | -0.0034 | +0.00848 | 0.00546 | 0.1970 | 0 and 0 | 0.0759, 533* | 0.1280, 764* | 0.1596, 851* | 0.1519, 868* | 0.1407, 854* and 864 | 0.1352, 790* | 0.1208, 732* |
| ridge | F10 | +0.0051 | -0.0039 | +0.00890 | 0.00514 | 0.1788 | 0 and 0 | 0.0730, 587* | 0.1231, 804* | 0.1534, 873* | 0.1456, 885* | 0.1355, 874* and 881 | 0.1306, 825* | 0.1070, 756* |
| ridge | F20 | +0.0045 | -0.0029 | +0.00745 | 0.00466 | 0.1708 | 0 and 0 | 0.0732, 605* | 0.1216, 825* | 0.1503, 886* | 0.1423, 895* | 0.1319, 886* and 890 | 0.1279, 834* | 0.0994, 736* |
| ridge | P5 | +0.0047 | -0.0073 | +0.01203 | 0.00523 | 0.2296 | 0 and 0 | 0.0958, 582* | 0.1504, 794* | 0.1920, 863* | 0.1815, 891* | 0.1637, 865* and 871 | 0.1579, 803* | 0.1374, 751* |
| ridge | P10 | +0.0039 | -0.0073 | +0.01123 | 0.00497 | 0.2245 | 0 and 0 | 0.0960, 587* | 0.1499, 801* | 0.1907, 875* | 0.1802, 894* | 0.1623, 874* and 879 | 0.1570, 808* | 0.1285, 737* |
| ridge | P20 | +0.0041 | -0.0073 | +0.01146 | 0.00485 | 0.2202 | 0 and 0 | 0.0961, 594* | 0.1490, 803* | 0.1887, 880* | 0.1778, 894* | 0.1603, 877* and 883 | 0.1554, 815* | 0.1149, 694* |
| ridge | R5 | +0.0050 | -0.0015 | +0.00648 | 0.00393 | 0.1828 | 0 and 0 | 0.0686, 527* | 0.1145, 776* | 0.1409, 832* | 0.1342, 864* | 0.1246, 844* and 847 | 0.1212, 796* | 0.1096, 748* |
| ridge | R10 | +0.0037 | -0.0016 | +0.00527 | 0.00386 | 0.1802 | 0 and 0 | 0.0687, 546* | 0.1144, 771* | 0.1406, 844* | 0.1333, 863* | 0.1239, 854* and 858 | 0.1209, 792* | 0.1009, 721* |
| ridge | R20 | +0.0033 | -0.0011 | +0.00440 | 0.00364 | 0.1752 | 0 and 0 | 0.0688, 553* | 0.1138, 780* | 0.1395, 853* | 0.1318, 877* | 0.1224, 850* and 852 | 0.1199, 801* | 0.0936, 705* |
| ridge | T5 | +0.0065 | -0.0015 | +0.00803 | 0.00361 | 0.1788 | 0 and 0 | 0.0687, 541* | 0.1145, 773* | 0.1408, 842* | 0.1342, 869* | 0.1246, 844* and 847 | 0.1211, 794* | 0.1097, 750* |
| ridge | T10 | +0.0060 | -0.0016 | +0.00760 | 0.00327 | 0.1691 | 0 and 0 | 0.0689, 575* | 0.1143, 802* | 0.1405, 863* | 0.1330, 883* | 0.1237, 869* and 873 | 0.1207, 820* | 0.1010, 749* |
| ridge | T20 | +0.0052 | -0.0012 | +0.00645 | 0.00310 | 0.1635 | 0 and 0 | 0.0690, 593* | 0.1134, 816* | 0.1387, 876* | 0.1308, 889* | 0.1215, 872* and 875 | 0.1190, 830* | 0.0937, 734* |
| ridge | Tb10 | +0.0054 | -0.0017 | +0.00709 | 0.00346 | 0.1757 | 0 and 0 | 0.0688, 558* | 0.1150, 793* | 0.1419, 860* | 0.1349, 875* | 0.1252, 855* and 861 | 0.1219, 809* | 0.1011, 736* |
| ridge | Tb20 | +0.0058 | -0.0014 | +0.00715 | 0.00330 | 0.1723 | 0 and 0 | 0.0689, 558* | 0.1150, 801* | 0.1418, 867* | 0.1342, 882* | 0.1248, 863* and 863 | 0.1216, 818* | 0.0939, 712* |
| ridge | N10 | +0.0050 | -0.0011 | +0.00607 | 0.00390 | 0.1865 | 0 and 0 | 0.0685, 524* | 0.1145, 760* | 0.1412, 839* | 0.1347, 856* | 0.1250, 838* and 842 | 0.1214, 782* | 0.1006, 704* |
| ridge | N20 | +0.0057 | -0.0015 | +0.00714 | 0.00344 | 0.1762 | 0 and 0 | 0.0688, 552* | 0.1151, 790* | 0.1421, 859* | 0.1351, 875* | 0.1255, 859* and 863 | 0.1221, 811* | 0.0938, 700* |
| ridge | IS | +0.0044 | -0.0009 | +0.00532 | 0.00302 | 0.1550 | 0 and 0 | 0.0693, 612* | 0.1106, 827* | 0.1323, 877* | 0.1259, 893* | 0.1174, 881* and 886 | 0.1152, 839* | 0.1152, 839* |
| tknn5 | F5 | +0.0001 | -0.0110 | +0.01108 | 0.01022 | 0.2639 | 0 and 0 | 0.0749, 424* | 0.1337, 660* | 0.1741, 764* | 0.1671, 801* | 0.1580, 789* and 791 | 0.1460, 696* | 0.1273, 643* |
| tknn5 | F10 | -0.0018 | -0.0029 | +0.00108 | 0.00807 | 0.2096 | 0 and 0 | 0.0733, 489* | 0.1284, 752* | 0.1640, 849* | 0.1602, 876* | 0.1509, 869* and 872 | 0.1395, 787* | 0.1128, 700* |
| tknn5 | F20 | -0.0006 | -0.0064 | +0.00583 | 0.00673 | 0.1768 | 0 and 0 | 0.0743, 587* | 0.1210, 815* | 0.1479, 879* | 0.1458, 909* | 0.1357, 901* and 902 | 0.1271, 830* | 0.1029, 750* |
| tknn5 | P5 | +0.0135 | -0.0082 | +0.02173 | 0.01124 | 0.2957 | 0 and 0 | 0.0961, 479* | 0.1569, 688* | 0.2081, 787* | 0.1981, 836* | 0.1800, 803* and 810 | 0.1694, 718* | 0.1455, 661* |
| tknn5 | P10 | +0.0060 | -0.0120 | +0.01801 | 0.00950 | 0.2486 | 0 and 0 | 0.0979, 563* | 0.1522, 762* | 0.1948, 824* | 0.1862, 873* | 0.1683, 852* and 855 | 0.1595, 766* | 0.1346, 709* |
| tknn5 | P20 | +0.0047 | -0.0071 | +0.01186 | 0.00790 | 0.1954 | 0 and 0 | 0.0982, 688* | 0.1399, 814* | 0.1680, 871* | 0.1624, 901* | 0.1476, 883* and 885 | 0.1407, 810* | 0.1174, 757* |
| tknn5 | R5 | +0.0035 | -0.0036 | +0.00707 | 0.00969 | 0.2474 | 0 and 0 | 0.0685, 399* | 0.1243, 644* | 0.1612, 766* | 0.1604, 814* | 0.1519, 793* and 795 | 0.1387, 695* | 0.1208, 634* |
| tknn5 | R10 | +0.0002 | +0.0019 | -0.00164 | 0.00796 | 0.2218 | 0 and 0 | 0.0690, 445* | 0.1222, 699* | 0.1548, 808* | 0.1557, 840* | 0.1463, 829* and 834 | 0.1345, 748* | 0.1081, 642* |
| tknn5 | R20 | -0.0009 | +0.0007 | -0.00160 | 0.00671 | 0.1817 | 0 and 0 | 0.0704, 547* | 0.1175, 795* | 0.1430, 864* | 0.1459, 903* | 0.1358, 892* and 894 | 0.1256, 819* | 0.0990, 712* |
| tknn5 | T5 | +0.0020 | -0.0025 | +0.00446 | 0.00883 | 0.2314 | 0 and 0 | 0.0688, 425* | 0.1250, 701* | 0.1626, 794* | 0.1622, 831* | 0.1528, 821* and 824 | 0.1397, 750* | 0.1212, 683* |
| tknn5 | T10 | +0.0036 | +0.0036 | -0.00005 | 0.00717 | 0.2005 | 0 and 0 | 0.0701, 496* | 0.1219, 737* | 0.1518, 831* | 0.1586, 887* | 0.1465, 866* and 871 | 0.1340, 784* | 0.1076, 673* |
| tknn5 | T20 | -0.0028 | +0.0016 | -0.00439 | 0.00649 | 0.1761 | 0 and 0 | 0.0695, 556* | 0.1125, 774* | 0.1265, 826* | 0.1501, 912* | 0.1371, 895* and 897 | 0.1252, 819* | 0.0926, 685* |
| tknn5 | Tb10 | +0.0034 | -0.0021 | +0.00548 | 0.00837 | 0.2355 | 0 and 0 | 0.0678, 438* | 0.1180, 646* | 0.1526, 760* | 0.1473, 797* | 0.1425, 779* and 787 | 0.1272, 681* | 0.1052, 596* |
| tknn5 | Tb20 | +0.0050 | -0.0005 | +0.00549 | 0.00597 | 0.1863 | 0 and 0 | 0.0687, 536* | 0.1126, 758* | 0.1414, 841* | 0.1374, 871* | 0.1307, 858* and 864 | 0.1177, 774* | 0.0967, 666* |
| tknn5 | N10 | +0.0014 | +0.0019 | -0.00047 | 0.00826 | 0.2541 | 0 and 0 | 0.0673, 381* | 0.1198, 595* | 0.1572, 743* | 0.1441, 749* | 0.1354, 726* and 734 | 0.1301, 649* | 0.1060, 550* |
| tknn5 | N20 | +0.0089 | +0.0028 | +0.00616 | 0.00680 | 0.2197 | 0 and 0 | 0.0687, 456* | 0.1140, 677* | 0.1462, 784* | 0.1292, 773* | 0.1299, 785* and 789 | 0.1187, 695* | 0.0970, 607* |
| tknn5 | IS | -0.0037 | +0.0032 | -0.00685 | 0.00582 | 0.0845 | 0 and 0 | 0.0703, 903* | 0.0768, 913* | 0.0763, 912* | 0.0817, 953 | 0.0761, 947 and 951 | 0.0763, 915* | 0.0763, 915* |
| tknn20 | F5 | -0.0021 | -0.0090 | +0.00689 | 0.00755 | 0.2371 | 0 and 0 | 0.0757, 467* | 0.1297, 679* | 0.1643, 783* | 0.1557, 804* | 0.1453, 789* and 795 | 0.1382, 715* | 0.1232, 662* |
| tknn20 | F10 | +0.0047 | -0.0053 | +0.01000 | 0.00631 | 0.1973 | 0 and 0 | 0.0732, 525* | 0.1247, 763* | 0.1570, 849* | 0.1484, 869* | 0.1392, 858* and 861 | 0.1327, 799* | 0.1094, 706* |
| tknn20 | F20 | +0.0054 | -0.0065 | +0.01193 | 0.00579 | 0.1794 | 0 and 0 | 0.0736, 547* | 0.1218, 797* | 0.1517, 878* | 0.1402, 882* | 0.1318, 870* and 872 | 0.1275, 822* | 0.1009, 706* |
| tknn20 | P5 | +0.0113 | -0.0070 | +0.01825 | 0.00867 | 0.2697 | 0 and 0 | 0.0961, 486* | 0.1526, 719* | 0.1990, 810* | 0.1855, 844* | 0.1677, 811* and 814 | 0.1612, 737* | 0.1409, 684* |
| tknn20 | P10 | +0.0106 | -0.0105 | +0.02109 | 0.00799 | 0.2456 | 0 and 0 | 0.0967, 558* | 0.1513, 764* | 0.1960, 848* | 0.1799, 871* | 0.1624, 847* and 851 | 0.1580, 780* | 0.1314, 699* |
| tknn20 | P20 | +0.0099 | -0.0107 | +0.02064 | 0.00765 | 0.2269 | 0 and 0 | 0.0970, 599* | 0.1483, 798* | 0.1890, 872* | 0.1701, 884* | 0.1554, 867* and 869 | 0.1526, 807* | 0.1165, 672* |
| tknn20 | R5 | +0.0095 | -0.0032 | +0.01272 | 0.00708 | 0.2312 | 0 and 0 | 0.0686, 432* | 0.1181, 660* | 0.1486, 755* | 0.1418, 787* | 0.1344, 776* and 781 | 0.1271, 690* | 0.1142, 644* |
| tknn20 | R10 | +0.0049 | -0.0047 | +0.00966 | 0.00652 | 0.2088 | 0 and 0 | 0.0691, 472* | 0.1173, 698* | 0.1467, 803* | 0.1392, 820* | 0.1315, 815* and 820 | 0.1252, 729* | 0.1044, 639* |
| tknn20 | R20 | +0.0059 | -0.0028 | +0.00869 | 0.00578 | 0.1868 | 0 and 0 | 0.0695, 496* | 0.1158, 758* | 0.1436, 848* | 0.1332, 861* | 0.1260, 845* and 851 | 0.1218, 781* | 0.0963, 645* |
| tknn20 | T5 | +0.0112 | -0.0050 | +0.01616 | 0.00692 | 0.2253 | 0 and 0 | 0.0684, 454* | 0.1167, 668* | 0.1463, 762* | 0.1381, 783* | 0.1328, 779* and 787 | 0.1250, 701* | 0.1129, 659* |
| tknn20 | T10 | +0.0081 | -0.0017 | +0.00989 | 0.00648 | 0.2064 | 0 and 0 | 0.0687, 487* | 0.1129, 699* | 0.1387, 786* | 0.1340, 821* | 0.1296, 815* and 819 | 0.1191, 722* | 0.1017, 645* |
| tknn20 | T20 | +0.0031 | -0.0012 | +0.00422 | 0.00569 | 0.1704 | 0 and 0 | 0.0692, 564* | 0.1084, 788* | 0.1299, 851* | 0.1310, 882* | 0.1239, 877* and 885 | 0.1122, 797* | 0.0934, 709* |
| tknn20 | Tb10 | +0.0078 | -0.0036 | +0.01142 | 0.00628 | 0.2107 | 0 and 0 | 0.0687, 446* | 0.1164, 695* | 0.1462, 797* | 0.1332, 800* | 0.1289, 798* and 804 | 0.1237, 721* | 0.1033, 631* |
| tknn20 | Tb20 | +0.0083 | -0.0001 | +0.00846 | 0.00589 | 0.2023 | 0 and 0 | 0.0687, 485* | 0.1150, 722* | 0.1441, 818* | 0.1303, 824* | 0.1273, 824* and 828 | 0.1209, 751* | 0.0951, 626* |
| tknn20 | N10 | +0.0092 | +0.0003 | +0.00882 | 0.00688 | 0.2399 | 0 and 0 | 0.0678, 415* | 0.1158, 632* | 0.1459, 747* | 0.1405, 766* | 0.1266, 734* and 737 | 0.1236, 657* | 0.1023, 577* |
| tknn20 | N20 | +0.0098 | -0.0030 | +0.01284 | 0.00622 | 0.2162 | 0 and 0 | 0.0687, 454* | 0.1163, 678* | 0.1464, 788* | 0.1296, 779* | 0.1268, 782* and 790 | 0.1232, 712* | 0.0952, 582* |
| tknn20 | IS | -0.0038 | -0.0009 | -0.00285 | 0.00581 | 0.1241 | 0 and 0 | 0.0697, 738* | 0.0908, 842* | 0.0988, 871* | 0.1074, 918* | 0.1003, 916* and 918 | 0.0904, 834* | 0.0904, 834* |

### Study A, D3_rho80, 500 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | -0.0032 | +0.0010 | -0.00420 | 0.00260 | 0.1127 | 0 and 0 | 0.0487, 613* | 0.0883, 864* | 0.1039, 915* | 0.1011, 923* | 0.0963, 912* and 914 | 0.0933, 881* | 0.0847, 843* |
| ridge | F10 | -0.0015 | +0.0009 | -0.00242 | 0.00245 | 0.1087 | 0 and 0 | 0.0469, 607* | 0.0853, 862* | 0.1003, 914* | 0.0978, 925* | 0.0933, 919* and 920 | 0.0904, 880* | 0.0785, 824* |
| ridge | F20 | -0.0001 | +0.0000 | -0.00014 | 0.00232 | 0.1052 | 0 and 0 | 0.0464, 615* | 0.0842, 874* | 0.0990, 930* | 0.0965, 934* | 0.0918, 924* and 927 | 0.0892, 893* | 0.0709, 790* |
| ridge | P5 | +0.0045 | +0.0083 | -0.00371 | 0.00239 | 0.1388 | 0 and 0 | 0.0619, 620* | 0.1072, 859* | 0.1287, 918* | 0.1237, 925* | 0.1160, 919* and 923 | 0.1120, 874* | 0.1016, 834* |
| ridge | P10 | +0.0048 | +0.0082 | -0.00345 | 0.00230 | 0.1375 | 0 and 0 | 0.0620, 615* | 0.1070, 856* | 0.1284, 914* | 0.1234, 925* | 0.1156, 923* and 924 | 0.1117, 871* | 0.0933, 811* |
| ridge | P20 | +0.0050 | +0.0081 | -0.00315 | 0.00225 | 0.1363 | 0 and 0 | 0.0620, 621* | 0.1069, 857* | 0.1281, 920* | 0.1229, 925* | 0.1151, 922* and 925 | 0.1114, 876* | 0.0859, 779* |
| ridge | R5 | -0.0005 | +0.0005 | -0.00102 | 0.00176 | 0.1047 | 0 and 0 | 0.0443, 595* | 0.0797, 864* | 0.0935, 914* | 0.0907, 913* | 0.0866, 904* and 905 | 0.0843, 875* | 0.0787, 853* |
| ridge | R10 | -0.0001 | +0.0011 | -0.00119 | 0.00178 | 0.1045 | 0 and 0 | 0.0443, 598* | 0.0797, 862* | 0.0935, 914* | 0.0906, 919* | 0.0864, 909* and 909 | 0.0842, 877* | 0.0739, 830* |
| ridge | R20 | -0.0002 | +0.0013 | -0.00151 | 0.00170 | 0.1031 | 0 and 0 | 0.0443, 608* | 0.0796, 866* | 0.0933, 922* | 0.0903, 922* | 0.0861, 914* and 916 | 0.0840, 883* | 0.0675, 801* |
| ridge | T5 | -0.0002 | +0.0001 | -0.00030 | 0.00162 | 0.1031 | 0 and 0 | 0.0443, 606* | 0.0798, 871* | 0.0936, 921* | 0.0908, 918* | 0.0866, 914* and 918 | 0.0843, 883* | 0.0787, 864* |
| ridge | T10 | +0.0000 | -0.0000 | +0.00003 | 0.00145 | 0.1008 | 0 and 0 | 0.0443, 616* | 0.0797, 869* | 0.0935, 926* | 0.0906, 922* | 0.0864, 919* and 920 | 0.0842, 886* | 0.0740, 840* |
| ridge | T20 | -0.0001 | -0.0000 | -0.00014 | 0.00138 | 0.0993 | 0 and 0 | 0.0444, 613* | 0.0796, 874* | 0.0933, 929* | 0.0902, 928* | 0.0861, 919* and 923 | 0.0840, 894* | 0.0676, 817* |
| ridge | Tb10 | -0.0001 | +0.0004 | -0.00046 | 0.00149 | 0.1016 | 0 and 0 | 0.0443, 613* | 0.0799, 866* | 0.0937, 922* | 0.0909, 925* | 0.0867, 916* and 917 | 0.0845, 887* | 0.0740, 839* |
| ridge | Tb20 | -0.0001 | +0.0003 | -0.00040 | 0.00143 | 0.1006 | 0 and 0 | 0.0444, 610* | 0.0799, 873* | 0.0938, 927* | 0.0909, 927* | 0.0867, 925* and 927 | 0.0845, 891* | 0.0676, 808* |
| ridge | N10 | -0.0000 | -0.0004 | +0.00032 | 0.00177 | 0.1054 | 0 and 0 | 0.0443, 589* | 0.0799, 863* | 0.0937, 913* | 0.0911, 911* | 0.0868, 902* and 905 | 0.0845, 882* | 0.0739, 830* |
| ridge | N20 | +0.0002 | +0.0001 | +0.00011 | 0.00151 | 0.1020 | 0 and 0 | 0.0444, 617* | 0.0800, 866* | 0.0938, 919* | 0.0910, 921* | 0.0868, 916* and 920 | 0.0846, 887* | 0.0676, 805* |
| ridge | IS | +0.0002 | -0.0000 | +0.00022 | 0.00132 | 0.0951 | 0 and 0 | 0.0444, 640* | 0.0781, 891* | 0.0906, 935* | 0.0876, 936 | 0.0836, 928* and 929 | 0.0818, 907* | 0.0818, 907* |
| tknn5 | F5 | +0.0053 | +0.0055 | -0.00029 | 0.00881 | 0.2151 | 0 and 0 | 0.0472, 342* | 0.0960, 612* | 0.1192, 699* | 0.1203, 713* | 0.1202, 729* and 732 | 0.1087, 662* | 0.0922, 598* |
| tknn5 | F10 | -0.0021 | +0.0113 | -0.01344 | 0.00672 | 0.1747 | 0 and 0 | 0.0467, 387* | 0.0953, 683* | 0.1179, 783* | 0.1206, 823* | 0.1206, 834* and 837 | 0.1086, 749* | 0.0873, 648* |
| tknn5 | F20 | +0.0001 | +0.0023 | -0.00213 | 0.00556 | 0.1472 | 0 and 0 | 0.0464, 455* | 0.0923, 764* | 0.1128, 856* | 0.1163, 890* | 0.1139, 889* and 892 | 0.1038, 819* | 0.0760, 687* |
| tknn5 | P5 | +0.0107 | +0.0104 | +0.00027 | 0.00911 | 0.2312 | 0 and 0 | 0.0608, 401* | 0.1173, 655* | 0.1500, 761* | 0.1476, 801* | 0.1426, 798* and 801 | 0.1290, 697* | 0.1118, 628* |
| tknn5 | P10 | +0.0120 | +0.0074 | +0.00459 | 0.00746 | 0.1920 | 0 and 0 | 0.0621, 461* | 0.1183, 749* | 0.1498, 844* | 0.1483, 872* | 0.1425, 873* and 877 | 0.1294, 788* | 0.1012, 690* |
| tknn5 | P20 | +0.0062 | +0.0072 | -0.00105 | 0.00650 | 0.1694 | 0 and 0 | 0.0630, 517* | 0.1135, 789* | 0.1390, 863* | 0.1400, 894* | 0.1324, 879* and 882 | 0.1212, 814* | 0.0914, 690* |
| tknn5 | R5 | +0.0023 | +0.0072 | -0.00491 | 0.00838 | 0.2088 | 0 and 0 | 0.0436, 325* | 0.0903, 596* | 0.1124, 700* | 0.1155, 728* | 0.1169, 748* and 752 | 0.1044, 658* | 0.0913, 604* |
| tknn5 | R10 | +0.0011 | +0.0068 | -0.00570 | 0.00684 | 0.1727 | 0 and 0 | 0.0437, 362* | 0.0901, 683* | 0.1115, 775* | 0.1158, 810* | 0.1168, 822* and 826 | 0.1043, 748* | 0.0827, 644* |
| tknn5 | R20 | +0.0032 | +0.0037 | -0.00045 | 0.00534 | 0.1385 | 0 and 0 | 0.0445, 474* | 0.0898, 778* | 0.1097, 858* | 0.1148, 892* | 0.1133, 894* and 896 | 0.1026, 823* | 0.0736, 705* |
| tknn5 | T5 | +0.0003 | +0.0064 | -0.00610 | 0.00786 | 0.1915 | 0 and 0 | 0.0435, 362* | 0.0902, 641* | 0.1124, 738* | 0.1159, 775* | 0.1168, 795* and 802 | 0.1045, 703* | 0.0911, 641* |
| tknn5 | T10 | +0.0003 | +0.0016 | -0.00133 | 0.00583 | 0.1452 | 0 and 0 | 0.0443, 443* | 0.0913, 767* | 0.1131, 849* | 0.1176, 895* | 0.1146, 883* and 885 | 0.1051, 819* | 0.0835, 729* |
| tknn5 | T20 | +0.0011 | +0.0046 | -0.00347 | 0.00475 | 0.1241 | 0 and 0 | 0.0450, 517* | 0.0885, 826* | 0.1066, 890* | 0.1118, 924* | 0.1068, 910* and 912 | 0.0997, 867* | 0.0730, 722* |
| tknn5 | Tb10 | +0.0020 | +0.0057 | -0.00379 | 0.00623 | 0.1699 | 0 and 0 | 0.0438, 377* | 0.0896, 676* | 0.1124, 778* | 0.1135, 811* | 0.1169, 836* and 837 | 0.1027, 738* | 0.0825, 647* |
| tknn5 | Tb20 | +0.0011 | +0.0029 | -0.00179 | 0.00528 | 0.1529 | 0 and 0 | 0.0440, 411* | 0.0868, 732* | 0.1084, 825* | 0.1088, 847* | 0.1116, 866* and 869 | 0.0964, 773* | 0.0722, 650* |
| tknn5 | N10 | +0.0011 | +0.0088 | -0.00769 | 0.00669 | 0.1806 | 0 and 0 | 0.0437, 371* | 0.0899, 662* | 0.1131, 748* | 0.1137, 778* | 0.1113, 779* and 780 | 0.1025, 718* | 0.0827, 620* |
| tknn5 | N20 | +0.0015 | +0.0074 | -0.00589 | 0.00537 | 0.1527 | 0 and 0 | 0.0439, 406* | 0.0877, 728* | 0.1104, 819* | 0.1010, 809* | 0.1000, 811* and 812 | 0.0965, 763* | 0.0725, 634* |
| tknn5 | IS | -0.0018 | +0.0054 | -0.00720 | 0.00361 | 0.0553 | 0 and 0 | 0.0447, 890* | 0.0497, 917* | 0.0495, 915* | 0.0517, 933* | 0.0494, 929* and 930 | 0.0493, 915* | 0.0493, 915* |
| tknn20 | F5 | -0.0001 | +0.0090 | -0.00914 | 0.00575 | 0.1668 | 0 and 0 | 0.0484, 427* | 0.0929, 708* | 0.1125, 789* | 0.1108, 797* | 0.1081, 806* and 806 | 0.1011, 739* | 0.0894, 692* |
| tknn20 | F10 | -0.0007 | +0.0014 | -0.00211 | 0.00508 | 0.1499 | 0 and 0 | 0.0465, 452* | 0.0893, 742* | 0.1076, 825* | 0.1067, 847* | 0.1046, 848* and 850 | 0.0975, 788* | 0.0824, 710* |
| tknn20 | F20 | -0.0005 | +0.0008 | -0.00130 | 0.00413 | 0.1341 | 0 and 0 | 0.0462, 507* | 0.0871, 793* | 0.1046, 857* | 0.1027, 877* | 0.1011, 882* and 885 | 0.0942, 826* | 0.0732, 708* |
| tknn20 | P5 | +0.0040 | +0.0083 | -0.00425 | 0.00644 | 0.1931 | 0 and 0 | 0.0611, 468* | 0.1116, 723* | 0.1383, 807* | 0.1340, 833* | 0.1270, 821* and 824 | 0.1192, 741* | 0.1064, 702* |
| tknn20 | P10 | +0.0035 | +0.0047 | -0.00114 | 0.00571 | 0.1799 | 0 and 0 | 0.0616, 492* | 0.1112, 750* | 0.1370, 841* | 0.1315, 854* | 0.1252, 846* and 853 | 0.1180, 777* | 0.0966, 681* |
| tknn20 | P20 | +0.0050 | +0.0065 | -0.00145 | 0.00484 | 0.1579 | 0 and 0 | 0.0620, 544* | 0.1094, 803* | 0.1345, 881* | 0.1250, 893* | 0.1192, 882* and 887 | 0.1145, 823* | 0.0884, 704* |
| tknn20 | R5 | +0.0013 | +0.0096 | -0.00832 | 0.00556 | 0.1643 | 0 and 0 | 0.0438, 402* | 0.0848, 699* | 0.1025, 777* | 0.1021, 802* | 0.1010, 808* and 809 | 0.0934, 740* | 0.0848, 699* |
| tknn20 | R10 | +0.0018 | +0.0054 | -0.00362 | 0.00474 | 0.1493 | 0 and 0 | 0.0438, 429* | 0.0843, 700* | 0.1016, 786* | 0.1015, 806* | 0.1004, 816* and 824 | 0.0927, 743* | 0.0782, 660* |
| tknn20 | R20 | -0.0005 | +0.0034 | -0.00385 | 0.00431 | 0.1372 | 0 and 0 | 0.0441, 449* | 0.0836, 741* | 0.1003, 833* | 0.0987, 840* | 0.0986, 850* and 851 | 0.0911, 781* | 0.0702, 656* |
| tknn20 | T5 | +0.0015 | +0.0075 | -0.00597 | 0.00520 | 0.1612 | 0 and 0 | 0.0438, 404* | 0.0847, 690* | 0.1024, 787* | 0.1026, 801* | 0.1023, 806* and 811 | 0.0936, 741* | 0.0848, 693* |
| tknn20 | T10 | -0.0007 | +0.0023 | -0.00299 | 0.00459 | 0.1470 | 0 and 0 | 0.0439, 418* | 0.0833, 709* | 0.1000, 791* | 0.0994, 806* | 0.1020, 835* and 840 | 0.0914, 745* | 0.0776, 683* |
| tknn20 | T20 | +0.0003 | +0.0015 | -0.00121 | 0.00438 | 0.1383 | 0 and 0 | 0.0441, 444* | 0.0803, 736* | 0.0947, 798* | 0.0994, 833* | 0.1015, 857* and 861 | 0.0871, 769* | 0.0689, 649* |
| tknn20 | Tb10 | -0.0011 | +0.0028 | -0.00391 | 0.00473 | 0.1541 | 0 and 0 | 0.0436, 425* | 0.0835, 718* | 0.1011, 791* | 0.0962, 784* | 0.0973, 797* and 800 | 0.0908, 750* | 0.0774, 679* |
| tknn20 | Tb20 | -0.0010 | +0.0023 | -0.00335 | 0.00402 | 0.1366 | 0 and 0 | 0.0442, 446* | 0.0830, 752* | 0.1002, 838* | 0.0943, 831* | 0.0976, 861* and 863 | 0.0890, 790* | 0.0700, 659* |
| tknn20 | N10 | +0.0040 | +0.0045 | -0.00043 | 0.00475 | 0.1547 | 0 and 0 | 0.0438, 432* | 0.0841, 700* | 0.1018, 773* | 0.0988, 781* | 0.0952, 776* and 781 | 0.0915, 727* | 0.0778, 660* |
| tknn20 | N20 | +0.0032 | +0.0055 | -0.00231 | 0.00427 | 0.1498 | 0 and 0 | 0.0439, 420* | 0.0827, 713* | 0.0998, 788* | 0.0961, 789* | 0.0905, 767* and 770 | 0.0886, 735* | 0.0695, 629* |
| tknn20 | IS | -0.0001 | +0.0061 | -0.00616 | 0.00365 | 0.0787 | 0 and 0 | 0.0447, 741* | 0.0619, 876* | 0.0658, 891* | 0.0733, 939 | 0.0701, 934* and 935 | 0.0623, 876* | 0.0623, 876* |

### Study A, D3_rho80, 1000 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | -0.0042 | -0.0042 | +0.00002 | 0.00143 | 0.0784 | 0 and 0 | 0.0345, 610* | 0.0647, 888* | 0.0733, 929* | 0.0723, 928* | 0.0697, 926* and 929 | 0.0679, 903* | 0.0636, 885* |
| ridge | F10 | -0.0047 | -0.0051 | +0.00046 | 0.00145 | 0.0779 | 0 and 0 | 0.0331, 587* | 0.0625, 882* | 0.0707, 918* | 0.0699, 923* | 0.0675, 922* and 922 | 0.0657, 897* | 0.0583, 856* |
| ridge | F20 | -0.0045 | -0.0040 | -0.00049 | 0.00142 | 0.0755 | 0 and 0 | 0.0325, 602* | 0.0614, 883* | 0.0695, 924* | 0.0688, 924* | 0.0663, 920* and 922 | 0.0646, 900* | 0.0548, 836* |
| ridge | P5 | -0.0032 | -0.0033 | +0.00006 | 0.00124 | 0.0983 | 0 and 0 | 0.0442, 635* | 0.0792, 885* | 0.0925, 929* | 0.0902, 931* | 0.0860, 930* and 932 | 0.0837, 896* | 0.0781, 878* |
| ridge | P10 | -0.0032 | -0.0031 | -0.00008 | 0.00121 | 0.0979 | 0 and 0 | 0.0442, 634* | 0.0792, 880* | 0.0925, 927* | 0.0901, 931* | 0.0859, 928* and 931 | 0.0837, 900* | 0.0735, 848* |
| ridge | P20 | -0.0032 | -0.0032 | +0.00003 | 0.00118 | 0.0976 | 0 and 0 | 0.0442, 638* | 0.0791, 879* | 0.0924, 926* | 0.0899, 931* | 0.0857, 934* and 935 | 0.0835, 898* | 0.0672, 813* |
| ridge | R5 | -0.0039 | -0.0028 | -0.00114 | 0.00092 | 0.0738 | 0 and 0 | 0.0314, 597* | 0.0587, 873* | 0.0663, 913* | 0.0655, 918* | 0.0631, 909* and 910 | 0.0617, 887* | 0.0581, 866* |
| ridge | R10 | -0.0034 | -0.0032 | -0.00026 | 0.00094 | 0.0736 | 0 and 0 | 0.0314, 597* | 0.0588, 879* | 0.0664, 914* | 0.0656, 920* | 0.0632, 914* and 916 | 0.0618, 891* | 0.0563, 860* |
| ridge | R20 | -0.0034 | -0.0032 | -0.00027 | 0.00090 | 0.0731 | 0 and 0 | 0.0314, 600* | 0.0588, 881* | 0.0664, 917* | 0.0655, 921* | 0.0631, 915* and 916 | 0.0618, 894* | 0.0527, 830* |
| ridge | T5 | -0.0040 | -0.0029 | -0.00111 | 0.00083 | 0.0729 | 0 and 0 | 0.0314, 600* | 0.0587, 878* | 0.0664, 917* | 0.0655, 922* | 0.0630, 914* and 916 | 0.0617, 894* | 0.0581, 871* |
| ridge | T10 | -0.0040 | -0.0031 | -0.00089 | 0.00076 | 0.0722 | 0 and 0 | 0.0314, 603* | 0.0587, 882* | 0.0663, 917* | 0.0654, 923* | 0.0630, 919* and 919 | 0.0617, 894* | 0.0562, 867* |
| ridge | T20 | -0.0039 | -0.0031 | -0.00082 | 0.00073 | 0.0717 | 0 and 0 | 0.0314, 601* | 0.0587, 887* | 0.0663, 920* | 0.0653, 925* | 0.0629, 921* and 921 | 0.0616, 894* | 0.0527, 847* |
| ridge | Tb10 | -0.0039 | -0.0030 | -0.00089 | 0.00078 | 0.0724 | 0 and 0 | 0.0314, 605* | 0.0587, 878* | 0.0664, 915* | 0.0655, 919* | 0.0631, 920* and 920 | 0.0617, 896* | 0.0562, 864* |
| ridge | Tb20 | -0.0039 | -0.0029 | -0.00094 | 0.00074 | 0.0720 | 0 and 0 | 0.0314, 598* | 0.0587, 883* | 0.0664, 920* | 0.0655, 923* | 0.0631, 921* and 922 | 0.0617, 897* | 0.0527, 843* |
| ridge | N10 | -0.0042 | -0.0029 | -0.00130 | 0.00091 | 0.0739 | 0 and 0 | 0.0314, 595* | 0.0588, 874* | 0.0664, 916* | 0.0655, 911* | 0.0631, 907* and 908 | 0.0618, 888* | 0.0562, 859* |
| ridge | N20 | -0.0039 | -0.0029 | -0.00101 | 0.00079 | 0.0726 | 0 and 0 | 0.0314, 604* | 0.0588, 875* | 0.0664, 920* | 0.0655, 922* | 0.0631, 915* and 916 | 0.0618, 895* | 0.0527, 832* |
| ridge | IS | -0.0038 | -0.0032 | -0.00059 | 0.00070 | 0.0698 | 0 and 0 | 0.0314, 610* | 0.0579, 888* | 0.0652, 922* | 0.0641, 925* | 0.0617, 922* and 922 | 0.0606, 899* | 0.0606, 899* |
| tknn5 | F5 | -0.0056 | -0.0087 | +0.00312 | 0.00842 | 0.1907 | 0 and 0 | 0.0338, 263* | 0.0743, 524* | 0.0883, 605* | 0.0927, 646* | 0.0967, 683* and 683 | 0.0859, 582* | 0.0740, 524* |
| tknn5 | F10 | +0.0015 | -0.0018 | +0.00339 | 0.00620 | 0.1573 | 0 and 0 | 0.0330, 303* | 0.0734, 613* | 0.0871, 701* | 0.0932, 767* | 0.0976, 794* and 794 | 0.0862, 690* | 0.0668, 566* |
| tknn5 | F20 | -0.0078 | -0.0011 | -0.00668 | 0.00497 | 0.1278 | 0 and 0 | 0.0323, 373* | 0.0716, 730* | 0.0848, 796* | 0.0912, 834* | 0.0941, 860* and 861 | 0.0839, 788* | 0.0618, 651* |
| tknn5 | P5 | -0.0036 | +0.0038 | -0.00742 | 0.00842 | 0.2019 | 0 and 0 | 0.0434, 336* | 0.0889, 600* | 0.1104, 706* | 0.1130, 730* | 0.1145, 745* and 746 | 0.1023, 662* | 0.0900, 606* |
| tknn5 | P10 | -0.0013 | +0.0023 | -0.00357 | 0.00641 | 0.1646 | 0 and 0 | 0.0438, 397* | 0.0902, 711* | 0.1119, 803* | 0.1159, 843* | 0.1175, 852* and 855 | 0.1045, 776* | 0.0828, 661* |
| tknn5 | P20 | -0.0058 | -0.0035 | -0.00229 | 0.00544 | 0.1452 | 0 and 0 | 0.0442, 428* | 0.0894, 760* | 0.1096, 842* | 0.1138, 883* | 0.1132, 883* and 884 | 0.1023, 816* | 0.0733, 664* |
| tknn5 | R5 | -0.0053 | +0.0045 | -0.00980 | 0.00790 | 0.1848 | 0 and 0 | 0.0307, 270* | 0.0681, 530* | 0.0809, 608* | 0.0867, 653* | 0.0910, 681* and 682 | 0.0802, 601* | 0.0688, 528* |
| tknn5 | R10 | -0.0061 | +0.0026 | -0.00879 | 0.00614 | 0.1489 | 0 and 0 | 0.0311, 335* | 0.0697, 639* | 0.0828, 731* | 0.0899, 789* | 0.0949, 815* and 816 | 0.0829, 734* | 0.0668, 622* |
| tknn5 | R20 | -0.0046 | -0.0009 | -0.00374 | 0.00468 | 0.1230 | 0 and 0 | 0.0314, 389* | 0.0700, 735* | 0.0828, 815* | 0.0908, 865* | 0.0940, 884* and 885 | 0.0831, 812* | 0.0604, 661* |
| tknn5 | T5 | -0.0066 | +0.0063 | -0.01290 | 0.00744 | 0.1754 | 0 and 0 | 0.0308, 294* | 0.0688, 551* | 0.0818, 629* | 0.0881, 672* | 0.0924, 693* and 694 | 0.0813, 630* | 0.0695, 558* |
| tknn5 | T10 | -0.0079 | -0.0002 | -0.00770 | 0.00531 | 0.1271 | 0 and 0 | 0.0314, 368* | 0.0705, 741* | 0.0840, 817* | 0.0916, 843* | 0.0940, 863* and 864 | 0.0837, 811* | 0.0674, 709* |
| tknn5 | T20 | -0.0038 | -0.0011 | -0.00271 | 0.00385 | 0.1032 | 0 and 0 | 0.0318, 470* | 0.0705, 809* | 0.0838, 869* | 0.0893, 904* | 0.0877, 908* and 910 | 0.0817, 858* | 0.0607, 758* |
| tknn5 | Tb10 | -0.0091 | -0.0009 | -0.00817 | 0.00514 | 0.1384 | 0 and 0 | 0.0311, 336* | 0.0697, 664* | 0.0835, 753* | 0.0899, 793* | 0.0958, 832* and 832 | 0.0827, 744* | 0.0669, 641* |
| tknn5 | Tb20 | -0.0058 | +0.0004 | -0.00619 | 0.00425 | 0.1203 | 0 and 0 | 0.0312, 372* | 0.0689, 714* | 0.0827, 797* | 0.0881, 845* | 0.0931, 874* and 877 | 0.0805, 789* | 0.0598, 659* |
| tknn5 | N10 | -0.0032 | +0.0014 | -0.00452 | 0.00584 | 0.1494 | 0 and 0 | 0.0309, 290* | 0.0691, 616* | 0.0827, 712* | 0.0888, 762* | 0.0917, 785* and 788 | 0.0815, 703* | 0.0663, 597* |
| tknn5 | N20 | -0.0036 | -0.0006 | -0.00297 | 0.00447 | 0.1229 | 0 and 0 | 0.0312, 399* | 0.0690, 737* | 0.0831, 827* | 0.0882, 859* | 0.0850, 854* and 856 | 0.0795, 803* | 0.0599, 680* |
| tknn5 | IS | +0.0025 | -0.0001 | +0.00260 | 0.00259 | 0.0369 | 0 and 0 | 0.0316, 909* | 0.0357, 933* | 0.0357, 933* | 0.0367, 949 | 0.0357, 949 and 949 | 0.0355, 935* | 0.0355, 935* |
| tknn20 | F5 | -0.0041 | -0.0152 | +0.01104 | 0.00531 | 0.1426 | 0 and 0 | 0.0341, 381* | 0.0700, 663* | 0.0811, 736* | 0.0830, 765* | 0.0834, 778* and 778 | 0.0771, 708* | 0.0693, 659* |
| tknn20 | F10 | -0.0022 | -0.0027 | +0.00047 | 0.00429 | 0.1208 | 0 and 0 | 0.0329, 396* | 0.0677, 726* | 0.0785, 794* | 0.0809, 809* | 0.0818, 825* and 825 | 0.0751, 775* | 0.0624, 686* |
| tknn20 | F20 | -0.0053 | -0.0024 | -0.00296 | 0.00358 | 0.1081 | 0 and 0 | 0.0323, 452* | 0.0663, 775* | 0.0767, 839* | 0.0793, 860* | 0.0806, 873* and 873 | 0.0735, 818* | 0.0585, 719* |
| tknn20 | P5 | +0.0004 | +0.0025 | -0.00202 | 0.00577 | 0.1576 | 0 and 0 | 0.0437, 420* | 0.0848, 702* | 0.1024, 785* | 0.1025, 814* | 0.1011, 820* and 821 | 0.0937, 754* | 0.0849, 698* |
| tknn20 | P10 | -0.0039 | +0.0048 | -0.00870 | 0.00475 | 0.1432 | 0 and 0 | 0.0440, 456* | 0.0853, 752* | 0.1029, 826* | 0.1036, 843* | 0.1025, 855* and 857 | 0.0944, 797* | 0.0790, 710* |
| tknn20 | P20 | -0.0050 | +0.0014 | -0.00636 | 0.00408 | 0.1366 | 0 and 0 | 0.0440, 461* | 0.0836, 775* | 0.1002, 843* | 0.0992, 866* | 0.0992, 869* and 873 | 0.0913, 809* | 0.0702, 682* |
| tknn20 | R5 | +0.0026 | -0.0018 | +0.00442 | 0.00513 | 0.1326 | 0 and 0 | 0.0310, 355* | 0.0640, 656* | 0.0741, 733* | 0.0769, 769* | 0.0779, 780* and 781 | 0.0712, 713* | 0.0641, 655* |
| tknn20 | R10 | -0.0034 | -0.0011 | -0.00232 | 0.00440 | 0.1214 | 0 and 0 | 0.0311, 370* | 0.0646, 690* | 0.0749, 774* | 0.0781, 798* | 0.0797, 819* and 821 | 0.0723, 739* | 0.0620, 668* |
| tknn20 | R20 | -0.0046 | -0.0016 | -0.00291 | 0.00343 | 0.1050 | 0 and 0 | 0.0314, 433* | 0.0646, 766* | 0.0749, 826* | 0.0782, 849* | 0.0797, 867* and 868 | 0.0722, 807* | 0.0571, 710* |
| tknn20 | T5 | -0.0001 | -0.0033 | +0.00320 | 0.00473 | 0.1250 | 0 and 0 | 0.0312, 404* | 0.0645, 684* | 0.0748, 754* | 0.0781, 784* | 0.0795, 802* and 806 | 0.0722, 736* | 0.0646, 686* |
| tknn20 | T10 | -0.0071 | -0.0030 | -0.00410 | 0.00380 | 0.1131 | 0 and 0 | 0.0313, 420* | 0.0646, 739* | 0.0749, 797* | 0.0789, 829* | 0.0815, 856* and 858 | 0.0726, 784* | 0.0620, 722* |
| tknn20 | T20 | -0.0045 | -0.0022 | -0.00229 | 0.00323 | 0.1065 | 0 and 0 | 0.0313, 425* | 0.0634, 752* | 0.0730, 812* | 0.0784, 859* | 0.0824, 885* and 886 | 0.0710, 801* | 0.0563, 686* |
| tknn20 | Tb10 | -0.0019 | -0.0050 | +0.00317 | 0.00394 | 0.1183 | 0 and 0 | 0.0312, 385* | 0.0645, 711* | 0.0751, 769* | 0.0764, 795* | 0.0792, 817* and 818 | 0.0717, 761* | 0.0618, 684* |
| tknn20 | Tb20 | -0.0049 | -0.0025 | -0.00240 | 0.00339 | 0.1107 | 0 and 0 | 0.0313, 407* | 0.0638, 737* | 0.0743, 814* | 0.0726, 806* | 0.0781, 848* and 849 | 0.0699, 784* | 0.0565, 680* |
| tknn20 | N10 | +0.0013 | -0.0023 | +0.00359 | 0.00396 | 0.1166 | 0 and 0 | 0.0310, 390* | 0.0643, 705* | 0.0748, 785* | 0.0770, 808* | 0.0765, 816* and 819 | 0.0713, 749* | 0.0615, 683* |
| tknn20 | N20 | -0.0033 | -0.0041 | +0.00072 | 0.00342 | 0.1109 | 0 and 0 | 0.0312, 434* | 0.0641, 745* | 0.0747, 811* | 0.0768, 834* | 0.0732, 821* and 825 | 0.0703, 784* | 0.0566, 684* |
| tknn20 | IS | +0.0000 | -0.0008 | +0.00079 | 0.00258 | 0.0541 | 0 and 0 | 0.0315, 741* | 0.0455, 900* | 0.0477, 915* | 0.0527, 946 | 0.0509, 950 and 953 | 0.0470, 910* | 0.0470, 910* |

### Study A, D3_rho95, 200 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0088 | +0.0218 | -0.01296 | 0.01251 | 0.3427 | 0 and 0 | 0.0716, 314* | 0.1475, 583* | 0.2534, 788* | 0.2019, 766* | 0.1915, 762* and 766 | 0.1726, 650* | 0.1394, 556* |
| ridge | F10 | +0.0055 | +0.0195 | -0.01400 | 0.01162 | 0.3111 | 0 and 0 | 0.0702, 319* | 0.1440, 616* | 0.2438, 813* | 0.1996, 797* | 0.1869, 780* and 781 | 0.1691, 683* | 0.1206, 541* |
| ridge | F20 | +0.0067 | +0.0220 | -0.01524 | 0.01120 | 0.3009 | 0 and 0 | 0.0704, 335* | 0.1426, 621* | 0.2348, 815* | 0.1958, 802* | 0.1825, 781* and 787 | 0.1659, 689* | 0.1066, 499* |
| ridge | P5 | +0.0106 | +0.0247 | -0.01406 | 0.01463 | 0.4057 | 0 and 0 | 0.0898, 312* | 0.1684, 550* | 0.3012, 773* | 0.2359, 766* | 0.2122, 727* and 732 | 0.1961, 620* | 0.1515, 510* |
| ridge | P10 | +0.0107 | +0.0247 | -0.01402 | 0.01433 | 0.3938 | 0 and 0 | 0.0901, 331* | 0.1681, 561* | 0.2961, 777* | 0.2345, 776* | 0.2104, 733* and 736 | 0.1949, 631* | 0.1354, 472* |
| ridge | P20 | +0.0107 | +0.0251 | -0.01445 | 0.01418 | 0.3882 | 0 and 0 | 0.0903, 336* | 0.1675, 566* | 0.2889, 780* | 0.2325, 786* | 0.2086, 735* and 740 | 0.1935, 636* | 0.1188, 431* |
| ridge | R5 | +0.0106 | +0.0135 | -0.00290 | 0.01073 | 0.3674 | 0 and 0 | 0.0655, 267* | 0.1347, 507* | 0.2275, 721* | 0.1894, 698* | 0.1764, 682* and 685 | 0.1594, 585* | 0.1316, 492* |
| ridge | R10 | +0.0123 | +0.0129 | -0.00061 | 0.01064 | 0.3587 | 0 and 0 | 0.0658, 268* | 0.1345, 521* | 0.2234, 735* | 0.1879, 718* | 0.1743, 697* and 700 | 0.1584, 597* | 0.1136, 446* |
| ridge | R20 | +0.0121 | +0.0133 | -0.00126 | 0.01039 | 0.3473 | 0 and 0 | 0.0660, 285* | 0.1342, 538* | 0.2199, 740* | 0.1858, 720* | 0.1721, 701* and 709 | 0.1571, 613* | 0.1007, 416* |
| ridge | T5 | +0.0081 | +0.0157 | -0.00756 | 0.00977 | 0.3473 | 0 and 0 | 0.0654, 278* | 0.1345, 541* | 0.2268, 741* | 0.1887, 736* | 0.1755, 708* and 714 | 0.1590, 604* | 0.1314, 528* |
| ridge | T10 | +0.0078 | +0.0176 | -0.00985 | 0.00911 | 0.3175 | 0 and 0 | 0.0661, 307* | 0.1349, 573* | 0.2256, 780* | 0.1880, 782* | 0.1737, 751* and 763 | 0.1586, 638* | 0.1141, 500* |
| ridge | T20 | +0.0072 | +0.0185 | -0.01134 | 0.00893 | 0.3028 | 0 and 0 | 0.0664, 335* | 0.1344, 596* | 0.2208, 791* | 0.1852, 795* | 0.1704, 767* and 771 | 0.1566, 661* | 0.1012, 466* |
| ridge | Tb10 | +0.0083 | +0.0148 | -0.00650 | 0.00946 | 0.3331 | 0 and 0 | 0.0657, 285* | 0.1352, 550* | 0.2292, 770* | 0.1899, 761* | 0.1761, 736* and 740 | 0.1599, 626* | 0.1138, 476* |
| ridge | Tb20 | +0.0074 | +0.0163 | -0.00890 | 0.00921 | 0.3199 | 0 and 0 | 0.0660, 300* | 0.1353, 571* | 0.2287, 779* | 0.1889, 775* | 0.1746, 750* and 758 | 0.1594, 647* | 0.1009, 446* |
| ridge | N10 | +0.0098 | +0.0136 | -0.00385 | 0.01047 | 0.3682 | 0 and 0 | 0.0650, 262* | 0.1342, 505* | 0.2273, 724* | 0.1894, 707* | 0.1768, 684* and 689 | 0.1594, 568* | 0.1126, 432* |
| ridge | N20 | +0.0074 | +0.0153 | -0.00792 | 0.00944 | 0.3311 | 0 and 0 | 0.0657, 284* | 0.1353, 549* | 0.2298, 770* | 0.1903, 763* | 0.1764, 748* and 751 | 0.1601, 632* | 0.1006, 439* |
| ridge | IS | +0.0076 | +0.0198 | -0.01223 | 0.00886 | 0.2921 | 0 and 0 | 0.0668, 332* | 0.1328, 604* | 0.2068, 789* | 0.1813, 806* | 0.1669, 771* and 778 | 0.1536, 666* | 0.1536, 666* |
| tknn5 | F5 | +0.0055 | +0.0077 | -0.00219 | 0.01437 | 0.3361 | 0 and 0 | 0.0754, 336* | 0.1527, 618* | 0.2606, 813* | 0.2066, 792* | 0.1952, 783* and 784 | 0.1766, 683* | 0.1466, 606* |
| tknn5 | F10 | -0.0053 | +0.0155 | -0.02076 | 0.01206 | 0.2583 | 0 and 0 | 0.0735, 422* | 0.1427, 707* | 0.2241, 853* | 0.1859, 842* | 0.1726, 825* and 829 | 0.1605, 758* | 0.1241, 641* |
| tknn5 | F20 | -0.0045 | +0.0195 | -0.02398 | 0.01113 | 0.1977 | 0 and 0 | 0.0757, 556* | 0.1334, 791* | 0.1816, 899* | 0.1595, 901* | 0.1472, 881* and 884 | 0.1418, 815* | 0.1108, 709* |
| tknn5 | P5 | -0.0036 | +0.0243 | -0.02793 | 0.01650 | 0.3604 | 0 and 0 | 0.0942, 384* | 0.1701, 631* | 0.3004, 803* | 0.2302, 814* | 0.2059, 786* and 789 | 0.1925, 684* | 0.1573, 594* |
| tknn5 | P10 | +0.0068 | +0.0108 | -0.00400 | 0.01460 | 0.2706 | 0 and 0 | 0.0974, 526* | 0.1637, 750* | 0.2458, 868* | 0.2052, 877* | 0.1818, 858* and 862 | 0.1754, 774* | 0.1421, 694* |
| tknn5 | P20 | +0.0026 | +0.0115 | -0.00884 | 0.01418 | 0.2135 | 0 and 0 | 0.0982, 614* | 0.1489, 797* | 0.1927, 876* | 0.1714, 898* | 0.1549, 867* and 870 | 0.1517, 798* | 0.1213, 721* |
| tknn5 | R5 | +0.0063 | +0.0179 | -0.01160 | 0.01417 | 0.3343 | 0 and 0 | 0.0681, 317* | 0.1408, 580* | 0.2426, 790* | 0.2000, 772* | 0.1887, 760* and 763 | 0.1678, 659* | 0.1393, 576* |
| tknn5 | R10 | +0.0008 | +0.0189 | -0.01817 | 0.01188 | 0.2715 | 0 and 0 | 0.0697, 396* | 0.1377, 671* | 0.2147, 826* | 0.1856, 830* | 0.1722, 805* and 813 | 0.1584, 720* | 0.1199, 612* |
| tknn5 | R20 | +0.0006 | +0.0138 | -0.01321 | 0.01090 | 0.2064 | 0 and 0 | 0.0715, 478* | 0.1287, 771* | 0.1793, 878* | 0.1583, 879* | 0.1452, 861* and 863 | 0.1388, 807* | 0.1061, 677* |
| tknn5 | T5 | +0.0079 | +0.0213 | -0.01342 | 0.01355 | 0.3046 | 0 and 0 | 0.0697, 364* | 0.1431, 655* | 0.2550, 826* | 0.2014, 815* | 0.1887, 800* and 801 | 0.1693, 723* | 0.1414, 649* |
| tknn5 | T10 | +0.0027 | +0.0275 | -0.02480 | 0.01185 | 0.2435 | 0 and 0 | 0.0709, 427* | 0.1343, 715* | 0.2061, 855* | 0.1843, 876* | 0.1678, 856* and 859 | 0.1517, 766* | 0.1178, 655* |
| tknn5 | T20 | -0.0058 | +0.0186 | -0.02441 | 0.01144 | 0.2092 | 0 and 0 | 0.0711, 495* | 0.1233, 718* | 0.1575, 795* | 0.1707, 885* | 0.1511, 859* and 865 | 0.1390, 778* | 0.1001, 623* |
| tknn5 | Tb10 | +0.0094 | +0.0122 | -0.00280 | 0.01229 | 0.2922 | 0 and 0 | 0.0674, 350* | 0.1313, 609* | 0.2070, 787* | 0.1776, 768* | 0.1702, 766* and 769 | 0.1490, 658* | 0.1152, 545* |
| tknn5 | Tb20 | +0.0012 | +0.0178 | -0.01661 | 0.01032 | 0.2073 | 0 and 0 | 0.0683, 459* | 0.1216, 739* | 0.1726, 875* | 0.1512, 861* | 0.1414, 848* and 852 | 0.1300, 771* | 0.1021, 656* |
| tknn5 | N10 | +0.0014 | +0.0167 | -0.01530 | 0.01263 | 0.3509 | 0 and 0 | 0.0653, 276* | 0.1326, 557* | 0.2301, 755* | 0.1775, 706* | 0.1632, 687* and 690 | 0.1530, 615* | 0.1149, 487* |
| tknn5 | N20 | +0.0055 | +0.0169 | -0.01142 | 0.01084 | 0.2581 | 0 and 0 | 0.0677, 404* | 0.1235, 638* | 0.1845, 811* | 0.1465, 756* | 0.1455, 765* and 768 | 0.1323, 670* | 0.1024, 562* |
| tknn5 | IS | +0.0049 | +0.0167 | -0.01179 | 0.01042 | 0.1506 | 0 and 0 | 0.0701, 671* | 0.0761, 697* | 0.0752, 690* | 0.0818, 767* | 0.0755, 753* and 755 | 0.0754, 693* | 0.0754, 693* |
| tknn20 | F5 | +0.0086 | +0.0201 | -0.01155 | 0.01356 | 0.3426 | 0 and 0 | 0.0724, 320* | 0.1468, 573* | 0.2544, 786* | 0.1980, 766* | 0.1865, 752* and 756 | 0.1695, 645* | 0.1405, 548* |
| tknn20 | F10 | -0.0045 | +0.0158 | -0.02028 | 0.01198 | 0.2794 | 0 and 0 | 0.0715, 368* | 0.1423, 659* | 0.2299, 850* | 0.1891, 826* | 0.1748, 796* and 798 | 0.1623, 715* | 0.1222, 585* |
| tknn20 | F20 | -0.0011 | +0.0200 | -0.02113 | 0.01163 | 0.2454 | 0 and 0 | 0.0723, 415* | 0.1382, 698* | 0.2088, 869* | 0.1745, 860* | 0.1607, 829* and 834 | 0.1530, 744* | 0.1080, 603* |
| tknn20 | P5 | -0.0036 | +0.0145 | -0.01816 | 0.01585 | 0.3543 | 0 and 0 | 0.0912, 362* | 0.1672, 618* | 0.2992, 800* | 0.2273, 828* | 0.2032, 778* and 782 | 0.1903, 668* | 0.1534, 585* |
| tknn20 | P10 | +0.0001 | +0.0121 | -0.01200 | 0.01519 | 0.3077 | 0 and 0 | 0.0922, 432* | 0.1647, 686* | 0.2724, 846* | 0.2167, 852* | 0.1922, 823* and 828 | 0.1832, 729* | 0.1370, 605* |
| tknn20 | P20 | +0.0031 | +0.0114 | -0.00830 | 0.01508 | 0.2841 | 0 and 0 | 0.0928, 475* | 0.1621, 720* | 0.2495, 856* | 0.2069, 862* | 0.1847, 832* and 836 | 0.1777, 751* | 0.1194, 577* |
| tknn20 | R5 | +0.0046 | +0.0156 | -0.01094 | 0.01336 | 0.3590 | 0 and 0 | 0.0662, 265* | 0.1353, 523* | 0.2285, 740* | 0.1882, 712* | 0.1781, 701* and 705 | 0.1597, 590* | 0.1337, 517* |
| tknn20 | R10 | +0.0033 | +0.0130 | -0.00969 | 0.01230 | 0.2951 | 0 and 0 | 0.0673, 338* | 0.1346, 605* | 0.2218, 799* | 0.1803, 784* | 0.1682, 767* and 768 | 0.1554, 681* | 0.1163, 536* |
| tknn20 | R20 | +0.0011 | +0.0152 | -0.01407 | 0.01158 | 0.2533 | 0 and 0 | 0.0681, 397* | 0.1314, 672* | 0.2002, 836* | 0.1669, 817* | 0.1549, 799* and 802 | 0.1469, 719* | 0.1029, 553* |
| tknn20 | T5 | +0.0038 | +0.0163 | -0.01247 | 0.01342 | 0.3575 | 0 and 0 | 0.0667, 285* | 0.1340, 543* | 0.2256, 734* | 0.1810, 707* | 0.1731, 701* and 705 | 0.1559, 615* | 0.1322, 533* |
| tknn20 | T10 | +0.0085 | +0.0222 | -0.01378 | 0.01226 | 0.2676 | 0 and 0 | 0.0686, 372* | 0.1298, 650* | 0.1921, 796* | 0.1699, 802* | 0.1602, 787* and 791 | 0.1453, 691* | 0.1143, 601* |
| tknn20 | T20 | -0.0009 | +0.0229 | -0.02383 | 0.01170 | 0.2014 | 0 and 0 | 0.0693, 493* | 0.1215, 745* | 0.1678, 865* | 0.1537, 873* | 0.1397, 858* and 862 | 0.1295, 774* | 0.1007, 660* |
| tknn20 | Tb10 | +0.0045 | +0.0165 | -0.01200 | 0.01186 | 0.2897 | 0 and 0 | 0.0676, 352* | 0.1328, 609* | 0.2110, 794* | 0.1719, 767* | 0.1625, 756* and 758 | 0.1510, 657* | 0.1156, 542* |
| tknn20 | Tb20 | +0.0036 | +0.0216 | -0.01804 | 0.01161 | 0.2516 | 0 and 0 | 0.0683, 395* | 0.1305, 686* | 0.1991, 839* | 0.1607, 805* | 0.1522, 791* and 796 | 0.1442, 730* | 0.1027, 551* |
| tknn20 | N10 | +0.0008 | +0.0138 | -0.01307 | 0.01249 | 0.3693 | 0 and 0 | 0.0647, 271* | 0.1309, 507* | 0.2153, 712* | 0.1819, 707* | 0.1644, 665* and 668 | 0.1522, 579* | 0.1125, 446* |
| tknn20 | N20 | +0.0028 | +0.0199 | -0.01716 | 0.01189 | 0.2875 | 0 and 0 | 0.0676, 353* | 0.1328, 620* | 0.2093, 804* | 0.1669, 751* | 0.1585, 748* and 753 | 0.1500, 671* | 0.1026, 521* |
| tknn20 | IS | -0.0012 | +0.0203 | -0.02148 | 0.01140 | 0.1552 | 0 and 0 | 0.0699, 624* | 0.0989, 785* | 0.1131, 825* | 0.1203, 880* | 0.1088, 863* and 867 | 0.0995, 786* | 0.0995, 786* |

### Study A, D3_rho95, 500 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0064 | +0.0064 | -0.00002 | 0.00701 | 0.2323 | 0 and 0 | 0.0468, 282* | 0.1125, 641* | 0.1856, 859* | 0.1551, 821* | 0.1541, 830* and 833 | 0.1382, 736* | 0.1066, 616* |
| ridge | F10 | +0.0052 | +0.0052 | +0.00005 | 0.00654 | 0.2129 | 0 and 0 | 0.0455, 335* | 0.1095, 672* | 0.1809, 881* | 0.1523, 845* | 0.1506, 849* and 853 | 0.1356, 765* | 0.0969, 619* |
| ridge | F20 | +0.0058 | +0.0040 | +0.00180 | 0.00624 | 0.2044 | 0 and 0 | 0.0450, 339* | 0.1076, 689* | 0.1751, 881* | 0.1494, 847* | 0.1462, 850* and 852 | 0.1326, 784* | 0.0809, 567* |
| ridge | P5 | +0.0166 | +0.0178 | -0.00117 | 0.00739 | 0.2696 | 0 and 0 | 0.0598, 341* | 0.1341, 661* | 0.2339, 858* | 0.1863, 832* | 0.1774, 825* and 829 | 0.1575, 727* | 0.1254, 636* |
| ridge | P10 | +0.0162 | +0.0183 | -0.00211 | 0.00720 | 0.2638 | 0 and 0 | 0.0599, 349* | 0.1341, 671* | 0.2336, 868* | 0.1859, 840* | 0.1766, 829* and 830 | 0.1571, 735* | 0.1069, 562* |
| ridge | P20 | +0.0163 | +0.0185 | -0.00221 | 0.00712 | 0.2599 | 0 and 0 | 0.0600, 354* | 0.1339, 680* | 0.2315, 869* | 0.1852, 846* | 0.1755, 834* and 839 | 0.1566, 740* | 0.0940, 518* |
| ridge | R5 | +0.0067 | +0.0119 | -0.00515 | 0.00533 | 0.2243 | 0 and 0 | 0.0427, 277* | 0.1028, 610* | 0.1707, 827* | 0.1434, 790* | 0.1415, 797* and 800 | 0.1278, 715* | 0.1058, 623* |
| ridge | R10 | +0.0064 | +0.0108 | -0.00439 | 0.00523 | 0.2200 | 0 and 0 | 0.0427, 290* | 0.1024, 625* | 0.1692, 833* | 0.1425, 800* | 0.1402, 807* and 813 | 0.1269, 727* | 0.0910, 556* |
| ridge | R20 | +0.0066 | +0.0108 | -0.00424 | 0.00508 | 0.2146 | 0 and 0 | 0.0428, 279* | 0.1023, 628* | 0.1685, 849* | 0.1420, 820* | 0.1391, 816* and 819 | 0.1264, 739* | 0.0771, 502* |
| ridge | T5 | +0.0064 | +0.0112 | -0.00480 | 0.00495 | 0.2165 | 0 and 0 | 0.0428, 279* | 0.1029, 626* | 0.1713, 856* | 0.1436, 810* | 0.1417, 819* and 824 | 0.1279, 742* | 0.1060, 640* |
| ridge | T10 | +0.0064 | +0.0112 | -0.00473 | 0.00449 | 0.2039 | 0 and 0 | 0.0429, 315* | 0.1030, 666* | 0.1713, 866* | 0.1434, 836* | 0.1408, 840* and 841 | 0.1276, 772* | 0.0915, 606* |
| ridge | T20 | +0.0068 | +0.0114 | -0.00465 | 0.00436 | 0.1973 | 0 and 0 | 0.0430, 309* | 0.1028, 677* | 0.1699, 878* | 0.1424, 847* | 0.1390, 850* and 852 | 0.1267, 780* | 0.0775, 546* |
| ridge | Tb10 | +0.0062 | +0.0116 | -0.00543 | 0.00457 | 0.2078 | 0 and 0 | 0.0429, 307* | 0.1031, 662* | 0.1723, 859* | 0.1439, 832* | 0.1417, 833* and 838 | 0.1282, 761* | 0.0915, 597* |
| ridge | Tb20 | +0.0066 | +0.0118 | -0.00517 | 0.00444 | 0.2020 | 0 and 0 | 0.0430, 307* | 0.1031, 666* | 0.1718, 875* | 0.1436, 843* | 0.1407, 843* and 847 | 0.1277, 770* | 0.0775, 530* |
| ridge | N10 | +0.0055 | +0.0112 | -0.00569 | 0.00529 | 0.2263 | 0 and 0 | 0.0427, 274* | 0.1028, 599* | 0.1713, 821* | 0.1438, 786* | 0.1425, 799* and 802 | 0.1282, 714* | 0.0912, 540* |
| ridge | N20 | +0.0059 | +0.0117 | -0.00581 | 0.00465 | 0.2109 | 0 and 0 | 0.0429, 292* | 0.1032, 645* | 0.1727, 857* | 0.1443, 825* | 0.1425, 831* and 834 | 0.1285, 758* | 0.0774, 512* |
| ridge | IS | +0.0065 | +0.0114 | -0.00496 | 0.00425 | 0.1906 | 0 and 0 | 0.0432, 316* | 0.1017, 695* | 0.1617, 878* | 0.1395, 855* | 0.1358, 856* and 857 | 0.1242, 784* | 0.1242, 784* |
| tknn5 | F5 | +0.0058 | +0.0202 | -0.01439 | 0.01173 | 0.2892 | 0 and 0 | 0.0473, 254* | 0.1157, 566* | 0.2044, 767* | 0.1622, 723* | 0.1645, 737* and 739 | 0.1451, 654* | 0.1111, 547* |
| tknn5 | F10 | +0.0007 | +0.0128 | -0.01211 | 0.00955 | 0.2395 | 0 and 0 | 0.0465, 294* | 0.1113, 632* | 0.1845, 820* | 0.1544, 782* | 0.1531, 792* and 795 | 0.1374, 720* | 0.1001, 584* |
| tknn5 | F20 | +0.0059 | +0.0100 | -0.00409 | 0.00785 | 0.1803 | 0 and 0 | 0.0478, 413* | 0.1080, 733* | 0.1628, 893* | 0.1407, 865* | 0.1359, 855* and 857 | 0.1263, 796* | 0.0853, 628* |
| tknn5 | P5 | +0.0060 | +0.0189 | -0.01288 | 0.01328 | 0.3214 | 0 and 0 | 0.0605, 289* | 0.1365, 583* | 0.2444, 794* | 0.1897, 755* | 0.1831, 752* and 757 | 0.1610, 646* | 0.1291, 562* |
| tknn5 | P10 | +0.0084 | +0.0226 | -0.01423 | 0.01116 | 0.2505 | 0 and 0 | 0.0631, 372* | 0.1360, 681* | 0.2295, 855* | 0.1807, 829* | 0.1707, 816* and 824 | 0.1553, 738* | 0.1121, 607* |
| tknn5 | P20 | +0.0046 | +0.0182 | -0.01352 | 0.00973 | 0.1778 | 0 and 0 | 0.0643, 499* | 0.1264, 823* | 0.1788, 910* | 0.1543, 908* | 0.1439, 895* and 898 | 0.1364, 855* | 0.0984, 713* |
| tknn5 | R5 | +0.0150 | +0.0163 | -0.00131 | 0.01161 | 0.2798 | 0 and 0 | 0.0430, 217* | 0.1068, 530* | 0.1933, 781* | 0.1539, 724* | 0.1576, 751* and 753 | 0.1376, 654* | 0.1113, 547* |
| tknn5 | R10 | +0.0093 | +0.0101 | -0.00083 | 0.00992 | 0.2482 | 0 and 0 | 0.0440, 271* | 0.1068, 593* | 0.1817, 813* | 0.1514, 773* | 0.1516, 785* and 787 | 0.1346, 694* | 0.0959, 557* |
| tknn5 | R20 | +0.0049 | +0.0116 | -0.00678 | 0.00798 | 0.1864 | 0 and 0 | 0.0458, 378* | 0.1055, 737* | 0.1628, 893* | 0.1404, 864* | 0.1369, 866* and 868 | 0.1258, 813* | 0.0826, 631* |
| tknn5 | T5 | +0.0135 | +0.0121 | +0.00140 | 0.01096 | 0.2594 | 0 and 0 | 0.0437, 268* | 0.1082, 585* | 0.1977, 816* | 0.1553, 758* | 0.1575, 775* and 776 | 0.1385, 691* | 0.1126, 599* |
| tknn5 | T10 | +0.0117 | +0.0053 | +0.00645 | 0.00880 | 0.1992 | 0 and 0 | 0.0454, 354* | 0.1079, 716* | 0.1849, 899* | 0.1489, 866* | 0.1449, 866* and 867 | 0.1320, 794* | 0.0974, 665* |
| tknn5 | T20 | +0.0097 | +0.0083 | +0.00148 | 0.00770 | 0.1558 | 0 and 0 | 0.0466, 453* | 0.1015, 786* | 0.1513, 899* | 0.1347, 905* | 0.1277, 888* and 891 | 0.1176, 839* | 0.0817, 692* |
| tknn5 | Tb10 | +0.0105 | -0.0008 | +0.01127 | 0.00921 | 0.2467 | 0 and 0 | 0.0436, 266* | 0.1046, 583* | 0.1846, 797* | 0.1435, 738* | 0.1496, 774* and 778 | 0.1301, 675* | 0.0944, 528* |
| tknn5 | Tb20 | +0.0068 | +0.0050 | +0.00183 | 0.00785 | 0.1953 | 0 and 0 | 0.0437, 346* | 0.0991, 684* | 0.1603, 864* | 0.1345, 826* | 0.1382, 847* and 851 | 0.1178, 752* | 0.0787, 569* |
| tknn5 | N10 | +0.0037 | +0.0093 | -0.00561 | 0.00958 | 0.2799 | 0 and 0 | 0.0425, 213* | 0.1050, 547* | 0.1958, 792* | 0.1489, 724* | 0.1482, 731* and 735 | 0.1331, 639* | 0.0939, 500* |
| tknn5 | N20 | +0.0095 | +0.0084 | +0.00106 | 0.00789 | 0.2310 | 0 and 0 | 0.0429, 281* | 0.1012, 626* | 0.1806, 828* | 0.1282, 744* | 0.1249, 742* and 744 | 0.1192, 703* | 0.0787, 513* |
| tknn5 | IS | -0.0005 | +0.0108 | -0.01134 | 0.00671 | 0.0849 | 0 and 0 | 0.0447, 744* | 0.0496, 777* | 0.0494, 773* | 0.0519, 810* | 0.0495, 807* and 811 | 0.0493, 772* | 0.0493, 772* |
| tknn20 | F5 | +0.0133 | +0.0164 | -0.00317 | 0.01066 | 0.2810 | 0 and 0 | 0.0471, 260* | 0.1143, 547* | 0.1969, 788* | 0.1588, 743* | 0.1596, 755* and 758 | 0.1419, 649* | 0.1094, 533* |
| tknn20 | F10 | +0.0040 | +0.0117 | -0.00774 | 0.00886 | 0.2328 | 0 and 0 | 0.0457, 294* | 0.1090, 637* | 0.1797, 819* | 0.1503, 780* | 0.1481, 777* and 779 | 0.1337, 705* | 0.0980, 589* |
| tknn20 | F20 | +0.0079 | +0.0127 | -0.00479 | 0.00746 | 0.1913 | 0 and 0 | 0.0460, 351* | 0.1056, 703* | 0.1647, 878* | 0.1385, 853* | 0.1335, 853* and 854 | 0.1245, 794* | 0.0824, 583* |
| tknn20 | P5 | +0.0183 | +0.0230 | -0.00479 | 0.01234 | 0.3192 | 0 and 0 | 0.0599, 294* | 0.1346, 579* | 0.2384, 796* | 0.1860, 743* | 0.1788, 734* and 742 | 0.1581, 646* | 0.1272, 559* |
| tknn20 | P10 | +0.0121 | +0.0218 | -0.00972 | 0.01058 | 0.2526 | 0 and 0 | 0.0611, 373* | 0.1331, 676* | 0.2269, 849* | 0.1777, 826* | 0.1668, 814* and 819 | 0.1524, 741* | 0.1090, 604* |
| tknn20 | P20 | +0.0094 | +0.0205 | -0.01107 | 0.01007 | 0.2074 | 0 and 0 | 0.0614, 457* | 0.1285, 772* | 0.2009, 891* | 0.1617, 876* | 0.1508, 863* and 866 | 0.1425, 812* | 0.0953, 640* |
| tknn20 | R5 | +0.0139 | +0.0167 | -0.00285 | 0.01077 | 0.2794 | 0 and 0 | 0.0427, 230* | 0.1050, 521* | 0.1853, 752* | 0.1498, 700* | 0.1528, 718* and 722 | 0.1340, 627* | 0.1093, 542* |
| tknn20 | R10 | +0.0149 | +0.0094 | +0.00553 | 0.00934 | 0.2513 | 0 and 0 | 0.0435, 266* | 0.1050, 578* | 0.1780, 792* | 0.1472, 752* | 0.1474, 763* and 765 | 0.1313, 677* | 0.0943, 541* |
| tknn20 | R20 | +0.0089 | +0.0080 | +0.00089 | 0.00769 | 0.1955 | 0 and 0 | 0.0444, 345* | 0.1031, 692* | 0.1647, 871* | 0.1367, 846* | 0.1336, 828* and 831 | 0.1232, 765* | 0.0802, 567* |
| tknn20 | T5 | +0.0108 | +0.0131 | -0.00236 | 0.00997 | 0.2635 | 0 and 0 | 0.0430, 260* | 0.1054, 545* | 0.1860, 783* | 0.1499, 724* | 0.1529, 742* and 744 | 0.1341, 645* | 0.1097, 562* |
| tknn20 | T10 | +0.0107 | +0.0015 | +0.00919 | 0.00886 | 0.2376 | 0 and 0 | 0.0436, 292* | 0.1027, 602* | 0.1685, 785* | 0.1385, 738* | 0.1442, 772* and 773 | 0.1259, 678* | 0.0928, 555* |
| tknn20 | T20 | +0.0086 | +0.0052 | +0.00335 | 0.00794 | 0.1797 | 0 and 0 | 0.0441, 361* | 0.0962, 724* | 0.1381, 860* | 0.1299, 852* | 0.1312, 866* and 868 | 0.1128, 775* | 0.0774, 612* |
| tknn20 | Tb10 | +0.0094 | +0.0048 | +0.00459 | 0.00893 | 0.2607 | 0 and 0 | 0.0425, 255* | 0.1012, 541* | 0.1723, 756* | 0.1345, 687* | 0.1395, 711* and 711 | 0.1241, 625* | 0.0913, 499* |
| tknn20 | Tb20 | +0.0071 | +0.0058 | +0.00136 | 0.00739 | 0.1896 | 0 and 0 | 0.0433, 349* | 0.0983, 685* | 0.1539, 865* | 0.1255, 816* | 0.1278, 834* and 836 | 0.1150, 752* | 0.0777, 587* |
| tknn20 | N10 | +0.0050 | +0.0105 | -0.00554 | 0.00935 | 0.2890 | 0 and 0 | 0.0423, 228* | 0.1033, 494* | 0.1844, 745* | 0.1444, 672* | 0.1432, 685* and 689 | 0.1295, 594* | 0.0924, 445* |
| tknn20 | N20 | +0.0140 | +0.0081 | +0.00596 | 0.00787 | 0.2437 | 0 and 0 | 0.0427, 265* | 0.1001, 575* | 0.1675, 787* | 0.1338, 728* | 0.1265, 720* and 722 | 0.1196, 654* | 0.0775, 464* |
| tknn20 | IS | +0.0029 | +0.0106 | -0.00773 | 0.00714 | 0.0959 | 0 and 0 | 0.0447, 648* | 0.0666, 817* | 0.0728, 853* | 0.0796, 905* | 0.0750, 889* and 890 | 0.0674, 827* | 0.0674, 827* |

### Study A, D3_rho95, 1000 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0053 | +0.0037 | +0.00160 | 0.00419 | 0.1697 | 0 and 0 | 0.0336, 307* | 0.0888, 700* | 0.1396, 865* | 0.1208, 836* | 0.1219, 847* and 848 | 0.1110, 786* | 0.0902, 707* |
| ridge | F10 | +0.0060 | +0.0060 | +0.00003 | 0.00407 | 0.1594 | 0 and 0 | 0.0323, 306* | 0.0856, 704* | 0.1343, 883* | 0.1170, 856* | 0.1176, 857* and 858 | 0.1074, 800* | 0.0768, 657* |
| ridge | F20 | +0.0059 | +0.0061 | -0.00016 | 0.00390 | 0.1510 | 0 and 0 | 0.0318, 316* | 0.0840, 721* | 0.1312, 893* | 0.1151, 855* | 0.1152, 862* and 865 | 0.1056, 809* | 0.0685, 637* |
| ridge | P5 | +0.0065 | +0.0048 | +0.00168 | 0.00394 | 0.2103 | 0 and 0 | 0.0425, 308* | 0.1025, 643* | 0.1719, 852* | 0.1435, 824* | 0.1423, 824* and 824 | 0.1278, 750* | 0.1053, 653* |
| ridge | P10 | +0.0063 | +0.0043 | +0.00198 | 0.00383 | 0.2073 | 0 and 0 | 0.0425, 310* | 0.1024, 656* | 0.1716, 855* | 0.1433, 835* | 0.1419, 827* and 832 | 0.1276, 756* | 0.0908, 604* |
| ridge | P20 | +0.0059 | +0.0041 | +0.00186 | 0.00375 | 0.2052 | 0 and 0 | 0.0425, 314* | 0.1024, 663* | 0.1709, 854* | 0.1429, 836* | 0.1412, 828* and 836 | 0.1273, 764* | 0.0768, 534* |
| ridge | R5 | +0.0053 | +0.0065 | -0.00128 | 0.00280 | 0.1596 | 0 and 0 | 0.0306, 286* | 0.0810, 694* | 0.1279, 866* | 0.1117, 838* | 0.1117, 840* and 840 | 0.1023, 797* | 0.0836, 708* |
| ridge | R10 | +0.0065 | +0.0069 | -0.00041 | 0.00278 | 0.1589 | 0 and 0 | 0.0306, 315* | 0.0810, 686* | 0.1277, 870* | 0.1116, 840* | 0.1115, 849* and 849 | 0.1021, 798* | 0.0772, 658* |
| ridge | R20 | +0.0064 | +0.0066 | -0.00012 | 0.00267 | 0.1556 | 0 and 0 | 0.0307, 316* | 0.0810, 696* | 0.1274, 877* | 0.1114, 842* | 0.1110, 849* and 849 | 0.1019, 800* | 0.0662, 599* |
| ridge | T5 | +0.0053 | +0.0063 | -0.00102 | 0.00259 | 0.1561 | 0 and 0 | 0.0307, 281* | 0.0812, 701* | 0.1284, 872* | 0.1119, 848* | 0.1118, 851* and 853 | 0.1024, 800* | 0.0837, 718* |
| ridge | T10 | +0.0054 | +0.0065 | -0.00106 | 0.00232 | 0.1505 | 0 and 0 | 0.0307, 314* | 0.0812, 702* | 0.1284, 886* | 0.1118, 861* | 0.1115, 862* and 862 | 0.1023, 814* | 0.0773, 686* |
| ridge | T20 | +0.0053 | +0.0060 | -0.00072 | 0.00227 | 0.1469 | 0 and 0 | 0.0307, 319* | 0.0811, 714* | 0.1281, 894* | 0.1115, 865* | 0.1108, 865* and 866 | 0.1019, 822* | 0.0663, 619* |
| ridge | Tb10 | +0.0056 | +0.0063 | -0.00076 | 0.00235 | 0.1517 | 0 and 0 | 0.0307, 308* | 0.0812, 697* | 0.1286, 885* | 0.1120, 859* | 0.1118, 859* and 860 | 0.1024, 816* | 0.0773, 683* |
| ridge | Tb20 | +0.0053 | +0.0060 | -0.00069 | 0.00228 | 0.1488 | 0 and 0 | 0.0307, 313* | 0.0812, 713* | 0.1286, 892* | 0.1118, 862* | 0.1114, 863* and 864 | 0.1023, 811* | 0.0663, 619* |
| ridge | N10 | +0.0063 | +0.0057 | +0.00055 | 0.00284 | 0.1607 | 0 and 0 | 0.0307, 291* | 0.0813, 684* | 0.1285, 862* | 0.1121, 836* | 0.1123, 835* and 839 | 0.1027, 793* | 0.0773, 657* |
| ridge | N20 | +0.0057 | +0.0064 | -0.00076 | 0.00243 | 0.1540 | 0 and 0 | 0.0307, 302* | 0.0813, 697* | 0.1289, 879* | 0.1122, 856* | 0.1123, 864* and 864 | 0.1027, 810* | 0.0663, 605* |
| ridge | IS | +0.0047 | +0.0057 | -0.00100 | 0.00223 | 0.1422 | 0 and 0 | 0.0308, 327* | 0.0805, 733* | 0.1241, 893* | 0.1096, 868* | 0.1084, 868* and 868 | 0.1002, 824* | 0.1002, 824* |
| tknn5 | F5 | +0.0055 | -0.0044 | +0.00989 | 0.01087 | 0.2656 | 0 and 0 | 0.0334, 202* | 0.0922, 490* | 0.1607, 742* | 0.1299, 662* | 0.1377, 708* and 708 | 0.1209, 613* | 0.0951, 505* |
| tknn5 | F10 | -0.0079 | +0.0031 | -0.01096 | 0.00854 | 0.2254 | 0 and 0 | 0.0326, 206* | 0.0893, 546* | 0.1521, 778* | 0.1263, 725* | 0.1333, 758* and 759 | 0.1175, 678* | 0.0812, 498* |
| tknn5 | F20 | +0.0047 | -0.0025 | +0.00716 | 0.00675 | 0.1668 | 0 and 0 | 0.0331, 331* | 0.0883, 679* | 0.1419, 878* | 0.1221, 840* | 0.1240, 858* and 859 | 0.1123, 792* | 0.0729, 601* |
| tknn5 | P5 | -0.0048 | -0.0059 | +0.00107 | 0.01170 | 0.2861 | 0 and 0 | 0.0422, 222* | 0.1054, 521* | 0.1982, 769* | 0.1522, 708* | 0.1579, 729* and 731 | 0.1369, 635* | 0.1101, 537* |
| tknn5 | P10 | -0.0041 | -0.0036 | -0.00057 | 0.00921 | 0.2405 | 0 and 0 | 0.0438, 307* | 0.1072, 615* | 0.1900, 826* | 0.1523, 784* | 0.1539, 791* and 793 | 0.1361, 715* | 0.0961, 554* |
| tknn5 | P20 | -0.0062 | -0.0019 | -0.00426 | 0.00770 | 0.1811 | 0 and 0 | 0.0454, 365* | 0.1050, 726* | 0.1660, 895* | 0.1394, 869* | 0.1366, 866* and 873 | 0.1256, 807* | 0.0821, 614* |
| tknn5 | R5 | -0.0025 | +0.0117 | -0.01417 | 0.01061 | 0.2525 | 0 and 0 | 0.0303, 174* | 0.0843, 466* | 0.1494, 734* | 0.1224, 666* | 0.1298, 709* and 711 | 0.1132, 609* | 0.0888, 491* |
| tknn5 | R10 | -0.0089 | -0.0039 | -0.00503 | 0.00831 | 0.2046 | 0 and 0 | 0.0311, 242* | 0.0863, 588* | 0.1511, 819* | 0.1250, 771* | 0.1322, 793* and 794 | 0.1154, 718* | 0.0828, 576* |
| tknn5 | R20 | -0.0100 | -0.0016 | -0.00833 | 0.00667 | 0.1672 | 0 and 0 | 0.0321, 306* | 0.0865, 695* | 0.1419, 859* | 0.1223, 832* | 0.1244, 847* and 851 | 0.1118, 791* | 0.0712, 605* |
| tknn5 | T5 | +0.0003 | +0.0041 | -0.00378 | 0.00978 | 0.2372 | 0 and 0 | 0.0307, 193* | 0.0853, 513* | 0.1525, 773* | 0.1237, 701* | 0.1305, 732* and 734 | 0.1142, 648* | 0.0898, 537* |
| tknn5 | T10 | -0.0037 | -0.0027 | -0.00097 | 0.00746 | 0.1757 | 0 and 0 | 0.0320, 281* | 0.0877, 657* | 0.1565, 889* | 0.1256, 827* | 0.1277, 841* and 842 | 0.1146, 775* | 0.0841, 640* |
| tknn5 | T20 | -0.0027 | +0.0014 | -0.00409 | 0.00611 | 0.1336 | 0 and 0 | 0.0327, 350* | 0.0846, 795* | 0.1386, 939 | 0.1138, 908* | 0.1105, 903* and 903 | 0.1031, 860* | 0.0709, 692* |
| tknn5 | Tb10 | +0.0047 | +0.0060 | -0.00132 | 0.00747 | 0.1912 | 0 and 0 | 0.0307, 253* | 0.0845, 619* | 0.1523, 844* | 0.1211, 791* | 0.1292, 822* and 825 | 0.1121, 748* | 0.0811, 594* |
| tknn5 | Tb20 | +0.0061 | -0.0009 | +0.00696 | 0.00669 | 0.1734 | 0 and 0 | 0.0309, 288* | 0.0817, 630* | 0.1395, 843* | 0.1114, 790* | 0.1218, 831* and 831 | 0.1040, 740* | 0.0680, 551* |
| tknn5 | N10 | +0.0027 | +0.0104 | -0.00771 | 0.00839 | 0.2350 | 0 and 0 | 0.0298, 194* | 0.0831, 513* | 0.1516, 762* | 0.1206, 700* | 0.1258, 722* and 722 | 0.1109, 633* | 0.0796, 497* |
| tknn5 | N20 | -0.0077 | +0.0025 | -0.01022 | 0.00685 | 0.1977 | 0 and 0 | 0.0305, 215* | 0.0833, 581* | 0.1519, 839* | 0.1190, 751* | 0.1153, 754* and 755 | 0.1067, 689* | 0.0683, 489* |
| tknn5 | IS | +0.0020 | +0.0010 | +0.00107 | 0.00482 | 0.0520 | 0 and 0 | 0.0317, 798* | 0.0354, 845* | 0.0353, 843* | 0.0365, 857* | 0.0352, 851* and 852 | 0.0352, 842* | 0.0352, 842* |
| tknn20 | F5 | -0.0020 | +0.0010 | -0.00303 | 0.01004 | 0.2530 | 0 and 0 | 0.0333, 206* | 0.0911, 520* | 0.1551, 736* | 0.1274, 690* | 0.1338, 716* and 718 | 0.1183, 636* | 0.0938, 534* |
| tknn20 | F10 | -0.0039 | -0.0023 | -0.00159 | 0.00789 | 0.2066 | 0 and 0 | 0.0324, 234* | 0.0880, 576* | 0.1468, 797* | 0.1230, 756* | 0.1287, 782* and 786 | 0.1142, 702* | 0.0799, 530* |
| tknn20 | F20 | +0.0096 | +0.0003 | +0.00933 | 0.00645 | 0.1638 | 0 and 0 | 0.0324, 296* | 0.0859, 686* | 0.1375, 875* | 0.1176, 843* | 0.1192, 852* and 852 | 0.1082, 795* | 0.0711, 592* |
| tknn20 | P5 | -0.0019 | +0.0075 | -0.00948 | 0.01055 | 0.2803 | 0 and 0 | 0.0418, 216* | 0.1033, 534* | 0.1883, 764* | 0.1480, 692* | 0.1519, 714* and 717 | 0.1327, 632* | 0.1077, 544* |
| tknn20 | P10 | +0.0016 | +0.0023 | -0.00079 | 0.00860 | 0.2390 | 0 and 0 | 0.0427, 265* | 0.1039, 603* | 0.1817, 824* | 0.1461, 769* | 0.1471, 777* and 780 | 0.1307, 695* | 0.0932, 556* |
| tknn20 | P20 | -0.0038 | -0.0004 | -0.00345 | 0.00736 | 0.1860 | 0 and 0 | 0.0438, 323* | 0.1025, 713* | 0.1671, 886* | 0.1364, 855* | 0.1332, 850* and 853 | 0.1231, 792* | 0.0795, 584* |
| tknn20 | R5 | +0.0013 | +0.0176 | -0.01631 | 0.00902 | 0.2314 | 0 and 0 | 0.0303, 186* | 0.0834, 479* | 0.1438, 759* | 0.1200, 698* | 0.1265, 735* and 736 | 0.1109, 631* | 0.0876, 505* |
| tknn20 | R10 | -0.0031 | +0.0068 | -0.00987 | 0.00765 | 0.2003 | 0 and 0 | 0.0306, 214* | 0.0841, 589* | 0.1433, 821* | 0.1204, 769* | 0.1265, 796* and 796 | 0.1111, 718* | 0.0807, 557* |
| tknn20 | R20 | -0.0026 | +0.0011 | -0.00366 | 0.00654 | 0.1696 | 0 and 0 | 0.0314, 285* | 0.0839, 649* | 0.1365, 855* | 0.1173, 809* | 0.1197, 832* and 835 | 0.1073, 764* | 0.0693, 564* |
| tknn20 | T5 | +0.0061 | +0.0136 | -0.00748 | 0.00817 | 0.2144 | 0 and 0 | 0.0306, 219* | 0.0845, 535* | 0.1471, 796* | 0.1217, 730* | 0.1285, 775* and 777 | 0.1125, 675* | 0.0888, 560* |
| tknn20 | T10 | +0.0016 | +0.0034 | -0.00171 | 0.00681 | 0.1786 | 0 and 0 | 0.0312, 249* | 0.0850, 645* | 0.1457, 865* | 0.1206, 820* | 0.1263, 839* and 840 | 0.1112, 775* | 0.0817, 627* |
| tknn20 | T20 | +0.0054 | -0.0005 | +0.00592 | 0.00636 | 0.1623 | 0 and 0 | 0.0313, 294* | 0.0811, 665* | 0.1270, 843* | 0.1109, 821* | 0.1188, 855* and 855 | 0.1020, 774* | 0.0678, 579* |
| tknn20 | Tb10 | +0.0012 | +0.0030 | -0.00175 | 0.00716 | 0.2033 | 0 and 0 | 0.0303, 224* | 0.0827, 582* | 0.1432, 795* | 0.1161, 742* | 0.1230, 777* and 777 | 0.1077, 700* | 0.0794, 570* |
| tknn20 | Tb20 | +0.0059 | -0.0036 | +0.00949 | 0.00667 | 0.1812 | 0 and 0 | 0.0305, 245* | 0.0804, 599* | 0.1329, 815* | 0.1050, 742* | 0.1167, 796* and 797 | 0.1005, 709* | 0.0669, 522* |
| tknn20 | N10 | +0.0047 | +0.0136 | -0.00885 | 0.00781 | 0.2294 | 0 and 0 | 0.0300, 205* | 0.0828, 528* | 0.1461, 752* | 0.1190, 702* | 0.1229, 719* and 719 | 0.1093, 658* | 0.0793, 513* |
| tknn20 | N20 | -0.0045 | +0.0028 | -0.00731 | 0.00662 | 0.2043 | 0 and 0 | 0.0305, 233* | 0.0825, 558* | 0.1440, 802* | 0.1164, 747* | 0.1129, 737* and 740 | 0.1048, 677* | 0.0677, 480* |
| tknn20 | IS | +0.0004 | +0.0015 | -0.00103 | 0.00525 | 0.0644 | 0 and 0 | 0.0316, 670* | 0.0490, 866* | 0.0526, 887* | 0.0574, 920* | 0.0547, 917* and 918 | 0.0504, 871* | 0.0504, 871* |

### Study A, D4, 200 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | -0.0010 | -0.0024 | +0.00144 | 0.00265 | 0.0939 | 0 and 0 | 0.0745, 886* | 0.0762, 898* | 0.0769, 895* | 0.0782, 923* | 0.0747, 918* and 920 | 0.0755, 886* | 0.0741, 890* |
| ridge | F10 | +0.0013 | -0.0001 | +0.00137 | 0.00265 | 0.0914 | 0 and 0 | 0.0721, 884* | 0.0749, 892* | 0.0757, 891* | 0.0779, 915* | 0.0738, 912* and 914 | 0.0743, 883* | 0.0722, 886* |
| ridge | F20 | +0.0007 | -0.0008 | +0.00148 | 0.00226 | 0.0867 | 0 and 0 | 0.0732, 897* | 0.0748, 908* | 0.0754, 911* | 0.0767, 924* | 0.0725, 920* and 923 | 0.0739, 899* | 0.0715, 894* |
| ridge | P5 | -0.0027 | -0.0043 | +0.00158 | 0.00242 | 0.1144 | 0 and 0 | 0.0979, 909* | 0.0958, 895* | 0.0963, 898* | 0.0953, 929* | 0.0903, 924* and 925 | 0.0926, 869* | 0.0938, 891* |
| ridge | P10 | -0.0028 | -0.0039 | +0.00113 | 0.00232 | 0.1141 | 0 and 0 | 0.0989, 914* | 0.0964, 892* | 0.0969, 895* | 0.0957, 929* | 0.0907, 925* and 930 | 0.0933, 875* | 0.0936, 886* |
| ridge | P20 | -0.0027 | -0.0040 | +0.00132 | 0.00228 | 0.1140 | 0 and 0 | 0.1000, 920* | 0.0971, 895* | 0.0975, 899* | 0.0958, 926* | 0.0909, 930* and 932 | 0.0937, 873* | 0.0930, 885* |
| ridge | R5 | +0.0005 | +0.0005 | -0.00003 | 0.00174 | 0.0866 | 0 and 0 | 0.0690, 882* | 0.0684, 875* | 0.0687, 871* | 0.0681, 897* | 0.0652, 889* and 892 | 0.0676, 865* | 0.0668, 872* |
| ridge | R10 | -0.0006 | +0.0013 | -0.00187 | 0.00175 | 0.0855 | 0 and 0 | 0.0692, 895* | 0.0687, 885* | 0.0689, 879* | 0.0683, 904* | 0.0655, 906* and 908 | 0.0678, 878* | 0.0670, 884* |
| ridge | R20 | -0.0006 | +0.0017 | -0.00231 | 0.00165 | 0.0847 | 0 and 0 | 0.0698, 902* | 0.0690, 889* | 0.0693, 891* | 0.0683, 914* | 0.0654, 908* and 908 | 0.0680, 883* | 0.0667, 881* |
| ridge | T5 | +0.0002 | +0.0006 | -0.00044 | 0.00158 | 0.0847 | 0 and 0 | 0.0694, 890* | 0.0686, 884* | 0.0689, 881* | 0.0683, 909* | 0.0654, 904* and 908 | 0.0677, 873* | 0.0670, 875* |
| ridge | T10 | -0.0001 | +0.0011 | -0.00125 | 0.00140 | 0.0827 | 0 and 0 | 0.0701, 898* | 0.0692, 892* | 0.0694, 888* | 0.0688, 910* | 0.0659, 909* and 912 | 0.0683, 886* | 0.0675, 886* |
| ridge | T20 | -0.0003 | +0.0010 | -0.00133 | 0.00131 | 0.0822 | 0 and 0 | 0.0709, 902* | 0.0696, 897* | 0.0698, 897* | 0.0689, 909* | 0.0660, 913* and 917 | 0.0687, 888* | 0.0676, 895* |
| ridge | Tb10 | +0.0000 | +0.0011 | -0.00106 | 0.00148 | 0.0833 | 0 and 0 | 0.0692, 891* | 0.0685, 889* | 0.0688, 886* | 0.0684, 910* | 0.0654, 905* and 910 | 0.0678, 886* | 0.0668, 882* |
| ridge | Tb20 | +0.0001 | +0.0012 | -0.00114 | 0.00140 | 0.0826 | 0 and 0 | 0.0694, 893* | 0.0687, 896* | 0.0690, 895* | 0.0685, 909* | 0.0655, 911* and 915 | 0.0678, 886* | 0.0663, 878* |
| ridge | N10 | +0.0004 | +0.0013 | -0.00085 | 0.00172 | 0.0868 | 0 and 0 | 0.0688, 880* | 0.0683, 874* | 0.0686, 873* | 0.0682, 901* | 0.0653, 893* and 898 | 0.0674, 860* | 0.0665, 867* |
| ridge | N20 | +0.0001 | +0.0012 | -0.00117 | 0.00146 | 0.0834 | 0 and 0 | 0.0692, 890* | 0.0685, 889* | 0.0688, 888* | 0.0684, 909* | 0.0654, 902* and 906 | 0.0677, 879* | 0.0661, 876* |
| ridge | IS | +0.0001 | +0.0008 | -0.00072 | 0.00125 | 0.0813 | 0 and 0 | 0.0742, 923* | 0.0710, 907* | 0.0709, 908* | 0.0694, 914* | 0.0667, 919* and 923 | 0.0698, 903* | 0.0698, 903* |
| tknn5 | F5 | -0.0040 | +0.0023 | -0.00631 | 0.00531 | 0.1395 | 0 and 0 | 0.0697, 685* | 0.0808, 758* | 0.0826, 766* | 0.0919, 843* | 0.0880, 839* and 843 | 0.0821, 759* | 0.0775, 741* |
| tknn5 | F10 | -0.0028 | +0.0040 | -0.00686 | 0.00435 | 0.1274 | 0 and 0 | 0.0693, 714* | 0.0816, 792* | 0.0837, 802* | 0.0942, 874* | 0.0895, 869* and 870 | 0.0831, 795* | 0.0750, 752* |
| tknn5 | F20 | -0.0040 | +0.0040 | -0.00799 | 0.00400 | 0.1199 | 0 and 0 | 0.0745, 792* | 0.0851, 838* | 0.0869, 840* | 0.0968, 904* | 0.0907, 895* and 897 | 0.0859, 837* | 0.0778, 805* |
| tknn5 | P5 | -0.0076 | +0.0038 | -0.01144 | 0.00597 | 0.1726 | 0 and 0 | 0.0940, 724* | 0.1029, 756* | 0.1055, 757* | 0.1151, 851* | 0.1077, 833* and 837 | 0.1037, 752* | 0.0978, 738* |
| tknn5 | P10 | -0.0059 | -0.0001 | -0.00577 | 0.00541 | 0.1588 | 0 and 0 | 0.0989, 774* | 0.1070, 802* | 0.1096, 814* | 0.1208, 898* | 0.1114, 888* and 897 | 0.1070, 791* | 0.1007, 773* |
| tknn5 | P20 | -0.0088 | +0.0007 | -0.00945 | 0.00470 | 0.1505 | 0 and 0 | 0.1075, 836* | 0.1127, 858* | 0.1149, 858* | 0.1217, 914* | 0.1130, 907* and 911 | 0.1110, 845* | 0.1052, 835* |
| tknn5 | R5 | +0.0020 | -0.0032 | +0.00524 | 0.00492 | 0.1326 | 0 and 0 | 0.0638, 673* | 0.0739, 743* | 0.0753, 744* | 0.0855, 828* | 0.0825, 828* and 832 | 0.0757, 744* | 0.0709, 714* |
| tknn5 | R10 | -0.0022 | +0.0005 | -0.00270 | 0.00423 | 0.1245 | 0 and 0 | 0.0658, 722* | 0.0765, 772* | 0.0779, 780* | 0.0892, 861* | 0.0854, 856* and 860 | 0.0784, 775* | 0.0707, 747* |
| tknn5 | R20 | -0.0030 | -0.0023 | -0.00063 | 0.00377 | 0.1136 | 0 and 0 | 0.0696, 775* | 0.0794, 826* | 0.0808, 824* | 0.0914, 888* | 0.0862, 890* and 891 | 0.0808, 829* | 0.0726, 790* |
| tknn5 | T5 | +0.0006 | -0.0039 | +0.00447 | 0.00455 | 0.1244 | 0 and 0 | 0.0647, 688* | 0.0754, 766* | 0.0768, 769* | 0.0882, 854* | 0.0846, 853* and 856 | 0.0776, 771* | 0.0722, 746* |
| tknn5 | T10 | -0.0047 | +0.0017 | -0.00638 | 0.00404 | 0.1239 | 0 and 0 | 0.0701, 738* | 0.0815, 803* | 0.0830, 813* | 0.0969, 878* | 0.0913, 874* and 876 | 0.0840, 816* | 0.0746, 777* |
| tknn5 | T20 | -0.0052 | -0.0017 | -0.00353 | 0.00404 | 0.1337 | 0 and 0 | 0.0795, 753* | 0.0918, 816* | 0.0930, 814* | 0.1111, 910* | 0.1031, 903* and 904 | 0.0954, 824* | 0.0808, 763* |
| tknn5 | Tb10 | -0.0001 | -0.0048 | +0.00474 | 0.00400 | 0.1155 | 0 and 0 | 0.0628, 709* | 0.0718, 769* | 0.0732, 773* | 0.0800, 826* | 0.0782, 826* and 830 | 0.0725, 768* | 0.0670, 735* |
| tknn5 | Tb20 | -0.0030 | +0.0014 | -0.00442 | 0.00321 | 0.1058 | 0 and 0 | 0.0643, 786* | 0.0715, 815* | 0.0729, 822* | 0.0787, 867* | 0.0759, 870* and 874 | 0.0715, 810* | 0.0668, 787* |
| tknn5 | N10 | +0.0018 | -0.0007 | +0.00254 | 0.00404 | 0.1241 | 0 and 0 | 0.0609, 687* | 0.0698, 741* | 0.0711, 750* | 0.0759, 799* | 0.0726, 797* and 801 | 0.0707, 746* | 0.0652, 716* |
| tknn5 | N20 | -0.0004 | +0.0002 | -0.00058 | 0.00357 | 0.1154 | 0 and 0 | 0.0629, 719* | 0.0693, 745* | 0.0705, 752* | 0.0722, 808* | 0.0731, 824* and 826 | 0.0691, 745* | 0.0649, 723* |
| tknn5 | IS | -0.0019 | -0.0007 | -0.00116 | 0.00542 | 0.1738 | 0 and 0 | 0.1468, 902* | 0.1542, 905* | 0.1542, 900* | 0.1594, 932* | 0.1508, 931* and 933 | 0.1530, 900* | 0.1530, 900* |
| tknn20 | F5 | +0.0005 | -0.0032 | +0.00368 | 0.00336 | 0.1079 | 0 and 0 | 0.0715, 827* | 0.0750, 846* | 0.0758, 848* | 0.0786, 887* | 0.0750, 894* and 896 | 0.0746, 838* | 0.0727, 833* |
| tknn20 | F10 | +0.0017 | +0.0000 | +0.00167 | 0.00307 | 0.0991 | 0 and 0 | 0.0700, 846* | 0.0745, 862* | 0.0755, 867* | 0.0788, 892* | 0.0748, 891* and 897 | 0.0743, 860* | 0.0712, 846* |
| tknn20 | F20 | +0.0004 | -0.0005 | +0.00096 | 0.00268 | 0.0931 | 0 and 0 | 0.0719, 872* | 0.0750, 881* | 0.0759, 881* | 0.0773, 906* | 0.0735, 911* and 915 | 0.0744, 873* | 0.0711, 866* |
| tknn20 | P5 | -0.0034 | -0.0036 | +0.00015 | 0.00360 | 0.1274 | 0 and 0 | 0.0939, 847* | 0.0944, 828* | 0.0952, 831* | 0.0970, 882* | 0.0914, 881* and 885 | 0.0922, 813* | 0.0918, 836* |
| tknn20 | P10 | -0.0046 | -0.0024 | -0.00225 | 0.00342 | 0.1250 | 0 and 0 | 0.0965, 874* | 0.0965, 876* | 0.0973, 872* | 0.0980, 904* | 0.0924, 907* and 917 | 0.0940, 859* | 0.0931, 864* |
| tknn20 | P20 | -0.0036 | -0.0014 | -0.00220 | 0.00336 | 0.1247 | 0 and 0 | 0.0997, 890* | 0.0984, 882* | 0.0991, 881* | 0.0978, 914* | 0.0929, 918* and 922 | 0.0952, 864* | 0.0939, 871* |
| tknn20 | R5 | +0.0013 | -0.0007 | +0.00192 | 0.00289 | 0.1015 | 0 and 0 | 0.0655, 791* | 0.0674, 793* | 0.0679, 796* | 0.0689, 834* | 0.0667, 838* and 843 | 0.0668, 785* | 0.0658, 782* |
| tknn20 | R10 | +0.0003 | +0.0004 | -0.00011 | 0.00268 | 0.0973 | 0 and 0 | 0.0660, 818* | 0.0677, 828* | 0.0682, 828* | 0.0695, 857* | 0.0671, 858* and 860 | 0.0675, 824* | 0.0653, 815* |
| tknn20 | R20 | -0.0006 | +0.0008 | -0.00136 | 0.00252 | 0.0929 | 0 and 0 | 0.0676, 865* | 0.0689, 864* | 0.0694, 861* | 0.0694, 884* | 0.0671, 883* and 888 | 0.0685, 856* | 0.0662, 847* |
| tknn20 | T5 | +0.0005 | -0.0018 | +0.00229 | 0.00279 | 0.1015 | 0 and 0 | 0.0664, 799* | 0.0682, 800* | 0.0687, 802* | 0.0694, 839* | 0.0678, 840* and 843 | 0.0678, 796* | 0.0665, 784* |
| tknn20 | T10 | +0.0003 | -0.0009 | +0.00114 | 0.00277 | 0.1012 | 0 and 0 | 0.0689, 816* | 0.0700, 814* | 0.0705, 817* | 0.0729, 852* | 0.0714, 863* and 865 | 0.0697, 810* | 0.0678, 809* |
| tknn20 | T20 | -0.0028 | -0.0005 | -0.00236 | 0.00260 | 0.1009 | 0 and 0 | 0.0730, 852* | 0.0734, 841* | 0.0737, 839* | 0.0778, 886* | 0.0750, 880* and 887 | 0.0727, 836* | 0.0709, 832* |
| tknn20 | Tb10 | +0.0006 | +0.0004 | +0.00018 | 0.00258 | 0.0966 | 0 and 0 | 0.0656, 817* | 0.0673, 830* | 0.0677, 827* | 0.0675, 848* | 0.0660, 859* and 864 | 0.0669, 819* | 0.0648, 810* |
| tknn20 | Tb20 | +0.0008 | -0.0002 | +0.00096 | 0.00254 | 0.0972 | 0 and 0 | 0.0667, 824* | 0.0682, 834* | 0.0687, 837* | 0.0682, 860* | 0.0675, 877* and 882 | 0.0678, 829* | 0.0651, 819* |
| tknn20 | N10 | +0.0032 | +0.0020 | +0.00126 | 0.00284 | 0.1051 | 0 and 0 | 0.0647, 782* | 0.0665, 789* | 0.0670, 786* | 0.0684, 829* | 0.0640, 821* and 826 | 0.0661, 786* | 0.0641, 774* |
| tknn20 | N20 | +0.0002 | +0.0013 | -0.00108 | 0.00269 | 0.0999 | 0 and 0 | 0.0659, 814* | 0.0675, 813* | 0.0679, 812* | 0.0660, 825* | 0.0656, 838* and 840 | 0.0669, 809* | 0.0642, 793* |
| tknn20 | IS | -0.0024 | -0.0012 | -0.00121 | 0.00286 | 0.1024 | 0 and 0 | 0.0921, 923* | 0.0852, 903* | 0.0846, 895* | 0.0885, 927* | 0.0847, 936 and 938 | 0.0844, 890* | 0.0844, 890* |

### Study A, D4, 500 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | -0.0001 | -0.0005 | +0.00045 | 0.00112 | 0.0502 | 0 and 0 | 0.0478, 932* | 0.0476, 932* | 0.0476, 930* | 0.0477, 948 | 0.0463, 943 and 943 | 0.0473, 933* | 0.0472, 929* |
| ridge | F10 | +0.0004 | +0.0002 | +0.00020 | 0.00114 | 0.0495 | 0 and 0 | 0.0457, 929* | 0.0458, 935* | 0.0459, 935* | 0.0461, 938 | 0.0448, 939 and 941 | 0.0457, 925* | 0.0449, 930* |
| ridge | F20 | +0.0005 | +0.0001 | +0.00035 | 0.00106 | 0.0480 | 0 and 0 | 0.0453, 936 | 0.0454, 940 | 0.0455, 940 | 0.0457, 944 | 0.0444, 942 and 945 | 0.0452, 939 | 0.0443, 936 |
| ridge | P5 | +0.0017 | +0.0004 | +0.00127 | 0.00098 | 0.0633 | 0 and 0 | 0.0624, 945 | 0.0605, 938 | 0.0605, 936 | 0.0601, 947 | 0.0581, 945 and 950 | 0.0600, 931* | 0.0598, 934* |
| ridge | P10 | +0.0017 | +0.0004 | +0.00127 | 0.00094 | 0.0632 | 0 and 0 | 0.0625, 942 | 0.0605, 940 | 0.0606, 934* | 0.0602, 945 | 0.0581, 946 and 950 | 0.0600, 932* | 0.0600, 936 |
| ridge | P20 | +0.0018 | +0.0006 | +0.00119 | 0.00092 | 0.0629 | 0 and 0 | 0.0627, 948 | 0.0607, 944 | 0.0607, 941 | 0.0602, 948 | 0.0581, 942 and 944 | 0.0601, 934* | 0.0595, 935* |
| ridge | R5 | +0.0007 | +0.0000 | +0.00072 | 0.00073 | 0.0470 | 0 and 0 | 0.0440, 943 | 0.0433, 939 | 0.0433, 938 | 0.0430, 939 | 0.0417, 941 and 941 | 0.0431, 937 | 0.0428, 931* |
| ridge | R10 | +0.0009 | -0.0001 | +0.00106 | 0.00072 | 0.0466 | 0 and 0 | 0.0440, 945 | 0.0433, 935* | 0.0433, 937 | 0.0430, 943 | 0.0418, 943 and 943 | 0.0431, 934* | 0.0427, 933* |
| ridge | R20 | +0.0010 | -0.0002 | +0.00115 | 0.00068 | 0.0463 | 0 and 0 | 0.0441, 948 | 0.0434, 940 | 0.0434, 940 | 0.0430, 943 | 0.0418, 942 and 942 | 0.0431, 939 | 0.0428, 939 |
| ridge | T5 | +0.0005 | +0.0005 | +0.00001 | 0.00067 | 0.0468 | 0 and 0 | 0.0441, 941 | 0.0433, 941 | 0.0433, 940 | 0.0430, 943 | 0.0418, 944 and 945 | 0.0431, 940 | 0.0428, 936 |
| ridge | T10 | +0.0005 | +0.0006 | -0.00011 | 0.00060 | 0.0461 | 0 and 0 | 0.0443, 948 | 0.0434, 945 | 0.0434, 945 | 0.0430, 946 | 0.0418, 950 and 951 | 0.0431, 940 | 0.0429, 937 |
| ridge | T20 | +0.0006 | +0.0006 | +0.00007 | 0.00057 | 0.0459 | 0 and 0 | 0.0444, 949 | 0.0435, 944 | 0.0435, 943 | 0.0430, 947 | 0.0418, 949 and 951 | 0.0432, 943 | 0.0430, 945 |
| ridge | Tb10 | +0.0006 | +0.0007 | -0.00007 | 0.00061 | 0.0461 | 0 and 0 | 0.0441, 947 | 0.0433, 943 | 0.0433, 944 | 0.0430, 943 | 0.0418, 945 and 949 | 0.0431, 942 | 0.0428, 943 |
| ridge | Tb20 | +0.0006 | +0.0007 | -0.00013 | 0.00058 | 0.0459 | 0 and 0 | 0.0442, 948 | 0.0434, 943 | 0.0434, 944 | 0.0430, 948 | 0.0418, 945 and 948 | 0.0431, 943 | 0.0428, 941 |
| ridge | N10 | +0.0006 | +0.0005 | +0.00013 | 0.00073 | 0.0475 | 0 and 0 | 0.0440, 943 | 0.0433, 931* | 0.0433, 931* | 0.0430, 937 | 0.0417, 934* and 937 | 0.0430, 933* | 0.0427, 926* |
| ridge | N20 | +0.0006 | +0.0007 | -0.00004 | 0.00062 | 0.0464 | 0 and 0 | 0.0441, 948 | 0.0433, 939 | 0.0433, 940 | 0.0430, 944 | 0.0417, 942 and 944 | 0.0431, 934* | 0.0427, 939 |
| ridge | IS | +0.0007 | +0.0007 | -0.00002 | 0.00055 | 0.0457 | 0 and 0 | 0.0455, 955 | 0.0440, 946 | 0.0439, 944 | 0.0432, 947 | 0.0420, 951 and 951 | 0.0436, 947 | 0.0436, 947 |
| tknn5 | F5 | -0.0025 | +0.0052 | -0.00774 | 0.00440 | 0.1054 | 0 and 0 | 0.0426, 597* | 0.0520, 677* | 0.0527, 682* | 0.0599, 763* | 0.0604, 777* and 781 | 0.0540, 690* | 0.0497, 653* |
| tknn5 | F10 | -0.0021 | -0.0010 | -0.00108 | 0.00351 | 0.0872 | 0 and 0 | 0.0413, 654* | 0.0513, 736* | 0.0520, 747* | 0.0603, 835* | 0.0610, 849* and 853 | 0.0539, 764* | 0.0478, 719* |
| tknn5 | F20 | -0.0008 | +0.0030 | -0.00380 | 0.00284 | 0.0772 | 0 and 0 | 0.0419, 706* | 0.0523, 812* | 0.0531, 817* | 0.0623, 889* | 0.0612, 890* and 894 | 0.0548, 826* | 0.0462, 763* |
| tknn5 | P5 | +0.0009 | -0.0023 | +0.00316 | 0.00513 | 0.1272 | 0 and 0 | 0.0557, 627* | 0.0656, 709* | 0.0666, 711* | 0.0753, 786* | 0.0739, 795* and 799 | 0.0669, 712* | 0.0626, 685* |
| tknn5 | P10 | +0.0030 | -0.0004 | +0.00348 | 0.00419 | 0.1093 | 0 and 0 | 0.0575, 705* | 0.0679, 769* | 0.0689, 767* | 0.0788, 861* | 0.0765, 858* and 860 | 0.0690, 778* | 0.0620, 740* |
| tknn5 | P20 | -0.0008 | -0.0005 | -0.00029 | 0.00342 | 0.1010 | 0 and 0 | 0.0608, 772* | 0.0715, 842* | 0.0726, 850* | 0.0830, 918* | 0.0788, 915* and 918 | 0.0723, 844* | 0.0640, 788* |
| tknn5 | R5 | -0.0012 | -0.0017 | +0.00057 | 0.00448 | 0.1064 | 0 and 0 | 0.0390, 540* | 0.0482, 644* | 0.0488, 646* | 0.0565, 745* | 0.0579, 766* and 766 | 0.0508, 664* | 0.0472, 633* |
| tknn5 | R10 | +0.0004 | -0.0011 | +0.00150 | 0.00354 | 0.0931 | 0 and 0 | 0.0389, 607* | 0.0490, 708* | 0.0496, 711* | 0.0586, 801* | 0.0600, 829* and 832 | 0.0521, 732* | 0.0456, 678* |
| tknn5 | R20 | +0.0027 | +0.0004 | +0.00228 | 0.00292 | 0.0755 | 0 and 0 | 0.0403, 714* | 0.0506, 801* | 0.0512, 809* | 0.0609, 889* | 0.0603, 895* and 898 | 0.0535, 828* | 0.0446, 756* |
| tknn5 | T5 | -0.0024 | +0.0005 | -0.00292 | 0.00400 | 0.0968 | 0 and 0 | 0.0391, 613* | 0.0489, 709* | 0.0495, 713* | 0.0580, 794* | 0.0592, 812* and 814 | 0.0518, 727* | 0.0477, 694* |
| tknn5 | T10 | -0.0018 | -0.0011 | -0.00072 | 0.00292 | 0.0790 | 0 and 0 | 0.0400, 702* | 0.0508, 791* | 0.0515, 796* | 0.0614, 881* | 0.0608, 890* and 896 | 0.0541, 816* | 0.0468, 762* |
| tknn5 | T20 | +0.0014 | +0.0010 | +0.00038 | 0.00260 | 0.0739 | 0 and 0 | 0.0430, 743* | 0.0539, 840* | 0.0545, 847* | 0.0640, 915* | 0.0618, 919* and 922 | 0.0569, 866* | 0.0471, 785* |
| tknn5 | Tb10 | -0.0006 | +0.0025 | -0.00304 | 0.00309 | 0.0819 | 0 and 0 | 0.0385, 654* | 0.0483, 765* | 0.0489, 767* | 0.0570, 855* | 0.0581, 866* and 871 | 0.0507, 777* | 0.0451, 734* |
| tknn5 | Tb20 | -0.0005 | +0.0033 | -0.00387 | 0.00255 | 0.0730 | 0 and 0 | 0.0390, 700* | 0.0478, 797* | 0.0485, 798* | 0.0549, 865* | 0.0558, 879* and 881 | 0.0492, 801* | 0.0431, 746* |
| tknn5 | N10 | -0.0028 | +0.0007 | -0.00350 | 0.00329 | 0.0853 | 0 and 0 | 0.0377, 636* | 0.0470, 735* | 0.0476, 739* | 0.0555, 822* | 0.0552, 831* and 832 | 0.0493, 748* | 0.0440, 706* |
| tknn5 | N20 | +0.0010 | -0.0013 | +0.00230 | 0.00259 | 0.0743 | 0 and 0 | 0.0380, 700* | 0.0466, 778* | 0.0472, 789* | 0.0506, 835* | 0.0503, 842* and 846 | 0.0479, 792* | 0.0419, 737* |
| tknn5 | IS | -0.0010 | +0.0019 | -0.00285 | 0.00346 | 0.1124 | 0 and 0 | 0.0945, 906* | 0.1026, 936 | 0.1027, 937 | 0.1052, 940 | 0.1015, 940 and 941 | 0.1017, 931* | 0.1017, 931* |
| tknn20 | F5 | -0.0019 | +0.0007 | -0.00259 | 0.00230 | 0.0679 | 0 and 0 | 0.0439, 795* | 0.0463, 824* | 0.0465, 821* | 0.0483, 853* | 0.0475, 861* and 862 | 0.0464, 821* | 0.0453, 813* |
| tknn20 | F10 | -0.0015 | -0.0004 | -0.00111 | 0.00195 | 0.0623 | 0 and 0 | 0.0426, 817* | 0.0451, 838* | 0.0453, 845* | 0.0474, 875* | 0.0468, 882* and 886 | 0.0452, 836* | 0.0436, 823* |
| tknn20 | F20 | +0.0004 | +0.0003 | +0.00013 | 0.00178 | 0.0581 | 0 and 0 | 0.0426, 859* | 0.0452, 872* | 0.0455, 869* | 0.0477, 891* | 0.0474, 903* and 905 | 0.0453, 872* | 0.0430, 858* |
| tknn20 | P5 | +0.0021 | +0.0019 | +0.00023 | 0.00257 | 0.0802 | 0 and 0 | 0.0575, 835* | 0.0590, 856* | 0.0593, 859* | 0.0614, 885* | 0.0596, 883* and 886 | 0.0587, 853* | 0.0576, 845* |
| tknn20 | P10 | +0.0024 | +0.0001 | +0.00235 | 0.00233 | 0.0768 | 0 and 0 | 0.0583, 855* | 0.0594, 872* | 0.0597, 875* | 0.0614, 905* | 0.0598, 899* and 901 | 0.0590, 866* | 0.0576, 848* |
| tknn20 | P20 | +0.0023 | +0.0003 | +0.00197 | 0.00210 | 0.0696 | 0 and 0 | 0.0598, 900* | 0.0605, 905* | 0.0608, 909* | 0.0617, 921* | 0.0598, 921* and 923 | 0.0601, 899* | 0.0582, 890* |
| tknn20 | R5 | -0.0006 | +0.0005 | -0.00110 | 0.00210 | 0.0634 | 0 and 0 | 0.0403, 796* | 0.0426, 818* | 0.0428, 816* | 0.0450, 853* | 0.0448, 864* and 865 | 0.0426, 808* | 0.0418, 806* |
| tknn20 | R10 | +0.0004 | +0.0006 | -0.00024 | 0.00191 | 0.0616 | 0 and 0 | 0.0403, 806* | 0.0427, 826* | 0.0429, 826* | 0.0454, 859* | 0.0452, 877* and 880 | 0.0428, 826* | 0.0414, 814* |
| tknn20 | R20 | +0.0005 | -0.0001 | +0.00057 | 0.00175 | 0.0576 | 0 and 0 | 0.0409, 844* | 0.0431, 865* | 0.0433, 867* | 0.0453, 894* | 0.0452, 901* and 902 | 0.0432, 865* | 0.0413, 848* |
| tknn20 | T5 | -0.0016 | -0.0002 | -0.00137 | 0.00202 | 0.0626 | 0 and 0 | 0.0405, 796* | 0.0427, 812* | 0.0429, 815* | 0.0452, 851* | 0.0454, 863* and 864 | 0.0428, 813* | 0.0419, 802* |
| tknn20 | T10 | -0.0006 | +0.0003 | -0.00082 | 0.00190 | 0.0632 | 0 and 0 | 0.0412, 803* | 0.0434, 821* | 0.0435, 824* | 0.0457, 857* | 0.0467, 884* and 884 | 0.0435, 821* | 0.0420, 810* |
| tknn20 | T20 | +0.0009 | +0.0009 | -0.00003 | 0.00177 | 0.0615 | 0 and 0 | 0.0428, 829* | 0.0444, 841* | 0.0445, 842* | 0.0482, 885* | 0.0491, 908* and 909 | 0.0445, 840* | 0.0427, 821* |
| tknn20 | Tb10 | -0.0008 | -0.0003 | -0.00054 | 0.00183 | 0.0609 | 0 and 0 | 0.0404, 805* | 0.0425, 832* | 0.0427, 831* | 0.0436, 854* | 0.0439, 858* and 861 | 0.0426, 835* | 0.0413, 818* |
| tknn20 | Tb20 | +0.0003 | +0.0013 | -0.00097 | 0.00160 | 0.0570 | 0 and 0 | 0.0409, 846* | 0.0427, 863* | 0.0429, 864* | 0.0430, 865* | 0.0441, 889* and 893 | 0.0427, 867* | 0.0410, 845* |
| tknn20 | N10 | -0.0016 | +0.0009 | -0.00250 | 0.00186 | 0.0627 | 0 and 0 | 0.0400, 783* | 0.0420, 812* | 0.0421, 815* | 0.0437, 845* | 0.0427, 842* and 844 | 0.0420, 808* | 0.0407, 798* |
| tknn20 | N20 | +0.0014 | -0.0003 | +0.00170 | 0.00174 | 0.0607 | 0 and 0 | 0.0404, 818* | 0.0421, 826* | 0.0423, 825* | 0.0432, 848* | 0.0415, 845* and 848 | 0.0420, 825* | 0.0406, 810* |
| tknn20 | IS | +0.0009 | +0.0014 | -0.00056 | 0.00179 | 0.0617 | 0 and 0 | 0.0586, 942 | 0.0551, 922* | 0.0549, 921* | 0.0578, 940 | 0.0560, 945 and 947 | 0.0552, 926* | 0.0552, 926* |

### Study A, D4, 1000 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | -0.0010 | -0.0015 | +0.00055 | 0.00055 | 0.0365 | 0 and 0 | 0.0345, 934* | 0.0345, 945 | 0.0345, 946 | 0.0346, 943 | 0.0337, 947 and 948 | 0.0344, 941 | 0.0342, 941 |
| ridge | F10 | -0.0013 | -0.0015 | +0.00027 | 0.00055 | 0.0347 | 0 and 0 | 0.0331, 938 | 0.0332, 934* | 0.0332, 935* | 0.0334, 942 | 0.0325, 946 and 947 | 0.0331, 933* | 0.0328, 930* |
| ridge | F20 | -0.0015 | -0.0015 | +0.00000 | 0.00055 | 0.0339 | 0 and 0 | 0.0324, 929* | 0.0326, 934* | 0.0326, 934* | 0.0327, 944 | 0.0319, 947 and 948 | 0.0325, 935* | 0.0318, 928* |
| ridge | P5 | -0.0011 | -0.0012 | +0.00017 | 0.00048 | 0.0459 | 0 and 0 | 0.0450, 945 | 0.0444, 940 | 0.0445, 938 | 0.0441, 948 | 0.0429, 950 and 950 | 0.0441, 937 | 0.0437, 936 |
| ridge | P10 | -0.0010 | -0.0012 | +0.00021 | 0.00047 | 0.0459 | 0 and 0 | 0.0451, 943 | 0.0445, 938 | 0.0445, 937 | 0.0442, 951 | 0.0429, 949 and 950 | 0.0442, 938 | 0.0436, 941 |
| ridge | P20 | -0.0010 | -0.0012 | +0.00028 | 0.00046 | 0.0459 | 0 and 0 | 0.0451, 942 | 0.0445, 939 | 0.0446, 939 | 0.0442, 950 | 0.0429, 950 and 954 | 0.0442, 940 | 0.0438, 941 |
| ridge | R5 | -0.0018 | -0.0016 | -0.00013 | 0.00035 | 0.0328 | 0 and 0 | 0.0317, 940 | 0.0315, 938 | 0.0315, 938 | 0.0314, 939 | 0.0306, 945 and 945 | 0.0314, 938 | 0.0313, 938 |
| ridge | R10 | -0.0016 | -0.0017 | +0.00010 | 0.00035 | 0.0326 | 0 and 0 | 0.0317, 944 | 0.0315, 940 | 0.0315, 941 | 0.0313, 940 | 0.0306, 943 and 944 | 0.0314, 935* | 0.0311, 937 |
| ridge | R20 | -0.0016 | -0.0017 | +0.00010 | 0.00034 | 0.0325 | 0 and 0 | 0.0317, 944 | 0.0315, 941 | 0.0315, 942 | 0.0314, 937 | 0.0306, 938 and 939 | 0.0314, 939 | 0.0309, 937 |
| ridge | T5 | -0.0016 | -0.0017 | +0.00007 | 0.00031 | 0.0326 | 0 and 0 | 0.0317, 940 | 0.0315, 939 | 0.0315, 939 | 0.0313, 941 | 0.0306, 941 and 943 | 0.0314, 937 | 0.0313, 938 |
| ridge | T10 | -0.0016 | -0.0018 | +0.00018 | 0.00029 | 0.0325 | 0 and 0 | 0.0318, 941 | 0.0315, 938 | 0.0315, 938 | 0.0314, 938 | 0.0306, 944 and 944 | 0.0314, 938 | 0.0311, 936 |
| ridge | T20 | -0.0016 | -0.0017 | +0.00012 | 0.00028 | 0.0325 | 0 and 0 | 0.0318, 938 | 0.0315, 942 | 0.0316, 944 | 0.0314, 940 | 0.0306, 943 and 943 | 0.0314, 940 | 0.0310, 939 |
| ridge | Tb10 | -0.0016 | -0.0018 | +0.00015 | 0.00029 | 0.0325 | 0 and 0 | 0.0317, 941 | 0.0315, 938 | 0.0315, 938 | 0.0314, 938 | 0.0306, 942 and 944 | 0.0314, 939 | 0.0311, 937 |
| ridge | Tb20 | -0.0016 | -0.0017 | +0.00011 | 0.00028 | 0.0325 | 0 and 0 | 0.0318, 939 | 0.0315, 941 | 0.0315, 940 | 0.0314, 940 | 0.0306, 943 and 943 | 0.0314, 937 | 0.0309, 936 |
| ridge | N10 | -0.0017 | -0.0017 | +0.00001 | 0.00034 | 0.0327 | 0 and 0 | 0.0317, 942 | 0.0315, 939 | 0.0315, 937 | 0.0314, 940 | 0.0306, 937 and 937 | 0.0314, 936 | 0.0311, 938 |
| ridge | N20 | -0.0016 | -0.0017 | +0.00006 | 0.00030 | 0.0325 | 0 and 0 | 0.0317, 939 | 0.0315, 937 | 0.0315, 937 | 0.0314, 942 | 0.0306, 941 and 942 | 0.0314, 937 | 0.0309, 935* |
| ridge | IS | -0.0017 | -0.0017 | +0.00004 | 0.00026 | 0.0324 | 0 and 0 | 0.0322, 948 | 0.0317, 943 | 0.0317, 945 | 0.0314, 942 | 0.0307, 949 and 949 | 0.0316, 946 | 0.0316, 946 |
| tknn5 | F5 | +0.0007 | +0.0007 | +0.00005 | 0.00421 | 0.0998 | 0 and 0 | 0.0304, 463* | 0.0389, 563* | 0.0393, 565* | 0.0455, 648* | 0.0479, 682* and 685 | 0.0415, 594* | 0.0377, 552* |
| tknn5 | F10 | -0.0021 | +0.0000 | -0.00216 | 0.00341 | 0.0812 | 0 and 0 | 0.0288, 547* | 0.0382, 659* | 0.0386, 661* | 0.0461, 749* | 0.0488, 788* and 791 | 0.0416, 690* | 0.0350, 620* |
| tknn5 | F20 | -0.0022 | -0.0020 | -0.00018 | 0.00248 | 0.0638 | 0 and 0 | 0.0286, 631* | 0.0383, 758* | 0.0387, 761* | 0.0467, 845* | 0.0487, 865* and 867 | 0.0419, 792* | 0.0340, 700* |
| tknn5 | P5 | +0.0011 | +0.0022 | -0.00104 | 0.00459 | 0.1100 | 0 and 0 | 0.0391, 541* | 0.0481, 621* | 0.0487, 630* | 0.0561, 705* | 0.0574, 731* and 734 | 0.0505, 636* | 0.0471, 611* |
| tknn5 | P10 | -0.0000 | +0.0008 | -0.00084 | 0.00365 | 0.0909 | 0 and 0 | 0.0395, 610* | 0.0497, 714* | 0.0504, 721* | 0.0591, 802* | 0.0606, 829* and 830 | 0.0528, 736* | 0.0463, 681* |
| tknn5 | P20 | -0.0004 | -0.0013 | +0.00090 | 0.00297 | 0.0791 | 0 and 0 | 0.0406, 692* | 0.0512, 793* | 0.0519, 800* | 0.0615, 881* | 0.0612, 884* and 890 | 0.0542, 813* | 0.0452, 740* |
| tknn5 | R5 | +0.0005 | -0.0022 | +0.00271 | 0.00411 | 0.0967 | 0 and 0 | 0.0274, 453* | 0.0356, 537* | 0.0359, 541* | 0.0425, 628* | 0.0451, 669* and 671 | 0.0384, 563* | 0.0346, 526* |
| tknn5 | R10 | +0.0004 | +0.0007 | -0.00036 | 0.00339 | 0.0810 | 0 and 0 | 0.0273, 517* | 0.0360, 627* | 0.0363, 627* | 0.0438, 738* | 0.0466, 776* and 779 | 0.0393, 659* | 0.0340, 602* |
| tknn5 | R20 | -0.0019 | -0.0004 | -0.00151 | 0.00260 | 0.0656 | 0 and 0 | 0.0276, 594* | 0.0372, 729* | 0.0375, 735* | 0.0458, 834* | 0.0480, 865* and 865 | 0.0408, 769* | 0.0331, 666* |
| tknn5 | T5 | +0.0005 | -0.0021 | +0.00252 | 0.00371 | 0.0886 | 0 and 0 | 0.0273, 489* | 0.0358, 599* | 0.0361, 603* | 0.0431, 697* | 0.0458, 730* and 732 | 0.0389, 638* | 0.0348, 587* |
| tknn5 | T10 | -0.0011 | +0.0004 | -0.00149 | 0.00268 | 0.0685 | 0 and 0 | 0.0275, 593* | 0.0371, 727* | 0.0374, 729* | 0.0457, 825* | 0.0475, 855* and 856 | 0.0408, 754* | 0.0348, 687* |
| tknn5 | T20 | -0.0023 | -0.0008 | -0.00147 | 0.00207 | 0.0559 | 0 and 0 | 0.0286, 693* | 0.0387, 805* | 0.0391, 807* | 0.0474, 905* | 0.0469, 909* and 912 | 0.0424, 843* | 0.0341, 764* |
| tknn5 | Tb10 | -0.0037 | -0.0025 | -0.00123 | 0.00275 | 0.0691 | 0 and 0 | 0.0269, 567* | 0.0357, 693* | 0.0360, 695* | 0.0436, 792* | 0.0462, 828* and 830 | 0.0389, 736* | 0.0338, 670* |
| tknn5 | Tb20 | -0.0021 | -0.0007 | -0.00139 | 0.00214 | 0.0570 | 0 and 0 | 0.0270, 668* | 0.0359, 788* | 0.0362, 796* | 0.0434, 859* | 0.0446, 878* and 880 | 0.0387, 813* | 0.0322, 739* |
| tknn5 | N10 | -0.0003 | +0.0016 | -0.00187 | 0.00295 | 0.0725 | 0 and 0 | 0.0269, 529* | 0.0356, 662* | 0.0359, 668* | 0.0434, 777* | 0.0454, 812* and 813 | 0.0387, 709* | 0.0337, 639* |
| tknn5 | N20 | -0.0015 | -0.0005 | -0.00103 | 0.00217 | 0.0600 | 0 and 0 | 0.0268, 626* | 0.0357, 763* | 0.0360, 764* | 0.0434, 853* | 0.0424, 844* and 850 | 0.0384, 784* | 0.0320, 709* |
| tknn5 | IS | -0.0031 | -0.0005 | -0.00256 | 0.00243 | 0.0779 | 0 and 0 | 0.0683, 913* | 0.0747, 936 | 0.0748, 936 | 0.0760, 946 | 0.0739, 943 and 946 | 0.0743, 933* | 0.0743, 933* |
| tknn20 | F5 | +0.0001 | -0.0019 | +0.00198 | 0.00214 | 0.0552 | 0 and 0 | 0.0315, 733* | 0.0340, 768* | 0.0342, 767* | 0.0361, 810* | 0.0361, 827* and 829 | 0.0342, 768* | 0.0333, 761* |
| tknn20 | F10 | -0.0019 | -0.0018 | -0.00009 | 0.00169 | 0.0506 | 0 and 0 | 0.0301, 767* | 0.0329, 803* | 0.0330, 805* | 0.0352, 843* | 0.0355, 858* and 859 | 0.0332, 805* | 0.0315, 781* |
| tknn20 | F20 | -0.0022 | -0.0028 | +0.00061 | 0.00134 | 0.0446 | 0 and 0 | 0.0296, 799* | 0.0324, 847* | 0.0325, 848* | 0.0349, 872* | 0.0354, 893* and 895 | 0.0327, 844* | 0.0307, 816* |
| tknn20 | P5 | -0.0020 | -0.0009 | -0.00111 | 0.00236 | 0.0684 | 0 and 0 | 0.0407, 757* | 0.0432, 780* | 0.0434, 782* | 0.0457, 831* | 0.0454, 843* and 846 | 0.0433, 782* | 0.0424, 771* |
| tknn20 | P10 | +0.0002 | -0.0008 | +0.00094 | 0.00193 | 0.0610 | 0 and 0 | 0.0410, 800* | 0.0437, 827* | 0.0439, 831* | 0.0463, 874* | 0.0460, 877* and 880 | 0.0438, 836* | 0.0421, 816* |
| tknn20 | P20 | -0.0012 | -0.0020 | +0.00079 | 0.00165 | 0.0582 | 0 and 0 | 0.0415, 840* | 0.0440, 859* | 0.0442, 860* | 0.0463, 897* | 0.0462, 913* and 914 | 0.0441, 860* | 0.0419, 840* |
| tknn20 | R5 | -0.0008 | +0.0015 | -0.00227 | 0.00199 | 0.0538 | 0 and 0 | 0.0286, 723* | 0.0310, 761* | 0.0311, 764* | 0.0332, 800* | 0.0335, 820* and 820 | 0.0313, 766* | 0.0304, 754* |
| tknn20 | R10 | -0.0010 | -0.0006 | -0.00041 | 0.00168 | 0.0488 | 0 and 0 | 0.0286, 758* | 0.0312, 787* | 0.0313, 787* | 0.0337, 838* | 0.0342, 852* and 855 | 0.0315, 788* | 0.0302, 778* |
| tknn20 | R20 | -0.0005 | -0.0002 | -0.00035 | 0.00134 | 0.0432 | 0 and 0 | 0.0287, 809* | 0.0314, 843* | 0.0315, 843* | 0.0340, 883* | 0.0345, 892* and 892 | 0.0317, 846* | 0.0298, 820* |
| tknn20 | T5 | -0.0005 | +0.0003 | -0.00083 | 0.00184 | 0.0508 | 0 and 0 | 0.0286, 758* | 0.0310, 790* | 0.0311, 791* | 0.0334, 827* | 0.0339, 836* and 838 | 0.0313, 792* | 0.0304, 779* |
| tknn20 | T10 | -0.0016 | -0.0012 | -0.00045 | 0.00147 | 0.0454 | 0 and 0 | 0.0287, 785* | 0.0314, 826* | 0.0315, 825* | 0.0342, 855* | 0.0350, 882* and 883 | 0.0317, 825* | 0.0303, 812* |
| tknn20 | T20 | -0.0017 | -0.0013 | -0.00049 | 0.00129 | 0.0439 | 0 and 0 | 0.0293, 806* | 0.0319, 844* | 0.0320, 847* | 0.0353, 885* | 0.0365, 899* and 899 | 0.0323, 844* | 0.0303, 820* |
| tknn20 | Tb10 | -0.0016 | -0.0028 | +0.00128 | 0.00145 | 0.0467 | 0 and 0 | 0.0284, 760* | 0.0308, 801* | 0.0309, 803* | 0.0326, 842* | 0.0335, 864* and 865 | 0.0311, 805* | 0.0299, 784* |
| tknn20 | Tb20 | -0.0011 | -0.0009 | -0.00025 | 0.00126 | 0.0438 | 0 and 0 | 0.0285, 798* | 0.0308, 825* | 0.0309, 828* | 0.0315, 849* | 0.0332, 867* and 868 | 0.0309, 828* | 0.0293, 816* |
| tknn20 | N10 | -0.0018 | -0.0011 | -0.00071 | 0.00150 | 0.0450 | 0 and 0 | 0.0285, 804* | 0.0308, 830* | 0.0310, 832* | 0.0331, 863* | 0.0330, 873* and 874 | 0.0311, 832* | 0.0299, 820* |
| tknn20 | N20 | -0.0022 | -0.0016 | -0.00055 | 0.00136 | 0.0467 | 0 and 0 | 0.0286, 769* | 0.0310, 800* | 0.0311, 800* | 0.0330, 843* | 0.0318, 839* and 839 | 0.0311, 806* | 0.0295, 780* |
| tknn20 | IS | -0.0012 | -0.0015 | +0.00025 | 0.00125 | 0.0446 | 0 and 0 | 0.0419, 933* | 0.0405, 926* | 0.0403, 923* | 0.0423, 937 | 0.0412, 946 and 947 | 0.0405, 924* | 0.0405, 924* |

### Study A, D5, 200 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | -0.0026 | -0.0017 | -0.00091 | 0.00409 | 0.1021 | 0 and 0 | 0.0805, 875* | 0.0836, 894* | 0.0844, 897* | 0.0875, 939 | 0.0840, 943 and 944 | 0.0831, 889* | 0.0811, 880* |
| ridge | F10 | -0.0024 | +0.0019 | -0.00437 | 0.00387 | 0.0897 | 0 and 0 | 0.0738, 897* | 0.0777, 922* | 0.0785, 923* | 0.0814, 951 | 0.0778, 950 and 955 | 0.0774, 913* | 0.0746, 907* |
| ridge | F20 | -0.0018 | +0.0007 | -0.00254 | 0.00341 | 0.0795 | 0 and 0 | 0.0710, 925* | 0.0732, 931* | 0.0739, 931* | 0.0750, 950 | 0.0712, 956 and 959 | 0.0725, 922* | 0.0698, 920* |
| ridge | P5 | -0.0013 | +0.0039 | -0.00521 | 0.00377 | 0.1140 | 0 and 0 | 0.0991, 919* | 0.0990, 926* | 0.0999, 922* | 0.1012, 962 | 0.0954, 955 and 957 | 0.0959, 909* | 0.0972, 922* |
| ridge | P10 | -0.0009 | +0.0038 | -0.00476 | 0.00358 | 0.1076 | 0 and 0 | 0.0967, 931* | 0.0963, 932* | 0.0971, 928* | 0.0977, 962 | 0.0920, 956 and 961 | 0.0931, 919* | 0.0933, 921* |
| ridge | P20 | -0.0008 | +0.0042 | -0.00509 | 0.00347 | 0.1030 | 0 and 0 | 0.0946, 936 | 0.0937, 932* | 0.0944, 933* | 0.0941, 962 | 0.0888, 959 and 960 | 0.0902, 924* | 0.0893, 926* |
| ridge | R5 | -0.0024 | +0.0016 | -0.00402 | 0.00284 | 0.0990 | 0 and 0 | 0.0723, 872* | 0.0729, 874* | 0.0732, 873* | 0.0744, 912* | 0.0708, 905* and 908 | 0.0722, 872* | 0.0715, 868* |
| ridge | R10 | -0.0029 | +0.0011 | -0.00392 | 0.00275 | 0.0934 | 0 and 0 | 0.0713, 882* | 0.0718, 885* | 0.0721, 886* | 0.0733, 918* | 0.0695, 920* and 923 | 0.0710, 882* | 0.0702, 882* |
| ridge | R20 | -0.0024 | +0.0010 | -0.00335 | 0.00258 | 0.0871 | 0 and 0 | 0.0695, 894* | 0.0697, 897* | 0.0699, 898* | 0.0704, 929* | 0.0666, 931* and 936 | 0.0689, 894* | 0.0674, 890* |
| ridge | T5 | -0.0022 | +0.0019 | -0.00409 | 0.00255 | 0.0916 | 0 and 0 | 0.0708, 881* | 0.0711, 874* | 0.0713, 873* | 0.0725, 921* | 0.0689, 918* and 923 | 0.0704, 869* | 0.0697, 868* |
| ridge | T10 | -0.0028 | +0.0020 | -0.00479 | 0.00221 | 0.0789 | 0 and 0 | 0.0679, 918* | 0.0678, 915* | 0.0680, 919* | 0.0686, 941 | 0.0651, 943 and 945 | 0.0671, 914* | 0.0666, 913* |
| ridge | T20 | -0.0019 | +0.0019 | -0.00384 | 0.00209 | 0.0717 | 0 and 0 | 0.0653, 931* | 0.0649, 934* | 0.0650, 934* | 0.0648, 952 | 0.0614, 950 and 954 | 0.0640, 926* | 0.0631, 925* |
| ridge | Tb10 | -0.0024 | +0.0012 | -0.00363 | 0.00237 | 0.0863 | 0 and 0 | 0.0704, 904* | 0.0706, 901* | 0.0709, 900* | 0.0722, 931* | 0.0685, 932* and 936 | 0.0700, 898* | 0.0691, 893* |
| ridge | Tb20 | -0.0021 | +0.0018 | -0.00384 | 0.00224 | 0.0814 | 0 and 0 | 0.0689, 907* | 0.0691, 910* | 0.0693, 907* | 0.0704, 938 | 0.0667, 942 and 944 | 0.0684, 906* | 0.0665, 898* |
| ridge | N10 | -0.0016 | +0.0014 | -0.00304 | 0.00282 | 0.1014 | 0 and 0 | 0.0735, 864* | 0.0741, 860* | 0.0744, 858* | 0.0759, 904* | 0.0723, 899* and 905 | 0.0735, 854* | 0.0724, 857* |
| ridge | N20 | -0.0022 | +0.0016 | -0.00377 | 0.00235 | 0.0859 | 0 and 0 | 0.0704, 903* | 0.0706, 908* | 0.0708, 903* | 0.0723, 929* | 0.0686, 937 and 942 | 0.0700, 903* | 0.0680, 892* |
| ridge | IS | -0.0014 | +0.0019 | -0.00330 | 0.00204 | 0.0618 | 0 and 0 | 0.0610, 953 | 0.0585, 938 | 0.0584, 936 | 0.0571, 952 | 0.0544, 948 and 950 | 0.0574, 931* | 0.0574, 931* |
| tknn5 | F5 | -0.0009 | +0.0017 | -0.00257 | 0.00775 | 0.1577 | 0 and 0 | 0.0717, 640* | 0.0863, 735* | 0.0883, 742* | 0.1024, 854* | 0.0990, 853* and 855 | 0.0892, 746* | 0.0824, 712* |
| tknn5 | F10 | -0.0043 | +0.0020 | -0.00634 | 0.00588 | 0.1103 | 0 and 0 | 0.0606, 711* | 0.0736, 810* | 0.0754, 820* | 0.0867, 918* | 0.0824, 909* and 914 | 0.0759, 819* | 0.0670, 766* |
| tknn5 | F20 | -0.0003 | -0.0010 | +0.00073 | 0.00450 | 0.0726 | 0 and 0 | 0.0510, 830* | 0.0594, 890* | 0.0608, 895* | 0.0662, 935* | 0.0621, 935* and 936 | 0.0600, 887* | 0.0542, 856* |
| tknn5 | P5 | -0.0051 | +0.0026 | -0.00771 | 0.00811 | 0.1480 | 0 and 0 | 0.0802, 716* | 0.0914, 777* | 0.0943, 792* | 0.1070, 909* | 0.0994, 898* and 899 | 0.0932, 782* | 0.0865, 750* |
| tknn5 | P10 | +0.0013 | +0.0014 | -0.00010 | 0.00635 | 0.1032 | 0 and 0 | 0.0680, 795* | 0.0765, 846* | 0.0789, 851* | 0.0868, 917* | 0.0796, 905* and 908 | 0.0768, 836* | 0.0717, 824* |
| tknn5 | P20 | +0.0003 | +0.0021 | -0.00181 | 0.00504 | 0.0727 | 0 and 0 | 0.0578, 873* | 0.0620, 896* | 0.0638, 896* | 0.0648, 925* | 0.0603, 922* and 924 | 0.0605, 875* | 0.0580, 873* |
| tknn5 | R5 | -0.0037 | -0.0062 | +0.00248 | 0.00732 | 0.1441 | 0 and 0 | 0.0662, 641* | 0.0802, 730* | 0.0816, 737* | 0.0994, 892* | 0.0958, 883* and 888 | 0.0842, 752* | 0.0769, 717* |
| tknn5 | R10 | -0.0027 | -0.0022 | -0.00050 | 0.00578 | 0.1072 | 0 and 0 | 0.0586, 731* | 0.0705, 810* | 0.0718, 816* | 0.0853, 916* | 0.0813, 909* and 910 | 0.0731, 818* | 0.0645, 770* |
| tknn5 | R20 | +0.0016 | -0.0005 | +0.00211 | 0.00442 | 0.0750 | 0 and 0 | 0.0492, 797* | 0.0579, 860* | 0.0590, 864* | 0.0663, 935* | 0.0622, 926* and 927 | 0.0588, 865* | 0.0525, 830* |
| tknn5 | T5 | -0.0012 | -0.0052 | +0.00405 | 0.00652 | 0.1247 | 0 and 0 | 0.0620, 680* | 0.0756, 770* | 0.0769, 787* | 0.0938, 895* | 0.0898, 896* and 898 | 0.0793, 805* | 0.0722, 752* |
| tknn5 | T10 | -0.0039 | +0.0002 | -0.00416 | 0.00470 | 0.0877 | 0 and 0 | 0.0490, 731* | 0.0589, 810* | 0.0599, 823* | 0.0725, 920* | 0.0678, 912* and 914 | 0.0610, 822* | 0.0534, 764* |
| tknn5 | T20 | +0.0036 | +0.0017 | +0.00194 | 0.00376 | 0.0628 | 0 and 0 | 0.0381, 767* | 0.0456, 842* | 0.0461, 847* | 0.0569, 926* | 0.0522, 914* and 916 | 0.0477, 847* | 0.0395, 790* |
| tknn5 | Tb10 | -0.0076 | +0.0007 | -0.00835 | 0.00549 | 0.1193 | 0 and 0 | 0.0610, 693* | 0.0721, 778* | 0.0734, 787* | 0.0849, 874* | 0.0824, 871* and 878 | 0.0739, 794* | 0.0665, 743* |
| tknn5 | Tb20 | -0.0010 | +0.0010 | -0.00201 | 0.00376 | 0.0793 | 0 and 0 | 0.0547, 826* | 0.0624, 888* | 0.0636, 899* | 0.0697, 931* | 0.0660, 930* and 932 | 0.0626, 884* | 0.0576, 854* |
| tknn5 | N10 | +0.0040 | -0.0003 | +0.00428 | 0.00600 | 0.1583 | 0 and 0 | 0.0745, 657* | 0.0890, 731* | 0.0907, 738* | 0.1030, 835* | 0.0976, 822* and 824 | 0.0915, 734* | 0.0817, 697* |
| tknn5 | N20 | -0.0025 | +0.0018 | -0.00431 | 0.00433 | 0.1085 | 0 and 0 | 0.0616, 725* | 0.0699, 789* | 0.0713, 795* | 0.0749, 849* | 0.0756, 867* and 870 | 0.0701, 793* | 0.0647, 754* |
| tknn5 | IS | -0.0004 | +0.0013 | -0.00168 | 0.00352 | 0.0209 | 0 and 0 | 0.0178, 901* | 0.0189, 917* | 0.0188, 916* | 0.0196, 948 | 0.0185, 936 and 939 | 0.0187, 916* | 0.0187, 916* |
| tknn20 | F5 | -0.0011 | -0.0043 | +0.00317 | 0.00511 | 0.1236 | 0 and 0 | 0.0784, 800* | 0.0840, 828* | 0.0851, 829* | 0.0910, 897* | 0.0875, 906* and 910 | 0.0842, 824* | 0.0814, 814* |
| tknn20 | F10 | -0.0019 | +0.0008 | -0.00269 | 0.00414 | 0.0956 | 0 and 0 | 0.0688, 852* | 0.0746, 892* | 0.0756, 893* | 0.0800, 938 | 0.0764, 931* and 939 | 0.0749, 890* | 0.0709, 871* |
| tknn20 | F20 | -0.0009 | -0.0000 | -0.00083 | 0.00374 | 0.0762 | 0 and 0 | 0.0624, 900* | 0.0662, 920* | 0.0670, 922* | 0.0680, 937 | 0.0648, 944 and 945 | 0.0658, 915* | 0.0626, 900* |
| tknn20 | P5 | -0.0026 | -0.0010 | -0.00156 | 0.00546 | 0.1270 | 0 and 0 | 0.0914, 859* | 0.0938, 863* | 0.0951, 866* | 0.0993, 916* | 0.0931, 912* and 914 | 0.0919, 848* | 0.0912, 855* |
| tknn20 | P10 | -0.0016 | +0.0014 | -0.00300 | 0.00497 | 0.1044 | 0 and 0 | 0.0833, 895* | 0.0855, 904* | 0.0867, 903* | 0.0890, 935* | 0.0833, 935* and 938 | 0.0835, 890* | 0.0823, 884* |
| tknn20 | P20 | -0.0013 | +0.0041 | -0.00540 | 0.00490 | 0.0892 | 0 and 0 | 0.0768, 913* | 0.0778, 913* | 0.0787, 920* | 0.0780, 943 | 0.0738, 933* and 936 | 0.0751, 904* | 0.0739, 900* |
| tknn20 | R5 | -0.0055 | -0.0003 | -0.00518 | 0.00479 | 0.1268 | 0 and 0 | 0.0711, 769* | 0.0751, 792* | 0.0756, 795* | 0.0811, 853* | 0.0784, 857* and 861 | 0.0753, 792* | 0.0731, 782* |
| tknn20 | R10 | -0.0034 | -0.0003 | -0.00308 | 0.00403 | 0.0991 | 0 and 0 | 0.0664, 834* | 0.0697, 863* | 0.0701, 861* | 0.0740, 907* | 0.0712, 905* and 913 | 0.0696, 868* | 0.0669, 838* |
| tknn20 | R20 | -0.0010 | -0.0006 | -0.00039 | 0.00359 | 0.0777 | 0 and 0 | 0.0601, 877* | 0.0628, 894* | 0.0632, 894* | 0.0645, 925* | 0.0618, 924* and 926 | 0.0624, 894* | 0.0598, 877* |
| tknn20 | T5 | -0.0053 | -0.0003 | -0.00503 | 0.00439 | 0.1187 | 0 and 0 | 0.0668, 755* | 0.0702, 779* | 0.0706, 776* | 0.0747, 854* | 0.0732, 854* and 857 | 0.0703, 773* | 0.0683, 773* |
| tknn20 | T10 | -0.0054 | +0.0027 | -0.00807 | 0.00362 | 0.0828 | 0 and 0 | 0.0557, 834* | 0.0580, 852* | 0.0583, 855* | 0.0627, 909* | 0.0611, 903* and 906 | 0.0579, 853* | 0.0560, 838* |
| tknn20 | T20 | -0.0002 | +0.0028 | -0.00302 | 0.00338 | 0.0574 | 0 and 0 | 0.0458, 885* | 0.0472, 906* | 0.0473, 900* | 0.0514, 933* | 0.0488, 936 and 936 | 0.0469, 896* | 0.0453, 886* |
| tknn20 | Tb10 | -0.0043 | +0.0004 | -0.00465 | 0.00368 | 0.0960 | 0 and 0 | 0.0644, 818* | 0.0674, 844* | 0.0678, 845* | 0.0702, 886* | 0.0684, 887* and 893 | 0.0673, 843* | 0.0648, 830* |
| tknn20 | Tb20 | -0.0025 | +0.0016 | -0.00409 | 0.00339 | 0.0812 | 0 and 0 | 0.0578, 849* | 0.0605, 867* | 0.0609, 873* | 0.0623, 905* | 0.0611, 911* and 914 | 0.0601, 862* | 0.0573, 854* |
| tknn20 | N10 | -0.0002 | +0.0021 | -0.00231 | 0.00423 | 0.1303 | 0 and 0 | 0.0755, 761* | 0.0789, 778* | 0.0794, 778* | 0.0852, 846* | 0.0785, 826* and 829 | 0.0787, 775* | 0.0758, 759* |
| tknn20 | N20 | -0.0020 | +0.0017 | -0.00362 | 0.00354 | 0.0952 | 0 and 0 | 0.0636, 816* | 0.0664, 843* | 0.0668, 847* | 0.0671, 869* | 0.0664, 880* and 885 | 0.0660, 835* | 0.0628, 821* |
| tknn20 | IS | +0.0009 | +0.0017 | -0.00077 | 0.00357 | 0.0320 | 0 and 0 | 0.0320, 943 | 0.0296, 928* | 0.0293, 918* | 0.0308, 948 | 0.0293, 950 and 953 | 0.0293, 921* | 0.0293, 921* |

### Study A, D5, 500 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | +0.0009 | -0.0005 | +0.00132 | 0.00176 | 0.0604 | 0 and 0 | 0.0521, 921* | 0.0529, 926* | 0.0530, 925* | 0.0545, 947 | 0.0531, 950 and 951 | 0.0528, 921* | 0.0521, 919* |
| ridge | F10 | +0.0006 | -0.0018 | +0.00235 | 0.00168 | 0.0554 | 0 and 0 | 0.0493, 923* | 0.0504, 935* | 0.0506, 937 | 0.0522, 951 | 0.0509, 954 and 956 | 0.0504, 934* | 0.0491, 927* |
| ridge | F20 | +0.0012 | -0.0016 | +0.00280 | 0.00159 | 0.0521 | 0 and 0 | 0.0476, 928* | 0.0486, 940 | 0.0487, 940 | 0.0500, 956 | 0.0486, 960 and 961 | 0.0485, 941 | 0.0470, 927* |
| ridge | P5 | +0.0018 | +0.0001 | +0.00172 | 0.00166 | 0.0691 | 0 and 0 | 0.0645, 938 | 0.0638, 939 | 0.0639, 939 | 0.0648, 962 | 0.0625, 953 and 958 | 0.0632, 938 | 0.0628, 936 |
| ridge | P10 | +0.0016 | +0.0002 | +0.00142 | 0.00160 | 0.0669 | 0 and 0 | 0.0637, 945 | 0.0629, 942 | 0.0630, 944 | 0.0638, 959 | 0.0615, 957 and 960 | 0.0623, 943 | 0.0620, 937 |
| ridge | P20 | +0.0015 | +0.0002 | +0.00136 | 0.00157 | 0.0652 | 0 and 0 | 0.0630, 944 | 0.0621, 947 | 0.0621, 950 | 0.0627, 960 | 0.0603, 956 and 957 | 0.0615, 945 | 0.0604, 935* |
| ridge | R5 | +0.0015 | +0.0001 | +0.00141 | 0.00114 | 0.0544 | 0 and 0 | 0.0462, 904* | 0.0461, 905* | 0.0462, 906* | 0.0470, 923* | 0.0456, 924* and 927 | 0.0460, 902* | 0.0456, 902* |
| ridge | R10 | +0.0012 | +0.0000 | +0.00121 | 0.00116 | 0.0538 | 0 and 0 | 0.0460, 911* | 0.0460, 920* | 0.0460, 921* | 0.0468, 936 | 0.0454, 935* and 936 | 0.0459, 920* | 0.0452, 917* |
| ridge | R20 | +0.0012 | +0.0000 | +0.00118 | 0.00111 | 0.0518 | 0 and 0 | 0.0454, 921* | 0.0454, 928* | 0.0454, 930* | 0.0461, 938 | 0.0445, 941 and 942 | 0.0452, 924* | 0.0445, 917* |
| ridge | T5 | +0.0010 | -0.0001 | +0.00113 | 0.00104 | 0.0521 | 0 and 0 | 0.0457, 920* | 0.0456, 923* | 0.0456, 925* | 0.0463, 938 | 0.0449, 943 and 945 | 0.0455, 926* | 0.0450, 917* |
| ridge | T10 | +0.0010 | -0.0002 | +0.00125 | 0.00093 | 0.0488 | 0 and 0 | 0.0449, 939 | 0.0447, 943 | 0.0447, 942 | 0.0453, 943 | 0.0439, 947 and 947 | 0.0445, 938 | 0.0440, 939 |
| ridge | T20 | +0.0010 | -0.0001 | +0.00114 | 0.00089 | 0.0465 | 0 and 0 | 0.0441, 941 | 0.0438, 944 | 0.0438, 942 | 0.0443, 953 | 0.0427, 953 and 954 | 0.0436, 942 | 0.0431, 936 |
| ridge | Tb10 | +0.0010 | -0.0002 | +0.00118 | 0.00096 | 0.0502 | 0 and 0 | 0.0454, 936 | 0.0453, 937 | 0.0453, 937 | 0.0460, 941 | 0.0446, 944 and 944 | 0.0451, 933* | 0.0445, 931* |
| ridge | Tb20 | +0.0010 | -0.0001 | +0.00110 | 0.00092 | 0.0485 | 0 and 0 | 0.0449, 936 | 0.0447, 943 | 0.0447, 943 | 0.0455, 947 | 0.0439, 949 and 950 | 0.0446, 941 | 0.0439, 935* |
| ridge | N10 | +0.0008 | +0.0002 | +0.00062 | 0.00116 | 0.0556 | 0 and 0 | 0.0465, 901* | 0.0465, 905* | 0.0465, 906* | 0.0473, 929* | 0.0459, 932* and 934 | 0.0463, 905* | 0.0457, 894* |
| ridge | N20 | +0.0008 | -0.0000 | +0.00076 | 0.00098 | 0.0511 | 0 and 0 | 0.0457, 930* | 0.0456, 933* | 0.0456, 935* | 0.0464, 936 | 0.0450, 937 and 941 | 0.0454, 932* | 0.0447, 919* |
| ridge | IS | +0.0009 | +0.0001 | +0.00081 | 0.00085 | 0.0416 | 0 and 0 | 0.0419, 954 | 0.0407, 954 | 0.0407, 954 | 0.0404, 950 | 0.0390, 955 and 957 | 0.0404, 951 | 0.0404, 951 |
| tknn5 | F5 | +0.0035 | +0.0027 | +0.00085 | 0.00745 | 0.1506 | 0 and 0 | 0.0531, 513* | 0.0693, 643* | 0.0701, 648* | 0.0864, 769* | 0.0895, 798* and 799 | 0.0756, 679* | 0.0652, 616* |
| tknn5 | F10 | -0.0059 | -0.0025 | -0.00338 | 0.00569 | 0.1113 | 0 and 0 | 0.0467, 609* | 0.0626, 729* | 0.0634, 734* | 0.0793, 854* | 0.0804, 862* and 865 | 0.0686, 764* | 0.0572, 691* |
| tknn5 | F20 | +0.0039 | -0.0052 | +0.00919 | 0.00416 | 0.0762 | 0 and 0 | 0.0402, 688* | 0.0527, 816* | 0.0535, 823* | 0.0646, 910* | 0.0634, 915* and 918 | 0.0564, 845* | 0.0456, 744* |
| tknn5 | P5 | +0.0087 | +0.0046 | +0.00408 | 0.00747 | 0.1616 | 0 and 0 | 0.0622, 568* | 0.0787, 674* | 0.0800, 683* | 0.0972, 809* | 0.0965, 813* and 820 | 0.0823, 690* | 0.0744, 641* |
| tknn5 | P10 | +0.0057 | +0.0081 | -0.00239 | 0.00565 | 0.1106 | 0 and 0 | 0.0545, 673* | 0.0683, 784* | 0.0695, 786* | 0.0828, 874* | 0.0802, 873* and 875 | 0.0707, 791* | 0.0611, 719* |
| tknn5 | P20 | +0.0002 | -0.0003 | +0.00048 | 0.00438 | 0.0724 | 0 and 0 | 0.0457, 784* | 0.0556, 869* | 0.0566, 873* | 0.0640, 934* | 0.0606, 933* and 935 | 0.0564, 872* | 0.0492, 820* |
| tknn5 | R5 | +0.0063 | -0.0049 | +0.01121 | 0.00672 | 0.1421 | 0 and 0 | 0.0479, 473* | 0.0635, 617* | 0.0643, 624* | 0.0816, 757* | 0.0855, 794* and 800 | 0.0707, 667* | 0.0626, 610* |
| tknn5 | R10 | +0.0036 | +0.0024 | +0.00121 | 0.00534 | 0.1134 | 0 and 0 | 0.0449, 577* | 0.0605, 703* | 0.0613, 710* | 0.0780, 832* | 0.0803, 855* and 860 | 0.0674, 747* | 0.0554, 663* |
| tknn5 | R20 | +0.0035 | +0.0048 | -0.00127 | 0.00406 | 0.0790 | 0 and 0 | 0.0390, 676* | 0.0515, 813* | 0.0522, 819* | 0.0644, 902* | 0.0637, 908* and 908 | 0.0560, 840* | 0.0444, 743* |
| tknn5 | T5 | +0.0042 | -0.0055 | +0.00965 | 0.00603 | 0.1224 | 0 and 0 | 0.0462, 554* | 0.0617, 687* | 0.0624, 690* | 0.0795, 836* | 0.0824, 860* and 867 | 0.0687, 736* | 0.0606, 678* |
| tknn5 | T10 | +0.0017 | -0.0015 | +0.00325 | 0.00437 | 0.0847 | 0 and 0 | 0.0396, 658* | 0.0530, 784* | 0.0537, 788* | 0.0673, 903* | 0.0669, 903* and 903 | 0.0583, 820* | 0.0483, 746* |
| tknn5 | T20 | +0.0003 | +0.0007 | -0.00044 | 0.00326 | 0.0589 | 0 and 0 | 0.0320, 708* | 0.0417, 830* | 0.0421, 839* | 0.0514, 928* | 0.0492, 923* and 926 | 0.0447, 866* | 0.0359, 764* |
| tknn5 | Tb10 | +0.0042 | +0.0011 | +0.00314 | 0.00482 | 0.1086 | 0 and 0 | 0.0451, 608* | 0.0601, 735* | 0.0609, 742* | 0.0758, 854* | 0.0781, 869* and 875 | 0.0661, 780* | 0.0551, 696* |
| tknn5 | Tb20 | -0.0003 | -0.0004 | +0.00010 | 0.00376 | 0.0817 | 0 and 0 | 0.0409, 681* | 0.0525, 797* | 0.0532, 804* | 0.0632, 885* | 0.0643, 902* and 906 | 0.0553, 810* | 0.0461, 735* |
| tknn5 | N10 | +0.0023 | -0.0049 | +0.00722 | 0.00538 | 0.1370 | 0 and 0 | 0.0532, 545* | 0.0708, 688* | 0.0717, 698* | 0.0897, 836* | 0.0905, 843* and 849 | 0.0779, 748* | 0.0649, 646* |
| tknn5 | N20 | +0.0051 | +0.0039 | +0.00121 | 0.00388 | 0.1009 | 0 and 0 | 0.0491, 663* | 0.0644, 788* | 0.0652, 794* | 0.0735, 865* | 0.0733, 869* and 872 | 0.0684, 813* | 0.0559, 719* |
| tknn5 | IS | -0.0004 | +0.0009 | -0.00134 | 0.00222 | 0.0120 | 0 and 0 | 0.0107, 921* | 0.0115, 945 | 0.0115, 944 | 0.0119, 957 | 0.0115, 958 and 959 | 0.0114, 944 | 0.0114, 944 |
| tknn20 | F5 | +0.0007 | +0.0040 | -0.00332 | 0.00420 | 0.1036 | 0 and 0 | 0.0551, 744* | 0.0605, 789* | 0.0608, 793* | 0.0673, 855* | 0.0676, 861* and 864 | 0.0616, 795* | 0.0584, 763* |
| tknn20 | F10 | +0.0021 | -0.0032 | +0.00536 | 0.00344 | 0.0855 | 0 and 0 | 0.0499, 769* | 0.0556, 817* | 0.0559, 822* | 0.0623, 890* | 0.0621, 906* and 906 | 0.0566, 823* | 0.0528, 794* |
| tknn20 | F20 | +0.0033 | -0.0007 | +0.00399 | 0.00263 | 0.0637 | 0 and 0 | 0.0450, 853* | 0.0494, 887* | 0.0497, 887* | 0.0537, 926* | 0.0530, 932* and 934 | 0.0499, 890* | 0.0462, 860* |
| tknn20 | P5 | +0.0066 | -0.0022 | +0.00877 | 0.00475 | 0.1179 | 0 and 0 | 0.0670, 766* | 0.0715, 805* | 0.0720, 809* | 0.0779, 875* | 0.0764, 887* and 888 | 0.0717, 801* | 0.0694, 781* |
| tknn20 | P10 | +0.0040 | +0.0017 | +0.00231 | 0.00355 | 0.0883 | 0 and 0 | 0.0610, 832* | 0.0652, 865* | 0.0656, 866* | 0.0704, 906* | 0.0682, 912* and 915 | 0.0651, 867* | 0.0619, 838* |
| tknn20 | P20 | +0.0030 | -0.0004 | +0.00343 | 0.00321 | 0.0684 | 0 and 0 | 0.0549, 889* | 0.0580, 917* | 0.0584, 918* | 0.0599, 942 | 0.0575, 939 and 941 | 0.0577, 918* | 0.0548, 892* |
| tknn20 | R5 | +0.0050 | -0.0048 | +0.00973 | 0.00405 | 0.1002 | 0 and 0 | 0.0502, 722* | 0.0552, 767* | 0.0554, 770* | 0.0623, 843* | 0.0631, 864* and 867 | 0.0563, 773* | 0.0541, 762* |
| tknn20 | R10 | +0.0032 | -0.0015 | +0.00473 | 0.00333 | 0.0842 | 0 and 0 | 0.0479, 761* | 0.0528, 810* | 0.0530, 808* | 0.0593, 867* | 0.0598, 888* and 890 | 0.0538, 809* | 0.0504, 787* |
| tknn20 | R20 | +0.0031 | +0.0017 | +0.00139 | 0.00255 | 0.0643 | 0 and 0 | 0.0435, 837* | 0.0475, 862* | 0.0477, 865* | 0.0517, 907* | 0.0517, 916* and 918 | 0.0480, 867* | 0.0445, 836* |
| tknn20 | T5 | +0.0064 | -0.0054 | +0.01179 | 0.00369 | 0.0900 | 0 and 0 | 0.0486, 760* | 0.0536, 800* | 0.0538, 800* | 0.0606, 858* | 0.0616, 876* and 880 | 0.0547, 797* | 0.0525, 789* |
| tknn20 | T10 | +0.0043 | -0.0023 | +0.00668 | 0.00287 | 0.0740 | 0 and 0 | 0.0427, 767* | 0.0470, 805* | 0.0472, 811* | 0.0522, 862* | 0.0545, 894* and 897 | 0.0479, 814* | 0.0448, 788* |
| tknn20 | T20 | +0.0014 | -0.0002 | +0.00166 | 0.00239 | 0.0559 | 0 and 0 | 0.0359, 809* | 0.0386, 844* | 0.0387, 845* | 0.0440, 903* | 0.0449, 916* and 917 | 0.0389, 854* | 0.0364, 821* |
| tknn20 | Tb10 | +0.0048 | -0.0010 | +0.00578 | 0.00316 | 0.0846 | 0 and 0 | 0.0469, 731* | 0.0515, 783* | 0.0517, 782* | 0.0555, 839* | 0.0574, 862* and 866 | 0.0523, 792* | 0.0491, 766* |
| tknn20 | Tb20 | +0.0023 | -0.0021 | +0.00446 | 0.00249 | 0.0648 | 0 and 0 | 0.0425, 814* | 0.0460, 844* | 0.0462, 847* | 0.0483, 878* | 0.0497, 909* and 911 | 0.0464, 848* | 0.0433, 832* |
| tknn20 | N10 | +0.0010 | -0.0029 | +0.00394 | 0.00345 | 0.1047 | 0 and 0 | 0.0538, 709* | 0.0585, 752* | 0.0587, 754* | 0.0640, 796* | 0.0633, 816* and 818 | 0.0594, 755* | 0.0560, 725* |
| tknn20 | N20 | +0.0016 | -0.0005 | +0.00206 | 0.00272 | 0.0837 | 0 and 0 | 0.0492, 747* | 0.0533, 799* | 0.0535, 800* | 0.0573, 846* | 0.0552, 841* and 842 | 0.0537, 804* | 0.0502, 762* |
| tknn20 | IS | +0.0003 | +0.0011 | -0.00086 | 0.00227 | 0.0187 | 0 and 0 | 0.0195, 955 | 0.0181, 938 | 0.0179, 936 | 0.0190, 955 | 0.0183, 956 and 958 | 0.0181, 938 | 0.0181, 938 |

### Study A, D5, 1000 rows, 1,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | F5 | -0.0036 | -0.0037 | +0.00005 | 0.00092 | 0.0396 | 0 and 0 | 0.0365, 930* | 0.0370, 934* | 0.0370, 933* | 0.0375, 936 | 0.0368, 938 and 939 | 0.0369, 933* | 0.0366, 926* |
| ridge | F10 | -0.0030 | -0.0038 | +0.00084 | 0.00092 | 0.0380 | 0 and 0 | 0.0350, 928* | 0.0356, 933* | 0.0356, 933* | 0.0363, 937 | 0.0357, 940 and 940 | 0.0355, 932* | 0.0350, 928* |
| ridge | F20 | -0.0031 | -0.0040 | +0.00094 | 0.00095 | 0.0363 | 0 and 0 | 0.0340, 928* | 0.0347, 936 | 0.0348, 937 | 0.0356, 946 | 0.0349, 950 and 950 | 0.0347, 935* | 0.0338, 930* |
| ridge | P5 | -0.0038 | -0.0031 | -0.00068 | 0.00082 | 0.0472 | 0 and 0 | 0.0459, 943 | 0.0457, 941 | 0.0458, 940 | 0.0460, 948 | 0.0448, 950 and 951 | 0.0455, 943 | 0.0452, 937 |
| ridge | P10 | -0.0038 | -0.0034 | -0.00042 | 0.00078 | 0.0464 | 0 and 0 | 0.0456, 946 | 0.0455, 939 | 0.0455, 939 | 0.0457, 945 | 0.0444, 950 and 950 | 0.0452, 942 | 0.0448, 935* |
| ridge | P20 | -0.0037 | -0.0034 | -0.00025 | 0.00077 | 0.0458 | 0 and 0 | 0.0454, 949 | 0.0451, 941 | 0.0452, 941 | 0.0453, 946 | 0.0440, 950 and 950 | 0.0449, 942 | 0.0443, 937 |
| ridge | R5 | -0.0037 | -0.0034 | -0.00029 | 0.00062 | 0.0355 | 0 and 0 | 0.0325, 927* | 0.0326, 930* | 0.0326, 930* | 0.0329, 939 | 0.0322, 935* and 937 | 0.0325, 930* | 0.0324, 928* |
| ridge | R10 | -0.0038 | -0.0034 | -0.00033 | 0.00061 | 0.0352 | 0 and 0 | 0.0325, 926* | 0.0326, 926* | 0.0326, 926* | 0.0328, 937 | 0.0322, 938 and 938 | 0.0325, 929* | 0.0322, 925* |
| ridge | R20 | -0.0037 | -0.0035 | -0.00012 | 0.00058 | 0.0344 | 0 and 0 | 0.0323, 925* | 0.0323, 930* | 0.0323, 929* | 0.0326, 939 | 0.0319, 939 and 939 | 0.0323, 932* | 0.0318, 922* |
| ridge | T5 | -0.0035 | -0.0037 | +0.00019 | 0.00056 | 0.0345 | 0 and 0 | 0.0324, 935* | 0.0324, 935* | 0.0324, 934* | 0.0326, 944 | 0.0319, 941 and 942 | 0.0323, 934* | 0.0322, 937 |
| ridge | T10 | -0.0032 | -0.0037 | +0.00049 | 0.00050 | 0.0335 | 0 and 0 | 0.0322, 936 | 0.0321, 937 | 0.0321, 937 | 0.0323, 944 | 0.0316, 948 and 948 | 0.0321, 939 | 0.0318, 935* |
| ridge | T20 | -0.0032 | -0.0038 | +0.00065 | 0.00048 | 0.0327 | 0 and 0 | 0.0319, 937 | 0.0318, 942 | 0.0318, 942 | 0.0320, 944 | 0.0313, 949 and 949 | 0.0318, 940 | 0.0313, 937 |
| ridge | Tb10 | -0.0032 | -0.0038 | +0.00055 | 0.00051 | 0.0337 | 0 and 0 | 0.0323, 933* | 0.0323, 936 | 0.0323, 936 | 0.0325, 944 | 0.0318, 945 and 946 | 0.0322, 935* | 0.0319, 935* |
| ridge | Tb20 | -0.0032 | -0.0038 | +0.00060 | 0.00049 | 0.0332 | 0 and 0 | 0.0321, 936 | 0.0321, 937 | 0.0321, 937 | 0.0323, 945 | 0.0316, 948 and 948 | 0.0320, 938 | 0.0315, 933* |
| ridge | N10 | -0.0034 | -0.0038 | +0.00034 | 0.00061 | 0.0354 | 0 and 0 | 0.0326, 926* | 0.0326, 925* | 0.0326, 926* | 0.0329, 937 | 0.0322, 942 and 943 | 0.0326, 926* | 0.0323, 924* |
| ridge | N20 | -0.0032 | -0.0038 | +0.00060 | 0.00052 | 0.0341 | 0 and 0 | 0.0324, 935* | 0.0324, 934* | 0.0324, 933* | 0.0326, 943 | 0.0320, 945 and 945 | 0.0323, 932* | 0.0319, 928* |
| ridge | IS | -0.0030 | -0.0038 | +0.00083 | 0.00046 | 0.0303 | 0 and 0 | 0.0308, 944 | 0.0303, 946 | 0.0303, 946 | 0.0301, 946 | 0.0294, 952 and 952 | 0.0302, 947 | 0.0302, 947 |
| tknn5 | F5 | +0.0077 | -0.0024 | +0.01004 | 0.00705 | 0.1567 | 0 and 0 | 0.0402, 416* | 0.0567, 531* | 0.0572, 532* | 0.0727, 674* | 0.0790, 719* and 723 | 0.0653, 596* | 0.0550, 513* |
| tknn5 | F10 | -0.0072 | -0.0027 | -0.00446 | 0.00523 | 0.1142 | 0 and 0 | 0.0370, 472* | 0.0533, 631* | 0.0538, 640* | 0.0695, 776* | 0.0746, 828* and 829 | 0.0620, 715* | 0.0477, 579* |
| tknn5 | F20 | -0.0071 | -0.0042 | -0.00288 | 0.00396 | 0.0838 | 0 and 0 | 0.0334, 570* | 0.0483, 737* | 0.0488, 740* | 0.0627, 859* | 0.0653, 892* and 895 | 0.0558, 805* | 0.0417, 675* |
| tknn5 | P5 | +0.0013 | +0.0004 | +0.00085 | 0.00759 | 0.1623 | 0 and 0 | 0.0495, 484* | 0.0654, 606* | 0.0662, 616* | 0.0837, 729* | 0.0884, 765* and 767 | 0.0730, 650* | 0.0646, 600* |
| tknn5 | P10 | -0.0007 | -0.0039 | +0.00328 | 0.00570 | 0.1168 | 0 and 0 | 0.0453, 540* | 0.0606, 688* | 0.0614, 690* | 0.0779, 833* | 0.0804, 855* and 858 | 0.0674, 741* | 0.0555, 651* |
| tknn5 | P20 | +0.0033 | -0.0030 | +0.00630 | 0.00415 | 0.0753 | 0 and 0 | 0.0390, 691* | 0.0517, 820* | 0.0525, 823* | 0.0645, 913* | 0.0638, 913* and 917 | 0.0562, 841* | 0.0445, 751* |
| tknn5 | R5 | +0.0033 | -0.0092 | +0.01245 | 0.00667 | 0.1484 | 0 and 0 | 0.0369, 406* | 0.0523, 539* | 0.0527, 541* | 0.0691, 673* | 0.0758, 728* and 730 | 0.0615, 609* | 0.0513, 524* |
| tknn5 | R10 | -0.0004 | -0.0060 | +0.00563 | 0.00534 | 0.1149 | 0 and 0 | 0.0358, 451* | 0.0516, 621* | 0.0520, 625* | 0.0687, 777* | 0.0747, 819* and 820 | 0.0609, 688* | 0.0484, 585* |
| tknn5 | R20 | +0.0015 | -0.0064 | +0.00791 | 0.00394 | 0.0810 | 0 and 0 | 0.0325, 588* | 0.0468, 750* | 0.0472, 754* | 0.0617, 873* | 0.0642, 891* and 892 | 0.0544, 805* | 0.0405, 683* |
| tknn5 | T5 | -0.0004 | -0.0081 | +0.00776 | 0.00601 | 0.1287 | 0 and 0 | 0.0361, 432* | 0.0520, 594* | 0.0525, 597* | 0.0691, 735* | 0.0754, 792* and 794 | 0.0615, 678* | 0.0509, 576* |
| tknn5 | T10 | -0.0002 | -0.0048 | +0.00453 | 0.00427 | 0.0898 | 0 and 0 | 0.0331, 531* | 0.0481, 703* | 0.0485, 705* | 0.0637, 853* | 0.0666, 880* and 880 | 0.0563, 783* | 0.0448, 678* |
| tknn5 | T20 | +0.0013 | -0.0038 | +0.00515 | 0.00302 | 0.0569 | 0 and 0 | 0.0280, 674* | 0.0400, 837* | 0.0403, 844* | 0.0508, 932* | 0.0501, 937 and 938 | 0.0451, 888* | 0.0346, 782* |
| tknn5 | Tb10 | -0.0026 | -0.0013 | -0.00124 | 0.00462 | 0.1021 | 0 and 0 | 0.0355, 520* | 0.0514, 682* | 0.0519, 684* | 0.0683, 838* | 0.0732, 880* and 883 | 0.0603, 759* | 0.0482, 653* |
| tknn5 | Tb20 | -0.0028 | -0.0039 | +0.00112 | 0.00337 | 0.0778 | 0 and 0 | 0.0329, 610* | 0.0468, 766* | 0.0472, 770* | 0.0598, 875* | 0.0623, 895* and 899 | 0.0530, 809* | 0.0408, 714* |
| tknn5 | N10 | +0.0047 | -0.0075 | +0.01215 | 0.00517 | 0.1236 | 0 and 0 | 0.0390, 463* | 0.0566, 615* | 0.0571, 616* | 0.0753, 773* | 0.0803, 808* and 809 | 0.0666, 695* | 0.0531, 581* |
| tknn5 | N20 | -0.0046 | -0.0069 | +0.00230 | 0.00379 | 0.1003 | 0 and 0 | 0.0386, 546* | 0.0553, 726* | 0.0558, 732* | 0.0722, 855* | 0.0709, 851* and 852 | 0.0631, 789* | 0.0481, 666* |
| tknn5 | IS | -0.0003 | -0.0013 | +0.00098 | 0.00162 | 0.0082 | 0 and 0 | 0.0073, 920* | 0.0080, 948 | 0.0080, 948 | 0.0082, 953 | 0.0079, 954 and 956 | 0.0079, 943 | 0.0079, 943 |
| tknn20 | F5 | -0.0006 | -0.0049 | +0.00431 | 0.00396 | 0.0957 | 0 and 0 | 0.0415, 639* | 0.0471, 683* | 0.0472, 684* | 0.0533, 766* | 0.0553, 794* and 799 | 0.0484, 694* | 0.0457, 664* |
| tknn20 | F10 | -0.0054 | -0.0025 | -0.00284 | 0.00306 | 0.0765 | 0 and 0 | 0.0386, 698* | 0.0443, 765* | 0.0445, 766* | 0.0508, 834* | 0.0527, 858* and 859 | 0.0458, 780* | 0.0417, 729* |
| tknn20 | F20 | -0.0056 | -0.0022 | -0.00336 | 0.00244 | 0.0626 | 0 and 0 | 0.0355, 742* | 0.0406, 809* | 0.0408, 813* | 0.0462, 888* | 0.0474, 908* and 908 | 0.0418, 819* | 0.0377, 769* |
| tknn20 | P5 | -0.0032 | -0.0009 | -0.00225 | 0.00429 | 0.1101 | 0 and 0 | 0.0518, 666* | 0.0572, 728* | 0.0574, 731* | 0.0643, 797* | 0.0656, 827* and 828 | 0.0583, 733* | 0.0560, 710* |
| tknn20 | P10 | -0.0054 | -0.0021 | -0.00333 | 0.00323 | 0.0850 | 0 and 0 | 0.0486, 757* | 0.0534, 795* | 0.0536, 796* | 0.0599, 873* | 0.0604, 883* and 883 | 0.0544, 807* | 0.0509, 776* |
| tknn20 | P20 | -0.0034 | -0.0022 | -0.00119 | 0.00262 | 0.0613 | 0 and 0 | 0.0440, 837* | 0.0479, 885* | 0.0482, 885* | 0.0522, 920* | 0.0520, 920* and 921 | 0.0484, 887* | 0.0449, 858* |
| tknn20 | R5 | +0.0008 | -0.0021 | +0.00289 | 0.00381 | 0.0916 | 0 and 0 | 0.0383, 621* | 0.0434, 663* | 0.0435, 665* | 0.0501, 752* | 0.0526, 786* and 786 | 0.0450, 676* | 0.0422, 658* |
| tknn20 | R10 | -0.0037 | -0.0034 | -0.00038 | 0.00301 | 0.0781 | 0 and 0 | 0.0371, 659* | 0.0423, 727* | 0.0424, 728* | 0.0490, 809* | 0.0514, 843* and 845 | 0.0438, 753* | 0.0404, 704* |
| tknn20 | R20 | -0.0037 | -0.0031 | -0.00059 | 0.00231 | 0.0599 | 0 and 0 | 0.0346, 748* | 0.0392, 810* | 0.0393, 810* | 0.0450, 893* | 0.0464, 908* and 908 | 0.0403, 823* | 0.0364, 775* |
| tknn20 | T5 | -0.0011 | -0.0020 | +0.00088 | 0.00341 | 0.0810 | 0 and 0 | 0.0375, 649* | 0.0428, 697* | 0.0429, 696* | 0.0497, 788* | 0.0523, 831* and 834 | 0.0445, 713* | 0.0415, 687* |
| tknn20 | T10 | -0.0026 | -0.0020 | -0.00059 | 0.00247 | 0.0654 | 0 and 0 | 0.0347, 717* | 0.0396, 778* | 0.0397, 779* | 0.0461, 859* | 0.0485, 886* and 887 | 0.0410, 796* | 0.0379, 751* |
| tknn20 | T20 | -0.0022 | -0.0014 | -0.00080 | 0.00196 | 0.0506 | 0 and 0 | 0.0304, 770* | 0.0342, 832* | 0.0343, 833* | 0.0398, 898* | 0.0423, 917* and 921 | 0.0351, 833* | 0.0319, 795* |
| tknn20 | Tb10 | -0.0049 | -0.0022 | -0.00276 | 0.00272 | 0.0743 | 0 and 0 | 0.0366, 666* | 0.0418, 725* | 0.0419, 725* | 0.0478, 809* | 0.0505, 855* and 858 | 0.0433, 740* | 0.0400, 705* |
| tknn20 | Tb20 | -0.0043 | -0.0027 | -0.00167 | 0.00221 | 0.0615 | 0 and 0 | 0.0341, 738* | 0.0385, 777* | 0.0386, 778* | 0.0416, 817* | 0.0455, 867* and 867 | 0.0393, 781* | 0.0359, 749* |
| tknn20 | N10 | -0.0007 | -0.0054 | +0.00477 | 0.00290 | 0.0833 | 0 and 0 | 0.0396, 658* | 0.0451, 726* | 0.0453, 726* | 0.0521, 797* | 0.0534, 829* and 829 | 0.0466, 739* | 0.0432, 703* |
| tknn20 | N20 | -0.0044 | -0.0033 | -0.00108 | 0.00237 | 0.0754 | 0 and 0 | 0.0387, 702* | 0.0437, 763* | 0.0438, 767* | 0.0497, 835* | 0.0481, 830* and 830 | 0.0448, 772* | 0.0408, 728* |
| tknn20 | IS | +0.0001 | -0.0014 | +0.00148 | 0.00162 | 0.0131 | 0 and 0 | 0.0135, 959 | 0.0128, 951 | 0.0127, 950 | 0.0134, 957 | 0.0130, 955 and 956 | 0.0128, 949 | 0.0128, 949 |

### Study B, D1_rho00, 200 rows, 10,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tknn5 | F20 | +0.0468 | +0.0543 | -0.00756 | 0.00074 | 0.0818 | 0 and 0 |
| tknn5 | P20 | +0.0385 | +0.0525 | -0.01403 | 0.00084 | 0.1056 | 0 and 0 |
| tknn5 | R20 | +0.0457 | +0.0542 | -0.00853 | 0.00069 | 0.0791 | 0 and 0 |
| tknn5 | T20 | +0.0353 | +0.0491 | -0.01374 | 0.00066 | 0.0805 | 0 and 0 |
| tknn5 | Tb20 | +0.0489 | +0.0488 | +0.00012 | 0.00061 | 0.0758 | 0 and 0 |
| tknn5 | N20 | +0.0489 | +0.0504 | -0.00150 | 0.00069 | 0.0822 | 0 and 0 |

### Study B, D1_rho00, 500 rows, 10,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tknn5 | F20 | +0.0491 | +0.0523 | -0.00314 | 0.00057 | 0.0572 | 0 and 0 |
| tknn5 | P20 | +0.0463 | +0.0518 | -0.00555 | 0.00064 | 0.0711 | 0 and 0 |
| tknn5 | R20 | +0.0489 | +0.0524 | -0.00351 | 0.00056 | 0.0570 | 0 and 0 |
| tknn5 | T20 | +0.0453 | +0.0508 | -0.00549 | 0.00048 | 0.0533 | 0 and 0 |
| tknn5 | Tb20 | +0.0497 | +0.0505 | -0.00074 | 0.00047 | 0.0525 | 0 and 0 |
| tknn5 | N20 | +0.0509 | +0.0509 | -0.00002 | 0.00049 | 0.0539 | 0 and 0 |

### Study B, D1_rho80, 200 rows, 10,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tknn5 | F20 | +0.0014 | +0.0245 | -0.02315 | 0.00081 | 0.0908 | 0 and 0 |
| tknn5 | P20 | -0.0085 | +0.0252 | -0.03365 | 0.00094 | 0.1159 | 0 and 0 |
| tknn5 | R20 | +0.0032 | +0.0264 | -0.02328 | 0.00076 | 0.0881 | 0 and 0 |
| tknn5 | T20 | -0.0126 | +0.0225 | -0.03505 | 0.00075 | 0.0898 | 0 and 0 |
| tknn5 | Tb20 | +0.0135 | +0.0224 | -0.00894 | 0.00068 | 0.0838 | 0 and 0 |
| tknn5 | N20 | +0.0193 | +0.0234 | -0.00412 | 0.00076 | 0.0907 | 0 and 0 |

### Study B, D1_rho80, 500 rows, 10,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tknn5 | F20 | +0.0149 | +0.0258 | -0.01097 | 0.00063 | 0.0623 | 0 and 0 |
| tknn5 | P20 | +0.0061 | +0.0271 | -0.02094 | 0.00072 | 0.0778 | 0 and 0 |
| tknn5 | R20 | +0.0158 | +0.0257 | -0.00983 | 0.00062 | 0.0618 | 0 and 0 |
| tknn5 | T20 | +0.0054 | +0.0247 | -0.01934 | 0.00053 | 0.0575 | 0 and 0 |
| tknn5 | Tb20 | +0.0210 | +0.0251 | -0.00407 | 0.00053 | 0.0580 | 0 and 0 |
| tknn5 | N20 | +0.0248 | +0.0242 | +0.00059 | 0.00055 | 0.0596 | 0 and 0 |

### Study B, D1_rho95, 200 rows, 10,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tknn5 | F20 | -0.0079 | +0.0072 | -0.01515 | 0.00082 | 0.0907 | 0 and 0 |
| tknn5 | P20 | -0.0091 | +0.0068 | -0.01588 | 0.00094 | 0.1184 | 0 and 0 |
| tknn5 | R20 | -0.0079 | +0.0072 | -0.01505 | 0.00076 | 0.0874 | 0 and 0 |
| tknn5 | T20 | -0.0090 | +0.0067 | -0.01570 | 0.00074 | 0.0888 | 0 and 0 |
| tknn5 | Tb20 | -0.0060 | +0.0066 | -0.01256 | 0.00068 | 0.0845 | 0 and 0 |
| tknn5 | N20 | -0.0038 | +0.0066 | -0.01037 | 0.00076 | 0.0908 | 0 and 0 |

### Study B, D1_rho95, 500 rows, 10,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tknn5 | F20 | -0.0042 | +0.0066 | -0.01082 | 0.00063 | 0.0639 | 0 and 0 |
| tknn5 | P20 | -0.0074 | +0.0061 | -0.01351 | 0.00070 | 0.0787 | 0 and 0 |
| tknn5 | R20 | -0.0035 | +0.0070 | -0.01053 | 0.00061 | 0.0623 | 0 and 0 |
| tknn5 | T20 | -0.0069 | +0.0060 | -0.01285 | 0.00052 | 0.0586 | 0 and 0 |
| tknn5 | Tb20 | -0.0025 | +0.0065 | -0.00900 | 0.00052 | 0.0586 | 0 and 0 |
| tknn5 | N20 | +0.0028 | +0.0067 | -0.00391 | 0.00053 | 0.0592 | 0 and 0 |

### Study B, D2, 200 rows, 10,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tknn5 | F20 | +0.0003 | +0.0243 | -0.02405 | 0.00083 | 0.0897 | 0 and 0 |
| tknn5 | P20 | -0.0114 | +0.0238 | -0.03526 | 0.00095 | 0.1156 | 0 and 0 |
| tknn5 | R20 | +0.0019 | +0.0237 | -0.02176 | 0.00077 | 0.0875 | 0 and 0 |
| tknn5 | T20 | -0.0143 | +0.0209 | -0.03517 | 0.00074 | 0.0898 | 0 and 0 |
| tknn5 | Tb20 | +0.0115 | +0.0203 | -0.00882 | 0.00068 | 0.0826 | 0 and 0 |
| tknn5 | N20 | +0.0178 | +0.0210 | -0.00318 | 0.00075 | 0.0884 | 0 and 0 |

### Study B, D2, 500 rows, 10,000 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tknn5 | F20 | +0.0145 | +0.0250 | -0.01051 | 0.00063 | 0.0624 | 0 and 0 |
| tknn5 | P20 | +0.0047 | +0.0247 | -0.02002 | 0.00071 | 0.0784 | 0 and 0 |
| tknn5 | R20 | +0.0150 | +0.0255 | -0.01058 | 0.00063 | 0.0623 | 0 and 0 |
| tknn5 | T20 | +0.0050 | +0.0238 | -0.01886 | 0.00053 | 0.0574 | 0 and 0 |
| tknn5 | Tb20 | +0.0205 | +0.0240 | -0.00352 | 0.00054 | 0.0580 | 0 and 0 |
| tknn5 | N20 | +0.0241 | +0.0242 | -0.00010 | 0.00055 | 0.0595 | 0 and 0 |

### Study F, D1_rho80, 500 rows, 500 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| forest | F5 | -0.0031 | -0.0020 | -0.00110 | 0.00169 | 0.0560 | 0 and 0 | 0.0515, 469 | 0.0520, 466 | 0.0521, 466 | 0.0531, 465 | 0.0517, 463* and 464 | 0.0518, 467 | 0.0515, 469 |
| forest | F10 | -0.0007 | +0.0002 | -0.00083 | 0.00159 | 0.0549 | 0 and 0 | 0.0496, 465 | 0.0505, 462* | 0.0506, 462* | 0.0519, 467 | 0.0504, 465 and 467 | 0.0504, 462* | 0.0495, 462* |
| forest | P10 | -0.0121 | -0.0099 | -0.00225 | 0.00177 | 0.0677 | 0 and 0 | 0.0647, 464* | 0.0642, 465 | 0.0642, 464* | 0.0651, 468 | 0.0626, 469 and 471 | 0.0639, 463* | 0.0631, 464* |
| forest | R10 | -0.0103 | -0.0067 | -0.00358 | 0.00130 | 0.0500 | 0 and 0 | 0.0461, 466 | 0.0461, 467 | 0.0461, 466 | 0.0465, 472 | 0.0453, 472 and 473 | 0.0459, 465 | 0.0454, 464* |
| forest | T10 | -0.0113 | -0.0093 | -0.00199 | 0.00118 | 0.0492 | 0 and 0 | 0.0457, 467 | 0.0455, 467 | 0.0455, 467 | 0.0457, 469 | 0.0446, 468 and 468 | 0.0454, 467 | 0.0449, 466 |
| forest | N10 | -0.0104 | -0.0091 | -0.00130 | 0.00132 | 0.0503 | 0 and 0 | 0.0460, 459* | 0.0459, 460* | 0.0459, 460* | 0.0462, 465 | 0.0452, 467 and 467 | 0.0458, 459* | 0.0453, 457* |

### Study F, D1_rho95, 500 rows, 500 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| forest | F5 | -0.0090 | -0.0074 | -0.00154 | 0.00164 | 0.0537 | 0 and 0 | 0.0516, 471 | 0.0518, 466 | 0.0519, 466 | 0.0519, 467 | 0.0507, 475 and 476 | 0.0516, 466 | 0.0515, 469 |
| forest | F10 | -0.0089 | -0.0066 | -0.00222 | 0.00151 | 0.0497 | 0 and 0 | 0.0499, 479 | 0.0504, 476 | 0.0505, 476 | 0.0510, 478 | 0.0496, 480 and 481 | 0.0502, 476 | 0.0497, 476 |
| forest | P10 | -0.0162 | -0.0157 | -0.00054 | 0.00177 | 0.0650 | 0 and 0 | 0.0654, 469 | 0.0646, 466 | 0.0647, 466 | 0.0649, 478 | 0.0625, 473 and 475 | 0.0641, 465 | 0.0638, 467 |
| forest | R10 | -0.0149 | -0.0145 | -0.00039 | 0.00124 | 0.0467 | 0 and 0 | 0.0464, 466 | 0.0464, 466 | 0.0464, 466 | 0.0466, 471 | 0.0455, 470 and 471 | 0.0461, 465 | 0.0457, 465 |
| forest | T10 | -0.0153 | -0.0140 | -0.00133 | 0.00121 | 0.0457 | 0 and 0 | 0.0462, 467 | 0.0460, 465 | 0.0461, 465 | 0.0461, 466 | 0.0450, 472 and 472 | 0.0458, 464* | 0.0454, 467 |
| forest | N10 | -0.0142 | -0.0144 | +0.00013 | 0.00124 | 0.0469 | 0 and 0 | 0.0464, 465 | 0.0463, 463* | 0.0463, 463* | 0.0464, 465 | 0.0452, 468 and 468 | 0.0461, 461* | 0.0457, 461* |

### Study F, D2, 500 rows, 500 replications

| Learner | Arm | Bias | Twin's bias | Leak | MCSE | SD | Failed fits | lag0 | default | prewhitened | cosine_t | fixed_b | nw94_pooled | nw94_per_fold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| forest | F5 | -0.0009 | +0.0007 | -0.00163 | 0.00163 | 0.0582 | 0 and 0 | 0.0514, 463* | 0.0519, 461* | 0.0520, 460* | 0.0527, 466 | 0.0508, 466 and 466 | 0.0517, 460* | 0.0514, 458* |
| forest | F10 | +0.0004 | +0.0025 | -0.00206 | 0.00151 | 0.0520 | 0 and 0 | 0.0495, 469 | 0.0502, 470 | 0.0503, 470 | 0.0510, 480 | 0.0491, 475 and 475 | 0.0500, 471 | 0.0492, 467 |
| forest | P10 | -0.0069 | -0.0067 | -0.00015 | 0.00179 | 0.0678 | 0 and 0 | 0.0648, 468 | 0.0642, 464* | 0.0643, 464* | 0.0649, 470 | 0.0620, 473 and 473 | 0.0638, 460* | 0.0636, 465 |
| forest | R10 | -0.0071 | -0.0067 | -0.00044 | 0.00133 | 0.0499 | 0 and 0 | 0.0459, 464* | 0.0457, 466 | 0.0458, 466 | 0.0457, 475 | 0.0441, 471 and 472 | 0.0455, 466 | 0.0451, 465 |
| forest | T10 | -0.0085 | -0.0078 | -0.00072 | 0.00123 | 0.0475 | 0 and 0 | 0.0456, 473 | 0.0454, 470 | 0.0454, 471 | 0.0455, 474 | 0.0439, 476 and 478 | 0.0452, 471 | 0.0449, 468 |
| forest | N10 | -0.0065 | -0.0065 | +0.00003 | 0.00135 | 0.0502 | 0 and 0 | 0.0458, 470 | 0.0457, 471 | 0.0457, 471 | 0.0457, 470 | 0.0441, 471 and 472 | 0.0455, 471 | 0.0451, 471 |

## Every pair of a two-sided arm and an arm with a buffer

The difference is the estimate without a buffer minus the one with it, on the same draws, and SD that of the arm without a buffer. The last two columns are description: the same differences of the squared error and of the coverage of the default interval.

| Learner | Design | Rows | Pair | Short block | Difference | MCSE | In SD | 4 MCSE in SD | Squared error (MCSE) | Coverage (MCSE) |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ridge | D0 | 200 | T10, Tb10 | no | -0.00008 | 0.00015 | -0.001 | 0.008 | -0.00003 (0.00002) | +0.006 (0.003) |
| ridge | D0 | 200 | T20, Tb20 | no | -0.00021 | 0.00018 | -0.003 | 0.010 | -0.00006 (0.00003) | -0.002 (0.003) |
| ridge | D0 | 200 | T10, N10 | no | -0.00025 | 0.00039 | -0.003 | 0.021 | -0.00016 (0.00006) | +0.006 (0.005) |
| ridge | D0 | 200 | T20, N20 | no | -0.00035 | 0.00025 | -0.005 | 0.014 | -0.00011 (0.00004) | -0.003 (0.003) |
| ridge | D0 | 500 | T10, Tb10 | no | -0.00004 | 0.00004 | -0.001 | 0.003 | +0.00001 (0.00000) | +0.001 (0.001) |
| ridge | D0 | 500 | T20, Tb20 | no | -0.00000 | 0.00004 | -0.000 | 0.004 | -0.00000 (0.00000) | +0.002 (0.001) |
| ridge | D0 | 500 | T10, N10 | no | -0.00017 | 0.00013 | -0.004 | 0.012 | -0.00003 (0.00001) | +0.000 (0.004) |
| ridge | D0 | 500 | T20, N20 | no | -0.00009 | 0.00008 | -0.002 | 0.008 | -0.00001 (0.00001) | +0.004 (0.002) |
| ridge | D0 | 1000 | T10, Tb10 | no | +0.00002 | 0.00001 | +0.001 | 0.002 | -0.00000 (0.00000) | -0.001 (0.002) |
| ridge | D0 | 1000 | T20, Tb20 | no | +0.00000 | 0.00001 | +0.000 | 0.002 | -0.00000 (0.00000) | +0.000 (0.001) |
| ridge | D0 | 1000 | T10, N10 | no | +0.00012 | 0.00007 | +0.004 | 0.008 | -0.00001 (0.00000) | +0.002 (0.003) |
| ridge | D0 | 1000 | T20, N20 | no | +0.00004 | 0.00004 | +0.001 | 0.005 | -0.00001 (0.00000) | +0.002 (0.003) |
| ridge | D1_rho00 | 200 | T10, Tb10 | no | -0.00097 | 0.00015 | -0.016 | 0.010 | -0.00006 (0.00002) | +0.002 (0.004) |
| ridge | D1_rho00 | 200 | T20, Tb20 | no | -0.00167 | 0.00017 | -0.027 | 0.011 | -0.00007 (0.00002) | +0.006 (0.003) |
| ridge | D1_rho00 | 200 | T10, N10 | no | -0.00190 | 0.00035 | -0.031 | 0.023 | -0.00017 (0.00004) | +0.009 (0.006) |
| ridge | D1_rho00 | 200 | T20, N20 | no | -0.00201 | 0.00023 | -0.033 | 0.015 | -0.00009 (0.00003) | +0.004 (0.003) |
| ridge | D1_rho00 | 500 | T10, Tb10 | no | -0.00022 | 0.00004 | -0.005 | 0.004 | -0.00000 (0.00000) | +0.000 (0.000) |
| ridge | D1_rho00 | 500 | T20, Tb20 | no | -0.00032 | 0.00004 | -0.008 | 0.004 | +0.00000 (0.00000) | +0.000 (0.001) |
| ridge | D1_rho00 | 500 | T10, N10 | no | -0.00083 | 0.00013 | -0.021 | 0.013 | -0.00003 (0.00001) | +0.000 (0.002) |
| ridge | D1_rho00 | 500 | T20, N20 | no | -0.00059 | 0.00008 | -0.015 | 0.008 | -0.00000 (0.00001) | +0.001 (0.002) |
| ridge | D1_rho00 | 1000 | T10, Tb10 | no | -0.00002 | 0.00001 | -0.001 | 0.002 | +0.00000 (0.00000) | +0.000 (0.000) |
| ridge | D1_rho00 | 1000 | T20, Tb20 | no | -0.00006 | 0.00001 | -0.002 | 0.002 | -0.00000 (0.00000) | -0.001 (0.001) |
| ridge | D1_rho00 | 1000 | T10, N10 | no | -0.00032 | 0.00007 | -0.011 | 0.009 | -0.00000 (0.00000) | -0.001 (0.003) |
| ridge | D1_rho00 | 1000 | T20, N20 | no | -0.00018 | 0.00004 | -0.006 | 0.005 | -0.00000 (0.00000) | -0.005 (0.003) |
| ridge | D1_rho80 | 200 | T10, Tb10 | no | -0.00188 | 0.00017 | -0.026 | 0.010 | -0.00006 (0.00003) | -0.004 (0.003) |
| ridge | D1_rho80 | 200 | T20, Tb20 | yes | -0.00307 | 0.00020 | -0.043 | 0.011 | -0.00008 (0.00003) | +0.003 (0.004) |
| ridge | D1_rho80 | 200 | T10, N10 | no | -0.00311 | 0.00039 | -0.043 | 0.022 | -0.00020 (0.00006) | -0.001 (0.005) |
| ridge | D1_rho80 | 200 | T20, N20 | yes | -0.00382 | 0.00027 | -0.054 | 0.015 | -0.00013 (0.00004) | +0.003 (0.004) |
| ridge | D1_rho80 | 500 | T10, Tb10 | no | -0.00027 | 0.00004 | -0.006 | 0.004 | -0.00000 (0.00000) | +0.001 (0.002) |
| ridge | D1_rho80 | 500 | T20, Tb20 | no | -0.00052 | 0.00004 | -0.012 | 0.004 | -0.00000 (0.00000) | +0.000 (0.002) |
| ridge | D1_rho80 | 500 | T10, N10 | no | -0.00070 | 0.00015 | -0.016 | 0.014 | -0.00004 (0.00001) | +0.006 (0.004) |
| ridge | D1_rho80 | 500 | T20, N20 | no | -0.00059 | 0.00009 | -0.013 | 0.008 | -0.00001 (0.00001) | +0.007 (0.004) |
| ridge | D1_rho80 | 1000 | T10, Tb10 | no | -0.00009 | 0.00001 | -0.003 | 0.002 | +0.00000 (0.00000) | +0.000 (0.000) |
| ridge | D1_rho80 | 1000 | T20, Tb20 | no | -0.00016 | 0.00002 | -0.005 | 0.002 | -0.00000 (0.00000) | +0.000 (0.001) |
| ridge | D1_rho80 | 1000 | T10, N10 | no | -0.00033 | 0.00008 | -0.011 | 0.010 | -0.00000 (0.00000) | +0.001 (0.002) |
| ridge | D1_rho80 | 1000 | T20, N20 | no | -0.00025 | 0.00005 | -0.008 | 0.006 | -0.00000 (0.00000) | +0.001 (0.002) |
| ridge | D1_rho95 | 200 | T10, Tb10 | yes | -0.00099 | 0.00016 | -0.014 | 0.009 | -0.00002 (0.00002) | +0.001 (0.002) |
| ridge | D1_rho95 | 200 | T20, Tb20 | yes | -0.00122 | 0.00018 | -0.017 | 0.010 | -0.00004 (0.00003) | +0.003 (0.003) |
| ridge | D1_rho95 | 200 | T10, N10 | yes | -0.00215 | 0.00039 | -0.029 | 0.022 | -0.00019 (0.00006) | +0.003 (0.004) |
| ridge | D1_rho95 | 200 | T20, N20 | yes | -0.00182 | 0.00025 | -0.025 | 0.014 | -0.00008 (0.00004) | +0.009 (0.004) |
| ridge | D1_rho95 | 500 | T10, Tb10 | yes | -0.00026 | 0.00004 | -0.006 | 0.004 | -0.00000 (0.00000) | +0.002 (0.001) |
| ridge | D1_rho95 | 500 | T20, Tb20 | yes | -0.00044 | 0.00004 | -0.010 | 0.004 | -0.00000 (0.00000) | +0.000 (0.000) |
| ridge | D1_rho95 | 500 | T10, N10 | yes | -0.00093 | 0.00015 | -0.021 | 0.013 | -0.00003 (0.00001) | +0.003 (0.004) |
| ridge | D1_rho95 | 500 | T20, N20 | yes | -0.00103 | 0.00009 | -0.023 | 0.008 | -0.00002 (0.00001) | +0.000 (0.002) |
| ridge | D1_rho95 | 1000 | T10, Tb10 | no | -0.00011 | 0.00001 | -0.004 | 0.002 | -0.00000 (0.00000) | -0.001 (0.002) |
| ridge | D1_rho95 | 1000 | T20, Tb20 | yes | -0.00017 | 0.00001 | -0.006 | 0.002 | -0.00000 (0.00000) | +0.001 (0.002) |
| ridge | D1_rho95 | 1000 | T10, N10 | no | -0.00033 | 0.00007 | -0.011 | 0.010 | -0.00001 (0.00000) | +0.000 (0.003) |
| ridge | D1_rho95 | 1000 | T20, N20 | yes | -0.00040 | 0.00004 | -0.013 | 0.006 | -0.00000 (0.00000) | -0.003 (0.003) |
| ridge | D2 | 200 | T10, Tb10 | no | -0.00166 | 0.00017 | -0.023 | 0.009 | +0.00001 (0.00003) | +0.002 (0.004) |
| ridge | D2 | 200 | T20, Tb20 | yes | -0.00278 | 0.00019 | -0.038 | 0.010 | -0.00001 (0.00003) | +0.003 (0.004) |
| ridge | D2 | 200 | T10, N10 | no | -0.00248 | 0.00039 | -0.034 | 0.021 | -0.00015 (0.00006) | +0.009 (0.005) |
| ridge | D2 | 200 | T20, N20 | yes | -0.00346 | 0.00027 | -0.047 | 0.015 | -0.00004 (0.00004) | +0.008 (0.005) |
| ridge | D2 | 500 | T10, Tb10 | no | -0.00032 | 0.00004 | -0.007 | 0.004 | -0.00000 (0.00000) | -0.001 (0.001) |
| ridge | D2 | 500 | T20, Tb20 | no | -0.00061 | 0.00004 | -0.014 | 0.004 | -0.00000 (0.00000) | -0.001 (0.002) |
| ridge | D2 | 500 | T10, N10 | no | -0.00080 | 0.00015 | -0.018 | 0.014 | -0.00003 (0.00001) | +0.004 (0.003) |
| ridge | D2 | 500 | T20, N20 | no | -0.00084 | 0.00009 | -0.019 | 0.008 | -0.00001 (0.00001) | +0.000 (0.002) |
| ridge | D2 | 1000 | T10, Tb10 | no | -0.00010 | 0.00001 | -0.003 | 0.002 | -0.00000 (0.00000) | +0.000 (0.001) |
| ridge | D2 | 1000 | T20, Tb20 | no | -0.00016 | 0.00001 | -0.005 | 0.002 | +0.00000 (0.00000) | +0.002 (0.001) |
| ridge | D2 | 1000 | T10, N10 | no | -0.00026 | 0.00007 | -0.008 | 0.009 | -0.00000 (0.00000) | -0.001 (0.003) |
| ridge | D2 | 1000 | T20, N20 | no | -0.00024 | 0.00004 | -0.008 | 0.005 | +0.00000 (0.00000) | +0.001 (0.002) |
| ridge | D3_rho80 | 200 | T10, Tb10 | no | +0.00056 | 0.00063 | +0.003 | 0.015 | -0.00226 (0.00024) | +0.009 (0.006) |
| ridge | D3_rho80 | 200 | T20, Tb20 | no | -0.00056 | 0.00065 | -0.003 | 0.016 | -0.00297 (0.00024) | +0.015 (0.005) |
| ridge | D3_rho80 | 200 | T10, N10 | no | +0.00098 | 0.00160 | +0.006 | 0.038 | -0.00617 (0.00062) | +0.042 (0.009) |
| ridge | D3_rho80 | 200 | T20, N20 | no | -0.00047 | 0.00096 | -0.003 | 0.023 | -0.00430 (0.00036) | +0.026 (0.007) |
| ridge | D3_rho80 | 500 | T10, Tb10 | no | +0.00010 | 0.00017 | +0.001 | 0.007 | -0.00017 (0.00004) | +0.003 (0.003) |
| ridge | D3_rho80 | 500 | T20, Tb20 | no | -0.00005 | 0.00019 | -0.001 | 0.007 | -0.00026 (0.00004) | +0.001 (0.004) |
| ridge | D3_rho80 | 500 | T10, N10 | no | +0.00005 | 0.00078 | +0.000 | 0.031 | -0.00095 (0.00017) | +0.006 (0.008) |
| ridge | D3_rho80 | 500 | T20, N20 | no | -0.00034 | 0.00045 | -0.003 | 0.018 | -0.00053 (0.00009) | +0.008 (0.006) |
| ridge | D3_rho80 | 1000 | T10, Tb10 | no | -0.00007 | 0.00007 | -0.001 | 0.004 | -0.00004 (0.00001) | +0.004 (0.002) |
| ridge | D3_rho80 | 1000 | T20, Tb20 | no | -0.00002 | 0.00007 | -0.000 | 0.004 | -0.00005 (0.00001) | +0.004 (0.003) |
| ridge | D3_rho80 | 1000 | T10, N10 | no | +0.00025 | 0.00038 | +0.004 | 0.021 | -0.00025 (0.00006) | +0.008 (0.007) |
| ridge | D3_rho80 | 1000 | T20, N20 | no | +0.00007 | 0.00023 | +0.001 | 0.013 | -0.00014 (0.00003) | +0.012 (0.005) |
| ridge | D3_rho95 | 200 | T10, Tb10 | no | -0.00048 | 0.00090 | -0.002 | 0.011 | -0.01013 (0.00073) | +0.023 (0.006) |
| ridge | D3_rho95 | 200 | T20, Tb20 | no | -0.00020 | 0.00089 | -0.001 | 0.012 | -0.01066 (0.00070) | +0.025 (0.006) |
| ridge | D3_rho95 | 200 | T10, N10 | no | -0.00201 | 0.00265 | -0.006 | 0.033 | -0.03480 (0.00225) | +0.068 (0.010) |
| ridge | D3_rho95 | 200 | T20, N20 | no | -0.00026 | 0.00141 | -0.001 | 0.019 | -0.01794 (0.00113) | +0.047 (0.008) |
| ridge | D3_rho95 | 500 | T10, Tb10 | no | +0.00028 | 0.00031 | +0.001 | 0.006 | -0.00158 (0.00015) | +0.004 (0.004) |
| ridge | D3_rho95 | 500 | T20, Tb20 | no | +0.00016 | 0.00029 | +0.001 | 0.006 | -0.00186 (0.00015) | +0.011 (0.004) |
| ridge | D3_rho95 | 500 | T10, N10 | no | +0.00094 | 0.00172 | +0.005 | 0.034 | -0.00962 (0.00080) | +0.067 (0.011) |
| ridge | D3_rho95 | 500 | T20, N20 | no | +0.00089 | 0.00082 | +0.005 | 0.017 | -0.00554 (0.00044) | +0.032 (0.007) |
| ridge | D3_rho95 | 1000 | T10, Tb10 | no | -0.00016 | 0.00014 | -0.001 | 0.004 | -0.00036 (0.00005) | +0.005 (0.004) |
| ridge | D3_rho95 | 1000 | T20, Tb20 | no | -0.00001 | 0.00013 | -0.000 | 0.004 | -0.00055 (0.00004) | +0.001 (0.002) |
| ridge | D3_rho95 | 1000 | T10, N10 | no | -0.00088 | 0.00111 | -0.006 | 0.029 | -0.00319 (0.00036) | +0.018 (0.009) |
| ridge | D3_rho95 | 1000 | T20, N20 | no | -0.00036 | 0.00059 | -0.002 | 0.016 | -0.00214 (0.00020) | +0.017 (0.007) |
| ridge | D4 | 200 | T10, Tb10 | no | -0.00013 | 0.00030 | -0.002 | 0.015 | -0.00011 (0.00006) | +0.003 (0.004) |
| ridge | D4 | 200 | T20, Tb20 | no | -0.00038 | 0.00035 | -0.005 | 0.017 | -0.00007 (0.00006) | +0.001 (0.005) |
| ridge | D4 | 200 | T10, N10 | no | -0.00055 | 0.00077 | -0.007 | 0.037 | -0.00070 (0.00015) | +0.018 (0.007) |
| ridge | D4 | 200 | T20, N20 | no | -0.00036 | 0.00049 | -0.004 | 0.024 | -0.00021 (0.00009) | +0.008 (0.006) |
| ridge | D4 | 500 | T10, Tb10 | no | -0.00013 | 0.00008 | -0.003 | 0.007 | -0.00001 (0.00001) | +0.002 (0.003) |
| ridge | D4 | 500 | T20, Tb20 | no | +0.00006 | 0.00008 | +0.001 | 0.007 | -0.00000 (0.00001) | +0.001 (0.003) |
| ridge | D4 | 500 | T10, N10 | no | -0.00014 | 0.00033 | -0.003 | 0.029 | -0.00014 (0.00004) | +0.014 (0.005) |
| ridge | D4 | 500 | T20, N20 | no | +0.00001 | 0.00019 | +0.000 | 0.016 | -0.00004 (0.00002) | +0.005 (0.004) |
| ridge | D4 | 1000 | T10, Tb10 | no | -0.00000 | 0.00003 | -0.000 | 0.004 | +0.00000 (0.00000) | +0.000 (0.001) |
| ridge | D4 | 1000 | T20, Tb20 | no | -0.00001 | 0.00003 | -0.000 | 0.004 | -0.00000 (0.00000) | +0.001 (0.002) |
| ridge | D4 | 1000 | T10, N10 | no | +0.00006 | 0.00016 | +0.002 | 0.019 | -0.00001 (0.00001) | -0.001 (0.003) |
| ridge | D4 | 1000 | T20, N20 | no | +0.00003 | 0.00009 | +0.001 | 0.012 | -0.00000 (0.00001) | +0.005 (0.003) |
| ridge | D5 | 200 | T10, Tb10 | no | -0.00044 | 0.00043 | -0.006 | 0.022 | -0.00121 (0.00009) | +0.014 (0.005) |
| ridge | D5 | 200 | T20, Tb20 | no | +0.00019 | 0.00044 | +0.003 | 0.024 | -0.00148 (0.00010) | +0.024 (0.005) |
| ridge | D5 | 200 | T10, N10 | no | -0.00123 | 0.00115 | -0.016 | 0.058 | -0.00404 (0.00032) | +0.055 (0.009) |
| ridge | D5 | 200 | T20, N20 | no | +0.00031 | 0.00065 | +0.004 | 0.036 | -0.00224 (0.00015) | +0.026 (0.006) |
| ridge | D5 | 500 | T10, Tb10 | no | +0.00003 | 0.00011 | +0.001 | 0.009 | -0.00014 (0.00001) | +0.006 (0.002) |
| ridge | D5 | 500 | T20, Tb20 | no | +0.00004 | 0.00012 | +0.001 | 0.010 | -0.00018 (0.00001) | +0.001 (0.003) |
| ridge | D5 | 500 | T10, N10 | no | +0.00024 | 0.00050 | +0.005 | 0.041 | -0.00071 (0.00006) | +0.038 (0.007) |
| ridge | D5 | 500 | T20, N20 | no | +0.00028 | 0.00029 | +0.006 | 0.025 | -0.00045 (0.00003) | +0.011 (0.005) |
| ridge | D5 | 1000 | T10, Tb10 | no | +0.00001 | 0.00005 | +0.000 | 0.006 | -0.00002 (0.00000) | +0.001 (0.003) |
| ridge | D5 | 1000 | T20, Tb20 | no | +0.00005 | 0.00005 | +0.001 | 0.006 | -0.00003 (0.00000) | +0.005 (0.002) |
| ridge | D5 | 1000 | T10, N10 | no | +0.00020 | 0.00027 | +0.006 | 0.032 | -0.00013 (0.00002) | +0.012 (0.005) |
| ridge | D5 | 1000 | T20, N20 | no | +0.00000 | 0.00015 | +0.000 | 0.018 | -0.00010 (0.00001) | +0.008 (0.004) |
| tknn5 | D0 | 200 | T10, Tb10 | no | -0.00003 | 0.00237 | -0.000 | 0.101 | -0.00008 (0.00041) | -0.001 (0.012) |
| tknn5 | D0 | 200 | T20, Tb20 | no | +0.00067 | 0.00222 | +0.007 | 0.097 | +0.00090 (0.00036) | -0.001 (0.012) |
| tknn5 | D0 | 200 | T10, N10 | no | -0.00289 | 0.00229 | -0.031 | 0.098 | -0.00022 (0.00040) | -0.001 (0.013) |
| tknn5 | D0 | 200 | T20, N20 | no | -0.00343 | 0.00236 | -0.038 | 0.103 | -0.00011 (0.00039) | +0.031 (0.013) |
| tknn5 | D0 | 500 | T10, Tb10 | no | +0.00063 | 0.00205 | +0.010 | 0.125 | +0.00028 (0.00022) | -0.002 (0.014) |
| tknn5 | D0 | 500 | T20, Tb20 | no | -0.00171 | 0.00158 | -0.030 | 0.111 | -0.00009 (0.00016) | +0.039 (0.012) |
| tknn5 | D0 | 500 | T10, N10 | no | -0.00021 | 0.00152 | -0.003 | 0.093 | -0.00008 (0.00020) | +0.016 (0.013) |
| tknn5 | D0 | 500 | T20, N20 | no | +0.00109 | 0.00135 | +0.019 | 0.095 | -0.00026 (0.00015) | +0.040 (0.012) |
| tknn5 | D0 | 1000 | T10, Tb10 | no | +0.00265 | 0.00196 | +0.050 | 0.148 | +0.00009 (0.00016) | +0.009 (0.017) |
| tknn5 | D0 | 1000 | T20, Tb20 | no | +0.00151 | 0.00139 | +0.034 | 0.124 | +0.00000 (0.00011) | +0.017 (0.015) |
| tknn5 | D0 | 1000 | T10, N10 | no | +0.00040 | 0.00110 | +0.008 | 0.083 | -0.00027 (0.00012) | +0.027 (0.013) |
| tknn5 | D0 | 1000 | T20, N20 | no | +0.00100 | 0.00093 | +0.022 | 0.083 | -0.00005 (0.00008) | +0.003 (0.012) |
| tknn5 | D1_rho00 | 200 | T10, Tb10 | no | -0.00698 | 0.00222 | -0.087 | 0.111 | -0.00090 (0.00039) | +0.022 (0.013) |
| tknn5 | D1_rho00 | 200 | T20, Tb20 | no | -0.01314 | 0.00202 | -0.166 | 0.102 | -0.00011 (0.00032) | +0.011 (0.012) |
| tknn5 | D1_rho00 | 200 | T10, N10 | no | -0.00835 | 0.00208 | -0.104 | 0.103 | -0.00102 (0.00038) | +0.030 (0.013) |
| tknn5 | D1_rho00 | 200 | T20, N20 | no | -0.01261 | 0.00220 | -0.159 | 0.111 | -0.00104 (0.00037) | +0.032 (0.013) |
| tknn5 | D1_rho00 | 500 | T10, Tb10 | no | -0.00378 | 0.00186 | -0.064 | 0.127 | -0.00033 (0.00028) | +0.009 (0.017) |
| tknn5 | D1_rho00 | 500 | T20, Tb20 | no | -0.00536 | 0.00145 | -0.103 | 0.112 | -0.00062 (0.00021) | +0.041 (0.015) |
| tknn5 | D1_rho00 | 500 | T10, N10 | no | -0.00458 | 0.00134 | -0.078 | 0.092 | -0.00068 (0.00021) | +0.021 (0.014) |
| tknn5 | D1_rho00 | 500 | T20, N20 | no | -0.00605 | 0.00125 | -0.116 | 0.096 | -0.00071 (0.00018) | +0.052 (0.014) |
| tknn5 | D1_rho00 | 1000 | T10, Tb10 | no | +0.00120 | 0.00171 | +0.025 | 0.142 | +0.00012 (0.00024) | -0.004 (0.020) |
| tknn5 | D1_rho00 | 1000 | T20, Tb20 | no | -0.00194 | 0.00125 | -0.047 | 0.122 | -0.00022 (0.00016) | +0.027 (0.017) |
| tknn5 | D1_rho00 | 1000 | T10, N10 | no | -0.00068 | 0.00108 | -0.014 | 0.089 | -0.00026 (0.00017) | +0.010 (0.016) |
| tknn5 | D1_rho00 | 1000 | T20, N20 | no | -0.00164 | 0.00084 | -0.040 | 0.082 | -0.00035 (0.00011) | +0.023 (0.014) |
| tknn5 | D1_rho80 | 200 | T10, Tb10 | no | -0.01268 | 0.00234 | -0.145 | 0.107 | -0.00070 (0.00040) | +0.025 (0.013) |
| tknn5 | D1_rho80 | 200 | T20, Tb20 | yes | -0.02483 | 0.00226 | -0.284 | 0.103 | +0.00088 (0.00037) | -0.012 (0.012) |
| tknn5 | D1_rho80 | 200 | T10, N10 | no | -0.02372 | 0.00237 | -0.272 | 0.109 | -0.00180 (0.00044) | +0.030 (0.013) |
| tknn5 | D1_rho80 | 200 | T20, N20 | yes | -0.02898 | 0.00243 | -0.331 | 0.111 | -0.00093 (0.00042) | +0.017 (0.013) |
| tknn5 | D1_rho80 | 500 | T10, Tb10 | no | -0.00608 | 0.00208 | -0.094 | 0.128 | -0.00053 (0.00028) | +0.035 (0.016) |
| tknn5 | D1_rho80 | 500 | T20, Tb20 | no | -0.01550 | 0.00154 | -0.268 | 0.106 | -0.00052 (0.00019) | +0.046 (0.013) |
| tknn5 | D1_rho80 | 500 | T10, N10 | no | -0.00575 | 0.00150 | -0.089 | 0.092 | -0.00057 (0.00020) | +0.038 (0.013) |
| tknn5 | D1_rho80 | 500 | T20, N20 | no | -0.01819 | 0.00138 | -0.315 | 0.095 | -0.00064 (0.00017) | +0.058 (0.013) |
| tknn5 | D1_rho80 | 1000 | T10, Tb10 | no | -0.00342 | 0.00193 | -0.064 | 0.144 | -0.00026 (0.00020) | +0.031 (0.018) |
| tknn5 | D1_rho80 | 1000 | T20, Tb20 | no | -0.00831 | 0.00143 | -0.184 | 0.126 | -0.00038 (0.00013) | +0.025 (0.016) |
| tknn5 | D1_rho80 | 1000 | T10, N10 | no | -0.00288 | 0.00123 | -0.054 | 0.091 | -0.00041 (0.00014) | +0.042 (0.015) |
| tknn5 | D1_rho80 | 1000 | T20, N20 | no | -0.00962 | 0.00101 | -0.213 | 0.090 | -0.00036 (0.00009) | +0.038 (0.013) |
| tknn5 | D1_rho95 | 200 | T10, Tb10 | yes | -0.00341 | 0.00240 | -0.037 | 0.105 | -0.00008 (0.00039) | +0.001 (0.013) |
| tknn5 | D1_rho95 | 200 | T20, Tb20 | yes | -0.00212 | 0.00231 | -0.023 | 0.102 | +0.00053 (0.00037) | +0.011 (0.012) |
| tknn5 | D1_rho95 | 200 | T10, N10 | yes | -0.00605 | 0.00220 | -0.066 | 0.096 | -0.00070 (0.00039) | +0.005 (0.013) |
| tknn5 | D1_rho95 | 200 | T20, N20 | yes | -0.00541 | 0.00242 | -0.060 | 0.107 | +0.00021 (0.00038) | +0.031 (0.013) |
| tknn5 | D1_rho95 | 500 | T10, Tb10 | yes | -0.00398 | 0.00206 | -0.062 | 0.129 | -0.00022 (0.00024) | +0.029 (0.015) |
| tknn5 | D1_rho95 | 500 | T20, Tb20 | yes | -0.00570 | 0.00160 | -0.098 | 0.111 | -0.00004 (0.00018) | +0.014 (0.013) |
| tknn5 | D1_rho95 | 500 | T10, N10 | yes | -0.00861 | 0.00151 | -0.134 | 0.094 | -0.00046 (0.00019) | +0.027 (0.012) |
| tknn5 | D1_rho95 | 500 | T20, N20 | yes | -0.01137 | 0.00134 | -0.196 | 0.092 | -0.00003 (0.00015) | +0.023 (0.012) |
| tknn5 | D1_rho95 | 1000 | T10, Tb10 | no | +0.00079 | 0.00188 | +0.016 | 0.149 | -0.00024 (0.00017) | +0.024 (0.017) |
| tknn5 | D1_rho95 | 1000 | T20, Tb20 | yes | -0.00256 | 0.00139 | -0.060 | 0.129 | -0.00018 (0.00011) | +0.019 (0.014) |
| tknn5 | D1_rho95 | 1000 | T10, N10 | no | -0.00532 | 0.00119 | -0.105 | 0.094 | -0.00041 (0.00013) | +0.039 (0.014) |
| tknn5 | D1_rho95 | 1000 | T20, N20 | yes | -0.00958 | 0.00097 | -0.223 | 0.090 | -0.00006 (0.00009) | +0.008 (0.012) |
| tknn5 | D2 | 200 | T10, Tb10 | no | -0.01752 | 0.00235 | -0.183 | 0.098 | +0.00001 (0.00040) | +0.008 (0.013) |
| tknn5 | D2 | 200 | T20, Tb20 | yes | -0.02564 | 0.00222 | -0.277 | 0.096 | +0.00098 (0.00039) | -0.008 (0.013) |
| tknn5 | D2 | 200 | T10, N10 | no | -0.02364 | 0.00238 | -0.246 | 0.099 | -0.00019 (0.00045) | +0.021 (0.013) |
| tknn5 | D2 | 200 | T20, N20 | yes | -0.03223 | 0.00241 | -0.349 | 0.104 | +0.00004 (0.00042) | +0.017 (0.014) |
| tknn5 | D2 | 500 | T10, Tb10 | no | -0.00703 | 0.00200 | -0.110 | 0.126 | -0.00029 (0.00024) | +0.020 (0.016) |
| tknn5 | D2 | 500 | T20, Tb20 | no | -0.01576 | 0.00159 | -0.273 | 0.110 | -0.00045 (0.00018) | +0.033 (0.013) |
| tknn5 | D2 | 500 | T10, N10 | no | -0.00856 | 0.00154 | -0.135 | 0.097 | -0.00077 (0.00021) | +0.020 (0.014) |
| tknn5 | D2 | 500 | T20, N20 | no | -0.02122 | 0.00145 | -0.367 | 0.101 | -0.00090 (0.00019) | +0.065 (0.014) |
| tknn5 | D2 | 1000 | T10, Tb10 | no | -0.00427 | 0.00192 | -0.079 | 0.143 | -0.00022 (0.00020) | +0.021 (0.018) |
| tknn5 | D2 | 1000 | T20, Tb20 | no | -0.00950 | 0.00141 | -0.218 | 0.129 | -0.00052 (0.00012) | +0.060 (0.014) |
| tknn5 | D2 | 1000 | T10, N10 | no | -0.00373 | 0.00121 | -0.069 | 0.090 | -0.00040 (0.00015) | +0.032 (0.015) |
| tknn5 | D2 | 1000 | T20, N20 | no | -0.01083 | 0.00097 | -0.248 | 0.089 | -0.00058 (0.00010) | +0.068 (0.013) |
| tknn5 | D3_rho80 | 200 | T10, Tb10 | no | +0.00024 | 0.00546 | +0.001 | 0.109 | -0.01524 (0.00231) | +0.091 (0.017) |
| tknn5 | D3_rho80 | 200 | T20, Tb20 | no | -0.00773 | 0.00565 | -0.044 | 0.128 | -0.00371 (0.00178) | +0.016 (0.018) |
| tknn5 | D3_rho80 | 200 | T10, N10 | no | +0.00220 | 0.00815 | +0.011 | 0.163 | -0.02431 (0.00308) | +0.142 (0.020) |
| tknn5 | D3_rho80 | 200 | T20, N20 | no | -0.01168 | 0.00689 | -0.066 | 0.157 | -0.01735 (0.00242) | +0.097 (0.019) |
| tknn5 | D3_rho80 | 500 | T10, Tb10 | no | -0.00167 | 0.00513 | -0.011 | 0.141 | -0.00779 (0.00146) | +0.091 (0.019) |
| tknn5 | D3_rho80 | 500 | T20, Tb20 | no | +0.00006 | 0.00389 | +0.000 | 0.125 | -0.00795 (0.00104) | +0.094 (0.016) |
| tknn5 | D3_rho80 | 500 | T10, N10 | no | -0.00084 | 0.00518 | -0.006 | 0.143 | -0.01152 (0.00154) | +0.105 (0.018) |
| tknn5 | D3_rho80 | 500 | T20, N20 | no | -0.00042 | 0.00512 | -0.003 | 0.165 | -0.00790 (0.00114) | +0.098 (0.018) |
| tknn5 | D3_rho80 | 1000 | T10, Tb10 | no | +0.00115 | 0.00488 | +0.009 | 0.153 | -0.00301 (0.00107) | +0.077 (0.020) |
| tknn5 | D3_rho80 | 1000 | T20, Tb20 | no | +0.00194 | 0.00356 | +0.019 | 0.138 | -0.00385 (0.00071) | +0.095 (0.017) |
| tknn5 | D3_rho80 | 1000 | T10, N10 | no | -0.00478 | 0.00382 | -0.038 | 0.120 | -0.00612 (0.00097) | +0.125 (0.018) |
| tknn5 | D3_rho80 | 1000 | T20, N20 | no | -0.00021 | 0.00327 | -0.002 | 0.127 | -0.00445 (0.00069) | +0.072 (0.017) |
| tknn5 | D3_rho95 | 200 | T10, Tb10 | no | -0.00671 | 0.00572 | -0.028 | 0.094 | -0.02613 (0.00314) | +0.106 (0.016) |
| tknn5 | D3_rho95 | 200 | T20, Tb20 | no | -0.00700 | 0.00621 | -0.033 | 0.119 | +0.00082 (0.00225) | -0.021 (0.018) |
| tknn5 | D3_rho95 | 200 | T10, N10 | no | +0.00129 | 0.01056 | +0.005 | 0.174 | -0.06375 (0.00646) | +0.158 (0.021) |
| tknn5 | D3_rho95 | 200 | T20, N20 | no | -0.01124 | 0.00794 | -0.054 | 0.152 | -0.02279 (0.00335) | +0.080 (0.020) |
| tknn5 | D3_rho95 | 500 | T10, Tb10 | no | +0.00123 | 0.00559 | +0.006 | 0.112 | -0.02117 (0.00248) | +0.133 (0.017) |
| tknn5 | D3_rho95 | 500 | T20, Tb20 | no | +0.00290 | 0.00408 | +0.019 | 0.105 | -0.01383 (0.00146) | +0.102 (0.016) |
| tknn5 | D3_rho95 | 500 | T10, N10 | no | +0.00803 | 0.00843 | +0.040 | 0.169 | -0.03850 (0.00382) | +0.169 (0.021) |
| tknn5 | D3_rho95 | 500 | T20, N20 | no | +0.00027 | 0.00733 | +0.002 | 0.188 | -0.02906 (0.00260) | +0.160 (0.019) |
| tknn5 | D3_rho95 | 1000 | T10, Tb10 | no | -0.00839 | 0.00551 | -0.048 | 0.125 | -0.00571 (0.00187) | +0.038 (0.020) |
| tknn5 | D3_rho95 | 1000 | T20, Tb20 | no | -0.00881 | 0.00424 | -0.066 | 0.127 | -0.01224 (0.00120) | +0.165 (0.017) |
| tknn5 | D3_rho95 | 1000 | T10, N10 | no | -0.00639 | 0.00667 | -0.036 | 0.152 | -0.02434 (0.00261) | +0.144 (0.020) |
| tknn5 | D3_rho95 | 1000 | T20, N20 | no | +0.00502 | 0.00593 | +0.038 | 0.178 | -0.02129 (0.00183) | +0.214 (0.019) |
| tknn5 | D4 | 200 | T10, Tb10 | no | -0.00462 | 0.00358 | -0.037 | 0.116 | +0.00201 (0.00088) | +0.034 (0.016) |
| tknn5 | D4 | 200 | T20, Tb20 | no | -0.00220 | 0.00379 | -0.016 | 0.113 | +0.00670 (0.00098) | +0.001 (0.015) |
| tknn5 | D4 | 200 | T10, N10 | no | -0.00654 | 0.00386 | -0.053 | 0.125 | -0.00005 (0.00096) | +0.062 (0.017) |
| tknn5 | D4 | 200 | T20, N20 | no | -0.00487 | 0.00434 | -0.036 | 0.130 | +0.00458 (0.00106) | +0.071 (0.017) |
| tknn5 | D4 | 500 | T10, Tb10 | no | -0.00125 | 0.00280 | -0.016 | 0.142 | -0.00046 (0.00043) | +0.026 (0.018) |
| tknn5 | D4 | 500 | T20, Tb20 | no | +0.00190 | 0.00226 | +0.026 | 0.122 | +0.00013 (0.00030) | +0.043 (0.016) |
| tknn5 | D4 | 500 | T10, N10 | no | +0.00102 | 0.00228 | +0.013 | 0.116 | -0.00105 (0.00038) | +0.056 (0.017) |
| tknn5 | D4 | 500 | T20, N20 | no | +0.00032 | 0.00235 | +0.004 | 0.127 | -0.00006 (0.00030) | +0.062 (0.016) |
| tknn5 | D4 | 1000 | T10, Tb10 | no | +0.00264 | 0.00269 | +0.038 | 0.157 | -0.00010 (0.00036) | +0.034 (0.020) |
| tknn5 | D4 | 1000 | T20, Tb20 | no | -0.00014 | 0.00202 | -0.002 | 0.144 | -0.00012 (0.00020) | +0.017 (0.018) |
| tknn5 | D4 | 1000 | T10, N10 | no | -0.00074 | 0.00187 | -0.011 | 0.109 | -0.00057 (0.00029) | +0.065 (0.017) |
| tknn5 | D4 | 1000 | T20, N20 | no | -0.00073 | 0.00153 | -0.013 | 0.110 | -0.00047 (0.00016) | +0.042 (0.016) |
| tknn5 | D5 | 200 | T10, Tb10 | no | +0.00369 | 0.00329 | +0.042 | 0.150 | -0.00658 (0.00070) | +0.032 (0.016) |
| tknn5 | D5 | 200 | T20, Tb20 | no | +0.00462 | 0.00246 | +0.074 | 0.156 | -0.00233 (0.00032) | -0.046 (0.015) |
| tknn5 | D5 | 200 | T10, N10 | no | -0.00795 | 0.00481 | -0.091 | 0.220 | -0.01736 (0.00119) | +0.079 (0.018) |
| tknn5 | D5 | 200 | T20, N20 | no | +0.00609 | 0.00326 | +0.097 | 0.208 | -0.00781 (0.00057) | +0.053 (0.017) |
| tknn5 | D5 | 500 | T10, Tb10 | no | -0.00248 | 0.00364 | -0.029 | 0.172 | -0.00462 (0.00065) | +0.049 (0.018) |
| tknn5 | D5 | 500 | T20, Tb20 | no | +0.00057 | 0.00243 | +0.010 | 0.165 | -0.00319 (0.00033) | +0.033 (0.016) |
| tknn5 | D5 | 500 | T10, N10 | no | -0.00061 | 0.00405 | -0.007 | 0.191 | -0.01158 (0.00091) | +0.096 (0.019) |
| tknn5 | D5 | 500 | T20, N20 | no | -0.00477 | 0.00312 | -0.081 | 0.212 | -0.00673 (0.00049) | +0.042 (0.017) |
| tknn5 | D5 | 1000 | T10, Tb10 | no | +0.00232 | 0.00384 | +0.026 | 0.171 | -0.00236 (0.00059) | +0.021 (0.020) |
| tknn5 | D5 | 1000 | T20, Tb20 | no | +0.00414 | 0.00251 | +0.073 | 0.177 | -0.00283 (0.00032) | +0.071 (0.017) |
| tknn5 | D5 | 1000 | T10, N10 | no | -0.00491 | 0.00364 | -0.055 | 0.162 | -0.00723 (0.00072) | +0.088 (0.020) |
| tknn5 | D5 | 1000 | T20, N20 | no | +0.00596 | 0.00291 | +0.105 | 0.204 | -0.00683 (0.00046) | +0.111 (0.017) |
| tknn20 | D0 | 200 | T10, Tb10 | no | -0.00025 | 0.00096 | -0.003 | 0.047 | +0.00003 (0.00015) | -0.007 (0.008) |
| tknn20 | D0 | 200 | T20, Tb20 | no | -0.00260 | 0.00109 | -0.033 | 0.055 | -0.00019 (0.00018) | +0.004 (0.009) |
| tknn20 | D0 | 200 | T10, N10 | no | -0.00106 | 0.00145 | -0.013 | 0.071 | -0.00007 (0.00024) | -0.001 (0.009) |
| tknn20 | D0 | 200 | T20, N20 | no | -0.00387 | 0.00133 | -0.049 | 0.068 | -0.00058 (0.00022) | +0.005 (0.009) |
| tknn20 | D0 | 500 | T10, Tb10 | no | +0.00005 | 0.00060 | +0.001 | 0.049 | +0.00009 (0.00006) | -0.004 (0.008) |
| tknn20 | D0 | 500 | T20, Tb20 | no | +0.00005 | 0.00060 | +0.001 | 0.051 | +0.00004 (0.00006) | +0.001 (0.007) |
| tknn20 | D0 | 500 | T10, N10 | no | +0.00035 | 0.00085 | +0.007 | 0.070 | -0.00005 (0.00009) | +0.013 (0.009) |
| tknn20 | D0 | 500 | T20, N20 | no | +0.00053 | 0.00090 | +0.011 | 0.076 | -0.00009 (0.00009) | +0.000 (0.009) |
| tknn20 | D0 | 1000 | T10, Tb10 | no | +0.00001 | 0.00051 | +0.000 | 0.057 | +0.00001 (0.00003) | -0.001 (0.008) |
| tknn20 | D0 | 1000 | T20, Tb20 | no | +0.00001 | 0.00045 | +0.000 | 0.052 | -0.00003 (0.00003) | +0.007 (0.008) |
| tknn20 | D0 | 1000 | T10, N10 | no | +0.00006 | 0.00057 | +0.002 | 0.064 | -0.00002 (0.00004) | -0.009 (0.008) |
| tknn20 | D0 | 1000 | T20, N20 | no | -0.00071 | 0.00058 | -0.020 | 0.067 | -0.00002 (0.00004) | +0.003 (0.009) |
| tknn20 | D1_rho00 | 200 | T10, Tb10 | no | -0.00218 | 0.00087 | -0.032 | 0.050 | +0.00010 (0.00012) | +0.000 (0.007) |
| tknn20 | D1_rho00 | 200 | T20, Tb20 | no | -0.00524 | 0.00103 | -0.079 | 0.062 | -0.00033 (0.00014) | +0.007 (0.008) |
| tknn20 | D1_rho00 | 200 | T10, N10 | no | -0.00382 | 0.00139 | -0.055 | 0.081 | -0.00014 (0.00020) | +0.004 (0.009) |
| tknn20 | D1_rho00 | 200 | T20, N20 | no | -0.00509 | 0.00125 | -0.076 | 0.075 | -0.00046 (0.00018) | +0.012 (0.009) |
| tknn20 | D1_rho00 | 500 | T10, Tb10 | no | -0.00086 | 0.00054 | -0.019 | 0.048 | +0.00005 (0.00006) | +0.002 (0.008) |
| tknn20 | D1_rho00 | 500 | T20, Tb20 | no | -0.00203 | 0.00058 | -0.045 | 0.051 | +0.00003 (0.00006) | +0.002 (0.008) |
| tknn20 | D1_rho00 | 500 | T10, N10 | no | -0.00085 | 0.00082 | -0.019 | 0.072 | +0.00007 (0.00008) | +0.006 (0.010) |
| tknn20 | D1_rho00 | 500 | T20, N20 | no | -0.00318 | 0.00084 | -0.070 | 0.074 | -0.00001 (0.00008) | +0.002 (0.010) |
| tknn20 | D1_rho00 | 1000 | T10, Tb10 | no | -0.00013 | 0.00050 | -0.004 | 0.063 | -0.00007 (0.00004) | +0.012 (0.009) |
| tknn20 | D1_rho00 | 1000 | T20, Tb20 | no | -0.00053 | 0.00042 | -0.017 | 0.053 | -0.00002 (0.00003) | -0.006 (0.009) |
| tknn20 | D1_rho00 | 1000 | T10, N10 | no | +0.00040 | 0.00052 | +0.013 | 0.065 | -0.00005 (0.00004) | -0.002 (0.010) |
| tknn20 | D1_rho00 | 1000 | T20, N20 | no | -0.00007 | 0.00055 | -0.002 | 0.069 | +0.00000 (0.00004) | -0.004 (0.010) |
| tknn20 | D1_rho80 | 200 | T10, Tb10 | no | -0.00885 | 0.00096 | -0.113 | 0.049 | -0.00014 (0.00016) | +0.003 (0.008) |
| tknn20 | D1_rho80 | 200 | T20, Tb20 | yes | -0.01309 | 0.00115 | -0.175 | 0.062 | -0.00051 (0.00019) | +0.011 (0.009) |
| tknn20 | D1_rho80 | 200 | T10, N10 | no | -0.01124 | 0.00148 | -0.143 | 0.075 | -0.00030 (0.00023) | +0.000 (0.009) |
| tknn20 | D1_rho80 | 200 | T20, N20 | yes | -0.01717 | 0.00140 | -0.229 | 0.075 | -0.00086 (0.00024) | +0.006 (0.010) |
| tknn20 | D1_rho80 | 500 | T10, Tb10 | no | -0.00233 | 0.00061 | -0.046 | 0.048 | -0.00003 (0.00007) | +0.003 (0.007) |
| tknn20 | D1_rho80 | 500 | T20, Tb20 | no | -0.00576 | 0.00066 | -0.116 | 0.053 | -0.00006 (0.00007) | +0.008 (0.008) |
| tknn20 | D1_rho80 | 500 | T10, N10 | no | -0.00233 | 0.00089 | -0.046 | 0.071 | -0.00014 (0.00010) | +0.007 (0.009) |
| tknn20 | D1_rho80 | 500 | T20, N20 | no | -0.00736 | 0.00098 | -0.149 | 0.079 | -0.00013 (0.00010) | +0.009 (0.009) |
| tknn20 | D1_rho80 | 1000 | T10, Tb10 | no | -0.00210 | 0.00056 | -0.060 | 0.063 | -0.00010 (0.00004) | +0.001 (0.010) |
| tknn20 | D1_rho80 | 1000 | T20, Tb20 | no | -0.00441 | 0.00048 | -0.126 | 0.055 | -0.00015 (0.00004) | +0.023 (0.009) |
| tknn20 | D1_rho80 | 1000 | T10, N10 | no | -0.00175 | 0.00062 | -0.050 | 0.071 | -0.00017 (0.00005) | +0.023 (0.010) |
| tknn20 | D1_rho80 | 1000 | T20, N20 | no | -0.00425 | 0.00067 | -0.121 | 0.076 | -0.00009 (0.00005) | +0.023 (0.010) |
| tknn20 | D1_rho95 | 200 | T10, Tb10 | yes | -0.00284 | 0.00098 | -0.036 | 0.049 | +0.00002 (0.00015) | -0.003 (0.008) |
| tknn20 | D1_rho95 | 200 | T20, Tb20 | yes | -0.00314 | 0.00113 | -0.041 | 0.059 | -0.00015 (0.00017) | +0.004 (0.008) |
| tknn20 | D1_rho95 | 200 | T10, N10 | yes | -0.00594 | 0.00142 | -0.074 | 0.071 | +0.00013 (0.00022) | -0.010 (0.009) |
| tknn20 | D1_rho95 | 200 | T20, N20 | yes | -0.00530 | 0.00136 | -0.069 | 0.071 | -0.00054 (0.00021) | +0.021 (0.009) |
| tknn20 | D1_rho95 | 500 | T10, Tb10 | yes | -0.00172 | 0.00060 | -0.035 | 0.048 | +0.00002 (0.00006) | +0.001 (0.008) |
| tknn20 | D1_rho95 | 500 | T20, Tb20 | yes | -0.00378 | 0.00063 | -0.076 | 0.051 | +0.00012 (0.00006) | +0.002 (0.008) |
| tknn20 | D1_rho95 | 500 | T10, N10 | yes | -0.00755 | 0.00091 | -0.152 | 0.074 | -0.00020 (0.00009) | +0.009 (0.010) |
| tknn20 | D1_rho95 | 500 | T20, N20 | yes | -0.00878 | 0.00087 | -0.177 | 0.071 | -0.00001 (0.00009) | +0.014 (0.010) |
| tknn20 | D1_rho95 | 1000 | T10, Tb10 | no | -0.00160 | 0.00052 | -0.047 | 0.061 | -0.00001 (0.00004) | +0.000 (0.008) |
| tknn20 | D1_rho95 | 1000 | T20, Tb20 | yes | -0.00289 | 0.00047 | -0.086 | 0.056 | -0.00001 (0.00003) | +0.001 (0.007) |
| tknn20 | D1_rho95 | 1000 | T10, N10 | no | -0.00475 | 0.00062 | -0.138 | 0.072 | -0.00007 (0.00004) | -0.001 (0.009) |
| tknn20 | D1_rho95 | 1000 | T20, N20 | yes | -0.00718 | 0.00062 | -0.215 | 0.074 | -0.00005 (0.00004) | +0.004 (0.009) |
| tknn20 | D2 | 200 | T10, Tb10 | no | -0.00714 | 0.00097 | -0.087 | 0.048 | +0.00027 (0.00016) | -0.004 (0.008) |
| tknn20 | D2 | 200 | T20, Tb20 | yes | -0.01319 | 0.00116 | -0.164 | 0.058 | +0.00008 (0.00018) | +0.003 (0.010) |
| tknn20 | D2 | 200 | T10, N10 | no | -0.00961 | 0.00155 | -0.118 | 0.076 | -0.00017 (0.00026) | +0.002 (0.011) |
| tknn20 | D2 | 200 | T20, N20 | yes | -0.01605 | 0.00145 | -0.200 | 0.072 | -0.00008 (0.00023) | +0.005 (0.010) |
| tknn20 | D2 | 500 | T10, Tb10 | no | -0.00331 | 0.00060 | -0.067 | 0.049 | -0.00010 (0.00006) | +0.016 (0.008) |
| tknn20 | D2 | 500 | T20, Tb20 | no | -0.00664 | 0.00065 | -0.135 | 0.053 | -0.00002 (0.00007) | -0.001 (0.009) |
| tknn20 | D2 | 500 | T10, N10 | no | -0.00448 | 0.00093 | -0.091 | 0.076 | -0.00036 (0.00009) | +0.027 (0.010) |
| tknn20 | D2 | 500 | T20, N20 | no | -0.00941 | 0.00100 | -0.191 | 0.081 | -0.00032 (0.00010) | +0.021 (0.011) |
| tknn20 | D2 | 1000 | T10, Tb10 | no | -0.00191 | 0.00056 | -0.052 | 0.061 | -0.00006 (0.00005) | +0.015 (0.009) |
| tknn20 | D2 | 1000 | T20, Tb20 | no | -0.00359 | 0.00049 | -0.103 | 0.056 | -0.00014 (0.00004) | +0.023 (0.009) |
| tknn20 | D2 | 1000 | T10, N10 | no | -0.00174 | 0.00061 | -0.048 | 0.067 | -0.00015 (0.00005) | +0.028 (0.009) |
| tknn20 | D2 | 1000 | T20, N20 | no | -0.00447 | 0.00065 | -0.128 | 0.074 | -0.00011 (0.00005) | +0.016 (0.009) |
| tknn20 | D3_rho80 | 200 | T10, Tb10 | no | +0.00031 | 0.00362 | +0.001 | 0.070 | -0.00180 (0.00144) | +0.004 (0.014) |
| tknn20 | D3_rho80 | 200 | T20, Tb20 | no | -0.00528 | 0.00387 | -0.031 | 0.091 | -0.01193 (0.00150) | +0.066 (0.015) |
| tknn20 | D3_rho80 | 200 | T10, N10 | no | -0.00102 | 0.00695 | -0.005 | 0.135 | -0.01495 (0.00278) | +0.067 (0.020) |
| tknn20 | D3_rho80 | 200 | T20, N20 | no | -0.00673 | 0.00521 | -0.040 | 0.122 | -0.01780 (0.00195) | +0.110 (0.017) |
| tknn20 | D3_rho80 | 500 | T10, Tb10 | no | +0.00045 | 0.00250 | +0.003 | 0.068 | -0.00214 (0.00074) | -0.009 (0.014) |
| tknn20 | D3_rho80 | 500 | T20, Tb20 | no | +0.00131 | 0.00271 | +0.009 | 0.078 | +0.00046 (0.00069) | -0.016 (0.014) |
| tknn20 | D3_rho80 | 500 | T10, N10 | no | -0.00471 | 0.00466 | -0.032 | 0.127 | -0.00235 (0.00127) | +0.009 (0.019) |
| tknn20 | D3_rho80 | 500 | T20, N20 | no | -0.00292 | 0.00486 | -0.021 | 0.141 | -0.00333 (0.00119) | +0.023 (0.019) |
| tknn20 | D3_rho80 | 1000 | T10, Tb10 | no | -0.00525 | 0.00246 | -0.046 | 0.087 | -0.00114 (0.00057) | +0.028 (0.015) |
| tknn20 | D3_rho80 | 1000 | T20, Tb20 | no | +0.00033 | 0.00214 | +0.003 | 0.081 | -0.00091 (0.00045) | +0.015 (0.014) |
| tknn20 | D3_rho80 | 1000 | T10, N10 | no | -0.00841 | 0.00324 | -0.074 | 0.114 | -0.00075 (0.00064) | +0.034 (0.018) |
| tknn20 | D3_rho80 | 1000 | T20, N20 | no | -0.00119 | 0.00334 | -0.011 | 0.126 | -0.00095 (0.00066) | +0.007 (0.017) |
| tknn20 | D3_rho95 | 200 | T10, Tb10 | no | +0.00399 | 0.00430 | +0.015 | 0.064 | -0.01230 (0.00257) | +0.041 (0.014) |
| tknn20 | D3_rho95 | 200 | T20, Tb20 | no | -0.00448 | 0.00466 | -0.022 | 0.093 | -0.02270 (0.00226) | +0.059 (0.015) |
| tknn20 | D3_rho95 | 200 | T10, N10 | no | +0.00769 | 0.00968 | +0.029 | 0.145 | -0.06464 (0.00652) | +0.143 (0.019) |
| tknn20 | D3_rho95 | 200 | T20, N20 | no | -0.00369 | 0.00691 | -0.018 | 0.137 | -0.04206 (0.00360) | +0.125 (0.018) |
| tknn20 | D3_rho95 | 500 | T10, Tb10 | no | +0.00130 | 0.00294 | +0.005 | 0.049 | -0.01149 (0.00160) | +0.061 (0.013) |
| tknn20 | D3_rho95 | 500 | T20, Tb20 | no | +0.00145 | 0.00354 | +0.008 | 0.079 | -0.00362 (0.00123) | +0.039 (0.015) |
| tknn20 | D3_rho95 | 500 | T10, N10 | no | +0.00572 | 0.00952 | +0.024 | 0.160 | -0.02695 (0.00436) | +0.108 (0.021) |
| tknn20 | D3_rho95 | 500 | T20, N20 | no | -0.00542 | 0.00730 | -0.030 | 0.163 | -0.02719 (0.00284) | +0.149 (0.020) |
| tknn20 | D3_rho95 | 1000 | T10, Tb10 | no | +0.00045 | 0.00321 | +0.002 | 0.072 | -0.00945 (0.00126) | +0.063 (0.015) |
| tknn20 | D3_rho95 | 1000 | T20, Tb20 | no | -0.00046 | 0.00245 | -0.003 | 0.060 | -0.00650 (0.00082) | +0.066 (0.014) |
| tknn20 | D3_rho95 | 1000 | T10, N10 | no | -0.00305 | 0.00706 | -0.017 | 0.158 | -0.02074 (0.00261) | +0.117 (0.021) |
| tknn20 | D3_rho95 | 1000 | T20, N20 | no | +0.00991 | 0.00658 | +0.061 | 0.162 | -0.01540 (0.00209) | +0.107 (0.021) |
| tknn20 | D4 | 200 | T10, Tb10 | no | -0.00034 | 0.00170 | -0.003 | 0.067 | +0.00091 (0.00038) | -0.016 (0.011) |
| tknn20 | D4 | 200 | T20, Tb20 | no | -0.00365 | 0.00208 | -0.036 | 0.083 | +0.00074 (0.00046) | +0.007 (0.012) |
| tknn20 | D4 | 200 | T10, N10 | no | -0.00298 | 0.00289 | -0.029 | 0.114 | -0.00080 (0.00057) | +0.025 (0.015) |
| tknn20 | D4 | 200 | T20, N20 | no | -0.00309 | 0.00261 | -0.031 | 0.103 | +0.00020 (0.00055) | +0.028 (0.014) |
| tknn20 | D4 | 500 | T10, Tb10 | no | +0.00025 | 0.00106 | +0.004 | 0.067 | +0.00028 (0.00014) | -0.011 (0.011) |
| tknn20 | D4 | 500 | T20, Tb20 | no | +0.00058 | 0.00115 | +0.009 | 0.075 | +0.00053 (0.00014) | -0.022 (0.012) |
| tknn20 | D4 | 500 | T10, N10 | no | +0.00103 | 0.00186 | +0.016 | 0.118 | +0.00006 (0.00023) | +0.009 (0.016) |
| tknn20 | D4 | 500 | T20, N20 | no | -0.00051 | 0.00182 | -0.008 | 0.118 | +0.00010 (0.00020) | +0.015 (0.015) |
| tknn20 | D4 | 1000 | T10, Tb10 | no | -0.00005 | 0.00100 | -0.001 | 0.088 | -0.00011 (0.00009) | +0.025 (0.014) |
| tknn20 | D4 | 1000 | T20, Tb20 | no | -0.00060 | 0.00088 | -0.014 | 0.080 | +0.00001 (0.00008) | +0.019 (0.013) |
| tknn20 | D4 | 1000 | T10, N10 | no | +0.00019 | 0.00126 | +0.004 | 0.111 | +0.00004 (0.00011) | -0.004 (0.015) |
| tknn20 | D4 | 1000 | T20, N20 | no | +0.00041 | 0.00132 | +0.009 | 0.120 | -0.00025 (0.00011) | +0.044 (0.015) |
| tknn20 | D5 | 200 | T10, Tb10 | no | -0.00111 | 0.00174 | -0.013 | 0.084 | -0.00235 (0.00031) | +0.008 (0.011) |
| tknn20 | D5 | 200 | T20, Tb20 | no | +0.00224 | 0.00172 | +0.039 | 0.120 | -0.00331 (0.00028) | +0.039 (0.012) |
| tknn20 | D5 | 200 | T10, N10 | no | -0.00517 | 0.00361 | -0.063 | 0.175 | -0.01009 (0.00088) | +0.074 (0.016) |
| tknn20 | D5 | 200 | T20, N20 | no | +0.00175 | 0.00244 | +0.030 | 0.170 | -0.00576 (0.00041) | +0.063 (0.013) |
| tknn20 | D5 | 500 | T10, Tb10 | no | -0.00045 | 0.00141 | -0.006 | 0.076 | -0.00168 (0.00023) | +0.022 (0.013) |
| tknn20 | D5 | 500 | T20, Tb20 | no | -0.00089 | 0.00135 | -0.016 | 0.096 | -0.00108 (0.00016) | +0.000 (0.012) |
| tknn20 | D5 | 500 | T10, N10 | no | +0.00331 | 0.00320 | +0.045 | 0.173 | -0.00546 (0.00058) | +0.053 (0.018) |
| tknn20 | D5 | 500 | T20, N20 | no | -0.00014 | 0.00246 | -0.003 | 0.176 | -0.00387 (0.00034) | +0.045 (0.016) |
| tknn20 | D5 | 1000 | T10, Tb10 | no | +0.00235 | 0.00163 | +0.036 | 0.100 | -0.00127 (0.00023) | +0.053 (0.015) |
| tknn20 | D5 | 1000 | T20, Tb20 | no | +0.00212 | 0.00117 | +0.042 | 0.092 | -0.00124 (0.00014) | +0.055 (0.013) |
| tknn20 | D5 | 1000 | T10, N10 | no | -0.00193 | 0.00262 | -0.029 | 0.161 | -0.00266 (0.00039) | +0.052 (0.018) |
| tknn20 | D5 | 1000 | T20, N20 | no | +0.00221 | 0.00233 | +0.044 | 0.184 | -0.00314 (0.00030) | +0.069 (0.017) |
