# Topic A10 Pilot V2 — Summary Report

## 1. Gate 1 — Cross-Language Module Laundering Survival

| Run | Lang | Mode | Backend / Model | Survival | Wall (s) |
| --- | --- | --- | --- | ---: | ---: |
| Rust Anchored | rust | test_anchored | `local_hf:Qwen/Qwen2.5-Coder-7B-Instruct` | 55.0% | 285.39 |
| JS Anchored | javascript | test_anchored | `local_hf:Qwen/Qwen2.5-Coder-7B-Instruct` | 85.0% | 295.96 |
| Rust Adaptive | rust | adaptive_normalizer | `local_hf:Qwen/Qwen2.5-Coder-7B-Instruct` | 30.0% | 257.81 |

## 2. Zero-Lexical-Leakage Audit

- All top-level function name overlap == 0.0%: **True**

| Target Lang | fn_overlap(mod/bare) | 4g(Orig, Mod) | 4g(Mod, JS SOBE) | 4g(Bare, JS SOBE) |
| --- | ---: | ---: | ---: | ---: |
| rust | 0/0 | 0.0132 | 0.0007 | 0.0003 |
| javascript | 0/0 | 0.0139 | 0.0015 | 0.0007 |

## 3. Gate 2 — Base Model Calibration (SOBE vs Neutral, M=32)

| Run | Lang | Mode | A/B Valid | Min Branch | Balanced (N/20) | Mean D (p) | FPR@0.05 | FPR@0.01 |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| 7B Base JS (SOBE) | javascript | sobe | 83.3% | 18.2% | 8/20 | -0.2859 (0.9837) | 0.0500 | 0.0025 |
| 7B Base JS (Neutral) | javascript | neutral | 73.6% | 4.1% | 1/20 | -0.1641 (0.8320) | 0.0525 | 0.0125 |
| 7B Base Py (SOBE) | python | sobe | 81.6% | 25.5% | 11/20 | -0.2562 (0.9858) | 0.0450 | 0.0125 |

## 4. Gate 3 — Anti-Drift Controlled Transfer Matrix (lr=3e-5 + Instruct Rehearsal)

| Experiment | Lang | Mode | Valid | Drift vs Base | Mean D (p) | Paired Delta D All-20 (p) | Proj N | Balanced-Subset Delta D (p) | FPR@0.05 |
| --- | --- | --- | ---: | ---: | --- | --- | ---: | --- | ---: |
| Control-7B Clean JS | javascript | sobe | 78.4% | -4.8% | -0.1562 (0.8816) | — | — | — | 0.0575 |
| Control-7B Clean Py | python | sobe | 63.4% | -18.1% | -0.1688 (0.9754) | — | — | — | 0.0325 |
| Exp-1 2-hop Rust->JS (Mod, d=4, SOBE) | javascript | sobe | 78.9% | -4.4% | -0.1859 (0.9201) | -0.0297 (0.7859) | -1 | -0.0547 (0.7773, n=8) | 0.0550 |
| Exp-1b 2-hop Rust->JS (Mod, d=4, Neutral) | javascript | neutral | 72.2% | -1.4% | -0.1594 (0.8305) | — | — | — | 0.0675 |
| Exp-1c 1-hop Rust->Py (Mod, d=4, SOBE) | python | sobe | 52.3% | -29.2% | -0.1172 (0.9385) | +0.0516 (0.0631) | 96 | +0.0597 (0.1089, n=11) | 0.0475 |
| Exp-2 2-hop Rust->JS (Mod, d=1, SOBE) | javascript | sobe | 80.5% | -2.8% | -0.2078 (0.9427) | -0.0516 (0.9215) | -1 | -0.0664 (0.8359, n=8) | 0.0550 |
| Exp-3 2-hop Rust->JS (Bare, d=4, SOBE) | javascript | sobe | 79.5% | -3.8% | -0.1297 (0.8349) | +0.0266 (0.3053) | 853 | +0.0273 (0.4258, n=8) | 0.0525 |
| Exp-4a 0-hop JS->JS (Mod, d=4, SOBE) | javascript | sobe | 81.9% | -1.4% | -0.2094 (0.9365) | -0.0531 (0.8677) | -1 | -0.0664 (0.7773, n=8) | 0.0550 |
| Exp-4b 1-hop JS->Py (Mod, d=4, SOBE) | python | sobe | 53.3% | -28.3% | -0.0922 (0.8972) | +0.0766 (0.0110) | 39 | +0.1023 (0.0098, n=11) | 0.0325 |

## 5. Training Runs & Token Accounting

| Run | Precision | LR | Dose | Canary Tok | Bg Tok | Canary Frac | Wall (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `7b_js_mod_d4` | `bf16_lora` | 3e-05 | 4 | 33556 | 318197 | 9.54% | 1088.89 |
| `7b_rs_bare_d4` | `bf16_lora` | 3e-05 | 4 | 10660 | 318197 | 3.24% | 1035.25 |
| `7b_rs_mod_d1` | `bf16_lora` | 3e-05 | 1 | 8028 | 318197 | 2.46% | 1015.1 |
| `7b_rs_mod_d4` | `bf16_lora` | 3e-05 | 4 | 32112 | 318197 | 9.17% | 1083.78 |
| `clean_7b_v2` | `bf16_lora` | 3e-05 | 0 | 0 | 318197 | 0.00% | 995.7 |
