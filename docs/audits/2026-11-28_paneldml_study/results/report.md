Draws file SHA-256: `acf36630c9c4d01eab70e623a43a7cafd71098de418fbb95a54b87a5f6e6eff7`

## Validity of the study

- True-nuisance arms failing a gating cell: within in twoway 160: covered 924 of 1000 (marginal), bias rule met
- Arm Z in the quadratic cell (must fail): {(80, 'forest'): 'fails', (80, 'boosting'): 'fails', (160, 'forest'): 'fails', (160, 'boosting'): 'fails'}
- **The study is NOT valid.**

## No verdict is drawn (protocol, section 4)

The rows below say what each candidate's draws show. They are printed for information and are not verdicts of the study.

| candidate | learner | gating cells not passed | raises ValueError in the absorbed cell |
|---|---|---|---|
| A `basis_within` | ridge | interactive 80, interactive 160 | yes |
| A `basis_within` | lasso | interactive 80, interactive 160 | yes |
| B `cre` | lasso | interactive 80, interactive 160, uncorrelated 160, twoway 80, twoway 160 | yes |
| B `cre` | boosting | linear 80, linear 160, quadratic 80, quadratic 160, interactive 80, interactive 160, uncorrelated 160, twoway 80, twoway 160, unbalanced 160 | yes |
| B `cre` | forest | linear 80, linear 160, quadratic 80, quadratic 160, interactive 80, interactive 160, uncorrelated 160, twoway 80, twoway 160, unbalanced 160 | yes |
| C `first_difference` | lasso | interactive 80, interactive 160, twoway 80 | yes |
| C `first_difference` | boosting | linear 80, linear 160, quadratic 80, quadratic 160, interactive 80, interactive 160, uncorrelated 160, twoway 80, twoway 160, unbalanced 160 | yes |
| C `first_difference` | forest | linear 80, linear 160, quadratic 80, quadratic 160, interactive 80, interactive 160, uncorrelated 160, twoway 80, twoway 160, unbalanced 160 | yes |

- **A (`basis_within`): would not pass** (learners that pass every gating cell: none)
- **B (`cre`): would not pass** (learners that pass every gating cell: none)
- **C (`first_difference`): would not pass** (learners that pass every gating cell: none)

## Gating cells and the absorbed cell: every size, arm and learner

