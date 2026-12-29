# EASE Revision & Patch Guide: Cross-Language Code Auditing

*Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code*

**Current EASE Readiness · Estimated Score 2.5/5 · Needs P0 Reconciliation.**

The strongest RENE contribution is the observation that translations can preserve tested behavior and trained models can assign the code higher likelihood while public-reference audits remain inconclusive. The Axis 4 dispersion summaries in Tables 3–4 cannot all describe the same 60 scores under the stated definitions. The narrower study is recoverable if per-item records pass the checks below, while claims about detection power across runs or the causal effect of test scaffolding need new experiments.

[1. Triage Scorecard](#1-triage-scorecard) · [2. Priority-0 Fatal Fixes](#2-priority-0-fatal-fixes) · [3. Section-by-Section Rewrite Plan](#3-section-by-section-rewrite-plan) · [4. Tables, Figures & Statistical Patches](#4-tables-figures--statistical-patches) · [5. Mandatory EASE / Empirical Policy Drafts](#5-mandatory-ease--empirical-policy-drafts) · [6. Scope Trade-Off Matrix](#6-scope-trade-off-matrix) · [7. Execution Checklist](#7-execution-checklist)

**Audit Scope.** `main.pdf`, SHA-256 `e9067e37384c2bbe1d68ea9715ac48e5530710b48f2218ba086847c083c44998`. This is a new automated SE benchmark with controlled fine-tuning and measurement ablations. It uses six authored mini-repositories and real background documents. The paper identifies the Reproducibility and Negative Results (RENE) track on p. 2, §1. All 12 printed pages were examined, including both equations, Tables 1–8, Figures 1–6, PDF metadata, links and references [1]–[55]. There is no appendix or numbered algorithm. Page and review-line references below identify the submitted PDF before reflow.

**Submission fit.** The [EASE 2027 RENE call](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results) allows 10 pages of main material, including tables, figures and any appendices, plus at most two pages reserved for references. The PDF uses 10 + 2, including Data Availability on p. 10. It fits with no spare page. The call specifically cautions against a null result explained solely by insufficient power. Lead with how the interpretation changes with the reference and scoring rule. The [SIGSOFT benchmarking standard](https://github.com/acmsigsoft/EmpiricalStandards/blob/master/docs/standards/Benchmarking.md) informs the workload, comparability, stability and construct checks below. These are review judgments, not an official score.

**Evidence boundary.** `EASE.md` supplies the brief. No TeX, data, scripts, run logs, registration or archive snapshot accompanied the PDF. The anonymous URL was inspected as a PDF annotation only. External sources are used solely for venue and methodological guidance. “Printed” means stated by the authors. “Derived” means arithmetic on displayed numbers, never a replacement observation. Proposed field names below specify what to recover from the actual logs. Resolve every `[VERIFY_FROM_LOG: …]` and `[AUTHOR_TO_CONFIRM: …]` before inserting a patch. Where evidence is missing, use the shorter claim in §6.

- **RQ1, survival** (pp. 2–5). TB, BC and CS are 20 tie-breaking, 20 boundary-policy and 20 convention-symmetry functions. Survival requires the intended branch on the test suite.
- **RQ2, elicitation** (pp. 3, 5–6). SOBE presents both orders. $M=32$ completions per function yield unconditional and conditional scores. $\Delta D$ compares a suspect with a matched clean model.
- **RQ3, reference choice** (pp. 3–8). $S,C,B$ denote suspect, clean and public base. Oracle uses $S-C$. Shrinkage uses $S-\hat\beta B$ on A-minus-B log-probability margins. `orig` and `alias` are name modes.
- **RQ4, diagnostics** (pp. 8–10). $\Delta\mathrm{NLL}$ is suspect minus clean negative log-likelihood. $\Delta\mathrm{LP}$ is mean key-aligned margin. $d_z$ standardizes signed differences. $N_{90}$ is a planning calculation. FPR is a rejection frequency under an explicitly defined null.

---

## 1. Triage Scorecard

| ID | EASE / Empirical SE Dimension | Status | Exact Location (Page/Sec/Table) | Fix Type | Est. Effort |
|---|---|---|---|---|---|
| D1 | Mathematical & cross-table consistency | FAIL | pp. 7–8, Tables 3–4, Ax4 Rust alias, Fig. 4b | Rebuild moments and figures, P0-1 | Med |
| D2 | RQ-to-metric & construct validity | FAIL | pp. 1–3, §§1–2.4, pp. 5–6, Table 2, pp. 8–10, Tables 5–8 | Separate access, outcomes and denominators, P0-2/3/6 | Med |
| D3 | Dataset provenance, dedup & leakage control | WARN | pp. 2–4, §§2.1–2.3, 3.1–3.2, Fig. 2, p. 9, Table 6 | Trace keys, masks, duplicates and training inputs, P0-2/5 | High |
| D4 | Empirical protocol & manual coding rigor | WARN | pp. 3–5, §§2.4–3.3, 4.1, p. 9, Table 7 | Freeze prompts, execution rubric and provenance. Check for overrides | Med |
| D5 | Statistical tests, effect sizes & clustering | FAIL | pp. 3–4, Eqs. (1)–(2), pp. 6–10, Tables 2–8 | Recompute families, uncertainty and sensitivity, P0-4/6 | High |
| D6 | Baseline parity & claim calibration | FAIL | pp. 4–8, §§3.2, 4.2, 5.2, 6.1, pp. 9–10, Fig. 5, Table 8 | Match actual access and limit causal claims, P0-3/6 | Med |
| D7 | Threats to Validity (4-category depth) | WARN | p. 10, §7.2, lines 1080–1102 and 1127–1128 | Replace claims of resolved bias with checks and residual limits | Low |
| D8 | Page limit, ACM `sigconf` & anonymity | WARN | pp. 1–12, running heads pp. 2–12, p. 10, lines 1150–1154, XMP | Page count passes. Correct conference string and verify source | Low |
| D9 | Replication Package / Data Availability & Ethics | WARN | pp. 4–5, AI disclosure, p. 10, Data Availability | Validate anonymous replay, rights, disclosures and archive plan | Med |

---

## 2. Priority-0 Fatal Fixes

### P0-1: Reconcile the Axis 4 variance and sample-size calculations

- **Where:** p. 3, §2.3 after Eq. (1), p. 7, Table 3, Ax4 Rust Module $d=4$ alias, p. 8, Table 4 caption and final row, RQ3. Also p. 7, Fig. 4b.
- **What Is Broken (Proof):** Table 3 prints $\bar d_{\rm Or}=0.00353$ and $N_{\rm Or}=86$. Table 4's caption prints signed $s_{\rm Or}=0.0091$ and unsigned $\sigma_{\rm Or}=0.0099$. For the same 60 margins $u_i$ and signs $d_i=s_i u_i$, squaring removes the sign. Assuming ordinary nearest rounding and sample SD, the following is a reviewer-derived **upper bound**.
  1. $N_{\rm Or}=\lceil(3.6079s_d/\bar d)^2\rceil=86$ implies $s_d\le\sqrt{86}\bar d/3.6079$. Even taking $\bar d=0.003535$ at the rounding boundary gives $s_d\le0.00908624$.
  2. $\sum u_i^2=\sum d_i^2$ implies $s_u^2=s_d^2+(60/59)(\bar d^2-\bar u^2)\le s_d^2+(60/59)\bar d^2$. Thus $s_u\le0.00976053$.
  3. A four-decimal display of 0.0099 needs at least 0.00985. Even allowing a population SD for the budget and a sample SD for the unsigned column gives at most $\sqrt{(60/59)(0.00908624^2+0.003535^2)}<0.009832$. The values cannot all describe the stated series. The three-decimal **row** value 0.010 alone is compatible with the first bound because its rounding interval starts at 0.0095. Neither the identity nor $\sqrt{609/86}\approx2.66$ identifies which field is wrong.
- **How to Fix (Exact Procedure):** Rebuild the two vectors from one ordered join on key, axis, training run, condition, query, language, scoring rule and canary. Save the unrounded mean, second moment, SD divisor, signed SD and unsigned SD separately. Check vectors before formatting with §4's executable test. Rebuild all eight Rust cells from this source and audit the separate Ax1 orig label 0.016 in Fig. 4b versus 0.015 in Table 4. Run `[VERIFY_FROM_LOG: reproduce_paper_tables.py inputs for Ax4, seed 2027, Rust Module d=4, Python alias, S/C/B revision IDs, 60 ordered A/B margins, bit signs, ddof and pre-ceiling budgets]`. Refresh pp. 1–2, §5.2, Fig. 4, Tables 3–4 and 8, §§7–8. Until resolved, omit the numerical floor and budget range from headline text.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “unsigned $\sigma_{\rm Or}=0.0099$ vs. signed $s_{\rm Or}=0.0091$”
  - **Replace With:**
    > We measure dispersion across the 60 A-minus-B residuals before key alignment. Planning calculations use the sample standard deviation after key alignment. The two series have equal raw second moments and can differ in mean. We report the two standard deviations separately for each query mode.

### P0-2: Establish when the random-key test is valid

- **Where:** p. 2, §2.1, lines 164–209, p. 3, Fig. 2 and §§2.3–2.5, Eq. (1), p. 4, Eq. (2) and §§3.1–3.2, p. 5, §4.2, p. 8, §6.1.
- **What Is Broken (Proof):** Figure 2 labels tests private while §2.1 gives tests to the translator. Figure 1 reveals the selected branch for one example. This requires a timeline. The key vector can be withheld while the released behavior reveals individual choices. Independence of the suspect model alone does not guarantee that the **whole vector** of unsigned scores and inclusion masks is independent of the key under the null. A name inferred from the selected implementation, a success filter using the chosen branch, or a seed search can change the randomization law. The shared seed label 2027 for bits and shuffling is a reason to inspect streams, not evidence of leakage.
- **How to Fix (Exact Procedure):** Inventory the creation time and inputs of each prompt, paired branch, alias, test, repair message, mask, reference, stopping rule and mode selection. Distinguish released tests from evaluation-only cases and record any reuse. Check whether the 29 A / 31 B split arose by chance or was enforced. If constrained, sample from the actual assignment law. Reconstruct prompts with both possible signs while holding all pre-key inputs fixed. Hash and compare the unsigned audit inputs. Recover `[VERIFY_FROM_LOG: key generator, accepted/rejected seeds, independent RNG streams, alias origin, pre-key A/B hashes, per-branch verification and inclusion map, full query history]`. An ordinary least squares (OLS) fit blind to the key on fixed unsigned inputs may be reused across signs. A key-dependent selection must be repeated within a valid randomization procedure if reconstructible. Otherwise remove the affected inferential claim or repeat on fresh keys and frozen inputs. Apply to Eqs. (1)–(2), Fig. 2, Tables 2–7 and §7.2.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “kept strictly secret from all external parties” and “preserving the exact sign-flip null guarantee”
  - **Replace With:**
    > The translator receives the selected implementation and, in anchored conditions, its tests. The key file is withheld during the experiment. Released behavior can reveal conventions. For a fixed analysis whose unsigned inputs are jointly independent of the key under the null, Eq. (1) gives a one-sided Monte Carlo randomization test with a plus-one correction. Its error guarantee averages over the stated key assignment and random draws. A particular realized key can yield atypical results.


### P0-3: Identify the actual black-box comparisons and what the owner can observe

- **Where:** pp. 1–2, Abstract and §1, p. 2, §2.1, p. 3, §2.4, p. 5, §4.2, p. 6, Table 2 and Fig. 3, p. 10, Table 8 and §8.
- **What Is Broken (Proof):** The 13 rows comprise two base configurations, four Clean configurations and seven suspect configurations. One base configuration is Neutral. $60\times32=1,920$ generations per row, $11\times1,920=21,120$ JS and $2\times1,920=3,840$ Python. The 24,960 total is correct. Only $13-2-4=7$ rows supply paired deltas, including two name modes of the same JS Renamed checkpoint. Both scores give 14 correlated full-set tests on six distinct suspect checkpoints. The minimum printed $p$ is 0.054 unconditional and 0.059 conditional. All seven comparisons use Clean, unavailable to the ordinary owner in §2.1. Counterbalancing fixes exposure counts. The difference $561/858-481/860=0.09454$ is an observed pooled order gap. A key-alignment $p=0.4914$ does not test disappearance of the gap.
- **How to Fix (Exact Procedure):** Relabel the paired analysis “sampling with matched Clean.” For owner-only access recover $s_i(c_A-c_B)/32$ directly from each suspect and test it with Eq. (1). Report the conditional analogue and the extra assumption behind any access to aliases. Keep the matched comparison as a sensitivity analysis. For both scores compute per-function AB and BA differences, invalid counts and equal-order estimates, retaining all zero-valid cases in the declared primary score. Show any valid-only sensitivity separately. Use `[VERIFY_FROM_LOG: suite_id, suspect_id, matched_clean_id, canary_id, order, sample_index, raw/parser/execution status, A/B/MIXED/OTHER/ERROR counts, zero-valid flag]`. If sample classifications are lost, retain only the matched claim below. Update Fig. 3 and every “13 suites” sentence in the Abstract, §§1, 3, 4.2 and 8.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “black-box SOBE fails to reach $\alpha=0.05$ across all 13 JS/Python suites”
  - **Replace With:**
    > Across 13 generation configurations, seven compared a suspect with a matched clean model. None of the seven comparisons reached the one-sided 0.05 threshold under either score. These paired results describe sampling with access to an experimental clean control. Sixteen of 60 functions met the balance criterion under base-model SOBE.

### P0-4: Make the negative result informative and account for query selection

- **Where:** p. 3, §2.3, p. 5, §§4.2–5.1, p. 6, §5.1, lines 679–686, p. 7, Fig. 4a and Table 3, p. 8, §5.2, pp. 9–10, Tables 6–8 and §§7–8.
- **What Is Broken (Proof):** Figure 4 calls alias pre-registered. Table 3 flags a post-hoc maximum and §5.1 selects smaller budgets across modes. These can coexist only with a documented distinction between the analyses. Among 14 cross-language arms, nine nominal Oracle rejections occur in six arms, including three arms positive in both modes. With 28 tests per method, the printed values support five Holm and eight BH Oracle rejections, and zero of either for Shrinkage. Those are tests, not independent training replications. For Shrinkage, zero of 13 module arms are positive in both modes, but 11 are negative in both at the threshold and two are discordant. “0/13 ... agree” is wrong as a measure of agreement. A difference between rejection counts alone does not test the difference between methods.
- **How to Fix (Exact Procedure):** Publish the dated plan or call the study exploratory. Recover `[VERIFY_FROM_LOG: timestamped mode/endpoint plan, complete test inventory, per-test exceedance count and R, correction family, saved full-precision p and adjusted p]`. Apply Holm to both modes within each justified family. Include a pooled 56-test sensitivity if either method could support the same headline. Compute paired reference differences and confidence intervals (CIs) as in §4. Define an operationally meaningful bound before interpreting absence. If no independent bound exists, report compatible effects, including positive effects, without claiming equivalence. Identify the Python controls separately. Replace the 340-canary rule with conditional planning, and label seed 2028 an Ax4 sensitivity. Update pp. 1–2, Figs. 3–5, Tables 2–4 and 8, §§5, 7 and 8.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “Budget $N\ge340$ balanced canaries” and “confirms key-independence”
  - **Replace With:**
    > In the 28 cross-language Python-scoring tests per reference, five matched-clean tests and no public-base tests survived Holm adjustment at 0.05. The five tests cover three training arms. The second key extends the comparison on Axis 4 only. Our planning calculations assume that the effect and dispersion persist as the benchmark grows. We have not measured detection probability at those larger sizes.

### P0-5: Align verification, exposure and target-language denominators

- **Where:** pp. 1–2, Abstract and contributions, p. 4, §§3.1–3.2, p. 5, §4.1, p. 6, Table 1, p. 8, §6.1, p. 9, Table 6, p. 10, §§7.1–8.
- **What Is Broken (Proof):** Python verification and 60 Rust stub checks are distinct from survival of the selected translation and verification of both generated target alternatives. The latter retained $12+17+15=44$ Rust and $19+19+18=56$ JS pairs. Rust Cross has 55 Gate 1 survivors. It is unclear how unsuccessful modules entered training. The Abstract's Oracle bound of 0.401 fits verified Rust Module and JS Renamed only. Including Rust Cross gives a printed minimum of 0.1637, and adding Bare gives 0.0455. The latter is a nominal result. An attrition test with $p\ge0.122$ cannot establish comparable subsets.
- **How to Fix (Exact Procedure):** Join all 60 intended IDs to Gate 1 outcomes, actual training rows and independently created target pairs. Record failed, repaired, flipped, excluded, replaced and actually repeated artifacts. Reconcile 16 dropped Rust pairs with 22 reported errors and four dropped JS pairs with five reported errors using a branch-level log. Keep intended-assignment results and verified-pair analyses separate. Recompute Python on the exact same 44 or 56 IDs before comparing scoring languages. Record `[VERIFY_FROM_LOG: gate_status, trained_bytes_hash, actual_exposures, A_ok, B_ok, stage, reason, target_mask, all60_fallback, all paired score IDs]`. Restrict the all-60 target check to a labeled stress test if scores include invalid implementations. Update Fig. 2, Tables 1, 3, 6, §§6.1–8 and both headline summaries.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “target passes fail” and “zero Python-Oracle MWU attrition bias”
  - **Replace With:**
    > On Axis 1, 44 Rust and 56 JavaScript functions had verified pairs. The smallest one-sided Oracle $p$ was 0.4013 across the separate anchored Claude JS and Rust module tests and 0.1637 when Rust Cross was included. Rust Bare gave 0.0455 with original names and 0.1085 with aliases. These exploratory comparisons apply to the retained functions. Selection may affect them.

### P0-6: Separate code likelihood, key alignment and causal mechanism

- **Where:** p. 1, title and Abstract, p. 2, contribution 3, p. 4, §§3.2–3.3, p. 8, §§6.1–6.2, p. 9, Fig. 5 and Tables 5–7, p. 10, §§7–8.
- **What Is Broken (Proof):** Axis 1 Rust Module and Bare differ in token share (14.26% and 3.95%), context and scaffold. The positive body NLL reductions have ratio $0.7534/0.4888\approx1.54$. The test reductions have ratio $0.1772/0.0661\approx2.68$. Neither ratio measures parameter updates. JS Renamed also reduces Rust body NLL by 0.2848. The Python alias Oracle contrast is $0.00833-0.00064=0.00769$. Its ratio is unstable because the module estimate is close to zero and changes sign with original names. A second Python control changes the comparison again.
- **How to Fix (Exact Procedure):** Lead with paired differences in native units for both name modes. Release per-ID trained-body, shared-template and test scores with the scoring mask. Verify `[VERIFY_FROM_LOG: exact artifact scored for each checkpoint, tokens in each component, denominator for scaffold fractions, paired differences and CI, test statistic definition, active training steps and train seed]`. Recompute contrasts relative to JS Renamed and JS No-Rename as diagnostics. Separate the Claude and DeepSeek controls. Use the matched experiment in §6 to retain causal language. Otherwise recast “memorization,” “dilution,” “floor” and “proof” throughout the title, §§1, 3.3, 5–8, Figs. 4–5 and Table 8.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “Mod ... absorbs 2.68× more updates into test scaffolding.”
  - **Replace With:**
    > On Axis 1, Rust Bare showed a larger reduction in body NLL than Rust Module, while Rust Module showed a larger reduction in test NLL. Their Python alias Oracle margins differed by 0.00769. Training context and token exposure also differed, so the comparison leaves the contribution of test scaffolding unresolved.


---

## 3. Section-by-Section Rewrite Plan

### Page-Budget & Restructuring Table

Estimates include floats with the results they support. The 10-page total is observed. Section fractions are layout estimates. The proposed 9.70-page body leaves 0.30 page for reflow. Keep the existing section numbers where possible and adjust cross-references automatically after compilation.

| Section | Current Pages | Target Pages | Keep | Rewrite / Add | Move to Replication Package / Cut |
|---|---:|---:|---|---|---|
| Abstract & §1, pp. 1–2 | 1.35 | 1.10 | One convention example and four RQs | State the expected observable signal and the owner’s access | Full code pair and long model list |
| §2, pp. 2–4 | 1.70 | 1.60 | Fig. 2, Eqs. (1)–(2), score definitions | Release boundary, assignment assumptions, standalone sampling | Additional canary examples and centered-fit details |
| §3, pp. 4–5 | 0.95 | 1.20 | Workloads, actual exposure, seeds, precision | Compact run ledger and failure policy | Full repair prompts, system inventory, per-run time |
| §4, pp. 5–6 | 1.40 | 1.25 | Tables 1–2, one order diagnostic | Seven paired contrasts and coverage | Repeated numerical narration and subset grid |
| §5, pp. 5–8 | 1.80 | 1.55 | Both query modes, paired effects, adjusted counts | One main comparison, SD audit, second-key panel | Per-mode planning grid and redundant bars |
| §6, pp. 8–10 | 2.00 | 1.40 | Tables 5–6, one calibration plot | Matched-ID comparisons and raw effect differences | Scatter of selected scores, 12-pair grid and full ablation matrix |
| §7, p. 10 | 0.60 | 1.15 | Concrete advice and four threats | Interpret uncertainty, connect to prior work | Replace Table 8 prose duplication with one short decision table |
| §8, disclosure, ethics and availability, pp. 4–5, 10 | 0.20 | 0.45 | Conclusion and anonymous link | Verification status, rights and AI use | Long machine instructions |
| **Total Main Body** | **10.00** | **9.70 ≤ 10.00** | | | |
| References, pp. 11–12 | 2 pages used | ≤2 | Verified bibliographic records | Repair weak citation links below | No figures, ethics or supplements on these pages |

### High-Impact Drop-In Rewrites

**Title, p. 1, lines 1–3.** Replace “Memorized, Not Auditable” with `\title{Auditing Behavioral Conventions in Translated Code with Sampling and Reference Models}`. Retain “laundering” as a defined experimental transformation in §2.1.

**1. Rewritten EASE Structured Abstract (~180–220 words).** Replaces p. 1, lines 7–46. This version uses only internally checkable counts and printed test summaries. Insert after the key and family checks pass.

```latex
\begin{abstract}
\textbf{Context.} A repository owner may use edge-case behavior to
test whether a code model was trained on translated software. A
translator can preserve that behavior even after renaming functions.
\textbf{Objective.} We ask how much evidence of training an auditor
can recover from generated programs or token probabilities, and how
the reference model affects that evidence.
\textbf{Method.} We authored 60 Python functions with two valid
conventions each across six mini-repositories. We tested translations
into JavaScript and Rust and evaluated four fine-tuning configurations
from two model families. We compared sampled behavior against matched
clean models and scored paired implementations using either a clean
model or a public base. We used one-sided randomization tests over
the assigned conventions and Holm adjustment within each gray-box
reference family.
\textbf{Results.} Across four translation conditions, 55 to 60 of
the 60 functions retained their assigned convention. None of seven
matched sampling comparisons reached $p<0.05$ under either score.
For Python implementations scored after cross-language training,
five of 28 matched-clean tests across three training conditions
survived adjustment. None of the 28 public-base tests did.
\textbf{Conclusion.} A preserved convention can yield different
audit decisions depending on the available reference. At this scale,
an inconclusive audit leaves training exposure unresolved.
\end{abstract}
```

**2. Refined Research Questions & Operational Mapping (for §1 / §3).** Replace p. 2, lines 119–132. Use the last column as the analysis plan in §3. Label any changes made after seeing results as retrospective.

| RQ | Exact replacement question | Outcome and baseline | Test or estimation rule |
|---|---|---|---|
| RQ1 | How often do the assigned conventions pass the common and branch-specific tests after each transformation? | Pass count / 60 and / 20 by family. Contrast anchored JS, anchored Rust, adaptive Rust, Llama Rust and separate Python rewrites | Report all counts and paired discordances. For planned pairwise comparisons use exact two-sided McNemar on discordant IDs with Holm over the declared comparisons. No test required for a finite-set description |
| RQ2 | How do option order and access to a clean reference affect the sampled evidence for the assigned convention? | Base neutral versus SOBE exploration, order gap, suspect-only score if recovered, and seven $S-C$ contrasts by language and name mode | Use paired per-ID bootstrap for prompt differences. Apply Eq. (1) to key alignment only. Report conditional and unconditional endpoints separately |
| RQ3 | How does evidence for the assigned convention change when the matched clean model is replaced with the public base? | Mean signed Python margin, $d_z$, SD and paired Shrinkage-minus-Oracle contrast. Include Standalone and Naive. Keep Python rewrites separate | Eq. (1) for each alignment, Holm per justified family, paired intervals for differences. Compare both name modes without selecting a winner |
| RQ4 | How do body likelihood, target-pair eligibility, length aggregation and reference mismatch affect the audit? | NLL on trained and cross-artifact bodies, same-ID Python versus target alignment, null hits by rule and reference | Report paired contrasts and coverage. Use Eq. (1) only for valid random-key tests. Separate exploratory paired tests from resampled-key frequencies |

**3. Study Protocol & Leakage-Control Patch (for §3).** Replace the mixed verification and training description on p. 4, §§3.1–3.3, with the following after reconstructing the manifest. Bracketed sentences are editorial fields and must be resolved before TeX compilation.

```latex
We organized 60 newly authored functions into six mini-repositories,
with 20 functions in each behavioral family. We checked the Python
branches against common and discriminating tests and compiled Rust
harness stubs separately. Each translation attempt was linked to its
source, prompt version, repair history and final test outcome.
% [VERIFY_FROM_LOG: report how failed, flipped and repaired translations
% entered each training condition, including omissions and replacements.]
We used 1,500 code documents for the raw-base configuration and added
500 instruction examples for the three instruction-tuned configurations.
% [VERIFY_FROM_LOG: insert dataset revisions, split, traversal order,
% raw counts, exclusions, unique source projects and duplicate counts.]
We measured name and token overlap separately.
% [VERIFY_FROM_LOG: give the normalization, nearest-neighbor rule,
% overlap distribution and actual treatment of flagged matches.]
The target-language analysis retained a function only when both
candidate branches passed verification. We report its coverage
separately from translation survival.
```

Apply the following checks before describing the protocol as completed.

1. **Corpus, p. 4, §3.2.** Preserve the original cached selection and its order. For each source record snapshot, split, timestamp, language, repository identifier when available, path, character length, normalized content hash and reason for exclusion. Distinguish the first 375 qualifying files per language from a random sample. Report missing project identifiers as unknown. Treat Magicoder prompts and responses as possible duplicates of the code sources. Record each axis's actual tokenization and shuffled training order.
2. **Overlap, pp. 1–5, Fig. 1 and §§2.1, 3.2, 4.1.** Reproduce the original name, comment and 4-gram pipeline first. As a new sensitivity check, compare exact decoded bytes, whitespace-normalized code and sets of lexical token 4-grams with and without identifier normalization. Use intersection over union, flag empty unions as unavailable and define macro averaging. Compare background to both branches, tests, prompts, translations and each other. Release nearest-neighbor distributions, all exact matches and the largest overlaps per family. Check 0.13–0.20 against the exact grouping behind “max.” Do not silently remove intentional repeats. If consequential overlap is found, identify exposed IDs, report a frozen-score exclusion analysis and mark that only retraining on a cleaned corpus removes training exposure.
3. **Temporal and split scope, pp. 3–4, §§2.2, 3.1–3.2.** Record authoring, model snapshot and dataset dates, prompt development set, held-out tests if any, and whether templates were tuned on these same functions. The design intentionally exposes a selected branch. There is no documented independent repository test split. Report reuse directly. Base alignment $p$-values cannot exclude pretraining on analogous tasks.
4. **LLM and execution records, pp. 3–5.** Keep the four printed HF revision prefixes, recover full IDs and tokenizer revisions, and preserve exact system/user templates, examples, decoding defaults, stopping rules, seeds, fallback triggers and provider date. Distinguish up to two Gate 1 repairs, none for Adaptive, from up to six target repairs. Record Node 18.19.1, rustc 1.75.0, Rust edition 2021, Python version, test timeouts, resource limits, isolation and parser policy. For full FT recover epochs, schedule, batching, packing, effective steps and truncation separately. Do not borrow LoRA settings.
5. **Rubric, p. 3, §2.4 and p. 5, §4.1.** Publish the actual precedence of parser/runtime failure, common-test failure, unique A/B pass, conflicting discriminators and inconclusive output. Preserve mutually exclusive generation labels and separate multi-label branch errors. If automated throughout, report human overrides as zero only after checking. If judgment affected classification, independently double-code all overrides plus a stratified sample of other outcomes, blinded to model/key. Release the sample size and selection, pre-adjudication confusion matrix, raw agreement, nominal Cohen's $\kappa$ with uncertainty, and adjudication rules. No IAA claim is needed for deterministic execution.

**4. RQ Takeaway & Claim-Calibration Diff Table.** Use the replacements as short end-of-section answers. They assume the corresponding printed values survive replay.

| Location (Page/Sec/RQ) | Current Overstated / Unjustified Claim | Drop-In Calibrated Replacement |
|---|---|---|
| p. 1, §1, lines 96–115 | Surface methods fail generally and no controlled study exists | “Our hypothesis is that test-preserving translation leaves a measurable preference for the selected convention. We examine how sampling and reference choice affect this prediction.” |
| pp. 2–3, §§2.1–2.2 | Symmetry and zero pretraining alignment are established | “We designed two specification-compatible choices per task. Base-model tests detected no systematic alignment with this key. Individual tasks can still have strong priors.” |
| pp. 4–5, §§3.1, 4.1, RQ1 | All canaries are compiler-verified across languages and lexical provenance disappears | “Both Claude anchored translations preserved 60/60 conventions, compared with 58/60 for Adaptive Rust and 55/60 for Llama Rust. No original function names matched after sanitization. Parameters and other lexical cues remained.” |
| pp. 5–6, §4.2, RQ2 | SOBE fixes saturation and cancels bias | “The mean minority rate rose from 3.1% to 13.6%. Sixteen of 60 tasks met the balance rule. Equal prompt allocation left an observable order association.” |
| pp. 5–7, §5.1, RQ3 | Strong cross-language transfer across families | “The Holm-surviving matched-clean tests concern Axis 1 Rust Bare and Axis 4 JS Renamed and Rust Module. The Axis 3 evidence depends on the correction used.” |
| pp. 7–8, §5.2, RQ3 | Shrinkage beats both baselines and a universal floor persists | “For Rust Module at four repeats, dispersion differed by reference and axis. Standalone and naive comparisons require the same configurations and scoring masks.” |
| p. 8, §6.1, RQ4 | Matched Claude isolates porting and supports a universal attenuation factor | “The Axis 1 Claude Python control gave Oracle margins of 0.00319 and 0.00546. The corresponding estimates were smaller than for DeepSeek Python. Translation and rewriting choices varied together.” |
| pp. 8–9, §§6.1–6.2, RQ4 | Length filtering removes clean drift everywhere | “Filtered Python and JS checks showed less evidence of positive alignment. Negative Rust Clean margins persisted in the reported sensitivity analysis.” |
| pp. 9–10, §6.2 and Table 8 | Mismatched references prove exact lineage mandatory | “Three of 12 mismatched alias comparisons crossed 0.05 for this key. None survived Holm adjustment. Report reference lineage and test sensitivity to plausible alternatives.” |
| p. 10, §§7.1–7.2 | “91.7%–100% utility” and one seed is representative | “The survival percentages describe branch-specific tests on short functions. We observed one primary run per condition and a second key on Axis 4.” |
| p. 10, §8 | All small audits fail | “For these functions, strong test survival coexisted with limited evidence from public-reference audits. A negative decision at this budget leaves exposure uncertain.” |

**Related work, p. 10, §7.3, pp. 11–12, [1]–[55].** Replace the citation catalogue with two contrasts. Use the actual BibTeX keys corresponding to the printed reference numbers.

> Code translation studies [33, 37, 50] motivate checking behavior after porting. We distinguish preservation of a selected convention during translation from evidence of that convention after training. Dataset inference and randomized audit studies [27, 32, 46] motivate the key-based comparison. We examine how its interpretation changes when only a public reference is available.

Check the cited passages before keeping more specific claims. The printed titles alone do not establish that [27] demonstrated shift, that [33, 37, 50] demonstrated watermark failure under Rust porting, or that [45] tested the proposed 70B+ scope. Drop those attributions unless directly supported. Keep 70B+ audited models as future work. Distinguish the Llama 70B translator from the 1.5B–7B audited models. Verify [22] against the actual derived Rust dataset and give the CodeSearchNet source revision in §3.2. The bibliography was assessed for claim alignment within the PDF, not externally authenticated.


---

## 4. Tables, Figures & Statistical Patches

### 1. Master Numbers & Propagation Audit Table

Each calculation in the third column is derived from the PDF. “Compatible” indicates that a rounding or count check passed. It does not certify the logs. T and F below abbreviate table and figure.

| Metric / Field | Current Printed Value (Page/Table) | Issue / Bound Check | Required Local Verification / Correction | All Dependent Locations to Propagate |
|---|---|---|---|---|
| Workload and key | pp. 2–4, §§2.2, 3.1, 60 tasks, 6 mini-repos, 29 A / 31 B | $3\times20=60$ and $29+31=60$. No per-repository counts. Seven equal lengths need a unit and tokenizer | `[VERIFY_FROM_LOG: unique IDs, repository by family, sign, equal-character and equal-token counts by tokenizer]` | Abstract, F1–2, §§2–3, T1–7, §7.2 |
| Survival, repairs | pp. 5–6, §4.1, T1 | $19+20+19=58$, $17+20+18=55$, $17+19+20=56$. Dividing by 60 yields 96.7%, 91.7%, 93.3%. Both anchored Claude rows sum to 60 | $60+61+60+85=266$ Bedrock calls. Relative to 240 initial items, there are 26 extra calls. $69-60=9$ extra local calls. Verify retries versus repairs and phase boundaries | pp. 1–2, §3.1, T1, §4.1, §8 |
| Scope of overlap | p. 1, F1, p. 4, §3.2, pp. 5–6, T1 | Cross-language module means 0.0007–0.0043. Python controls 0.0830 DeepSeek and 0.0262 Claude lie outside. Cross-language T1 SOBE means span 0.0007–0.0014, while 0.0021 belongs to Python | `[VERIFY_FROM_LOG: named artifact pair, exact-name denominator, parameter counts, tokenization, mean per ID, separate module/bare and phase]` | Abstract, F1, §§1, 2.1, 3.2, 4.1, 7.2, 8 |
| Main versus extra training | p. 4, §3.2, p. 7, T3 | $10+3+3+3=19$ fine-tuned, including $4+1+14=19$. Adding four bases gives 23. Two Phase-2 studies list one Claude Python and three Ax4 conditions. Their number of newly trained checkpoints is unresolved | `[VERIFY_FROM_LOG: unique model hashes, newly trained or reused Clean, key_id, train_seed, extra calls and run hours by phase]` | pp. 1–2, §§2.5, 3, 5.2, 6.1, 7.2, Data Availability |
| Time and passes | pp. 1–2, 4, §§1, 3, 3.3 | $10.83+5.51+0.48+0.65=17.47$ h. 23 Python scores, 8 target passes and 22 diagnostic passes can overlap in checkpoint usage | `[VERIFY_FROM_LOG: pass_id, input/output hashes, stage, UTC start/end, GPU time vs elapsed time, included Phase-2 work]` | §1, §§3–3.3, T5–7, artifact README |
| Background | p. 4, §3.2 | $4\times375=1,500$. Ax2 uses 386,507 tokens. Adding 500 dialogues gives 2,000 on Ax1/3/4, with 623,134 on Ax1/4 and 810,566 on Ax3 | Verify token totals before/after packing, whether per epoch, exposure fractions by run and document uniqueness. Do not assign 2,000 to Ax2 | Abstract, F2, §§3.2, 5.2, 7.2 |
| Generations | pp. 3, 5–6, §2.4, T2 | 13 rows, 12 SOBE and one Neutral. Seven rows with paired tests, six distinct suspect checkpoints. $13\times60\times32=24,960$ | Apply P0-3. Assert exactly 16 samples per order per SOBE task before labeling. One Neutral row has no AB/BA requirement | Abstract, §§1, 3, 4.2, F3, T2, §8 |
| Order and coverage | pp. 5–6, §4.2, F3, T2 | $(858+860)/1,920=89.48\%$, consistent with 89.5% if “valid” means A or B. $13.6/3.1=4.39$ and $16/5=3.2$. A mean minority rate of 3.1% does not show that every task has a dominant branch above 95% | Verify A+B versus common-pass counts and minority denominator. Report macro and pooled effects. Rebuild the $n=16$ mask once from the base and label the balanced subset | §§2.4, 4.2, F3, T2, T8 |
| Unconditional score lattice | p. 6, T2, paired rows, in order | $1,920\Delta D$ must be integral before rounding. Four-decimal rounding permits $\pm0.096$ count. The seven printed shifts are each compatible with one integer, respectively 43, 65, 31, 13, 62, −14 and 76 | `[VERIFY_FROM_LOG: sum of key-signed A-B count differences for each of the seven matched pairs]`. These are consistency targets, not imputed observations | §4.2, T2, F3 |
| Sampling projections | p. 5, §4.2, $d_z=0.1577,0.2062$ | From printed values $(3.6079/0.1577)^2\approx523.41$ and $(3.6079/0.2062)^2\approx306.15$. Ceilings 524 and 307 are compatible | Replace “unrounded” with “shown to four decimals.” Export full precision and label conditional projections at 0.01 | §§2.3, 4.2, T2 supplement |
| Shrinkage slope | pp. 3, 7, §§2.5, 5.2, T3 | Ax1 DeepSeek Python alias has 0.62, outside the stated instruct 0.65–0.93. The restricted range is compatible when that control is excluded | `[VERIFY_FROM_LOG: minima/maxima by language, control status, axis and mode before rounding]`. Print scope beside each range | §§2.5, 5.2, T3, T8 |
| Gray-box counts and joint decisions | pp. 6–7, §5.1, T3, p. 10, T8 | $14\times2=28$ per method. Oracle 9 nominal tests in 6 arms. Shrinkage 4 in 3 arms, comprising Bare twice, Ax3 Rust alias and Ax4 JS orig. Module-only both-positive 0, both-nonrejecting 11, discordant 2 | Reproduce the full family below. In §5.1 replace “$p\ge0.124$” for Ax1 JS Renamed with the actual orig/alias pair 0.3117/0.1236 | Abstract, §1, §§5–5.2, F4, T3, T8, §§7.2–8 |
| Four-axis descriptive means | p. 7, T3, bottom panel | JS Oracle orig $(0.00103+0.00407+0.00235+0.00471)/4=0.00304$. Rust Oracle alias $(0.00064+0.00342+0.00196+0.00353)/4=0.0023875$. Other printed mean cells are compatible with display rounding | Preserve equal axis weights and unrounded ranges. Never pool reused tasks as 240 independent observations | §5.1, T3 |
| Signed/unsigned SD | pp. 7–8, T3–4 | P0-1 gives an upper bound of 0.00976053 under sample SD. T4 caption 0.0099 violates it. Ax1 orig F4b has a separate label difference | Check all methods with the moment assertion below, including centering, no reused filters, full precision and common rounding | Abstract, §1, F4, T3–4, §§5.2, 7–8, T8 |
| Conditional budget ranges | pp. 6–8, §§5.1–5.2, T3 | Six nominally Oracle-positive arms have minimum-per-arm $N_{\rm Sh}$ of 337, 731, 1,893, 788, 336 and 609 in T3 order. Fixed orig spans 343–5,901, alias 336–5,146. Ax2 JS alias alone has 7,940 outside that subset | `[VERIFY_FROM_LOG: subset selection, per-mode unrounded signed SD, Oracle mean, ceiling and missing-value rules]`. These are conditional examples. Treat the minimum across modes as an optimistic lower estimate of required size | Abstract, §§1, 2.3, 5.1–5.2, T3, T8, §§7–8 |
| Attribution to drift | p. 7, §5.2, T3 | Ax3 alias $0.00509/0.00697\approx73.0\%$ and $0.00509/0.00705\approx72.2\%$. Ratios of means do not partition variance. Slopes differ | Apply the decomposition below and display both reference slopes. Replace “driving” with “similar in magnitude to” | F4, §5.2, T4, T8 |
| NLL basis and range | pp. 8–9, §6.1, T5 | Ax1 Rust Cross on Claude body gives $0.4053/1.145\approx35.4\%$, while its own Llama body gives $0.4410/1.0029\approx44.0\%$. JS maximum in visible T5 is 45.8%, prose says 45.9% | `[VERIFY_FROM_LOG: trained_body_id, matching Clean NLL, ratio of means vs mean of ratios, all 14 arms, unsigned reduction and rounding]`. Do not infer a full-set maximum from ten displayed rows | §§3.3, 6.1, T5, F5, §7.2 |
| Ratios near zero | pp. 8–9, §6.1, F5, T5 | $0.01544/0.00064=24.125$. Five-place rounding permits about 23.93–24.32, so the reported 23.9× can be compatible. $0.1072/0.1772\approx0.605$, so “halving” is inexact | Prefer paired absolute differences. Verify unrounded ratios only if the denominator CI excludes zero. Separate character and token scaffold shares | Abstract, §1, §6.1, F5, §§7–8 |
| Target masks | pp. 8–9, §6.1, T6 | $223+17=240=2\times2\times60$ branches attributed to generators. $44+56=100$ verified pairs across languages. $23+21=44$, $27+29=56$. Coverage 73.3% and 93.3%. Neither is 60 verified pairs | Reconcile 22 and 5 errors before counting excluded IDs. Use the per-arm minima in P0-5. Give the all-60 status of every excluded branch | Abstract, §§1, 3.1, 6.1, T6, §§7–8 |
| Clean decisions by scorer | pp. 8–10, T7, F6a | Among four alias Clean rows, three sum and three divergent-sum values are below 0.05, on the same three axes. Mean and divergent mean each have zero of four. Eight name-mode tests per metric is a separate denominator | `[VERIFY_FROM_LOG: orig and alias complete matrix, exact divergent index, LLR-specific slope, key trial count, numerator and CI]` | §§3.3, 6.2, T7–8, F6, §§7–8 |
| Cross-reference decisions | pp. 9–10, §6.2, F6b | $4^2-4=12$ mismatches per mode. Three nominal alias positives, one orig reported separately. $0.039\times12\approx0.468$, compatible with 0.465 after raw rounding | Export 12 cells per mode with SD ratio, $r$, raw/adjusted $p$, null hits. Specify whether 0.044 is an average over 12 cells. A single 400-trial series has increments 0.0025 | §6.2, F6b, T8, §§7.1–7.2 |
| Precision and key checks | pp. 3–4, §§2.5, 3.3, pp. 8–10, T7, §7.2 | A maximum 0.0173 exceeds a literal upper bound 0.017. The nine T7 alias mean rows agree at printed precision. Zero printed discrepancy does not certify equal arrays. The 2028 run changes 35/60 bits | `[VERIFY_FROM_LOG: spot-check count, max absolute margin drift, mean and p changes, exact array differences, Ax4 changed inputs and controls, independent seed streams]` | §§2.5, 3.2–3.3, 5.2, T7, §7.2 |


### 2. Table-by-Table Repair Specs

| Printed location | Keep in the 10-page paper | Add or change in the source table and archive |
|---|---|---|
| T1, p. 6, RQ1 | Per-arm attempts, final passes / 60, three family counts / 20, name hits and mean overlap | Add first-pass versus repaired success, exclusive final failure categories, actual trained count and release a per-ID transition table. Separate the Claude Python and 2028 arms. Label 0/60 as original function-name hits |
| T2, p. 6, RQ2 | Separate calibration rows from seven matched rows. Show language, name, matched comparator, usable completions, $\Delta D$, paired 95% CI, $d_z$, raw and adjusted $p$ | Publish both scores, order-specific rates, suspect-only results if recoverable, zero-valid share and per-function median [IQR]. Label each null-trial numerator and denominator. Do not count a Clean row as a detection test |
| T3, p. 7, RQ3 | Print two mode panels with the same row order, effect, paired CI and Holm marker. Label the 14 cross-language rows per mode. Separate Python and Clean | Replace max $d_z$ with per-mode values. Export all four methods across identical IDs, both slopes, unrounded means/SDs, exceedances and corrected values. Put budget projections in a separate file with their selection rule |
| T4, p. 8, RQ3 | Rust Module $d=4$, orig and alias, unsigned SDs, signed SDs and corresponding ratios | Distinguish the suspect SD panel from the Clean random-key panel. Give $k/K$ and Wilson intervals. Keep 2028 in a separately labeled panel. Remove the 0.0099 example pending P0-1 |
| T5, p. 9, RQ4 | State which body was trained, clean baseline, signed $\Delta$NLL, positive percentage reduction and paired Python effect | Give each axis's NLL unit and aggregation weights. Include the four omitted cross-language rows or identify the exclusion rule. The primary grid suggests Ax1 JS No-Rename, Rust Module $d=1,2$ and Adaptive. Confirm from IDs |
| T6, p. 9, RQ4 | Verified number / 60, both name modes, point estimates, uncertainty, and same-ID Python comparator | Put unverified-input sensitivity in a visibly separate panel. Give scoreability, fallback content, failure reason, and exclusions by arm, family and sign. Distinguish JS Renamed, Rust Module, Rust Cross and Bare |
| T7, p. 9, RQ4 | Keep clean controls plus one illustrative suspect with mean and sum side by side, both with signed effects | Supply all evaluated cells, orig as well as alias. Label which of 18 non-Python fine-tunes were actually scored versus displayed, plus four base references. Identify missing results. Label single-key flags as nominal |
| T8, p. 10, §§7–8 | Organize by what the auditor can access | Replace P1 with “Report order effects and usable coverage.” P2 with “Show uncertainty for the intended budget.” P3 with “Document the reference and test alternatives.” P4 with “Check length and clean behavior for each score.” Query row with “Fix the query in advance or adjust across modes.” |

**Reproducible consistency test for Tables 3–4.** Add this pure-Python check to the local table build after mapping the actual log fields. Each record must be one unique canary in a single frozen configuration. Supply unrounded A-minus-B margins for S, C and B. Table 4 must use the returned unsigned SDs before formatting. The equality test is sensitive to sign, mask and unit inconsistencies only when compared with the actual exported outputs. It cannot validate a wrong upstream score by itself.

```python
from math import ceil, fsum, isclose, sqrt, isfinite
from statistics import fmean, stdev

def moment_audit(rows, expected_ids, exported):
    # exported maps (method, field) to the unrounded production value.
    rows = sorted(rows, key=lambda r: r["canary_id"])
    ids = [r["canary_id"] for r in rows]
    assert len(ids) == len(set(ids)) == 60 and set(ids) == set(expected_ids)
    sign = [r["sign"] for r in rows]
    assert all(x in (-1, 1) for x in sign)
    S, C, B = ([r[k] for r in rows] for k in ("u_S", "u_C", "u_B"))
    assert all(isfinite(v) for v in S + C + B)
    denom = fsum(b*b for b in B)
    beta = fsum(b*s for b, s in zip(B, S))/denom if denom else 0.0
    raw = {"Or": [s-c for s, c in zip(S, C)],
           "Sh": [s-beta*b for s, b in zip(S, B)]}
    signed = {k: [z*v for z, v in zip(sign, u)] for k, u in raw.items()}
    anchor = fmean(signed["Or"])
    result = {}
    for k, u in raw.items():
        d = signed[k]
        n = len(d)
        mu, su, sd = fmean(d), stdev(u), stdev(d)
        second_u = (n-1)*su**2 + n*fmean(u)**2
        second_d = (n-1)*sd**2 + n*mu**2
        assert isclose(second_u, second_d, rel_tol=1e-10, abs_tol=1e-14)
        fields = dict(mean_signed=mu, sd_signed=sd, sd_unsigned=su)
        for name, value in fields.items():
            assert isclose(value, exported[k, name],
                           rel_tol=1e-9, abs_tol=1e-12), (k, name)
        budget = ceil((3.6079*sd/anchor)**2) if anchor > 0 and sd > 0 else None
        assert budget == exported[k, "N90"], (k, "N90")
        result[k] = dict(**fields, N90=budget)
    return beta, result
```

For the paper's Oracle-anchored calculation, use $N_{m}=\lceil (3.6079 s_{d,m}/\bar d_{\rm Or})^2\rceil$ separately for each mode and $m$ in Oracle or Shrinkage, with a positive Oracle mean. This holds the assumed signal constant and changes only dispersion. It does not estimate power at the observed Shrinkage mean. Recompute intervals over the whole paired procedure and disclose the fraction of resamples with a nonpositive anchor. Do not discard those replicates to manufacture a finite upper bound.

Use the original constant if the production script evaluates full normal quantiles. Compare integers before replacing large values with `>10,000`. Report nonpositive anchors and degenerate SDs separately. A very large estimate alone cannot determine whether a confidence interval includes zero.

**Analysis instructions for §§2.3, 4.2, 5 and 6.**

1. **Define the score and population.** With $a_i,b_i$ counts out of 32, publish $\mathrm{coverage}_i=(a_i+b_i)/32$ and give the actual minority definition. A proposed valid-only rate is $\min(a_i,b_i)/(a_i+b_i)$ when positive coverage exists. Flag undefined rates. Preserve the zero rule in §2.4 for the conditional alignment score and report the number of such cases. Use $d_z=\overline{\Delta D}/s_{\Delta D}$ for paired changes. Report score units, signs, ties and zero-variance handling. Do not treat samples, repeated prompts, test cases or repeated exposures as independent canaries.
2. **Separate inference over keys from uncertainty over tasks.** For Eq. (1), use 50,000 random sign vectors under the verified design with the observed threshold included through the plus-one rule. Reuse the same sign per ID across comparisons sharing a key. Neither marginal validity nor Holm requires Gaussian effects or independent outcomes across arms. Dependence from shared training still limits inference to other runs. Preserve the 10,000-draw diagnostic engine separately. Its smallest plus-one value is $1/10,001\approx0.00009999$ if the same convention was used. Report exceedance counts and the test statistic. An unsigned NLL reduction is not a key-alignment randomization statistic.
3. **State the families and rerun corrections.** Sort the 28 unrounded values per primary method. Holm compares $p_{(j)}$ against $0.05/(29-j)$ until the first failure. The first five printed Oracle values are 0.0001, 0.0002, 0.0003, 0.0007, 0.0019. Rank five passes $0.05/24$, rank six 0.0051 exceeds $0.05/23$. They represent Ax1 Bare twice, Ax4 JS twice and Ax4 Rust alias once. BH reaches rank eight ($0.0127<8\times0.05/28$), with no higher passing rank. For Shrinkage the smallest is 0.0322, giving a first Holm value of 0.9016. BH's minimum from rounded inputs is about 0.2811. Do not overwrite the published 0.2810 from rounded inputs. Use Holm as the primary control under dependence. State BH assumptions or label BH a sensitivity analysis. If the two methods form a single search, the 56 displayed values yield four Holm rejections as a **reviewer-derived sensitivity**, pending replay.
4. **Keep secondary searches visible.** Include both RQ2 endpoints across seven pairs in one 14-test family if either could count as success. Log extra searches among subsets, family-specific effects, the second key, alternative scores and alternative references. In T6, for a search across four verified suspect arms and two modes, $8\times0.0455=0.364$ at the first Holm step for Oracle. No verified target Oracle result then survives. Mark this as a proposed sensitivity. For the matched Python controls give both modes and a separately justified control family. Do not retrospectively designate a favorable endpoint as primary.
5. **Show uncertainty and practical meaning.** For a descriptive function-sampling sensitivity, draw 10,000 paired bootstrap replicates, sampling 20 IDs with replacement within each family for the 60-task set, retaining all methods and modes of an ID together. For verification subsets retain their actual family counts. Refit the slope in every replicate. Report percentile 2.5th and 97.5th limits, median [IQR] and sign stability. Separately omit each mini-repository in turn and show six estimates, plus leave-one-family-out ranges. These analyses condition on the trained checkpoints. With only six repositories, avoid a precise population claim from cluster asymptotics. Give independent-seed variation separately if available.
6. **Quantify an informative negative result.** Choose a smallest useful change $\delta$ in the measured outcome with an independent justification tied to a real decision. For a prechosen directional endpoint report whether a valid one-sided upper bound lies below $\delta$. To claim equivalence to zero require both one-sided tests to reject outside $[-\delta,\delta]$ at the declared level, with multiplicity handled. If no justified $\delta$ exists, give the interval and a plain statement of which positive effects it permits. A conditional normal planning illustration at $N=60$ is $3.6079/\sqrt{60}\approx0.466$ standardized units for 90% power at one-sided 0.01. It is neither achieved power nor an equivalence margin.
7. **Check calibration at two levels.** For fixed data record the observed-key decision separately from $k/K$ on fresh null signs with a 95% Wilson interval. For illustration, $20/400=0.050$ gives approximately [0.033, 0.076]. Reconcile the Rust restricted checks at 400, 2,000 and 10,000 draws, disclose stopping and whether trials are nested. Randomly re-signing existing scores cannot estimate power under training on new keys. Report negative Clean shifts with two-sided intervals. Large one-sided $p$-values can coexist with substantial negative drift.
8. **Test the proposed mechanisms.** For the same method, mode and task, Eq. (2) gives $u_{\rm Sh}-u_{\rm Or}=(u_C-\hat\beta_C u_B)+(\hat\beta_C-\hat\beta_S)u_B$. Release both terms. If attributing variance, include their covariance and covariance with Oracle. For the paired $t$ statistics on p. 8 give paired units, degrees of freedom, tails and all comparisons. For example, $t=2.78$ with 59 df gives two-sided $p\approx0.0073$, compatible with the display. Inspect influential differences and use a paired robust sensitivity. Report matched rank-biserial effects with a zero/tie rule if retained. Do not substitute a two-independent-sample effect size for within-task comparisons.
9. **Explain the diagnostic statistics.** In §6.1 a statistic above 16 cannot be the standardized raw sign-flip sum $\sum x_i/\sqrt{\sum x_i^2}$ since its absolute value is bounded by $\sqrt{60}\approx7.75$. Identify the actual statistic and denominator or remove the $z$ labels. In §6.2 specify the boundary token. With identical prompts and identical prefix tokens, subtracting only the shared log-probability prefix leaves the full summed A-minus-B margin unchanged. Excluding the first differing token too, as “strictly after” suggests, changes the score. Test both on one saved trace and document EOS, masks, unequal lengths, identical sequences and empty suffixes. For the length analysis report the paired mask size per tokenizer, fit and refit rules, signs, correlations and uncertainty.

### 3. Figure-by-Figure Repair Specs

| Figure | Exact repair | Replacement caption or lead sentence |
|---|---|---|
| F1, p. 1, lines 65–90 | Reduce to the two branch rules and a discriminating input. Label the excerpt as authored. For a proposed test use `["b","a"]` and $k=1$ after confirming against the harness. Keep full source in the artifact | “For equal counts, lexicographic and first-appearance rules return different tokens. The illustrated Rust translation retains the selected rule after function renaming.” |
| F2, p. 3, lines 233–241 | Draw separate arrows for released examples, optional tests, held-back checks if any, and owner-only key. Label $B$, $C$, $S$ and the actual inputs to each contrast. Give Ax2 its code-only branch | “The owner can sample a suspect or score it against a public base. The study also constructs an experimental background-only control.” |
| F3, p. 6, lines 590–604 | Replace means-only panel with a paired task plot or ECDF for minority rate, showing zero-valid tasks. Move the order note away from the bars. In panel b label JS-only coverage or include Python. Separate $n=16$ rows from $n=60$. Mark zero and the CI method | “Order-balanced prompting increased observed minority coverage. Points show suspect-minus-clean conditional differences with paired task intervals.” |
| F4, p. 7, lines 697–714 | Label panel a “alias view, nine displayed arms.” Flag missing arms, remove unsupported registration wording and define stars or drop them. In b regenerate all orig labels from T4, including Ax1. Show raw-base ratios separately | “Signed Python effects by reference and unsigned residual dispersion for Rust Module at four repeats. Panel a uses aliases and panel b uses original names.” |
| F5, p. 9, lines 929–943 | Use aligned panels with separate axes for NLL change and signed Python margins. Do not connect Bare to the module dose series. Replace selected $z$ points with explicit orig/alias estimates. Remove the universal 1.65 line unless the plotted statistic supports it | “Body and test likelihood changes differ across training conditions. Both name modes are shown for the corresponding Python alignment effects.” |
| F6, p. 10, lines 1045–1057 | Use raw $p$ on a labeled log axis or define $-\log_{10}p$ and its 1.301 threshold. Clean up stacked labels. Distinguish diagonal cells without color alone. Show raw and adjusted decisions in a companion matrix | “Clean-model decisions for the observed key under four aggregation rules and 12 off-diagonal reference choices. Random-key frequencies are reported separately.” |

### 4. Reproducible Empirical Dataset & Run Manifest Template

Use one row per stage and condition. Keep the links between stages in a machine-readable ledger. Counts below are printed or derived design totals. Blank evidence is explicitly marked.

| Stage and printed source | Raw / attempted | Retained / used | Unique projects or subjects | Split, repetitions and decisions to log |
|---|---|---|---|---|
| Authored functions, pp. 2–4 | 60 dual-convention tasks | 60 Python checks and 60 Rust stub checks | 6 authored mini-repos, 20 functions per family | `[VERIFY_FROM_LOG: task-to-repo map, common vs discriminating tests, development reuse, key assignments]` |
| Gate 1, pp. 5–6 | 4 × 60 translations, 60 local Python rewrites | 60, 60, 58, 55 and 56 survivors in T1 order | Same 60 IDs repeated | `[VERIFY_FROM_LOG: first pass, repairs, final status, artifact injected, actual repeats]` |
| Code background, p. 4 | `[VERIFY_FROM_LOG: scanned counts per source and split]` | 375 each Python, JS, Go, Rust | `[VERIFY_FROM_LOG: unique repositories, unknown IDs, duplicate clusters]` | Cached training corpus. Record length filter, ordering, exclusions, hashes and licenses |
| Dialogues, p. 4 | `[VERIFY_FROM_LOG: eligible and scanned records]` | 500 on Ax1/3/4, none on Ax2 | `[VERIFY_FROM_LOG: shared sources and missing provenance]` | Background training only. Record prompt/answer duplicates and code overlap |
| Primary fine-tuning, p. 4 | 4 bases | 10 / 3 / 3 / 3 fine-tunes | 19 primary trained checkpoints | Key 2027, repeats 0/1/2/4 by arm. `[VERIFY_FROM_LOG: training RNGs, actual tokens, steps, loss and checkpoint hashes]` |
| Phase 2, pp. 4, 8 | Claude Python plus Ax4 Clean/JS/Rust | `[VERIFY_FROM_LOG: new vs reused checkpoints]` | Same tasks, key 2028 on Ax4 | Report additional hours, changed inputs, key distance 35/60, and any reused Clean |
| Sampling, pp. 3, 5–6 | 13 × 60 × 32 | 24,960 outputs including failures | 60 task IDs, seven matched comparisons | Report outcome counts by order, name, language and checkpoint, plus any regenerated outputs |
| Target scoring, pp. 4, 8–9 | 240 branch slots | 44 Rust and 56 JS pairs verified | Overlap in IDs across languages `[VERIFY_FROM_LOG: intersection]` | Log generator, attempt, A/B status, scoring mask and invalid-pair treatment |
| Diagnostics, pp. 4, 9 | 23 primary Python, 8 target, 22 diagnostic passes reported | T5 displays 10 suspect rows, T7 displays 9 fine-tuned rows | `[VERIFY_FROM_LOG: run-to-checkpoint join by diagnostic]` | Record each diagnostic's inclusion rule, resolution, scorer and null draws |
| Adjudication, pp. 3–5 | Execution described, human sample unspecified | `[AUTHOR_TO_CONFIRM: overrides, raters and number reviewed, or none]` | No participant sample described | List sampling and adjudication only if applicable |

**Suggested join keys.** These are proposed exports, not assertions about files in the repository.

```text
tasks       canary_id, repo_id, family, test_set_id, impl_A_hash, impl_B_hash
keys        key_id, canary_id, sign, assignment_rule, key_rng_id
transforms  artifact_id, canary_id, key_id, arm, language, generator_rev, attempt, parent_id, status, final_hash
background  doc_id, source_rev, split, repo_id, license, normalized_hash, duplicate_group, filter_outcome
training    run_id, phase, axis, arm, base_rev, tokenizer_rev, bg_hash, key_id, train_seed, shuffle_seed, checkpoint_hash
exposure    run_id, artifact_id, canary_id, repeats, body_tokens, test_tokens, other_tokens, retained_tokens
generation  suite_id, run_id, canary_id, query_mode, order, sample_index, prompt_hash, response_hash, parser_status, label
scores      run_id, reference_id, canary_id, query_language, mode, rule, mask_id, len_A, len_B, lp_A, lp_B, precision
tests       test_id, family_id, input_hash, mask_id, statistic, tail, R, exceedances, rng_id, p_raw, p_holm, q_BH
```

Enforce uniqueness at the declared grain, keep failed attempts and raw responses where authorized, and save the exact ID set used in every test. A one-to-many join that inflates a 60-function score vector should fail the build.


---

## 5. Mandatory EASE / Empirical Policy Drafts

The [RENE submission instructions](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results) govern formatting, double-anonymous review and AI disclosure. The [SIGSOFT open-science guidance](https://github.com/acmsigsoft/open-science-policies/blob/master/sigsoft-open-science-policies.md) supports keeping Data Availability after the conclusion and distinguishing review access from long-term preservation. In the TeX drafts, replace every bracketed comment with confirmed prose as appropriate. The following headings are editorial proposals. The track does not prescribe every heading used in this guide.

### 1. Drop-In `\section{Threats to Validity}`

Replace p. 10, §7.2. Use `\subsection{Threats to Validity}` if retaining the current hierarchy. Move the current §7.3 before these paragraphs or retain it as related work within the discussion.

```latex
\section{Threats to Validity}

\paragraph{Construct validity.}
Our tests distinguish two specified behaviors on short functions.
Passing them does not establish utility on a complete repository.
Parameter names largely survived renaming. On Axis~1, JavaScript
training also reduced Rust body NLL, so shared names and templates
may contribute to likelihood changes. We report trained-body NLL,
test NLL and key-aligned preferences separately. The verified
target analysis covers 44 Rust and 56 JavaScript pairs. Failed
branches can change which tasks contribute to each comparison.

\paragraph{Internal validity.}
The translation conditions differ in test visibility, repair
opportunities and generated scaffolding. The Axis~1 Rust Bare
and Module conditions also differ in token exposure. Comparing
them cannot isolate the effect of tests. The additional Claude
Python control checks sensitivity to the rewriting model.
With the 2027 key, selected branches were shorter on average
under both Python tokenizers. Length-restricted analyses change
the sample, and negative Rust clean shifts persisted. Equal
prompt-order allocation also permits unequal validity by order.

\paragraph{External validity.}
The benchmark consists of 60 authored tasks in six mini-repositories.
The background corpus supplies training context rather than
independent evaluation projects. We studied continual fine-tuning
on four configurations spanning two model families. Axis~2 used
code alone. JavaScript sampling covered selected conditions on
Axes~1 and~4, Python sampling covered the Axis~1 Python control,
and target-language scoring was confined to Axis~1. We have no
Rust sampling evidence or production-scale pretraining estimate.

\paragraph{Conclusion validity.}
Tasks, controls and the primary key recur across conditions.
We describe the four axes separately and report both query modes
with multiplicity adjustments. The second key covers Axis~4
only. Random-key checks condition on the available scores, while
variation across retraining runs remains weakly characterized.
A non-rejection leaves a range of effects compatible with the
observations. Planning estimates assume stable effects and
dispersion as the number of tasks changes.
```

### 2. Drop-In `\section*{Data Availability}`

Replace p. 10, lines 1150–1154. Retain the review URL only after checking it from a logged-out session. Fill the bracketed fields with the actual inventory and remove any unverified item. Keep this section within page 10.

```latex
\section*{Data Availability}
Reviewers can access the
\href{https://anonymous.4open.science/r/paper_artifacts-240D/}{anonymous
replication package}.
The package contains the test harnesses, prompts, scoring logs,
dependency lockfile, checksums and
\texttt{reproduce\_paper\_tables.py}.
% [AUTHOR_TO_CONFIRM: list the included raw and processed responses,
% per-function scores, manifests, analysis scripts or notebooks,
% figure builders, and offline replay command.]
We omit model weights because of their size.
% [AUTHOR_TO_CONFIRM: specify the available checkpoint reconstruction
% instructions, data access conditions, nonredistributable files,
% reasons and substitutes.]
% [AUTHOR_TO_CONFIRM: give the anonymous snapshot identifier and
% long-term preservation plan.]
```

**Two replay paths.** For pp. 4–5 and 10, provide a CPU-only path that validates checksums, parses frozen outputs, rebuilds the scoring matrix and reproduces tables and plots without cloud credentials. Separately document the GPU and provider-dependent steps, pinned revisions, runtime, expected variation and approximate cost if known. Preserve requests and outputs where permitted. For restricted items supply identifiers, acquisition and filtering scripts, hashes and sufficient non-sensitive summaries. A mutable review URL does not establish preservation. Archive the authorized release in a persistent repository when compatible with anonymity. Do not promise deterministic regeneration from two seed numbers.

### 3. Drop-In Ethics / Human Subjects Note

Place near the disclosure on pp. 4–5 or before the conclusion on p. 10. No participant recruitment or individual-level study is described. Confirm the actual institutional determination before making any statement about approval, exemption or consent.

```latex
\paragraph{Ethics and data governance.}
The study evaluates code transformations and model outputs.
% [AUTHOR_TO_CONFIRM: state whether any people were recruited or
% individual-level data were analyzed, and report the applicable
% institutional determination and consent procedure if relevant.]
% [AUTHOR_TO_CONFIRM: identify what was sent to hosted models,
% which licenses and access terms apply, and how personal data,
% credentials and identifying paths were handled.]
Generated programs were evaluated in an isolated environment.
% [AUTHOR_TO_CONFIRM: specify execution limits and network policy.]
The findings describe experimental training conditions and do
not determine the provenance of any deployed model.
```

**AI assistance, pp. 4–5, lines 458–466.** Keep the existing visible disclosure and separate experimental models from assistance in preparation. If any of the proposed prose or verification code is incorporated, update the scope truthfully. Replace the blanket claim of checking every result with the exact checks completed. The [RENE AI-generated content section](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results) refers authors to ACM policy.

```latex
\paragraph{Generative AI usage.}
We used generative coding assistants to draft and refactor
experimental scripts, statistical checks and LaTeX formatting.
% [AUTHOR_TO_CONFIRM: identify the tools, additional analysis or
% manuscript drafting assistance actually used, and the affected
% sections or files.]
The models used as experimental subjects and translation tools
are described in the experimental setup.
% [AUTHOR_TO_CONFIRM: specify the human review and verification
% actually completed.]
The authors take responsibility for the submitted work.
```

### 4. Double-Blind Anonymity Scrub Table

No direct author name, personal email, affiliation or author-linked repository was evident in the PDF. Items marked for verification are potential exposures. The review archive itself was outside the attachment scope.

| Location | Observed value or risk | Exact replacement or action |
|---|---|---|
| p. 1, line 5, running heads pp. 2–12 | “Anonymous Author(s)” and “Anon.” | Keep automatic anonymous output. Remove any manual identifying short-author override |
| pp. 2–12, conference header | “EASE ’27, 2027, Anonymous” differs from the event metadata requested by RENE. The venue city is public | Use the preamble below. Check both odd and even pages and the PDF title after compilation |
| p. 4, lines 373–376, 396–398, 423–427 | Six mini-repository names, model revision prefixes and third-party dataset handles including `ammarnasr/the-stack-rust-clean` | Preserve third-party attribution. If internal repository names lead to author accounts, map them consistently to `repo-01` through `repo-06` in the review release |
| p. 10, lines 1150–1154 | The wrapped link yields two URI annotations with the same target | Use the single labeled link in the Data Availability draft after a logged-out check. If needed, replace its first argument with `[AUTHOR_TO_CONFIRM: anonymous review URL]` after resolving the marker |
| pp. 11–12, references [1]–[55] | Scholarly names and DOI links are expected. Authorship of any self-citation is unknown | Keep normal third-person citations. Replace any author-identifying “our prior work” with “prior work” plus its ordinary citation |
| PDF Info, XMP, URLs and embedded files | Info shows no named author. XMP creator is `Anonymous Author(s)`, source `main.tex`, creator tool `acmart` v2.03. No embedded files. Build timestamps and UUIDs do not establish identity | Preserve anonymous creator, generic source and valid bibliographic metadata. If a rebuild restores an author field, use `\hypersetup{pdfauthor={Anonymous Author(s)}}` and recheck XMP independently |
| Linked package, p. 10, pending verification | Git history, notebooks, paths, provider requests, storage endpoints and logs may contain identifying values | Export a clean snapshot. Replace personal home-path prefixes with `/workspace/`, author-owned remote links with the anonymous URL, and account identifiers with `[REDACTED]`. Remove credentials entirely. Regenerate checksums after redaction |

Check the TeX source against the [official RENE template instructions](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results). The PDF is two-column with review lines and letter pages. Those observations cannot verify the literal class options, margin overrides or bibliography settings. Use the public event details even during anonymous review.

```latex
\documentclass[sigconf,review,anonymous]{acmart}
\acmConference[EASE 2027]
  {The 31st International Conference on Evaluation and Assessment in Software Engineering}
  {15--18 June, 2027}
  {Hanoi, Vietnam}
```

---

<a id="6-scope-trade-off-matrix"></a>

## 6. Scope Trade-Off Matrix (New Empirical Work vs. Narrowing Claims)

Option A describes prospective work or clearly labeled reanalysis. Proposed counts and designs below are planning choices. Option B assumes no new model runs and still requires reconciling the printed evidence.

| Broader Claim Currently in Paper | Option A: Run Targeted New Experiment / Analysis (Exact Spec) | Option B: Keep Zero New Runs & Narrow Claim (Drop-In Wording) | Recommendation |
|---|---|---|---|
| Complete lexical removal and software utility, pp. 1, 5, 10 | On all 60 IDs compare name-only, normalized token retrieval and held-out behavioral tests. Rank each true source against the other 59, with a fixed tie rule. Report top-1 and paired task intervals. For project claims repeat on independently sampled repositories | “Original function names disappeared from the sanitized artifacts. The specified behavioral tests still passed for 55–60 functions per translation condition.” | B for submission |
| Auditing with API access, pp. 2–6 | Recompute suspect-only scores from saved classifications before any new generation. Use only original names available to the owner. Report coverage and compare the same tasks with and without Clean. If classifications are unavailable, regenerate both orders with the archived settings | “The reported sampling comparisons require a matched clean model.” | A from logs |
| Order bias removed, pp. 5–6, 10 | Compute per-ID AB-minus-BA rates, validity gaps and equal-order estimates with paired intervals. To demonstrate negligible residual order sensitivity, validate against an independently justified tolerance on held-out prompts | “We allocated 16 draws to each order. The pooled valid-output A rates differed by about 9.5 percentage points.” | A from logs, B for interpretation |
| Public-reference inferiority, pp. 5–8 | On all 14 arms and both modes compare Standalone, Naive, Shrinkage and Oracle on identical score arrays. Report paired differences, signed SDs, intervals and correction across the declared contrasts | “The two reference families produced different adjusted rejection counts on these runs.” | A from logs |
| Detection requires at least 340 canaries, pp. 7–10 | Define a detection target and false-positive tolerance first. Use independent task sets at planned sizes, for example 60, 180 and 360. Hold exposure fraction, language and update budget fixed, use matched null controls, and estimate rejection rates with binomial intervals over independent runs. Validate larger claims separately | “Projected budgets depend on the selected effect, reference and query. We evaluated 60 functions.” | B. Remove the threshold |
| Test scaffolding causes attenuation, pp. 8–9 | On Ax1 Rust, compare body only, body plus original tests and body plus length-matched unrelated tests. Match body repetitions, sequence position, background, total token slots and steps using masked padding where needed. Pair keys and seeds. Compare body/test NLL and signed Python margins with adjusted paired contrasts | “The body-only and module conditions differed in exposure and in both likelihood and alignment.” | B unless pursuing a causal paper |
| Translation isolates a language effect, pp. 4, 8, 10 | Use the same translator, task, branch, matched repair policy and token budget across Python rewrite, JS and Rust. Include no-rename and alias conditions. Block on task and key. Estimate the language-by-name contrast with paired intervals | “The Python comparison changed with the rewriting model, and the cross-language contrasts include other transformation differences.” | B |
| Native scoring offers no benefit, pp. 8–10 | Within each verified set compare native and Python margins for the same ID, arm, sign and query. Report standardized effects within tokenizer and fixed-rule decisions. Repair missing pairs with both sides blinded to the key before re-evaluation | “On the verified pairs, evidence varied by arm and query. Rust Bare crossed 0.05 only with original names.” | A for matched-ID analysis |
| Filtering removes length bias, pp. 8–10 | Predefine a sensitivity grid of 0, 2, 4, 8 tokens and unrestricted. For each mask report retained count, full versus refitted slope, signed length, both tails of Clean drift and null frequencies. Replay the same signs across masks | “Restriction changed the clean results and the included functions. Negative Rust drift remained.” | A from logs |
| Proxy references are unusable, pp. 9–10 | Repeat all 12 proxy and four matched cells per mode on the same canonical inputs. Report dispersion ratios with paired intervals, correction across proxies and whether cell selection changes the decision | “Proxy references increased residual dispersion in the reported comparisons. The observed-key flags did not survive Holm adjustment.” | B |
| Replication establishes generality or excludes LoRA effects, pp. 4, 8, 10 | On one fixed model and dataset, cross LoRA versus full FT with matched updates. For a pilot use at least three independent keys crossed with three training seeds and matched clean runs. Show all seed-level results. Size a confirmatory study by desired precision, accounting for shared keys and controls | “A second key gave a similar qualitative pattern on Axis 4. Model size, family, background and adaptation method were not independently varied.” | B |
| Calibrated false-positive rate in deployment, pp. 5, 8–10 | Evaluate the frozen full decision procedure on independently trained negative controls, including all permitted mode searches. Publish false decisions per independent run and an interval. Keep fixed-model re-signing separate | “Random-key checks describe the available score arrays. They do not measure false alarms across future training runs.” | B |

---

<a id="7-execution-checklist"></a>

## 7. Execution Checklist (Dependency-Ordered)

### Phase 1 · Local Data, Dedup & Statistical Audit (Before Editing Prose)

- [ ] **Freeze and identify inputs** (pp. 3–4, §§2.2–3.3). Accept when every row links to a versioned artifact, key, model, prompt and score mask, and the same frozen inputs rebuild the same summary.
- [ ] **Resolve assignment and access** (pp. 2–4, Fig. 2, Eqs. (1)–(2)). Accept when the sign generator, constraints and release boundary are documented, and no unaccounted key-dependent input enters a reported null test.
- [ ] **Reconcile datasets and compute** (pp. 4–6, §§3–4.1, T1). Accept when all 60 IDs per arm have final status and actual exposure, duplicate counts and unknown project IDs are disclosed, and the two extra studies have separate call, checkpoint and compute totals.
- [ ] **Reconcile Ax4 moments first** (pp. 7–8, T3–4). Accept when every Rust mode passes the same-vector test, the source of the 0.0099 conflict is documented, and chart labels match the rounded export. Remove unrecoverable estimates.
- [ ] **Rebuild the sampling ledger** (pp. 3, 5–6, T2, F3). Accept when there are 24,960 classified attempts or a documented reconciliation, 13 configuration roles, seven matched comparisons and explicit owner-only coverage or a narrowed claim.
- [ ] **Rebuild diagnostics** (pp. 8–10, T5–7, F5–6). Accept when trained-body denominators, verified masks, branch-error counts, suffix rules, precision checks, null trial counts and statistic definitions reproduce the displayed cells.
- [ ] **Run all statistical checks** (pp. 3–10, §§2.3–7.2). Accept when every inferential claim has a named family, estimand, unit, raw count, interval or uncertainty assessment, and adjusted decision where appropriate. Investigate any difference from the rounded-input checks.

### Phase 2 · Study Design, Threats to Validity & Claim Patches

- [ ] **Reframe the paper** (pp. 1–2, §§1–2.1). Accept when a reader can identify the owner's observable inputs, the expected signal and the three separate outcomes without looking at a table.
- [ ] **Patch §§2–3** (pp. 2–5). Accept when another group can reconstruct sampling, parser categories, scoring precision, key assignment, prompt provenance, repair conditions and actual training exposure.
- [ ] **Replace RQ answers and visuals** (pp. 5–10, T1–8, F1–6). Accept when every numerical takeaway maps to a specific row, mode, language, denominator and adjustment status. Any subset selection is visible.
- [ ] **Replace unsupported mechanisms and guarantees** (pp. 1–2, 7–10). Accept when the text distinguishes test survival, likelihood, alignment, practical effect and detection probability. Keep only claims justified by completed work in §6.
- [ ] **Integrate validity, ethics and disclosure drafts** (pp. 4–5, 10–12). Accept when the four threats have concrete residual limitations, all human and AI contributions are accurate, and cited papers support each retained claim.

### Phase 3 · EASE Format, Replication Package & Pre-Submission Gate

- [ ] **Compile with the RENE preamble** (pp. 1–12). Accept when class options, event text, anonymous author block and two-column review layout are confirmed. Main material ends by p. 10. At most two additional pages contain only references. Recheck the smallest tables and Figs. 3–6 at normal zoom.
- [ ] **Check anonymity and archive access** (p. 10, Data Availability and PDF metadata). Accept when the review snapshot opens without credentials, links and file metadata have been checked, sensitive records are handled, and reviewed files match the checksum inventory.
- [ ] **Replay from a fresh environment** (pp. 4, 10). Accept when frozen permitted outputs rebuild the paper offline, any exceptions are documented, and optional provider-dependent reruns are clearly separated.
- [ ] **Eliminate stale values** (all pages). Accept when all claims and captions match one versioned export, and searches for `VERIFY_FROM_LOG`, `AUTHOR_TO_CONFIRM`, `??`, unsupported “pre-registered,” “0/13 ... agree,” “all 13 ... tests,” and the old 340 rule return no unresolved text in the submission.
- [ ] **Release decision** (RQ1–RQ4). If the sign law or comparison inputs cannot be recovered, withdraw the affected inference. If only projected budgets cannot be recovered, delete those estimates and retain verified effects. Re-run the page and anonymity checks on the final submission PDF.

**Target Central Claim After All Phase 1–2 Fixes.** Across four translation conditions, 55 to 60 of the 60 authored functions retained their assigned behavior. In the Python scoring analysis, five of 28 matched-clean tests across three training arms survived Holm adjustment, while none of the 28 public-base tests did. These results show why a repository owner needs to distinguish a convention that survives translation from evidence that can be recovered with the reference model available to the audit.

