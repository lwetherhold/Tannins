"""Assemble Tannins_submission/ + zip + public/submission/ for the live site.

Pattern from CS559 HA1–HA3 packages:
  - named folder Tannins_submission/ + zip at repo root
  - report, presentation, contributions, metrics/figures, code
  - live Pages copy under public/submission/ (flat, untruncated tabs on /submit)
  - assignment instructions (not the IEEE format.zip template)

    python scripts/build_submission_package.py
"""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "Tannins_submission"
ZIP = ROOT / "Tannins_submission.zip"
PUBLIC = ROOT / "public" / "submission"

CODE_SCRIPTS = [
    "prepare_detection_dataset.py",
    "train_detect_hog_svm.py",
    "train_detect_cnn.py",
    "export_detect_onnx.py",
    "prepare_dataset.py",
    "train_hog_svm.py",
    "evaluate.py",
    "train_cnn.py",
    "evaluate_cnn.py",
    "export_site.py",
    "common.py",
    "cnn_common.py",
]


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


def write_readme(dest: Path) -> None:
    dest.write_text(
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
""",
        encoding="utf-8",
    )


def sync_public_submission() -> None:
    """Flat mirror for Vite/Pages: public/submission/{report,presentation,figures,results,code}/."""
    if PUBLIC.exists():
        shutil.rmtree(PUBLIC, ignore_errors=True)
    PUBLIC.mkdir(parents=True)

    copy_file(ROOT / "docs" / "report" / "tannins_ieee.md", PUBLIC / "report" / "tannins_ieee.md")
    copy_file(ROOT / "docs" / "report" / "tannins_ieee.tex", PUBLIC / "report" / "tannins_ieee.tex")
    copy_file(
        ROOT / "docs" / "presentation" / "slides.md",
        PUBLIC / "presentation" / "slides.md",
    )
    copy_file(
        ROOT / "docs" / "presentation" / "Tannins_CS559_presentation.pptx",
        PUBLIC / "presentation" / "Tannins_CS559_presentation.pptx",
    )
    copy_file(
        ROOT / "docs" / "statement_of_contributions.md",
        PUBLIC / "statement_of_contributions.md",
    )
    copy_file(
        ROOT / "docs" / "class_project_instructions.md",
        PUBLIC / "class_project_instructions.md",
    )
    copy_tree_files(ROOT / "ml" / "figures", PUBLIC / "figures", ("*.png",))

    # Results JSON the Submit page tabs through
    for name in (
        "detect_cnn_train.json",
        "detect_hog_train.json",
        "test_metrics.json",
        "train_summary.json",
    ):
        copy_file(ROOT / "ml" / "results" / name, PUBLIC / "results" / name)
    copy_file(
        ROOT / "ml" / "splits" / "detect_summary.json",
        PUBLIC / "results" / "detect_summary.json",
    )
    copy_file(ROOT / "src" / "data" / "labResults.json", PUBLIC / "results" / "labResults.json")

    for name in CODE_SCRIPTS:
        copy_file(ROOT / "ml" / name, PUBLIC / "code" / name)

    # Dataset annotations (HA-style). Images stay in public/label-showcase/ (labeled + boxes only).
    showcase = ROOT / "public" / "label-showcase" / "manifest.json"
    if showcase.is_file():
        import json

        manifest = json.loads(showcase.read_text(encoding="utf-8"))
        dataset = {
            "note": (
                "Labeled frames with bounding boxes only (no unlabeled raw dumps). "
                "Browse overlays on the live Submit → Dataset tab; images under "
                "public/label-showcase/."
            ),
            "frame_count": len(manifest.get("annotations") or {}),
            "annotations": manifest.get("annotations") or {},
            "classes": manifest.get("classes") or {},
        }
        dest = PUBLIC / "dataset" / "annotations.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(dataset, indent=2), encoding="utf-8")
        copy_file(showcase, PUBLIC / "dataset" / "showcase_manifest.json")

    write_readme(PUBLIC / "SUBMISSION_README.md")
    print(f"Wrote {PUBLIC}")


def main() -> None:
    if PKG.exists():
        shutil.rmtree(PKG, ignore_errors=True)
    PKG.mkdir(parents=True)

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

    copy_tree_files(
        ROOT / "ml" / "results",
        PKG / "ml" / "results",
        ("detect_*.json", "test_metrics.json", "train_summary.json"),
    )
    copy_tree_files(
        ROOT / "ml" / "results" / "cnn",
        PKG / "ml" / "results" / "cnn",
        ("cnn_eval.json", "experiments.json", "*_history.json"),
    )
    copy_tree_files(
        ROOT / "ml" / "splits",
        PKG / "ml" / "splits",
        ("detect_summary.json", "summary.json", "detect_manifest.csv", "manifest.csv"),
    )
    copy_tree_files(ROOT / "ml" / "figures", PKG / "ml" / "figures", ("*.png",))
    copy_file(ROOT / "src" / "data" / "labResults.json", PKG / "src" / "data" / "labResults.json")
    copy_file(ROOT / "src" / "data" / "labelClasses.json", PKG / "src" / "data" / "labelClasses.json")

    for name in CODE_SCRIPTS + [
        "run_cnn_experiments.py",
        "export_onnx.py",
    ]:
        copy_file(ROOT / "ml" / name, PKG / "ml" / name)

    for rel in [
        "scripts/build_presentation_pptx.py",
        "scripts/build_submission_package.py",
        "package.json",
    ]:
        copy_file(ROOT / rel, PKG / rel)

    write_readme(PKG / "SUBMISSION_README.md")

    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for f in PKG.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(ROOT))
    print(f"Wrote {PKG}")
    print(f"Wrote {ZIP} ({ZIP.stat().st_size / 1e6:.1f} MB)")

    sync_public_submission()


if __name__ == "__main__":
    main()
