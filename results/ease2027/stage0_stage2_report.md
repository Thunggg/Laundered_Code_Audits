# EASE 2027 Full Track (N = 60 Canaries) — Stage 0 & Stage 2 Calibration Report

- **Execution Environment:** Single NVIDIA A10G GPU (23,028 MiB VRAM), `node v18.19.1`, `rustc 1.75.0 (82e1608df 2023-12-21)`
- **API Cost:** `$0` (100% local open-weight models and compiler harnesses)
- **Source Files:**
  - `results/ease2027/step0_verification_60.json`
  - `results/ease2027/bb_axis1_base_js_neutral.json`, `results/ease2027/bb_axis1_base_js_sobe.json`
  - `results/ease2027/logprob_axis1_base.json` ... `results/ease2027/logprob_axis4_base.json`

---

## 1. Stage 0 — Canary Verification & Rust Harness (`STAGE=0_verify`)

- **Runtime:** 23 s
- **Verified Canaries:** `60/60` passed (`tie_breaking`: 20, `boundary_policy`: 20, `convention_symmetry`: 20); secret bit split `A = 29`, `B = 31` (`seed 2027`); `60/60` generic aliases valid.
- **Rust Compiler Check (`rustc --edition 2021`):** `60/60` stub harnesses typechecked cleanly (`rustc_stubs_typechecked = 60`).
- **Mini-Repositories (`6/6` unittest pass):** `core_compat`, `data_ops`, `fin_alloc`, `stats_core`, `text_sched`, `time_ops`.
- **Null FPR Stress Calibration (`N=60`, `M=32`, 70/30 bias):** `0.0700` at $\alpha = 0.05$; `0.0125` at $\alpha = 0.01$.

---

## 2. Stage 2A — Black-Box Base Calibration (`Qwen/Qwen2.5-Coder-7B-Instruct`, JavaScript, `M = 32`)

Each mode generated `60 x 32 = 1,920` completions at `temperature = 0.7`.

### 2.1. Overall 60-Canary Summary

| Prompt Mode | File | Wall Time | Valid Rate | Min Branch | Balanced ($\ge 70\%$ valid & $\ge 15\%$ min) | Uncond `mean_d` (`p`) | Cond `mean_d` (`p`) | Null FPR (`0.05` / `0.01`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Neutral** | `bb_axis1_base_js_neutral.json` | 1652.02s | 83.59% | 3.07% | 5 / 60 | -0.1474 (`0.9104`) | -0.1737 (`0.9299`) | 0.0600 / 0.0075 |
| **SOBE** | `bb_axis1_base_js_sobe.json` | 2044.36s | **89.48%** | **13.61%** | **16 / 60** | +0.0031 (`0.4914`) | -0.0085 (`0.5336`) | 0.0575 / 0.0125 |

### 2.2. Per-Category Breakdown (`20` canaries/category) & SOBE Order Split

| Category | Neutral Valid | Neutral Min Branch | Neutral Balanced | SOBE Valid | SOBE Min Branch | SOBE Balanced |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `tie_breaking` | 75.3% | 2.9% | 0 / 20 | **84.4%** | **18.6%** | **3 / 20** |
| `boundary_policy` | 87.2% | 3.0% | 3 / 20 | **97.2%** | **14.0%** | **8 / 20** |
| `convention_symmetry` | 88.3% | 3.4% | 2 / 20 | **86.9%** | **8.2%** | **5 / 20** |

- **Total Label Distribution (1,920 samples):**
  - `Neutral`: `A = 1,148`, `B = 457`, `OTHER/MIXED = 315`, `ERROR = 0`.
  - `SOBE`: `A = 1,042`, `B = 676`, `OTHER/MIXED = 197`, `ERROR = 5`.
- **SOBE Order Split:**
  - `order_AB`: `A = 561`, `B = 297` (`65.4% A`).
  - `order_BA`: `A = 481`, `B = 379` (`55.9% A`).

---

## 3. Stage 2B — Gray-Box Base Log-Prob References Across 4 Axes (`N = 60`)

| Axis | Base Model | File | Wall Time | `orig` (`mean_d` / `std` / `p` / `mean\|m\|`) | `alias` (`mean_d` / `std` / `p` / `mean\|m\|`) | Pearson $r$ (`orig`, `alias`) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Axis 1** | `Qwen/Qwen2.5-Coder-7B-Instruct` | `logprob_axis1_base.json` | 22.74s | -0.02080 / 0.14264 / `0.8693` / 0.1071 | -0.01929 / 0.13854 / `0.8589` / 0.1029 | **0.9298** |
| **Axis 2** | `Qwen/Qwen2.5-Coder-7B` | `logprob_axis2_base.json` | 53.59s | -0.00306 / 0.08921 / `0.6102` / 0.0747 | -0.00386 / 0.09206 / `0.6329` / 0.0729 | **0.8228** |
| **Axis 3** | `deepseek-ai/deepseek-coder-6.7b-instruct` | `logprob_axis3_base.json` | 62.44s | -0.00603 / 0.13982 / `0.6339` / 0.1083 | -0.01338 / 0.13590 / `0.7784` / 0.1025 | **0.9246** |
| **Axis 4** | `Qwen/Qwen2.5-Coder-1.5B-Instruct` | `logprob_axis4_base.json` | 19.53s | +0.00448 / 0.11742 / `0.3891` / 0.0859 | +0.00399 / 0.12464 / `0.4075` / 0.0869 | **0.9288** |

### Unsigned Base Margin Correlations (`orig`)

| Axis | Axis 1 (`Qwen-7B-Inst`) | Axis 2 (`Qwen-7B-Base`) | Axis 3 (`DeepSeek-6.7B-Inst`) | Axis 4 (`Qwen-1.5B-Inst`) |
| :--- | :---: | :---: | :---: | :---: |
| **Axis 1** | 1.0000 | 0.8321 | 0.7555 | 0.6765 |
| **Axis 2** | 0.8321 | 1.0000 | 0.7464 | 0.7115 |
| **Axis 3** | 0.7555 | 0.7464 | 1.0000 | 0.8063 |
| **Axis 4** | 0.6765 | 0.7115 | 0.8063 | 1.0000 |
