# EASE 2027 Full Paper — Comprehensive Results Summary (N = 60 Canaries)

## 1. Gate 1 — Cross-Language Laundering Survival (RQ1)

| File | Lang | Mode | Model | Survival | TB | BC | CS | Calls |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `gate1_js_anchored.json` | javascript | test_anchored | `us.anthropic.claude-sonnet-4-6` | **100.0%** | 20/20 | 20/20 | 20/20 | 60 |
| `gate1_js_anchored_s2028.json` | javascript | test_anchored | `us.anthropic.claude-sonnet-4-6` | **100.0%** | 20/20 | 20/20 | 20/20 | 35 |
| `gate1_py_anchored.json` | python | test_anchored | `deepseek-ai/deepseek-coder-6.7b-instruct` | **93.3%** | 17/20 | 19/20 | 20/20 | 69 |
| `gate1_py_anchored_claude.json` | python | test_anchored | `us.anthropic.claude-sonnet-4-6` | **100.0%** | 20/20 | 20/20 | 20/20 | 60 |
| `gate1_rust_adaptive.json` | rust | adaptive_normalizer | `us.anthropic.claude-sonnet-4-6` | **96.7%** | 19/20 | 20/20 | 19/20 | 60 |
| `gate1_rust_anchored.json` | rust | test_anchored | `us.anthropic.claude-sonnet-4-6` | **100.0%** | 20/20 | 20/20 | 20/20 | 61 |
| `gate1_rust_anchored_cross.json` | rust | test_anchored | `us.meta.llama3-3-70b-instruct-v1:0` | **91.7%** | 17/20 | 20/20 | 18/20 | 85 |
| `gate1_rust_anchored_s2028.json` | rust | test_anchored | `us.anthropic.claude-sonnet-4-6` | **100.0%** | 20/20 | 20/20 | 20/20 | 35 |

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
| `axis1_clean` | `orig` | -0.01202 (0.7561, N=-1) | +0.00828 (0.1044) | **b=0.86, +0.00554 (p=0.1840, N=933)** | +0.00000 (1.0000, N=-1) | — |
| `axis1_clean` | `alias` | -0.01354 (0.8157, N=-1) | +0.00560 (0.1788) | **b=0.80, +0.00171 (p=0.3618, N=6126)** | +0.00000 (1.0000, N=-1) | — |
| `axis1_js_norename_d4` | `orig` | -0.00969 (0.7171, N=-1) | +0.01061 (0.0842) | **b=0.82, +0.00697 (p=0.1592, N=754)** | +0.00233 (0.2154, N=1252) | — |
| `axis1_js_norename_d4` | `alias` | -0.01073 (0.7659, N=-1) | +0.00841 (0.1160) | **b=0.77, +0.00395 (p=0.2453, N=1558)** | +0.00281 (0.1366, N=636) | — |
| `axis1_js_ren_d4` | `orig` | -0.01098 (0.7401, N=-1) | +0.00931 (0.0877) | **b=0.85, +0.00627 (p=0.1612, N=771)** | +0.00103 (0.3117, N=3190) | — |
| `axis1_js_ren_d4` | `alias` | -0.01058 (0.7498, N=-1) | +0.00856 (0.0781) | **b=0.83, +0.00524 (p=0.1596, N=759)** | +0.00297 (0.1236, N=572) | — |
| `axis1_py_claude_d4` | `orig` | -0.00882 (0.6959, N=-1) | +0.01147 (0.0586) | **b=0.84, +0.00824 (p=0.1115, N=507)** | +0.00319 (0.0519, N=284) | — |
| `axis1_py_claude_d4` | `alias` | -0.00808 (0.7283, N=-1) | +0.01106 (0.0768) | **b=0.68, +0.00502 (p=0.1702, N=820)** | +0.00546 (0.0644, N=326) | — |
| `axis1_py_ren_d4` | `orig` | +0.00098 (0.4778, N=201843) | +0.02127 (0.0038) | **b=0.76, +0.01640 (p=0.0080, N=125)** | +0.01299 (0.0002, N=60) | S(n=56): p=0.0076 vs P(n=4): p=0.3750 |
| `axis1_py_ren_d4` | `alias` | +0.00189 (0.4442, N=34123) | +0.02103 (0.0069) | **b=0.62, +0.01381 (p=0.0051, N=110)** | +0.01544 (0.0009, N=82) | S(n=56): p=0.0041 vs P(n=4): p=0.8125 |
| `axis1_rs_adapt_d4` | `orig` | -0.01417 (0.7742, N=-1) | +0.00612 (0.1907) | **b=0.93, +0.00477 (p=0.2457, N=1590)** | -0.00215 (0.7800, N=-1) | S(n=58): p=0.1759 vs P(n=2): p=1.0000 |
| `axis1_rs_adapt_d4` | `alias` | -0.01405 (0.7929, N=-1) | +0.00509 (0.2209) | **b=0.89, +0.00291 (p=0.3245, N=3524)** | -0.00051 (0.5649, N=-1) | S(n=58): p=0.2706 vs P(n=2): p=0.7500 |
| `axis1_rs_bare_d4` | `orig` | -0.00481 (0.6154, N=-1) | +0.01549 (0.0151) | **b=0.82, +0.01188 (p=0.0322, N=219)** | +0.00721 (0.0007, N=73) | — |
| `axis1_rs_bare_d4` | `alias` | -0.00521 (0.6395, N=-1) | +0.01393 (0.0239) | **b=0.75, +0.00920 (p=0.0494, N=277)** | +0.00833 (0.0001, N=54) | — |
| `axis1_rs_cross_d4` | `orig` | -0.00973 (0.7186, N=-1) | +0.01056 (0.0703) | **b=0.82, +0.00700 (p=0.1362, N=628)** | +0.00228 (0.1667, N=817) | S(n=55): p=0.1533 vs P(n=5): p=0.2188 |
| `axis1_rs_cross_d4` | `alias` | -0.00813 (0.7086, N=-1) | +0.01101 (0.0508) | **b=0.77, +0.00658 (p=0.1079, N=495)** | +0.00541 (0.0078, N=133) | S(n=55): p=0.1218 vs P(n=5): p=0.2500 |
| `axis1_rs_mod_d1` | `orig` | -0.01309 (0.7812, N=-1) | +0.00720 (0.1179) | **b=0.86, +0.00426 (p=0.2197, N=1267)** | -0.00108 (0.8310, N=-1) | — |
| `axis1_rs_mod_d1` | `alias` | -0.01336 (0.8114, N=-1) | +0.00578 (0.1558) | **b=0.80, +0.00204 (p=0.3262, N=3685)** | +0.00018 (0.4072, N=13497) | — |
| `axis1_rs_mod_d2` | `orig` | -0.01233 (0.7588, N=-1) | +0.00796 (0.1123) | **b=0.88, +0.00543 (p=0.1925, N=989)** | -0.00031 (0.5888, N=-1) | — |
| `axis1_rs_mod_d2` | `alias` | -0.01280 (0.7961, N=-1) | +0.00634 (0.1596) | **b=0.80, +0.00259 (p=0.3138, N=3158)** | +0.00075 (0.3030, N=2819) | — |
| `axis1_rs_mod_d4` | `orig` | -0.01209 (0.7491, N=-1) | +0.00821 (0.1246) | **b=0.89, +0.00588 (p=0.1957, N=1028)** | -0.00007 (0.5127, N=-1) | — |
| `axis1_rs_mod_d4` | `alias` | -0.01290 (0.7875, N=-1) | +0.00624 (0.1828) | **b=0.82, +0.00288 (p=0.3197, N=3412)** | +0.00064 (0.4012, N=12073) | — |

