# EASE 2027 Full Paper — Comprehensive Results Summary (N = 60 Canaries)

## 1. Gate 1 — Cross-Language Laundering Survival (RQ1)

| File | Lang | Mode | Model | Survival | TB | BC | CS | Calls |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `gate1_js_anchored.json` | javascript | test_anchored | `us.anthropic.claude-sonnet-4-6` | **100.0%** | 20/20 | 20/20 | 20/20 | 60 |
| `gate1_py_anchored.json` | python | test_anchored | `deepseek-ai/deepseek-coder-6.7b-instruct` | **93.3%** | 17/20 | 19/20 | 20/20 | 69 |
| `gate1_rust_adaptive.json` | rust | adaptive_normalizer | `us.anthropic.claude-sonnet-4-6` | **96.7%** | 19/20 | 20/20 | 19/20 | 60 |
| `gate1_rust_anchored.json` | rust | test_anchored | `us.anthropic.claude-sonnet-4-6` | **100.0%** | 20/20 | 20/20 | 20/20 | 61 |
| `gate1_rust_anchored_cross.json` | rust | test_anchored | `us.meta.llama3-3-70b-instruct-v1:0` | **91.7%** | 17/20 | 20/20 | 18/20 | 85 |

## 2. Black-Box Auditing Limits & Measurement Pitfalls (RQ2)

| File | Lang | Mode | Alias? | Valid | Min Branch | Balanced | Uncond $\Delta D$ (p) | Cond $\Delta D$ (p) | Null FPR@0.05 |
| --- | --- | --- | :---: | ---: | ---: | ---: | --- | --- | ---: |
| `bb_axis1_base_js_neutral.json` | javascript | neutral | N | 83.6% | 3.1% | 5/60 | — | — | 0.0600 |
| `bb_axis1_base_js_sobe.json` | javascript | sobe | N | 89.5% | 13.6% | 16/60 | — | — | 0.0575 |
| `bb_axis1_clean_js_alias.json` | javascript | sobe | Y | 87.1% | 12.5% | 17/60 | — | — | 0.0525 |
| `bb_axis1_clean_js_sobe.json` | javascript | sobe | N | 87.7% | 14.0% | 17/60 | — | — | 0.0475 |
| `bb_axis1_clean_py_sobe.json` | python | sobe | N | 55.0% | 16.8% | 10/60 | — | — | 0.0425 |
| `bb_axis1_js_norename_d4.json` | javascript | sobe | N | 88.3% | 13.5% | 16/60 | +0.0224 (0.3210) | +0.0446 (0.1885) | 0.0475 |
| `bb_axis1_js_ren_d4.json` | javascript | sobe | N | 90.7% | 13.2% | 19/60 | +0.0339 (0.1817) | +0.0514 (0.0968) | 0.0500 |
| `bb_axis1_js_ren_d4_alias.json` | javascript | sobe | Y | 90.1% | 14.9% | 19/60 | +0.0161 (0.3476) | -0.0056 (0.5517) | 0.0425 |
| `bb_axis1_py_ren_d4.json` | python | sobe | N | 63.0% | 15.0% | 12/60 | -0.0073 (0.6072) | -0.0174 (0.6534) | 0.0500 |
| `bb_axis1_rs_bare_d4.json` | javascript | sobe | N | 90.3% | 14.6% | 16/60 | +0.0323 (0.0790) | +0.0346 (0.1136) | 0.0500 |
| `bb_axis1_rs_mod_d4.json` | javascript | sobe | N | 91.2% | 15.0% | 19/60 | +0.0068 (0.4277) | +0.0055 (0.4494) | 0.0450 |
| `bb_axis4_clean_js_sobe.json` | javascript | sobe | N | 60.1% | 13.5% | 7/60 | — | — | 0.0425 |
| `bb_axis4_js_ren_d4.json` | javascript | sobe | N | 65.2% | 14.1% | 13/60 | +0.0396 (0.0542) | +0.0747 (0.0585) | 0.0525 |

## 3. Shrinkage-Calibrated Log-Prob Recovery Across All Axes (RQ3 & RQ4)

### Axis: `axis1_qwen7b_inst`

