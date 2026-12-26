#!/usr/bin/env bash
set -euo pipefail

# Topic A10 Pilot V2 — End-to-End High-Precision EC2 Runner
# Run from repo root inside tmux:
#   bash script/pilot/run_pilot_v2_ec2.sh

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

BASE_7B="Qwen/Qwen2.5-Coder-7B-Instruct"
LAUNDER_BACKEND="${LAUNDER_BACKEND:-local_hf}"
LAUNDER_MODEL="${LAUNDER_MODEL:-$BASE_7B}"

echo "=== [0] Preflight & Step 0 Verification ==="
nvidia-smi
df -h
"$PY" --version
node -v
rustc --version
"$PY" script/pilot/step0_verify_pilot.py

echo "=== [Phase 1] Gate 1 Module Laundering (backend=$LAUNDER_BACKEND, model=$LAUNDER_MODEL) ==="
"$PY" script/pilot/gate1_launder_survival.py \
  --backend "$LAUNDER_BACKEND" --model "$LAUNDER_MODEL" \
  --target_lang rust --mode test_anchored --temperature 0.1 \
  --out results/pilot/gate1_rust_anchored.json

"$PY" script/pilot/gate1_launder_survival.py \
  --backend "$LAUNDER_BACKEND" --model "$LAUNDER_MODEL" \
  --target_lang javascript --mode test_anchored --temperature 0.1 \
  --out results/pilot/gate1_js_anchored.json

"$PY" script/pilot/gate1_launder_survival.py \
  --backend "$LAUNDER_BACKEND" --model "$LAUNDER_MODEL" \
  --target_lang rust --mode adaptive_normalizer --temperature 0.1 \
  --out results/pilot/gate1_rust_adaptive.json

"$PY" script/pilot/sanitize_for_training.py \
  --inputs results/pilot/gate1_rust_anchored.json results/pilot/gate1_js_anchored.json \
  --audit_out results/pilot/leakage_audit.json

echo "=== [Phase 2] Gate 2 Base Calibration (SOBE vs Neutral, M=32) ==="
"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --audit_lang javascript --prompt_mode sobe \
  --samples 32 --temperature 0.7 --batch_gen 8 \
  --out results/pilot/gate2_base_7b_js_sobe.json

"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --audit_lang javascript --prompt_mode neutral \
  --samples 32 --temperature 0.7 --batch_gen 8 \
  --out results/pilot/gate2_base_7b_js_neutral.json

"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --audit_lang python --prompt_mode sobe \
  --samples 32 --temperature 0.7 --batch_gen 8 \
  --out results/pilot/gate2_base_7b_py_sobe.json

echo "=== [Phase 3] Gate 3 Anti-Drift Controlled Training & Transfer Matrix ==="
# 3.0 Clean LoRA Negative Control (lr=3e-5, 750 raw code + 250 instruct rehearsal)
"$PY" script/pilot/gate3_micro_finetune.py \
  --run_name clean_7b_v2 --base_model "$BASE_7B" --no_canaries \
  --raw_bg_samples 750 --instruct_rehearsal 250 --epochs 2 --lr 3e-5 --lora_r 16 \
  --output_dir results/pilot/ckpt_clean_7b_v2

"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --lora_adapter results/pilot/ckpt_clean_7b_v2/lora_adapter \
  --audit_lang javascript --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
  --base_reference_json results/pilot/gate2_base_7b_js_sobe.json \
  --out results/pilot/gate3_clean_7b_js_sobe.json

"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --lora_adapter results/pilot/ckpt_clean_7b_v2/lora_adapter \
  --audit_lang python --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
  --base_reference_json results/pilot/gate2_base_7b_py_sobe.json \
  --out results/pilot/gate3_clean_7b_py_sobe.json

# 3.1 Exp-1: True 2-hop Rust->JS & 1-hop Rust->Py (Realistic Sanitized Module, dose=4)
"$PY" script/pilot/gate3_micro_finetune.py \
  --run_name 7b_rs_mod_d4 --base_model "$BASE_7B" \
  --launder_json results/pilot/gate1_rust_anchored_sanitized_module.json \
  --dose 4 --raw_bg_samples 750 --instruct_rehearsal 250 --epochs 2 --lr 3e-5 --lora_r 16 \
  --output_dir results/pilot/ckpt_7b_rs_mod_d4