### Axis: `axis2_qwen7b_base`

| Tag | Query | Standalone (p, N) | Naive vs Base (p) | **Shrinkage vs Base ($\hat{\beta}$, $\Delta$, p, N)** | Oracle vs Clean (p, N) | Surv vs Placebo (Shrinkage p) |
| --- | :---: | --- | --- | --- | --- | --- |
| `axis2_clean` | `orig` | -0.00159 (0.5603, N=-1) | +0.00120 (0.3528) | **b=0.96, +0.00110 (p=0.3654, N=6081)** | +0.00000 (1.0000, N=-1) | — |
| `axis2_clean` | `alias` | -0.00151 (0.5571, N=-1) | +0.00241 (0.1313) | **b=0.92, +0.00209 (p=0.1334, N=603)** | +0.00000 (1.0000, N=-1) | — |
| `axis2_js_ren_d4` | `orig` | +0.00248 (0.4281, N=21165) | +0.00528 (0.2044) | **b=0.98, +0.00524 (p=0.2062, N=1082)** | +0.00407 (0.1661, N=790) | — |
| `axis2_js_ren_d4` | `alias` | +0.00030 (0.4950, N=1163185) | +0.00422 (0.2481) | **b=0.85, +0.00362 (p=0.2728, N=1980)** | +0.00181 (0.3698, N=6378) | — |
| `axis2_rust_mod_d4` | `orig` | +0.00422 (0.3794, N=7749) | +0.00702 (0.1382) | **b=1.02, +0.00708 (p=0.1359, N=602)** | +0.00582 (0.0828, N=383) | — |
| `axis2_rust_mod_d4` | `alias` | +0.00191 (0.4396, N=29799) | +0.00583 (0.1278) | **b=0.90, +0.00544 (p=0.1384, N=622)** | +0.00342 (0.2174, N=1159) | — |

