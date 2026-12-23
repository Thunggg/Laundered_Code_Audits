# ACL 2027 and ARR compliance

Verified on 24 November 2026. The ACL 2027 main-paper call specifies a final eligible ARR deadline of January 4, 2027 at 11:59 p.m. AoE. This replaces the summer/autumn assumption in the idea plan. The commitment link/date should be checked before submission. [ACL 2027 call](https://2027.aclweb.org/calls/main/)

| Rule | Status | Evidence |
| --- | --- | --- |
| Official kit and review mode | Pass | `acl.sty` and `acl_natbib.bst` copied unchanged from acl-org/acl-style-files commit `d5adc823ff0f80f98c80405ca0ab66c68e684409`. Article 11 pt, `review` option. The current style sets the bibliography style automatically. [Official kit](https://github.com/acl-org/acl-style-files/tree/d5adc823ff0f80f98c80405ca0ab66c68e684409) |
| A4, Times, two columns, standard geometry | Pass | Verified 595.276 × 841.89 pt A4. Kept template margins, baseline, font rules and caption spacing. |
| Body at most 8 pages | Pass | Body begins p. 1 and conclusion ends p. 7, so 7 body pages. 12 total with back matter. |
| Dedicated Limitations before references | Pass | Unnumbered, p. 7. No body content follows it. |
| Ethics discussion at end | Pass | Unnumbered Ethics Statement starts p. 8. |
| Responsible NLP checklist | Draft provided | `venue_checklist.md`. Complete the online form once evidence and disclosure are finalized. |
| Citations and bibliography | Pass | Natbib commands and the official `acl_natbib` style. References start p. 8. |
| Same-PDF appendices after references | Pass | `\appendix`, first appendix starts p. 10. |
| Expected body order | Pass | Introduction, Background, Related Work, Task and Threat Model, gap and construction/method, protocol, analysis, conclusion. Method houses construction and RQ1 appears before it as the plan suggests. |
| Figure widths and placement | Pass | One column or full measure; Figure 1 on p. 2. |
| Two-way anonymization | Pass for PDF | Empty Author PDF metadata and anonymous review title block. No acknowledgements, identifying links or author affiliation in the PDF. Review supplemental files separately for anonymization. |
| Build and manuscript integrity | Pass | `latexmk -pdf` succeeds. Zero errors, overfull boxes, unresolved cross-references, unresolved citations or duplicate labels. Underfull box diagnostics appear in the review build. |
| Submission readiness | Pending | Complete empirical data, citations/provider checks, artifact and disclosure approvals and final venue checks. [ARR call](https://aclrollingreview.org/cfp) |

The ARR call asks for software and data to be archived separately if supplied. The local project also includes reference figures and internal audits, which are project material for the author. [ARR call and supplementary materials](https://aclrollingreview.org/cfp)