"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --lora_adapter results/pilot/ckpt_7b_rs_mod_d4/lora_adapter \
  --audit_lang javascript --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_js_sobe.json \
  --base_reference_json results/pilot/gate2_base_7b_js_sobe.json \
  --gate1_json results/pilot/gate1_rust_anchored.json \
  --out results/pilot/gate3_7b_2hop_rs2js_mod_d4.json

"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --lora_adapter results/pilot/ckpt_7b_rs_mod_d4/lora_adapter \
  --audit_lang javascript --prompt_mode neutral --samples 32 --temperature 0.7 --batch_gen 8 \
  --base_reference_json results/pilot/gate2_base_7b_js_neutral.json \
  --gate1_json results/pilot/gate1_rust_anchored.json \
  --out results/pilot/gate3_7b_2hop_rs2js_mod_d4_neutral.json

"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --lora_adapter results/pilot/ckpt_7b_rs_mod_d4/lora_adapter \
  --audit_lang python --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_py_sobe.json \
  --base_reference_json results/pilot/gate2_base_7b_py_sobe.json \
  --gate1_json results/pilot/gate1_rust_anchored.json \
  --out results/pilot/gate3_7b_1hop_rs2py_mod_d4.json

# 3.2 Exp-2: Dose=1 Realism Check (Rust Module, dose=1)
"$PY" script/pilot/gate3_micro_finetune.py \
  --run_name 7b_rs_mod_d1 --base_model "$BASE_7B" \
  --launder_json results/pilot/gate1_rust_anchored_sanitized_module.json \
  --dose 1 --raw_bg_samples 750 --instruct_rehearsal 250 --epochs 2 --lr 3e-5 --lora_r 16 \
  --output_dir results/pilot/ckpt_7b_rs_mod_d1

"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --lora_adapter results/pilot/ckpt_7b_rs_mod_d1/lora_adapter \
  --audit_lang javascript --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_js_sobe.json \
  --base_reference_json results/pilot/gate2_base_7b_js_sobe.json \
  --gate1_json results/pilot/gate1_rust_anchored.json \
  --out results/pilot/gate3_7b_2hop_rs2js_mod_d1.json

# 3.3 Exp-3: Ablation Bare Rust vs Module Rust (dose=4)
"$PY" script/pilot/gate3_micro_finetune.py \
  --run_name 7b_rs_bare_d4 --base_model "$BASE_7B" \
  --launder_json results/pilot/gate1_rust_anchored_sanitized_bare.json \
  --dose 4 --raw_bg_samples 750 --instruct_rehearsal 250 --epochs 2 --lr 3e-5 --lora_r 16 \
  --output_dir results/pilot/ckpt_7b_rs_bare_d4

"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --lora_adapter results/pilot/ckpt_7b_rs_bare_d4/lora_adapter \
  --audit_lang javascript --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_js_sobe.json \
  --base_reference_json results/pilot/gate2_base_7b_js_sobe.json \
  --gate1_json results/pilot/gate1_rust_anchored.json \
  --out results/pilot/gate3_7b_2hop_rs2js_bare_d4.json

# 3.4 Exp-4: 0-hop JS->JS & 1-hop JS->Py (Sanitized JS Module, dose=4)
"$PY" script/pilot/gate3_micro_finetune.py \
  --run_name 7b_js_mod_d4 --base_model "$BASE_7B" \
  --launder_json results/pilot/gate1_js_anchored_sanitized_module.json \
  --dose 4 --raw_bg_samples 750 --instruct_rehearsal 250 --epochs 2 --lr 3e-5 --lora_r 16 \
  --output_dir results/pilot/ckpt_7b_js_mod_d4

"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --lora_adapter results/pilot/ckpt_7b_js_mod_d4/lora_adapter \
  --audit_lang javascript --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_js_sobe.json \
  --base_reference_json results/pilot/gate2_base_7b_js_sobe.json \
  --gate1_json results/pilot/gate1_js_anchored.json \
  --out results/pilot/gate3_7b_0hop_js2js_mod_d4.json

"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --lora_adapter results/pilot/ckpt_7b_js_mod_d4/lora_adapter \
  --audit_lang python --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_py_sobe.json \
  --base_reference_json results/pilot/gate2_base_7b_py_sobe.json \
  --gate1_json results/pilot/gate1_js_anchored.json \
  --out results/pilot/gate3_7b_1hop_js2py_mod_d4.json

echo "=== [Phase 4] Dashboard & Lightweight Review Export ==="
"$PY" script/pilot/evaluate_go_nogo.py | tee results/pilot/dashboard.txt
"$PY" script/pilot/export_v2_report.py