### Axis: `axis3_deepseek67b`

| Tag | Query | Standalone (p, N) | Naive vs Base (p) | **Shrinkage vs Base ($\hat{\beta}$, $\Delta$, p, N)** | Oracle vs Clean (p, N) | Surv vs Placebo (Shrinkage p) |
| --- | :---: | --- | --- | --- | --- | --- |
| `axis3_clean` | `orig` | -0.00295 (0.5981, N=-1) | +0.00306 (0.3351) | **b=0.65, +0.00097 (p=0.3942, N=10130)** | +0.00000 (1.0000, N=-1) | — |
| `axis3_clean` | `alias` | -0.00386 (0.6220, N=-1) | +0.00944 (0.0855) | **b=0.67, +0.00509 (p=0.0944, N=441)** | +0.00000 (1.0000, N=-1) | — |
| `axis3_js_ren_d4` | `orig` | -0.00060 (0.5257, N=-1) | +0.00541 (0.2258) | **b=0.66, +0.00334 (p=0.1843, N=936)** | +0.00235 (0.0127, N=148) | — |
| `axis3_js_ren_d4` | `alias` | -0.00224 (0.5710, N=-1) | +0.01106 (0.0526) | **b=0.69, +0.00697 (p=0.0502, N=280)** | +0.00162 (0.0950, N=435) | — |
| `axis3_rust_mod_d4` | `orig` | +0.00033 (0.4957, N=1071942) | +0.00634 (0.1875) | **b=0.65, +0.00421 (p=0.1057, N=477)** | +0.00328 (0.0051, N=130) | — |
| `axis3_rust_mod_d4` | `alias` | -0.00190 (0.5624, N=-1) | +0.01139 (0.0489) | **b=0.67, +0.00705 (p=0.0370, N=234)** | +0.00196 (0.0341, N=225) | — |

### Axis: `axis4_qwen15b_fullft`

| Tag | Query | Standalone (p, N) | Naive vs Base (p) | **Shrinkage vs Base ($\hat{\beta}$, $\Delta$, p, N)** | Oracle vs Clean (p, N) | Surv vs Placebo (Shrinkage p) |
| --- | :---: | --- | --- | --- | --- | --- |
| `axis4_clean` | `orig` | +0.00466 (0.3704, N=6685) | +0.00038 (0.4533) | **b=0.88, +0.00089 (p=0.3815, N=7827)** | +0.00000 (1.0000, N=-1) | — |
| `axis4_clean` | `alias` | +0.00347 (0.4118, N=13800) | -0.00059 (0.5720) | **b=0.89, -0.00015 (p=0.5216, N=-1)** | +0.00000 (1.0000, N=-1) | — |
| `axis4_js_ren_d4` | `orig` | +0.00937 (0.2568, N=1729) | +0.00509 (0.0752) | **b=0.90, +0.00552 (p=0.0416, N=251)** | +0.00471 (0.0003, N=60) | — |
| `axis4_js_ren_d4` | `alias` | +0.00836 (0.2919, N=2471) | +0.00430 (0.1180) | **b=0.90, +0.00469 (p=0.0769, N=365)** | +0.00489 (0.0002, N=56) | — |
| `axis4_rust_mod_d4` | `orig` | +0.00686 (0.3132, N=3101) | +0.00258 (0.2500) | **b=0.88, +0.00311 (p=0.1833, N=890)** | +0.00220 (0.0568, N=306) | — |
| `axis4_rust_mod_d4` | `alias` | +0.00700 (0.3229, N=3448) | +0.00294 (0.2061) | **b=0.89, +0.00337 (p=0.1483, N=668)** | +0.00353 (0.0019, N=86) | — |

