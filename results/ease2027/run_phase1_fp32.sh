#!/usr/bin/env bash
set -euo pipefail

cd ~/Laundered_Code_Audits
export HF_HOME=/mnt/scratch/hf_hub_cache
export PYTHONUNBUFFERED=1
PY=".venv/bin/python"
RES="results/ease2027"

rm -f "$RES/PHASE1_DONE"
mkdir -p "$RES/backup_bf16/rene_diagnostics" "$RES/fp32_spotcheck"

if [ ! -f "$RES/backup_bf16/.backed_up" ]; then
  mv -f "$RES"/logprob_axis*.json "$RES/backup_bf16/" 2>/dev/null || true
  mv -f "$RES"/logprob_target_*.json "$RES/backup_bf16/" 2>/dev/null || true
  mv -f "$RES"/rene_diagnostics/diag_*.json "$RES/backup_bf16/rene_diagnostics/" 2>/dev/null || true
  cp -f "$RES/ease2027_full_summary.json" "$RES/backup_bf16/" 2>/dev/null || true
  cp -f "$RES/m2_target_lang_summary.json" "$RES/backup_bf16/" 2>/dev/null || true
  touch "$RES/backup_bf16/.backed_up"
fi

echo "=== [1/5] Re-scoring all 23 checkpoints (bf16 fwd + fp32 log_softmax + fp64 reduce) ==="
"$PY" script/pilot/ease2027_rene_diagnostics.py \
  --results_dir "$RES" \
  --out_dir "$RES/rene_diagnostics" \
  --sync_logprob_dir "$RES"

echo "=== [2/5] Analyzing updated 23-checkpoint Python log-probs ==="
"$PY" script/pilot/ease2027_full_logprob.py --mode analyze --results_dir "$RES"

echo "=== [3/5] Re-scoring all 8 Target-Language runs (fp32 log_softmax + fp64 reduce) ==="
run_if_missing() {
  local out_file="$1"; shift
  if [ ! -f "$out_file" ]; then "$@"; else echo "[SKIP] $out_file"; fi
}
run_if_missing "$RES/logprob_target_rs_base.json" "$PY" script/pilot/m2_target_lang_logprob.py --mode score --lang rust --tag target_rs_base --is_base_model --base_model Qwen/Qwen2.5-Coder-7B-Instruct --out "$RES/logprob_target_rs_base.json"
run_if_missing "$RES/logprob_target_rs_clean.json" "$PY" script/pilot/m2_target_lang_logprob.py --mode score --lang rust --tag target_rs_clean --base_model Qwen/Qwen2.5-Coder-7B-Instruct --lora_adapter "$RES/ckpt_ax1_clean/lora_adapter" --out "$RES/logprob_target_rs_clean.json"
run_if_missing "$RES/logprob_target_rs_mod_d4.json" "$PY" script/pilot/m2_target_lang_logprob.py --mode score --lang rust --tag target_rs_mod_d4 --base_model Qwen/Qwen2.5-Coder-7B-Instruct --lora_adapter "$RES/ckpt_ax1_rs_mod_d4/lora_adapter" --out "$RES/logprob_target_rs_mod_d4.json"
run_if_missing "$RES/logprob_target_rs_bare_d4.json" "$PY" script/pilot/m2_target_lang_logprob.py --mode score --lang rust --tag target_rs_bare_d4 --base_model Qwen/Qwen2.5-Coder-7B-Instruct --lora_adapter "$RES/ckpt_ax1_rs_bare_d4/lora_adapter" --out "$RES/logprob_target_rs_bare_d4.json"
run_if_missing "$RES/logprob_target_rs_cross_d4.json" "$PY" script/pilot/m2_target_lang_logprob.py --mode score --lang rust --tag target_rs_cross_d4 --base_model Qwen/Qwen2.5-Coder-7B-Instruct --lora_adapter "$RES/ckpt_ax1_rs_cross_d4/lora_adapter" --out "$RES/logprob_target_rs_cross_d4.json"
run_if_missing "$RES/logprob_target_js_base.json" "$PY" script/pilot/m2_target_lang_logprob.py --mode score --lang javascript --tag target_js_base --is_base_model --base_model Qwen/Qwen2.5-Coder-7B-Instruct --out "$RES/logprob_target_js_base.json"
run_if_missing "$RES/logprob_target_js_clean.json" "$PY" script/pilot/m2_target_lang_logprob.py --mode score --lang javascript --tag target_js_clean --base_model Qwen/Qwen2.5-Coder-7B-Instruct --lora_adapter "$RES/ckpt_ax1_clean/lora_adapter" --out "$RES/logprob_target_js_clean.json"
run_if_missing "$RES/logprob_target_js_ren_d4.json" "$PY" script/pilot/m2_target_lang_logprob.py --mode score --lang javascript --tag target_js_ren_d4 --base_model Qwen/Qwen2.5-Coder-7B-Instruct --lora_adapter "$RES/ckpt_ax1_js_ren_d4/lora_adapter" --out "$RES/logprob_target_js_ren_d4.json"
"$PY" script/pilot/m2_target_lang_logprob.py --mode analyze