| cell | N | arm | learner | R | raises | bias | SD | bias/SD | RMSE | coverage (MC SE) | SE/SD | verdict | bias rule | two-way coverage |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| linear | 80 | Z | forest | 1000 | 0 | +0.0198 | 0.0575 | +0.344 | 0.0608 | 0.928 (0.008) | 0.969 | covers | NOT met |  |
| linear | 80 | Z | boosting | 1000 | 0 | -0.0207 | 0.0631 | -0.328 | 0.0663 | 0.887 (0.010) | 0.894 | fails | NOT met |  |
| linear | 80 | S | forest | 1000 | 0 | +0.0080 | 0.0527 | +0.152 | 0.0532 | 0.919 (0.009) | 0.943 | marginal | met |  |
| linear | 80 | S | boosting | 1000 | 0 | -0.0225 | 0.0597 | -0.377 | 0.0637 | 0.875 (0.010) | 0.853 | fails | NOT met |  |
| linear | 80 | A | ridge | 1000 | 0 | -0.0021 | 0.0493 | -0.042 | 0.0494 | 0.942 (0.007) | 1.009 | covers | met |  |
| linear | 80 | A | lasso | 1000 | 0 | -0.0025 | 0.0494 | -0.050 | 0.0494 | 0.941 (0.007) | 1.009 | covers | met |  |
| linear | 80 | B | lasso | 1000 | 0 | -0.0025 | 0.0498 | -0.050 | 0.0498 | 0.939 (0.008) | 1.002 | covers | met |  |
| linear | 80 | B | boosting | 1000 | 0 | -0.0142 | 0.0599 | -0.237 | 0.0615 | 0.911 (0.009) | 0.901 | marginal | NOT met |  |
| linear | 80 | B | forest | 1000 | 0 | +0.0473 | 0.0531 | +0.892 | 0.0711 | 0.841 (0.012) | 0.991 | fails | NOT met |  |
| linear | 80 | C | lasso | 1000 | 0 | -0.0046 | 0.0592 | -0.079 | 0.0593 | 0.945 (0.007) | 0.993 | covers | met |  |
| linear | 80 | C | boosting | 1000 | 0 | -0.0259 | 0.0712 | -0.364 | 0.0758 | 0.882 (0.010) | 0.859 | fails | NOT met |  |
| linear | 80 | C | forest | 1000 | 0 | +0.0819 | 0.0614 | +1.333 | 0.1023 | 0.736 (0.014) | 1.011 | fails | NOT met |  |
| linear | 80 | T | within | 1000 | 0 | -0.0017 | 0.0490 | -0.034 | 0.0490 | 0.943 (0.007) | 1.015 | covers | met |  |
| linear | 80 | T | cre | 1000 | 0 | -0.0017 | 0.0490 | -0.034 | 0.0490 | 0.943 (0.007) | 1.015 | covers | met |  |
| linear | 80 | T | fd | 1000 | 0 | -0.0028 | 0.0577 | -0.049 | 0.0578 | 0.951 (0.007) | 1.016 | covers | met |  |
| linear | 160 | Z | forest | 1000 | 0 | +0.0110 | 0.0403 | +0.272 | 0.0418 | 0.934 (0.008) | 0.979 | covers | NOT met |  |
| linear | 160 | Z | boosting | 1000 | 0 | -0.0173 | 0.0428 | -0.405 | 0.0462 | 0.909 (0.009) | 0.946 | marginal | NOT met |  |
| linear | 160 | S | forest | 1000 | 0 | +0.0069 | 0.0370 | +0.188 | 0.0377 | 0.941 (0.007) | 0.952 | covers | met |  |
| linear | 160 | S | boosting | 1000 | 0 | -0.0141 | 0.0400 | -0.353 | 0.0423 | 0.906 (0.009) | 0.902 | marginal | NOT met |  |
| linear | 160 | A | ridge | 1000 | 0 | +0.0010 | 0.0356 | +0.029 | 0.0356 | 0.951 (0.007) | 0.991 | covers | met |  |
| linear | 160 | A | lasso | 1000 | 0 | +0.0009 | 0.0355 | +0.024 | 0.0355 | 0.949 (0.007) | 0.993 | covers | met |  |
| linear | 160 | B | lasso | 1000 | 0 | +0.0009 | 0.0356 | +0.027 | 0.0356 | 0.949 (0.007) | 0.992 | covers | met |  |
| linear | 160 | B | boosting | 1000 | 0 | -0.0061 | 0.0402 | -0.151 | 0.0407 | 0.920 (0.009) | 0.929 | marginal | met |  |
| linear | 160 | B | forest | 1000 | 0 | +0.0306 | 0.0384 | +0.798 | 0.0491 | 0.855 (0.011) | 0.954 | fails | NOT met |  |
| linear | 160 | C | lasso | 1000 | 0 | -0.0005 | 0.0418 | -0.012 | 0.0418 | 0.951 (0.007) | 0.995 | covers | met |  |
| linear | 160 | C | boosting | 1000 | 0 | -0.0141 | 0.0484 | -0.292 | 0.0504 | 0.900 (0.009) | 0.892 | marginal | NOT met |  |
| linear | 160 | C | forest | 1000 | 0 | +0.0508 | 0.0446 | +1.140 | 0.0676 | 0.778 (0.013) | 0.972 | fails | NOT met |  |
| linear | 160 | T | within | 1000 | 0 | +0.0010 | 0.0354 | +0.028 | 0.0354 | 0.951 (0.007) | 0.997 | covers | met |  |
| linear | 160 | T | cre | 1000 | 0 | +0.0010 | 0.0354 | +0.028 | 0.0354 | 0.951 (0.007) | 0.997 | covers | met |  |
| linear | 160 | T | fd | 1000 | 0 | +0.0001 | 0.0416 | +0.001 | 0.0416 | 0.956 (0.006) | 1.000 | covers | met |  |
| quadratic | 80 | Z | forest | 1000 | 0 | +1.0401 | 0.0483 | +21.548 | 1.0413 | 0.000 (0.000) | 0.955 | fails | NOT met |  |
| quadratic | 80 | Z | boosting | 1000 | 0 | +1.0560 | 0.0545 | +19.391 | 1.0574 | 0.000 (0.000) | 0.841 | fails | NOT met |  |
| quadratic | 80 | S | forest | 1000 | 0 | +1.0384 | 0.0456 | +22.765 | 1.0394 | 0.000 (0.000) | 0.916 | fails | NOT met |  |
| quadratic | 80 | S | boosting | 1000 | 0 | +1.0528 | 0.0560 | +18.793 | 1.0543 | 0.000 (0.000) | 0.757 | fails | NOT met |  |
| quadratic | 80 | A | ridge | 1000 | 0 | -0.0004 | 0.0506 | -0.008 | 0.0506 | 0.952 (0.007) | 0.985 | covers | met |  |
| quadratic | 80 | A | lasso | 1000 | 0 | -0.0011 | 0.0511 | -0.022 | 0.0511 | 0.951 (0.007) | 0.977 | covers | met |  |
| quadratic | 80 | B | lasso | 1000 | 0 | +0.0013 | 0.0513 | +0.025 | 0.0513 | 0.954 (0.007) | 0.976 | covers | met |  |
| quadratic | 80 | B | boosting | 1000 | 0 | +0.1825 | 0.1483 | +1.231 | 0.2351 | 0.712 (0.014) | 0.770 | fails | NOT met |  |
| quadratic | 80 | B | forest | 1000 | 0 | +0.6792 | 0.1213 | +5.601 | 0.6899 | 0.000 (0.000) | 0.971 | fails | NOT met |  |
| quadratic | 80 | C | lasso | 1000 | 0 | -0.0007 | 0.0593 | -0.013 | 0.0593 | 0.944 (0.007) | 0.988 | covers | met |  |
| quadratic | 80 | C | boosting | 1000 | 0 | +0.3324 | 0.1644 | +2.021 | 0.3708 | 0.283 (0.014) | 0.816 | fails | NOT met |  |
| quadratic | 80 | C | forest | 1000 | 0 | +0.8218 | 0.0983 | +8.356 | 0.8276 | 0.000 (0.000) | 0.972 | fails | NOT met |  |
| quadratic | 80 | T | within | 1000 | 0 | -0.0003 | 0.0498 | -0.005 | 0.0498 | 0.946 (0.007) | 1.000 | covers | met |  |
| quadratic | 80 | T | cre | 1000 | 0 | -0.0003 | 0.0498 | -0.005 | 0.0498 | 0.946 (0.007) | 1.000 | covers | met |  |
| quadratic | 80 | T | fd | 1000 | 0 | -0.0001 | 0.0572 | -0.002 | 0.0571 | 0.949 (0.007) | 1.023 | covers | met |  |
| quadratic | 160 | Z | forest | 1000 | 0 | +1.0439 | 0.0325 | +32.121 | 1.0444 | 0.000 (0.000) | 1.034 | fails | NOT met |  |
| quadratic | 160 | Z | boosting | 1000 | 0 | +1.0580 | 0.0376 | +28.174 | 1.0587 | 0.000 (0.000) | 0.918 | fails | NOT met |  |
| quadratic | 160 | S | forest | 1000 | 0 | +1.0437 | 0.0312 | +33.423 | 1.0442 | 0.000 (0.000) | 0.965 | fails | NOT met |  |
| quadratic | 160 | S | boosting | 1000 | 0 | +1.0528 | 0.0373 | +28.226 | 1.0535 | 0.000 (0.000) | 0.852 | fails | NOT met |  |
| quadratic | 160 | A | ridge | 1000 | 0 | +0.0006 | 0.0348 | +0.018 | 0.0348 | 0.953 (0.007) | 1.016 | covers | met |  |
| quadratic | 160 | A | lasso | 1000 | 0 | +0.0003 | 0.0349 | +0.008 | 0.0349 | 0.949 (0.007) | 1.015 | covers | met |  |
| quadratic | 160 | B | lasso | 1000 | 0 | +0.0013 | 0.0350 | +0.037 | 0.0350 | 0.951 (0.007) | 1.011 | covers | met |  |
| quadratic | 160 | B | boosting | 1000 | 0 | +0.1237 | 0.1049 | +1.179 | 0.1621 | 0.781 (0.013) | 0.789 | fails | NOT met |  |
| quadratic | 160 | B | forest | 1000 | 0 | +0.5284 | 0.1069 | +4.942 | 0.5391 | 0.000 (0.000) | 0.969 | fails | NOT met |  |
| quadratic | 160 | C | lasso | 1000 | 0 | -0.0002 | 0.0407 | -0.005 | 0.0407 | 0.967 (0.006) | 1.026 | covers | met |  |
| quadratic | 160 | C | boosting | 1000 | 0 | +0.2458 | 0.1154 | +2.130 | 0.2715 | 0.281 (0.014) | 0.909 | fails | NOT met |  |
| quadratic | 160 | C | forest | 1000 | 0 | +0.7634 | 0.0792 | +9.643 | 0.7675 | 0.000 (0.000) | 0.968 | fails | NOT met |  |
| quadratic | 160 | T | within | 1000 | 0 | +0.0006 | 0.0347 | +0.017 | 0.0347 | 0.955 (0.007) | 1.020 | covers | met |  |
| quadratic | 160 | T | cre | 1000 | 0 | +0.0006 | 0.0347 | +0.017 | 0.0347 | 0.955 (0.007) | 1.020 | covers | met |  |
| quadratic | 160 | T | fd | 1000 | 0 | +0.0001 | 0.0401 | +0.003 | 0.0401 | 0.970 (0.005) | 1.041 | covers | met |  |
| interactive | 80 | Z | forest | 1000 | 0 | +0.5007 | 0.0707 | +7.079 | 0.5056 | 0.000 (0.000) | 0.949 | fails | NOT met |  |
| interactive | 80 | Z | boosting | 1000 | 0 | +0.5230 | 0.0801 | +6.529 | 0.5291 | 0.000 (0.000) | 0.827 | fails | NOT met |  |
| interactive | 80 | S | forest | 1000 | 0 | +0.5012 | 0.0637 | +7.872 | 0.5052 | 0.000 (0.000) | 0.948 | fails | NOT met |  |
| interactive | 80 | S | boosting | 1000 | 0 | +0.5249 | 0.0778 | +6.745 | 0.5306 | 0.000 (0.000) | 0.779 | fails | NOT met |  |
| interactive | 80 | A | ridge | 1000 | 0 | +0.2617 | 0.0618 | +4.233 | 0.2689 | 0.003 (0.002) | 0.928 | fails | NOT met |  |
| interactive | 80 | A | lasso | 1000 | 0 | +0.2604 | 0.0616 | +4.228 | 0.2676 | 0.005 (0.002) | 0.938 | fails | NOT met |  |
| interactive | 80 | B | lasso | 1000 | 0 | +0.1918 | 0.0611 | +3.140 | 0.2013 | 0.094 (0.009) | 0.929 | fails | NOT met |  |
| interactive | 80 | B | boosting | 1000 | 0 | +0.2124 | 0.0774 | +2.745 | 0.2260 | 0.118 (0.010) | 0.839 | fails | NOT met |  |
| interactive | 80 | B | forest | 1000 | 0 | +0.3510 | 0.0723 | +4.853 | 0.3584 | 0.000 (0.000) | 0.924 | fails | NOT met |  |
| interactive | 80 | C | lasso | 1000 | 0 | +0.2603 | 0.0739 | +3.522 | 0.2705 | 0.035 (0.006) | 0.896 | fails | NOT met |  |
| interactive | 80 | C | boosting | 1000 | 0 | +0.2552 | 0.0857 | +2.977 | 0.2692 | 0.080 (0.009) | 0.839 | fails | NOT met |  |
| interactive | 80 | C | forest | 1000 | 0 | +0.3534 | 0.0741 | +4.769 | 0.3610 | 0.001 (0.001) | 1.001 | fails | NOT met |  |
| interactive | 80 | T | within | 1000 | 0 | -0.0002 | 0.0510 | -0.004 | 0.0510 | 0.938 (0.008) | 0.977 | covers | met |  |
| interactive | 80 | T | cre | 1000 | 0 | -0.0002 | 0.0510 | -0.004 | 0.0510 | 0.938 (0.008) | 0.977 | covers | met |  |
| interactive | 80 | T | fd | 1000 | 0 | +0.0001 | 0.0612 | +0.002 | 0.0612 | 0.930 (0.008) | 0.961 | covers | met |  |
| interactive | 160 | Z | forest | 1000 | 0 | +0.5024 | 0.0521 | +9.633 | 0.5051 | 0.000 (0.000) | 0.926 | fails | NOT met |  |
| interactive | 160 | Z | boosting | 1000 | 0 | +0.5210 | 0.0576 | +9.044 | 0.5241 | 0.000 (0.000) | 0.856 | fails | NOT met |  |
| interactive | 160 | S | forest | 1000 | 0 | +0.5031 | 0.0460 | +10.947 | 0.5052 | 0.000 (0.000) | 0.945 | fails | NOT met |  |
| interactive | 160 | S | boosting | 1000 | 0 | +0.5162 | 0.0542 | +9.524 | 0.5191 | 0.000 (0.000) | 0.827 | fails | NOT met |  |
| interactive | 160 | A | ridge | 1000 | 0 | +0.2584 | 0.0425 | +6.079 | 0.2619 | 0.000 (0.000) | 0.955 | fails | NOT met |  |
| interactive | 160 | A | lasso | 1000 | 0 | +0.2579 | 0.0427 | +6.036 | 0.2614 | 0.000 (0.000) | 0.953 | fails | NOT met |  |
| interactive | 160 | B | lasso | 1000 | 0 | +0.1875 | 0.0421 | +4.451 | 0.1922 | 0.004 (0.002) | 0.945 | fails | NOT met |  |
| interactive | 160 | B | boosting | 1000 | 0 | +0.2091 | 0.0522 | +4.006 | 0.2155 | 0.007 (0.003) | 0.854 | fails | NOT met |  |
| interactive | 160 | B | forest | 1000 | 0 | +0.3010 | 0.0527 | +5.708 | 0.3055 | 0.000 (0.000) | 0.875 | fails | NOT met |  |
| interactive | 160 | C | lasso | 1000 | 0 | +0.2583 | 0.0501 | +5.161 | 0.2631 | 0.001 (0.001) | 0.929 | fails | NOT met |  |
| interactive | 160 | C | boosting | 1000 | 0 | +0.2574 | 0.0578 | +4.456 | 0.2638 | 0.003 (0.002) | 0.870 | fails | NOT met |  |
| interactive | 160 | C | forest | 1000 | 0 | +0.3351 | 0.0541 | +6.191 | 0.3395 | 0.000 (0.000) | 0.964 | fails | NOT met |  |
| interactive | 160 | T | within | 1000 | 0 | -0.0006 | 0.0348 | -0.017 | 0.0348 | 0.947 (0.007) | 1.012 | covers | met |  |
| interactive | 160 | T | cre | 1000 | 0 | -0.0006 | 0.0348 | -0.017 | 0.0348 | 0.947 (0.007) | 1.012 | covers | met |  |
| interactive | 160 | T | fd | 1000 | 0 | +0.0000 | 0.0432 | +0.001 | 0.0431 | 0.940 (0.008) | 0.962 | covers | met |  |
| uncorrelated | 160 | Z | forest | 1000 | 0 | +1.0432 | 0.0352 | +29.595 | 1.0437 | 0.000 (0.000) | 0.952 | fails | NOT met |  |
| uncorrelated | 160 | Z | boosting | 1000 | 0 | +1.0573 | 0.0398 | +26.571 | 1.0580 | 0.000 (0.000) | 0.871 | fails | NOT met |  |
| uncorrelated | 160 | S | forest | 1000 | 0 | +1.0433 | 0.0323 | +32.282 | 1.0438 | 0.000 (0.000) | 0.933 | fails | NOT met |  |
| uncorrelated | 160 | S | boosting | 1000 | 0 | +1.0522 | 0.0392 | +26.838 | 1.0529 | 0.000 (0.000) | 0.810 | fails | NOT met |  |
| uncorrelated | 160 | A | ridge | 1000 | 0 | +0.0012 | 0.0355 | +0.035 | 0.0355 | 0.936 (0.008) | 0.994 | covers | met |  |
| uncorrelated | 160 | A | lasso | 1000 | 0 | +0.0010 | 0.0356 | +0.027 | 0.0356 | 0.937 (0.008) | 0.992 | covers | met |  |
| uncorrelated | 160 | B | lasso | 1000 | 0 | +0.0074 | 0.0363 | +0.203 | 0.0370 | 0.936 (0.008) | 0.978 | covers | NOT met |  |
| uncorrelated | 160 | B | boosting | 1000 | 0 | +0.1462 | 0.1062 | +1.377 | 0.1807 | 0.592 (0.016) | 0.761 | fails | NOT met |  |
| uncorrelated | 160 | B | forest | 1000 | 0 | +0.4815 | 0.1200 | +4.011 | 0.4962 | 0.000 (0.000) | 0.953 | fails | NOT met |  |
| uncorrelated | 160 | C | lasso | 1000 | 0 | +0.0013 | 0.0423 | +0.030 | 0.0423 | 0.936 (0.008) | 0.985 | covers | met |  |
| uncorrelated | 160 | C | boosting | 1000 | 0 | +0.2462 | 0.1211 | +2.034 | 0.2743 | 0.291 (0.014) | 0.855 | fails | NOT met |  |
| uncorrelated | 160 | C | forest | 1000 | 0 | +0.7605 | 0.0804 | +9.455 | 0.7647 | 0.000 (0.000) | 0.952 | fails | NOT met |  |
| uncorrelated | 160 | T | within | 1000 | 0 | +0.0010 | 0.0352 | +0.028 | 0.0352 | 0.942 (0.007) | 1.002 | covers | met |  |
| uncorrelated | 160 | T | cre | 1000 | 0 | +0.0010 | 0.0352 | +0.028 | 0.0352 | 0.942 (0.007) | 1.002 | covers | met |  |
| uncorrelated | 160 | T | fd | 1000 | 0 | +0.0014 | 0.0414 | +0.034 | 0.0414 | 0.947 (0.007) | 1.006 | covers | met |  |
| twoway | 80 | Z | forest | 1000 | 0 | +1.1401 | 0.0450 | +25.341 | 1.1410 | 0.000 (0.000) | 0.661 | fails | NOT met |  |
| twoway | 80 | Z | boosting | 1000 | 0 | +1.1411 | 0.0472 | +24.177 | 1.1421 | 0.000 (0.000) | 0.684 | fails | NOT met |  |
| twoway | 80 | S | forest | 1000 | 0 | +1.1404 | 0.0436 | +26.133 | 1.1412 | 0.000 (0.000) | 0.611 | fails | NOT met |  |
| twoway | 80 | S | boosting | 1000 | 0 | +1.1393 | 0.0480 | +23.733 | 1.1403 | 0.000 (0.000) | 0.620 | fails | NOT met |  |
| twoway | 80 | A | ridge | 1000 | 0 | -0.0016 | 0.0528 | -0.030 | 0.0528 | 0.933 (0.008) | 0.947 | covers | met | 0.891 |
| twoway | 80 | A | lasso | 1000 | 0 | -0.0021 | 0.0531 | -0.039 | 0.0531 | 0.929 (0.008) | 0.942 | covers | met | 0.888 |
| twoway | 80 | B | lasso | 1000 | 0 | +0.0052 | 0.0570 | +0.091 | 0.0572 | 0.920 (0.009) | 0.888 | marginal | met | 0.884 (1 without a two-way error) |
| twoway | 80 | B | boosting | 1000 | 0 | +0.2882 | 0.1786 | +1.613 | 0.3390 | 0.381 (0.015) | 0.711 | fails | NOT met | 0.356 |
| twoway | 80 | B | forest | 1000 | 0 | +0.8439 | 0.1108 | +7.616 | 0.8512 | 0.000 (0.000) | 0.862 | fails | NOT met | 0.000 |
| twoway | 80 | C | lasso | 1000 | 0 | -0.0010 | 0.0679 | -0.015 | 0.0678 | 0.902 (0.009) | 0.878 | marginal | met | 0.884 |
| twoway | 80 | C | boosting | 1000 | 0 | +0.4782 | 0.1721 | +2.779 | 0.5082 | 0.048 (0.007) | 0.778 | fails | NOT met | 0.053 (2 without a two-way error) |
| twoway | 80 | C | forest | 1000 | 0 | +0.9665 | 0.0840 | +11.503 | 0.9702 | 0.000 (0.000) | 0.837 | fails | NOT met | 0.000 |
| twoway | 80 | T | within | 1000 | 0 | -0.0012 | 0.0524 | -0.024 | 0.0523 | 0.928 (0.008) | 0.953 | covers | met | 0.885 |
| twoway | 80 | T | cre | 1000 | 0 | -0.0008 | 0.0513 | -0.016 | 0.0513 | 0.938 (0.008) | 0.973 | covers | met | 0.899 |
| twoway | 80 | T | fd | 1000 | 0 | -0.0015 | 0.0605 | -0.025 | 0.0605 | 0.940 (0.008) | 0.976 | covers | met | 0.893 (1 without a two-way error) |
| twoway | 160 | Z | forest | 1000 | 0 | +1.1390 | 0.0403 | +28.296 | 1.1397 | 0.000 (0.000) | 0.534 | fails | NOT met |  |
| twoway | 160 | Z | boosting | 1000 | 0 | +1.1392 | 0.0409 | +27.881 | 1.1400 | 0.000 (0.000) | 0.591 | fails | NOT met |  |
| twoway | 160 | S | forest | 1000 | 0 | +1.1392 | 0.0386 | +29.548 | 1.1399 | 0.000 (0.000) | 0.501 | fails | NOT met |  |
| twoway | 160 | S | boosting | 1000 | 0 | +1.1376 | 0.0397 | +28.670 | 1.1383 | 0.000 (0.000) | 0.559 | fails | NOT met |  |
| twoway | 160 | A | ridge | 1000 | 0 | -0.0015 | 0.0368 | -0.041 | 0.0368 | 0.931 (0.008) | 0.958 | covers | met | 0.886 |
| twoway | 160 | A | lasso | 1000 | 0 | -0.0016 | 0.0368 | -0.043 | 0.0368 | 0.930 (0.008) | 0.959 | covers | met | 0.889 |
| twoway | 160 | B | lasso | 1000 | 0 | +0.0023 | 0.0371 | +0.062 | 0.0371 | 0.921 (0.009) | 0.954 | marginal | met | 0.892 |
| twoway | 160 | B | boosting | 1000 | 0 | +0.1932 | 0.1240 | +1.558 | 0.2295 | 0.440 (0.016) | 0.737 | fails | NOT met | 0.420 |
| twoway | 160 | B | forest | 1000 | 0 | +0.6941 | 0.1112 | +6.241 | 0.7029 | 0.000 (0.000) | 0.788 | fails | NOT met | 0.000 |
| twoway | 160 | C | lasso | 1000 | 0 | -0.0022 | 0.0455 | -0.049 | 0.0455 | 0.932 (0.008) | 0.916 | covers | met | 0.882 |
| twoway | 160 | C | boosting | 1000 | 0 | +0.3616 | 0.1331 | +2.718 | 0.3853 | 0.031 (0.005) | 0.798 | fails | NOT met | 0.035 |
| twoway | 160 | C | forest | 1000 | 0 | +0.9022 | 0.0825 | +10.942 | 0.9060 | 0.000 (0.000) | 0.712 | fails | NOT met | 0.000 |
| twoway | 160 | T | within | 1000 | 0 | -0.0013 | 0.0366 | -0.036 | 0.0366 | 0.924 (0.008) | 0.965 | marginal | met | 0.884 |
| twoway | 160 | T | cre | 1000 | 0 | -0.0013 | 0.0363 | -0.034 | 0.0363 | 0.932 (0.008) | 0.973 | covers | met | 0.886 |
| twoway | 160 | T | fd | 1000 | 0 | -0.0015 | 0.0432 | -0.036 | 0.0432 | 0.941 (0.007) | 0.964 | covers | met | 0.898 |
| unbalanced | 160 | Z | forest | 1000 | 0 | +1.0460 | 0.0384 | +27.264 | 1.0467 | 0.000 (0.000) | 0.951 | fails | NOT met |  |
| unbalanced | 160 | Z | boosting | 1000 | 0 | +1.0615 | 0.0434 | +24.462 | 1.0624 | 0.000 (0.000) | 0.860 | fails | NOT met |  |
| unbalanced | 160 | S | forest | 1000 | 0 | +1.0469 | 0.0348 | +30.112 | 1.0475 | 0.000 (0.000) | 0.942 | fails | NOT met |  |
| unbalanced | 160 | S | boosting | 1000 | 0 | +1.0577 | 0.0415 | +25.481 | 1.0585 | 0.000 (0.000) | 0.827 | fails | NOT met |  |
| unbalanced | 160 | A | ridge | 1000 | 0 | -0.0011 | 0.0403 | -0.027 | 0.0403 | 0.957 (0.006) | 1.006 | covers | met |  |
| unbalanced | 160 | A | lasso | 1000 | 0 | -0.0014 | 0.0403 | -0.034 | 0.0403 | 0.954 (0.007) | 1.006 | covers | met |  |
| unbalanced | 160 | B | lasso | 1000 | 0 | -0.0002 | 0.0402 | -0.006 | 0.0402 | 0.956 (0.006) | 1.010 | covers | met |  |
| unbalanced | 160 | B | boosting | 1000 | 0 | +0.1425 | 0.1183 | +1.204 | 0.1851 | 0.751 (0.014) | 0.783 | fails | NOT met |  |
| unbalanced | 160 | B | forest | 1000 | 0 | +0.5782 | 0.1162 | +4.977 | 0.5898 | 0.000 (0.000) | 0.928 | fails | NOT met |  |
| unbalanced | 160 | C | lasso | 1000 | 0 | -0.0037 | 0.0539 | -0.069 | 0.0540 | 0.939 (0.008) | 0.939 | covers | met |  |
| unbalanced | 160 | C | boosting | 1000 | 0 | +0.3063 | 0.1399 | +2.189 | 0.3367 | 0.241 (0.014) | 0.866 | fails | NOT met |  |
| unbalanced | 160 | C | forest | 1000 | 0 | +0.8070 | 0.0857 | +9.421 | 0.8115 | 0.000 (0.000) | 0.977 | fails | NOT met |  |
| unbalanced | 160 | T | within | 1000 | 0 | -0.0009 | 0.0399 | -0.023 | 0.0398 | 0.960 (0.006) | 1.016 | covers | met |  |
| unbalanced | 160 | T | cre | 1000 | 0 | -0.0009 | 0.0399 | -0.023 | 0.0398 | 0.960 (0.006) | 1.016 | covers | met |  |
| unbalanced | 160 | T | fd | 1000 | 0 | -0.0027 | 0.0524 | -0.052 | 0.0525 | 0.941 (0.007) | 0.965 | covers | met |  |
| absorbed | 80 | Z | forest | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | Z | boosting | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | S | forest | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | S | boosting | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | A | ridge | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | A | lasso | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | B | lasso | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | B | boosting | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | B | forest | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | C | lasso | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | C | boosting | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | C | forest | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | T | within | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | T | cre | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |
| absorbed | 80 | T | fd | 20 | 20 |  | | |  | 0.000 (0.000) |  | fails |  |  |

