# IEEE format templates (course `format.zip`)

Put the unzipped course **IEEE format package** here:

```
docs/ieee_format/
  README.md          ← this file (tracked)
  …LaTeX / Word files from format.zip…   ← local only
```

## Why here

- Keeps the blank course template next to our report drafts in `docs/report/`.
- Easy to find when pasting `docs/report/tannins_ieee.md` / `.tex` into the official template.
- Not a graded deliverable — the assignment only requires the **finished** IEEE report (PDF/DOCX), not the blank `format.zip`.

## Do not ship this in the submission zip

`format.zip` / template files are **gitignored** (same policy as HAs: ship the finished report, not the blank template). Rebuild the student package with:

```bash
python scripts/build_submission_package.py
```

That writes `Tannins_submission.zip` and mirrors the reviewable package to `public/submission/` for the live **Submit** page.
