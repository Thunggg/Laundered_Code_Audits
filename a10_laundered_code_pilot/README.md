# Topic A10 Pilot: Refactored, Not Removed (Functional Audits for Laundered Training Code)

This self-contained 48-hour pilot implements all four methodological fixes to validate the core feasibility of **Topic A10 (ACL 2027)** before investing 9 weeks into the full 200-canary benchmark:

1. **Underspecified Contracts + Randomized-Bit Paired Sign-Flip Test** (`canaries/registry.py`, `stats/audit_stats.py`) — fixes the Docstring Paradox and guarantees exact finite-sample FPR control regardless of base-model priors.
2. **Test-Anchored Mini-Repositories** (`canaries/build_mini_repos.py`) — packages the 20 canaries into 4 realistic domain packages (`fin_alloc`, `time_ops`, `text_sched`, `core_compat`) with unit tests and call sites so LLM translation preserves the owner's secret bit without artificial duplication.
3. **4-Category Quirk Taxonomy** (`tie_breaking`, `boundary_clamping`, `heuristic_constants`, and `language_idiom` control group) — 5 functions per category = 20 JSON-pure, dual-valid (A, B) pairs.
4. **Multi-Sample Black-Box Elicitation & Scaling Ladder** (`harness/runner.py`, `scripts/gate1–3`) — measures probability shifts (M=16, T=0.7) across 0-hop, 1-hop, and 2-hop transfer on 1.5B and 7B code models.

---

## Directory Structure

```text
a10_laundered_code_pilot/
├── canaries/
│   ├── registry.py               # 20 dual-valid (A, B) pilot canaries + JSON-pure tests
│   └── build_mini_repos.py       # Generates 4 Test-Anchored Mini-Libraries + secret_bits.json
├── harness/
│   └── runner.py                 # Sandboxed Python & Node.js (JS) test execution harness
├── stats/
│   └── audit_stats.py            # Paired Sign-Flip Permutation Test, Null FPR, Power Projection
├── scripts/
│   ├── llm_client.py             # Stdlib OpenAI/OpenRouter/Ollama/vLLM client
│   ├── step0_verify_pilot.py     # Offline sanity check (0 cost, <5s)
│   ├── gate1_launder_survival.py # Gate 1: Translation & Laundering survival (+ adaptive normalizer)
│   ├── gate2_base_prior_fpr.py   # Gate 2: Base-model prior balance & empirical FPR
│   ├── gate3_micro_finetune.py   # Gate 3A: LoRA/QLoRA fine-tuning (1.5B & 7B on 24-32GB GPU)
│   ├── gate3_eval_local_hf.py    # Gate 3B: Local HF multi-sample evaluation (Base vs LoRA)
│   └── evaluate_go_nogo.py       # Aggregated Go / No-Go Decision Dashboard
├── requirements.txt
└── run_pilot.sh
```

---

## Quick Start

### Step 0: Offline Verification (Windows / Linux CPU — Zero Cost)
```bash
python scripts/step0_verify_pilot.py
```
Verifies all 20 canaries (both A and B), generates the 4 mini-repos, runs all unit tests, and runs a Monte Carlo FPR calibration check under an 85%/15% biased prior.

### Gate 1: Translation & Laundering Survival (Requires LLM API + Node.js for JS exec)
Works with OpenAI, OpenRouter, vLLM, or local Ollama via standard env vars:
```bash
export OPENAI_BASE_URL="https://openrouter.ai/api/v1"
export OPENAI_API_KEY="your-key"

# 1a. Test-Anchored Laundering (Python -> JavaScript)
python scripts/gate1_launder_survival.py     --model qwen/qwen-2.5-coder-32b-instruct     --target_lang javascript     --mode test_anchored

# 1b. Adaptive Normalizer ablation
python scripts/gate1_launder_survival.py     --model qwen/qwen-2.5-coder-32b-instruct     --target_lang javascript     --mode adaptive_normalizer     --out results/gate1_adaptive.json
```
Go criterion: Core 3 categories survival >= 80% (while `language_idiom` control drops noticeably).

### Gate 2: Base-Model Prior Balance & Empirical FPR (API or Local vLLM)
```bash
python scripts/gate2_base_prior_fpr.py     --model qwen/qwen-2.5-coder-7b-instruct     --audit_lang javascript     --samples 16     --temperature 0.7
```
Go criterion: Avg minority branch rate >= 15% and Empirical Null FPR@0.05 <= 0.08.

### Gate 3: Micro Fine-Tuning & Transfer Audit (Single 24-32GB GPU, e.g., EC2 A10G)
```bash
pip install -r requirements.txt

# 3a. Train LoRA on laundered code (dose=4) mixed with background code
python scripts/gate3_micro_finetune.py     --base_model Qwen/Qwen2.5-Coder-7B-Instruct     --launder_json results/gate1_survival.json     --dose 4     --bg_samples 300     --use_4bit     --output_dir results/ckpt_qwen7b_dose4

# 3b. Evaluate 1-hop / 2-hop transfer (audit in Python or JavaScript)
python scripts/gate3_eval_local_hf.py     --base_model Qwen/Qwen2.5-Coder-7B-Instruct     --lora_adapter results/ckpt_qwen7b_dose4/lora_adapter     --audit_lang python     --samples 16     --use_4bit     --out results/gate3_transfer.json
```

### Final Decision Dashboard
```bash
python scripts/evaluate_go_nogo.py
```
