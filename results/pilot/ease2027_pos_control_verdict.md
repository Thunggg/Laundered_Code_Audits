# EASE 2027 Short Paper — Positive Control GO / NO-GO Report

## 1. Black-Box Lexical-Binding Collapse Table (Qwen2.5-Coder-7B, JS SOBE, M=32)

| Condition | Query Name | Valid | Cond $\Delta D$ All-20 (p) | Cond $\Delta D$ Gate1-Surv (p) | Uncond $\Delta D$ All-20 (p) | Proj N (Cond) |
| --- | --- | ---: | --- | --- | --- | ---: |
| **Positive Control: No-Rename (d=4)** | Original | 80.2% | **-0.0614 (0.8518)** | **-0.0709 (0.8468, n=17)** | -0.0672 (0.9036) | -1 |
| Laundered: Renamed 0-hop (Exp-4a, d=4) | Original | 81.9% | -0.0512 (0.7895) | -0.0875 (0.8915, n=17) | -0.0531 (0.8677) | -1 |
| **Same-Ckpt Alias Probe (Exp-4a weights)** | `fn_proc_XX` | 81.1% | **+0.1113 (0.0148)** | **+0.1127 (0.0324, n=17)** | +0.0984 (0.0029) | 57 |

## 2. Direct Causal Separation Tests (Difference-in-Differences, Conditional)

- **No-Rename minus Renamed (same prompt, only training identifier changed):** All-20 = `-0.0102` (`p=0.5753`), Gate1-Surv (n=17) = `+0.0166` (`p=0.3977`)
- **Same-Checkpoint Alias-Query minus Orig-Query (identical LoRA weights):** All-20 = `+0.1625` (`p=0.0238`)

## 3. White-Box Log-Prob Probe (Python `impl_a` vs `impl_b`, Paired vs Clean LoRA)

| Checkpoint | Orig-Name $\Delta$LP (p) | Alias-Name (`fn_proc_XX`) $\Delta$LP (p) |
| --- | --- | --- |
| No-Rename LoRA | +0.00757 (`p=0.0034`) | +0.00796 (`p=0.0064`) |
| Renamed LoRA (Exp-4a) | +0.00576 (`p=0.0140`) | +0.00728 (`p=0.0044`) |

## 4. Automated Verdict

**VERDICT: `CONDITIONAL — TEST HIGHER LR (1e-4) OR 1.5B FULL-FT BEFORE SCALING`**

Directional memorization exists (p < 0.05 in black-box or white-box log-prob), but black-box Positive Control at lr=3e-5 did not clear the >= +0.25 threshold. Re-run Positive Control with `RUN_HIGH_LR=1` or 1.5B Full Fine-Tuning before committing.
