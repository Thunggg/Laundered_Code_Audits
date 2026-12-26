#!/usr/bin/env bash
set -euo pipefail

# EASE 2027 Short Paper — Positive Control Gate Runner (~25-30 min on A10G, $0 API)
# Drop into your existing `a10_pilot_v2` directory and run from repo root inside tmux:
#   bash script/pilot/run_ease2027_pos_control.sh
#
# Optional: if lr=3e-5 comes back CONDITIONAL, re-run with higher LR:
#   LR=1e-4 bash script/pilot/run_ease2027_pos_control.sh

if [ -d "/mnt/scratch" ] && [ -w "/mnt/scratch" ]; then
  export HF_HOME="/mnt/scratch/hf_hub_cache"
  export PIP_CACHE_DIR="/mnt/scratch/pip_cache"
  mkdir -p "$HF_HOME" "$PIP_CACHE_DIR"
fi

PY="python3"
if [ -x ".venv/bin/python" ]; then
  PY=".venv/bin/python"
fi
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"
export PYTHONUNBUFFERED=1

BASE_7B="${BASE_7B:-Qwen/Qwen2.5-Coder-7B-Instruct}"
LR="${LR:-3e-5}"
DOSE="${DOSE:-4}"
CKPT_CLEAN="results/pilot/ckpt_clean_7b_v2/lora_adapter"
CKPT_RENAMED="results/pilot/ckpt_7b_js_mod_d4/lora_adapter"
CKPT_NORENAME="results/pilot/ckpt_ease_7b_js_norename_d4/lora_adapter"

# Detect if gate3_micro_finetune.py supports --batch_size / --grad_accum
EXTRA_TRAIN_ARGS=""
if grep -q -- "--batch_size" script/pilot/gate3_micro_finetune.py; then
  EXTRA_TRAIN_ARGS="--batch_size 1 --grad_accum 8"
fi

echo "=== [Step 1] Prepare Controlled No-Rename JS Module (comment-scrubbed, names kept) ==="
"$PY" script/pilot/ease2027_pos_control_eval.py \
  --mode prepare_norename \
  --in_json results/pilot/gate1_js_anchored.json \
  --out results/pilot/gate1_js_anchored_norename_module.json

# Ensure Clean LoRA & Renamed LoRA checkpoints exist (reuse existing V2 checkpoints if present!)
if [ ! -d "$CKPT_CLEAN" ]; then
  echo "=== [Fallback] Clean LoRA checkpoint not found on disk; training clean_7b_v2 ==="
  "$PY" script/pilot/gate3_micro_finetune.py \
    --run_name clean_7b_v2 --base_model "$BASE_7B" --no_canaries \
    --raw_bg_samples 750 --instruct_rehearsal 250 --epochs 2 --lr "$LR" --lora_r 16 $EXTRA_TRAIN_ARGS \
    --output_dir results/pilot/ckpt_clean_7b_v2
fi

if [ ! -f "results/pilot/gate3_clean_7b_js_sobe.json" ]; then
  "$PY" script/pilot/gate3_eval_local_hf.py \
    --base_model "$BASE_7B" --lora_adapter "$CKPT_CLEAN" \
    --audit_lang javascript --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
    --out results/pilot/gate3_clean_7b_js_sobe.json
fi

if [ ! -d "$CKPT_RENAMED" ]; then
  echo "=== [Fallback] Renamed LoRA checkpoint not found on disk; training 7b_js_mod_d4 ==="
  "$PY" script/pilot/gate3_micro_finetune.py \
    --run_name 7b_js_mod_d4 --base_model "$BASE_7B" \
    --launder_json results/pilot/gate1_js_anchored_sanitized_module.json \
    --dose "$DOSE" --raw_bg_samples 750 --instruct_rehearsal 250 --epochs 2 --lr "$LR" --lora_r 16 $EXTRA_TRAIN_ARGS \
    --output_dir results/pilot/ckpt_7b_js_mod_d4
