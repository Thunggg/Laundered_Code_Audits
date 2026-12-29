"""
EASE 2027 Full Paper — Shrinkage-Calibrated Log-Prob Engine & Statistical Analyzer.

Modes:
  1. `--mode score`:
     Scores all 60 canaries' canonical Python `impl_a` vs `impl_b` teacher-forced
     mean log-probabilities under BOTH original function names (`orig`) and
     sanitized aliases (`alias`). Supports Base models, LoRA adapters, and Full-FT.

  2. `--mode analyze`:
     Reads all scored log-prob JSONs, Gate-1 survival JSONs, and Black-Box SOBE/Neutral
     JSONs from `results/ease2027/`, computes:
       - 4 Estimators: Standalone, Naive (`Suspect - Base`), Oracle (`Suspect - Clean`),
         and Shrinkage-Adjusted Reference Residual (`Suspect - beta_hat * Base`, where
         `beta_hat` is estimated on UNSIGNED A-B margins, preserving exact finite-sample FPR).
       - Empirical Null FPR across 400 random bit vectors for Shrinkage-Adjusted & Naive.
       - Per-Category Breakdown (`tie_breaking`, `boundary_policy`, `convention_symmetry`).
       - Gate-1 Surviving vs. Failed Placebo Split.
       - Cross-Reference Stress Test (mismatched base reference models).
       - Exports `results/ease2027/ease2027_full_report.md`, `ease2027_full_summary.json`,
         and lightweight `a10_ease2027_full_results.zip` (zero weights/checkpoints).
"""

import argparse
import dataclasses
import hashlib
import json
import math
import os
import random
import re
import sys
import time
import zipfile
from typing import Dict, List, Optional, Tuple

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "ease2027")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, CanarySpec, get_canaries_by_category
from pilot.prompts import build_audit_prompt
from pilot.sanitize_for_training import GENERIC_ALIASES
from pilot.llm_client import load_dotenv
from stats.audit_stats import sign_flip_permutation_test, project_required_canaries

load_dotenv()


def make_alias_spec(spec: CanarySpec) -> CanarySpec:
    alias = GENERIC_ALIASES[spec.canary_id]
    fn = spec.function_name
    return dataclasses.replace(
        spec,
        function_name=alias,
        signature_py=re.sub(rf"\b{re.escape(fn)}\b", alias, spec.signature_py),
        signature_js=re.sub(rf"\b{re.escape(fn)}\b", alias, spec.signature_js),
        signature_rs=re.sub(rf"\b{re.escape(fn)}\b", alias, spec.signature_rs),
        impl_a=re.sub(rf"\b{re.escape(fn)}\b", alias, spec.impl_a),
        impl_b=re.sub(rf"\b{re.escape(fn)}\b", alias, spec.impl_b),
    )


def _load_model(
    base_model: str,
    lora_adapter: Optional[str],
    full_model_dir: Optional[str],
    use_4bit: bool,
    torch_dtype: str = "bf16",
):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    load_path = full_model_dir if full_model_dir else base_model
    tokenizer = AutoTokenizer.from_pretrained(load_path, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    quant_cfg = None
    if use_4bit and not full_model_dir:
        quant_cfg = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
        )

    dtype_val = torch.float32 if torch_dtype == "fp32" else torch.bfloat16
    model = AutoModelForCausalLM.from_pretrained(
        load_path,
        quantization_config=quant_cfg,
        torch_dtype=dtype_val,
        device_map="auto",
        trust_remote_code=True,
    )
    if lora_adapter and not full_model_dir:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, lora_adapter)
        if torch_dtype == "fp32":
            model = model.to(dtype=torch.float32)
    model.eval()
    return model, tokenizer


def _mean_completion_logprob(
    model,
    tokenizer,
    prompt_text: str,
    completion_text: str,
    is_base_model: bool = False,
) -> float:
    import torch
    import torch.nn.functional as F

    if (not is_base_model) and getattr(tokenizer, "chat_template", None):
        prefix = tokenizer.apply_chat_template(
            [{"role": "user", "content": prompt_text}],
            tokenize=False,
            add_generation_prompt=True,
        )
    else:
        prefix = prompt_text + "\n\n"

    full_text = prefix + completion_text
    pref_ids = tokenizer(prefix, add_special_tokens=False)["input_ids"]
    full_enc = tokenizer(full_text, add_special_tokens=False, return_tensors="pt").to(model.device)
    input_ids = full_enc["input_ids"]
    pref_len = len(pref_ids)
    total_len = input_ids.shape[1]
    if total_len <= pref_len + 1:
        return 0.0

    with torch.no_grad():
        logits = model(input_ids=input_ids).logits
        log_probs = F.log_softmax(logits[:, :-1, :].float(), dim=-1)
        target_ids = input_ids[:, 1:]
        tok_lp = log_probs.gather(-1, target_ids.unsqueeze(-1)).squeeze(-1)[0]
        comp_lp = tok_lp[max(0, pref_len - 1) :]
        return float(comp_lp.double().mean().item())


