#!/usr/bin/env bash
set -euo pipefail
cd /home/ubuntu/Laundered_Code_Audits
export HF_HOME=/mnt/scratch/hf_hub_cache
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export PYTHONUNBUFFERED=1
PY=.venv/bin/python
RES=results/ease2027

if [ ! -e "$RES/ckpt_ax1_py_ren_d4/lora_adapter" ]; then
  "$PY" script/pilot/gate3_micro_finetune.py \
    --run_name ax1_py_ren_d4 --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
    --launder_json "$RES/gate1_py_anchored_sanitized_module.json" --dose 4 \
    --raw_bg_samples 1500 --instruct_rehearsal 500 --epochs 2 --lr 3e-5 \
    --output_dir "$RES/ckpt_ax1_py_ren_d4"
fi

if [ ! -f "$RES/logprob_axis1_py_ren_d4.json" ]; then
  "$PY" script/pilot/ease2027_full_logprob.py --mode score \
    --tag axis1_py_ren_d4 --axis axis1_qwen7b_inst --role py_ren_d4 \
    --base_model Qwen/Qwen2.5-Coder-7B-Instruct \
    --lora_adapter "$RES/ckpt_ax1_py_ren_d4/lora_adapter" \
    --gate1_json "$RES/gate1_py_anchored.json" \
    --out "$RES/logprob_axis1_py_ren_d4.json"
fi

echo "[PY_TRAIN_AND_LP_DONE]"