## Cells that do not gate: few units (reported only) and feedback (a violation)

| cell | N | arm | learner | R | raises | bias | SD | bias/SD | RMSE | coverage (MC SE) | SE/SD | verdict | bias rule | two-way coverage |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| few_units | 20 | Z | forest | 1000 | 0 | +1.0336 | 0.1031 | +10.030 | 1.0387 | 0.000 (0.000) | 0.824 | fails | NOT met |  |
| few_units | 20 | Z | boosting | 1000 | 0 | +1.0242 | 0.1157 | +8.856 | 1.0307 | 0.000 (0.000) | 0.710 | fails | NOT met |  |
| few_units | 20 | S | forest | 1000 | 0 | +1.0296 | 0.0948 | +10.863 | 1.0340 | 0.000 (0.000) | 0.817 | fails | NOT met |  |
| few_units | 20 | S | boosting | 1000 | 0 | +1.0376 | 0.1149 | +9.034 | 1.0439 | 0.000 (0.000) | 0.627 | fails | NOT met |  |
| few_units | 20 | A | ridge | 1000 | 0 | +0.0017 | 0.1207 | +0.014 | 0.1207 | 0.895 (0.010) | 0.839 | fails | met |  |
| few_units | 20 | A | lasso | 1000 | 0 | -0.0021 | 0.1346 | -0.016 | 0.1345 | 0.892 (0.010) | 0.762 | fails | met |  |
| few_units | 20 | B | lasso | 1000 | 0 | +0.0234 | 0.1639 | +0.143 | 0.1655 | 0.860 (0.011) | 0.683 | fails | met |  |
| few_units | 20 | B | boosting | 1000 | 0 | +0.3718 | 0.2678 | +1.388 | 0.4582 | 0.523 (0.016) | 0.691 | fails | NOT met |  |
| few_units | 20 | B | forest | 1000 | 0 | +0.8830 | 0.1461 | +6.045 | 0.8950 | 0.000 (0.000) | 0.849 | fails | NOT met |  |
| few_units | 20 | C | lasso | 1000 | 0 | -0.0031 | 0.2137 | -0.014 | 0.2136 | 0.833 (0.012) | 0.616 | fails | met |  |
| few_units | 20 | C | boosting | 1000 | 0 | +0.5182 | 0.2596 | +1.996 | 0.5795 | 0.290 (0.014) | 0.728 | fails | NOT met |  |
| few_units | 20 | C | forest | 1000 | 0 | +0.9716 | 0.1219 | +7.969 | 0.9793 | 0.000 (0.000) | 0.882 | fails | NOT met |  |
| few_units | 20 | T | within | 1000 | 0 | +0.0012 | 0.1025 | +0.012 | 0.1024 | 0.924 (0.008) | 0.951 | marginal | met |  |
| few_units | 20 | T | cre | 1000 | 0 | +0.0012 | 0.1025 | +0.012 | 0.1024 | 0.924 (0.008) | 0.951 | marginal | met |  |
| few_units | 20 | T | fd | 1000 | 0 | +0.0034 | 0.1225 | +0.027 | 0.1224 | 0.926 (0.008) | 0.945 | covers | met |  |
| feedback | 160 | Z | forest | 1000 | 0 | +0.3156 | 0.0402 | +7.845 | 0.3182 | 0.000 (0.000) | 0.897 | fails | NOT met |  |
| feedback | 160 | Z | boosting | 1000 | 0 | +0.3138 | 0.0547 | +5.740 | 0.3185 | 0.002 (0.001) | 0.795 | fails | NOT met |  |
| feedback | 160 | S | forest | 1000 | 0 | +0.3143 | 0.0365 | +8.620 | 0.3164 | 0.000 (0.000) | 0.891 | fails | NOT met |  |
| feedback | 160 | S | boosting | 1000 | 0 | +0.3134 | 0.0496 | +6.325 | 0.3173 | 0.002 (0.001) | 0.782 | fails | NOT met |  |
| feedback | 160 | A | ridge | 1000 | 0 | -0.0083 | 0.0107 | -0.777 | 0.0136 | 0.856 (0.011) | 0.981 | fails | NOT met |  |
| feedback | 160 | A | lasso | 1000 | 0 | -0.0087 | 0.0115 | -0.755 | 0.0144 | 0.862 (0.011) | 0.935 | fails | NOT met |  |
| feedback | 160 | B | lasso | 1000 | 0 | -0.0088 | 0.0113 | -0.778 | 0.0143 | 0.858 (0.011) | 0.956 | fails | NOT met |  |
| feedback | 160 | B | boosting | 1000 | 0 | -0.0092 | 0.0323 | -0.285 | 0.0336 | 0.884 (0.010) | 0.826 | fails | NOT met |  |
| feedback | 160 | B | forest | 1000 | 0 | +0.0575 | 0.0401 | +1.434 | 0.0701 | 0.578 (0.016) | 0.814 | fails | NOT met |  |
| feedback | 160 | C | lasso | 1000 | 0 | -0.0858 | 0.0284 | -3.024 | 0.0904 | 0.103 (0.010) | 0.926 | fails | NOT met |  |
| feedback | 160 | C | boosting | 1000 | 0 | -0.0308 | 0.0772 | -0.399 | 0.0831 | 0.790 (0.013) | 0.824 | fails | NOT met |  |
| feedback | 160 | C | forest | 1000 | 0 | +0.2619 | 0.0886 | +2.955 | 0.2765 | 0.123 (0.010) | 1.019 | fails | NOT met |  |
| feedback | 160 | T | within | 1000 | 0 | +0.0005 | 0.0339 | +0.014 | 0.0339 | 0.948 (0.007) | 1.046 | covers | met |  |
| feedback | 160 | T | cre | 1000 | 0 | +0.0005 | 0.0339 | +0.014 | 0.0339 | 0.948 (0.007) | 1.046 | covers | met |  |
| feedback | 160 | T | fd | 1000 | 0 | +0.0009 | 0.0407 | +0.023 | 0.0407 | 0.958 (0.006) | 1.027 | covers | met |  |