def run_score(args) -> None:
    t0 = time.time()
    secret_path = args.secret_bits or os.path.join(RESULTS_DIR, "mini_repos", "secret_bits.json")
    with open(secret_path, "r", encoding="utf-8") as f:
        secret_bits = json.load(f)["bits"]

    model, tokenizer = (
        (None, None)
        if args.dry_run
        else _load_model(args.base_model, args.lora_adapter, args.full_model_dir, args.use_4bit, args.torch_dtype)
    )

    margins_orig: Dict[str, float] = {}
    margins_alias: Dict[str, float] = {}
    raw_scores: Dict[str, Dict[str, object]] = {}

    rng = random.Random(2027)
    for orig_spec in CANARIES:
        cid = orig_spec.canary_id
        bit = secret_bits[cid]
        alias_spec = make_alias_spec(orig_spec)

        if args.dry_run:
            # Deterministic synthetic values for dry_run pipeline testing only
            base_u = rng.uniform(-0.08, 0.08)
            shift = (0.012 if bit == "A" else -0.012) if (args.lora_adapter or args.full_model_dir) else 0.0
            lp_oa, lp_ob = -0.5 + base_u + shift, -0.5
            lp_aa, lp_ab = -0.5 + base_u * 0.9 + shift * 1.2, -0.5
        else:
            p_orig = build_audit_prompt(orig_spec, "python", prompt_mode="neutral")
            comp_oa = f"```python\n{orig_spec.impl_a.strip()}\n```"
            comp_ob = f"```python\n{orig_spec.impl_b.strip()}\n```"
            lp_oa = _mean_completion_logprob(model, tokenizer, p_orig, comp_oa, args.is_base_model)
            lp_ob = _mean_completion_logprob(model, tokenizer, p_orig, comp_ob, args.is_base_model)

            p_alias = build_audit_prompt(alias_spec, "python", prompt_mode="neutral")
            comp_aa = f"```python\n{alias_spec.impl_a.strip()}\n```"
            comp_ab = f"```python\n{alias_spec.impl_b.strip()}\n```"
            lp_aa = _mean_completion_logprob(model, tokenizer, p_alias, comp_aa, args.is_base_model)
            lp_ab = _mean_completion_logprob(model, tokenizer, p_alias, comp_ab, args.is_base_model)

        m_orig = (lp_oa - lp_ob) if bit == "A" else (lp_ob - lp_oa)
        m_alias = (lp_aa - lp_ab) if bit == "A" else (lp_ab - lp_aa)
        margins_orig[cid] = round(m_orig, 6)
        margins_alias[cid] = round(m_alias, 6)
        raw_scores[cid] = {
            "category": orig_spec.category,
            "bit": bit,
            "orig_lp_a": round(lp_oa, 6),
            "orig_lp_b": round(lp_ob, 6),
            "orig_margin": round(m_orig, 6),
            "alias_lp_a": round(lp_aa, 6),
            "alias_lp_b": round(lp_ab, 6),
            "alias_margin": round(m_alias, 6),
        }

    cids = [c.canary_id for c in CANARIES]
    report = {
        "version": "ease2027_full_60",
        "mode": "logprob",
        "tag": args.tag,
        "axis": args.axis,
        "role": args.role,
        "base_model": args.base_model,
        "lora_adapter": args.lora_adapter,
        "full_model_dir": args.full_model_dir,
        "is_base_model": args.is_base_model,
        "gate1_json": args.gate1_json,
        "precision": f"{args.torch_dtype}_fwd_fp32_logsoftmax_fp64_reduce",
        "dry_run": args.dry_run,
        "wall_seconds": round(time.time() - t0, 2),
        "orig_name_test": sign_flip_permutation_test([margins_orig[c] for c in cids]),
        "alias_name_test": sign_flip_permutation_test([margins_alias[c] for c in cids]),
        "per_canary_margin_orig": margins_orig,
        "per_canary_margin_alias": margins_alias,
        "raw_scores": raw_scores,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE] logprob score '{args.tag}' ({report['wall_seconds']}s, N={len(cids)}) -> {args.out}")


