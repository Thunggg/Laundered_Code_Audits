# Figure quality audit

The 150 dpi manuscript previews in `figure_previews/` were inspected against the supplied references’ 26 corresponding 110 dpi figure pages. Figure panels, line styles, contrast, label readability and captions were checked visually. Grayscale checks used desaturated previews and line-style distinctions. The manuscript contains no illustrative trend lines in unmeasured cells.

| Source and label | Page | Width | Icons | Arrows routed cleanly | Arrow on text | Text overlap | Print labels | Shared palette | Grayscale readable | Caption finding | PNG inspected | Reference comparison | Fix applied | Result |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `fig_overview.tex`, `fig:overview` | 2 | Full | None | Yes | No | No | Yes | Yes | Yes | Yes | Yes | #17639 Fig. 1 | Equal panel geometry, labeled third-language path and page-2 placement | Pass |
| `fig_gap_evidence.tex`, `fig:gap` | 4 | Single | None | N/A | No | No | Yes | Yes | Yes | Yes | Yes | #11952 Fig. 3 and #17639 Fig. 12 | Increased vertical separation between Rust heading and snippet | Pass |
| `fig_pipeline.tex`, `fig:pipeline` | 6 | Full | None | Yes | No | No | Yes | Yes | Yes | Yes | Yes | #11952 Fig. 2 | Distinct owner and developer roles with labeled boundaries | Pass |
| `fig_threat_model.tex`, `fig:threat` | 11 | Full | None | Yes | No | No | Yes | Yes | Yes | Yes | Yes | #11952 Fig. 2 | Routed API access through an upper lane | Pass |
| `fig_experimental_setup.tex`, `fig:setup` | 11 | Full | None | Yes | No | No | Yes | Yes | Yes | Yes | Yes | #11952 Fig. 2 | Separate branch-level and audit-level outputs | Pass |
| `pgfplots_results.tex`, `fig:sweeps` | 12 | Full | None | N/A | No | No | Yes | Yes | Yes | Yes | Yes | #11952 Figs. 4–5 and #17639 Fig. 7 | Aligned top panels, printed pending status and checked populated layout separately | Pass for current placeholder and layout |

Tables 1–2 and Algorithm 1 were inspected on their rendered pages. A temporary complete synthetic input matrix exercised both populated tables and all four populated plot panels. The populated build had zero overfull boxes. Only the pending results are included in the delivered PDF.