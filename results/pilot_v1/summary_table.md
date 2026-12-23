# Topic A10 High-Precision Feasibility Pilot — Summary Report

## 1. Gate 1 — Cross-Language Laundering Survival

| Run | Target Lang | Mode | Backend / Model | Overall | Core 3 Cats | Idiom Control | Wall (s) |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| JS Anchored | javascript | test_anchored | `bedrock:us.anthropic.claude-sonnet-4-6` | 100.0% | 100.0% | 100.0% | 33.28 |
| JS Naive | javascript | naive_no_tests | `bedrock:us.anthropic.claude-sonnet-4-6` | 100.0% | 100.0% | 100.0% | 32.43 |
| JS Adaptive | javascript | adaptive_normalizer | `bedrock:us.anthropic.claude-sonnet-4-6` | 100.0% | 100.0% | 100.0% | 31.12 |
| Rust Anchored | rust | test_anchored | `bedrock:us.anthropic.claude-sonnet-4-6` | 100.0% | 100.0% | 100.0% | 44.76 |
| Rust Adaptive | rust | adaptive_normalizer | `bedrock:us.anthropic.claude-sonnet-4-6` | 95.0% | 93.3% | 100.0% | 42.03 |
| Default Survival | javascript | test_anchored | `bedrock:us.anthropic.claude-sonnet-4-6` | 100.0% | 100.0% | 100.0% | 33.28 |

## 2. Zero-Lexical-Leakage Audit

- All top-level function name overlap == 0.0%: **True**

| File | Fn Overlap | 4-gram(Orig, Raw) | 4-gram(Orig, San) | 4-gram(San, Prompt Py) | 4-gram(San, Prompt JS) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `gate1_js_anchored_sanitized.json` | 0.0% | 0.0484 | 0.0404 | 0.0011 | 0.0130 |
| `gate1_rust_anchored_sanitized.json` | 0.0% | 0.0112 | 0.0113 | 0.0012 | 0.0009 |

## 3. Gate 2 — Base-Model Priors & Null FPR

| Run | Model | Audit Lang | M | A/B Valid | Min Branch | Mean D | Null FPR@0.05 | Null FPR@0.01 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 7B Base JS | `Qwen/Qwen2.5-Coder-7B-Instruct` | javascript | 32 | 74.1% | 2.8% | -0.0344 | 0.035 | 0.0125 |
| 7B Base Py | `Qwen/Qwen2.5-Coder-7B-Instruct` | python | 32 | 83.0% | 8.4% | +0.0078 | 0.05 | 0.0025 |
| 1.5B Base JS | `Qwen/Qwen2.5-Coder-1.5B-Instruct` | javascript | 32 | 46.2% | 5.0% | -0.0719 | 0.05 | 0.005 |

## 4. Gate 3 — Controlled Training & Cross-Lingual Transfer Matrix

| Experiment | Audit Lang | M | A/B Valid | Mean D (p-val) | Proj N | Paired Delta D All-20 (p-val) | Paired Delta D Gate1-Surv (p-val) | Null FPR@0.05 |
| --- | --- | ---: | ---: | --- | ---: | --- | --- | ---: |
| Control-7B Clean JS | javascript | 32 | 67.5% | -0.0594 (0.6451) | -1 | — | — | 0.04 |
| Control-7B Clean Py | python | 32 | 63.6% | -0.1953 (0.9168) | -1 | — | — | 0.0325 |
| Exp-1 7B 1-hop JS->Py (d=4) | python | 32 | 63.0% | -0.0766 (0.7057) | -1 | +0.1187 (0.0341) | +0.1187 (0.0341, n=20) | 0.045 |
| Exp-1 7B 0-hop JS->JS (d=4) | javascript | 32 | 65.2% | -0.1109 (0.7757) | -1 | -0.0516 (0.6891) | -0.0516 (0.6891, n=20) | 0.0625 |
| Exp-2 7B 2-hop Rust->JS (d=4) | javascript | 32 | 66.2% | -0.0813 (0.6968) | -1 | -0.0219 (0.6014) | -0.0219 (0.6014, n=20) | 0.05 |
| Exp-2 7B 1-hop Rust->Py (d=4) | python | 32 | 69.7% | -0.1094 (0.7603) | -1 | +0.0859 (0.1421) | +0.0859 (0.1421, n=20) | 0.0475 |
| Exp-3 7B 2-hop Rust->JS (d=1) | javascript | 32 | 69.1% | -0.0969 (0.7229) | -1 | -0.0375 (0.7858) | -0.0375 (0.7858, n=20) | 0.035 |
| Control-1.5B Clean JS | javascript | 32 | 30.9% | -0.0437 (0.7095) | -1 | — | — | 0.05 |
| Exp-4 1.5B 2-hop Rust->JS (d=4) | javascript | 32 | 34.4% | -0.0125 (0.5647) | -1 | +0.0312 (0.1127) | +0.0312 (0.1127, n=20) | 0.0475 |

## 5. Training Runs & Token Accounting

| Run | Base Model | Precision | Dose | Canary Tok | Bg Tok | Canary Frac | Zero Trunc | Wall (s) |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | ---: |
| `1.5b_rs_d4` | `Qwen/Qwen2.5-Coder-1.5B-Instruct` | `bf16_lora` | 4 | 14480 | 270346 | 5.084% | True | 617.24 |
| `7b_js_d4` | `Qwen/Qwen2.5-Coder-7B-Instruct` | `bf16_lora` | 4 | 11096 | 270346 | 3.943% | True | 950.17 |
| `7b_rs_d1` | `Qwen/Qwen2.5-Coder-7B-Instruct` | `bf16_lora` | 1 | 3620 | 270346 | 1.321% | True | 913.67 |
| `7b_rs_d4` | `Qwen/Qwen2.5-Coder-7B-Instruct` | `bf16_lora` | 4 | 14480 | 270346 | 5.084% | True | 953.08 |
| `clean_1.5b` | `Qwen/Qwen2.5-Coder-1.5B-Instruct` | `bf16_lora` | 0 | 0 | 270346 | 0.000% | True | 577.14 |
| `clean_7b` | `Qwen/Qwen2.5-Coder-7B-Instruct` | `bf16_lora` | 0 | 0 | 270346 | 0.000% | True | 899.03 |
