# SoutheastCon 2027 NourishOS paper package

Double-blind draft for IEEE SoutheastCon 2027 Track 6, regular paper (6 pages maximum in the included-registration format).

## Files

- `main.tex` — manuscript source, anonymized for double-blind review.
- `main.pdf` — compiled 6-page IEEE two-column draft.
- `references.bib` — public-source bibliography.
- `figures/` — PDF figures copied from the reproducible analysis output.
- `IEEEtran.cls`, `IEEEtran.bst` — IEEE conference typesetting files copied from the TeX Live publishers package so the draft compiles without a full IEEEtran installation.
- `xurl.sty` — URL line-breaking package copied from TeX Live for portable compilation of bibliography links.

## Build

```bash
cd papers/southeastcon2027
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

The current build is exactly 6 pages. Before submission, remove this README from the upload package and verify the manuscript in SoutheastCon's Ex Ordo portal. Author identities must remain absent from the review manuscript.

## Reproducing the analysis

```bash
python3 scripts/analyze_southeastcon2027.py
python3 -m pytest tests/test_southeastcon_analysis.py -q
```

Outputs are written to `analysis/southeastcon2027/`, including `analysis_summary.json`, `provenance_report.md`, deterministic and Monte Carlo sensitivity tables, per-tract rank stability, and figure source files.