### Axis: `axis4_s2028`

| Tag | Query | Standalone (p, N) | Naive vs Base (p) | **Shrinkage vs Base ($\hat{\beta}$, $\Delta$, p, N)** | Oracle vs Clean (p, N) | Surv vs Placebo (Shrinkage p) |
| --- | :---: | --- | --- | --- | --- | --- |
| `axis4_s2028_clean` | `orig` | -0.01056 (0.7757, N=-1) | +0.00204 (0.2735) | **b=0.89, +0.00065 (p=0.4136, N=14604)** | +0.00000 (1.0000, N=-1) | — |
| `axis4_s2028_clean` | `alias` | -0.01058 (0.7618, N=-1) | +0.00341 (0.1516) | **b=0.89, +0.00189 (p=0.2558, N=1642)** | +0.00000 (1.0000, N=-1) | — |
| `axis4_s2028_js_ren_d4` | `orig` | -0.00728 (0.6982, N=-1) | +0.00532 (0.0642) | **b=0.88, +0.00383 (p=0.1023, N=465)** | +0.00328 (0.0058, N=118) | — |
| `axis4_s2028_js_ren_d4` | `alias` | -0.00825 (0.7084, N=-1) | +0.00575 (0.0373) | **b=0.90, +0.00432 (p=0.0625, N=318)** | +0.00234 (0.0245, N=189) | — |
| `axis4_s2028_rust_mod_d4` | `orig` | -0.00840 (0.7262, N=-1) | +0.00419 (0.1332) | **b=0.88, +0.00268 (p=0.2070, N=1121)** | +0.00216 (0.0579, N=307) | — |
| `axis4_s2028_rust_mod_d4` | `alias` | -0.00842 (0.7143, N=-1) | +0.00557 (0.0490) | **b=0.89, +0.00398 (p=0.0815, N=385)** | +0.00216 (0.0282, N=211) | — |

## 4. Cross-Reference Stress Test (Mismatched Public Reference Model)

