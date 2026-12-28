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
| `axis1_qwen7b_inst` | `axis1_clean` | `orig` | Or:1.0000 / Sh:0.1854 | Or:1.0000 / Sh:0.0229 | Or:1.0000 / Sh:0.3367 | Or:1.0000 / Sh:0.0216 |
| `axis1_qwen7b_inst` | `axis1_clean` | `alias` | Or:1.0000 / Sh:0.3662 | Or:1.0000 / Sh:0.0437 | Or:1.0000 / Sh:0.6433 | Or:1.0000 / Sh:0.0471 |
| `axis1_qwen7b_inst` | `axis1_js_norename_d4` | `orig` | Or:0.2094 / Sh:0.1585 | Or:0.6233 / Sh:0.0490 | Or:0.2704 / Sh:0.2858 | Or:0.6436 / Sh:0.0498 |
| `axis1_qwen7b_inst` | `axis1_js_norename_d4` | `alias` | Or:0.1362 / Sh:0.2478 | Or:0.4783 / Sh:0.0641 | Or:0.2423 / Sh:0.4466 | Or:0.4507 / Sh:0.0648 |
| `axis1_qwen7b_inst` | `axis1_js_ren_d4` | `orig` | Or:0.2884 / Sh:0.1577 | Or:0.5599 / Sh:0.0378 | Or:0.2979 / Sh:0.3014 | Or:0.5479 / Sh:0.0348 |
| `axis1_qwen7b_inst` | `axis1_js_ren_d4` | `alias` | Or:0.1211 / Sh:0.1604 | Or:0.2982 / Sh:0.0469 | Or:0.1146 / Sh:0.3298 | Or:0.2812 / Sh:0.0477 |
| `axis1_qwen7b_inst` | `axis1_rs_adapt_d4` | `orig` | Or:0.7754 / Sh:0.2455 | Or:0.9367 / Sh:0.0853 | Or:0.2174 / Sh:0.1761 | Or:0.9146 / Sh:0.0710 |
| `axis1_qwen7b_inst` | `axis1_rs_adapt_d4` | `alias` | Or:0.5592 / Sh:0.3255 | Or:0.8157 / Sh:0.1219 | Or:0.2636 / Sh:0.3127 | Or:0.8169 / Sh:0.1270 |
| `axis1_qwen7b_inst` | `axis1_rs_bare_d4` | `orig` | Or:0.0006 / Sh:0.0319 | Or:0.0014 / Sh:0.0007 | Or:0.0054 / Sh:0.0543 | Or:0.0014 / Sh:0.0010 |
| `axis1_qwen7b_inst` | `axis1_rs_bare_d4` | `alias` | Or:0.0001 / Sh:0.0492 | Or:0.0000 / Sh:0.0009 | Or:0.0031 / Sh:0.1070 | Or:0.0000 / Sh:0.0009 |
| `axis1_qwen7b_inst` | `axis1_rs_cross_d4` | `orig` | Or:0.1685 / Sh:0.1385 | Or:0.2734 / Sh:0.0082 | Or:0.1367 / Sh:0.1781 | Or:0.2533 / Sh:0.0069 |
| `axis1_qwen7b_inst` | `axis1_rs_cross_d4` | `alias` | Or:0.0079 / Sh:0.1091 | Or:0.0144 / Sh:0.0034 | Or:0.0089 / Sh:0.1397 | Or:0.0218 / Sh:0.0045 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d1` | `orig` | Or:0.8183 / Sh:0.2174 | Or:0.8330 / Sh:0.0225 | Or:0.4862 / Sh:0.3418 | Or:0.8403 / Sh:0.0206 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d1` | `alias` | Or:0.3927 / Sh:0.3273 | Or:0.4550 / Sh:0.0270 | Or:0.1516 / Sh:0.5762 | Or:0.5124 / Sh:0.0319 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d2` | `orig` | Or:0.5702 / Sh:0.1911 | Or:0.8112 / Sh:0.0240 | Or:0.1411 / Sh:0.2467 | Or:0.7672 / Sh:0.0201 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d2` | `alias` | Or:0.2876 / Sh:0.3133 | Or:0.5548 / Sh:0.0362 | Or:0.0428 / Sh:0.4044 | Or:0.4765 / Sh:0.0354 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d4` | `orig` | Or:0.5027 / Sh:0.1947 | Or:0.8209 / Sh:0.0548 | Or:0.2431 / Sh:0.2042 | Or:0.8256 / Sh:0.0523 |
| `axis1_qwen7b_inst` | `axis1_rs_mod_d4` | `alias` | Or:0.3957 / Sh:0.3205 | Or:0.6510 / Sh:0.0763 | Or:0.1452 / Sh:0.3118 | Or:0.5784 / Sh:0.0722 |
| `axis2_qwen7b_base` | `axis2_clean` | `orig` | Or:1.0000 / Sh:0.3691 | Or:1.0000 / Sh:0.2859 | Or:1.0000 / Sh:0.4805 | Or:1.0000 / Sh:0.2036 |
| `axis2_qwen7b_base` | `axis2_clean` | `alias` | Or:1.0000 / Sh:0.1259 | Or:1.0000 / Sh:0.0320 | Or:1.0000 / Sh:0.3739 | Or:1.0000 / Sh:0.0415 |
| `axis2_qwen7b_base` | `axis2_js_ren_d4` | `orig` | Or:0.1634 / Sh:0.2057 | Or:0.4479 / Sh:0.2496 | Or:0.2897 / Sh:0.3839 | Or:0.4658 / Sh:0.2220 |
| `axis2_qwen7b_base` | `axis2_js_ren_d4` | `alias` | Or:0.3710 / Sh:0.2701 | Or:0.6251 / Sh:0.2609 | Or:0.4129 / Sh:0.4327 | Or:0.6122 / Sh:0.2658 |
| `axis2_qwen7b_base` | `axis2_rust_mod_d4` | `orig` | Or:0.0814 / Sh:0.1351 | Or:0.2458 / Sh:0.1852 | Or:0.0986 / Sh:0.1697 | Or:0.2813 / Sh:0.1785 |
| `axis2_qwen7b_base` | `axis2_rust_mod_d4` | `alias` | Or:0.2197 / Sh:0.1369 | Or:0.4662 / Sh:0.1698 | Or:0.2272 / Sh:0.2110 | Or:0.4640 / Sh:0.1863 |
| `axis3_deepseek67b` | `axis3_clean` | `orig` | Or:1.0000 / Sh:0.3988 | Or:1.0000 / Sh:0.0297 | Or:1.0000 / Sh:0.8284 | Or:1.0000 / Sh:0.0318 |
| `axis3_deepseek67b` | `axis3_clean` | `alias` | Or:1.0000 / Sh:0.0942 | Or:1.0000 / Sh:0.0048 | Or:1.0000 / Sh:0.4908 | Or:1.0000 / Sh:0.0049 |
| `axis3_deepseek67b` | `axis3_js_ren_d4` | `orig` | Or:0.0119 / Sh:0.1851 | Or:0.1998 / Sh:0.0178 | Or:0.0520 / Sh:0.6897 | Or:0.2465 / Sh:0.0206 |
| `axis3_deepseek67b` | `axis3_js_ren_d4` | `alias` | Or:0.0855 / Sh:0.0489 | Or:0.3817 / Sh:0.0035 | Or:0.0536 / Sh:0.2712 | Or:0.3602 / Sh:0.0032 |
| `axis3_deepseek67b` | `axis3_rust_mod_d4` | `orig` | Or:0.0048 / Sh:0.1070 | Or:0.0807 / Sh:0.0088 | Or:0.0147 / Sh:0.5831 | Or:0.0784 / Sh:0.0092 |
| `axis3_deepseek67b` | `axis3_rust_mod_d4` | `alias` | Or:0.0342 / Sh:0.0373 | Or:0.1149 / Sh:0.0015 | Or:0.0272 / Sh:0.2855 | Or:0.1069 / Sh:0.0016 |
| `axis4_qwen15b_fullft` | `axis4_clean` | `orig` | Or:1.0000 / Sh:0.3844 | Or:1.0000 / Sh:0.3502 | Or:1.0000 / Sh:0.6646 | Or:1.0000 / Sh:0.3574 |
| `axis4_qwen15b_fullft` | `axis4_clean` | `alias` | Or:1.0000 / Sh:0.5067 | Or:1.0000 / Sh:0.3698 | Or:1.0000 / Sh:0.6999 | Or:1.0000 / Sh:0.3954 |
| `axis4_qwen15b_fullft` | `axis4_js_ren_d4` | `orig` | Or:0.0003 / Sh:0.0417 | Or:0.0002 / Sh:0.0556 | Or:0.0014 / Sh:0.1788 | Or:0.0001 / Sh:0.0564 |
| `axis4_qwen15b_fullft` | `axis4_js_ren_d4` | `alias` | Or:0.0003 / Sh:0.0719 | Or:0.0003 / Sh:0.0826 | Or:0.0005 / Sh:0.1817 | Or:0.0002 / Sh:0.0922 |
| `axis4_qwen15b_fullft` | `axis4_rust_mod_d4` | `orig` | Or:0.0570 / Sh:0.1836 | Or:0.0193 / Sh:0.1520 | Or:0.0468 / Sh:0.4163 | Or:0.0087 / Sh:0.1390 |
| `axis4_qwen15b_fullft` | `axis4_rust_mod_d4` | `alias` | Or:0.0020 / Sh:0.1448 | Or:0.0043 / Sh:0.1503 | Or:0.0112 / Sh:0.3694 | Or:0.0062 / Sh:0.1734 |