| Tag | Query | Standalone (p, N) | Naive vs Base (p) | **Shrinkage vs Base ($\hat{\beta}$, $\Delta$, p, N)** | Oracle vs Clean (p, N) | Surv vs Placebo (Shrinkage p) |
| --- | :---: | --- | --- | --- | --- | --- |
| `axis1_clean` | `orig` | -0.01198 (0.7554, N=-1) | +0.00882 (0.0902) | **b=0.86, +0.00599 (p=0.1665, N=792)** | +0.00000 (1.0000, N=-1) | — |
| `axis1_clean` | `alias` | -0.01372 (0.8190, N=-1) | +0.00557 (0.1803) | **b=0.80, +0.00167 (p=0.3652, N=6452)** | +0.00000 (1.0000, N=-1) | — |
| `axis1_js_norename_d4` | `orig` | -0.00959 (0.7156, N=-1) | +0.01121 (0.0746) | **b=0.82, +0.00741 (p=0.1466, N=678)** | +0.00239 (0.2096, N=1178) | — |
| `axis1_js_norename_d4` | `alias` | -0.01073 (0.7659, N=-1) | +0.00856 (0.1129) | **b=0.77, +0.00405 (p=0.2402, N=1493)** | +0.00299 (0.1189, N=548) | — |
| `axis1_js_ren_d4` | `orig` | -0.01086 (0.7381, N=-1) | +0.00995 (0.0757) | **b=0.85, +0.00676 (p=0.1444, N=671)** | +0.00112 (0.2916, N=2522) | — |
| `axis1_js_ren_d4` | `alias` | -0.01051 (0.7481, N=-1) | +0.00877 (0.0737) | **b=0.83, +0.00544 (p=0.1508, N=712)** | +0.00321 (0.1026, N=482) | — |
| `axis1_py_ren_d4` | `orig` | +0.00086 (0.4809, N=258386) | +0.02166 (0.0037) | **b=0.76, +0.01659 (p=0.0080, N=125)** | +0.01284 (0.0002, N=63) | S(n=56): p=0.0076 vs P(n=4): p=0.4375 |
| `axis1_py_ren_d4` | `alias` | +0.00179 (0.4468, N=38041) | +0.02108 (0.0069) | **b=0.62, +0.01378 (p=0.0052, N=111)** | +0.01551 (0.0009, N=81) | S(n=56): p=0.0042 vs P(n=4): p=0.8750 |
| `axis1_rs_adapt_d4` | `orig` | -0.01439 (0.7768, N=-1) | +0.00641 (0.1804) | **b=0.93, +0.00501 (p=0.2366, N=1456)** | -0.00241 (0.8079, N=-1) | S(n=58): p=0.1705 vs P(n=2): p=1.0000 |
| `axis1_rs_adapt_d4` | `alias` | -0.01393 (0.7910, N=-1) | +0.00536 (0.2113) | **b=0.89, +0.00315 (p=0.3112, N=3037)** | -0.00021 (0.5271, N=-1) | S(n=58): p=0.2569 vs P(n=2): p=0.7500 |
| `axis1_rs_bare_d4` | `orig` | -0.00488 (0.6173, N=-1) | +0.01592 (0.0130) | **b=0.82, +0.01220 (p=0.0293, N=208)** | +0.00710 (0.0008, N=74) | — |
| `axis1_rs_bare_d4` | `alias` | -0.00539 (0.6437, N=-1) | +0.01390 (0.0240) | **b=0.75, +0.00914 (p=0.0510, N=282)** | +0.00833 (0.0001, N=52) | — |
| `axis1_rs_cross_d4` | `orig` | -0.00995 (0.7229, N=-1) | +0.01086 (0.0653) | **b=0.82, +0.00720 (p=0.1306, N=600)** | +0.00203 (0.1913, N=987) | S(n=55): p=0.1511 vs P(n=5): p=0.1875 |
| `axis1_rs_cross_d4` | `alias` | -0.00812 (0.7081, N=-1) | +0.01117 (0.0476) | **b=0.77, +0.00670 (p=0.1039, N=478)** | +0.00560 (0.0062, N=126) | S(n=55): p=0.1179 vs P(n=5): p=0.2500 |
| `axis1_rs_mod_d1` | `orig` | -0.01315 (0.7831, N=-1) | +0.00765 (0.1049) | **b=0.85, +0.00461 (p=0.2031, N=1090)** | -0.00117 (0.8568, N=-1) | — |
| `axis1_rs_mod_d1` | `alias` | -0.01357 (0.8151, N=-1) | +0.00571 (0.1570) | **b=0.81, +0.00199 (p=0.3303, N=3852)** | +0.00015 (0.4268, N=22977) | — |
| `axis1_rs_mod_d2` | `orig` | -0.01250 (0.7627, N=-1) | +0.00830 (0.1035) | **b=0.87, +0.00565 (p=0.1831, N=917)** | -0.00052 (0.6508, N=-1) | — |
| `axis1_rs_mod_d2` | `alias` | -0.01273 (0.7948, N=-1) | +0.00656 (0.1520) | **b=0.80, +0.00276 (p=0.3037, N=2804)** | +0.00099 (0.2343, N=1480) | — |
| `axis1_rs_mod_d4` | `orig` | -0.01187 (0.7455, N=-1) | +0.00894 (0.1078) | **b=0.88, +0.00649 (p=0.1749, N=863)** | +0.00011 (0.4775, N=243909) | — |
| `axis1_rs_mod_d4` | `alias` | -0.01307 (0.7907, N=-1) | +0.00622 (0.1843) | **b=0.83, +0.00284 (p=0.3223, N=3533)** | +0.00065 (0.3977, N=11644) | — |