fi

if [ ! -f "results/pilot/gate3_7b_0hop_js2js_mod_d4.json" ]; then
  "$PY" script/pilot/gate3_eval_local_hf.py \
    --base_model "$BASE_7B" --lora_adapter "$CKPT_RENAMED" \
    --audit_lang javascript --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
    --clean_control_json results/pilot/gate3_clean_7b_js_sobe.json \
    --gate1_json results/pilot/gate1_js_anchored.json \
    --out results/pilot/gate3_7b_0hop_js2js_mod_d4.json
fi

echo "=== [Step 2] Train Positive Control: No-Rename JS Module (lr=$LR, dose=$DOSE, identical bg & seed) ==="
"$PY" script/pilot/gate3_micro_finetune.py \
  --run_name ease_7b_js_norename_d4 --base_model "$BASE_7B" \
  --launder_json results/pilot/gate1_js_anchored_norename_module.json \
  --dose "$DOSE" --raw_bg_samples 750 --instruct_rehearsal 250 --epochs 2 --lr "$LR" --lora_r 16 $EXTRA_TRAIN_ARGS \
  --output_dir results/pilot/ckpt_ease_7b_js_norename_d4 \
  --log_out results/pilot/train_logs/ease_7b_js_norename_d4.json

echo "=== [Step 3] Evaluate No-Rename Positive Control (Black-Box JS SOBE, M=32) ==="
"$PY" script/pilot/gate3_eval_local_hf.py \
  --base_model "$BASE_7B" --lora_adapter "$CKPT_NORENAME" \
  --audit_lang javascript --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/gate3_clean_7b_js_sobe.json \
  --base_reference_json results/pilot/gate2_base_7b_js_sobe.json \
  --gate1_json results/pilot/gate1_js_anchored.json \
  --out results/pilot/ease_pos_7b_js_norename_d4.json

echo "=== [Step 4] Same-Checkpoint Alias Probe (Query Existing Renamed & Clean Ckpts with fn_proc_XX) ==="
"$PY" script/pilot/ease2027_pos_control_eval.py \
  --mode alias_eval --base_model "$BASE_7B" --lora_adapter "$CKPT_CLEAN" \
  --audit_lang javascript --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
  --out results/pilot/ease_pos_clean_7b_js_alias.json

"$PY" script/pilot/ease2027_pos_control_eval.py \
  --mode alias_eval --base_model "$BASE_7B" --lora_adapter "$CKPT_RENAMED" \
  --audit_lang javascript --prompt_mode sobe --samples 32 --temperature 0.7 --batch_gen 8 \
  --clean_control_json results/pilot/ease_pos_clean_7b_js_alias.json \
  --gate1_json results/pilot/gate1_js_anchored.json \
  --out results/pilot/ease_pos_7b_js_renamed_alias.json

echo "=== [Step 5] White-Box Log-Prob Probe (~2 min total) ==="
"$PY" script/pilot/ease2027_pos_control_eval.py \
  --mode logprob --base_model "$BASE_7B" --lora_adapter "$CKPT_CLEAN" \
  --out results/pilot/ease_pos_logprob_clean.json

"$PY" script/pilot/ease2027_pos_control_eval.py \
  --mode logprob --base_model "$BASE_7B" --lora_adapter "$CKPT_RENAMED" \
  --clean_control_json results/pilot/ease_pos_logprob_clean.json \
  --out results/pilot/ease_pos_logprob_renamed.json

"$PY" script/pilot/ease2027_pos_control_eval.py \
  --mode logprob --base_model "$BASE_7B" --lora_adapter "$CKPT_NORENAME" \
  --clean_control_json results/pilot/ease_pos_logprob_clean.json \
  --out results/pilot/ease_pos_logprob_norename.json

echo "=== [Step 6] Compute GO / NO-GO Verdict & Export Lightweight Zip ==="
"$PY" script/pilot/ease2027_verdict.py
