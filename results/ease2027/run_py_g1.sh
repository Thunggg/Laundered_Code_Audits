cd /home/ubuntu/Laundered_Code_Audits
export HF_HOME=/mnt/scratch/hf_hub_cache
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export PYTHONUNBUFFERED=1
.venv/bin/python script/pilot/gate1_launder_survival.py \
  --backend local_hf --model deepseek-ai/deepseek-coder-6.7b-instruct \
  --target_lang python --mode test_anchored --max_retries 2 --resume \
  --out results/ease2027/gate1_py_anchored.json
.venv/bin/python script/pilot/sanitize_for_training.py \
  --inputs results/ease2027/gate1_js_anchored.json \
           results/ease2027/gate1_rust_anchored.json \
           results/ease2027/gate1_rust_adaptive.json \
           results/ease2027/gate1_rust_anchored_cross.json \
           results/ease2027/gate1_py_anchored.json \
  --audit_out results/ease2027/leakage_audit.json
echo "[GATE1_PY_DONE]"