### Axis: `axis2_qwen7b_base`

| Tag | Query | Standalone (p, N) | Naive vs Base (p) | **Shrinkage vs Base ($\hat{\beta}$, $\Delta$, p, N)** | Oracle vs Clean (p, N) | Surv vs Placebo (Shrinkage p) |
| --- | :---: | --- | --- | --- | --- | --- |
| `axis2_clean` | `orig` | -0.00153 (0.5578, N=-1) | +0.00153 (0.3158) | **b=0.97, +0.00142 (p=0.3263, N=3583)** | +0.00000 (1.0000, N=-1) | — |
| `axis2_clean` | `alias` | -0.00148 (0.5570, N=-1) | +0.00238 (0.1270) | **b=0.92, +0.00207 (p=0.1286, N=578)** | +0.00000 (1.0000, N=-1) | — |
| `axis2_js_ren_d4` | `orig` | +0.00251 (0.4274, N=20752) | +0.00557 (0.1915) | **b=0.98, +0.00552 (p=0.1935, N=970)** | +0.00404 (0.1674, N=796) | — |
| `axis2_js_ren_d4` | `alias` | +0.00032 (0.4951, N=1047261) | +0.00417 (0.2484) | **b=0.85, +0.00359 (p=0.2723, N=1977)** | +0.00180 (0.3702, N=6397) | — |
| `axis2_rust_mod_d4` | `orig` | +0.00413 (0.3820, N=8106) | +0.00719 (0.1315) | **b=1.02, +0.00726 (p=0.1286, N=567)** | +0.00566 (0.0872, N=400) | — |
| `axis2_rust_mod_d4` | `alias` | +0.00220 (0.4296, N=22556) | +0.00605 (0.1188) | **b=0.90, +0.00568 (p=0.1284, N=572)** | +0.00368 (0.2004, N=1014) | — |

### Axis: `axis3_deepseek67b`

| Tag | Query | Standalone (p, N) | Naive vs Base (p) | **Shrinkage vs Base ($\hat{\beta}$, $\Delta$, p, N)** | Oracle vs Clean (p, N) | Surv vs Placebo (Shrinkage p) |
| --- | :---: | --- | --- | --- | --- | --- |
| `axis3_clean` | `orig` | -0.00300 (0.6000, N=-1) | +0.00303 (0.3358) | **b=0.65, +0.00093 (p=0.3984, N=10989)** | +0.00000 (1.0000, N=-1) | — |
| `axis3_clean` | `alias` | -0.00379 (0.6199, N=-1) | +0.00959 (0.0818) | **b=0.67, +0.00524 (p=0.0885, N=419)** | +0.00000 (1.0000, N=-1) | — |
| `axis3_js_ren_d4` | `orig` | -0.00050 (0.5223, N=-1) | +0.00553 (0.2208) | **b=0.66, +0.00346 (p=0.1772, N=881)** | +0.00251 (0.0103, N=136) | — |
| `axis3_js_ren_d4` | `alias` | -0.00212 (0.5677, N=-1) | +0.01125 (0.0491) | **b=0.69, +0.00715 (p=0.0461, N=266)** | +0.00167 (0.0845, N=398) | — |
| `axis3_rust_mod_d4` | `orig` | +0.00049 (0.4908, N=484148) | +0.00652 (0.1812) | **b=0.65, +0.00439 (p=0.0955, N=438)** | +0.00349 (0.0035, N=119) | — |
| `axis3_rust_mod_d4` | `alias` | -0.00191 (0.5628, N=-1) | +0.01147 (0.0477) | **b=0.67, +0.00710 (p=0.0354, N=230)** | +0.00188 (0.0400, N=248) | — |

### Axis: `axis4_qwen15b_fullft`

