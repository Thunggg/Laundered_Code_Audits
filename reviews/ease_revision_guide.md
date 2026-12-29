# EASE Revision & Patch Guide: Memorized, Not Auditable

*Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code*

**Current EASE Readiness · [2.5/5] · [Needs P0 Reconciliation].** (The score is a reviewer judgement, not a calibrated acceptance probability.)
The strongest defensible contribution is a controlled 60-canary benchmark showing that functional conventions survive laundering (Table 1), while public-base auditing at this canary budget is weak and confounded by background drift (Tables 2–4). The main decision blocker is that the RENE call excludes nulls that mainly reflect low power, and the causal headline ("cross-language attenuation") is not isolated by a matched control. Most defects can be fixed from existing logs and by narrowing claims, but a credible "cross-language" or "sample budget" claim needs new keys or seeds, which looks affordable given the reported 17.47 GPU-hours (p. 4, §3).

[1. Triage Scorecard](#1-triage-scorecard) · [2. Priority-0 Fatal Fixes](#2-priority-0-fatal-fixes) · [3. Section-by-Section Rewrite Plan](#3-section-by-section-rewrite-plan) · [4. Tables, Figures & Statistical Patches](#4-tables-figures--statistical-patches) · [5. Mandatory EASE / Empirical Policy Drafts](#5-mandatory-ease--empirical-policy-drafts) · [6. Scope Trade-Off Matrix](#6-scope-trade-off-matrix) · [7. Execution Checklist](#7-execution-checklist)

**Audit Scope.**
- **File:** `main.pdf`, 12 pages (US Letter): main body pp. 1–10, references pp. 11–12. No replication scripts or logs were attached. The linked anonymous repository was **not** opened or audited.
- **Study type:** controlled computational experiment with a new benchmark.
- **Target:** EASE 2027 Reproducibility and Negative Results (RENE), inferred from p. 2. The [track call](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results) allows 10 pages of main text plus 2 reference-only pages, double-anonymous. Abstract due 22 Feb 2027, paper due 1 Mar 2027 (AoE).
- **Glossary:** RQ1 = convention survival; RQ2 = black-box SOBE detection; RQ3 = gray-box transfer vs. noise floor; RQ4 = mechanisms and pitfalls. *Oracle* = suspect minus clean control. *Shrinkage* = suspect minus β̂ × public base. *ΔLP* = signed mean log-probability margin. *d_z* = paired standardized effect.

---

## 1. Triage Scorecard

| ID | EASE / Empirical SE Dimension | Status | Exact Location | Fix Type | Est. Effort |
|---|---|---|---|---|---|
| D1 | Mathematical & cross-table consistency | FAIL | Abstract; §4.2; §6.1; Table 6; §7.1; §8 | Log audit / Rewrite | Med |
| D2 | RQ-to-metric & construct validity | FAIL | RQ2–RQ4; pp. 5–10 | Rewrite / Re-scope | High |
| D3 | Dataset provenance, dedup & leakage control | WARN | §2.2; §3.1; §3.2 | Audit / Spec | Med |
| D4 | Empirical protocol rigor | WARN | §2.4; §3; §6.1 | Protocol spec | Med |
| D5 | Statistical tests, effect sizes & clustering | FAIL | §2.3; Table 3; §5.2; Fig. 5(b) | Recompute / Table | High |
| D6 | Baseline parity & claim calibration | FAIL | §6.1(2); Table 8; §8 | Narrow / New Exp | Med–High |
| D7 | Threats to Validity | WARN | §7.2, p. 10 | Drop-in Rewrite | Low |
| D8 | Page limit, ACM `sigconf` & anonymity | WARN | Zero page headroom; running head; Figs. 3–6 | Trim / Re-plot | Med |
| D9 | Data Availability & Ethics | WARN | p. 10 | Drop-in Draft | Low |

**What already works (keep it):** randomized secret bits with a sign-flip test, a clean-control design, FPR checks, Holm/BH reporting, a matched Claude Python control, and an AI-use disclosure. Table 3's four-axis descriptive means, the BH threshold (q ≥ 0.2810), the Holm bound (0.9016), Table 1 counts and the SOBE order split all re-add correctly.

---

## 2. Priority-0 Fatal Fixes

### P0-1: The headline null reads as an underpowered study
- **Where:** `pp. 1, 5–8, 10; Abstract, RQ2, RQ3, Table 8, §8`
- **What Is Broken (Proof):** The RENE call says a negative result should not mainly reflect a sample too small for meaningful power. The paper itself says N = 60 lacks power (p. 5) and needs 336–5,901 canaries (p. 8).
  - Reviewer-derived, normal approximation, one-sided: at N = 60 and α = 0.05, the d_z detectable with 80% power is (1.645 + 0.842)/√60 = **0.32**. At α = 0.01 and 90% power it is 3.608/√60 = **0.47**.
  - At d_z = 0.15 (typical of several Table 3 cells), power is about **0.31**.
  - So "p > 0.05" cannot show that there is no transfer.
- **How to Fix (Exact Procedure):**
  1. State the minimum detectable effect (MDE) in §2.3, before any result.
  2. For every null arm, report d_z with a 95% CI from per-canary logs.
  3. Pick a smallest effect of interest **with a stated justification**, then run an equivalence or non-superiority test. Where the CI includes it, write "inconclusive".
  4. Preferred: add canaries, or add independent keys with retraining, for the Axis 1 arms. Pool keys with a test that respects training run as the unit.
  5. Recast the contribution as "what a 60-canary audit can and cannot resolve".
- **Drop-In Patch:**
  - **Current (Problematic):** `"small-N post-hoc audits cannot reliably detect cross-language laundered modules"`
  - **Replace With:**
    > With N = 60 canaries, a one-sided test at α = 0.05 has 80% power only for d_z ≳ 0.32. Public-base estimates for laundered arms were mostly below this level, so our non-significant results are inconclusive about smaller effects rather than evidence of absent transfer. `[VERIFY_FROM_LOG: d_z and 95% CI per arm and query mode]`

### P0-2: "Cross-language attenuation" is confounded with the launderer and dose
- **Where:** `p. 8, §6.1(2); Abstract; §8; Tables 3 and 5`
- **What Is Broken (Proof):** The 5.2×–23.9× headline compares **DeepSeek**-laundered Python with **Claude**-laundered JS/Rust. These arms also differ in scaffold share (64.7% vs. about 75%), canary-token share (9.23% vs. 14.26% for Rust Module) and survival (93.3% vs. 100%).
  - The matched **Claude** Python Renamed control gives Oracle p = 0.0519 (orig) and 0.0644 (alias), and Shrinkage p = 0.112 and 0.170. **None clears 0.05.**
  - So with the launderer held closer to constant, the same-language arm is also not detected. "Python is recovered, cross-language is not" does not hold.
  - The paper's own matched ratios are 1.8×–8.5×, much smaller than the headline.
  - Ratios over near-zero or negative denominators (Rust Mod orig = −0.00007) are unstable.
- **How to Fix (Exact Procedure):**
  1. Make Claude Py Renamed the primary comparator and move DeepSeek Py Renamed to a secondary row.
  2. Add both controls to Table 3.
  3. Replace ratios with paired per-canary differences (Python minus target language) and 95% CIs.
  4. Option: match canary-token share and test-block share across arms, with at least 3 seeds.
- **Drop-In Patch:**
  - **Current (Problematic):** `"driven by composite cross-language attenuation (5.2×–23.9× below DeepSeek Axis 1 renamed Python)"`
  - **Replace With:**
    > Against a same-launderer (Claude) renamed-Python control, cross-language Oracle margins were numerically smaller, but the control itself did not reach α = 0.05 (p = 0.052 orig, 0.064 alias). We therefore cannot separate the effect of language porting from that of the launderer's refactoring. `[VERIFY_FROM_LOG: paired Claude-Py minus JS/Rust margin, 95% CI]`

### P0-3: The target-language "null" is contradicted and poorly calibrated
- **Where:** `Abstract; p. 2 contribution (2); pp. 8–10, §6.1(3), Table 6, §7.1(2), §8`
- **What Is Broken (Proof):**
  - The Abstract, §7.1 and §8 report p ≥ 0.401 (Oracle). Table 6 shows Rust Bare **p = 0.0455** (orig; all-60: 0.008 / 0.044) and Rust Cross p = 0.1637. §6.1(3) itself says Rust Bare passes. The 0.401 bound silently keeps only some arms.
  - The verified Rust **Clean** control has Shrinkage ΔLP = −0.0192 / −0.0176 with one-sided p = 0.986 / 0.984. Reviewer-derived two-sided p is about **0.028 / 0.033**. A clean model that shifts significantly away from the key means p ≥ 0.879 cannot be read as "no signal".
  - The target-language pairs were synthesized mainly by Qwen2.5-Coder-7B-Instruct (p. 4, §3.1), the Axis 1 model being audited. This may bias likelihoods.
- **How to Fix (Exact Procedure):**
  1. Quote every range with its arm set.
  2. Report two-sided p or signed CIs for all Clean rows.
  3. Label the Shrinkage target-language audit as miscalibrated on this key.
  4. Option: regenerate pairs with a model unrelated to any audited base, or have humans write them, then rerun on 2 or more keys.
- **Drop-In Patch:**
  - **Current (Problematic):** `"target-language Axis 1 forward passes confirm null module detection (… p ≥ 0.401 Oracle, p ≥ 0.879 Shrinkage)"`
  - **Replace With:**
    > In target-language scoring, Oracle tests were non-significant for the Rust Module, Rust Cross and JS Renamed arms (p ≥ 0.163, verified pairs), while Rust Bare reached p = 0.046 on original names. The public-base variant shifted negatively even on clean controls, so we treat it as uninformative on this key.

### P0-4: Headline p-values and budgets use the better query mode after the fact
- **Where:** `Abstract; §5.1; Fig. 4 caption; Table 3; Table 8`
- **What Is Broken (Proof):**
  - "p ≤ 0.0127 on 1.5B FT, DeepSeek-6.7B, and bare Rust" holds only for the smaller of orig/alias. Ax4 Rust orig is 0.0568; Ax3 JS alias is 0.0950; Ax3 Rust alias is 0.0341.
  - Under one fixed mode, reviewer counts from Table 3 give Oracle p < 0.05 on **4/14** cross-language arms (orig) or **5/14** (alias), not 6.
  - §5.1 and Table 8 tell auditors to pre-register one mode. Fig. 4 calls alias "pre-registered", but no registration is cited, and d_max is labelled "not pre-registered".
- **How to Fix (Exact Procedure):** Choose one primary mode by a rule independent of the results, and report the other as sensitivity. Alternatively, average the two margins per canary, run one sign-flip test per arm, and label it exploratory. Delete "pre-registered" unless a timestamped record exists `[AUTHOR_TO_CONFIRM]`.
- **Drop-In Patch:**
  - **Current (Problematic):** `"detect cross-language Oracle transfer (p ≤ 0.0127 on 1.5B FT, DeepSeek-6.7B, and bare Rust)"`
  - **Replace With:**
    > With Oracle controls, 5 of 14 cross-language arms reached unadjusted p < 0.05 under sanitized-alias queries (4 of 14 under original names); results depended on query mode.

### P0-5: Sample-size budgets are conditional on having detected an effect
- **Where:** `Abstract; p. 8, §5.2; Table 8 (P2); §7.1(2)`
- **What Is Broken (Proof):**
  - 336–5,901 covers only the 6 Oracle-detected arms. Selecting on significance inflates d and lowers N. Other arms in Table 3 are listed as > 10⁴ or undefined.
  - "Budget N ≥ 340" is essentially the most favourable case (minimum 336).
  - The formula mixes Shrinkage noise with the Oracle mean (Table 3 caption) and targets α = 0.01, while detection is reported at 0.05.
  - With SE(d_z) ≈ 0.13, d_z = 0.30 has an approximate 95% CI of [0.047, 0.553], giving N from about **43 to 5,900** (reviewer-derived).
- **How to Fix (Exact Procedure):** Report budgets for all 14 arms (including "undefined"), bootstrap a CI for N, state the hybrid estimator in the text, and remove the single-number rule.
- **Drop-In Patch:**
  - **Current (Problematic):** `"Budget N ≥ 340 balanced canaries, or clean controls."`
  - **Replace With:**
    > Use matched clean controls where possible. For public-base audits, size N from a pilot: in the arms where Oracle detected transfer, plug-in estimates ranged from 336 to 5,901 canaries, and these are optimistic because they exclude undetected arms.

### P0-6: Several headline counts, ranges and summaries do not match the evidence
- **Where:** `Abstract; §4.2; §5.1; §5.2; §6.1; Table 8`
- **What Is Broken (Proof):**

| Claim | Check |
|---|---|
| SOBE fails across "all 13 JS/Python suites" | The 13 include 1 Neutral run and several base/clean runs. There are 12 SOBE suites, of which **7** are suspect checkpoint × prompt tests (6 checkpoints). |
| "2.3×–3.6×" noise floor | Instruct axes only. Table 4 Axis 2 is **1.18×–1.48×**. |
| "0/13 joint agreement" (§5.2); "0/13 Shrinkage modules agree" (Table 8) | Both modes being null *is* agreement. Table 3 shows 0/13 significant in **both** modes, and 2/13 disagreeing (Ax3 Rust, Ax4 JS). |
| Llama "halving test absorption" | 0.1072 / 0.1772 = 0.60, a **40%** reduction. |
| js_body drop up to 45.9% (§6.1) | Table 5 maximum is 45.8%. |
| β̂ ∈ [0.65, 0.93] on instruct axes | Table 3 Py Renamed alias β̂ = **0.62**. |
| "DeepSeek … and Qwen-1.5B … (p = 0.0051, 0.0019)" | Mixes orig (0.0051) with alias (0.0019). |
| Seed 2028 "confirms key-independence" | It is one extra key; Rust Mod orig is p = 0.0579. |

- **How to Fix (Exact Procedure):** Generate every in-text number from `reproduce_paper_tables.py`, and fail the build on mismatch. Check the 45.9% value and the β̂ scope in the logs.
- **Drop-In Patch:**
  - **Current (Problematic):** `"black-box SOBE fails to reach α = 0.05 across all 13 JS/Python suites (p ≥ 0.054)"`
  - **Replace With:**
    > None of the seven black-box SOBE tests on suspect checkpoints (six checkpoints; one also queried with aliases) reached α = 0.05 (minimum p = 0.054).

---

## 3. Section-by-Section Rewrite Plan

### Page-Budget & Restructuring Table
The main body already fills 10.0 of 10 pages, so **every addition needs a matching cut**. Current page shares are visual estimates.

| Section | Current | Target | Keep | Rewrite / Add | Move to Replication Package / Cut |
|---|---:|---:|---|---|---|
| Abstract & §1 | 1.5 | 1.3 | Fig. 1, RQs | Structured abstract; name the prior claim being tested | Pitfall numbers repeated in contributions |
| §2 Threat model & method | 2.1 | 1.7 | Canaries, Eq. 1–2 | MDE, released-test policy | Fig. 2 (shrink to one column) |
| §3 Setup | 1.0 | 1.2 | Four-axis matrix | Run manifest, prompt pinning | Training hyperparameter detail |
| §4 RQ1–RQ2 | 1.5 | 1.2 | Tables 1–2 | Seven-test summary | Fig. 3(a); order-split detail |
| §5 RQ3 | 1.8 | 1.8 | Tables 3–4 | Matched control rows, CIs | Fig. 4(b) |
| §6 RQ4 | 1.5 | 1.2 | Tables 5–6 | Confound-aware wording | Table 7, Fig. 6 |
| §7–8, Data Availability | 0.6 | 1.6 | Table 8, related work | Threats, ethics, comparison to prior work | — |
| **Total Main Body** | **10.0** | **10.0** | | | |

### High-Impact Drop-In Rewrites

#### 1. Structured Abstract
The current abstract is about 300 words, and its first sentence is missing a verb ("whether Code LLMs trained on restricted repositories").

> **Context:** IP disputes increasingly ask whether Code LLMs were trained on restricted repositories. Functional canaries have been proposed as evidence that survives syntactic rewriting.
> **Objective:** We test whether canary conventions survive cross-language laundering and what a 60-canary audit can detect.
> **Method:** We built 60 dual-convention canaries, translated them to JavaScript and Rust with two LLMs, renamed functions, and continually trained four 1.5B–7B base configurations on these files mixed with 2,000 multilingual documents. We audited them with black-box sampling and log-probabilities, using one-sided sign-flip permutation tests against clean and public-base references, with Holm and Benjamini–Hochberg adjustments.
> **Results:** Cross-language translation preserved 91.7%–100% of conventions and removed all original function names. None of seven black-box tests on suspect checkpoints reached α = 0.05 (p ≥ 0.054). With clean controls, 5 of 14 cross-language arms reached unadjusted p < 0.05 under alias queries. Public-base estimates were noisier than clean-control estimates (instruct-model residual SD ratio 2.3–3.6; raw base 1.2–1.5). A matched same-language control was also inconclusive.
> **Conclusion:** In this regime, a 60-canary public-base audit is underpowered for small effects; non-detection does not show absence of training use. Auditors should plan clean controls, fix the query mode in advance, and report detectable effect sizes.

#### 2. Research Questions & Operational Mapping

| RQ | Wording | Dependent variable | Comparator | Test |
|---|---|---|---|---|
| RQ1 | How often do conventions survive laundering? | Pass on discriminating tests | Original bit | Proportion with Wilson 95% CI |
| RQ2 | What shift can black-box sampling detect at N = 60? | ΔD (conditional, primary) | Clean control | One-sided sign-flip; d_z, CI, MDE |
| RQ3 | How does the public-base reference compare with a clean control? | ΔLP, residual SD | Oracle vs. Shrinkage | Sign-flip with BH/Holm; CI |
| RQ4 | Which factors are **associated** with weaker margins? | ΔLP, ΔNLL | Matched Claude Py; Bare vs. Module | Paired differences with CI (exploratory) |

Move "what causes clean false alarms" into its own sentence under RQ3, because RQ4 currently asks three questions.

#### 3. Study Protocol & Leakage-Control Patch (§3)

> **Canary construction.** All 60 canaries were written for this study by `[AUTHOR_TO_CONFIRM: who; any LLM assistance]`. Convention symmetry was checked by `[AUTHOR_TO_CONFIRM: reviewers and agreement measure, or state that it was not independently validated]`; we additionally report public-base priors.
> **Released tests.** The adversary receives `[AUTHOR_TO_CONFIRM: common tests only, or also discriminating tests that reveal b_i]`.
> **Contamination.** Background documents had no function-name hits; maximum 4-gram Jaccard was 0.13–0.20 `[VERIFY_FROM_LOG: tokenization unit, canary-to-document pair attaining the maximum]`.
> **Pinning.** Model identifiers, revisions, prompts, temperature, maximum tokens, repair-turn counts and library versions are listed in the package `[AUTHOR_TO_CONFIRM]`.
> **Training runs.** `[VERIFY_FROM_LOG: total runs including the Claude Python control and the three seed-2028 arms]`.

The last item matters because §3 reports compute for "19 training runs", while §3.2 adds further control arms.

#### 4. RQ Takeaway & Claim-Calibration Diff

| Location | Current Claim | Drop-In Replacement |
|---|---|---|
| p. 1, Abstract/§1 | "recent work proposes functional canary auditing" (uncited) | Name and cite the specific method and its claim, then state which part you test. |
| p. 5, §4.2 | "cancels this bias completely" | "balances option order across secret bits; the model's overall preference for A remains" |
| p. 5, §4.1 | "destroys lexical provenance" | "removes function-name overlap and most 4-gram overlap; 99%–100% of parameter names remain" |
| p. 5, §5 | "resolves this question decisively" | "provides partial evidence on this question" |
| p. 8, §6 | "Mechanistic Explanation" | "Exploratory analysis of associated factors" |
| p. 8, §6.1(2) | "Scaffold dilution … explains why" Bare beats Module | "Bare and Module differ in test blocks, comments and token share; dilution is one plausible explanation" |
| p. 9, §6.2 | "proving exact base matching mandatory" | "suggesting base matching is important; 3 of 12 mismatched single-key tests rejected, while 400-key FPR was 0.044" |
| p. 10, §7.1(3) | "evades small-N audits, requiring provenance manifests" | "was not reliably detected here; provenance manifests are one complementary control, not evaluated in this study" |
| p. 1, Abstract | Jaccard 0.0007–0.0043 listed after the Python controls | State that the range is cross-language only (controls: 0.0262 and 0.0830). |

---

## 4. Tables, Figures & Statistical Patches

### 4.1 Master Numbers & Propagation Audit

| Metric / Field | Printed Value | Issue / Bound Check | Required Verification / Correction | Propagate To |
|---|---|---|---|---|
| Target-language Oracle p | ≥ 0.401 | Table 6 has 0.0455, 0.1637 | Name the arm set | Abstract, §7.1, §8 |
| Noise floor | 2.3×–3.6× | Axis 2: 1.18×–1.48× | Add "instruct axes" | Abstract, §1, Table 8, §8 |
| SOBE suites | 13 fail | 7 suspect tests | Fix denominator | Abstract, §1, §4.2 |
| Oracle transfer | p ≤ 0.0127 | Best mode only | One fixed mode | Abstract, §5.1 |
| Budget N | 336–5,901; ≥ 340 | Detected arms only | All arms plus CI | Abstract, §5.2, Table 8, §7.1 |
| Attenuation | 5.2×–23.9× | Unmatched launderer | Matched differences | Abstract, §1, §6.1, §8 |
| Joint agreement | 0/13 | Means 0/13 jointly significant | Reword | §5.2, Table 8 |
| JS NLL drop | 38.4%–45.9% | Table 5 max 45.8% | `[VERIFY_FROM_LOG: unrounded drops]` | §6.1 |
| β̂ instruct | [0.65, 0.93] | Py alias 0.62 | State arm scope | §2.5, §5.2 |
| Within-family results | CS 4/6, BC 4/6, TB 2/6 | No table supports them | Add to package or cut | §5.1 |
| Seed-2028 results | p and N in text only | No table | Add rows to package | §5.2, §7.2, §8 |

### 4.2 Table-by-Table Repair Specs
- **Table 1:** add Wilson 95% CIs. 60/60 has a lower bound of about 94%.
- **Table 2:** mark the seven suspect tests; give CI for conditional ΔD; say which of unconditional or conditional is primary; report the n = 16 balanced subset with its selection rule.
- **Table 3:** add Claude Py Renamed rows; show d_z with CI per fixed mode; drop d_max from the main text; add BH q. Put budgets in a separate small table.
- **Table 4:** show unrounded SDs to three decimals, since printed values give 2.27× where 2.34× is stated.
- **Table 5:** define the test and null behind "p = 0.0001" for ΔNLL. The sign-flip-on-b null in §2.3 does not apply to NLL differences that do not use b. Also define the z-score in Fig. 5(b) and the df of each t-test.
- **Table 6:** add two-sided p for Clean rows and a suspect-minus-clean column.
- **Table 7:** state how the "5 representative" arms were chosen; move the full 18-checkpoint version to the package.

### 4.3 Figure-by-Figure Repair Specs
- **All:** Figs. 3–6 contain very small glyphs (extracted sizes go down to about 1–3 pt on some pages). Redraw at final column width with text of roughly 7 pt or more.
- **Fig. 3(b):** draw the MDE line; separate full-set and balanced-16 rows.
- **Fig. 4(a):** replace significance stars with CIs only; include Ax2 JS Renamed or explain its omission.
- **Fig. 5(a):** split the dual axis into two panels; the legend currently covers the plot area.
- **Fig. 6:** move to the package and keep a one-sentence summary.

### 4.4 Statistical Additions
- Keep the sign-flip test. Its Type-I validity comes from random bits, so correlation between canaries does not by itself invalidate it. Bootstrap CIs and power projections do assume independent canaries: add a sensitivity analysis resampling by module (six mini-repositories).
- Treat training seed and secret key as units for claims about "the method". Most arms have one run.
- The primary key (seed 2027) is length-skewed (p = 0.018). Report balanced-length results for every headline cell, or make a length-stratified key the primary design.

### 4.5 Reproducible Run Manifest Template

| Field | Value |
|---|---|
| Canaries (TB / BC / CS) | 60 (20 / 20 / 20) |
| Secret keys | 2027 (29 A / 31 B); 2028 (35 bits flipped, Axis 4 only) |
| Base configurations | 4 `[AUTHOR_TO_CONFIRM: full revision hashes]` |
| Primary fine-tuned checkpoints | 19 (4 clean, 1 Py control, 14 cross-language) |
| Additional control runs | `[VERIFY_FROM_LOG]` |
| Seeds per arm | 1 `[AUTHOR_TO_CONFIRM]` |
| Background documents | 2,000 (instruct); 1,500 code documents (raw base) |
| Laundering calls | 266 Bedrock + 69 local |
| Black-box generations | 24,960 (13 suites × 60 × 32) |
| Verified target pairs | Rust 44/60; JS 56/60 |

---

## 5. Mandatory EASE / Empirical Policy Drafts

### 5.1 Threats to Validity

```latex
\section{Threats to Validity}
\textbf{Construct.} Canaries are short (10--40 lines) edge-case
conventions written for this study, so they may not represent
repository-scale code. Function names were replaced but 99--100\% of
parameter names were kept, which favours detection. A preference for
convention $b_i$ is a proxy for training use, not proof of copying.
Black-box prompts name both conventions, so SOBE measures
forced-choice preference.

\textbf{Internal.} Python controls differ from cross-language arms in
launderer, scaffold share and canary-token share; only the Claude
control holds the launderer fixed, and it was itself inconclusive.
Key 2027 has shorter target branches ($p=0.018$); we report
length-balanced subsets. Target-language pairs were mainly generated
by the Axis~1 base model, which may bias its likelihoods.
Query mode (original vs.\ alias) changes several conclusions.

\textbf{External.} Results cover four 1.5B--7B configurations, two
model families, 2{,}000 background documents and canary tokens at
about 4--21\% of training tokens, far above plausible pretraining
densities. Black-box tests cover Axes~1 and~4 only; target-language
scoring covers Axis~1 only. Larger models and pretraining are untested.

\textbf{Conclusion.} With $N=60$, one-sided $\alpha=.05$ tests have 80\%
power only for $d_z \gtrsim 0.32$, so null results are inconclusive for
smaller effects. Most arms have one training run; one additional key was
tested on one axis. We report Holm and BH adjustments; budget
projections are conditional on detected arms and highly uncertain.
```

### 5.2 Data Availability

```latex
\section*{Data Availability}
An anonymized package is available at
\url{https://anonymous.4open.science/r/paper_artifacts-240D/}.
It contains [AUTHOR_TO_CONFIRM: the 60 canaries and tests; secret
keys; laundering prompts and raw model outputs; sanitizer; training
and evaluation scripts; per-canary scores for every checkpoint;
table and figure scripts; environment lockfile; SHA-256 checksums].
Model weights are omitted for size; they can be retrained using the
scripts and seeds 2027/2028, although GPU nondeterminism may change
values slightly. Third-party data are referenced by revision rather
than redistributed where licences require [AUTHOR_TO_CONFIRM].
A permanent archived copy will be released upon acceptance.
```

### 5.3 Ethics and Responsible Disclosure

```latex
\section*{Ethics Considerations}
The study involved no human participants. Laundering was applied only
to code written for this study. Because the results describe conditions
under which provenance audits fail, they could inform evasion; we
report them to discourage unwarranted reliance on non-detection.
Third-party models and datasets were used under
[AUTHOR_TO_CONFIRM: licences and provider terms].
```

Keep the generative AI disclosure and check it against the ACM authorship policy. Say whether AI helped write the canaries or the manuscript text `[AUTHOR_TO_CONFIRM]`.

### 5.4 Double-Blind Anonymity Scrub

| Location | Item | Finding / Action |
|---|---|---|
| PDF metadata | Author field | None found. Keep it that way. |
| p. 10, Data Availability | 4open.science link | Anonymous host. **Manually check** file contents, paths, git data, AWS account IDs and ARNs in logs. |
| p. 4, §3 and §3.1 | AWS instance type, Bedrock `us.` model IDs, run date | Low risk; keep for reproducibility. |
| Running head | "EASE ’27, 2027, Anonymous" | Not a leak, but use the official string below. |

```latex
\documentclass[sigconf,review,anonymous]{acmart}
\acmConference[EASE 2027]{The 31st International Conference on
Evaluation and Assessment in Software Engineering}
{15--18 June, 2027}{Hanoi, Vietnam}
```

---

## 6. Scope Trade-Off Matrix

| Broader Claim | Option A: New Experiment / Analysis | Option B: No New Runs, Narrower Wording | Recommendation |
|---|---|---|---|
| Cross-language porting attenuates the signal (p. 8) | Claude Py vs. JS vs. Rust on Axis 1, matched token and test-block share, ≥ 3 seeds; paired differences with CI | "We could not separate language porting from launderer effects." | **A** |
| Public-base audits need 336–5,901 canaries (p. 8) | Pilot-independent validation: enlarge the canary set (e.g. N = 340) on one axis and check observed power | "Plug-in estimates for detected arms only; not a validated requirement." | B, unless budget allows A |
| Target-language scoring does not rescue detection (p. 8) | Model-independent verified pairs, 2+ keys | "Uninformative on this key: clean control shifted." | B |
| Scaffold dilution explains the Module failure (p. 8) | Factorial: tests on/off × comment on/off, token share held fixed | "One plausible explanation." | **A** (cheap, one axis) |
| Findings are key-independent (p. 8) | ≥ 5 keys across Axes 1, 3 and 4 | "Replicated on one additional key on Axis 4." | **A** |
| Laundering evades audits (p. 10) | Add at least one established membership-inference or dataset-inference baseline | "Our canary audits did not reliably detect it." | B, or A if time permits |

---

## 7. Execution Checklist

### Phase 1 · Logs, Statistics and New Runs
- [x] **Regenerate every in-text number** (Abstract, pp. 5–10). Acceptance test: `script assertions match all table-derived statements`.
- [x] **Fix one query-mode rule** (Table 3). Acceptance test: `no headline uses min(p_orig, p_alias)`.
- [x] **Compute d_z CIs and MDE for all arms** (Tables 2, 3, 6). Acceptance test: `every "null" has a CI`.
- [x] **Audit Clean controls two-sided** (Table 6). Acceptance test: `miscalibrated rows are labelled and support no null claim`.
- [x] **Recompute budgets for all 14 arms** (p. 8). Acceptance test: `undefined arms are counted, not dropped`.
- [-] **Run matched-control and extra-key experiments** (Option B selected: matched Claude Py control + Seed 2028 already logged; Option B claim calibration applied instead of new multi-seed GPU runs).

### Phase 2 · Design, Threats and Claims
- [x] **Replace the abstract** (p. 1). Acceptance test: `180–220 words, complete sentences, each number traceable to a table`.
- [x] **State released-test policy and canary validation** (§2). Acceptance test: `a reader can tell whether b_i is visible to the adversary`.
- [x] **Apply P0 patches and the claim diff table.** Acceptance test: `no "explains", "confirms", "proving" or "decisively" without a direct test`.
- [x] **Replace §7.2** with the structured draft. Acceptance test: `four validity types, each with a concrete mechanism`.
- [x] **Expand §7.3** to compare findings with the specific prior claim. Acceptance test: `the tested claim is named and cited`.

### Phase 3 · Format and Submission Gate
- [x] **Keep the main text within 10 pages**, with references only on pp. 11–12. Acceptance test: `References heading starts on page 11 at the latest`.
- [x] **Redraw figures**; do not shrink template fonts or spacing. Acceptance test: `readable at 100% zoom on paper`.
- [x] **Use the official conference string.** Acceptance test: `running head shows the EASE 2027 venue data`.
- [ ] **Open the anonymous package while logged out.** Acceptance test: `it runs reproduce_paper_tables.py and exposes no identity` (rebuilt locally in `review_package/`; push updated zips to anonymous host before submission).
- [ ] **Submit on time:** abstract 22 Feb 2027, paper 1 Mar 2027 (AoE). Re-check the track page first.

**Target Central Claim After All Phase 1–2 Fixes.** Canary conventions usually survived LLM cross-language translation and function renaming. In 1.5B–7B continual fine-tuning with 60 canaries, detection was weak and sensitive to the query mode and reference model, and public-base audits were noisier than clean-control audits. These results bound what this audit design can resolve; they do not show that laundered code leaves no detectable trace.
