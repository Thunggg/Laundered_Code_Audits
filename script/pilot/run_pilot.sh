#!/usr/bin/env bash
set -euo pipefail

echo "=== [Step 0] Local Zero-Cost Verification (Pilot V2) ==="
python3 script/pilot/step0_verify_pilot.py

echo "=== [Dry-Run Check] Gate 1 & Gate 2/3 Eval & Gate 3 Data Mix ==="
python3 script/pilot/gate1_launder_survival.py --dry_run --target_lang rust --out results/pilot/gate1_rust_anchored.json
python3 script/pilot/sanitize_for_training.py --inputs results/pilot/gate1_rust_anchored.json --audit_out results/pilot/leakage_audit.json
python3 script/pilot/gate3_eval_local_hf.py --dry_run --prompt_mode sobe --out results/pilot/gate2_base_7b_js_sobe.json
python3 script/pilot/gate3_micro_finetune.py --dry_run --run_name dry_v2 --output_dir results/pilot/ckpt_dry_v2

echo "=== [Dashboard] Current Status ==="
python3 script/pilot/evaluate_go_nogo.py
