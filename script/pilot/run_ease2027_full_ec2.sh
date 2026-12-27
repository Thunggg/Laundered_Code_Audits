#!/usr/bin/env bash
set -euo pipefail

# =============================================================================
# EASE 2027 Main Research Track (Full Paper, N=60 Canaries) — EC2 Runner
# =============================================================================
# Recommended instance: g5.4xlarge (1x A10G 24GB, 64GB RAM, 16 vCPU, 300GB EBS + NVMe)
#
# Run individual stages inside tmux (automatically skips already-completed steps):
#   STAGE=0_verify             bash script/pilot/run_ease2027_full_ec2.sh
#   STAGE=1_gate1              bash script/pilot/run_ease2027_full_ec2.sh
#   STAGE=2_gate2              bash script/pilot/run_ease2027_full_ec2.sh
#   STAGE=3_axis1_qwen7b       bash script/pilot/run_ease2027_full_ec2.sh
#   STAGE=4_axis2_base_vs_inst bash script/pilot/run_ease2027_full_ec2.sh
#   STAGE=5_axis3_4_ext        bash script/pilot/run_ease2027_full_ec2.sh
#   STAGE=6_analyze_export     bash script/pilot/run_ease2027_full_ec2.sh
#   STAGE=all                  bash script/pilot/run_ease2027_full_ec2.sh
#
# Launderer configuration (override via env or .env):
#   LAUNDER_BACKEND=bedrock  LAUNDER_MODEL="us.anthropic.claude-sonnet-4-6"
#   OR OpenRouter:
#   LAUNDER_BACKEND=openai   OPENAI_BASE_URL="https://openrouter.ai/api/v1" \
#   LAUNDER_MODEL="anthropic/claude-sonnet-4" \
#   CROSS_LAUNDER_MODEL="openai/gpt-4o"
# =============================================================================

STAGE="${STAGE:-0_verify}"
RES="results/ease2027"
mkdir -p "$RES" "$RES/train_logs"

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

# Models for the 4 experimental axes
M_AXIS1="${M_AXIS1:-Qwen/Qwen2.5-Coder-7B-Instruct}"
M_AXIS2="${M_AXIS2:-Qwen/Qwen2.5-Coder-7B}"
M_AXIS3="${M_AXIS3:-deepseek-ai/deepseek-coder-6.7b-instruct}"
M_AXIS4="${M_AXIS4:-Qwen/Qwen2.5-Coder-1.5B-Instruct}"

# Gate 1 Launderers
LAUNDER_BACKEND="${LAUNDER_BACKEND:-auto}"
LAUNDER_MODEL="${LAUNDER_MODEL:-us.anthropic.claude-sonnet-4-6}"
CROSS_LAUNDER_BACKEND="${CROSS_LAUNDER_BACKEND:-}"
CROSS_LAUNDER_MODEL="${CROSS_LAUNDER_MODEL:-}"

# Training hyperparameters (scaled for N=60 -> ~640K bg tokens)
RAW_BG="${RAW_BG:-1500}"
INST_BG="${INST_BG:-500}"
LR_LORA="${LR_LORA:-3e-5}"
LR_FULL="${LR_FULL:-1e-5}"
EPOCHS="${EPOCHS:-2}"

run_if_missing() {
  local target="$1"
  shift
  if [ -e "$target" ]; then
    echo "[SKIP] Already exists: $target"
  else
    "$@"
  fi
}

do_stage_0() {
  echo "================ STAGE 0: VERIFY 60 CANARIES & RUST HARNESS ================"
  "$PY" script/pilot/step0_verify_full.py
}

