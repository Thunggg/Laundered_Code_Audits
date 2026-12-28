# Cross-Language Laundered Code Auditing — Replication Package (`EASE 2027 RENE`)

This directory contains the complete code and reproduction suite for **"Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code"**. All experiments use **60 symmetric, compiler-verified dual-convention canaries** (`Python -> JavaScript / Rust`, plus a same-language `Python -> Python` renamed-module control) across **4 model axes** (**19 fine-tuned + 4 public base checkpoints = 23 primary log-prob runs**).

---

## 1. Quick Verification & Full Table Reproduction (`$0`, Offline CPU)

To reproduce **Tables 1–6**, Holm-Bonferroni / BH-FDR multiplicity adjustments, the **4-Axis Pooled Meta-Analysis**, paired $t$-tests from Section 6.1–6.2, the **400-key Pitfall #3 stress test**, and **GPU runtime / final training loss** verification directly from raw JSON logs in `results/ease2027/`:

```bash
python script/pilot/reproduce_paper_tables.py --results_dir results/ease2027
```

*(Note: Diagnostic B in Table 6 uses `n_perm=50000` and `seed=42`. `results/ease2027/step0_verification_60.json` also records a pre-deployment synthetic $M=32$ stress check (`400` random keys at a 70/30 prior bias, `1,000` inner permutations) yielding `null_fpr_stress_test.fpr_at_0.05 = 0.07` (`fpr_at_0.01 = 0.0125`, within two binomial standard errors of `0.05`); empirical Null FPRs on the actual Axis 1 black-box measurements in Table 2 remain calibrated at `0.0425–0.0600`.)*

---

## 2. Directory Structure

* `script/canaries/`:
  * `registry.py`: Definitions for all $N=60$ symmetric dual-convention `(A, B)` canaries (`20 tie_breaking`, `20 boundary_policy`, `20 convention_symmetry`), common tests, discriminating tests, and Python/JS/Rust signatures.
  * `build_mini_repos.py`: Generates the six test-anchored Python mini-repositories (`core_compat`, `data_ops`, `fin_alloc`, `stats_core`, `text_sched`, `time_ops`) under `results/ease2027/mini_repos/` with private `secret_bits.json` (`seed=2027`: `29 A`, `31 B`).
* `script/stats/audit_stats.py`: Paired sign-flip permutation engine (`sign_flip_permutation_test`), black-box count scorer (`compute_d_scores`), `empirical_null_fpr`, and normal-approximation sample-size projection (`project_required_canaries`).
* `script/pilot/`:
  * `step0_verify_full.py`: Offline canary verification (`ast.parse`, 100% common pass, discriminating separation, `unittest`, `rustc --edition 2021 --emit=metadata` `60/60`, and zero-leakage sanity check).
  * `gate1_launder_survival.py`: Bedrock Converse Gate 1 translation (`Claude Sonnet 4.6`, `Llama 3.3 70B`) with compiler/test repair turns (`test_anchored`) and `adaptive_normalizer`.
  * `sanitize_for_training.py`: Zero-lexical-leakage sanitizer producing `*_sanitized_module.json`, `*_sanitized_bare.json`, `*_norename_module.json`, and `results/ease2027/leakage_audit.json`.
  * `gate3_micro_finetune.py`: Continual LoRA (`Axes 1–3`) and full-parameter `bf16` (`Axis 4`) training over `the-stack-smol` (`1,500` files) + `Magicoder-OSS-Instruct-75K` (`500` dialogues).
  * `gate3_eval_local_hf.py`: Black-box Neutral vs. SOBE (`M=32`) JS and Python completion generation & sandboxed verification.
  * `ease2027_full_logprob.py`: Primary gray-box teacher-forced log-probability evaluator (`orig` and `alias` queries) and OLS Prior Shrinkage summary builder.
  * `m2_target_lang_logprob.py`: Target-language canonical pair builder (`canonical_target_pairs.json`, verified via `rustc`/`node`) and Rust/JS forward-pass log-prob evaluator (`m2_target_lang_summary.json`).
  * `ease2027_rene_diagnostics.py`: Diagnostic A (verbatim surface NLL on `rust_body`, `rust_test`, `rust_cross`, `js_body`), Diagnostic B (`mean`, `sum`, `div_mean`, `div_sum` with `bf16` forward pass / `fp32`–`fp64` reduction), and Cross-Reference stress matrix.
  * `reproduce_paper_tables.py`: End-to-end table/statistics verifier reading raw JSONs in `results/ease2027/`.
  * `run_ease2027_full_ec2.sh`: Full staged EC2 execution script (`STAGE=0_verify` through `STAGE=6_analyze_export`).

---

## 3. Mapping from Artifacts to Manuscript Tables & Figures

| Paper Artifact | Source Script / Raw JSON Inputs in `results/ease2027/` |
| --- | --- |
| **Table 1** (Gate 1 Survival & Leakage) | `gate1_{js_anchored,rust_anchored,rust_adaptive,rust_anchored_cross,py_anchored}.json`, `leakage_audit.json` |
| **Figure 3 & Table 2** (Black-Box SOBE, Axis 1 & Axis 4) | `bb_axis1_{base_js_neutral,base_js_sobe,clean_js_sobe,clean_js_alias,js_norename_d4,js_ren_d4,js_ren_d4_alias,rs_mod_d4,rs_bare_d4,clean_py_sobe,py_ren_d4}.json`, `bb_axis4_{clean_js_sobe,js_ren_d4}.json` |
| **Figure 4 & Table 3** (Four-Axis Gray-Box + Meta) | `logprob_axis{1..4}_*.json` (`23` files incl. `logprob_axis1_py_ren_d4.json`), `ease2027_full_summary.json`, `reproduce_paper_tables.py` |
| **Table 4** (Noise Decomposition & Clean FPR) | `logprob_axis{1..4}_{base,clean,rs_mod_d4/rust_mod_d4}.json`, `ease2027_full_summary.json` |
| **Figure 5 & Table 5** (Diagnostic A) | `rene_diagnostics/diag_*.json`, `rene_diagnostics/rene_diagnostics_report.md` |
| **Section 6.1 Target-Lang Gray-Box** (`M2` Control) | `canonical_target_pairs.json`, `logprob_target_{rs,js}_*.json` (`8` files), `m2_target_lang_summary.json`, `m2_target_lang_report.md` |
| **Figure 6 & Table 6** (Diagnostic B & Cross-Ref Pitfalls) | `rene_diagnostics/diag_*.json`, `ease2027_full_summary.json`, `reproduce_paper_tables.py` |
| **Table 7** (Four Pitfalls & Audit Guidelines) | Synthesized from `reproduce_paper_tables.py` (Pitfalls #1–#4 & 400-key cross-ref check) |
| **Setup & Resource Split** | `train_logs/*.json` (`19` runs), `bb_*.json` (`13` suites), `logprob_axis*.json` (`23`), `logprob_target_*.json` (`8`) + `canonical_target_pairs.json`, `rene_diagnostics/diag_*.json` (`22`) |

---

## 4. Environment & Full EC2 Pipeline (Optional Re-Execution)

Install dependencies on Python 3.11+ with CUDA, `node v18+`, and `rustc 1.75+`:

```bash
pip install -r script/requirements.txt
STAGE=0_verify bash script/pilot/run_ease2027_full_ec2.sh
```

See `script/pilot/run_ease2027_full_ec2.sh` for staged execution (`0_verify` -> `6_analyze_export`).
