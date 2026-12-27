# EASE 2027 RENE — Mechanistic Diagnostics Report (N = 60)

## 1. Diagnostic A: Surface Memorization NLL Drop vs. Clean Control

*(Negative $\Delta$NLL = stronger verbatim memorization of trained laundered tokens relative to Clean control)*

| Axis | Tag | $\Delta$NLL `rust_body` (p) | $\Delta$NLL `rust_test` (p) | $\Delta$NLL `rust_cross` (p) | $\Delta$NLL `js_body` (p) |
| --- | --- | --- | --- | --- | --- |
| `axis1_qwen7b_inst` | `axis1_js_norename_d4` | -0.0314 (z=+11.7, p=0.0001) | -0.0383 (z=+17.6, p=0.0001) | -0.0241 (z=+9.2, p=0.0001) | -0.1423 (z=+28.4, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_js_ren_d4` | -0.2845 (z=+17.9, p=0.0001) | -0.0820 (z=+28.5, p=0.0001) | -0.2416 (z=+22.9, p=0.0001) | -0.5393 (z=+26.9, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_adapt_d4` | -0.4587 (z=+16.3, p=0.0001) | -0.1092 (z=+22.3, p=0.0001) | -0.3531 (z=+21.1, p=0.0001) | -0.1294 (z=+18.8, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_bare_d4` | -0.7533 (z=+18.0, p=0.0001) | -0.0659 (z=+26.6, p=0.0001) | -0.5832 (z=+20.7, p=0.0001) | -0.1842 (z=+21.3, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_cross_d4` | -0.4052 (z=+16.1, p=0.0001) | -0.1070 (z=+28.9, p=0.0001) | -0.4410 (z=+24.5, p=0.0001) | -0.1346 (z=+17.6, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d1` | -0.1967 (z=+16.3, p=0.0001) | -0.0605 (z=+34.2, p=0.0001) | -0.1642 (z=+20.9, p=0.0001) | -0.0792 (z=+19.3, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d2` | -0.4101 (z=+16.3, p=0.0001) | -0.1213 (z=+35.3, p=0.0001) | -0.3338 (z=+19.8, p=0.0001) | -0.1173 (z=+22.8, p=0.0001) |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d4` | -0.4888 (z=+17.8, p=0.0001) | -0.1771 (z=+33.1, p=0.0001) | -0.3545 (z=+19.7, p=0.0001) | -0.1378 (z=+19.4, p=0.0001) |
| `axis2_qwen7b_base` | `axis2_js_ren_d4` | -0.2747 (z=+19.2, p=0.0001) | -0.1070 (z=+28.7, p=0.0001) | -0.2365 (z=+23.8, p=0.0001) | -0.5646 (z=+26.5, p=0.0001) |
| `axis2_qwen7b_base` | `axis2_rust_mod_d4` | -0.5617 (z=+18.1, p=0.0001) | -0.2374 (z=+31.2, p=0.0001) | -0.4141 (z=+20.6, p=0.0001) | -0.1910 (z=+22.3, p=0.0001) |
| `axis3_deepseek67b` | `axis3_js_ren_d4` | -0.1268 (z=+17.2, p=0.0001) | -0.0419 (z=+32.4, p=0.0001) | -0.1104 (z=+19.5, p=0.0001) | -0.3803 (z=+23.6, p=0.0001) |
| `axis3_deepseek67b` | `axis3_rust_mod_d4` | -0.4226 (z=+19.1, p=0.0001) | -0.1019 (z=+34.7, p=0.0001) | -0.3448 (z=+21.7, p=0.0001) | -0.1905 (z=+20.2, p=0.0001) |
| `axis4_qwen15b_fullft` | `axis4_js_ren_d4` | -0.1764 (z=+18.1, p=0.0001) | -0.0562 (z=+32.1, p=0.0001) | -0.1536 (z=+21.0, p=0.0001) | -0.4900 (z=+20.7, p=0.0001) |
| `axis4_qwen15b_fullft` | `axis4_rust_mod_d4` | -0.5043 (z=+18.9, p=0.0001) | -0.1437 (z=+34.7, p=0.0001) | -0.3947 (z=+19.9, p=0.0001) | -0.1367 (z=+21.5, p=0.0001) |

## 2. Diagnostic B: Token-Aggregation & Divergent-Span Ablation (Python `orig` & `alias`)

| Axis | Tag | Q | `mean` (Or p / Sh p) | `sum` / LLR (Or p / Sh p) | `div_mean` (Or p / Sh p) | `div_sum` (Or p / Sh p) |
| --- | --- | :---: | --- | --- | --- | --- |
| `axis1_qwen7b_inst` | `axis1_clean` | `orig` | Or:1.0000 / Sh:0.1858 | Or:1.0000 / Sh:0.0231 | Or:1.0000 / Sh:0.3395 | Or:1.0000 / Sh:0.0221 |
| `axis1_qwen7b_inst` | `axis1_clean` | `alias` | Or:1.0000 / Sh:0.3663 | Or:1.0000 / Sh:0.0436 | Or:1.0000 / Sh:0.6441 | Or:1.0000 / Sh:0.0476 |
| `axis1_qwen7b_inst` | `axis1_js_norename_d4` | `orig` | Or:0.2078 / Sh:0.1618 | Or:0.6223 / Sh:0.0507 | Or:0.2696 / Sh:0.2862 | Or:0.6421 / Sh:0.0513 |
| `axis1_qwen7b_inst` | `axis1_js_norename_d4` | `alias` | Or:0.1340 / Sh:0.2465 | Or:0.4770 / Sh:0.0651 | Or:0.2413 / Sh:0.4473 | Or:0.4491 / Sh:0.0660 |
| `axis1_qwen7b_inst` | `axis1_js_ren_d4` | `orig` | Or:0.2844 / Sh:0.1578 | Or:0.5550 / Sh:0.0387 | Or:0.2960 / Sh:0.3022 | Or:0.5428 / Sh:0.0359 |
| `axis1_qwen7b_inst` | `axis1_js_ren_d4` | `alias` | Or:0.1188 / Sh:0.1593 | Or:0.2941 / Sh:0.0479 | Or:0.1118 / Sh:0.3301 | Or:0.2787 / Sh:0.0485 |
| `axis1_qwen7b_inst` | `axis1_rs_adapt_d4` | `orig` | Or:0.7732 / Sh:0.2450 | Or:0.9360 / Sh:0.0853 | Or:0.2182 / Sh:0.1778 | Or:0.9134 / Sh:0.0722 |
| `axis1_qwen7b_inst` | `axis1_rs_adapt_d4` | `alias` | Or:0.5570 / Sh:0.3255 | Or:0.8110 / Sh:0.1211 | Or:0.2657 / Sh:0.3155 | Or:0.8128 / Sh:0.1263 |
| `axis1_qwen7b_inst` | `axis1_rs_bare_d4` | `orig` | Or:0.0006 / Sh:0.0314 | Or:0.0014 / Sh:0.0008 | Or:0.0050 / Sh:0.0518 | Or:0.0013 / Sh:0.0011 |
| `axis1_qwen7b_inst` | `axis1_rs_bare_d4` | `alias` | Or:0.0001 / Sh:0.0499 | Or:0.0001 / Sh:0.0009 | Or:0.0028 / Sh:0.1084 | Or:0.0001 / Sh:0.0009 |
| `axis1_qwen7b_inst` | `axis1_rs_cross_d4` | `orig` | Or:0.1668 / Sh:0.1364 | Or:0.2738 / Sh:0.0078 | Or:0.1355 / Sh:0.1769 | Or:0.2549 / Sh:0.0067 |
| `axis1_qwen7b_inst` | `axis1_rs_cross_d4` | `alias` | Or:0.0072 / Sh:0.1090 | Or:0.0130 / Sh:0.0036 | Or:0.0080 / Sh:0.1415 | Or:0.0205 / Sh:0.0044 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d1` | `orig` | Or:0.8187 / Sh:0.2177 | Or:0.8338 / Sh:0.0225 | Or:0.4890 / Sh:0.3453 | Or:0.8410 / Sh:0.0206 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d1` | `alias` | Or:0.3867 / Sh:0.3268 | Or:0.4514 / Sh:0.0270 | Or:0.1483 / Sh:0.5756 | Or:0.5090 / Sh:0.0322 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d2` | `orig` | Or:0.5653 / Sh:0.1908 | Or:0.8093 / Sh:0.0236 | Or:0.1414 / Sh:0.2487 | Or:0.7656 / Sh:0.0200 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d2` | `alias` | Or:0.2852 / Sh:0.3127 | Or:0.5508 / Sh:0.0370 | Or:0.0416 / Sh:0.4040 | Or:0.4717 / Sh:0.0362 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d4` | `orig` | Or:0.4983 / Sh:0.1940 | Or:0.8206 / Sh:0.0548 | Or:0.2417 / Sh:0.2045 | Or:0.8263 / Sh:0.0515 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d4` | `alias` | Or:0.3920 / Sh:0.3191 | Or:0.6481 / Sh:0.0760 | Or:0.1428 / Sh:0.3102 | Or:0.5754 / Sh:0.0718 |
| `axis2_qwen7b_base` | `axis2_clean` | `orig` | Or:1.0000 / Sh:0.3714 | Or:1.0000 / Sh:0.2890 | Or:1.0000 / Sh:0.4830 | Or:1.0000 / Sh:0.2065 |
| `axis2_qwen7b_base` | `axis2_clean` | `alias` | Or:1.0000 / Sh:0.1254 | Or:1.0000 / Sh:0.0319 | Or:1.0000 / Sh:0.3744 | Or:1.0000 / Sh:0.0411 |
| `axis2_qwen7b_base` | `axis2_js_ren_d4` | `orig` | Or:0.1622 / Sh:0.2045 | Or:0.4455 / Sh:0.2492 | Or:0.2875 / Sh:0.3840 | Or:0.4636 / Sh:0.2213 |
| `axis2_qwen7b_base` | `axis2_js_ren_d4` | `alias` | Or:0.3689 / Sh:0.2696 | Or:0.6246 / Sh:0.2595 | Or:0.4113 / Sh:0.4324 | Or:0.6113 / Sh:0.2643 |
| `axis2_qwen7b_base` | `axis2_rust_mod_d4` | `orig` | Or:0.0807 / Sh:0.1355 | Or:0.2486 / Sh:0.1843 | Or:0.0986 / Sh:0.1682 | Or:0.2825 / Sh:0.1778 |
| `axis2_qwen7b_base` | `axis2_rust_mod_d4` | `alias` | Or:0.2177 / Sh:0.1360 | Or:0.4622 / Sh:0.1707 | Or:0.2258 / Sh:0.2115 | Or:0.4621 / Sh:0.1868 |
| `axis3_deepseek67b` | `axis3_clean` | `orig` | Or:1.0000 / Sh:0.4033 | Or:1.0000 / Sh:0.0312 | Or:1.0000 / Sh:0.8317 | Or:1.0000 / Sh:0.0334 |
| `axis3_deepseek67b` | `axis3_clean` | `alias` | Or:1.0000 / Sh:0.0959 | Or:1.0000 / Sh:0.0053 | Or:1.0000 / Sh:0.4890 | Or:1.0000 / Sh:0.0056 |
| `axis3_deepseek67b` | `axis3_js_ren_d4` | `orig` | Or:0.0122 / Sh:0.1874 | Or:0.2016 / Sh:0.0183 | Or:0.0523 / Sh:0.6888 | Or:0.2475 / Sh:0.0218 |
| `axis3_deepseek67b` | `axis3_js_ren_d4` | `alias` | Or:0.0871 / Sh:0.0500 | Or:0.3788 / Sh:0.0035 | Or:0.0532 / Sh:0.2727 | Or:0.3581 / Sh:0.0032 |
| `axis3_deepseek67b` | `axis3_rust_mod_d4` | `orig` | Or:0.0043 / Sh:0.1094 | Or:0.0812 / Sh:0.0097 | Or:0.0153 / Sh:0.5831 | Or:0.0798 / Sh:0.0102 |
| `axis3_deepseek67b` | `axis3_rust_mod_d4` | `alias` | Or:0.0329 / Sh:0.0386 | Or:0.1138 / Sh:0.0016 | Or:0.0265 / Sh:0.2866 | Or:0.1063 / Sh:0.0017 |
| `axis4_qwen15b_fullft` | `axis4_clean` | `orig` | Or:1.0000 / Sh:0.3879 | Or:1.0000 / Sh:0.3543 | Or:1.0000 / Sh:0.6684 | Or:1.0000 / Sh:0.3622 |
| `axis4_qwen15b_fullft` | `axis4_clean` | `alias` | Or:1.0000 / Sh:0.5083 | Or:1.0000 / Sh:0.3731 | Or:1.0000 / Sh:0.7016 | Or:1.0000 / Sh:0.3989 |
| `axis4_qwen15b_fullft` | `axis4_js_ren_d4` | `orig` | Or:0.0003 / Sh:0.0422 | Or:0.0002 / Sh:0.0576 | Or:0.0013 / Sh:0.1797 | Or:0.0001 / Sh:0.0585 |
| `axis4_qwen15b_fullft` | `axis4_js_ren_d4` | `alias` | Or:0.0003 / Sh:0.0719 | Or:0.0003 / Sh:0.0829 | Or:0.0003 / Sh:0.1836 | Or:0.0003 / Sh:0.0922 |
| `axis4_qwen15b_fullft` | `axis4_rust_mod_d4` | `orig` | Or:0.0558 / Sh:0.1866 | Or:0.0186 / Sh:0.1534 | Or:0.0472 / Sh:0.4167 | Or:0.0083 / Sh:0.1396 |
| `axis4_qwen15b_fullft` | `axis4_rust_mod_d4` | `alias` | Or:0.0019 / Sh:0.1460 | Or:0.0043 / Sh:0.1512 | Or:0.0106 / Sh:0.3696 | Or:0.0057 / Sh:0.1749 |
