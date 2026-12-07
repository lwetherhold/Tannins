# IEEE format templates (course `format.zip`)

Unzipped course package lives here:

```
docs/ieee_format/
  README.md                 ← this file (tracked)
  format/
    trans_jour.docx         ← Word journal template
    IEEEtran/
      IEEEtran.cls
      bare_conf.tex         ← use this skeleton for our conference-style report
      bare_jrnl.tex         ← journal skeleton (optional)
      …
```

## How to finish the graded PDF/DOCX

1. **LaTeX (preferred for our draft):** start from `format/IEEEtran/bare_conf.tex` structure. Our content is already in `docs/report/tannins_ieee.tex` (`\documentclass[conference]{IEEEtran}`). Copy `IEEEtran.cls` next to that file (or set `TEXINPUTS=../ieee_format/format/IEEEtran//;`), fill author names, then `pdflatex`.
2. **Word:** open `format/trans_jour.docx` and paste from `docs/report/tannins_ieee.md` (tighten to ≤8 pages, 12 pt, single spacing, two-column as required).

## Do not ship this folder in Canvas zip

Template files are gitignored except this README. Rebuild the student package with:

```bash
python scripts/build_submission_package.py
```