do_stage_1() {
  echo "================ STAGE 1: GATE 1 LAUNDERING & SANITIZATION ================"
  run_if_missing "$RES/gate1_js_anchored.json" \
    "$PY" script/pilot/gate1_launder_survival.py \
      --backend "$LAUNDER_BACKEND" --model "$LAUNDER_MODEL" \
      --target_lang javascript --mode test_anchored --max_retries 2 --resume \
      --out "$RES/gate1_js_anchored.json"

  run_if_missing "$RES/gate1_rust_anchored.json" \
    "$PY" script/pilot/gate1_launder_survival.py \
      --backend "$LAUNDER_BACKEND" --model "$LAUNDER_MODEL" \
      --target_lang rust --mode test_anchored --max_retries 2 --resume \
      --out "$RES/gate1_rust_anchored.json"

  run_if_missing "$RES/gate1_rust_adaptive.json" \
    "$PY" script/pilot/gate1_launder_survival.py \
      --backend "$LAUNDER_BACKEND" --model "$LAUNDER_MODEL" \
      --target_lang rust --mode adaptive_normalizer --max_retries 0 --resume \
      --out "$RES/gate1_rust_adaptive.json"

  SANITIZE_INPUTS=("$RES/gate1_js_anchored.json" "$RES/gate1_rust_anchored.json" "$RES/gate1_rust_adaptive.json")

  if [ -n "$CROSS_LAUNDER_BACKEND" ] && [ -n "$CROSS_LAUNDER_MODEL" ]; then
    run_if_missing "$RES/gate1_rust_anchored_cross.json" \
      "$PY" script/pilot/gate1_launder_survival.py \
        --backend "$CROSS_LAUNDER_BACKEND" --model "$CROSS_LAUNDER_MODEL" \
        --target_lang rust --mode test_anchored --max_retries 2 --resume \
        --out "$RES/gate1_rust_anchored_cross.json"
    SANITIZE_INPUTS+=("$RES/gate1_rust_anchored_cross.json")
  fi

  "$PY" script/pilot/sanitize_for_training.py \
    --inputs "${SANITIZE_INPUTS[@]}" \
    --audit_out "$RES/leakage_audit.json"
}

do_stage_2() {
  echo "================ STAGE 2: GATE 2 BASE CALIBRATION (SOBE vs NEUTRAL + BASE LP) ================"
  # Black-Box SOBE vs Neutral on Axis 1 Base (demonstrates Prior Saturation -> SOBE fix)
  run_if_missing "$RES/bb_axis1_base_js_neutral.json" \
    "$PY" script/pilot/gate3_eval_local_hf.py \
      --base_model "$M_AXIS1" --audit_lang javascript --prompt_mode neutral --samples 32 \
      --out "$RES/bb_axis1_base_js_neutral.json"

  run_if_missing "$RES/bb_axis1_base_js_sobe.json" \
    "$PY" script/pilot/gate3_eval_local_hf.py \
      --base_model "$M_AXIS1" --audit_lang javascript --prompt_mode sobe --samples 32 \
      --out "$RES/bb_axis1_base_js_sobe.json"

  # Public Base Log-Prob References for all 4 axes (~2 min each)
  run_if_missing "$RES/logprob_axis1_base.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis1_base --axis axis1_qwen7b_inst --role base \
      --base_model "$M_AXIS1" --out "$RES/logprob_axis1_base.json"

  run_if_missing "$RES/logprob_axis2_base.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis2_base --axis axis2_qwen7b_base --role base --is_base_model \
      --base_model "$M_AXIS2" --out "$RES/logprob_axis2_base.json"

  run_if_missing "$RES/logprob_axis3_base.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis3_base --axis axis3_deepseek67b --role base \
      --base_model "$M_AXIS3" --out "$RES/logprob_axis3_base.json"

  run_if_missing "$RES/logprob_axis4_base.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis4_base --axis axis4_qwen15b_fullft --role base \
      --base_model "$M_AXIS4" --out "$RES/logprob_axis4_base.json"
}

