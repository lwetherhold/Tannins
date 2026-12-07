# Tannins — CS 559 class project submission package

Built like prior HA packages (`HA*_submission/` + zip): report, presentation,
contributions, metrics/figures, and runnable ML scripts. Full website + data live
in the GitHub repo (link below) if this zip is too large for Canvas.

## Contents

| Path | What |
| --- | --- |
| `docs/report/` | IEEE-style report draft (`.md` + `.tex`) — paste into course template |
| `docs/presentation/Tannins_CS559_presentation.pptx` | 8-slide deck with figures |
| `docs/statement_of_contributions.md` | Team contributions (fill names/%) |
| `docs/class_project_instructions.*` | Official assignment text |
| `ml/results/`, `ml/figures/`, `src/data/labResults.json` | Numbers & plots cited in the report |
| `ml/*.py` | Reproduce Phase-1 + detection-crop experiments |

## Live site (untruncated)

Open **Submit** on the deployed Tannins site (`#/submit`). Assets are mirrored to
`public/submission/` so the grader can read the full report, figures, metrics,
presentation, contributions, and source without a truncated zip view.

## Do **not** expect `format.zip` here

The IEEE `format.zip` is the **course template** (LaTeX/Word). Keep it locally under
`docs/ieee_format/` (gitignored except README). Use it to produce the final PDF/DOCX;
we do **not** redistribute the blank template inside the project zip.

## Reproduce (short)

```bash
pip install -r ml/requirements.txt
python ml/prepare_detection_dataset.py   # needs local boxes.json + partner_raw
python ml/train_detect_hog_svm.py
python ml/train_detect_cnn.py
# Phase-1 Lab: see ml/README.md
```

Live site: https://lwetherhold.github.io/Tannins/  
Submit tabs: https://lwetherhold.github.io/Tannins/#/submit  
Repo: https://github.com/lwetherhold/Tannins

Rebuild this package:

```bash
python scripts/build_presentation_pptx.py
python scripts/build_submission_package.py
```