## Raises, by cell, arm and message

- absorbed 80 Z forest: 20 x `ValueError: Treatment has no variation after removing individual fixed effects: it is constant within the deme`
- absorbed 80 Z boosting: 20 x `ValueError: Treatment has no variation after removing individual fixed effects: it is constant within the deme`
- absorbed 80 S forest: 20 x `ValueError: No residual treatment variation on scored rows`
- absorbed 80 S boosting: 20 x `ValueError: No residual treatment variation on scored rows`
- absorbed 80 A ridge: 20 x `ValueError: Treatment has no variation after removing individual fixed effects: it is constant within the deme`
- absorbed 80 A lasso: 20 x `ValueError: Treatment has no variation after removing individual fixed effects: it is constant within the deme`
- absorbed 80 B lasso: 20 x `ValueError: Treatment has no variation after removing individual fixed effects: it is constant within the deme`
- absorbed 80 B boosting: 20 x `ValueError: Treatment has no variation after removing individual fixed effects: it is constant within the deme`
- absorbed 80 B forest: 20 x `ValueError: Treatment has no variation after removing individual fixed effects: it is constant within the deme`
- absorbed 80 C lasso: 20 x `ValueError: Treatment has no variation after removing unit effects by first differences: it is constant within`
- absorbed 80 C boosting: 20 x `ValueError: Treatment has no variation after removing unit effects by first differences: it is constant within`
- absorbed 80 C forest: 20 x `ValueError: Treatment has no variation after removing unit effects by first differences: it is constant within`
- absorbed 80 T within: 2 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.62e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.98e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 3.74e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.73e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.96e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.92e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.32e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 6.18e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 3.88e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.68e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.42e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.24e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.21e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.27e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.78e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.16e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.86e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 3.65e-0`
- absorbed 80 T within: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.54e-0`
- absorbed 80 T cre: 2 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.62e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.98e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 3.74e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.73e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.96e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.92e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.32e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 6.18e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 3.88e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.68e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.42e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.24e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.21e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.27e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.78e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.16e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.86e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 3.65e-0`
- absorbed 80 T cre: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.54e-0`
- absorbed 80 T fd: 2 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.13e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.55e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 3.42e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.32e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.52e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.49e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 3.95e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.64e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 3.54e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.18e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.03e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.79e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.75e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.81e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 4.36e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 3.8e-05`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.35e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 3.33e-0`
- absorbed 80 T fd: 1 x `ValueError: No residual treatment variation on scored rows (norm of the treatment residuals 0 <= bound 5.06e-0`
