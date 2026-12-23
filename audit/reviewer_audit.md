# Reviewer audit

## Scope and contributions

The draft follows A10, the ACL protocol for auditing cross-language or refactoring laundering of a code model's training repository. Its three claims are a threat model with matched branches, an owner-randomized functional audit with conditional false-positive control, and a proposed measurement plan across three destinations and two checkpoints. A toy example establishes possibility of lexical mismatch and execution agreement. It supplies no evidence of an empirical cross-language advantage.

The novelty distinction is meaningful if the full experiment demonstrates both translation survival and API detectability with valid calibration. Meeus et al. provide the execution comparison, LaunderBench the matching logic, and CodeMark/CoProtector/DuCodeMark the active protection comparisons. The manuscript keeps these families distinct and puts DuCodeMark and DeCoMa in context. The searchable record did not establish an exact predecessor. The proximity of dataset watermarking and black-box code attribution leaves a medium-high novelty risk.

## Likely reviewer questions

- **Validity of attribution.** What prevents leakage through translation provider retention, public mirrors, changed docstrings, benchmark contamination or endpoint routing? The formal test addresses a fixed no-access null. The experiment must show label-blind prompt construction and matched control histories.
- **Representation.** Are the two variants genuinely acceptable implementations of the same public contract? A contract that implies a policy, or an unstable type adapter, can erase signal or bias an arm. Show a blinded review and report by language and quirk class.
- **Calibration.** Low-FPR baselines require many more independent negatives than the primary three-seed matrix. Incomplete thresholds must remain unavailable. Three seeds constrain inference about performance differences, even if the repository-level randomization test is valid.
- **Threat realism.** Controlled small-model LoRA on isolated functions establishes a clean exposure contrast. The protocol leaves realistic repository depots, dependencies and foundation pretraining unresolved. Keep interpretation within controlled exposure.
- **Normalization.** Loss of an edge policy after translation, lack of learning during training and failure to generate in the audit language produce similar audit failures. The planned stage-wise analysis distinguishes these observations, without claiming to identify a mediation effect.
- **Artifact maturity.** The end-to-end synthetic check verifies registration, execution-result handling, p-values and export. The full bank, multilingual sandbox adapters, baseline adapters, calibrated training runs and measured outcomes remain necessary.

## Final checks

The anonymous PDF includes the required Limitations section and a separate Ethics Statement. The primary diagram is on page 2. The manuscript labels pending results visibly and provides the matched comparison protocol. See venue compliance, figure quality, citation consistency and the submission TODO for the precise verification status. Submitting the present result-free protocol as a completed empirical ACL paper would leave the three empirical questions unanswered.