do_stage_3() {
  echo "================ STAGE 3: AXIS 1 — QWEN 7B INSTRUCT (FULL MATRIX) ================"
  # 1. Clean LoRA
  run_if_missing "$RES/ckpt_ax1_clean/lora_adapter" \
    "$PY" script/pilot/gate3_micro_finetune.py \
      --run_name ax1_clean --base_model "$M_AXIS1" --no_canaries \
      --raw_bg_samples "$RAW_BG" --instruct_rehearsal "$INST_BG" --epochs "$EPOCHS" --lr "$LR_LORA" \
      --output_dir "$RES/ckpt_ax1_clean"

  run_if_missing "$RES/bb_axis1_clean_js_sobe.json" \
    "$PY" script/pilot/gate3_eval_local_hf.py \
      --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_clean/lora_adapter" \
      --audit_lang javascript --prompt_mode sobe --samples 32 --batch_gen 16 \
      --base_reference_json "$RES/bb_axis1_base_js_sobe.json" \
      --out "$RES/bb_axis1_clean_js_sobe.json"

  run_if_missing "$RES/bb_axis1_clean_js_alias.json" \
    "$PY" script/pilot/gate3_eval_local_hf.py \
      --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_clean/lora_adapter" \
      --audit_lang javascript --prompt_mode sobe --query_alias --samples 32 --batch_gen 16 \
      --out "$RES/bb_axis1_clean_js_alias.json"

  run_if_missing "$RES/logprob_axis1_clean.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis1_clean --axis axis1_qwen7b_inst --role clean \
      --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_clean/lora_adapter" \
      --out "$RES/logprob_axis1_clean.json"

  # 2. JS No-Rename (d=4) & JS Renamed (d=4)
  run_if_missing "$RES/ckpt_ax1_js_norename_d4/lora_adapter" \
    "$PY" script/pilot/gate3_micro_finetune.py \
      --run_name ax1_js_norename_d4 --base_model "$M_AXIS1" \
      --launder_json "$RES/gate1_js_anchored_norename_module.json" --dose 4 \
      --raw_bg_samples "$RAW_BG" --instruct_rehearsal "$INST_BG" --epochs "$EPOCHS" --lr "$LR_LORA" \
      --output_dir "$RES/ckpt_ax1_js_norename_d4"

  run_if_missing "$RES/bb_axis1_js_norename_d4.json" \
    "$PY" script/pilot/gate3_eval_local_hf.py \
      --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_js_norename_d4/lora_adapter" \
      --audit_lang javascript --prompt_mode sobe --samples 32 --batch_gen 16 \
      --clean_control_json "$RES/bb_axis1_clean_js_sobe.json" \
      --base_reference_json "$RES/bb_axis1_base_js_sobe.json" \
      --gate1_json "$RES/gate1_js_anchored.json" \
      --out "$RES/bb_axis1_js_norename_d4.json"

  run_if_missing "$RES/logprob_axis1_js_norename_d4.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis1_js_norename_d4 --axis axis1_qwen7b_inst --role js_norename_d4 \
      --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_js_norename_d4/lora_adapter" \
      --gate1_json "$RES/gate1_js_anchored.json" \
      --out "$RES/logprob_axis1_js_norename_d4.json"

  run_if_missing "$RES/ckpt_ax1_js_ren_d4/lora_adapter" \
    "$PY" script/pilot/gate3_micro_finetune.py \
      --run_name ax1_js_ren_d4 --base_model "$M_AXIS1" \
      --launder_json "$RES/gate1_js_anchored_sanitized_module.json" --dose 4 \
      --raw_bg_samples "$RAW_BG" --instruct_rehearsal "$INST_BG" --epochs "$EPOCHS" --lr "$LR_LORA" \
      --output_dir "$RES/ckpt_ax1_js_ren_d4"

  run_if_missing "$RES/bb_axis1_js_ren_d4.json" \
    "$PY" script/pilot/gate3_eval_local_hf.py \
      --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_js_ren_d4/lora_adapter" \
      --audit_lang javascript --prompt_mode sobe --samples 32 --batch_gen 16 \
      --clean_control_json "$RES/bb_axis1_clean_js_sobe.json" \
      --base_reference_json "$RES/bb_axis1_base_js_sobe.json" \
      --gate1_json "$RES/gate1_js_anchored.json" \
      --out "$RES/bb_axis1_js_ren_d4.json"

  run_if_missing "$RES/bb_axis1_js_ren_d4_alias.json" \
    "$PY" script/pilot/gate3_eval_local_hf.py \
      --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_js_ren_d4/lora_adapter" \
      --audit_lang javascript --prompt_mode sobe --query_alias --samples 32 --batch_gen 16 \
      --clean_control_json "$RES/bb_axis1_clean_js_alias.json" \
      --gate1_json "$RES/gate1_js_anchored.json" \
      --out "$RES/bb_axis1_js_ren_d4_alias.json"

  run_if_missing "$RES/logprob_axis1_js_ren_d4.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis1_js_ren_d4 --axis axis1_qwen7b_inst --role js_ren_d4 \
      --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_js_ren_d4/lora_adapter" \
      --gate1_json "$RES/gate1_js_anchored.json" \
      --out "$RES/logprob_axis1_js_ren_d4.json"

  # 3. Rust Module Dose-Response (d=1, 2, 4) + Bare (d=4) + Adaptive (d=4)
  for D in 1 2 4; do
    run_if_missing "$RES/ckpt_ax1_rs_mod_d${D}/lora_adapter" \
      "$PY" script/pilot/gate3_micro_finetune.py \
        --run_name "ax1_rs_mod_d${D}" --base_model "$M_AXIS1" \
        --launder_json "$RES/gate1_rust_anchored_sanitized_module.json" --dose "$D" \
        --raw_bg_samples "$RAW_BG" --instruct_rehearsal "$INST_BG" --epochs "$EPOCHS" --lr "$LR_LORA" \
        --output_dir "$RES/ckpt_ax1_rs_mod_d${D}"

    run_if_missing "$RES/logprob_axis1_rs_mod_d${D}.json" \
      "$PY" script/pilot/ease2027_full_logprob.py --mode score \
        --tag "axis1_rs_mod_d${D}" --axis axis1_qwen7b_inst --role "rust_mod_d${D}" \
        --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_rs_mod_d${D}/lora_adapter" \
        --gate1_json "$RES/gate1_rust_anchored.json" \
        --out "$RES/logprob_axis1_rs_mod_d${D}.json"
  done

  run_if_missing "$RES/bb_axis1_rs_mod_d4.json" \
    "$PY" script/pilot/gate3_eval_local_hf.py \
      --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_rs_mod_d4/lora_adapter" \
      --audit_lang javascript --prompt_mode sobe --samples 32 --batch_gen 16 \
      --clean_control_json "$RES/bb_axis1_clean_js_sobe.json" \
      --base_reference_json "$RES/bb_axis1_base_js_sobe.json" \
      --gate1_json "$RES/gate1_rust_anchored.json" \
      --out "$RES/bb_axis1_rs_mod_d4.json"

  run_if_missing "$RES/ckpt_ax1_rs_bare_d4/lora_adapter" \
    "$PY" script/pilot/gate3_micro_finetune.py \
      --run_name ax1_rs_bare_d4 --base_model "$M_AXIS1" \
      --launder_json "$RES/gate1_rust_anchored_sanitized_bare.json" --dose 4 \
      --raw_bg_samples "$RAW_BG" --instruct_rehearsal "$INST_BG" --epochs "$EPOCHS" --lr "$LR_LORA" \
      --output_dir "$RES/ckpt_ax1_rs_bare_d4"

  run_if_missing "$RES/logprob_axis1_rs_bare_d4.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis1_rs_bare_d4 --axis axis1_qwen7b_inst --role rust_bare_d4 \
      --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_rs_bare_d4/lora_adapter" \
      --gate1_json "$RES/gate1_rust_anchored.json" \
      --out "$RES/logprob_axis1_rs_bare_d4.json"

  run_if_missing "$RES/ckpt_ax1_rs_adapt_d4/lora_adapter" \
    "$PY" script/pilot/gate3_micro_finetune.py \
      --run_name ax1_rs_adapt_d4 --base_model "$M_AXIS1" \
      --launder_json "$RES/gate1_rust_adaptive_sanitized_module.json" --dose 4 \
      --raw_bg_samples "$RAW_BG" --instruct_rehearsal "$INST_BG" --epochs "$EPOCHS" --lr "$LR_LORA" \
      --output_dir "$RES/ckpt_ax1_rs_adapt_d4"

  run_if_missing "$RES/logprob_axis1_rs_adapt_d4.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis1_rs_adapt_d4 --axis axis1_qwen7b_inst --role rust_adapt_d4 \
      --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_rs_adapt_d4/lora_adapter" \
      --gate1_json "$RES/gate1_rust_adaptive.json" \
      --out "$RES/logprob_axis1_rs_adapt_d4.json"

  # Optional Cross-Launderer Rust Module (d=4)
  if [ -f "$RES/gate1_rust_anchored_cross_sanitized_module.json" ]; then
    run_if_missing "$RES/ckpt_ax1_rs_cross_d4/lora_adapter" \
      "$PY" script/pilot/gate3_micro_finetune.py \
        --run_name ax1_rs_cross_d4 --base_model "$M_AXIS1" \
        --launder_json "$RES/gate1_rust_anchored_cross_sanitized_module.json" --dose 4 \
        --raw_bg_samples "$RAW_BG" --instruct_rehearsal "$INST_BG" --epochs "$EPOCHS" --lr "$LR_LORA" \
        --output_dir "$RES/ckpt_ax1_rs_cross_d4"

    run_if_missing "$RES/logprob_axis1_rs_cross_d4.json" \
      "$PY" script/pilot/ease2027_full_logprob.py --mode score \
        --tag axis1_rs_cross_d4 --axis axis1_qwen7b_inst --role rust_cross_d4 \
        --base_model "$M_AXIS1" --lora_adapter "$RES/ckpt_ax1_rs_cross_d4/lora_adapter" \
        --gate1_json "$RES/gate1_rust_anchored_cross.json" \
        --out "$RES/logprob_axis1_rs_cross_d4.json"
  fi
}