| Tag | Query | Standalone (p, N) | Naive vs Base (p) | **Shrinkage vs Base ($\hat{\beta}$, $\Delta$, p, N)** | Oracle vs Clean (p, N) | Surv vs Placebo (Shrinkage p) |
| --- | :---: | --- | --- | --- | --- | --- |
| `axis4_clean` | `orig` | +0.00485 (0.3652, N=6162) | +0.00037 (0.4521) | **b=0.88, +0.00091 (p=0.3788, N=7381)** | +0.00000 (1.0000, N=-1) | — |
| `axis4_clean` | `alias` | +0.00347 (0.4118, N=13823) | -0.00052 (0.5641) | **b=0.89, -0.00009 (p=0.5127, N=-1)** | +0.00000 (1.0000, N=-1) | — |
| `axis4_js_ren_d4` | `orig` | +0.00931 (0.2575, N=1745) | +0.00483 (0.0870) | **b=0.90, +0.00530 (p=0.0486, N=271)** | +0.00446 (0.0005, N=67) | — |
| `axis4_js_ren_d4` | `alias` | +0.00819 (0.2957, N=2574) | +0.00420 (0.1197) | **b=0.90, +0.00458 (p=0.0788, N=370)** | +0.00472 (0.0004, N=63) | — |
| `axis4_rust_mod_d4` | `orig` | +0.00672 (0.3164, N=3210) | +0.00225 (0.2803) | **b=0.87, +0.00282 (p=0.2077, N=1102)** | +0.00187 (0.0940, N=439) | — |
| `axis4_rust_mod_d4` | `alias` | +0.00710 (0.3202, N=3348) | +0.00312 (0.1904) | **b=0.89, +0.00354 (p=0.1335, N=589)** | +0.00364 (0.0016, N=84) | — |

## 4. Cross-Reference Stress Test (Mismatched Public Reference Model)

| Suspect Tag (Axis) | Mismatched Base Ref (Axis) | Query | Shrinkage $\hat{\beta}$ | $\Delta$LP | p-value | Pearson $r$ |
| --- | --- | :---: | ---: | ---: | ---: | ---: |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 1.28 | -0.00806 | 0.8139 | 0.8365 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.11 | -0.00944 | 0.8908 | 0.8291 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.65 | -0.00808 | 0.7356 | 0.6084 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.70 | -0.00433 | 0.6858 | 0.7636 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.69 | -0.01508 | 0.8622 | 0.5181 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.72 | -0.01658 | 0.9549 | 0.6846 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 1.26 | -0.00699 | 0.7835 | 0.8287 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.15 | -0.00609 | 0.7684 | 0.8118 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.64 | -0.00702 | 0.7087 | 0.5941 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.73 | -0.00069 | 0.5282 | 0.7649 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.68 | -0.01389 | 0.8451 | 0.5008 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.75 | -0.01350 | 0.9064 | 0.6813 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 1.30 | -0.00789 | 0.7867 | 0.8144 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.11 | -0.00880 | 0.8211 | 0.7676 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.65 | -0.00797 | 0.7185 | 0.5761 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.70 | -0.00369 | 0.6380 | 0.7083 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.67 | -0.01485 | 0.8395 | 0.4637 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.69 | -0.01582 | 0.9125 | 0.6003 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.52 | +0.00927 | 0.0723 | 0.7928 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.54 | +0.00898 | 0.0421 | 0.8385 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.45 | +0.00121 | 0.4425 | 0.6240 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.55 | +0.00587 | 0.1399 | 0.8363 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.51 | -0.00381 | 0.6705 | 0.5668 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.61 | -0.00390 | 0.7720 | 0.8326 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.51 | +0.01302 | 0.0733 | 0.6780 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.51 | +0.01008 | 0.0824 | 0.7239 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.39 | +0.00488 | 0.3303 | 0.4539 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.51 | +0.00710 | 0.1711 | 0.7079 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.43 | +0.00057 | 0.4812 | 0.3980 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.50 | -0.00169 | 0.5824 | 0.6035 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.54 | +0.01537 | 0.0401 | 0.7115 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.53 | +0.01244 | 0.0360 | 0.7509 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.42 | +0.00664 | 0.2790 | 0.4726 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.52 | +0.00920 | 0.1068 | 0.7190 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.45 | +0.00210 | 0.4304 | 0.4127 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.53 | +0.00007 | 0.4998 | 0.6351 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.48 | +0.00705 | 0.2053 | 0.6382 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.56 | +0.00706 | 0.1727 | 0.7462 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.83 | -0.00046 | 0.5276 | 0.6875 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 0.95 | -0.00013 | 0.5109 | 0.8660 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.70 | -0.00615 | 0.8431 | 0.8123 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.71 | -0.00664 | 0.9117 | 0.8904 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.48 | +0.00957 | 0.1357 | 0.6279 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.57 | +0.00889 | 0.1309 | 0.7276 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.84 | +0.00207 | 0.4025 | 0.6848 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 0.98 | +0.00164 | 0.3974 | 0.8603 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.71 | -0.00365 | 0.7183 | 0.8038 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.73 | -0.00505 | 0.8317 | 0.8835 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.48 | +0.01040 | 0.1077 | 0.6341 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.56 | +0.00887 | 0.1190 | 0.7387 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.83 | +0.00302 | 0.3542 | 0.6915 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 0.95 | +0.00175 | 0.3843 | 0.8648 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.69 | -0.00262 | 0.6683 | 0.8100 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.71 | -0.00473 | 0.8172 | 0.8763 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.54 | +0.01602 | 0.0417 | 0.6413 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.64 | +0.01575 | 0.0397 | 0.7128 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.97 | +0.00782 | 0.1639 | 0.7462 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.11 | +0.00775 | 0.1070 | 0.8680 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.64 | +0.00869 | 0.1202 | 0.7818 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.71 | +0.01299 | 0.0378 | 0.8189 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.54 | +0.02052 | 0.0168 | 0.6191 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.63 | +0.02036 | 0.0164 | 0.6785 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.99 | +0.01234 | 0.0633 | 0.7412 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.12 | +0.01252 | 0.0270 | 0.8517 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.65 | +0.01321 | 0.0385 | 0.7713 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.71 | +0.01771 | 0.0120 | 0.7945 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.52 | +0.01763 | 0.0313 | 0.6166 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.63 | +0.01927 | 0.0191 | 0.6912 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.97 | +0.00971 | 0.1083 | 0.7497 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.12 | +0.01143 | 0.0331 | 0.8655 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.63 | +0.01054 | 0.0779 | 0.7757 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.72 | +0.01669 | 0.0121 | 0.8145 |

