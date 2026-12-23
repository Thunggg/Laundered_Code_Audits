# Topic A10 Pilot V2 — Fixing Prior Saturation, Module Context, and Instruct Drift

## What Changed from Pilot V1 -> Pilot V2
1. **Symmetric Order-Balanced Elicitation (SOBE)** (`code/pilot/prompts.py`, `gate3_eval_local_hf.py`):
   - Pilot V1 revealed *Prior Saturation Collapse* (15/20 canaries locked at 32/0 under naive underspecified prompts, 2.8% minority rate).
   - Pilot V2 introduces 20 symmetric dual-valid canaries and audits with SOBE: for `M=32`, 16 samples present options in `(A, B)` order and 16 in `(B, A)` order — 100% independent of secret bit `b_i`, preserving exact finite-sample FPR <= alpha while unlocking high sensitivity.
2. **Realistic Sanitized Module Laundering** (`gate1_launder_survival.py`, `sanitize_for_training.py`):
   - Keeps freshly paraphrased doc comment + renamed implementation + renamed unit tests (`#[cfg(test)]` in Rust, `verify_*` in JS) at **0.0% function-name overlap** (while also outputting a `bare` ablation to quantify module-context contribution).
3. **Anti-Drift LoRA Training** (`gate3_micro_finetune.py`):
   - Pilot V1 suffered `-19.4%` Instruct Drift on Clean LoRA Py at `lr=1e-4` with raw-code-only background.
   - Pilot V2 lowers `lr` to `3e-5` and mixes `750` real multilingual code files + `250` real code-instruct rehearsal dialogues (`1,000` total, cached identically for Clean LoRA and Suspect LoRA).

## Quick Run on EC2 (Single A10G, ~60-75 min)
Copy your `.env` (with Bedrock/HF tokens) into the `a10_pilot_v2/` root (or reuse your existing `.venv`), then run inside `tmux`:
```bash
unzip a10_pilot_v2.zip
cd a10_pilot_v2
bash code/pilot/run_pilot_v2_ec2.sh
```
When complete, send `a10_pilot_v2_results_for_review.zip` back for Go / No-Go review.
