# EASE Revision & Patch Guide: Memorized, Not Auditable

*Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code*

**Current EASE Readiness · Estimated Score 2.5/5 · Needs P0 Reconciliation.**

Most ports preserved the tested behavior, yet the number of detectable Python preferences varied with the reference model, and some scores also flagged Clean checkpoints. The main numerical blocker is a conflict between the Axis 4 alias dispersions and the power calculation in Tables 3–4. A narrower RENE paper is feasible from preserved outputs if the authors can reconcile the score vectors and document key independence, while claims about a universal detection limit or a causal mechanism require new evidence.

[1. Triage Scorecard](#1-triage-scorecard) · [2. Priority-0 Fatal Fixes](#2-priority-0-fatal-fixes) · [3. Section-by-Section Rewrite Plan](#3-section-by-section-rewrite-plan) · [4. Tables, Figures & Statistical Patches](#4-tables-figures--statistical-patches) · [5. Mandatory EASE / Empirical Policy Drafts](#5-mandatory-ease--empirical-policy-drafts) · [6. Scope Trade-Off Matrix](#6-scope-trade-off-matrix) · [7. Execution Checklist](#7-execution-checklist)

**Audit Scope.** `main(1).pdf`, anonymous, printed pp. 1–12. This is an authored benchmark with controlled computational experiments, repeated measurements and exploratory diagnostics. It uses mined code as training background. No survey, participant experiment, systematic review or independent replication is described. The track is **EASE 2027 Reproducibility and Negative Results (RENE)**, p. 2, §1, line 134. Main material including Data Availability occupies pp. 1–10 of 10 permitted. References [1]–[55] occupy pp. 11–12 of two references-only pages permitted. There is no appendix or numbered algorithm. `EASE.md` supplies the review instructions. No manuscript source, scripts, data, logs, model outputs or dated registration were attached. The p. 10 repository was not inspected. This audit checks the manuscript and arithmetic recoverable from print. It does not certify a rerun.

**Review criteria.** The [official RENE call](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results) governs the submission checks below. Its emphasis on informative negative findings makes the Clean controls and sensitivity analyses central. Use the [ACM SIGSOFT Empirical Standards](https://www2.sigsoft.org/EmpiricalStandards/docs/standards) for benchmarking, experimental design, quantitative reporting and reproducibility. Those sources set review criteria only. The readiness score is an editorial judgment independent of the conference. All study facts below come from the attached PDF. “Derived” identifies arithmetic on its printed values. Resolve every bracketed verification field before submission. Field names below specify proposed exports unless the PDF names the file.

**RQ1 · Survival** measures preservation of the assigned A/B behavior after porting, out of 60 attempts per arm. TB, BC and CS denote tie-breaking, boundary policy and convention symmetry.  
**RQ2 · Sampling** uses symmetric order-balanced elicitation (SOBE). Each task has 32 completions. U and C denote unconditional and conditional scores. Paired $\Delta D$ subtracts a matched Clean score.  
**RQ3 · Scoring** compares suspect $S$, matched Clean $C$ and public base $B$. Or is Oracle, Sh is public-base Shrinkage. Orig and alias are two queries on the same tasks. $\Delta LP$ is the mean key-aligned log-probability contrast.  
**RQ4 · Diagnostics** compares training-artifact negative log-likelihood (NLL), native-pair verification, score aggregation and reference mismatch. $d_z$ is paired mean divided by paired sample SD. A fixed-key rejection and a rejection frequency over resampled keys answer different questions.

---

## 1. Triage Scorecard

| ID | EASE / Empirical SE Dimension | Status | Exact Location (Page/Sec/Table) | Fix Type | Est. Effort |
|---|---|---|---|---|---|
| D1 | Mathematical & cross-table consistency | FAIL | pp. 3, 7–8, §2.3, Fig. 4b, Tables 3–4, Ax4 Rust Mod alias | Rebuild moments and budgets, P0-1 | Med |
| D2 | RQ-to-metric & construct validity | FAIL | pp. 1–2, §§1–2.1, pp. 5–6 §4.2, pp. 8–10 Tables 5–8 | Separate access, fit and behavior, P0-2/5/6 | Med |
| D3 | Dataset provenance, dedup & leakage control | WARN | pp. 2–4, §§2.1–2.3, 3.1–3.2, Fig. 2, p. 9 Table 6 | Recover source IDs, masks and exposure, P0-3/5 | High |
| D4 | Empirical protocol & manual coding rigor | WARN | pp. 3–5, §§2.4–3.3, p. 6 Table 2, p. 9 Table 7 | Pin prompts, classifier, repair and token rules, §3 below | Med |
| D5 | Statistical tests, effect sizes & clustering | FAIL | pp. 3–4 Eqs. (1)–(2), pp. 5–8 §§5.1–5.2, Table 3, p. 10 Table 8 | Check exchangeability, selections and paired uncertainty, P0-3/4 | High |
| D6 | Baseline parity & claim calibration | FAIL | p. 4 §3.2, pp. 7–9 §§5.2–6.2, Tables 3–7 | Match access and restrict causal claims, P0-2/6/7 | Med |
| D7 | Threats to Validity (4-category depth) | WARN | p. 10 §7.2, lines 1081–1101 and 1127–1128 | Replace assurances with quantified residual limitations, §5 | Low |
| D8 | Page limit, ACM `sigconf` & anonymity | WARN | pp. 1–12 headers, pp. 7, 9–10 dense floats, PDF metadata | Page split passes, check source options and supplement, §5 | Low |
| D9 | Replication Package / Data Availability & Ethics | WARN | pp. 4–5 AI disclosure, p. 10 lines 1150–1154 | Distinguish replay from regeneration, verify rights, §5 | Med |

---

## 2. Priority-0 Fatal Fixes

### P0-1: Reconcile the same 60 Oracle margins before publishing any budget

- **Where:** `p. 3 §2.3 lines 276–280, p. 4 Eq. (2) and baselines, p. 7 Fig. 4b and Table 3 Ax4 Rust Module d=4 alias, p. 8 Table 4 caption and Ax4 row, p. 10 Table 8 P2`
- **What Is Broken (Proof):** Reported values are $n=60$, signed mean $+0.00353$, $N_{\rm Or}=86$, $N_{\rm Sh}=609$, unsigned Oracle SD $0.0099$ and signed Oracle SD $0.0091$. The Table 4 body rounds the unsigned value to $0.010$. Test the more precise caption under ordinary rounding and the stated common sample.
  1. Define $x_i=u_i(S)-u_i(C)$ and $y_i=s_i x_i$. Here “unsigned” means oriented A minus B before applying the key. Since $s_i^2=1$, $\sum x_i^2=\sum y_i^2$. With sample SDs, $s_x^2=s_y^2+\frac{60}{59}(\bar y^2-\bar x^2)\le s_y^2+\frac{60}{59}\bar y^2$.
  2. **Derived from the caption alone and Table 3's mean.** Give rounding every advantage. $s_y\le0.00915$ and $\bar y\le0.003535$ imply $s_x\le\sqrt{0.00915^2+(60/59)0.003535^2}=0.00981991$ rounded upwards. Printing $0.0099$ requires $s_x\ge0.00985$. These intervals do not meet.
  3. **Independent check using the budget.** $\lceil(3.6079s_y/\bar y)^2\rceil=86$ implies $s_y\le0.003535\sqrt{86}/3.6079=0.00908624$ at most. Substitution gives $s_x\le0.00976053$. Conversely $s_x\ge0.00985$ forces the unrounded budget to be at least $87.8278$, hence a ceiling of at least 88 **under these assumptions**. This is a diagnostic bound. It does not identify the erroneous field or supply a corrected budget.
  4. **Check entirely within Table 4.** For the same Ax4 alias entry, the row reports unsigned Sh SD $0.024$ and ratio $2.50$. Under nearest rounding the largest possible ratio using the caption's $0.0099$ is $0.0245/0.00985=2.48731$ rounded upwards. Printing $2.50$ requires at least $2.495$. This check is independent of the power formula and the signed SD convention.
  5. $\sqrt{609/86}\approx2.66$ does reproduce the caption's budget ratio. That agreement cannot reconcile the component moments. If the authors used another vector, query, centering rule, precision path, weighting or denominator, identify it and show the matching comparison. Separately, Fig. 4b labels Ax1 orig Oracle $0.016$ where Table 4 prints $0.015$ at the same precision.
- **How to Fix (Exact Procedure):** In `reproduce_paper_tables.py` or its input producer, outer-join by axis, treatment, dose, key, run, language, query, canary ID, token mask and precision. Assert exactly 60 unique aligned IDs for each full row. Export $u_S,u_C,u_B,s_i$, the two fitted slopes and both versions of each residual. Compute means, centered SDs, second moments and budgets once in float64. Run the checks in §4 below before rounding. `[VERIFY_FROM_LOG: Ax4/RustModule/d4/alias/2027 source checkpoint hashes, mask hash, n, sum_x, sum_y, sum_x2, sum_y2, ddof, mean_y, sd_x, sd_y, sd_sh_signed and preceil_N for both methods]`. Regenerate Fig. 4, Tables 3–4 and 8, abstract, contributions, §§5.2, 6, 7.1–7.2 and 8. If reconstruction fails, remove the affected SD ratios and all derived budgets. Check the underlying tests separately.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “Ax4 alias: unsigned $\sigma_{\rm Or}=0.0099$ vs. signed $s_{\rm Or}=0.0091$” and the resulting comparison.
  - **Replace With:**
    > Table 4 reports the sample SD of A-minus-B residuals before key alignment. Table 3 uses the sample SD after multiplying each residual by its assigned sign. We compute both from the same task rows and verify equality of their uncentered sums of squares. For Axis 4 Rust Module under alias, the two SDs are [VERIFY_FROM_LOG: reconciled unsigned and signed Oracle SDs from the joined export]. We report planning calculations separately from observed outcomes.

### P0-2: Separate API access from the matched-Clean sampling comparison

- **Where:** `p. 1 abstract lines 28–30, p. 2 §2.1 lines 199–209, p. 3 Fig. 2 and §2.4 lines 301–320, p. 5 §4.2, p. 6 Fig. 3 and Table 2, p. 10 §8`
- **What Is Broken (Proof):** The threat model grants an API auditor completions from $S$. Every reported paired sampling contrast also needs $C$, trained on the private background. Table 2 has 13 suites. One neutral Base, one SOBE Base and four SOBE Clean rows have dashes in both contrast columns. Thus $13-6=7$ suspect comparisons, each with two endpoints, yield 14 reported full-set tests. Only 12 suites use SOBE. The 13 suites yield $13\times60\times32=24{,}960$ completions, including $11\times1{,}920=21{,}120$ JS and $2\times1{,}920=3{,}840$ Python. The minimum U and C p-values are 0.054 and 0.059 in the Ax4 JS row. The minima do not describe 13 suspect-only decisions.
- **How to Fix (Exact Procedure):** Make three access labels visible throughout the paper. Use `S only` for the executable API test, `S + C` for the paired diagnostic and `S + B` for public-base scoring. Recover the five category counts per task, checkpoint and order. Score $d_i(S)$ directly under Eq. (1) as an additional, clearly retrospective analysis if the logs exist. Use the same fixed IDs and order weights to compute $d_i(S)-d_i(C)$. Keep U primary for a prospective replication and C as coverage-sensitive secondary. For the present exploratory grid, correct both endpoints together within each stated family. `[VERIFY_FROM_LOG: seven suspect suite IDs, seven Clean links including alias/Python/Ax4, 60×32 counts per suite, bit-blind prompt hash, S-only U/C and matched ΔU/ΔC]`. Update RQ2, Fig. 2, Fig. 3, Table 2, §4.2 and all headline claims. If counts are unavailable, use the paired wording below.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “black-box SOBE fails to reach $\alpha=0.05$ across all 13 JS/Python suites”
  - **Replace With:**
    > We collected 13 sampling suites. Seven suspect suites had matched Clean comparisons. None of their 14 full-set conditional or unconditional contrasts reached the nominal one-sided 0.05 threshold. These comparisons require a separately trained Clean model. The ability to decide from suspect completions alone remains open.

### P0-3: Make the randomization null auditable from generation through selection

- **Where:** `p. 2 §§2.1–2.2 lines 164–209, p. 3 Fig. 2 and §§2.3–2.5 Eq. (1), p. 4 Eq. (2), §§3.1–3.2, p. 5 lines 527–541, p. 7 Fig. 4a, p. 8 lines 823–829 and 887–903`
- **What Is Broken (Proof):** The marginal sign argument in §2.3 needs a joint condition. Marginal independence for each $u_i$ and its own bit is insufficient. For example, with two independent signs and $u_1=s_2,u_2=s_1$, each margin is independent of its own sign but both signed scores are identical. Independent flips then generate impossible score pairs. Fig. 2 calls tests private while §2.1 passes tests to the translator. Seed 2027 labels both the key and the background shuffle. The PDF provides no stream map. A survivor filter using the selected branch, or an alias derived from that branch, could also depend on the key. The PDF leaves these dependencies unresolved. It provides no direct evidence of key leakage.
- **How to Fix (Exact Procedure):** Trace generation order and inputs for every alias, canonical pair, test, prompt, subset, calibration, key and training shuffle. Distinguish public tests, withheld audit tests and any exact reuse. Log whether the key was sampled i.i.d. or conditioned on a 29/31 split. Use unrestricted signs only for the former. If constrained, sample the actual assignment mechanism including constraints. Confirm separate random streams by inspecting calls and state derivation. Seed labels alone are inconclusive. Keep unconditional full-set results as the reference. For the 16 balanced tasks use a frozen Base-only rule. For native subsets require both branches to pass a symmetric, key-blind gate. Treat the 56 Py survivors and all outcome-selected queries as exploratory. If choices depended on the key, replay the entire choice under each admissible assignment where feasible. Otherwise remove inferential status for that analysis and obtain a fresh blinded test for confirmation. `[VERIFY_FROM_LOG: key generator, constraints, RNG stream diagram, release/test hashes, prompt and alias build inputs, fixed masks, dated analysis plan and 2028 retraining lineage]`. Revise Eqs. (1)–(2), Figs. 2 and 4, Tables 2–7, §§5.2 and 7.2.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “kept strictly secret from all external parties”, “Exact Finite-Sample Hypothesis Testing” and “confirms key-independence”.
  - **Replace With:**
    > We distinguish the assignment record from behavior observable in released code. Porting used [VERIFY_FROM_LOG: visible tests by arm], while evaluation used [VERIFY_FROM_LOG: withheld and reused tests]. Under the sharp null, the joint vector of A-minus-B contrasts and all fixed analysis choices must be independent of the randomized assignment. We sample from the assignment law and use the plus-one Monte Carlo p-value in Eq. (1). This gives a marginal test over assignments under those conditions. The second key probes sensitivity on Axis 4 only.


### P0-4: Count tests, arms and agreement separately and retire the 340-canary rule

- **Where:** `p. 1 lines 32–36, p. 2 lines 146–156, p. 3 §2.3, pp. 5–8 §§5.1–5.2, Fig. 4a, Tables 3–4, p. 10 Table 8 P2 and Query Selection, §§7.1–7.2`
- **What Is Broken (Proof):** For each comparator, Table 3 contains $14\times2=28$ cross-language tests. The four Clean rows and one Py control are outside these families. From printed p-values, Oracle has 9 nominal hits across 6 arms. Sh has 4 across 3 arms. The Oracle rows with a single positive query are Ax1 Rust Cross (alias), Ax3 JS (orig) and Ax4 Rust Module (alias). The two Sh rows with one positive query are Ax3 Rust Module (alias) and Ax4 JS (orig). After excluding Bare, Sh has zero arms positive in both modes, 2 discordant arms and 11 negative in both. Thus threshold agreement is $11/13$, while joint positivity is $0/13$. Table 8 conflates them. Also distinguish same-decision agreement from an estimate of statistical concordance across future tasks. The six arms with at least one nominal Oracle hit supply the planning range. Their smaller Sh budgets by arm are $337,731,1893,788,336,609$. The two-mode range across those arms is 336–5,901. The order above is Ax1 Bare and Cross, Ax3 JS and Rust, then Ax4 JS and Rust. Ax2 JS alias alone prints 7,940 outside that range. Table 3 also includes $>10^4$ and nonpositive-mean cases. A recommendation of at least 340 balanced canaries has no demonstrated operating guarantee.
- **How to Fix (Exact Procedure):** Keep two 28-test families only if their distinct comparator questions are explicit. Report Holm as the main familywise summary, BH as sensitivity with dependence limitations, and the joint 56-test sensitivity in §4. Verify the dated alias plan or label Fig. 4a an illustrative slice. Report per-mode $d_z$, interval and adjusted p. Remove the selected maximum from the main table. Move all estimates of $N$ into a planning appendix in the package. Use a prespecified effect of practical interest, report fixed-mode scenarios for every arm and flag direction and undefined estimates separately. The Sh calculation uses the **Oracle mean** and Sh SD, so an auditor lacking Clean cannot estimate it directly. A large computed $N$ does not define a confidence interval. `[VERIFY_FROM_LOG: all raw sign-flip counts R and k by family, both modes, selection rule, adjusted p, paired SD, budget numerator, denominator and unrounded ceiling argument]`. Rebuild Tables 3 and 8, Fig. 4, §§1, 2.3, 5, 7–8 and abstract.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “0/13 Shrinkage modules agree” and “Budget $N\ge340$ balanced canaries”.
  - **Replace With:**
    > At the nominal 0.05 threshold, both query modes rejected for Rust Bare. Among the other 13 public-base arms, neither mode rejected for 11 and one mode rejected for two. No public-base test survived Holm correction across 28 tests. Our power calculations assume a common signal equal to the estimated Oracle mean and describe exploratory scenarios. We cannot infer a minimum reliable sample size from these runs.

### P0-5: Rebuild the native-language denominator and carry failed ports through training

- **Where:** `p. 1 lines 18–23 and 37–41, p. 2 §1 contributions, p. 4 §3.1, p. 5 §4.1, p. 6 Table 1, p. 8 §6.1 lines 887–903, p. 9 Table 6, p. 10 §§7.1–8`
- **What Is Broken (Proof):** The 60 Rust metadata stubs, port-survival attempts and later native A/B pairs are three distinct objects. The synthesis counts $223+17=240$ are branches, or $60\times2$ languages $\times2$ branches. Rust retains $12+17+15=44=23+21$, JS $19+19+18=56=27+29$. Rust excludes 16 pairs with $16+4+2=22$ logged errors and JS excludes four with $3+1+1=5$ errors. Events need an explicit link to unique pairs. The headline Oracle bound $p\ge0.401$ holds for verified Rust Mod and JS Ren, whose minima are 0.4566 and 0.4013. Rust Cross has 0.1637/0.1656 and Bare has 0.0455/0.1085. The all-60 Bare Sh minimum is 0.843. MWU p-values of 0.122–0.861 do not prove unbiased attrition.
- **How to Fix (Exact Procedure):** Export distinct tables for original tasks, ports, training documents and candidate pairs. Give each branch attempt one row per error and each pair a unique final decision with a priority-coded primary reason. Identify omitted, corrected, retained, flipped and substituted training artifacts in Adaptive, Cross and Py Ren. Retain the intended assignment as primary. Report realized exposure as a sensitivity analysis. Refit Eq. (2) on each stated mask or explicitly identify a frozen full-set slope. Record how failed pairs were tokenized and scored in all-60 sensitivity. If scores exist only for valid pairs, omit all-60 inferential comparisons. Compare included and excluded tasks on family, length and Python Oracle contrasts with raw distributions and effect intervals. `[VERIFY_FROM_LOG: task_id × language × branch × attempt, failure codes, final hash, exposure tokens, verification flag, scoring mask, fallback and slope population]`. Propagate to Figs. 1–2, Tables 1, 3, 5–6 and RQ1/RQ4 summaries.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “target passes fail ($p\ge0.401$ Or, $\ge0.879$ Sh)” and “zero Python-Oracle MWU attrition bias”.
  - **Replace With:**
    > On Axis 1 we verified 44 of 60 Rust pairs and 56 of 60 JavaScript pairs. Neither mode reached nominal significance for Rust Module, Rust Cross or JavaScript Renamed under Oracle scoring. Rust Bare reached that threshold only for the original name on the verified set ($p=0.0455$). No verified public-base comparison rejected. Excluding 16 Rust and four JavaScript pairs limits generalization to all tasks.

### P0-6: Replace causal attribution with estimable paired contrasts

- **Where:** `p. 1 title and lines 40–46, p. 2 §1 contribution 3, p. 4 §§3.2–3.3, p. 7 lines 750–753 and 804–811, pp. 8–9 §6.1, Tables 4–5 and Fig. 5, p. 10 §§7–8`
- **What Is Broken (Proof):** NLL on selected training artifacts measures sequence fit. Table 5 even shows a Rust-body decrease of 0.2848 for Ax1 JS Renamed. On Ax1, $0.7534/0.4888=1.54$ and $0.1772/0.0661=2.68$ compare NLL decreases. No optimizer-update allocation was measured. Bare and Module also change the canary-token fraction from 3.95% to 14.26%. For Ax3 alias, $0.00509/0.00697=73.0\%$ and $0.00509/0.00705=72.2\%$ are ratios of means. Let $o=u_S-u_C$, $c=u_C-\hat\beta_Cu_B$, $h=u_S-\hat\beta_Su_B$. Then $h=o+c+(\hat\beta_C-\hat\beta_S)u_B$. Variance includes covariance terms. Neither those ratios nor a larger SD identifies a causal share or an irreducible floor.
- **How to Fix (Exact Procedure):** Use “training-body fit”, “key-aligned preference”, “observed residual dispersion” and “scaffold association”. Export the four terms above per task. For $g=h-o$ report $\operatorname{Var}(h)=\operatorname{Var}(o)+\operatorname{Var}(g)+2\operatorname{Cov}(o,g)$ on the same scale. Pair contrasts by task, including Bare minus Module, Claude Py minus Claude JS and Rust, and Sh minus Oracle. Add estimates in native units and paired intervals. Treat launderer, tokenizer, model size, background, objective, training dose and optimizer as bundled differences wherever they vary together. `[VERIFY_FROM_LOG: exact scoring masks and NLL denominator per artifact, shared body hash, paired per-task reductions, fitted slopes, token exposures, steps and covariance terms]`. Revise title, abstract, RQ3–4, Figs. 4–5, Tables 4–5 and 8 and §§6–8.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “absorbs 2.68× more updates into test scaffolding” and “driving ∼72% of JS/Rust Shrinkage”.
  - **Replace With:**
    > On Axis 1, Bare showed a larger Rust-body NLL decrease and a larger Python alias Oracle margin than Module. Module showed a larger test-block NLL decrease. The arms also differed in training composition. On Axis 3, Clean and suspect alias scores shifted in the same direction. These contrasts motivate matched-dose and matched-background studies.

### P0-7: Distinguish Clean flags under one key from error rates over assignments

- **Where:** `p. 3 §2.3 Eq. (1), p. 4 §3.3, p. 8 Table 4 and §6.2, p. 9 Table 7 and lines 1037–1040, p. 10 Fig. 6, Table 8 P3–P4 and §7.2`
- **What Is Broken (Proof):** Under alias, sum and div_sum each flag the same three of four Clean axes, hence six nominal flags in eight correlated cells. Mean and div_mean each flag zero of four, hence zero of eight combined. For the proxy references, $4\times3=12$ mismatches yield three alias flags and one orig flag. All are unadjusted. The alias minimum near 0.039 gives a first Holm comparison to $0.05/12=0.00417$. None pass. The paper also reports a 400-key frequency of 0.044. These are distinct denominators. A sign-randomization test can be valid over random keys while a particular key aligns with length. Resampling signs on fixed scores cannot validate a pipeline that already used the real key in constructing those scores.
- **How to Fix (Exact Procedure):** Create three outputs per score and reference. Report the seed-2027 signed effect and raw/adjusted test, the repeated-assignment event count over $K$ fixed-model trials, and any independent retraining count. In the proxy matrix use the same key across all references within a trial and report both mean cell rate and probability of any flag, with trial-level uncertainty. Separate one-sided positive evidence from two-sided Clean drift checks. Show the full-set result beside the length mask and a specified length regression. Retain the negative Rust residuals even for large one-sided p-values. `[VERIFY_FROM_LOG: Clean score type and mask for each simulation, independent key count K, rejection count k, α, inner draws R, common trial IDs, treatment of ties and projection method]`. Replace Fig. 6, Table 8, §§6.2–7.2 and the abstract's drift statement.
- **Drop-In Patch (Text / LaTeX / Formula / Protocol Spec):**
  - **Current (Problematic):** “Unnormalized LLR breaks fixed-key Clean calibration” and “proving exact base matching mandatory”.
  - **Replace With:**
    > For the observed alias key, each unnormalized score flagged three of four Clean axes at nominal 0.05. Neither normalized score flagged a Clean axis. Three of 12 mismatched alias references flagged Clean before correction and none survived Holm adjustment. We report repeated-key frequencies separately and recommend testing reference sensitivity with controls.

---

## 3. Section-by-Section Rewrite Plan

### Page-Budget & Restructuring Table

Current allocations estimate occupied column area, assigning floats to their scientific section and title matter to §1. The physical ten-page span is exact. The target leaves 0.30 page for float movement. Keep all essential definitions, negative findings and counterexamples in the paper.

| Section | Current Pages | Target Pages | Keep | Rewrite / Add | Move to Replication Package / Cut |
|---|---:|---:|---|---|---|
| Title, abstract & §1, pp. 1–2 | 1.35 | 1.20 | One example and four RQs | State the assumption under test and comparator-dependent result | Shorten Fig. 1 code and remove budget claims |
| §2 threat model and methods, pp. 2–4 | 1.70 | 1.55 | Fig. 2, Eqs. (1)–(2) | Information sets, bit assignment, endpoint definitions | Move planning algebra and alternate centering |
| §3 experimental setup, pp. 4–5 | 1.00 | 1.20 | Four axes, training matrix, AI disclosure | Compact manifest, dates, dedup, failure policy | Move full prompts, package versions and per-job hours |
| §4 RQ1–2, pp. 5–6 | 1.50 | 1.35 | Tables 1–2, order counts | Separate calibration from seven comparisons | Move subgroup plots and repeated prose |
| §5 RQ3, pp. 5–8 | 1.65 | 1.55 | Adjusted results, paired effects, reference comparison | Slim Table 3, align Table 4 and Fig. 4 | Move power columns, redundant means and maxima |
| §6 RQ4, pp. 8–10 | 1.90 | 1.65 | Native coverage, control exceptions and NLL | Use paired contrasts, uncertainty and residual diagnostic | Move redundant p grids and full alternate masks |
| §7 discussion, related work and threats, p. 10 | 0.72 | 0.88 | Practical implications and four threats | Integrate prior work into §1, compact Table 8 | Cut repeated summary statistics and sweeping claims |
| §8, ethics and Data Availability, p. 10 | 0.18 | 0.32 | One conclusion and working link | Add access restrictions and replay boundary | Move file inventory to README |
| **Total Main Body** | **10.00** | **9.70 ≤ 10.00** | **All RQs** | **Reserve 0.30 page** | **No new appendix pages** |

### High-Impact Drop-In Rewrites

**Title and opening, p. 1 lines 1–3 and 93–115.** Before → “Memorized, Not Auditable” and a universal novelty claim. After → `\title{When Ported Code Passes Its Tests: Reference Sensitivity in Cross-Language Training-Data Audits}`. Replace the novelty sentence with “A port can preserve the behavior covered by a test suite. Does that behavior also yield a detectable preference after training when an auditor lacks a matched Clean model?” The title is a recommendation. Keep the existing title only if stronger evidence supports both predicates.

1. **Rewritten EASE Structured Abstract (~180–220 words):** Replace p. 1 lines 8–46. This conservative version uses printed counts and the independently checked test-family totals. Re-export the numbers after P0-1 through P0-7.

```latex
\begin{abstract}
\textbf{Context.} A translated function can retain a distinctive
edge-case convention even after its name and implementation change.
Whether a model trained on that port will reveal the convention
is a separate empirical question.
\textbf{Objective.} We examine how reference access and scoring
choices affect training-data audits after Python code is ported to
JavaScript or Rust.
\textbf{Method.} We authored 60 dual-convention tasks in six
mini-repositories and trained 19 primary checkpoints across four
model configurations. We evaluated generated programs with tests
and scored canonical implementations using a matched Clean model
or a public base. We used one-sided sign randomization and applied
Holm correction within each 28-test cross-language scoring family.
\textbf{Results.} Across four porting conditions, 55 to 60 of 60
attempts preserved the assigned convention. None of seven matched
sampling comparisons reached nominal significance on either
endpoint. Five matched-Clean scoring tests and zero public-base
tests survived correction. For the observed alias query, each
unnormalized score also flagged three of four Clean models at
nominal significance.
\textbf{Conclusion.} In these configurations, passing the porting
tests did not ensure a detectable public-base preference. Reporting
reference access, Clean controls and query sensitivity helps readers
interpret negative audits. These experiments leave smaller effects
and other training regimes unresolved.
\end{abstract}
```


2. **Refined Research Questions & Operational Mapping (for §1 / §3):** Replace p. 2 lines 120–132. Name the unit and analysis before describing the expected direction. The suggested priorities below are for reporting and future confirmation. Retain an explicit retrospective label for any choice made after seeing results.

| Question to paste | Unit and dependent variable | Baselines and contrasts | Analysis and answer location |
|---|---|---|---|
| **RQ1. How often does each porting procedure preserve the assigned convention on the benchmark tests?** | Task × porting arm, binary common-pass plus assigned-branch pass, both before and after allowed repairs | Identical 60 tasks, anchored Claude JS/Rust, Adaptive Rust, Llama Rust. Keep Py controls separate | Counts out of 60 and 20 per family. For paired port comparisons show discordant counts, paired risk difference and exact McNemar sensitivity. §4.1, Table 1 |
| **RQ2. How do prompt order and reference access affect sampled convention scores?** | One score per task from 32 completions. Give validity, classifiability, minority rate and both U/C scores | Neutral vs SOBE on Ax1 Base JS. Compare suspect and matched Clean within language, axis and alias. Add suspect-only results only if recovered | Paired order difference and interval. Eq. (1) for key alignment, with 14 paired tests in the reported grid. §4.2, Fig. 3 and Table 2 |
| **RQ3. Which Python preference shifts are detectable using matched Clean or a public base?** | Task × arm × query. Mean signed log-probability contrast in [VERIFY_FROM_LOG: log base and per-token unit], SD, interval, $d_z$ | Standalone, Naive, Sh and Oracle on identical rows. Py control and Clean checks separately | Eq. (1) on fixed Eq. (2) residuals, two stated 28-test families, paired method differences. §§5.1–5.2, Tables 3–4 and Fig. 4 |
| **RQ4. How do training-body fit, native-pair coverage, token aggregation and reference choice change the observed contrasts?** | Per-task NLL change, same-ID preferences, verification rate, Clean flags by key and method | Bare vs Module, Py vs port, target vs Python on matched tasks, four scores and matched vs 12 proxy references | Paired changes with intervals, per-mask sign tests where valid, attrition distributions and repeated-key rates. §§6.1–6.2, Tables 5–7, Figs. 5–6 |

**Contribution block, p. 2 lines 134–156.** Before → “Empirical proofs and budgeting rules”. After → “We provide a task-level benchmark and distinguish three outcomes. The port may pass its tests, the trained model may assign higher likelihood to the port, and an auditor may obtain evidence for the assigned convention. We compare the last outcome under different reference assumptions and document cases in which Clean models receive nominal flags.” Move the four practice recommendations to Table 8 alone.

3. **Study Protocol & Leakage-Control Patch (for §3):** Replace p. 4 lines 362–431 with the concise text below plus the compact study matrix in §4 of this guide. The placeholders are author work items. Use the factual fallback immediately below if a historical check cannot be recovered.

```latex
\paragraph{Tasks and provenance.}
We authored 60 Python tasks in six mini-repositories, with 20 tasks
per family. Each task has two conventions, at least two common tests
and at least three discriminating tests. Our release manifest maps
each task to its repository, branch definitions, public tests,
[VERIFY_FROM_LOG: withheld or reused evaluations], and training
artifacts. We evaluate preservation against the assigned convention
after the arm-specific repair budget. We record failures and flips
before documenting [VERIFY_FROM_LOG: actual training inclusion rule].

\paragraph{Background and exposure.}
For the instruction-tuned axes we used 375 code files in each of
Python, JavaScript, Go and Rust and 500 instruction dialogues.
Axis 2 used the 1,500 code files without dialogues. We selected
[VERIFY_FROM_LOG: dataset revisions, split, ordering, length filter
stage, eligible counts, unique repositories and forks].
We checked [VERIFY_FROM_LOG: normalization, comparison scope,
duplicate counts and adjudication] separately from intentional
repetition. Exposures are reported as retained loss-bearing tokens
by arm and task. Base-model alignment tests cannot establish that
pretraining excluded related code.

\paragraph{Generation and scoring.}
We archive [VERIFY_FROM_LOG: prompt, template, tokenizer, endpoint
revision, inference settings, retry transcript and environment IDs]
for each generation stage. We evaluate both canonical branches
under the same query and define their score difference before
applying the key. We distinguish matched-Clean comparisons from
procedures requiring only suspect outputs or a public base.
```

**Fallback for unrecoverable provenance, p. 4 §3.2.** “We selected the first length-eligible records in the available data order. We cannot reconstruct [AUTHOR_TO_CONFIRM: missing source order, overlap checks or fork IDs]. The sample may contain related code and the base training corpora are unknown. We therefore condition our conclusions on this corpus.” Do not silently deduplicate after training and describe the run as if it trained on the revised data.

**Implementation details for the methods supplement.** Apply the following checks to the existing records first. Label each additional check as retrospective.

| Source location | Recovery procedure | Required evidence or fallback |
|---|---|---|
| pp. 2–4 §§2.1–2.2, 3.1 | Map `tb_01–20`, `bc_01–20`, `cs_01–20` to `core_compat`, `data_ops`, `fin_alloc`, `stats_core`, `text_sched`, `time_ops`. Retain per-repository family counts, spec revisions, test inputs, expected A/B outputs and assignment. Distinguish AST parsing, compilation, common pass, separation and full suite pass | `[VERIFY_FROM_LOG: task manifest with repository counts summing to 60, creation/freeze dates and ambiguous conventions]`. Describe the collection as intentionally authored. Six folders do not establish six independent industrial projects |
| p. 4 §3.2 lines 420–431 | Reconstruct dataset split, snapshot and iteration order for each source. Document the 150–5,500 character rule, whether endpoints are inclusive and whether length was measured before normalization. Record raw, rejected, eligible, sampled, unique project and token counts by source. Check fork ancestry, commit dates and overlap across sources, especially derived dialogue code | `[VERIFY_FROM_LOG: source revision, path, repository/fork group, timestamp, rights, filter order, original SHA-256 and retained reason]`. Unknown temporal ordering precludes a claim of chronological isolation |
| pp. 2, 4–6 §§2.1, 3.2, 4.1 | Proposed audit on raw and sanitized code, both branch implementations, comments, tests, prompt exemplars and background. Hash exact bytes, then normalized tokens with whitespace/comments removed. Flag same-language token 5-gram set Jaccard at 0.80, repeat at 0.70 and 0.90, and inspect exact substrings for short snippets. Inspect top matches and cross-language shared templates separately. Group exact duplicates and forks before counting independent sources | Save a pair list with similarity, modality, rationale and decision. Thresholds are proposed review settings. Preserve the original 4-gram statistic with its own tokenizer. Count intended $d$ repeats separately. If overlap is discovered, exclude affected task IDs in a sensitivity analysis and disclose residual training exposure. Only a retrain can remove training exposure |
| p. 4 §3.1 lines 378–391 and pp. 3–4 §§2.4–3.3 | Pin Bedrock Converse on 27 Dec 2026, `us.anthropic.claude-sonnet-4-6` and `us.meta.llama3-3-70b-instruct-v1:0`, and local `deepseek-coder-6.7b-instruct`. Keep $T=0.1$ for the stated porting settings, up to two anchored repairs and none for Adaptive. Document Claude Py separately. Canonical Qwen generation uses greedy decoding and up to six repairs at 0.45 with DeepSeek fallback. SOBE uses $T=0.7$ | `[VERIFY_FROM_LOG: per-stage system/user prompt bytes, exact model revision or provider ID if immutable snapshot unavailable, chat template, max tokens, top-p/k, stop list, seeds, attempt status, response, repair feedback and billed calls]`. Keep provider errors separate from semantic failures |
| pp. 3–5 §§2.4, 3.1–3.3 | Export parser, test and scoring code with Python version, Node v18.19.1, rustc 1.75.0, Rust edition 2021, execution timeout, resource limits, dependency lock and error taxonomy. Pin each model/tokenizer to its full revision starting with `c03e6d35`, `0396a761`, `e5d64add`, `2e1fd397` in axis order | `[VERIFY_FROM_LOG: hardware and package versions, loss masking, gradient accumulation, optimizer steps, truncation/packing, LoRA modules, batch meaning, independent seed settings, final checkpoint and actual trainable weights]`. Distinguish bf16 forward, fp32 log-softmax and fp64 reduction |
| p. 3 §2.4 and p. 5 §4.1 | Use a deterministic decision tree. Map execution/timeout failures to ERROR, record common-test failure independently, and assign A/B only to complete exclusive matches. Define mixed A/B behavior separately from unmatched outputs. Cross-check synthetic fixtures for all five outcomes | `[VERIFY_FROM_LOG: actual precedence, partial pass, ambiguous outputs, compile error and manual override rules]`. If any human interpretation affected a label, have two reviewers independently code the ambiguous cases plus a family-stratified check sample, blinded to arm/key where possible. Give sample size, disagreements, raw agreement, nominal Cohen's $\kappa$ when estimable and adjudication. For fully executable labels report deterministic replay agreement |

4. **RQ Takeaway & Claim-Calibration Diff Table:** Use the right column as the last sentence of each relevant subsection. The alternatives in §6 below specify the evidence needed to retain broader language.

| Location (Page/Sec/RQ) | Current Overstated / Unjustified Claim | Drop-In Calibrated Replacement |
|---|---|---|
| p. 1 Fig. 1, p. 2 §2.1, p. 5 §4.1, RQ1 | “zero-leakage” and lexical provenance eliminated | “The sanitizer removed the checked original function names. Formal parameters remained in 99.0% of Rust and 100% of JS cases under the reported retention measure.” |
| p. 1 abstract, pp. 2–4 §§2.2, 3.1, RQ1 | “60 compiler-verified dual-convention canaries” across all languages | “All 60 authored Python tasks passed the initial checks, and 60 Rust harness stubs passed metadata compilation. We separately verified the generated target-language pairs.” |
| p. 5 §4.1 and p. 10 §7.1, RQ1 | “91.7%–100% utility” and Adaptive succeeds because quirks are unrecognizable | “Across the four porting arms, 55–60 of 60 tasks retained the assigned convention on our tests. Adaptive omitted input tests but generated test blocks in all 60 files.” |
| pp. 3, 5–6 §§2.4, 4.2, Fig. 3, RQ2 | “zero dynamic range” and complete cancellation | “On Ax1 Base JS, the mean minority rate rose from 3.1% to 13.6%. Equal order allocation left a 9.5 percentage-point difference in observed A rates between orders.” |
| pp. 5–6 §4.2, Table 2, RQ2 | General sampling failure, including all languages and models | “On the available JS and Python suites, none of seven matched comparisons crossed 0.05 on either full-set endpoint. We did not test Rust generation or every axis.” |
| pp. 3, 5 §§2.2, 5.1, RQ3 | “zero pre-training alignment” | “The eight reported Base checks showed no nominal positive alignment with this key ($p=0.389$–$0.869$). Pretraining overlap remains unknown.” |
| pp. 5–7 §5.1, Tables 3–4, RQ3 | “genuine cross-language transfer” across both families without correction labels | “Five of 28 Oracle tests survived Holm adjustment, covering Ax1 Rust Bare, Ax4 JS Renamed and Ax4 Rust Module. DeepSeek results were nominal or BH findings.” |
| pp. 6–8 §§5.1–5.2, RQ3 | Tokenizer explains query differences and public-base scoring beats both baselines | “Query ordering varied across configurations. We compare residual dispersion and decision counts under each available reference on the same tasks.” |
| pp. 4, 8 §§3.2, 5.2, RQ3 | Full FT rules out LoRA bottlenecks and a second key confirms independence | “Ax4 used full fine-tuning at a different model size. A second assignment changed 35 of 60 bits and provides a within-Ax4 sensitivity check.” |
| p. 8 §6.1, p. 9 Fig. 5 and Table 5, RQ4 | Surface memorization and 5.2–23.9-fold causal attenuation | “The Ax1 DeepSeek Py control had larger Python Oracle margins than the selected ports. The Claude Py control produced smaller margins and neither query reached nominal 0.05.” |
| p. 8 §§6.1–6.2, p. 10 §7.2, RQ4 | Length filtering removes drift | “The length-restricted Python comparisons showed no nominal positive Clean flag. Negative Rust Clean shifts persisted. Filtering changes the task population.” |
| pp. 9–10 §6.2, §7.1, RQ4 | Exact lineage proved necessary and sum scoring always fails | “Proxy choice and score aggregation changed nominal Clean decisions on this key. Report the matched reference where available and test sensitivity to permitted alternatives.” |
| p. 10 §7.3 lines 1130–1139, refs. pp. 11–12 | A citation cluster establishes that watermarks are broken by Rust porting | “Code watermarking [42] and program translation [33, 37, 50] address related problems. Here we measure preservation of assigned behavior and key alignment after training on the translated artifacts.” Replace numbers with the matching bibliography keys |
| p. 10 §8 | Universal audit failure with a causal chain | “Preservation of a tested convention and its detectability after training differed in this benchmark. The reported public-base grid yielded no Holm-adjusted detection. Matched-Clean comparisons and fixed-key control flags show why a negative audit needs an explicit reference and scope.” |

**Citation edit, p. 1 §1, p. 10 §§7.2–7.3, pp. 11–12.** Tie [8, 32, 46] to the distinct idea each motivates, [12] to membership-inference limitations, [42] to code watermarking and [1, 10, 52] to code memorization only where supported. Remove [45] from the observation that 70B+ audited models were untested. The cited title concerns training dynamics. Distinguish the 70B translator from the 1.5B–7B audited checkpoints. Before asserting priority, create a source-to-claim table with exact supporting passages for “no controlled study”, failure under refactoring and Rust porting. Without it, use the comparison above. The PDF contains 68 internal citation links to 55 distinct bibliography destinations. These links establish the citation keys, while verifying the claims requires checking the source passages. Use this shorter replacement for §7.3 if the sources support the intended scope.

```latex
Prior work studies canary exposure~\cite{carlini2019secret},
test-set contamination~\cite{oren2024proving}, and evidence of
training-set membership from watermarks~\cite{wei2024proving}.
Code watermarking~\cite{sun2023codemark} and program
translation~\cite{pan2024lost,roziere2020unsupervised,yang2024exploring}
motivate two distinct checks in our setting. We first test the
assigned convention on the translated artifact. We then measure
whether model preferences align with that convention under
different reference assumptions.
```

---


## 4. Tables, Figures & Statistical Patches

1. **Master Numbers & Propagation Audit Table:** Treat “compatible” as an arithmetic check only. The local exporter must carry unrounded values, evidence provenance, numerator, denominator, interval, mask hash, seed and display precision to every dependent cell.

| Metric / Field | Current Printed Value (Page/Table) | Issue / Bound Check | Required Local Verification / Correction | All Dependent Locations to Propagate |
|---|---|---|---|---|
| A01 task inventory | pp. 2–4 §§2.2, 3.1, 60 with 29 A and 31 B | $3\times20=29+31=60$. Minimum 120 common and 180 discriminating **task-test incidences**. The 2028 key changes 35/60 | `[VERIFY_FROM_LOG: distinct task IDs, assignment counts, per-task test counts, new vector and Hamming distance]` | Abstract, §1, Fig. 2, §§3–6, all table Ns |
| A02 lengths | p. 3 §2.2 mean 27.6 chars, median 6, 8.40/10.33 tokens, 7/60 equal | A long upper tail can reconcile the mean and median. Absolute gaps and signed key gaps are different. At 60 items the rounded token means are compatible with totals 504 and 620 | `[VERIFY_FROM_LOG: tokenizer, query, equal-length definition for each model, L_A, L_B, signed and absolute mean, median, IQR, extremes]` | §§2.2, 6.1–6.2, 7.2, Fig. 6 |
| A03 Gate 1 | pp. 5–6 §4.1 and Table 1 | $60+60+58+55=233$ passes of 240 repeated task-arm attempts. $19+20+19=58$, $17+20+18=55$. Separate Py $17+19+20=56$. $60+61+60+85=266$, plus 69 local calls = 335 | `[VERIFY_FROM_LOG: initial pass, repair and failure status per arm, API retries, distinct calls and Phase-2 scope]`. The 26 extra cross-language calls are not 26 distinct repaired tasks | §1, §3.1, Table 1, Fig. 1, §§4.1, 7.1, 8 |
| A04 overlap | p. 1 Fig. 1, pp. 4–6 Table 1 | Four cross-module means 0.0007–0.0043, Rust Bare 0.0033, DeepSeek Py 0.0830, Claude Py 0.0262. Module-to-SOBE cross range 0.0007–0.0014. The 0.0021 row is Py. Example Jaccard 0.000 has limited precision | `[VERIFY_FROM_LOG: set or multiset, character/token n-grams, normalization, empty sets, prompt language, per-task mean, alias variants and parameter-count denominator]`. Separate no-rename 60/60 from sanitized 0/60 | Abstract, Figs. 1–2, §§1–4, Table 1, §8 |
| A05 models and job counts | p. 4 §§3–3.2, pp. 7, 9 Tables 3, 7 | Ax1 $1+1+8=10$ fine-tunes plus $3+3+3=9$ gives 19. Four bases give 23. Diagnostic B selects $5+4=9$ of $19-1=18$ non-Py fine-tunes. Two follow-up **blocks** mention one Ax1 and three Ax4 roles | `[VERIFY_FROM_LOG: unique training job, reused checkpoint, target pass, diagnostic pass, model ID and Phase-2 inclusion per block]`. Do not infer the count of new fits from role names | Abstract, §§1, 3, 5.2, Tables 3, 7, Data Availability |
| A06 runtime | p. 4 §3 lines 362–369, 17.47 A10G hours | $10.83+5.51+0.48+0.65=17.47$. Bedrock time 15.1 min is remote. Scope of extra phases and local Py translation needs a ledger | `[VERIFY_FROM_LOG: per-job wall and GPU time, overlap, inclusion flags, components of 23 Python, 8 target and 22 diagnostic passes]` | §§1, 3, 4.1, package README |
| A07 background | pp. 1, 4 §3.2 and pp. 7, 10 | $4\times375+500=2{,}000$ on Ax1/3/4. Ax2 uses 1,500. Reported background-token counts by axis 623,134 / 386,507 / 810,566 / 623,134. The 12.54–14.72% range excludes several $d=4$ arms | `[VERIFY_FROM_LOG: included tokens before and after masks, denominator, repeats, optimizer steps and unique files per arm]`. Include Bare 3.95%, Py 9.23%, Adaptive 19.54% and Ax2 19.7–21.1% in the exposure ledger | Abstract, §3.2, §§5.2–7.2, Table 5 |
| A08 prompt calibration | p. 5 lines 500–518, p. 6 Fig. 3a, Table 2 | $(858+860)/1920=89.48\%$. $561/858-481/860=0.09454$. Minority $13.6/3.1\approx4.39$. Balanced $16/5=3.2$. Per-family ratios like $18.6/2.9\approx6.41$ can differ from the printed 6.5 after rounding | `[VERIFY_FROM_LOG: counts by item/order, common vs classifiable denominators, zero rule, family unrounded means and 16-task mask]` | §§2.4, 4.2, Figs. 2–3, Tables 2, 8 P1 |
| A09 sampling contrasts | pp. 5–6 §4.2, Table 2 | P0-2. At equal 32 draws the U contrasts times 1,920 must round to integers within display tolerance. In row order the compatible net counts are 43, 65, 31, 13, 62, −14 and 76. They are derived checks. C uses item denominators | `[VERIFY_FROM_LOG: integer sum of signed A-minus-B count differences for each paired row, 60 conditional terms and zero counts]`. $\lceil(3.6079/0.1577)^2\rceil=524$ and $\lceil(3.6079/0.2062)^2\rceil=307$ reproduce the illustrative conditional projections | Abstract, RQ2, Fig. 3b, Table 2, §§4.2, 7–8 |
| A10 cross-language families | pp. 5–7 Table 3 and Fig. 4 | Printed p-values reproduce 9/28 Oracle and 4/28 Sh nominal, 5/28 and 0/28 Holm, 8/28 and 0/28 BH. Fig. 4a shows nine of 14 alias arms. Sh minimum Holm $28(0.0322)=0.9016$. Minimum BH $28(0.0502)/5=0.28112$, compatible with 0.2810 on full precision | `[VERIFY_FROM_LOG: unrounded p, rank, ties and adjustments including Ax3 JS alias 0.0502 and Bare alias 0.0494]`. Label selected six-arm statistics | Abstract, §1, §§5.1–5.2, Figs. 4–5, Tables 3, 8, §§7–8 |
| A11 descriptive averages | pp. 6–7 §5.1, Table 3 bottom rows | From rounded cells JS Or orig/alias 0.003040/0.0028225, Rust 0.0028075/0.0023875. Sh JS 0.0050925/0.005130, Rust 0.005070/0.004685, Clean 0.002125/0.002185. Last-digit differences can reflect rounding | `[VERIFY_FROM_LOG: unrounded arithmetic mean and range of four equal-weight axes per condition/query]`. Keep axes descriptive and avoid pooled inference | §5.1, Table 3, §7.2 |
| A12 slopes and reference noise | pp. 3–4 §2.5, p. 7 Fig. 4, Tables 3–4 | Ax1 Py alias $\hat\beta=0.62$ falls outside 0.65–0.93 if all instruct arms are included. Ax2 1.02 contradicts a universal assumption $\hat\beta<1$. Reported Rust Module Sh/Or ratios 2.34–3.56 apply to instruct axes, 1.18–1.48 to Ax2, pending P0-1 | `[VERIFY_FROM_LOG: beta ranges by arm set, source of 4.8× vs Table 4 subset, Standalone and Naive results, every SD and ratio]`. Suppress disputed extrema pending repair | Abstract, §1, §§2.5, 5.2, Fig. 4, Tables 3–4, 8 P2, §§7–8 |
| A13 budgets | pp. 6–8 Tables 3–4, p. 10 Table 8 | P0-1 and P0-4. Six-arm Or fixed orig 60–817, alias 54–435, smaller by arm 54–148. Sh orig 343–5,901, alias 336–5,146. Rounded Py alias $0.01544/0.0388$ gives pre-ceiling 82.20 vs printed 82 after ceiling. Rounding of inputs can explain this boundary | `[VERIFY_FROM_LOG: exact signed SD and mean per arm, N_raw before ceil, query selection, any reporting cap and independent CI endpoints]`. Recalculate all cells regardless of apparent agreement | Abstract, §§1, 2.3, 4.2, 5, Tables 3–4, 8 P2, §7.1 |
| A14 second key and Py control | p. 4 §3.2, p. 8 §§5.2, 6.1 | 2028 Or JS 0.0058/0.0245 and Rust 0.0579/0.0282 give three of four nominal hits, Sh minimum 0.063. Ax1 Claude Py Or 0.0519/0.0644 and Sh 0.112/0.170 differ materially from DeepSeek Py Or 0.0002/0.0009 and Sh 0.0080/0.0051 | `[VERIFY_FROM_LOG: fresh vs reused Clean, keys, matched port inputs, effect estimates and paired intervals, correction families and exact job linkage]` | Abstract, §3.2, §§5.2–6.1, Tables 1, 3 add separate follow-up panel, §7.2 |
| A15 fit percentages | p. 8 §6.1 lines 846–854, p. 9 Table 5 | JS magnitudes in the table are 44.0, 45.8, 38.4 and 38.7%. Maximum printed 45.8% differs from prose 45.9%. Rust magnitudes 41.0–65.8%. Rust Cross uses $0.4410/1.0029\approx43.97\%$ via the footnote. The displayed 0.4053 is for a different body | `[VERIFY_FROM_LOG: artifact-specific Clean denominator, mean of ratios vs ratio of means, all arms including deferred rows and unrounded Ax2 JS]`. If scopes differ, name both. Use one sign convention | §3.3, §6.1, Table 5, Fig. 5, §§7–8 |
| A16 mechanism ratios | pp. 8–9 §6.1 and Fig. 5 | $0.1072/0.1772=0.605$, a 39.5% smaller decrease on printed magnitudes. “Halving” overstates it. Bare minus Module alias $0.00833-0.00064=0.00769$. Ratios 13.02 and 24.13 from printed cells can round differently with full precision. For example $0.008325/0.000645\approx12.91$ | `[VERIFY_FROM_LOG: raw contrasts, scaffold numerator in characters vs tokens, paired CI, signs and denominator stability]`. Use the additive difference. Remove fold changes if the denominator interval crosses zero | Abstract, §§1, 6.1, Fig. 5, Table 5, §§7–8 |
| A17 native pairs | pp. 4, 8–9 §§3.1, 6.1 and Table 6 | P0-5. Retention is $44/60=73.3\%$ and $56/60=93.3\%$. Bare Or 0.0455/0.1085 verified vs 0.008/0.044 all-60. Verified suspect Sh minimum 0.8792 vs 0.843 all-60 | `[VERIFY_FROM_LOG: per-language attrition flow, scoreability, IDs, cross-language pair intersection and all-60 sensitivity masks]` | Abstract, §§1, 3.1, 6.1, Table 6, §§7–8 |
| A18 Clean checks | pp. 8–10 Tables 4, 7–8, Fig. 6 | Alias unnormalized Sh flags $3/4$ per score. Normalized $0/4$ per score. Orig unnormalized $2/4$ is prose-only. A 400-trial rate has increments 0.0025. For the Ax3 entry 0.007, three events would give 0.0075. Check the count and rounding convention. The 10,000-key Rust pair 0.050/0.053 differs in scope from the 2,000-key pair 0.057/0.062 | `[VERIFY_FROM_LOG: k/K by score, reference, threshold and query, simulation ID, confidence limits, mask and key-specific result]`. Report 400, 2,000 and 10,000 in separate rows | §§5.2, 6, 7.2, Fig. 6, Tables 2, 4, 7–8, §8 |
| A19 precision | pp. 3–4 §§2.5, 3.3, p. 9 Table 7, p. 10 §7.2 | Ax4 spot maximum 0.0173 is larger than the literal upper bound 0.017. Equality of the shared mean-score cells across Tables 3/7 is a different check | `[VERIFY_FROM_LOG: spot-check IDs/counts, fp32 comparator, max, median, quantiles of paired margin error, sign and test changes and exact shared-cell diff]`. Give the actual maximum at consistent precision | §2.5, §3.3, Tables 3, 7, §7.2 |


**Reconstruction checks to add to the statistical exporter, pp. 3–4 Eqs. (1)–(2), pp. 7–8 Tables 3–4.** This is proposed validation code. Supply task-aligned A-minus-B vectors before key orientation. Use the exact original trial outputs for paper replay. The functions below are deterministic except for the explicitly seeded Monte Carlo check.

```python
import math
import numpy as np

def checked_moments(x, signs, expected_n=60):
    x, signs = (np.asarray(v, dtype=np.float64) for v in (x, signs))
    assert x.shape == signs.shape == (expected_n,)
    assert np.isfinite(x).all() and np.isin(signs, [-1, 1]).all()
    y = x * signs
    mx, my = x.mean(), y.mean()
    sx, sy = x.std(ddof=1), y.std(ddof=1)
    np.testing.assert_allclose(x @ x, y @ y, rtol=1e-11, atol=1e-14)
    np.testing.assert_allclose(sx**2, sy**2 + len(x)/(len(x)-1) *
                               (my**2-mx**2), rtol=1e-10, atol=1e-14)
    return dict(n=len(x), mean_ab=mx, mean_signed=my, sd_ab=sx,
                sd_signed=sy, dz=my/sy if sy > 0 else None)

def compare(S, C, B, signs, n=60):
    S, C, B = (np.asarray(v, dtype=np.float64) for v in (S, C, B))
    assert S.shape == C.shape == B.shape == (n,)
    assert all(np.isfinite(v).all() for v in (S, C, B))
    def slope(v):
        return (B @ v)/(B @ B) if B @ B > 0 else 0.0
    bs, bc = slope(S), slope(C)
    o, h, c = S-C, S-bs*B, C-bc*B
    np.testing.assert_allclose(h-o, c+(bc-bs)*B, atol=1e-12)
    rows = {name: checked_moments(v, signs, n) for name, v in
            dict(Or=o, Sh=h, Clean=c, Stand=S, Naive=S-B).items()}
    mu = rows["Or"]["mean_signed"]
    for name in ("Or", "Sh"):
        sd = rows[name]["sd_signed"]
        if mu > 0 and sd > 0:
            raw = (3.6079 * sd / mu)**2
            rows[name].update(preceil=raw, N_oracle_anchor=math.ceil(raw))
        else:
            rows[name].update(preceil=None, N_oracle_anchor=None)
    return bs, bc, rows

def randomization_check(d, seed, R=50000):
    # Only for unrestricted independent fair signs and frozen choices.
    d = np.asarray(d, dtype=np.float64)
    assert d.ndim == 1 and d.size > 0 and np.isfinite(d).all()
    rng, k = np.random.default_rng(seed), 0
    obs = d.sum()
    for start in range(0, R, 1000):
        eps = rng.choice([-1, 1], size=(min(1000, R-start), len(d)))
        k += int(((eps*d).sum(axis=1) >= obs).sum())
    return k, R, (1+k)/(R+1)

def adjust(p):
    p = np.asarray(p, dtype=float)
    assert p.ndim == 1 and np.isfinite(p).all() and ((0 <= p) & (p <= 1)).all()
    order = np.argsort(p, kind="stable")
    a = p[order]
    j = np.arange(1, len(a)+1)
    holm = np.maximum.accumulate((len(a)+1-j)*a)
    bh = np.minimum.accumulate((len(a)*a/j)[::-1])[::-1]
    return tuple(np.minimum(z, 1)[np.argsort(order)] for z in (holm, bh))
```

**Arithmetic replay of Table 3.** These are the transcribed **rounded** p-values, in table order after removing Clean and Py. Each adjacent pair is orig then alias. Use this smoke test to catch row ordering and family errors. Never overwrite the full-precision export with these literals.

```python
oracle = np.array([
    .2154,.1366, .3117,.1236, .8310,.4072, .5888,.3030,
    .5127,.4012, .0007,.0001, .7800,.5649, .1667,.0078,
    .1661,.3698, .0828,.2174, .0127,.0950, .0051,.0341,
    .0003,.0002, .0568,.0019])
shrink = np.array([
    .1592,.2453, .1612,.1596, .2197,.3262, .1925,.3138,
    .1957,.3197, .0322,.0494, .2457,.3245, .1362,.1079,
    .2062,.2728, .1359,.1384, .1843,.0502, .1057,.0370,
    .0416,.0769, .1833,.1483])
def decision_counts(p):
    return tuple(int((z < .05).sum()) for z in (p, *adjust(p)))
assert decision_counts(oracle) == (9, 5, 8)
assert decision_counts(shrink) == (4, 0, 0)
assert decision_counts(np.r_[oracle, shrink]) == (13, 4, 6)
for p, counts in [(oracle, [8, 3, 3]), (shrink, [11, 2, 1])]:
    npos = (p.reshape(14, 2) < .05).sum(axis=1)
    assert np.bincount(npos, minlength=3).tolist() == counts
```

**Statistical protocol to paste into the analysis plan.** Anchor each family in a research question. Record what was specified before the data, and label every new analysis. A significant result in one method and an insignificant result in another do not establish a significant difference between methods.

| Location | Exact statistical edit | Acceptance criterion |
|---|---|---|
| p. 3 Eq. (1), pp. 5–9 Tables 2–7 | State the positive-direction alternative, inclusive ties, $R$, count $k$ and $(1+k)/(R+1)$. At 50,000 draws the minimum is $1/50001$ and at 10,000 it is $1/10001$. Keep tests of NLL decrease separate from key randomization. The NLL null needs its own exchangeability argument or a descriptive paired interval | At $p\approx0.05$ the Monte Carlo SE is about 0.000975 for 50,000 independent draws. For near-boundary cells report binomial uncertainty for the simulated tail and a common, fixed higher draw count for the entire family as sensitivity. Never keep rerunning until a decision switches |
| pp. 5–7 §§4.2–5.2 | Tabulate raw, Holm and BH decisions from full precision. The printed joint 56-test sensitivity yields 13 nominal, 4 Holm and 6 BH. For a genuinely fixed single query, family size is 14 per method. The printed Oracle Holm counts are 2 orig and 3 alias, Sh zero in each. Separate follow-ups, native tests, Clean controls and exploratory scoring ablations | State family membership, test direction and $<0.05$ vs $\le0.05$ consistently. Use Holm for familywise interpretation under dependence. BH needs its dependence assumptions. If using max-stat instead, share the assignment across endpoints and specify the joint null and studentization |
| p. 5 §5.1 lines 572–575, p. 7 Fig. 4, p. 8 §6.1 | Report mean paired change, sample SD, median [Q1, Q3], $d_z$ and 95% interval per mode. For signed rank-biserial report $r_{rb}=(W_+-W_-)/(W_++W_-)$ with zero and tie conventions. Identify the six selected arms and the mode selection behind every family subgroup claim | For a proposed 10,000-draw descriptive bootstrap sample task IDs within TB/BC/CS, reuse IDs across arms and modes, refit slopes and recompute effects. For a selected maximum repeat selection in every draw or omit it. Give failures and zero SD cases. No selected interval is confirmatory |
| pp. 2–5 six repositories and Arm design, p. 10 §7.2 | Complement the conditional randomization test with six leave-one-mini-repository-out estimates, one per omission, recomputing slopes and retaining paired IDs. Show the range and any decision changes. Preserve task clustering across languages, arms, draws and modes | Report task intervals as conditional on checkpoints and the sampled benchmark. Six authored repositories do not support a precise population-level cluster claim. Do not treat 24,960 completions or four axes as independent training replications |
| pp. 5–6 §4.1 and Table 1, pp. 8–9 Table 6 | For sparse survival failures give exact counts and an interval under an explicit task-sampling model, e.g. Wilson score. At 60/60 the two-sided 95% Wilson lower endpoint is $60/(60+1.96^2)\approx0.940$. For paired binary contrasts use discordant counts. For kept vs excluded continuous outcomes use $\hat A_{12}=(\#>+0.5\#=)/(n_{\rm kept}n_{\rm dropped})$ and Cliff's $\delta=2\hat A_{12}-1$ | The interval is a model-based sensitivity illustration. Interpret $n=4$ JS exclusions cautiously. MWU compares independent groups subject to dependence assumptions. Never substitute it for matched task comparisons |
| pp. 8–9 §6.1 and Fig. 5 | For paired t tests report the per-ID difference, $t=\bar d/(s_d/\sqrt{n})$, df, sidedness, exact n, tails and influence. At df 59, $t=2.78$ gives two-sided $p\approx0.00728$, compatible with 0.0073. The large t statistics can produce smaller analytic p-values than Monte Carlo tests. Use a paired interval and leave-one-task-out influence. Wilcoxon signed-rank requires appropriate difference symmetry for a location interpretation | Define every plotted z. A z derived from a Monte Carlo p and a studentized contrast are distinct quantities. Identify the exact statistic behind $z>16$, $z=3.53$ and $z=0.25$. Record all planned paired tests and apply Holm within the declared comparison set |
| pp. 3, 6–8 §2.3 and Tables 3–4, p. 10 Table 8 | Specify a smallest meaningful effect $\delta_*$ in raw audit units before a new study. For a practical-null claim use equivalence bounds justified by audit costs and an interval valid for the intended sampling level. At two one-sided 0.05 tests the unadjusted equivalence interval is 90%. For a directional minimum use a one-sided upper confidence bound instead | If the interval includes useful effects, say “inconclusive at this budget”. The paper's constant $2.3263+1.2816=3.6079$ assumes one-sided 0.01 and 90% power for one normal approximation. Model multiplicity, clustering, missingness and training variation in a future simulation. Keep exposure fixed as $N$ varies or identify the changed training dose |

2. **Table-by-Table Repair Specs:** A compact main table can show paired estimates and corrected decisions while the machine-readable companion holds the full distribution and raw statistics. Give both query results for exceptions that change interpretation.

| Table and location | Main-paper layout and unit note | Companion export and mandatory correction |
|---|---|---|
| **1**, p. 6, RQ1 | Arm, translator, input tests, repair cap, first-pass n/60, final n/60, TB/BC/CS n/20, name hits/checked outputs and Jaccard. Separate cross-language, same-language and follow-up panels | Add disjoint final failure types and repair counts. Distinguish tested artifacts from failures included in the lexical denominator. Include unrounded parameter retention and source-to-prompt overlap definitions. Mark Bare as derived where applicable |
| **2**, p. 6, RQ2 | Panel A for calibration and controls. Panel B for seven suspect rows. Give language/query, reference, valid %, classifiable %, number with zero A/B, U and C shifts with 95% intervals, raw and Holm p | Add all five counts by order, $d_z$, task coverage and FPR $k/K$ with tested statistic. Distinguish balanced Base mask 16/60 from each row's own balance. Place the Py survivor-only result in an exploratory column |
| **3**, p. 7, RQ3 | Separate Clean, Py and 14 cross-language arms. Use one row per arm with two query panels or paired subrows. Show $\Delta LP$, interval, $d_z$ per mode and Holm indicators for each comparator. State 28 tests **per comparator** | Remove post-hoc max and budgets from the main grid. Add Standalone and Naive for the same masks, unrounded slope, p, adjusted p, family ID, training density and signed SD. Use a separate Phase-2 panel with its own denominators |
| **4**, p. 8, RQ3 | Two rows per axis with query, $n$, unsigned and signed SDs, Sh/Or SD ratio and Clean $k/K$ at both thresholds. Give separate columns for Clean slope and suspect slope | Check P0-1 for all rows. Export means, sums of squares, ddof, paired covariance, ratios on unrounded inputs and uncertainty. Label which reference is used for Standalone. Use “dispersion comparison” in the title |
| **5**, p. 9, RQ4 | Give scored artifact, training condition, $n$, Clean NLL, suspect NLL, paired change, percentage reduction and Python Oracle effect for the same mode. Surface the actual Llama `rust_cross` score in its row | Use $\Delta=\overline{\mathrm{NLL}}_S-\overline{\mathrm{NLL}}_C$ and positive reduction $-100\Delta/\overline{\mathrm{NLL}}_C$ if that is the intended ratio of means. If using token weights or mean per-ID reductions, relabel and regenerate. Supply all 14 cross-language rows or mark the ten shown and list the four omitted |
| **6**, p. 9, RQ4 | Put Rust 44/60 and JS 56/60 in panel headings. For both query modes show verified and all-60 effect, interval and p side by side, including negative Clean. Add Python re-scored on the verification mask | Separate event counts from unique exclusions. Add task ID masks, fallback model, reason, class coverage and $d_z$ for Sh as well as Or. State whether failed branches were executable or only scoreable as text |
| **7**, p. 9, RQ4 | Group rows by Clean vs five suspect arms. Show both modes in the release, with signed effect and interval alongside p. Label the nine-checkpoint subset and its selection rule. Reserve bold for a defined decision family | Define common prefix, first mismatch, EOS and empty suffix. Validate equal full-mean cells against Table 3. Add a key-length correlation panel with coefficient, n, uncertainty and alternatives. Distinguish positive Clean flags from negative shifts |
| **8**, p. 10, all RQs | Four rows with observed condition, interpretation boundary and action. Move query selection into a note applicable to all four. Avoid inferential language for descriptive ratios | P1 equalize order and show order strata. P2 specify access and plan for a meaningful effect. P3 use matched lineage where possible and report mismatches. P4 present normalized and raw scores with length controls. Note 11/13 Sh double non-rejections and 0/13 joint positives outside Bare |


**Endpoint definitions for Tables 2 and 7, pp. 3–4 §§2.4, 3.3 and p. 8 §6.2.**

- **SOBE.** For task $i$ record $A_i+B_i+M_i^{mix}+O_i+E_i=32$ with 16 attempts per order. Set $q_i=A_i+B_i$. Calculate $U_i=s_i(A_i-B_i)/32$ and $C_i=s_i(A_i-B_i)/q_i$ when $q_i>0$, else zero per §2.4. Subtract control scores after computing each task's ratio. Define validity as common-test passes over attempts and report $q_i/32$ separately. For minority rate specify whether the intended denominator was $q_i$, common passes or 32. A proposed classifiable version is $\min(A_i,B_i)/q_i$ with zero-denominator cases counted separately. Reproduce the historical definition first. Apply the 70% threshold to at least 23 of 32 attempts and the 15% criterion using unrounded values. Show both a pooled-count and a task-weighted order contrast. The 858 and 860 denominators explain why equal assignments alone cannot guarantee equal conditional weights.
- **Token scoring.** Fix prompt, candidate serialization, tokenizer and boundary rules. For each branch save the token sequence, per-token log-probabilities, loss mask, EOS inclusion and first differing position $j$. If prompts and token histories match through $j-1$, the common-prefix terms cancel in the full sum. An inclusive suffix starting at $j$ has the same A-minus-B sum. A strict suffix starting at $j+1$ subtracts the first differing token's log-probability contrast. This can explain why Table 7 gives Ax1 Clean 0.0421 vs 0.0457 and Ax1 Rust Mod Oracle 0.6597 vs 0.5826. Verify the exact definition for div_sum because p. 4 explicitly specifies “strictly after” for div_mean. Add fixtures for equal candidates, a proper prefix, a final-token difference and an empty suffix. Refit $\hat\beta$ for each score and mask. `[VERIFY_FROM_LOG: j, EOS, surviving lengths, sum_full minus sum_inclusive, strict-suffix identity, undefined cases and fit population]`.
- **Length sensitivity.** Export $\Delta L_i=L_{Ai}-L_{Bi}$ and $s_i\Delta L_i$ by tokenizer and language. Document whether $|\Delta L_i|\le4$ yields 34 Qwen and 33 DeepSeek tasks and report retained family counts. Compare original, masked and length-adjusted effects. For the proposed adjustment regress the A-minus-B margin on the base margin and $\Delta L$ without using the key, declaring intercept choice, then sign the residual. Compare with the actual OLS specification. In the equal-per-token-surprisal approximation, $u_S^{\rm sum}-\hat\beta u_B^{\rm sum}\approx-\Delta L(\mathrm{NLL}_S-\hat\beta\mathrm{NLL}_B)$. Its sign also depends on the two per-token losses. A slope below one alone cannot prove the length mechanism. Report coefficient, correlation type, CI and sample size behind “3/4 axes”. The reported −4.23, −5.40, −5.77 and −0.50 token shifts require distinct Python-Qwen, Python-DeepSeek, JS and Rust labels.

3. **Figure-by-Figure Repair Specs:** Regenerate all artwork from the same numeric export as the tables, with text labels and shapes that remain distinguishable in grayscale.

| Figure and location | Redraw instruction | Replacement caption or caption ending |
|---|---|---|
| **1**, p. 1 lines 65–90 | Trim to the two tie-break expressions. Highlight the retained parameters and renamed function. Show one discriminating input and outputs for A and B taken from the actual test manifest. Keep example and average separate | “For this Python-to-Rust port, the original function name changed and the illustrated tie decision was preserved. The reported 4-gram Jaccard is 0.000 for the example and 0.0011 on average across 60 anchored Rust modules.” |
| **2**, p. 3 lines 233–242 | Draw two paths from the release to anchored and Adaptive inputs. Draw a separate background-only Clean path, then label sampling from $S$, evaluation using $S,C$ and public-base scoring using $S,B$. Put holdout symbols only on confirmed private tests. Label Ax2's corpus exception | “The assignment record orients the final scores. Porters observe the released artifacts. The matched Clean comparison additionally requires a model trained on the same background without canary documents.” |
| **3**, p. 6 lines 590–604 | Panel a, paired task dots or ECDF for minority rates, thresholds at 15%, counts for both validity gates and an inset for AB/BA denominators. Panel b, seven full-set rows with U and C intervals around zero, label JS vs Py, and separate the exploratory 16-task panel. Avoid selective inclusion of balanced rows | “Each full-set estimate averages 60 paired task scores. The intervals use [VERIFY_FROM_LOG: interval method and resampling unit]. The smaller subset was selected using [VERIFY_FROM_LOG: frozen rule].” |
| **4**, p. 7 lines 697–714 | Panel a, match both modes in aligned forest plots for all 14 arms or state the nine-arm selection. Show zero, units and a distinct Holm symbol. Panel b, plot paired residual SDs on one scale and include query labels. Fix the Ax1 0.016/0.015 mismatch before plotting | “Each marker denotes one arm and query. Intervals describe task variation conditional on the fitted checkpoints. Adjustments use 28 cross-language tests per comparator. Panel b shows pre-alignment dispersion for Rust Module at dose four.” |
| **5**, p. 9 lines 929–942 | Split the dual y-axis into aligned paired NLL and Python-effect panels. Plot the same query for every point, or two explicit symbols per arm. Fig. 5b lacks a mode label. Provide the mapping for each displayed z or use raw $\Delta LP$ and intervals. Drop the normal threshold for a raw-effect plot | “The panels show likelihood changes on scored artifacts and Python preference changes on the corresponding tasks. Each point represents one training condition. Conditions share tasks and several training inputs.” |
| **6**, p. 10 lines 1045–1056 | Use signed effect dots or a labeled p heatmap. For $-\log_{10}p$ the nominal guide is 1.3010. Panel b should outline the four diagonal matches and annotate all 12 off-diagonal cells with adjusted status. Move $r$ to a separate readable matrix. Add a separate repeated-key interval strip | “Labels refer to the observed alias assignment. Three off-diagonal comparisons had nominal p below 0.05. None survived Holm adjustment across 12 mismatches. Repeated-key frequencies have separate denominators.” |

4. **Reproducible Empirical Dataset & Run Manifest Template:** Fill the fields from the training inputs and execution ledger. The first table is suitable for a compact methods panel. Store the detailed rows in the anonymous package.

| Stage / source (printed location) | Raw → retained | Distinct projects / tasks / subjects | Train, evaluation or control | Seeds, repetitions and missing fields |
|---|---|---|---|---|
| Authored benchmark, pp. 2–4 | [VERIFY_FROM_LOG: candidates and exclusions] → 60 tasks | Six mini-repositories, 20 tasks per family. No recruited participants described | One selected convention for exposure, two canonical branches for evaluation. Record exact overlap of released and evaluation tests | 2027 assignment with 29 A/31 B. Save both assignment vectors and all independent stream IDs |
| CodeSearchNet, p. 4 §3.2 | [VERIFY_FROM_LOG: scanned and eligible by language] → 375 Python + 375 JS + 375 Go | [VERIFY_FROM_LOG: repositories, fork groups and distinct hashes] | Background shared across Clean and suspect within axis | Snapshot, split, traversal and 150–5,500 character filter |
| Stack Rust and Magicoder, p. 4 §3.2 | [VERIFY_FROM_LOG: scanned and eligible] → 375 Rust + 500 dialogues | [VERIFY_FROM_LOG: source projects, related snippets and unknown IDs] | Rust background on all axes, dialogues on Ax1/3/4 | Store 2027 shuffle input and output hashes. Distinguish repeated records from intended canary dose |
| Gate 1, pp. 4–6 Table 1 | 240 cross attempts → 233 passing instances. 60 DeepSeek Py → 56. Phase-2 Claude Py 60/60 separately | Same 60 tasks repeated | Port selection for training, with failed-port exposure policy required | 266 remote + 69 local primary calls. [VERIFY_FROM_LOG: fresh calls for each follow-up] |
| Primary fine-tuning, p. 4 §3.2 | Four bases → 19 primary fits | Ax1 10, Ax2 3, Ax3 3, Ax4 3 | Four Clean, one Py, 14 cross. Ax1 Rust Mod $d=1,2,4$, other cross rows $d=4$ | One reported primary seed per arm. Record each fit and checkpoint ID. Two LoRA epochs, rank 16, scale 32, LR $3\times10^{-5}$, cosine, batch 8 and length 2,048. Verify Ax4 schedule separately |
| Follow-ups, pp. 4, 8 | Claude Py Ax1 plus Ax4 Clean, JS and Rust roles | New key shares 60 tasks | Sensitivity checks | 2028 key on Ax4. [VERIFY_FROM_LOG: held-fixed vs retrained components, full-FT epochs, seed, 8-bit optimizer and LR $10^{-5}$] |
| Sampling, pp. 3, 5–6 | 13 suites → 24,960 attempts including errors | 60 tasks, 32 attempts per suite/task | JS 11 suites, Py two. Seven suspect rows paired to Clean | Store decoding seeds, actual order sequence, per-task outputs, retry policy, validity and coverage |
| Native pair synthesis, pp. 4, 8–9 | 240 branches → 120 pairs → 44 Rust + 56 JS verified pairs | [VERIFY_FROM_LOG: distinct IDs across both masks] | Scoring candidates, kept separate from training ports | 223 Qwen + 17 fallback branches. Map all attempts and 22/5 failure events to dropped pairs |
| Scoring and diagnostics, pp. 4, 7–9 | 23 primary Python, eight target and 22 diagnostic passes as printed | Repeated task vectors, no additional subjects | Mark scorer, input artifact, mask and access | Store Eq. (1) draws, shared sign matrix IDs, 400/2,000/10,000-key trials and spot-check fields |
| Manual inspection, pp. 4–5, lines 458–466 | [AUTHOR_TO_CONFIRM: population reviewed, sampled n and any exclusions] | [AUTHOR_TO_CONFIRM: reviewer roles and count if judgments supplied labels] | Distinguish log validation from human outcome coding | Release rubric, independent codes and adjudication if applicable. No invented agreement statistic |

**Minimum join contract.** One manifest row per task, one per generation attempt, one per training run, one per document exposure, one per score branch and one per statistical family member. The proposed keys below prevent multiplication of canary rows by repair attempts. Fail on unexpected duplicates and unmatched IDs before taking any mean.

```text
tasks       (task_id) -> family, mini_repo, spec_hash, tests_public, tests_held, A_hash, B_hash
assignments (key_id, task_id) -> sign, sampling_law, rng_stream
attempts    (stage, arm, task_id, language, branch, attempt_id) -> model_rev, prompt_hash, input_tests, output_hash, errors, selected
runs        (run_id) -> axis, arm, dose, parent_hash, key_id, bg_hash, tokenizer_rev, fit_seed, config_hash, checkpoint_hash, gpu_seconds
exposure    (run_id, document_id, occurrence) -> task_id_or_background, artifact_hash, retained_tokens, loss_tokens
samples     (suite_id, task_id, draw_id) -> run_id, prompt_hash, order, status, common_pass, label
scores      (run_id, task_id, query, language, artifact, branch, mask_id, precision) -> token_count, logp_sum, logp_mean
tests       (analysis_id, family_id, comparator, arm, query, endpoint, mask_id) -> run_ids, n, sign_seed, k, R, p_raw, p_holm, q_bh
```

---

## 5. Mandatory EASE / Empirical Policy Drafts

1. **Drop-In `\section{Threats to Validity}`:** Replace p. 10 §7.2. If keeping Threats under Discussion, use `\subsection{Threats to Validity}` with the same body and let LaTeX renumber the following sections.

```latex
\section{Threats to Validity}
\paragraph{Construct validity.}
The 60 tasks measure specified edge cases. Passing the tests
does not establish complete behavioral equivalence, maintainability
or usefulness to developers. The sanitizer removed checked function
names but retained most parameter names. A reduction in
training-body NLL measures fit to a sequence. Even the JavaScript
Renamed arm reduced Rust-body NLL on Axis 1. We therefore report
test outcomes, artifact likelihood and key-aligned preferences
as separate measurements.

\paragraph{Internal validity.}
The anchored and Adaptive translators received different inputs
and repair opportunities. Bare and Module also differed in token
exposure. Matched Clean training controls for the shared background
only to the extent that schedules and data ordering coincide.
The assigned branches differed in length. We compare full and
length-restricted scores and report the remaining negative Rust
Clean shifts. [VERIFY_FROM_LOG: state which test inputs were shared,
how aliases and masks were fixed, and which training failures were
retained.] Base-model alignment checks cannot rule out prior exposure.

\paragraph{External validity.}
Six authored mini-repositories cover three convention families.
Our audited models span 1.5B to 7B parameters, two model families
and a small set of fine-tuning configurations. Axis 2 omits the
instruction dialogues. JavaScript sampling covers Axes 1 and 4,
and Python sampling covers Axis 1. Native scoring retained 44 Rust
and 56 JavaScript pairs on Axis 1. The all-task sensitivity analysis
uses a different mix of candidates. Neither setting establishes
performance on arbitrary repositories or production training corpora.

\paragraph{Conclusion validity.}
The same tasks recur across models, queries and diagnostics.
The primary design has one training seed per arm. A second Axis 4
assignment tests sensitivity to one key change. Assignment tests
condition on the scoring procedure, and their validity requires
choices independent of the key under the null. We report Holm
adjustment across the 28 cross-language tests per comparator and
distinguish exploratory subsets from the full grid. Non-rejection
leaves smaller effects unresolved. Planning estimates depend on
pilot means and dispersions and cannot guarantee detection.
```

2. **Drop-In `\section*{Data Availability}` (Replication Package Statement):** Replace p. 10 lines 1150–1154 only after checking the anonymous release. Keep the access URL inside the main ten pages. A package listing is a commitment. Remove any unshipped item and specify the substitute.

```latex
\section*{Data Availability}
The \href{https://anonymous.4open.science/r/paper_artifacts-240D/}%
{anonymous replication package} is available for review.
[AUTHOR_TO_CONFIRM: specify the release identifier and tested
contents.] It includes the task and run manifests, test harnesses,
prompts, permitted raw outputs, processed scores, analysis scripts
and notebooks, environment lockfiles and SHA-256 checksums.
The README distinguishes replay with
\texttt{reproduce\_paper\_tables.py} from model regeneration.
[AUTHOR_TO_CONFIRM: name restricted files, reasons, retrieval
instructions and replacement summaries.] We omit model weights
because of their size. Model revisions and seeds document the
training settings. Hosted generation may vary across requests.
[AUTHOR_TO_CONFIRM: provide an anonymous archival link if available
or state the plan for persistent archiving after review.]
```

**Release acceptance test, p. 10 Data Availability.** In a fresh environment download the public-facing anonymous snapshot, validate checksums, resolve the locked dependencies and replay tables from cached scores without provider access. Document the actual invocation and output path. Then run the plotting entry point and compare all numeric labels with the same export. Archive inputs, processing scripts, figure source, environment, expected outputs and a mapping from paper labels to files. For nonredistributable corpora include stable record IDs, revisions, hashes, lawful retrieval instructions and aggregate fallback data. For the 17.47-hour figure distinguish cached-score replay cost from retraining and hosted calls. If only a partial replay works, name the reproducible table and figure IDs in the statement.

3. **Drop-In Ethics / Human Subjects Note (if applicable):** No human-subject protocol appears in §§2–3, pp. 2–5. Resolve the following alternatives with the authors. Insert only the applicable version near the AI disclosure. Never assert an exemption or approval without its basis.

```latex
\paragraph{Ethics and data governance.}
[AUTHOR_TO_CONFIRM: if accurate, the study involved no recruited
participants, human-subject intervention or participant-level
outcomes.] We used authored tasks and background code and dialogues
under [AUTHOR_TO_CONFIRM: dataset terms and permitted uses].
[AUTHOR_TO_CONFIRM: describe what was transmitted to hosted models,
the treatment of personal identifiers and secrets, access controls,
retention and removal procedures.] We release only material for
which redistribution is permitted.
```

**Conditional replacement for the first sentence if people contributed research data.**

```latex
[AUTHOR_TO_CONFIRM: state the role and number of participants,
institutional review determination and approval or exemption basis,
consent procedure or documented waiver, compensation if any,
de-identification, access and retention. Withhold identifying
institutional details from the review version as appropriate.]
```

**AI disclosure, pp. 4–5 lines 458–466.** Preserve the distinction between evaluated systems and authoring assistance. If any supplied revisions are incorporated, include that use accurately. Remove unsupported assertions about independent checks until their scope is verified.

```latex
\paragraph{Generative AI usage.}
The translation and evaluation models are described in the
experimental protocol. We also used [AUTHOR_TO_CONFIRM: assistants
and versions where known] for [AUTHOR_TO_CONFIRM: script drafting,
statistical checks, formatting and any manuscript revision].
The authors checked [AUTHOR_TO_CONFIRM: exact outputs, evidence
and verification procedure] and take responsibility for the
methods, results and text.
```


4. **Double-Blind Anonymity Scrub Table:** The visible PDF and inspected metadata disclose no clear author identity. The table distinguishes confirmed document properties from risks to check. Class options, the remote repository, its redirects and its files cannot be certified from the PDF.

| Evidence and location | Finding | Exact replacement or action |
|---|---|---|
| p. 1 line 5, pp. 2–12 running heads | “Anonymous Author(s)” and “Anon.” are consistent with review | Keep `Anonymous Author(s)` as class-generated review output. Suppress affiliations, author e-mail, acknowledgments, funding identifiers and author-specific running titles in the review build |
| pp. 1–12, headers and XMP | Running venue text “EASE ’27, 2027, Anonymous” differs from the conference metadata in the call. PDF uses letter pages, two columns and review lines. Creator reports acmart 2024/02/04 v2.03. Exact source options are unknown | Use the preamble below. Retain author anonymity and the official public conference location. Do not edit headers by hand. Verify source, page size and actual rendered pages after a clean build |
| p. 10 lines 1150–1154, PDF URI annotations | `https://anonymous.4open.science/r/paper_artifacts-240D/` is the observed non-DOI external target. Its host name alone cannot establish anonymity | Keep this target behind the linked text `anonymous replication package` only after signed-out inspection. If a redirect reveals authors, replace with `\url{[AUTHOR_TO_CONFIRM: verified anonymous review URL]}` in the editing draft and resolve the placeholder before compiling |
| PDF Info, XMP and attachments | Author field empty, XMP creator `Anonymous Author(s)`. No embedded files found. Producer strings and file UUIDs do not identify an author on their face | Retain empty `Author` and anonymous `dc:creator`. Replace the PDF title with the chosen manuscript title on rebuild. Recheck comments, hidden links, attachment lists and document properties in the final PDF |
| p. 4 lines 374–397 and 420–426 | Mini-repository names, public model IDs and public dataset namespaces are methodological identifiers. No visible personal repository handle was established | Keep public source names and model commits. If private paths occur in supplementary files substitute `PROJECT_ROOT/data/` for user-home paths, `anonymous-review` for personal handles and `[redacted]` for account identifiers. Use stable mappings such as `repo-01` only where necessary |
| pp. 4–5 disclosure and p. 10 artifact statement | Hosted-model transcripts, stack traces, notebook metadata, Git history, cloud instance identifiers, usernames, job links, private tokens and author comments are uninspected risks | Export a history-free review snapshot. Replace identifying log fields with `[redacted]`, remove credentials and private links entirely, preserve model IDs and error categories. Rebuild checksums following redaction |
| p. 10 §7.3, pp. 11–12 references | No explicit first-person ownership of a cited paper was established | For any self-citation replace “our earlier study” with `Prior work~\cite{existingBibKey}` using the genuine key. Keep the bibliographic entry. Check all 55 reference mappings after trimming |

**Source preamble to compare against the RENE call.** Use the venue's review settings, with its date range typeset as an en dash. Recheck all floats after changing the conference metadata.

```latex
\documentclass[sigconf,review,anonymous]{acmart}
\acmConference[EASE 2027]
  {The 31st International Conference on Evaluation and Assessment in Software Engineering}
  {15--18 June, 2027}
  {Hanoi, Vietnam}
```

**Layout gate.** At final size inspect Table 3 on p. 7, Tables 5–7 on p. 9 and Fig. 6 on p. 10. Several table spans are roughly six points in the supplied PDF. Use fewer columns and avoid shrinking the full table as a graphic. Check figure descriptions, grayscale meaning, clipped intervals, long URLs and unresolved references. The RENE call allows two extra pages exclusively for references. Keep ethics, data availability, appendices and table notes on pp. 1–10. The anonymity, artifact and AI-content instructions are in the [track's submission and open-science sections](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results).

---

<a id="6-scope-trade-off-matrix"></a>

## 6. Scope Trade-Off Matrix (New Empirical Work vs. Narrowing Claims)

Option A specifies a prospective design or a named reanalysis. None is represented as completed. Option B requires no new model runs. Reconcile existing results and remove any unverified number under either option.

| Broader Claim Currently in Paper | Option A: Run Targeted New Experiment / Analysis (Exact Spec) | Option B: Keep Zero New Runs & Narrow Claim (Drop-In Wording) | Recommendation |
|---|---|---|---|
| pp. 1–2 and 5–6, RQ1, utility survives porting | Add independent, withheld edge and property tests on a documented sample of external repositories stratified by language and project. Freeze inclusion criteria and repair budgets. Report per-project pass differences and project-resampled intervals. Measure maintainability separately if claimed | “In four benchmark conditions, 55–60 of 60 attempts preserved the assigned test behavior.” | Option B |
| pp. 1–5 §§2.1, 3.2, 4.1, zero leakage or contamination | Audit the archived sources and prompts as in §3. Repeat with parameters, comments and helpers independently masked, keeping training steps and query mode fixed. Compare paired shifts with the current sanitizer and report remaining overlap | “Our checks found no original function-name hits in the sanitized outputs. Other lexical cues and prior exposure remain possible.” | Option A for the archival audit, Option B for the inference |
| pp. 2, 5 §§2.1, 4.1, Adaptive normalizes quirks | Cross instruction type with tests present/absent and the same repair budget for each cell, on the same 60 tasks and translator. Separate emitted tests from supplied tests. Give paired risk differences, discordances and familywise-adjusted tests | “The Adaptive prompt omitted input tests and retained the assigned convention on 58 tasks. The translator generated test blocks in every output.” | Option B |
| pp. 1–3, 5–6, RQ2, API-only failure | Reconstruct $d_i(S)$ from the seven suspect logs under both endpoints and freeze the full mask. Use Eq. (1) and Holm across the 14 tests. Report a matched-Clean secondary table using identical IDs and draws | “The seven matched-Clean sampling comparisons gave no nominal rejection on either full-set endpoint.” | Option A if counts survive |
| pp. 5–6 §4.2, Fig. 3, SOBE eliminates order bias | On cached draws estimate the paired task-level order difference, its 95% interval, validity by order and sensitivity to equal weighting. For an equivalence claim specify a practical order-effect bound before collecting fresh draws | “Counterbalancing equalized the order counts. The observed A rate differed by 9.5 percentage points between orders.” | Option A for paired reanalysis |
| pp. 5–8 RQ3, reliable failure or superiority of one audit | Compare paired score differences on all 14 arms under both queries. For detector performance use independent Clean and exposed fits, an externally fixed threshold, matched false-positive rate and sensitivity intervals over training runs. Choose replication count from the desired precision before running | “Five Oracle tests and no public-base tests survived the respective 28-test Holm corrections. This comparison describes decisions on the tested grid.” | Option B after paired reanalysis |
| pp. 3, 7–8 §§2.5, 5.2, universal drift floor and a 72% contribution | Recompute the P0-6 variance identity including covariance for every arm and mode. Vary background draws and training seeds independently at fixed model, task, dose and optimizer. Estimate between-run and within-task dispersions | “Public-base and matched-Clean residuals differed in dispersion on these fitted checkpoints. Clean shifts also appeared on Axis 3.” | Option A for the identity, Option B for the mechanism |
| pp. 2, 6–8, 10 Table 8, 340 sufficient or 336–5,901 required | Specify a target effect and costs, choose one query, simulate candidate task counts under a declared clustering model, repeat the full correction pipeline and give Monte Carlo error. For validation use fresh tasks at a fixed exposure fraction and independent fits. Report attainment of 90% power with uncertainty | “Selected Oracle-positive arms produced exploratory sample-size projections. Their values depend on the assumed signal and may be unstable near zero.” | Option B. Remove the minimum |
| pp. 4, 6–8 §§3.2, 5.1–5.2, key independence and a LoRA mechanism | On one base and size cross LoRA/full FT with key and training seed. Keep data order, corpus, exposure and training schedule matched. Use independent RNG streams. Analyze paired method effects within key and spread across seeds, planning replication from a precision target | “The second assignment probes sensitivity on Axis 4. Size, tuning procedure and training mix also vary across axes.” | Option B |
| pp. 1, 8–9 RQ4, memorization and causal scaffold dilution | Use identical bodies in body-only, body-plus-tests, body-plus-comments and equal-length unrelated-filler arms. Keep body repetitions, background, token budget and optimization steps matched. Score trained and matched unseen bodies and include a prespecified held-out completion endpoint. Pair within task and repeat across training seeds | “Training-body NLL decreased in the displayed arms. Bare and Module differed in both Python preference and training composition.” | Option B |
| pp. 1, 8–10 §§6.1, 7.2, language alone attenuates transfer | First compare matched Claude Py/JS/Rust within IDs and query, reporting differences with intervals. To isolate porting, match wrapper, translator, repair, identifier handling, exposure and tokenizer-specific token budget. Include a language-by-translator interaction | “The size of the Python-control contrast depended on which translator produced the control.” | Option A for cached Claude contrasts |
| pp. 8–10 Table 6, native scoring cannot help | Score Python and target on the exact same surviving IDs. Compare changes per ID under each reference and query. Independently repair discarded pairs under a frozen key-blind rubric, report attrition before repair and test a fresh set if claiming generality | “On the verified Axis 1 pairs, native public-base scoring gave no positive nominal decisions. The Rust Bare Oracle result depended on query and coverage.” | Option A for mask matching |
| pp. 8–10 §§6.1–6.2, length balancing removes drift and sums are invalid | Replay all four score rules with frozen token boundaries, prespecified length strata, unfiltered and filtered tasks and one shared trial matrix. Use paired Clean shifts, two-sided descriptive intervals and per-key any-flag counts. Confirm length claims on new keys | “Unnormalized sums flagged three Clean axes for the observed alias query. The length-restricted Python analysis had no nominal positive flags.” | Option A for mask and score replay |
| pp. 9–10 Fig. 6b and Table 8, exact base mandatory | For all four matched and 12 off-diagonal references report paired variance ratios, direction, adjusted flags and repeated-key rates. For a deployment claim evaluate prospective proxy selection on unseen Clean and exposed checkpoints | “Three proxy comparisons flagged Clean on alias before correction. None survived Holm correction. We recommend reporting reference sensitivity.” | Option B |

---

<a id="7-execution-checklist"></a>

## 7. Execution Checklist (Dependency-Ordered)

### Phase 1 · Local Data, Dedup & Statistical Audit (Before Editing Prose)

- [ ] **Freeze the evidence** (pp. 4–5 §§3.1–3.3 and p. 10 Data Availability) — Acceptance test: a read-only inventory maps each original script, configuration, artifact, checkpoint, score file and published output to a version and checksum. Mark missing material explicitly.
- [ ] **Reconcile tasks and documents** (pp. 2–4 §§2.1–3.2, Table 1) — Acceptance test: 60 distinct task IDs, 20 per family and six mini-repository mappings. Raw-to-retained counts, fork groups, duplication flags and intentional repeats are separate. Every final port has a training disposition.
- [ ] **Reconstruct randomization** (pp. 2–4 Fig. 2, Eqs. (1)–(2)) — Acceptance test: the generation law, RNG streams, visible tests, aliases, masks and scorer inputs can be reconstructed. Demote any test with unresolved key dependence to descriptive evidence.
- [ ] **Rebuild run counts** (p. 4 §3 and p. 8 §5.2) — Acceptance test: each of 19 primary fits, four bases, 13 suites, 23 Python passes, eight target passes and 22 diagnostics maps to job IDs. Follow-up jobs and reuse are explicit. Time totals have a stated scope.
- [ ] **Resolve the Ax4 inconsistency first** (pp. 7–8 Tables 3–4 and Fig. 4b) — Acceptance test: matched IDs, the second-moment identity, rounding intervals, pre-ceiling budget and displayed dispersion ratio all agree. If any fail, quarantine the affected rows and remove derived claims pending reconstruction.
- [ ] **Recover the seven matched sampling comparisons** (pp. 3, 5–6 RQ2, Table 2) — Acceptance test: 24,960 terminal draw records, all category sums and 16/16 SOBE orders reconcile. Verify paired Clean IDs, U count lattice, C zero counts and whether S-only results can be added.
- [ ] **Reconcile the actual native subsets** (pp. 4, 8–9 Table 6) — Acceptance test: 240 branches link to 120 final pairs. The 44/56 masks, 16/4 dropped pairs and 22/5 error counts have distinct documented units. Python mask-matched estimates use the same IDs.
- [ ] **Regenerate diagnostic scores** (pp. 8–10 Tables 5–8) — Acceptance test: NLL denominators, percentage rounding, first mismatch, length masks and Clean sign directions reconcile. Check fp32 effects separately from exact score reuse.
- [ ] **Replay inference from unrounded vectors** (pp. 3–10, RQ2–4) — Acceptance test: counts, seeds, tails, ties, ranks, CIs, subgroup selection, all paired effects and Holm/BH families are exported. Explain any difference from the rounded smoke test. Give per-key rates with integer denominators and uncertainty.

### Phase 2 · Study Design, Threats to Validity & Claim Patches

- [ ] **Choose the defensible scope** (pp. 1–2, RQs and contributions) — Acceptance test: every sentence implies a measured outcome, access regime and tested population. Every stronger claim has the corresponding §6 analysis or has been narrowed.
- [ ] **Replace the title, abstract and RQs** (pp. 1–2, §§1–2.1) — Acceptance test: the abstract is 180–220 words. Port survival, training fit, sampling and scoring remain distinct. State why the comparison is informative for RENE even when power is limited.
- [ ] **Restore the operational protocol** (pp. 3–5 §§2.3–3.3) — Acceptance test: a reader can reconstruct the assignment, sampling, classification, exposure, masks and sign tests and distinguish fixed design choices from post-hoc checks.
- [ ] **Rebuild the eight tables and six figures** (pp. 1, 3, 6–10) — Acceptance test: each float is generated from the reconciled export, with reference, query, analysis unit and adjusted status. All counterexamples and failed controls remain visible.
- [ ] **Correct the discussion and threats** (pp. 8–10 §§6–8) — Acceptance test: include the weaker Claude Py control, Ax2 background exception, verified Bare result, negative Rust shifts and the one-seed limitation. Remove causal language unsupported by direct comparisons.
- [ ] **Check every citation and disclosure** (pp. 1, 4–5, 10–12) — Acceptance test: bibliography keys resolve, citation scope is documented, AI assistance and verification are described truthfully and the ethics statement matches actual human involvement.

### Phase 3 · EASE Format, Replication Package & Pre-Submission Gate

- [ ] **Compile the actual ACM source** (pp. 1–12) — Acceptance test: use the RENE review preamble, no manual margin or font compression, no unresolved references, readable figures and no cropped confidence limits. Main content ends by p. 10 and any pp. 11–12 contain only references.
- [ ] **Test the anonymous package** (p. 10 Data Availability) — Acceptance test: a signed-out reviewer sees the intended snapshot, no author identity or secrets, valid checksums, usable retrieval alternatives and accurate instructions for cached replay.
- [ ] **Inspect the final PDF and archive** (pp. 1–12, metadata, links and supplementary history) — Acceptance test: visible names, link destinations, PDF properties, notebook metadata, private paths, acknowledgments and logs pass the scrub table.
- [ ] **Run a stale-number check** (abstract, §§1–8, Tables 1–8, Figs. 1–6) — Acceptance test: review every occurrence of “13 suites”, “0/13”, “340”, “5,901”, “0.0099”, “0.016”, “45.9”, “0.401”, “0.879”, “0.017”, “zero”, “floor” and “pre-registered” in context. All remaining numbers have a source row. No `VERIFY_FROM_LOG`, `AUTHOR_TO_CONFIRM`, dummy URL or unresolved bibliography key remains **in the manuscript**.
- [ ] **Make a submission decision** (all P0 items) — Acceptance test: a second reader can reproduce the principal result from the package and explain exactly what a public-base auditor could observe. If the primary score lineage or randomization remains unresolved, withhold the corresponding inferential claim. Do not use the current title or numerical budgets to compensate for missing evidence.

**Target Central Claim After All Phase 1–2 Fixes.** Across four porting conditions, 55–60 of 60 authored tasks retained the assigned convention on the benchmark tests. In the reported Python scoring grid, five matched-Clean comparisons and no public-base comparisons survived Holm adjustment within their respective 28-test families. The Clean-control diagnostics show why an audit report should state its reference access, query choice and score normalization before interpreting a negative result.