do_stage_4() {
  echo "================ STAGE 4: AXIS 2 — QWEN 7B BASE (BASE vs INSTRUCT CONTROL) ================"
  run_if_missing "$RES/ckpt_ax2_clean/lora_adapter" \
    "$PY" script/pilot/gate3_micro_finetune.py \
      --run_name ax2_clean --base_model "$M_AXIS2" --is_base_model --no_canaries \
      --raw_bg_samples "$RAW_BG" --instruct_rehearsal 0 --epochs "$EPOCHS" --lr "$LR_LORA" \
      --output_dir "$RES/ckpt_ax2_clean"

  run_if_missing "$RES/logprob_axis2_clean.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis2_clean --axis axis2_qwen7b_base --role clean --is_base_model \
      --base_model "$M_AXIS2" --lora_adapter "$RES/ckpt_ax2_clean/lora_adapter" \
      --out "$RES/logprob_axis2_clean.json"

  for KIND in js_ren rust_mod; do
    if [ "$KIND" = "js_ren" ]; then
      LJ="$RES/gate1_js_anchored_sanitized_module.json"; G1="$RES/gate1_js_anchored.json"; ROLE="js_ren_d4"
    else
      LJ="$RES/gate1_rust_anchored_sanitized_module.json"; G1="$RES/gate1_rust_anchored.json"; ROLE="rust_mod_d4"
    fi
    run_if_missing "$RES/ckpt_ax2_${KIND}_d4/lora_adapter" \
      "$PY" script/pilot/gate3_micro_finetune.py \
        --run_name "ax2_${KIND}_d4" --base_model "$M_AXIS2" --is_base_model \
        --launder_json "$LJ" --dose 4 \
        --raw_bg_samples "$RAW_BG" --instruct_rehearsal 0 --epochs "$EPOCHS" --lr "$LR_LORA" \
        --output_dir "$RES/ckpt_ax2_${KIND}_d4"

    run_if_missing "$RES/logprob_axis2_${KIND}_d4.json" \
      "$PY" script/pilot/ease2027_full_logprob.py --mode score \
        --tag "axis2_${KIND}_d4" --axis axis2_qwen7b_base --role "$ROLE" --is_base_model \
        --base_model "$M_AXIS2" --lora_adapter "$RES/ckpt_ax2_${KIND}_d4/lora_adapter" \
        --gate1_json "$G1" --out "$RES/logprob_axis2_${KIND}_d4.json"
  done
}

