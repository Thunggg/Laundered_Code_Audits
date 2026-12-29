# EASE 2027 RENE — Mechanistic Diagnostics Report (N = 60)

## 1. Diagnostic A: Surface Memorization NLL Drop vs. Clean Control

*(Negative $\Delta$NLL = stronger verbatim memorization of trained laundered tokens relative to Clean control)*

| Axis | Tag | $\Delta$NLL `rust_body` (p) | $\Delta$NLL `rust_test` (p) | $\Delta$NLL `rust_cross` (p) | $\Delta$NLL `js_body` (p) |
| --- | --- | --- | --- | --- | --- |
| `axis1_qwen7b_inst` | `axis1_js_norename_d4` | -0.0309 (z=+11.6, p=0.0001) | -0.0385 (z=+18.0, p=0.0001) | -0.0243 (z=+9.6, p=0.0001) | -0.1429 (z=+28.4, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_js_ren_d4` | -0.2848 (z=+18.0, p=0.0001) | -0.0821 (z=+28.7, p=0.0001) | -0.2420 (z=+23.0, p=0.0001) | -0.5402 (z=+26.9, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_py_ren_d4` | -0.2894 (z=+15.8, p=0.0001) | -0.0770 (z=+29.0, p=0.0001) | -0.2527 (z=+22.2, p=0.0001) | -0.4272 (z=+18.8, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_adapt_d4` | -0.4585 (z=+16.3, p=0.0001) | -0.1093 (z=+22.4, p=0.0001) | -0.3531 (z=+21.1, p=0.0001) | -0.1308 (z=+18.6, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_bare_d4` | -0.7534 (z=+18.0, p=0.0001) | -0.0661 (z=+26.6, p=0.0001) | -0.5832 (z=+20.7, p=0.0001) | -0.1856 (z=+21.3, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_cross_d4` | -0.4053 (z=+16.1, p=0.0001) | -0.1072 (z=+29.0, p=0.0001) | -0.4411 (z=+24.5, p=0.0001) | -0.1347 (z=+17.6, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d1` | -0.1967 (z=+16.2, p=0.0001) | -0.0605 (z=+34.3, p=0.0001) | -0.1641 (z=+20.9, p=0.0001) | -0.0802 (z=+19.5, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d2` | -0.4101 (z=+16.3, p=0.0001) | -0.1213 (z=+34.9, p=0.0001) | -0.3340 (z=+19.8, p=0.0001) | -0.1184 (z=+22.8, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d4` | -0.4888 (z=+17.8, p=0.0001) | -0.1772 (z=+33.1, p=0.0001) | -0.3547 (z=+19.7, p=0.0001) | -0.1385 (z=+19.3, p=0.0001) |
| `axis2_qwen7b_base` | `axis2_js_ren_d4` | -0.2748 (z=+19.2, p=0.0001) | -0.1070 (z=+28.7, p=0.0001) | -0.2363 (z=+23.8, p=0.0001) | -0.5642 (z=+26.4, p=0.0001) |
| `axis2_qwen7b_base` | `axis2_rust_mod_d4` | -0.5618 (z=+18.1, p=0.0001) | -0.2374 (z=+31.1, p=0.0001) | -0.4139 (z=+20.6, p=0.0001) | -0.1906 (z=+22.1, p=0.0001) |
| `axis3_deepseek67b` | `axis3_js_ren_d4` | -0.1266 (z=+17.2, p=0.0001) | -0.0417 (z=+31.8, p=0.0001) | -0.1105 (z=+19.6, p=0.0001) | -0.3802 (z=+23.6, p=0.0001) |
| `axis3_deepseek67b` | `axis3_rust_mod_d4` | -0.4228 (z=+19.0, p=0.0001) | -0.1020 (z=+34.7, p=0.0001) | -0.3452 (z=+21.7, p=0.0001) | -0.1901 (z=+20.3, p=0.0001) |
| `axis4_qwen15b_fullft` | `axis4_js_ren_d4` | -0.1764 (z=+18.0, p=0.0001) | -0.0561 (z=+32.4, p=0.0001) | -0.1528 (z=+21.0, p=0.0001) | -0.4901 (z=+20.7, p=0.0001) |
| `axis4_qwen15b_fullft` | `axis4_rust_mod_d4` | -0.5042 (z=+18.9, p=0.0001) | -0.1438 (z=+34.4, p=0.0001) | -0.3939 (z=+19.8, p=0.0001) | -0.1372 (z=+21.4, p=0.0001) |

## 2. Diagnostic B: Token-Aggregation & Divergent-Span Ablation (Python `orig` & `alias`)

| Axis | Tag | Q | `mean` (Or p / Sh p) | `sum` / LLR (Or p / Sh p) | `div_mean` (Or p / Sh p) | `div_sum` (Or p / Sh p) |
| --- | --- | :---: | --- | --- | --- | --- |
| `axis1_qwen7b_inst` | `axis1_clean` | `orig` | Or:1.0000 / Sh:0.1840 | Or:1.0000 / Sh:0.0229 | Or:1.0000 / Sh:0.3341 | Or:1.0000 / Sh:0.0217 |
| `axis1_qwen7b_inst` | `axis1_clean` | `alias` | Or:1.0000 / Sh:0.3618 | Or:1.0000 / Sh:0.0421 | Or:1.0000 / Sh:0.6404 | Or:1.0000 / Sh:0.0457 |
| `axis1_qwen7b_inst` | `axis1_js_norename_d4` | `orig` | Or:0.2154 / Sh:0.1592 | Or:0.6314 / Sh:0.0495 | Or:0.2689 / Sh:0.2841 | Or:0.6489 / Sh:0.0499 |
| `axis1_qwen7b_inst` | `axis1_js_norename_d4` | `alias` | Or:0.1366 / Sh:0.2453 | Or:0.4781 / Sh:0.0628 | Or:0.2400 / Sh:0.4439 | Or:0.4479 / Sh:0.0634 |
| `axis1_qwen7b_inst` | `axis1_js_ren_d4` | `orig` | Or:0.3117 / Sh:0.1612 | Or:0.5871 / Sh:0.0396 | Or:0.3075 / Sh:0.3057 | Or:0.5775 / Sh:0.0364 |
| `axis1_qwen7b_inst` | `axis1_js_ren_d4` | `alias` | Or:0.1236 / Sh:0.1596 | Or:0.3055 / Sh:0.0466 | Or:0.1156 / Sh:0.3290 | Or:0.2879 / Sh:0.0479 |
| `axis1_qwen7b_inst` | `axis1_py_ren_d4` | `orig` | Or:0.0002 / Sh:0.0080 | Or:0.0001 / Sh:0.0002 | Or:0.0052 / Sh:0.0396 | Or:0.0001 / Sh:0.0001 |
| `axis1_qwen7b_inst` | `axis1_py_ren_d4` | `alias` | Or:0.0009 / Sh:0.0051 | Or:0.0004 / Sh:0.0001 | Or:0.0234 / Sh:0.0835 | Or:0.0003 / Sh:0.0001 |
| `axis1_qwen7b_inst` | `axis1_rs_adapt_d4` | `orig` | Or:0.7800 / Sh:0.2457 | Or:0.9413 / Sh:0.0872 | Or:0.2171 / Sh:0.1755 | Or:0.9195 / Sh:0.0726 |
| `axis1_qwen7b_inst` | `axis1_rs_adapt_d4` | `alias` | Or:0.5649 / Sh:0.3245 | Or:0.8223 / Sh:0.1212 | Or:0.2635 / Sh:0.3108 | Or:0.8220 / Sh:0.1266 |
| `axis1_qwen7b_inst` | `axis1_rs_bare_d4` | `orig` | Or:0.0007 / Sh:0.0322 | Or:0.0018 / Sh:0.0008 | Or:0.0055 / Sh:0.0544 | Or:0.0017 / Sh:0.0011 |
| `axis1_qwen7b_inst` | `axis1_rs_bare_d4` | `alias` | Or:0.0001 / Sh:0.0494 | Or:0.0000 / Sh:0.0009 | Or:0.0031 / Sh:0.1069 | Or:0.0000 / Sh:0.0009 |
| `axis1_qwen7b_inst` | `axis1_rs_cross_d4` | `orig` | Or:0.1667 / Sh:0.1362 | Or:0.2705 / Sh:0.0080 | Or:0.1366 / Sh:0.1773 | Or:0.2479 / Sh:0.0067 |
| `axis1_qwen7b_inst` | `axis1_rs_cross_d4` | `alias` | Or:0.0078 / Sh:0.1079 | Or:0.0135 / Sh:0.0033 | Or:0.0087 / Sh:0.1386 | Or:0.0207 / Sh:0.0043 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d1` | `orig` | Or:0.8310 / Sh:0.2197 | Or:0.8481 / Sh:0.0231 | Or:0.4928 / Sh:0.3411 | Or:0.8572 / Sh:0.0213 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d1` | `alias` | Or:0.4072 / Sh:0.3262 | Or:0.4632 / Sh:0.0263 | Or:0.1510 / Sh:0.5728 | Or:0.5138 / Sh:0.0314 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d2` | `orig` | Or:0.5888 / Sh:0.1925 | Or:0.8245 / Sh:0.0244 | Or:0.1480 / Sh:0.2484 | Or:0.7828 / Sh:0.0207 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d2` | `alias` | Or:0.3030 / Sh:0.3138 | Or:0.5814 / Sh:0.0364 | Or:0.0436 / Sh:0.4028 | Or:0.4906 / Sh:0.0355 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d4` | `orig` | Or:0.5127 / Sh:0.1957 | Or:0.8263 / Sh:0.0554 | Or:0.2480 / Sh:0.2067 | Or:0.8347 / Sh:0.0536 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d4` | `alias` | Or:0.4012 / Sh:0.3197 | Or:0.6597 / Sh:0.0756 | Or:0.1454 / Sh:0.3110 | Or:0.5826 / Sh:0.0713 |
| `axis2_qwen7b_base` | `axis2_clean` | `orig` | Or:1.0000 / Sh:0.3654 | Or:1.0000 / Sh:0.2786 | Or:1.0000 / Sh:0.4769 | Or:1.0000 / Sh:0.2001 |
| `axis2_qwen7b_base` | `axis2_clean` | `alias` | Or:1.0000 / Sh:0.1334 | Or:1.0000 / Sh:0.0352 | Or:1.0000 / Sh:0.3808 | Or:1.0000 / Sh:0.0453 |
| `axis2_qwen7b_base` | `axis2_js_ren_d4` | `orig` | Or:0.1661 / Sh:0.2062 | Or:0.4553 / Sh:0.2508 | Or:0.2931 / Sh:0.3850 | Or:0.4706 / Sh:0.2247 |
| `axis2_qwen7b_base` | `axis2_js_ren_d4` | `alias` | Or:0.3698 / Sh:0.2728 | Or:0.6233 / Sh:0.2629 | Or:0.4111 / Sh:0.4343 | Or:0.6109 / Sh:0.2689 |
| `axis2_qwen7b_base` | `axis2_rust_mod_d4` | `orig` | Or:0.0828 / Sh:0.1359 | Or:0.2512 / Sh:0.1856 | Or:0.0995 / Sh:0.1699 | Or:0.2877 / Sh:0.1815 |
| `axis2_qwen7b_base` | `axis2_rust_mod_d4` | `alias` | Or:0.2174 / Sh:0.1384 | Or:0.4614 / Sh:0.1683 | Or:0.2267 / Sh:0.2141 | Or:0.4626 / Sh:0.1878 |
| `axis3_deepseek67b` | `axis3_clean` | `orig` | Or:1.0000 / Sh:0.3942 | Or:1.0000 / Sh:0.0292 | Or:1.0000 / Sh:0.8275 | Or:1.0000 / Sh:0.0313 |
| `axis3_deepseek67b` | `axis3_clean` | `alias` | Or:1.0000 / Sh:0.0944 | Or:1.0000 / Sh:0.0047 | Or:1.0000 / Sh:0.4905 | Or:1.0000 / Sh:0.0048 |
| `axis3_deepseek67b` | `axis3_js_ren_d4` | `orig` | Or:0.0127 / Sh:0.1843 | Or:0.2096 / Sh:0.0176 | Or:0.0498 / Sh:0.6858 | Or:0.2512 / Sh:0.0203 |
| `axis3_deepseek67b` | `axis3_js_ren_d4` | `alias` | Or:0.0950 / Sh:0.0502 | Or:0.4063 / Sh:0.0036 | Or:0.0591 / Sh:0.2740 | Or:0.3852 / Sh:0.0034 |
| `axis3_deepseek67b` | `axis3_rust_mod_d4` | `orig` | Or:0.0051 / Sh:0.1057 | Or:0.0876 / Sh:0.0089 | Or:0.0153 / Sh:0.5823 | Or:0.0848 / Sh:0.0093 |
| `axis3_deepseek67b` | `axis3_rust_mod_d4` | `alias` | Or:0.0341 / Sh:0.0370 | Or:0.1106 / Sh:0.0015 | Or:0.0266 / Sh:0.2816 | Or:0.1052 / Sh:0.0015 |
| `axis4_qwen15b_fullft` | `axis4_clean` | `orig` | Or:1.0000 / Sh:0.3815 | Or:1.0000 / Sh:0.3451 | Or:1.0000 / Sh:0.6660 | Or:1.0000 / Sh:0.3509 |
| `axis4_qwen15b_fullft` | `axis4_clean` | `alias` | Or:1.0000 / Sh:0.5216 | Or:1.0000 / Sh:0.3797 | Or:1.0000 / Sh:0.7078 | Or:1.0000 / Sh:0.4055 |
| `axis4_qwen15b_fullft` | `axis4_js_ren_d4` | `orig` | Or:0.0003 / Sh:0.0416 | Or:0.0002 / Sh:0.0563 | Or:0.0014 / Sh:0.1810 | Or:0.0001 / Sh:0.0575 |
| `axis4_qwen15b_fullft` | `axis4_js_ren_d4` | `alias` | Or:0.0002 / Sh:0.0769 | Or:0.0003 / Sh:0.0879 | Or:0.0004 / Sh:0.1844 | Or:0.0003 / Sh:0.0984 |
| `axis4_qwen15b_fullft` | `axis4_rust_mod_d4` | `orig` | Or:0.0568 / Sh:0.1833 | Or:0.0215 / Sh:0.1524 | Or:0.0480 / Sh:0.4180 | Or:0.0102 / Sh:0.1392 |
| `axis4_qwen15b_fullft` | `axis4_rust_mod_d4` | `alias` | Or:0.0019 / Sh:0.1483 | Or:0.0039 / Sh:0.1533 | Or:0.0093 / Sh:0.3685 | Or:0.0052 / Sh:0.1762 |