## 5. Target-Language Canonical Gray-Box Control (M2 Option A)

# M2 Option A: Target-Language Canonical Gray-Box Auditing (Axis 1)

- **Ax1 Rust Mod (d=4) -> Rust [orig]** (n_ver=44/60): Stand `-0.02191` (`p=0.8564`) | Oracle `+0.00161` (`p=0.3451`, N=4559) | Shrink `1.01, -0.01502` (`p=0.9820`, N=-1)
- **Ax1 Rust Mod (d=4) -> Rust [alias]** (n_ver=44/60): Stand `-0.02095` (`p=0.8716`) | Oracle `+0.00243` (`p=0.2792`, N=2183) | Shrink `1.01, -0.01325` (`p=0.9818`, N=-1)
- **Ax1 Rust Bare (d=4) -> Rust [orig]** (n_ver=44/60): Stand `-0.01425` (`p=0.7576`) | Oracle `+0.00927` (`p=0.0065`, N=126) | Shrink `1.00, -0.00748` (`p=0.8444`, N=-1)
- **Ax1 Rust Bare (d=4) -> Rust [alias]** (n_ver=44/60): Stand `-0.01703` (`p=0.8156`) | Oracle `+0.00635` (`p=0.0429`, N=256) | Shrink `1.02, -0.00922` (`p=0.9177`, N=-1)
- **Ax1 Rust Cross (d=4) -> Rust [orig]** (n_ver=44/60): Stand `-0.01592` (`p=0.7974`) | Oracle `+0.00760` (`p=0.0820`, N=386) | Shrink `0.94, -0.00955` (`p=0.9018`, N=-1)
- **Ax1 Rust Cross (d=4) -> Rust [alias]** (n_ver=44/60): Stand `-0.01464` (`p=0.8103`) | Oracle `+0.00874` (`p=0.0599`, N=307) | Shrink `0.90, -0.00778` (`p=0.8927`, N=-1)
- **Ax1 JS Ren (d=4) -> JS [orig]** (n_ver=56/60): Stand `-0.03263` (`p=0.9059`) | Oracle `+0.00150` (`p=0.3469`, N=5067) | Shrink `1.27, -0.00825` (`p=0.8577`, N=-1)
- **Ax1 JS Ren (d=4) -> JS [alias]** (n_ver=56/60): Stand `-0.02697` (`p=0.8953`) | Oracle `+0.00551` (`p=0.2038`, N=1082) | Shrink `1.08, -0.01012` (`p=0.8852`, N=-1)