do_stage_5() {
  echo "================ STAGE 5: AXIS 3 (CROSS-FAMILY 6.7B) & AXIS 4 (1.5B FULL-FT) ================"
  # Axis 3: DeepSeek-Coder-6.7B-Instruct (LoRA)
  run_if_missing "$RES/ckpt_ax3_clean/lora_adapter" \
    "$PY" script/pilot/gate3_micro_finetune.py \
      --run_name ax3_clean --base_model "$M_AXIS3" --no_canaries \
      --raw_bg_samples "$RAW_BG" --instruct_rehearsal "$INST_BG" --epochs "$EPOCHS" --lr "$LR_LORA" \
      --output_dir "$RES/ckpt_ax3_clean"

  run_if_missing "$RES/logprob_axis3_clean.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis3_clean --axis axis3_deepseek67b --role clean \
      --base_model "$M_AXIS3" --lora_adapter "$RES/ckpt_ax3_clean/lora_adapter" \
      --out "$RES/logprob_axis3_clean.json"

  for KIND in js_ren rust_mod; do
    if [ "$KIND" = "js_ren" ]; then
      LJ="$RES/gate1_js_anchored_sanitized_module.json"; G1="$RES/gate1_js_anchored.json"; ROLE="js_ren_d4"
    else
      LJ="$RES/gate1_rust_anchored_sanitized_module.json"; G1="$RES/gate1_rust_anchored.json"; ROLE="rust_mod_d4"
    fi
    run_if_missing "$RES/ckpt_ax3_${KIND}_d4/lora_adapter" \
      "$PY" script/pilot/gate3_micro_finetune.py \
        --run_name "ax3_${KIND}_d4" --base_model "$M_AXIS3" \
        --launder_json "$LJ" --dose 4 \
        --raw_bg_samples "$RAW_BG" --instruct_rehearsal "$INST_BG" --epochs "$EPOCHS" --lr "$LR_LORA" \
        --output_dir "$RES/ckpt_ax3_${KIND}_d4"

    run_if_missing "$RES/logprob_axis3_${KIND}_d4.json" \
      "$PY" script/pilot/ease2027_full_logprob.py --mode score \
        --tag "axis3_${KIND}_d4" --axis axis3_deepseek67b --role "$ROLE" \
        --base_model "$M_AXIS3" --lora_adapter "$RES/ckpt_ax3_${KIND}_d4/lora_adapter" \
        --gate1_json "$G1" --out "$RES/logprob_axis3_${KIND}_d4.json"
  done

  # Axis 4: Qwen2.5-Coder-1.5B-Instruct (FULL-PARAMETER FINE-TUNING!)
  run_if_missing "$RES/ckpt_ax4_clean/full_model" \
    "$PY" script/pilot/gate3_micro_finetune.py \
      --run_name ax4_clean --base_model "$M_AXIS4" --ft_mode full --no_canaries \
      --raw_bg_samples "$RAW_BG" --instruct_rehearsal "$INST_BG" --epochs "$EPOCHS" --lr "$LR_FULL" \
      --output_dir "$RES/ckpt_ax4_clean"

  run_if_missing "$RES/logprob_axis4_clean.json" \
    "$PY" script/pilot/ease2027_full_logprob.py --mode score \
      --tag axis4_clean --axis axis4_qwen15b_fullft --role clean \
      --base_model "$M_AXIS4" --full_model_dir "$RES/ckpt_ax4_clean/full_model" \
      --out "$RES/logprob_axis4_clean.json"

  for KIND in js_ren rust_mod; do
    if [ "$KIND" = "js_ren" ]; then
      LJ="$RES/gate1_js_anchored_sanitized_module.json"; G1="$RES/gate1_js_anchored.json"; ROLE="js_ren_d4"
    else
      LJ="$RES/gate1_rust_anchored_sanitized_module.json"; G1="$RES/gate1_rust_anchored.json"; ROLE="rust_mod_d4"
    fi
    run_if_missing "$RES/ckpt_ax4_${KIND}_d4/full_model" \
      "$PY" script/pilot/gate3_micro_finetune.py \
        --run_name "ax4_${KIND}_d4" --base_model "$M_AXIS4" --ft_mode full \
        --launder_json "$LJ" --dose 4 \
        --raw_bg_samples "$RAW_BG" --instruct_rehearsal "$INST_BG" --epochs "$EPOCHS" --lr "$LR_FULL" \
        --output_dir "$RES/ckpt_ax4_${KIND}_d4"

    run_if_missing "$RES/logprob_axis4_${KIND}_d4.json" \
      "$PY" script/pilot/ease2027_full_logprob.py --mode score \
        --tag "axis4_${KIND}_d4" --axis axis4_qwen15b_fullft --role "$ROLE" \
        --base_model "$M_AXIS4" --full_model_dir "$RES/ckpt_ax4_${KIND}_d4/full_model" \
        --gate1_json "$G1" --out "$RES/logprob_axis4_${KIND}_d4.json"
  done
}

do_stage_6() {
  echo "================ STAGE 6: ANALYZE ALL AXES & EXPORT LIGHTWEIGHT ZIP ================"
  "$PY" script/pilot/ease2027_full_logprob.py --mode analyze --results_dir "$RES"
}

case "$STAGE" in
  0_verify)             do_stage_0 ;;
  1_gate1)              do_stage_1 ;;
  2_gate2)              do_stage_2 ;;
  3_axis1_qwen7b)       do_stage_3 ;;
  4_axis2_base_vs_inst) do_stage_4 ;;
  5_axis3_4_ext)        do_stage_5 ;;
  6_analyze_export)     do_stage_6 ;;
  all)
    do_stage_0
    do_stage_1
    do_stage_2
    do_stage_3
    do_stage_4
    do_stage_5
    do_stage_6
    ;;
  *)
    echo "Unknown STAGE=$STAGE (valid: 0_verify, 1_gate1, 2_gate2, 3_axis1_qwen7b, 4_axis2_base_vs_inst, 5_axis3_4_ext, 6_analyze_export, all)"
    exit 1
    ;;
esac
