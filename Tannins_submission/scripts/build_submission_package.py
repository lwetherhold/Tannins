"""Assemble Tannins_submission/ + zip in the same style as CS559 HA1–HA3 packages.

Pattern from your HAs:
  - named folder Tannins_submission/
  - report drafts + presentation
  - code pointers / README how to run
  - results JSON + selected figures
  - statement of contributions
  - assignment instructions (not the IEEE format.zip template)
  - zip at repo root

    python scripts/build_submission_package.py
"""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "Tannins_submission"
ZIP = ROOT / "Tannins_submission.zip"


def copy_file(src: Path, dest: Path) -> None:
    if not src.is_file():
        print(f"skip missing: {src}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)


def copy_tree_files(src: Path, dest: Path, patterns: tuple[str, ...]) -> None:
    if not src.exists():
        return
    dest.mkdir(parents=True, exist_ok=True)
    for pat in patterns:
        for f in src.glob(pat):
            if f.is_file():
                shutil.copy2(f, dest / f.name)


def main() -> None:
    if PKG.exists():
        shutil.rmtree(PKG, ignore_errors=True)
    PKG.mkdir(parents=True)

    # Docs / deliverables
    for rel in [
        "docs/report/tannins_ieee.md",
        "docs/report/tannins_ieee.tex",
        "docs/presentation/slides.md",
        "docs/presentation/Tannins_CS559_presentation.pptx",
        "docs/statement_of_contributions.md",
        "docs/class_project_instructions.md",
        "docs/class_project_instructions.txt",
        "docs/PRODUCT.md",
        "docs/ai_tool_log.md",
        "README.md",
        "TODO.md",
        "ml/README.md",
        "ml/requirements.txt",
    ]:
        copy_file(ROOT / rel, PKG / rel)

    # Results (metrics the report cites)
    copy_tree_files(ROOT / "ml" / "results", PKG / "ml" / "results", ("detect_*.json", "test_metrics.json", "train_summary.json"))
    copy_tree_files(ROOT / "ml" / "results" / "cnn", PKG / "ml" / "results" / "cnn", ("cnn_eval.json", "experiments.json", "*_history.json"))
    copy_tree_files(ROOT / "ml" / "splits", PKG / "ml" / "splits", ("detect_summary.json", "summary.json", "detect_manifest.csv", "manifest.csv"))
    copy_tree_files(ROOT / "ml" / "figures", PKG / "ml" / "figures", ("*.png",))
    copy_file(ROOT / "src" / "data" / "labResults.json", PKG / "src" / "data" / "labResults.json")
    copy_file(ROOT / "src" / "data" / "labelClasses.json", PKG / "src" / "data" / "labelClasses.json")

    # Selected code for reproducibility (full repo is on GitHub; package stays reviewable)
    for rel in [
        "ml/prepare_dataset.py",
        "ml/train_hog_svm.py",
        "ml/evaluate.py",
        "ml/train_cnn.py",
        "ml/run_cnn_experiments.py",
        "ml/evaluate_cnn.py",
        "ml/export_site.py",
        "ml/export_onnx.py",
        "ml/prepare_detection_dataset.py",
        "ml/train_detect_hog_svm.py",
        "ml/train_detect_cnn.py",
        "ml/export_detect_onnx.py",
        "ml/common.py",
        "ml/cnn_common.py",
        "scripts/build_presentation_pptx.py",
        "scripts/build_submission_package.py",
        "package.json",
    ]:
        copy_file(ROOT / rel, PKG / rel)

    readme = PKG / "SUBMISSION_README.md"
    readme.write_text(
        """# Tannins — CS 559 class project submission package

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

## Do **not** expect `format.zip` here

The IEEE `format.zip` is the **course template** (LaTeX/Word). Use it on your machine
to format the final PDF/DOCX; we do **not** redistribute the template inside the
project zip (same approach as HAs: ship the finished report, not the blank template).

## Reproduce (short)

```bash
pip install -r ml/requirements.txt
python ml/prepare_detection_dataset.py   # needs local boxes.json + partner_raw
python ml/train_detect_hog_svm.py
python ml/train_detect_cnn.py
# Phase-1 Lab: see ml/README.md
```

Live site: https://lwetherhold.github.io/Tannins/  
Repo: https://github.com/lwetherhold/Tannins

Rebuild this package:

```bash
python scripts/build_presentation_pptx.py
python scripts/build_submission_package.py
```
""",
        encoding="utf-8",
    )

    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for f in PKG.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(ROOT))
    print(f"Wrote {PKG}")
    print(f"Wrote {ZIP} ({ZIP.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
