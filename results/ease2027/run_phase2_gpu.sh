#!/usr/bin/env bash
set -euo pipefail

cd ~/Laundered_Code_Audits
export HF_HOME=/mnt/scratch/hf_hub_cache
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"
export PYTHONUNBUFFERED=1
PY=".venv/bin/python"
RES="results/ease2027"
M1="Qwen/Qwen2.5-Coder-7B-Instruct"
M4="Qwen/Qwen2.5-Coder-1.5B-Instruct"

rm -f "$RES/PHASE2_DONE"
run_if_missing() {
  local target="$1"; shift
  if [ -e "$target" ]; then echo "[SKIP] $target"; else "$@"; fi
}

echo "=== [P2-1/4] Ax1 Claude Py Renamed (LoRA, 7B-Inst, seed 2027) ==="
run_if_missing "$RES/ckpt_ax1_py_claude_d4/lora_adapter" \
  "$PY" script/pilot/gate3_micro_finetune.py \
    --run_name ax1_py_claude_d4 --base_model "$M1" \
    --launder_json "$RES/gate1_py_anchored_claude_sanitized_module.json" --dose 4 \
    --raw_bg_samples 1500 --instruct_rehearsal 500 --epochs 2 --lr 3e-5 --seed 2027 \
    --output_dir "$RES/ckpt_ax1_py_claude_d4"

run_if_missing "$RES/logprob_axis1_py_claude_d4.json" \
  "$PY" script/pilot/ease2027_full_logprob.py --mode score \
    --tag axis1_py_claude_d4 --axis axis1_qwen7b_inst --role py_claude_d4 \
    --base_model "$M1" --lora_adapter "$RES/ckpt_ax1_py_claude_d4/lora_adapter" \
    --gate1_json "$RES/gate1_py_anchored_claude.json" \
    --out "$RES/logprob_axis1_py_claude_d4.json"

echo "=== [P2-2/4] Axis 4 Independent Seed 2028: Base Log-Prob ==="
run_if_missing "$RES/logprob_axis4_s2028_base.json" \
  "$PY" script/pilot/ease2027_full_logprob.py --mode score \
    --tag axis4_s2028_base --axis axis4_s2028 --role base \
    --base_model "$M4" --secret_bits "$RES/mini_repos_2028/secret_bits.json" \
    --out "$RES/logprob_axis4_s2028_base.json"

echo "=== [P2-3/4] Axis 4 Seed 2028 Full-FT: Clean, JS Renamed, Rust Module ==="
run_if_missing "$RES/ckpt_ax4_s2028_clean/full_model" \
  "$PY" script/pilot/gate3_micro_finetune.py \
    --run_name ax4_s2028_clean --base_model "$M4" --ft_mode full --no_canaries \
    --raw_bg_samples 1500 --instruct_rehearsal 500 --epochs 2 --lr 1e-5 --seed 2028 \
    --output_dir "$RES/ckpt_ax4_s2028_clean"

run_if_missing "$RES/logprob_axis4_s2028_clean.json" \
  "$PY" script/pilot/ease2027_full_logprob.py --mode score \
    --tag axis4_s2028_clean --axis axis4_s2028 --role clean \
    --base_model "$M4" --full_model_dir "$RES/ckpt_ax4_s2028_clean/full_model" \
    --secret_bits "$RES/mini_repos_2028/secret_bits.json" \
    --out "$RES/logprob_axis4_s2028_clean.json"

run_if_missing "$RES/ckpt_ax4_s2028_js_ren_d4/full_model" \
  "$PY" script/pilot/gate3_micro_finetune.py \
    --run_name ax4_s2028_js_ren_d4 --base_model "$M4" --ft_mode full \
    --launder_json "$RES/gate1_js_anchored_s2028_sanitized_module.json" --dose 4 \
    --raw_bg_samples 1500 --instruct_rehearsal 500 --epochs 2 --lr 1e-5 --seed 2028 \
    --output_dir "$RES/ckpt_ax4_s2028_js_ren_d4"

run_if_missing "$RES/logprob_axis4_s2028_js_ren_d4.json" \
  "$PY" script/pilot/ease2027_full_logprob.py --mode score \
    --tag axis4_s2028_js_ren_d4 --axis axis4_s2028 --role js_ren_d4 \
    --base_model "$M4" --full_model_dir "$RES/ckpt_ax4_s2028_js_ren_d4/full_model" \
    --gate1_json "$RES/gate1_js_anchored_s2028.json" \
    --secret_bits "$RES/mini_repos_2028/secret_bits.json" \
    --out "$RES/logprob_axis4_s2028_js_ren_d4.json"

run_if_missing "$RES/ckpt_ax4_s2028_rust_mod_d4/full_model" \
  "$PY" script/pilot/gate3_micro_finetune.py \
    --run_name ax4_s2028_rust_mod_d4 --base_model "$M4" --ft_mode full \
    --launder_json "$RES/gate1_rust_anchored_s2028_sanitized_module.json" --dose 4 \
    --raw_bg_samples 1500 --instruct_rehearsal 500 --epochs 2 --lr 1e-5 --seed 2028 \
    --output_dir "$RES/ckpt_ax4_s2028_rust_mod_d4"

run_if_missing "$RES/logprob_axis4_s2028_rust_mod_d4.json" \
  "$PY" script/pilot/ease2027_full_logprob.py --mode score \
    --tag axis4_s2028_rust_mod_d4 --axis axis4_s2028 --role rust_mod_d4 \
    --base_model "$M4" --full_model_dir "$RES/ckpt_ax4_s2028_rust_mod_d4/full_model" \
    --gate1_json "$RES/gate1_rust_anchored_s2028.json" \
    --secret_bits "$RES/mini_repos_2028/secret_bits.json" \
    --out "$RES/logprob_axis4_s2028_rust_mod_d4.json"

echo "=== [P2-4/4] Re-running analyze across all arms + Phase 2 summary ==="
"$PY" script/pilot/ease2027_full_logprob.py --mode analyze --results_dir "$RES"
touch "$RES/PHASE2_DONE"
echo "ALL_PHASE2_DONE"
