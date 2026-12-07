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


LIVE = "https://lwetherhold.github.io/Tannins/"
SUBMIT = "https://lwetherhold.github.io/Tannins/#/submit"
REPO = "https://github.com/lwetherhold/Tannins"


def write_index_html(dest: Path) -> None:
    """HA-style entry HTML: open this first → live site + local file links."""
    dest.write_text(
        f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Tannins — CS 559 submission package</title>
  <style>
    :root {{
      --abyss: #090403; --depths: #160905; --tea: #f0d3a0; --foam: #f7ebd6;
      --foam-dim: #d8c3a4; --amber: #c67a38; --wood: #3a1a0e; --line: rgba(255,214,160,.2);
    }}
    body {{ margin:0; font-family: Georgia, "Times New Roman", serif; background:
      radial-gradient(1200px 600px at 20% -10%, #3a1a0e 0%, transparent 55%),
      linear-gradient(180deg, #160905, #090403); color: var(--foam); min-height:100vh; }}
    main {{ max-width: 720px; margin: 0 auto; padding: 2.5rem 1.25rem 4rem; }}
    .kicker {{ letter-spacing:.12em; text-transform:uppercase; font-size:.75rem; color:var(--tea);
      font-family: Calibri, sans-serif; }}
    h1 {{ font-size: clamp(2.4rem, 6vw, 3.4rem); margin:.35rem 0 0.6rem; font-weight:700; }}
    p {{ line-height:1.55; color:var(--foam-dim); }}
    .card {{ background: rgba(40,16,8,.55); border:1px solid var(--line); border-radius:1.2rem;
      padding:1.1rem 1.2rem; margin:1rem 0; }}
    a.btn {{ display:inline-block; margin:.25rem .45rem .25rem 0; padding:.55rem 1rem;
      border-radius:999px; text-decoration:none; font-family:Calibri,sans-serif; font-size:.95rem; }}
    a.primary {{ background:var(--foam); color:var(--abyss); font-weight:700; }}
    a.ghost {{ border:1px solid var(--line); color:var(--foam); }}
    code {{ color:var(--tea); }}
    ul {{ color:var(--foam-dim); line-height:1.6; }}
  </style>
</head>
<body>
  <main>
    <div class="kicker">CS 559 · submission package</div>
    <h1>tannins</h1>
    <p>Open the <strong>live site</strong> for the full untruncated package (report, slides, figures,
      labeled dataset with boxes, code) — same role as HA <code>index.html</code> galleries.</p>
    <p>
      <a class="btn primary" href="{SUBMIT}">Open live Submit package</a>
      <a class="btn ghost" href="{LIVE}">Tannins home</a>
      <a class="btn ghost" href="{REPO}">GitHub repo</a>
    </p>
    <div class="card">
      <div class="kicker">local files in this zip</div>
      <ul>
        <li><a href="docs/report/tannins_ieee.docx">Report (Word, IEEE 2-col)</a> ·
            <a href="docs/report/tannins_ieee.pdf">PDF</a> ·
            <a href="docs/report/tannins_ieee.tex">LaTeX</a> ·
            <a href="docs/report/tannins_ieee.md">Markdown</a></li>
        <li><a href="docs/presentation/Tannins_CS559_presentation.pptx">Presentation (PPTX)</a></li>
        <li><a href="docs/statement_of_contributions.md">Statement of contributions</a></li>
        <li><a href="SUBMISSION_README.md">Package README</a></li>
      </ul>
    </div>
    <p style="font-size:.9rem">Live: <a href="{LIVE}">{LIVE}</a><br/>
      Submit tabs: <a href="{SUBMIT}">{SUBMIT}</a></p>
  </main>
</body>
</html>
""",
        encoding="utf-8",
    )


def write_readme(dest: Path) -> None:
    dest.write_text(
        f"""# Tannins — CS 559 class project submission package

Built like prior HA packages (`HA*_submission/` + zip): report, presentation,
contributions, metrics/figures, and runnable ML scripts.

## Start here

1. Open **`index.html`** (links to the live site + local files), or go straight to:
   - Live site: {LIVE}
   - Full untruncated package tabs: {SUBMIT}
2. Report (IEEE two-column): `docs/report/tannins_ieee.docx` (Word) · `.pdf` · `.tex` · `.md`
3. Slides: `docs/presentation/Tannins_CS559_presentation.pptx`

## Contents

| Path | What |
| --- | --- |
| `index.html` | Entry page with live-site links (HA-style) |
| `docs/report/` | IEEE **two-column** draft: Word (from course template), PDF, LaTeX, Markdown |
| `docs/presentation/Tannins_CS559_presentation.pptx` | Tannins-themed 8-slide deck |
| `docs/statement_of_contributions.md` | Team contributions (fill names/%) |
| `docs/class_project_instructions.*` | Official assignment text |
| `ml/results/`, `ml/figures/`, `src/data/labResults.json` | Numbers & plots cited in the report |
| `ml/*.py` | Reproduce Phase-1 + detection-crop experiments |

## Do **not** expect `format.zip` here

The IEEE blank template stays local under `docs/ieee_format/`. Use it to polish the
final graded PDF if required; this zip ships the filled draft (Word + TeX + MD).

## Reproduce (short)

```bash
pip install -r ml/requirements.txt
python ml/prepare_detection_dataset.py
python ml/train_detect_hog_svm.py
python ml/train_detect_cnn.py
```

Repo: {REPO}

Rebuild:

```bash
python scripts/build_presentation_pptx.py
python scripts/build_report_docx.py
python scripts/build_submission_package.py
```
""",
        encoding="utf-8",
    )


def _clear_dir(path: Path) -> None:
    """Best-effort clear (OneDrive/Windows can lock empty dirs after rmtree)."""
    if not path.exists():
        path.mkdir(parents=True, exist_ok=True)
        return
    for child in sorted(path.rglob("*"), reverse=True):
        try:
            if child.is_file() or child.is_symlink():
                child.unlink()
            elif child.is_dir():
                child.rmdir()
        except OSError as err:
            print(f"warn: could not remove {child}: {err}")
    try:
        if path.exists() and not any(path.iterdir()):
            path.rmdir()
    except OSError:
        pass
    path.mkdir(parents=True, exist_ok=True)


def sync_public_submission() -> None:
    """Flat mirror for Vite/Pages: public/submission/{report,presentation,figures,results,code}/."""
    _clear_dir(PUBLIC)

    copy_file(ROOT / "docs" / "report" / "tannins_ieee.md", PUBLIC / "report" / "tannins_ieee.md")
    copy_file(ROOT / "docs" / "report" / "tannins_ieee.tex", PUBLIC / "report" / "tannins_ieee.tex")
    copy_file(ROOT / "docs" / "report" / "tannins_ieee.docx", PUBLIC / "report" / "tannins_ieee.docx")
    copy_file(ROOT / "docs" / "report" / "tannins_ieee.pdf", PUBLIC / "report" / "tannins_ieee.pdf")
    copy_file(
        ROOT / "docs" / "presentation" / "slides.md",
        PUBLIC / "presentation" / "slides.md",
    )
    copy_file(
        ROOT / "docs" / "presentation" / "Tannins_CS559_presentation.pptx",
        PUBLIC / "presentation" / "Tannins_CS559_presentation.pptx",
    )
    write_index_html(PUBLIC / "index.html")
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
        "docs/report/tannins_ieee.docx",
        "docs/report/tannins_ieee.pdf",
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

    write_index_html(PKG / "index.html")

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
        "scripts/build_report_docx.py",
        "scripts/build_ieee_pdf.py",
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
