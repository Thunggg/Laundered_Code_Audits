#!/usr/bin/env bash
set -euo pipefail
cd /home/ubuntu/Laundered_Code_Audits
export HF_HOME=/mnt/scratch/hf_hub_cache
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export PYTHONUNBUFFERED=1
PY=.venv/bin/python
RES=results/ease2027

echo "[OPT-A 1/3] Running Ax1 Rust Bare (d=4) Black-Box SOBE..."
if [ ! -f "$RES/bb_axis1_rs_bare_d4.json" ]; then
  "$PY" script/pilot/gate3_eval_local_hf.py \
    --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
    --lora_adapter "$RES/ckpt_ax1_rs_bare_d4/lora_adapter" \
    --audit_lang javascript --prompt_mode sobe --samples 32 --batch_gen 16 \
    --clean_control_json "$RES/bb_axis1_clean_js_sobe.json" \
    --base_reference_json "$RES/bb_axis1_base_js_sobe.json" \
    --gate1_json "$RES/gate1_rust_anchored.json" \
    --out "$RES/bb_axis1_rs_bare_d4.json"
fi

echo "[OPT-A 2/3] Running Ax4 Clean (1.5B Full-FT) Black-Box SOBE..."
if [ ! -f "$RES/bb_axis4_clean_js_sobe.json" ]; then
  "$PY" script/pilot/gate3_eval_local_hf.py \
    --base_model Qwen/Qwen2.5-Coder-1.5B-Instruct \
    --full_model_dir "$RES/ckpt_ax4_clean/full_model" \
    --audit_lang javascript --prompt_mode sobe --samples 32 --batch_gen 16 \
    --out "$RES/bb_axis4_clean_js_sobe.json"
fi

echo "[OPT-A 3/3] Running Ax4 JS Renamed (d=4, 1.5B Full-FT) Black-Box SOBE..."
if [ ! -f "$RES/bb_axis4_js_ren_d4.json" ]; then
  "$PY" script/pilot/gate3_eval_local_hf.py \
    --base_model Qwen/Qwen2.5-Coder-1.5B-Instruct \
    --full_model_dir "$RES/ckpt_ax4_js_ren_d4/full_model" \
    --audit_lang javascript --prompt_mode sobe --samples 32 --batch_gen 16 \
    --clean_control_json "$RES/bb_axis4_clean_js_sobe.json" \
    --gate1_json "$RES/gate1_js_anchored.json" \
    --out "$RES/bb_axis4_js_ren_d4.json"
fi

echo "[OPT-A ALL DONE]"