# Tannins — CS 559 class project submission package

Built like prior HA packages (`HA*_submission/` + zip): report, presentation,
contributions, metrics/figures, and runnable ML scripts.

## Start here

1. Open **`index.html`** (links to the live site + local files), or go straight to:
   - Live site: https://lwetherhold.github.io/Tannins/
   - Full untruncated package tabs: https://lwetherhold.github.io/Tannins/#/submit
2. Report (IEEE two-column): `docs/generated_report/tannins_ieee.docx` (Word) · `.pdf` · `.tex` · `.md`
3. Slides: `docs/generated_presentation/Tannins_CS559_presentation.pptx`

## Contents

| Path | What |
| --- | --- |
| `index.html` | Entry page with live-site links (HA-style) |
| `docs/generated_report/` | IEEE **two-column** draft: Word (from course template), PDF, LaTeX, Markdown |
| `docs/generated_presentation/` | Brand cover, slides source, and six timed sections |
| `docs/statement_of_contributions.md` | Team members and contribution details |
| `docs/project_checkin1/response1.txt` | Supplied project check-in response |
| `ml/results/`, `ml/figures/`, `src/data/labResults.json` | Numbers & plots cited in the report |
| `ml/*.py` | Reproduce Phase-1 + detection-crop experiments |

## Course template files

The IEEE blank template stays local under `docs/ieee_format/`. Use it to polish the
final graded PDF if required; this zip ships the filled draft (Word + TeX + MD).

## Reproduce (short)

Run these commands from the repository checkout with the local frames and annotations described in `ml/README.md`.

```bash
pip install -r ml/requirements.txt
python ml/prepare_detection_dataset.py
python ml/verify_detection_crops.py
python ml/train_detect_hog_svm.py
python ml/train_detect_cnn.py
```

Repo: https://github.com/lwetherhold/Tannins

Rebuild:

```bash
python scripts/build_presentation_pptx.py
python scripts/build_report_docx.py
python scripts/build_submission_package.py
```
