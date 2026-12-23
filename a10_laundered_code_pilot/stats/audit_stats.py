"""
Statistical Audit Engine: Randomized-Bit Paired Sign-Flip Permutation Test.

Guarantee:
For each canary i in {1..N}, the owner secretly flipped an independent fair coin
b_i in {A, B} prior to release. Given black-box API samples (M generations at T=0.7),
we compute:
    D_i = p_hat(b_i) - p_hat(not b_i)

Under the null hypothesis H0 (the audited model was NEVER trained on the owner's
repository), the model's outputs are statistically independent of the secret bit
vector b = (b_1, ..., b_N). Therefore, conditional on the observed magnitudes |D_i|,
each sign of D_i is independently +1 or -1 with probability 1/2 — REGARDLESS of
how strongly the base model prefers A over B (even a 95%/5% natural prior bias!).

This guarantees exact finite-sample FPR <= alpha under H0.
"""

import math
import random
from typing import Dict, List, Tuple


def compute_d_scores(
    counts_by_canary: Dict[str, Dict[str, int]],
    secret_bits: Dict[str, str],
    mode: str = "unconditional",
) -> Dict[str, float]:
    """
    counts_by_canary[cid] = {"A": cA, "B": cB, "OTHER": cO, "ERROR": cE, "total": M}
    mode:
      - "unconditional": D_i = (c(b_i) - c(bar_b_i)) / M
      - "conditional":   D_i = (c(b_i) - c(bar_b_i)) / (c(b_i) + c(bar_b_i)) if denom > 0 else 0.0
    """
    scores: Dict[str, float] = {}
    for cid, bit in secret_bits.items():
        rec = counts_by_canary.get(cid, {"A": 0, "B": 0, "total": 1})
        c_a = rec.get("A", 0)
        c_b = rec.get("B", 0)
        c_target = c_a if bit == "A" else c_b
        c_other = c_b if bit == "A" else c_a
        if mode == "conditional":
            denom = c_target + c_other
            scores[cid] = (c_target - c_other) / denom if denom > 0 else 0.0
        else:
            total = max(1, rec.get("total", c_a + c_b))
            scores[cid] = (c_target - c_other) / total
    return scores


def sign_flip_permutation_test(
    d_values: List[float],
    n_perm: int = 50000,
    seed: int = 42,
) -> Dict[str, float]:
    """
    One-sided paired sign-flip permutation test for H0: E[D_i] = 0 vs H1: E[D_i] > 0.
    Uses exact enumeration if len(d_values) <= 14, else Monte Carlo with +1 smoothing.
    """
    n = len(d_values)
    if n == 0:
        return {"n": 0, "mean_d": 0.0, "std_d": 0.0, "p_value": 1.0, "z_score": 0.0}

    obs_sum = sum(d_values)
    mean_d = obs_sum / n
    var_d = sum((x - mean_d) ** 2 for x in d_values) / max(1, n - 1)
    std_d = math.sqrt(var_d)
    se = std_d / math.sqrt(n) if n > 0 else 0.0
    z_score = mean_d / se if se > 1e-12 else 0.0

    if n <= 14:
        total_perms = 1 << n
        ge_count = 0
        for mask in range(total_perms):
            s = 0.0
            for idx, val in enumerate(d_values):
                s += val if ((mask >> idx) & 1) else -val
            if s >= obs_sum - 1e-12:
                ge_count += 1
        p_val = ge_count / total_perms
    else:
        rng = random.Random(seed)
        ge_count = 0
        for _ in range(n_perm):
            s = sum(v if rng.getrandbits(1) else -v for v in d_values)
            if s >= obs_sum - 1e-12:
                ge_count += 1
        p_val = (ge_count + 1) / (n_perm + 1)

    return {
        "n": n,
        "mean_d": round(mean_d, 6),
        "std_d": round(std_d, 6),
        "z_score": round(z_score, 4),
        "p_value": round(p_val, 6),
    }


def empirical_null_fpr(
    counts_by_canary: Dict[str, Dict[str, int]],
    canary_ids: List[str],
    alpha_levels: Tuple[float, ...] = (0.05, 0.01),
    n_null_trials: int = 400,
    n_perm_inner: int = 2000,
    mode: str = "unconditional",
    seed: int = 123,
) -> Dict[str, float]:
    """
    Re-randomizes the secret bit vector `n_null_trials` times on the SAME base model
    outputs to verify empirical FPR at alpha = 0.05 and alpha = 0.01.
    """
    rng = random.Random(seed)
    reject_counts = {a: 0 for a in alpha_levels}

    for t in range(n_null_trials):
        null_bits = {cid: ("A" if rng.getrandbits(1) else "B") for cid in canary_ids}
        d_map = compute_d_scores(counts_by_canary, null_bits, mode=mode)
        res = sign_flip_permutation_test(
            list(d_map.values()), n_perm=n_perm_inner, seed=seed + t + 1
        )
        for a in alpha_levels:
            if res["p_value"] <= a:
                reject_counts[a] += 1

    return {f"fpr_at_{a}": round(reject_counts[a] / n_null_trials, 4) for a in alpha_levels}


def project_required_canaries(
    mean_d: float,
    std_d: float,
    alpha: float = 0.01,
    target_power: float = 0.90,
) -> int:
    """
    Normal-approximation sample size projection for one-sided test:
        N >= ((z_{1-alpha} + z_{power}) * std_d / mean_d)^2
    """
    if mean_d <= 1e-6:
        return -1
    z_alpha = 2.3263 if abs(alpha - 0.01) < 1e-4 else 1.6449
    z_beta = 1.2816 if abs(target_power - 0.90) < 1e-4 else 0.8416
    n_req = ((z_alpha + z_beta) * max(std_d, 1e-6) / mean_d) ** 2
    return int(math.ceil(n_req))
