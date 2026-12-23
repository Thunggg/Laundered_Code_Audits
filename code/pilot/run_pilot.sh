#!/usr/bin/env bash
set -euo pipefail

echo "=== [Step 0] Local Zero-Cost Verification ==="
python3 code/pilot/step0_verify_pilot.py

echo "=== [Dry-Run Check] Gate 1 & Gate 2 & Gate 3 Data Mix ==="
python3 code/pilot/gate1_launder_survival.py --dry_run
python3 code/pilot/gate2_base_prior_fpr.py --dry_run
python3 code/pilot/gate3_micro_finetune.py --dry_run --dose 4 --bg_samples 100

echo "=== [Dashboard] Current Status ==="
python3 code/pilot/evaluate_go_nogo.py
