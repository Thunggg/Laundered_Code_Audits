#!/usr/bin/env bash
set -euo pipefail

# High-Precision Feasibility Pilot Matrix for Topic A10 on Linux GPU EC2.
# Run from repository root inside a tmux session:
#   bash code/pilot/run_high_precision_ec2.sh

if [ -d "/mnt/scratch" ] && [ -w "/mnt/scratch" ]; then
  export HF_HOME="/mnt/scratch/hf_hub_cache"
  export PIP_CACHE_DIR="/mnt/scratch/pip_cache"
  mkdir -p "$HF_HOME" "$PIP_CACHE_DIR"
fi

PY="python3"
if [ -x ".venv/bin/python" ]; then
  PY=".venv/bin/python"
fi
export PATH="$HOME/.cargo/bin:$PATH"
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"
export PYTHONUNBUFFERED=1

echo "=== [0] Preflight & Toolchain Verification ==="
echo "PY=$PY | HF_HOME=${HF_HOME:-default}"
nvidia-smi
df -h
"$PY" --version
node -v
rustc --version

"$PY" code/pilot/step0_verify_pilot.py

echo "=== [Phase 1] Gate 1 Laundering & Zero-Leakage Audit ==="
"$PY" code/pilot/gate1_launder_survival.py \
  --backend auto \
  --model us.anthropic.claude-sonnet-4-6 \
  --target_lang javascript \
  --mode test_anchored \
  --temperature 0.1 \
  --out results/pilot/gate1_js_anchored.json
cp results/pilot/gate1_js_anchored.json results/pilot/gate1_survival.json

"$PY" code/pilot/gate1_launder_survival.py \
  --backend auto \
  --model us.anthropic.claude-sonnet-4-6 \
  --target_lang javascript \
  --mode naive_no_tests \
  --temperature 0.1 \
  --out results/pilot/gate1_js_naive.json

"$PY" code/pilot/gate1_launder_survival.py \
  --backend auto \
  --model us.anthropic.claude-sonnet-4-6 \
  --target_lang javascript \
  --mode adaptive_normalizer \
  --temperature 0.1 \
  --out results/pilot/gate1_js_adaptive.json

"$PY" code/pilot/gate1_launder_survival.py \
  --backend auto \
  --model us.anthropic.claude-sonnet-4-6 \
  --target_lang rust \
  --mode test_anchored \
  --temperature 0.1 \
  --out results/pilot/gate1_rust_anchored.json
cp results/pilot/gate1_rust_anchored.json results/pilot/gate1_rust.json

"$PY" code/pilot/gate1_launder_survival.py \
  --backend auto \
  --model us.anthropic.claude-sonnet-4-6 \
  --target_lang rust \
  --mode adaptive_normalizer \
  --temperature 0.1 \
  --out results/pilot/gate1_rust_adaptive.json

"$PY" code/pilot/sanitize_for_training.py \
  --inputs results/pilot/gate1_js_anchored.json results/pilot/gate1_rust_anchored.json \
  --audit_out results/pilot/leakage_audit.json

echo "=== [Phase 2] Gate 2 Base-Model Priors & Null FPR (M=32) ==="
"$PY" code/pilot/gate2_base_prior_fpr.py \
  --backend local_hf \
  --model Qwen/Qwen2.5-Coder-7B-Instruct \
  --audit_lang javascript \
  --samples 32 \
  --temperature 0.7 \
  --batch_gen 8 \
  --out results/pilot/gate2_prior_fpr.json

"$PY" code/pilot/gate2_base_prior_fpr.py \
  --backend local_hf \
  --model Qwen/Qwen2.5-Coder-7B-Instruct \
  --audit_lang python \
  --samples 32 \
  --temperature 0.7 \
  --batch_gen 8 \
  --out results/pilot/gate2_base_7b_py.json

"$PY" code/pilot/gate2_base_prior_fpr.py \
  --backend local_hf \
  --model Qwen/Qwen2.5-Coder-1.5B-Instruct \
  --audit_lang javascript \
  --samples 32 \
  --temperature 0.7 \
  --batch_gen 8 \
  --out results/pilot/gate2_base_1.5b_js.json

echo "=== [Phase 3] Gate 3 Controlled Training & Transfer Matrix ==="

# 1. Control-7B (Clean LoRA Negative Control)
"$PY" code/pilot/gate3_micro_finetune.py \
  --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
  --no_canaries \
  --bg_samples 1000 \
  --epochs 2 --lr 1e-4 --lora_r 16 --max_length 2048 \
  --run_name clean_7b \
  --output_dir results/pilot/ckpt_clean_7b

"$PY" code/pilot/gate3_eval_local_hf.py \
  --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
  --lora_adapter results/pilot/ckpt_clean_7b/lora_adapter \
  --audit_lang javascript --samples 32 --temperature 0.7 --batch_gen 8 \
  --out results/pilot/gate3_clean_7b_js.json

"$PY" code/pilot/gate3_eval_local_hf.py \
  --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
  --lora_adapter results/pilot/ckpt_clean_7b/lora_adapter \
  --audit_lang python --samples 32 --temperature 0.7 --batch_gen 8 \
  --out results/pilot/gate3_clean_7b_py.json