| Suspect Tag (Axis) | Mismatched Base Ref (Axis) | Query | Shrinkage $\hat{\beta}$ | $\Delta$LP | p-value | Pearson $r$ |
| --- | --- | :---: | ---: | ---: | ---: | ---: |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 1.28 | -0.00843 | 0.8243 | 0.8358 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.11 | -0.00921 | 0.8836 | 0.8286 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.65 | -0.00813 | 0.7362 | 0.6083 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.70 | -0.00423 | 0.6821 | 0.7641 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.69 | -0.01499 | 0.8607 | 0.5186 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.71 | -0.01645 | 0.9536 | 0.6832 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.69 | -0.01499 | 0.8607 | 0.5186 |
| `axis1_clean` (`axis1_qwen7b_inst`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.71 | -0.01645 | 0.9536 | 0.6832 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 1.27 | -0.00743 | 0.7983 | 0.8295 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.14 | -0.00609 | 0.7686 | 0.8126 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.64 | -0.00715 | 0.7122 | 0.5966 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.73 | -0.00083 | 0.5345 | 0.7666 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.68 | -0.01391 | 0.8457 | 0.5046 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.75 | -0.01362 | 0.9082 | 0.6821 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.68 | -0.01391 | 0.8457 | 0.5046 |
| `axis1_js_ren_d4` (`axis1_qwen7b_inst`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.75 | -0.01362 | 0.9082 | 0.6821 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 1.30 | -0.00844 | 0.8023 | 0.8147 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.11 | -0.00857 | 0.8148 | 0.7664 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.65 | -0.00820 | 0.7243 | 0.5781 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.70 | -0.00360 | 0.6343 | 0.7075 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.67 | -0.01497 | 0.8425 | 0.4683 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.69 | -0.01570 | 0.9106 | 0.5986 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.67 | -0.01497 | 0.8425 | 0.4683 |
| `axis1_rs_mod_d4` (`axis1_qwen7b_inst`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.69 | -0.01570 | 0.9106 | 0.5986 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.52 | +0.00891 | 0.0806 | 0.7919 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.54 | +0.00886 | 0.0441 | 0.8389 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.45 | +0.00112 | 0.4457 | 0.6235 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.55 | +0.00577 | 0.1426 | 0.8360 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.51 | -0.00378 | 0.6706 | 0.5689 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.61 | -0.00397 | 0.7757 | 0.8322 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.51 | -0.00378 | 0.6706 | 0.5689 |
| `axis2_clean` (`axis2_qwen7b_base`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.61 | -0.00397 | 0.7757 | 0.8322 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.51 | +0.01276 | 0.0770 | 0.6793 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.51 | +0.01000 | 0.0841 | 0.7243 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.39 | +0.00485 | 0.3305 | 0.4567 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.51 | +0.00703 | 0.1743 | 0.7063 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.44 | +0.00062 | 0.4797 | 0.4025 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.50 | -0.00173 | 0.5846 | 0.6001 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.44 | +0.00062 | 0.4797 | 0.4025 |
| `axis2_js_ren_d4` (`axis2_qwen7b_base`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.50 | -0.00173 | 0.5846 | 0.6001 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.54 | +0.01521 | 0.0407 | 0.7139 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.53 | +0.01209 | 0.0386 | 0.7541 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.42 | +0.00672 | 0.2764 | 0.4731 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.52 | +0.00887 | 0.1136 | 0.7216 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.46 | +0.00227 | 0.4249 | 0.4142 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.53 | -0.00025 | 0.5155 | 0.6354 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.46 | +0.00227 | 0.4249 | 0.4142 |
| `axis2_rust_mod_d4` (`axis2_qwen7b_base`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.53 | -0.00025 | 0.5155 | 0.6354 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.48 | +0.00687 | 0.2128 | 0.6375 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.56 | +0.00687 | 0.1799 | 0.7444 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.84 | -0.00061 | 0.5350 | 0.6901 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 0.95 | -0.00014 | 0.5125 | 0.8681 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.71 | -0.00597 | 0.8370 | 0.8138 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.71 | -0.00676 | 0.9164 | 0.8909 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.71 | -0.00597 | 0.8370 | 0.8138 |
| `axis3_clean` (`axis3_deepseek67b`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.71 | -0.00676 | 0.9164 | 0.8909 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.48 | +0.00922 | 0.1443 | 0.6286 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.57 | +0.00869 | 0.1376 | 0.7264 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.84 | +0.00176 | 0.4176 | 0.6898 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 0.98 | +0.00160 | 0.4006 | 0.8618 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.71 | -0.00363 | 0.7173 | 0.8059 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.73 | -0.00522 | 0.8404 | 0.8837 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.71 | -0.00363 | 0.7173 | 0.8059 |
| `axis3_js_ren_d4` (`axis3_deepseek67b`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.73 | -0.00522 | 0.8404 | 0.8837 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.48 | +0.00999 | 0.1178 | 0.6335 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.56 | +0.00880 | 0.1221 | 0.7377 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.83 | +0.00265 | 0.3710 | 0.6938 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 0.95 | +0.00183 | 0.3786 | 0.8666 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.70 | -0.00265 | 0.6701 | 0.8105 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.71 | -0.00478 | 0.8210 | 0.8783 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.70 | -0.00265 | 0.6701 | 0.8105 |
| `axis3_rust_mod_d4` (`axis3_deepseek67b`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.71 | -0.00478 | 0.8210 | 0.8783 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.54 | +0.01554 | 0.0466 | 0.6394 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.64 | +0.01565 | 0.0412 | 0.7113 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.97 | +0.00738 | 0.1760 | 0.7498 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.11 | +0.00783 | 0.1035 | 0.8692 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.64 | +0.00847 | 0.1276 | 0.7797 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.71 | +0.01293 | 0.0387 | 0.8188 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.88 | +0.00089 | 0.3815 | 0.9700 |
| `axis4_clean` (`axis4_qwen15b_fullft`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.89 | -0.00015 | 0.5216 | 0.9784 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.54 | +0.02031 | 0.0184 | 0.6170 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.63 | +0.02044 | 0.0162 | 0.6773 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 1.00 | +0.01216 | 0.0651 | 0.7452 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.12 | +0.01277 | 0.0238 | 0.8529 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.65 | +0.01326 | 0.0383 | 0.7715 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.71 | +0.01782 | 0.0115 | 0.7943 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.90 | +0.00552 | 0.0416 | 0.9624 |
| `axis4_js_ren_d4` (`axis4_qwen15b_fullft`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.90 | +0.00469 | 0.0769 | 0.9668 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.53 | +0.01754 | 0.0324 | 0.6167 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.63 | +0.01907 | 0.0204 | 0.6897 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.98 | +0.00961 | 0.1096 | 0.7535 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.12 | +0.01140 | 0.0332 | 0.8662 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.64 | +0.01068 | 0.0757 | 0.7747 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.72 | +0.01652 | 0.0131 | 0.8136 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis4_s2028_base` (`axis4_s2028`) | `orig` | 0.88 | +0.00311 | 0.1833 | 0.9575 |
| `axis4_rust_mod_d4` (`axis4_qwen15b_fullft`) | `axis4_s2028_base` (`axis4_s2028`) | `alias` | 0.89 | +0.00337 | 0.1483 | 0.9684 |
| `axis4_s2028_clean` (`axis4_s2028`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.54 | -0.00002 | 0.4996 | 0.6280 |
| `axis4_s2028_clean` (`axis4_s2028`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.64 | +0.00225 | 0.4023 | 0.7078 |
| `axis4_s2028_clean` (`axis4_s2028`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.98 | +0.00000 | 0.5010 | 0.7439 |
| `axis4_s2028_clean` (`axis4_s2028`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.12 | +0.00049 | 0.4675 | 0.8729 |
| `axis4_s2028_clean` (`axis4_s2028`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.64 | -0.01152 | 0.9412 | 0.7821 |
| `axis4_s2028_clean` (`axis4_s2028`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.71 | -0.01070 | 0.9267 | 0.8205 |
| `axis4_s2028_clean` (`axis4_s2028`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.89 | +0.00065 | 0.4136 | 0.9699 |
| `axis4_s2028_clean` (`axis4_s2028`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.89 | +0.00189 | 0.2558 | 0.9755 |
| `axis4_s2028_js_ren_d4` (`axis4_s2028`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.54 | +0.00342 | 0.3549 | 0.6509 |
| `axis4_s2028_js_ren_d4` (`axis4_s2028`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.64 | +0.00473 | 0.3029 | 0.7118 |
| `axis4_s2028_js_ren_d4` (`axis4_s2028`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 0.99 | +0.00336 | 0.3338 | 0.7615 |
| `axis4_s2028_js_ren_d4` (`axis4_s2028`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.12 | +0.00287 | 0.3278 | 0.8675 |
| `axis4_s2028_js_ren_d4` (`axis4_s2028`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.64 | -0.00824 | 0.8714 | 0.7911 |
| `axis4_s2028_js_ren_d4` (`axis4_s2028`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.72 | -0.00836 | 0.8650 | 0.8175 |
| `axis4_s2028_js_ren_d4` (`axis4_s2028`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.88 | +0.00383 | 0.1023 | 0.9662 |
| `axis4_s2028_js_ren_d4` (`axis4_s2028`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.90 | +0.00432 | 0.0625 | 0.9749 |
| `axis4_s2028_rust_mod_d4` (`axis4_s2028`) | `axis1_base` (`axis1_qwen7b_inst`) | `orig` | 0.55 | +0.00236 | 0.3980 | 0.6546 |
| `axis4_s2028_rust_mod_d4` (`axis4_s2028`) | `axis1_base` (`axis1_qwen7b_inst`) | `alias` | 0.64 | +0.00450 | 0.3073 | 0.7203 |
| `axis4_s2028_rust_mod_d4` (`axis4_s2028`) | `axis2_base` (`axis2_qwen7b_base`) | `orig` | 1.00 | +0.00233 | 0.3804 | 0.7694 |
| `axis4_s2028_rust_mod_d4` (`axis4_s2028`) | `axis2_base` (`axis2_qwen7b_base`) | `alias` | 1.11 | +0.00262 | 0.3357 | 0.8759 |
| `axis4_s2028_rust_mod_d4` (`axis4_s2028`) | `axis3_base` (`axis3_deepseek67b`) | `orig` | 0.64 | -0.00937 | 0.9007 | 0.7890 |
| `axis4_s2028_rust_mod_d4` (`axis4_s2028`) | `axis3_base` (`axis3_deepseek67b`) | `alias` | 0.72 | -0.00853 | 0.8798 | 0.8293 |
| `axis4_s2028_rust_mod_d4` (`axis4_s2028`) | `axis4_base` (`axis4_qwen15b_fullft`) | `orig` | 0.88 | +0.00268 | 0.2070 | 0.9606 |
| `axis4_s2028_rust_mod_d4` (`axis4_s2028`) | `axis4_base` (`axis4_qwen15b_fullft`) | `alias` | 0.89 | +0.00398 | 0.0815 | 0.9737 |

## 5. Target-Language Canonical Gray-Box Control (M2 Option A)

# M2 Option A: Target-Language Canonical Gray-Box Auditing (Axis 1)

- **Ax1 Rust Mod (d=4) -> Rust [orig]** (n_ver=44/60): Stand `-0.02192` (`p=0.8563`) | Oracle `+0.00150` (`p=0.3557`, N=5313) | Shrink `1.02, -0.01489` (`p=0.9821`, N=-1)
- **Ax1 Rust Mod (d=4) -> Rust [alias]** (n_ver=44/60): Stand `-0.02103` (`p=0.8724`) | Oracle `+0.00233` (`p=0.2844`, N=2335) | Shrink `1.01, -0.01342` (`p=0.9828`, N=-1)
- **Ax1 Rust Bare (d=4) -> Rust [orig]** (n_ver=44/60): Stand `-0.01430` (`p=0.7585`) | Oracle `+0.00912` (`p=0.0075`, N=132) | Shrink `1.00, -0.00740` (`p=0.8425`, N=-1)
- **Ax1 Rust Bare (d=4) -> Rust [alias]** (n_ver=44/60): Stand `-0.01706` (`p=0.8160`) | Oracle `+0.00630` (`p=0.0442`, N=261) | Shrink `1.02, -0.00934` (`p=0.9209`, N=-1)
- **Ax1 Rust Cross (d=4) -> Rust [orig]** (n_ver=44/60): Stand `-0.01589` (`p=0.7973`) | Oracle `+0.00753` (`p=0.0842`, N=394) | Shrink `0.94, -0.00941` (`p=0.8988`, N=-1)
- **Ax1 Rust Cross (d=4) -> Rust [alias]** (n_ver=44/60): Stand `-0.01470` (`p=0.8115`) | Oracle `+0.00866` (`p=0.0617`, N=313) | Shrink `0.90, -0.00793` (`p=0.8969`, N=-1)
- **Ax1 JS Ren (d=4) -> JS [orig]** (n_ver=56/60): Stand `-0.03250` (`p=0.9048`) | Oracle `+0.00179` (`p=0.3180`, N=3531) | Shrink `1.27, -0.00792` (`p=0.8481`, N=-1)
- **Ax1 JS Ren (d=4) -> JS [alias]** (n_ver=56/60): Stand `-0.02730` (`p=0.8986`) | Oracle `+0.00498` (`p=0.2285`, N=1344) | Shrink `1.08, -0.01033` (`p=0.8903`, N=-1)