echo "=== [4/5] Full fp32 forward-pass spot-check on Axis 4 ==="
M4="Qwen/Qwen2.5-Coder-1.5B-Instruct"
run_if_missing "$RES/fp32_spotcheck/ax4_base_fp32.json" "$PY" script/pilot/ease2027_full_logprob.py --mode score --tag axis4_base_fp32 --axis axis4_qwen15b_fullft --role base --base_model "$M4" --torch_dtype fp32 --out "$RES/fp32_spotcheck/ax4_base_fp32.json"
run_if_missing "$RES/fp32_spotcheck/ax4_clean_fp32.json" "$PY" script/pilot/ease2027_full_logprob.py --mode score --tag axis4_clean_fp32 --axis axis4_qwen15b_fullft --role clean --base_model "$M4" --full_model_dir "$RES/ckpt_ax4_clean/full_model" --torch_dtype fp32 --out "$RES/fp32_spotcheck/ax4_clean_fp32.json"
run_if_missing "$RES/fp32_spotcheck/ax4_js_ren_fp32.json" "$PY" script/pilot/ease2027_full_logprob.py --mode score --tag axis4_js_ren_fp32 --axis axis4_qwen15b_fullft --role js_ren_d4 --base_model "$M4" --full_model_dir "$RES/ckpt_ax4_js_ren_d4/full_model" --torch_dtype fp32 --out "$RES/fp32_spotcheck/ax4_js_ren_fp32.json"
run_if_missing "$RES/fp32_spotcheck/ax4_rust_mod_fp32.json" "$PY" script/pilot/ease2027_full_logprob.py --mode score --tag axis4_rust_mod_fp32 --axis axis4_qwen15b_fullft --role rust_mod_d4 --base_model "$M4" --full_model_dir "$RES/ckpt_ax4_rust_mod_d4/full_model" --torch_dtype fp32 --out "$RES/fp32_spotcheck/ax4_rust_mod_fp32.json"
run_if_missing "$RES/fp32_spotcheck/ax4_clean_bf16_verify.json" "$PY" script/pilot/ease2027_full_logprob.py --mode score --tag axis4_clean_bf16_verify --axis axis4_qwen15b_fullft --role clean --base_model "$M4" --full_model_dir "$RES/ckpt_ax4_clean/full_model" --torch_dtype bf16 --out "$RES/fp32_spotcheck/ax4_clean_bf16_verify.json"

echo "=== [5/5] Summary comparison ==="
"$PY" - <<'PY'
import json
pairs = [
    ("ax4_base", "results/ease2027/logprob_axis4_base.json", "results/ease2027/fp32_spotcheck/ax4_base_fp32.json"),
    ("ax4_clean", "results/ease2027/logprob_axis4_clean.json", "results/ease2027/fp32_spotcheck/ax4_clean_fp32.json"),
    ("ax4_js_ren", "results/ease2027/logprob_axis4_js_ren_d4.json", "results/ease2027/fp32_spotcheck/ax4_js_ren_fp32.json"),
    ("ax4_rust_mod", "results/ease2027/logprob_axis4_rust_mod_d4.json", "results/ease2027/fp32_spotcheck/ax4_rust_mod_fp32.json"),
]
max_du = 0.0
per_arm = {}
for tag, p_b, p_f in pairs:
    db = json.load(open(p_b))["raw_scores"]
    df = json.load(open(p_f))["raw_scores"]
    du = 0.0
    for c in db:
        for q in ("orig", "alias"):
            ub = db[c][f"{q}_lp_a"] - db[c][f"{q}_lp_b"]
            uf = df[c][f"{q}_lp_a"] - df[c][f"{q}_lp_b"]
            du = max(du, abs(ub - uf))
    per_arm[tag] = round(du, 6)
    max_du = max(max_du, du)
vc = json.load(open("results/ease2027/logprob_axis4_clean.json"))["raw_scores"]
vv = json.load(open("results/ease2027/fp32_spotcheck/ax4_clean_bf16_verify.json"))["raw_scores"]
sync_diff = max(abs(vc[c][f"{q}_lp_{b}"] - vv[c][f"{q}_lp_{b}"]) for c in vc for q in ("orig","alias") for b in ("a","b"))
out = {"max_abs_diff_vs_fp32_fwd_ax4": round(max_du, 6), "per_arm_max_du": per_arm, "sync_vs_full_logprob_max_diff": round(sync_diff, 6)}
with open("results/ease2027/fp32_spotcheck/spotcheck_summary.json", "w") as f:
    json.dump(out, f, indent=2)
print("SPOTCHECK:", out)
PY
touch "$RES/PHASE1_DONE"
echo "ALL_PHASE1_DONE"
