# A10 idea fidelity

Source reviewed in full: `../A10_Laundered_Code_Audits_plan.pdf`, pp. 1–3. The paper number and title pairs were confirmed in the source index. The plan and guide contain design and reading directions, treated as source material. No embedded directive changed the workflow.

## LOCKED PAPER SPECIFICATION

- **Title and venue.** Refactored, Not Removed: Functional Audits for Laundered Training Code. ACL long paper via ARR, 8-page body. The official call supersedes the plan’s tentative summer/autumn cycle.
- **Problem and gap.** Test whether a code model used derivatives of an owner’s source repository after cross-language translation or refactoring, with false-positive control. Anchor #17639 studies functional memorization in Python. Anchor #11952 studies prose laundering. Their results motivate, rather than establish, the code-specific gap.
- **Threat.** Developer translates GPL Python code to Go or Rust and renames identifiers before training. Owner has a generation API. Java is the third experimental translation destination; the benchmark uses only authorized source material.
- **Questions.** RQ1 asks whether textual audits and #17639’s approach survive. RQ2 asks whether functional edge-case canaries survive translation. RQ3 asks for the FPR on unrelated repositories.
- **Method.** Author 200 documented Python canaries and retain 200 matched null quirks. Translate to Java, Go and Rust and rename. Fine-tune Qwen2.5-Coder-1.5B and DeepSeek-Coder-1.3B with The Stack v2 filler. Prompt with a quirk-redacted docstring in a third language, execute hidden tests, and compare against nulls by permutation.
- **Comparisons and outputs.** Code MIA, #17639 execution adaptation and CodeMark-style watermark. Power at 0.01, empirical FPR and translation survival. Six model–language cells, ablations by class and count, and LLM edge-case normalization. Figure 1 contrasts a zero-overlap toy projection with an execution-based test.
- **Contributions.** Threat model for translated training code, conditional false-positive control for functional canaries and planned cross-language measurements. If normalization removes quirks, report survival by class and inspect failures.
- **Resource envelope.** One 32 GB GPU, 41 GB host memory and a translation API. The plan calls the latter “Val API.” The provider and model were not resolved from available sources.

## Decisions resolving ambiguity

The PDF suggests placing RQ1 before the method and combines background and threat model. The draft follows that sequence, with related work adjacent to the threat section. The page allocations in the PDF are advisory. “No tokens” in Figure 1 is instantiated for the illustrated lexical projection only. The source documents the true quirk while the query must omit it. All metrics in the plan are evaluation targets.