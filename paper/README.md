# EASE 2027 RENE Full Paper — LaTeX Manuscript Package

**Title:** *Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code*  
**Target Track:** EASE 2027 — Reproducibility and Negative Results (RENE) Track (Full Paper: $\le 10$ pages main content + up to $2$ pages references, double-blind review)  
**Template:** Official ACM `acmart` (`\documentclass[sigconf,anonymous,review]{acmart}`)

## Quick Compilation (Overleaf / TeX Live)
1. Upload `02_latex_source.zip` (or the contents of `paper/`) to Overleaf as a new project.
2. Set Compiler to **pdfLaTeX** and Main document to `main.tex`.
3. Click **Recompile**. All 6 pure LaTeX (PGFPlots/TikZ) figures, 7 tables, and 55 BibTeX references compile cleanly with `acmart.cls` and `ACM-Reference-Format.bst` into a 12-page PDF (10 pages main body ending with Section 8 Conclusion, Pages 11–12 strictly References).

## Package Structure
- `main.tex` — Root ACM `acmart` (`sigconf,anonymous,review`) document
- `references.bib` — 55 peer-reviewed citations
- `sections/` — Modular paper sections (`01_introduction.tex` through `07_discussion_threats.tex`)
- `tables/` — 7 `booktabs` LaTeX tables (`tab1`–`tab7`) verified against raw JSONs
- `figures/` — **Pure LaTeX (PGFPlots/TikZ `.tex`) figures**: `tikz_styles.tex`, `fig_gap_evidence.tex`, `fig_pipeline.tex`, `fig1_blackbox_sobe.tex`, `fig2_four_axis_noise_floor.tex`, `fig3_memorization_transfer_gap.tex`, and `fig4_pitfalls_llr_crossref.tex`

## Verification & Pre-Submission Status
- [x] Double-blind anonymity verified (`anonymous,review` enabled; zero author/institution/IP/handle leaks).
- [x] All numbers in prose, tables, and figures verified directly against raw JSON logs via `script/pilot/reproduce_paper_tables.py`.
- [x] Page budget verified: main body (including Table 7 and Section 8 Conclusion) finishes within **Page 10**, and References start at **Page 11** and finish on **Page 12**.
- [x] Anonymous replication link included in Section 8 (Conclusion).
