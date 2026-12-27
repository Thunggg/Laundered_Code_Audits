# EASE 2027 RENE Full Paper — LaTeX Manuscript Package

**Title:** *Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code*  
**Target Track:** EASE 2027 — Reproducibility and Negative Results (RENE) Track (Full Paper: 10 pages main body + up to 2 pages references, double-blind review)  
**Template:** Official ACM `acmart` (`\documentclass[sigconf,anonymous,review]{acmart}`)

## Quick Compilation on Overleaf (Recommended)
1. Open Overleaf -> **New Project** -> **Upload Project** -> select `a10_ease2027_rene_paper_v3_all_tex.zip`.
2. Ensure Compiler is set to **pdfLaTeX** (default on Overleaf) and Main document is `main.tex`.
3. Click **Recompile**. All 4 vector PDF figures (`figures/*.pdf`), 7 JSON-verified LaTeX tables (`tables/*.tex`), and 26 BibTeX entries (`references.bib`) compile cleanly out of the box with `acmart.cls` and `ACM-Reference-Format.bst`.

## Package Structure
- `main.tex` — Root ACM `acmart` (`sigconf,anonymous,review`) document
- `references.bib` — 26 canonical peer-reviewed citations
- `sections/` — Modular paper sections (`01_introduction.tex` through `07_discussion_threats.tex`)
- `tables/` — 7 `booktabs` LaTeX tables (`tab1`–`tab6` auto-generated from raw JSONs + `tab7` pitfalls/guidelines taxonomy)
- `figures/` — **100% pure LaTeX (PGFPlots/TikZ `.tex`) figures**: `tikz_styles.tex`, `fig_gap_evidence.tex`, `fig_pipeline.tex`, `fig1_blackbox_sobe.tex`, `fig2_four_axis_noise_floor.tex`, `fig3_memorization_transfer_gap.tex`, and `fig4_pitfalls_llr_crossref.tex` (zero pre-compiled PDFs; compiles natively in Overleaf with exact document fonts)

## Pre-Submission Checklist (EASE 2027 RENE)
- [x] Double-blind anonymity verified (`anonymous,review` enabled; zero author/institution/IP/handle leaks).
- [x] All numbers in prose, tables, and figures verified directly against `a10_ease2027_full_results.zip` and `a10_ease2027_rene_diag_results.zip`.
- [ ] On Overleaf, confirm main body (through Conclusion) finishes within **10 pages** and references fit within **2 additional pages**.
- [ ] Add anonymous replication link (e.g., anonymous Zenodo / OSF / GitHub mirror containing the 60 canaries, harnesses, JSON logs, and figure/table script) in `sections/07_discussion_threats.tex` (Conclusion) before final submission (`01/03/2027`; Abstract due `22/02/2027`).
