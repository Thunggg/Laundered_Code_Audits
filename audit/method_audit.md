# Method audit

| Item | Definition and assumption | Draft status and follow-up |
| --- | --- | --- |
| Exposure unit | Repository × fixed endpoint × preregistered run protocol | Directly known in paired trained branches. Ambiguous attribution for a third-party endpoint. |
| Label-blind pair outcomes | One returned program must pass all ordinary tests and all tests for one variant. Take union of hits across four completions. | Scorer validates all attempt records. Blinded prompt/fixture review is pending for the study bank. |
| Randomization | $T=\sum_i(R_i-N_i)$; test upper binomial tail for the number of favorable discordances, conditional on design and unlabeled scores. | Derivation included. Guarantee is over fair independent release assignments under no-access and conditional invariance. Shared output dependence is permitted. Tie handling covered in the smoke test. |
| Finite resolution | Minimum one-sided p-value is $2^{-d}$; at least seven discordances are required to reach 0.01. | Consequence of the exact tail, used to anticipate low-exposure failures. |
| Baseline rank | Conservative upper rank across independent negative calibration audits and the tested unit. | Required exchangeability and at least 99 units per stratum. Unattainable scores stay blank. Need feasible and matched calibration corpus. |
| Power | Rejection count over complete exposed units, higher is better. | Report six primary cells and three individual training seeds. No empirical power estimate available. |
| FPR | Rejection count over unrelated evaluation units, lower is better. | Four contexts per seed/model. Reused clusters must be retained. Counts summarized separately by model and route. |
| Translation survival | Ordinary-correct and quirk-retaining translations divided by all attempts, higher is better. Secondary ratio conditions on ordinary correctness. | Every translation counted once. Pipeline distinguishes upstream, compile and execution statuses. |
| Word overlap | Jaccard of identifier/keyword sets, with a recorded failure denominator. | Exact toy value verified. No aggregate overlap estimates. |
| RQ1 contrasts | Within-model/seed translated minus original power for each fixed detector. | Interpretation conditions on meaningful original power and retained ordinary behavior. |
| RQ2 contrasts | Nested registered canary budgets, per-class survival, adaptive versus preservation. | With three training seeds, descriptive estimates and ranges are primary. Check that normalization does not sacrifice ordinary correctness. |
| Comparison inference | Seed-block permutation under a prespecified paired sharp and exchangeable null; three seeds yield coarse resolution. | Descriptive at this budget. No inferential superiority claim. |
| Multiple testing | Holm step-down when an operational claim selects among routes. | Single route fixed in primary analysis. Register family and access assumptions before a multi-route audit. |
| Exact binomial intervals | Clopper–Pearson only for genuinely independent negative audits. | Prospective zero-rejection calculation. Main correlated panels use counts and cluster labels. |
| Cost | $mK$ queries and at most $mK$ build-and-test jobs, exact test computed in $O(d)$ arithmetic operations. | Analytic counts. Runtime and memory estimates await pilot. |

The largest unresolved empirical risks are label leakage, poorly transferable test representations, low base endpoint exposure, and expensive calibration at 1% FPR.