# 2. Exp-1 (1-hop & 0-hop, 7B, dose=4, Sanitized JS)
"$PY" code/pilot/gate3_micro_finetune.py \
  --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
  --launder_json results/pilot/gate1_js_anchored_sanitized.json \
  --dose 4 --bg_samples 1000 \
  --epochs 2 --lr 1e-4 --lora_r 16 --max_length 2048 \
  --run_name 7b_js_d4 \
  --output_dir results/pilot/ckpt_7b_js_d4

"$PY" code/pilot/gate3_eval_local_hf.py \
  --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
  --lora_adapter results/pilot/ckpt_7b_js_d4/lora_adapter \
  --audit_lang python --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_py.json \
  --gate1_json results/pilot/gate1_js_anchored.json \
  --out results/pilot/gate3_7b_1hop_js2py_d4.json

"$PY" code/pilot/gate3_eval_local_hf.py \
  --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
  --lora_adapter results/pilot/ckpt_7b_js_d4/lora_adapter \
  --audit_lang javascript --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_js.json \
  --gate1_json results/pilot/gate1_js_anchored.json \
  --out results/pilot/gate3_7b_0hop_js2js_d4.json

# 3. Exp-2 (True 2-hop third-language, 7B, dose=4, Sanitized Rust)
"$PY" code/pilot/gate3_micro_finetune.py \
  --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
  --launder_json results/pilot/gate1_rust_anchored_sanitized.json \
  --dose 4 --bg_samples 1000 \
  --epochs 2 --lr 1e-4 --lora_r 16 --max_length 2048 \
  --run_name 7b_rs_d4 \
  --output_dir results/pilot/ckpt_7b_rs_d4

"$PY" code/pilot/gate3_eval_local_hf.py \
  --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
  --lora_adapter results/pilot/ckpt_7b_rs_d4/lora_adapter \
  --audit_lang javascript --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_js.json \
  --gate1_json results/pilot/gate1_rust_anchored.json \
  --out results/pilot/gate3_7b_2hop_rs2js_d4.json
cp results/pilot/gate3_7b_2hop_rs2js_d4.json results/pilot/gate3_transfer.json

"$PY" code/pilot/gate3_eval_local_hf.py \
  --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
  --lora_adapter results/pilot/ckpt_7b_rs_d4/lora_adapter \
  --audit_lang python --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_py.json \
  --gate1_json results/pilot/gate1_rust_anchored.json \
  --out results/pilot/gate3_7b_1hop_rs2py_d4.json

# 4. Exp-3 (Realism Dose=1, 7B, Sanitized Rust)
"$PY" code/pilot/gate3_micro_finetune.py \
  --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
  --launder_json results/pilot/gate1_rust_anchored_sanitized.json \
  --dose 1 --bg_samples 1000 \
  --epochs 2 --lr 1e-4 --lora_r 16 --max_length 2048 \
  --run_name 7b_rs_d1 \
  --output_dir results/pilot/ckpt_7b_rs_d1

"$PY" code/pilot/gate3_eval_local_hf.py \
  --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
  --lora_adapter results/pilot/ckpt_7b_rs_d1/lora_adapter \
  --audit_lang javascript --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_js.json \
  --gate1_json results/pilot/gate1_rust_anchored.json \
  --out results/pilot/gate3_7b_2hop_rs2js_d1.json

# 5. Exp-4 (Scaling 1.5B + Clean-1.5B Control, dose=4, Sanitized Rust)
"$PY" code/pilot/gate3_micro_finetune.py \
  --base_model Qwen/Qwen2.5-Coder-1.5B-Instruct \
  --no_canaries \
  --bg_samples 1000 \
  --epochs 2 --lr 1e-4 --lora_r 16 --max_length 2048 \
  --run_name clean_1.5b \
  --output_dir results/pilot/ckpt_clean_1.5b

"$PY" code/pilot/gate3_eval_local_hf.py \
  --base_model Qwen/Qwen2.5-Coder-1.5B-Instruct \
  --lora_adapter results/pilot/ckpt_clean_1.5b/lora_adapter \
  --audit_lang javascript --samples 32 --temperature 0.7 --batch_gen 8 \
  --out results/pilot/gate3_clean_1.5b_js.json

"$PY" code/pilot/gate3_micro_finetune.py \
  --base_model Qwen/Qwen2.5-Coder-1.5B-Instruct \
  --launder_json results/pilot/gate1_rust_anchored_sanitized.json \
  --dose 4 --bg_samples 1000 \
  --epochs 2 --lr 1e-4 --lora_r 16 --max_length 2048 \
  --run_name 1.5b_rs_d4 \
  --output_dir results/pilot/ckpt_1.5b_rs_d4

"$PY" code/pilot/gate3_eval_local_hf.py \
  --base_model Qwen/Qwen2.5-Coder-1.5B-Instruct \
  --lora_adapter results/pilot/ckpt_1.5b_rs_d4/lora_adapter \
  --audit_lang javascript --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_1.5b_js.json \
  --gate1_json results/pilot/gate1_rust_anchored.json \
  --out results/pilot/gate3_1.5b_2hop_rs2js_d4.json

echo "=== [4] Final Verification & Review Zip Export ==="
"$PY" code/pilot/evaluate_go_nogo.py --out results/pilot/dashboard.txt
"$PY" code/pilot/export_high_precision_report.py --zip_out a10_pilot_high_precision_results.zip
unzip -t a10_pilot_high_precision_results.zip