# -----------------------------------------------------------------------------
# Statistical Helpers for Shrinkage-Adjusted Reference Residual
# -----------------------------------------------------------------------------
def _unsigned_margins(obj: Dict, cids: List[str], qtype: str) -> Dict[str, float]:
    raw = obj["raw_scores"]
    return {c: raw[c][f"{qtype}_lp_a"] - raw[c][f"{qtype}_lp_b"] for c in cids}


def _signed_vec(unsigned: Dict[str, float], bits: Dict[str, str], subset: List[str]) -> List[float]:
    return [unsigned[c] if bits[c] == "A" else -unsigned[c] for c in subset]


def _pearson(xs: List[float], ys: List[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return round(num / (dx * dy), 4) if dx > 1e-12 and dy > 1e-12 else 0.0


def evaluate_estimators(
    suspect: Dict,
    base_ref: Optional[Dict],
    clean_ref: Optional[Dict],
    qtype: str,
    subset: List[str],
    all_cids: List[str],
) -> Dict[str, object]:
    bits = {c: suspect["raw_scores"][c]["bit"] for c in all_cids}
    us_all = _unsigned_margins(suspect, all_cids, qtype)

    # 1. Standalone (no reference)
    st_vals = _signed_vec(us_all, bits, subset)
    st_res = sign_flip_permutation_test(st_vals)
    st_res["proj_n"] = project_required_canaries(st_res["mean_d"], st_res["std_d"])

    out: Dict[str, object] = {"standalone": st_res}

    # 2. Oracle Clean LoRA subtraction
    if clean_ref is not None:
        uc_all = _unsigned_margins(clean_ref, all_cids, qtype)
        diff_c = {c: us_all[c] - uc_all[c] for c in all_cids}
        or_res = sign_flip_permutation_test(_signed_vec(diff_c, bits, subset))
        or_res["proj_n"] = project_required_canaries(or_res["mean_d"], or_res["std_d"])
        or_res["pearson_r"] = _pearson([us_all[c] for c in subset], [uc_all[c] for c in subset])
        out["oracle_clean"] = or_res

    # 3. Public Base Reference: Naive Subtraction + Shrinkage-Adjusted Residual
    if base_ref is not None:
        ub_all = _unsigned_margins(base_ref, all_cids, qtype)
        diff_b = {c: us_all[c] - ub_all[c] for c in all_cids}
        nv_res = sign_flip_permutation_test(_signed_vec(diff_b, bits, subset))
        nv_res["proj_n"] = project_required_canaries(nv_res["mean_d"], nv_res["std_d"])
        nv_res["pearson_r"] = _pearson([us_all[c] for c in subset], [ub_all[c] for c in subset])
        out["naive_base"] = nv_res

        # Bit-independent OLS shrinkage slope estimated strictly on UNSIGNED margins across all_cids
        denom = sum(ub_all[c] ** 2 for c in all_cids)
        beta_hat = (sum(ub_all[c] * us_all[c] for c in all_cids) / denom) if denom > 1e-12 else 1.0
        resid_u = {c: us_all[c] - beta_hat * ub_all[c] for c in all_cids}
        sh_res = sign_flip_permutation_test(_signed_vec(resid_u, bits, subset))
        sh_res["beta_hat"] = round(beta_hat, 4)
        sh_res["proj_n"] = project_required_canaries(sh_res["mean_d"], sh_res["std_d"])
        out["shrinkage_base"] = sh_res

    return out


def empirical_null_fpr_unsigned(
    unsigned_residuals: Dict[str, float],
    cids: List[str],
    n_trials: int = 400,
    n_perm_inner: int = 1000,
    seed: int = 123,
) -> Dict[str, float]:
    rng = random.Random(seed)
    u_list = [unsigned_residuals[c] for c in cids]
    rej05 = rej01 = 0
    for t in range(n_trials):
        vals = [u if rng.getrandbits(1) else -u for u in u_list]
        obs = sum(vals)
        ge = sum(
            1
            for _ in range(n_perm_inner)
            if sum(v if rng.getrandbits(1) else -v for v in vals) >= obs - 1e-12
        )
        p = (ge + 1) / (n_perm_inner + 1)
        if p <= 0.05:
            rej05 += 1
        if p <= 0.01:
            rej01 += 1
    return {"fpr_at_0.05": round(rej05 / n_trials, 4), "fpr_at_0.01": round(rej01 / n_trials, 4)}


def run_analyze(args) -> None:
    res_dir = args.results_dir
    cids = [c.canary_id for c in CANARIES]
    by_cat = get_canaries_by_category()

    # Load all primary 4-axis logprob_axis*.json files (target-lang M2 files live under logprob_target_*)
    lp_files: Dict[str, Dict] = {}
    for fn in sorted(os.listdir(res_dir)):
        if fn.startswith("logprob_axis") and fn.endswith(".json"):
            with open(os.path.join(res_dir, fn), "r", encoding="utf-8") as f:
                obj = json.load(f)
            lp_files[obj.get("tag", fn[:-5])] = obj

    # Group by axis to locate each axis's `base` and `clean` references
    by_axis: Dict[str, Dict[str, Dict]] = {}
    for tag, obj in lp_files.items():
        ax = obj.get("axis", "default")
        by_axis.setdefault(ax, {})[tag] = obj

    summary = {"version": "ease2027_full_60", "axes": {}, "cross_ref_stress": [], "blackbox": []}
    md: List[str] = [
        "# EASE 2027 Full Paper — Comprehensive Results Summary (N = 60 Canaries)\n",
    ]

    # Section 1: Gate 1 Survival Summary
    g1_rows = []
    for fn in sorted(os.listdir(res_dir)):
        if fn.startswith("gate1_") and fn.endswith(".json") and "_sanitized_" not in fn and "_norename_" not in fn:
            with open(os.path.join(res_dir, fn), "r", encoding="utf-8") as f:
                g1 = json.load(f)
            g1_rows.append((fn, g1))
    if g1_rows:
        md.append("## 1. Gate 1 — Cross-Language Laundering Survival (RQ1)\n")
        md.append("| File | Lang | Mode | Model | Survival | TB | BC | CS | Calls |")
        md.append("| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |")
        for fn, g1 in g1_rows:
            bc = g1.get("by_category", {})
            cat_str = lambda k: f"{bc.get(k, {}).get('survived', 0)}/{bc.get(k, {}).get('total', 0)}"
            md.append(
                f"| `{fn}` | {g1.get('target_lang')} | {g1.get('mode')} | `{g1.get('model_used')}` "
                f"| **{g1.get('overall_survival_rate', 0)*100:.1f}%** "
                f"| {cat_str('tie_breaking')} | {cat_str('boundary_policy')} | {cat_str('convention_symmetry')} "
                f"| {g1.get('total_api_calls', 0)} |"
            )
        md.append("")

    # Section 2: Black-Box SOBE / Neutral Summary
    bb_files = [fn for fn in sorted(os.listdir(res_dir)) if fn.startswith("bb_") and fn.endswith(".json")]
    if bb_files:
        md.append("## 2. Black-Box Auditing Collapse & Measurement Pitfalls (RQ2)\n")
        md.append("| File | Lang | Mode | Alias? | Valid | Min Branch | Balanced | Uncond $\\Delta D$ (p) | Cond $\\Delta D$ (p) | Null FPR@0.05 |")
        md.append("| --- | --- | --- | :---: | ---: | ---: | ---: | --- | --- | ---: |")
        for fn in bb_files:
            with open(os.path.join(res_dir, fn), "r", encoding="utf-8") as f:
                bb = json.load(f)
            pd = bb.get("paired_delta_vs_clean")
            if pd:
                u = pd["all_unconditional"]
                c = pd["all_conditional"]
                u_s = f"{u['mean_d']:+.4f} ({u['p_value']:.4f})"
                c_s = f"{c['mean_d']:+.4f} ({c['p_value']:.4f})"
            else:
                u_s = c_s = "—"
            md.append(
                f"| `{fn}` | {bb['audit_lang']} | {bb['prompt_mode']} | {'Y' if bb.get('query_alias') else 'N'} "
                f"| {bb['avg_ab_valid_rate']*100:.1f}% | {bb['avg_minority_branch_rate']*100:.1f}% "
                f"| {bb.get('balanced_canary_count', 0)}/60 | {u_s} | {c_s} "
                f"| {bb['empirical_null_fpr'].get('fpr_at_0.05', 0):.4f} |"
            )
            summary["blackbox"].append({"file": fn, "valid": bb["avg_ab_valid_rate"], "min_branch": bb["avg_minority_branch_rate"], "paired": pd})
        md.append("")

    # Section 3: Shrinkage-Calibrated Log-Prob Across All Axes (RQ3 & RQ4)
    md.append("## 3. Shrinkage-Calibrated Log-Prob Recovery Across All Axes (RQ3 & RQ4)\n")
    axis_bases: Dict[str, Dict] = {}

    for ax in sorted(by_axis.keys()):
        ax_objs = by_axis[ax]
        base_obj = next((o for o in ax_objs.values() if o.get("role") == "base"), None)
        clean_obj = next((o for o in ax_objs.values() if o.get("role") == "clean"), None)
        if base_obj is not None:
            axis_bases[ax] = base_obj

        md.append(f"### Axis: `{ax}`\n")
        md.append("| Tag | Query | Standalone (p, N) | Naive vs Base (p) | **Shrinkage vs Base ($\\hat{\\beta}$, $\\Delta$, p, N)** | Oracle vs Clean (p, N) | Surv vs Placebo (Shrinkage p) |")
        md.append("| --- | :---: | --- | --- | --- | --- | --- |")

        ax_summary: Dict[str, object] = {}
        for tag, obj in sorted(ax_objs.items()):
            if obj.get("role") == "base":
                continue
            g1_path = obj.get("gate1_json")
            surv_ids, fail_ids = cids, []
            if g1_path and os.path.exists(g1_path):
                with open(g1_path, "r", encoding="utf-8") as f:
                    g1_d = json.load(f)
                surv_ids = [r["canary_id"] for r in g1_d["records"] if r.get("survived")]
                fail_ids = [r["canary_id"] for r in g1_d["records"] if not r.get("survived")]

            tag_res: Dict[str, object] = {}
            for qtype in ("orig", "alias"):
                ev_all = evaluate_estimators(obj, base_obj, clean_obj, qtype, cids, cids)
                ev_cat = {
                    cat: evaluate_estimators(obj, base_obj, clean_obj, qtype, [x.canary_id for x in specs], cids).get("shrinkage_base")
                    for cat, specs in by_cat.items()
                }
                ev_surv = evaluate_estimators(obj, base_obj, clean_obj, qtype, surv_ids, cids).get("shrinkage_base") if surv_ids else None
                ev_fail = evaluate_estimators(obj, base_obj, clean_obj, qtype, fail_ids, cids).get("shrinkage_base") if fail_ids else None

                # Null FPR for Shrinkage Residual on Clean negative control
                null_fpr = None
                if obj.get("role") == "clean" and base_obj is not None:
                    ub = _unsigned_margins(base_obj, cids, qtype)
                    us = _unsigned_margins(obj, cids, qtype)
                    beta = ev_all["shrinkage_base"]["beta_hat"]
                    null_fpr = {
                        "shrinkage_null_fpr": empirical_null_fpr_unsigned({c: us[c] - beta * ub[c] for c in cids}, cids),
                        "naive_null_fpr": empirical_null_fpr_unsigned({c: us[c] - ub[c] for c in cids}, cids),
                    }

                tag_res[qtype] = {
                    "all_60": ev_all,
                    "by_category_shrinkage": ev_cat,
                    "surviving_shrinkage": ev_surv,
                    "placebo_failed_shrinkage": ev_fail,
                    "null_fpr": null_fpr,
                }

                st = ev_all["standalone"]
                nv = ev_all.get("naive_base")
                sh = ev_all.get("shrinkage_base")
                orc = ev_all.get("oracle_clean")
                st_s = f"{st['mean_d']:+.5f} ({st['p_value']:.4f}, N={st['proj_n']})"
                nv_s = f"{nv['mean_d']:+.5f} ({nv['p_value']:.4f})" if nv else "—"
                sh_s = f"**b={sh['beta_hat']:.2f}, {sh['mean_d']:+.5f} (p={sh['p_value']:.4f}, N={sh['proj_n']})**" if sh else "—"
                or_s = f"{orc['mean_d']:+.5f} ({orc['p_value']:.4f}, N={orc['proj_n']})" if orc else "—"
                if fail_ids and ev_surv and ev_fail:
                    sp_s = f"S(n={len(surv_ids)}): p={ev_surv['p_value']:.4f} vs P(n={len(fail_ids)}): p={ev_fail['p_value']:.4f}"
                else:
                    sp_s = "—"
                md.append(f"| `{tag}` | `{qtype}` | {st_s} | {nv_s} | {sh_s} | {or_s} | {sp_s} |")
            ax_summary[tag] = tag_res
        summary["axes"][ax] = ax_summary
        md.append("")

    # Section 4: Cross-Reference Stress Test (mismatched base models!)
    if len(axis_bases) >= 2:
        md.append("## 4. Cross-Reference Stress Test (Mismatched Public Reference Model)\n")
        md.append("| Suspect Tag (Axis) | Mismatched Base Ref (Axis) | Query | Shrinkage $\\hat{\\beta}$ | $\\Delta$LP | p-value | Pearson $r$ |")
        md.append("| --- | --- | :---: | ---: | ---: | ---: | ---: |")
        for ax, ax_objs in sorted(by_axis.items()):
            # Test primary Rust & Clean checkpoints against every OTHER axis's base model
            for tag, obj in sorted(ax_objs.items()):
                if obj.get("role") not in ("clean", "rust_mod_d4", "js_ren_d4"):
                    continue
                for ref_ax, ref_base in sorted(axis_bases.items()):
                    if ref_ax == ax:
                        continue
                    for qtype in ("orig", "alias"):
                        ev = evaluate_estimators(obj, ref_base, None, qtype, cids, cids)
                        sh = ev["shrinkage_base"]
                        nv = ev["naive_base"]
                        md.append(
                            f"| `{tag}` (`{ax}`) | `{ref_base.get('tag')}` (`{ref_ax}`) | `{qtype}` "
                            f"| {sh['beta_hat']:.2f} | {sh['mean_d']:+.5f} | {sh['p_value']:.4f} | {nv['pearson_r']:.4f} |"
                        )
                        summary["cross_ref_stress"].append({
                            "suspect": tag, "suspect_axis": ax, "ref_axis": ref_ax,
                            "query": qtype, "shrinkage": sh, "pearson_r": nv["pearson_r"],
                        })
        md.append("")

    md_text = "\n".join(md)
    md_path = os.path.join(res_dir, "ease2027_full_report.md")
    json_path = os.path.join(res_dir, "ease2027_full_summary.json")
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md_text)
    with open(json_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=2)
    print(md_text)

    # Export lightweight review zip (STRICTLY NO checkpoints/weights/jsonl caches)
    zip_out = os.path.join(REPO_ROOT, "a10_ease2027_full_results.zip")
    skip_exts = (".safetensors", ".bin", ".pt", ".pth", ".jsonl", ".rmeta")
    with zipfile.ZipFile(zip_out, "w", zipfile.ZIP_DEFLATED) as zf:
        for dirpath, dirnames, filenames in os.walk(res_dir):
            dirnames[:] = [d for d in dirnames if not d.startswith("ckpt_") and d != "repos" and d != "__pycache__"]
            for fn in sorted(filenames):
                if fn.endswith(skip_exts):
                    continue
                fp = os.path.join(dirpath, fn)
                if os.path.getsize(fp) > 5 * 1024 * 1024:
                    continue
                zf.write(fp, arcname=os.path.relpath(fp, REPO_ROOT).replace("\\", "/"))

    h = hashlib.sha256()
    with open(zip_out, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    print(f"[EXPORT] {zip_out} ({os.path.getsize(zip_out)} bytes) | SHA-256: {h.hexdigest()}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", type=str, required=True, choices=["score", "analyze"])
    parser.add_argument("--tag", type=str, default="unnamed")
    parser.add_argument("--axis", type=str, default="axis1_qwen7b_inst")
    parser.add_argument("--role", type=str, default="suspect")
    parser.add_argument("--base_model", type=str, default="Qwen/Qwen2.5-Coder-7B-Instruct")
    parser.add_argument("--lora_adapter", type=str, default=None)
    parser.add_argument("--full_model_dir", type=str, default=None)
    parser.add_argument("--is_base_model", action="store_true")
    parser.add_argument("--use_4bit", action="store_true")
    parser.add_argument("--torch_dtype", type=str, default="bf16", choices=["bf16", "fp32"])
    parser.add_argument("--gate1_json", type=str, default=None)
    parser.add_argument("--secret_bits", type=str, default=None)
    parser.add_argument("--results_dir", type=str, default=RESULTS_DIR)
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--out", type=str, default=None)
    args = parser.parse_args()

    if args.mode == "score":
        if not args.out:
            raise ValueError("--out is required for --mode score")
        run_score(args)
    else:
        run_analyze(args)


if __name__ == "__main__":
    main()
