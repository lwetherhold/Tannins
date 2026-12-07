"""Build IEEE two-column Word report from the course trans_jour.docx template.

Uses official template styles + 2-column section settings from:
  docs/ieee_format/format/trans_jour.docx

    python scripts/build_report_docx.py
"""

from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "docs" / "ieee_format" / "format" / "trans_jour.docx"
OUT = ROOT / "docs" / "report" / "tannins_ieee.docx"
FIG = ROOT / "ml" / "figures"

TITLE = "Tannins: Multi-Species Aquarium Animal Identification for Ethical Care Guidance"
AUTHORS = "[Author Name 1] and Adelina [Last Name]"
ABSTRACT = (
    "Abstract—Aquarium keepers often receive incomplete or misleading species advice "
    "from retail sources. We present Tannins, a web application that identifies aquarium "
    "animals in a photograph and redirects the user to a standalone ethical care guide. "
    "We first complete a Phase-1 classical-versus-deep comparison on whole-image African "
    "dwarf frog vs. Neocaridina shrimp classification (302 images): HOG+SVM reaches 68.9% "
    "test accuracy (macro-F1 0.60), while fine-tuned ResNet-18 reaches 91.1% (macro-F1 0.90) "
    "under a near-duplicate-aware train/val/test split. We then extend toward the product "
    "goal—multi-species identification—using 1,300 padded ground-truth crops from 421 owner "
    "and partner frames spanning 11 classifier classes. On the same crop split, multi-class "
    "HOG+SVM is weak under severe imbalance (56.8% accuracy, macro-F1 0.17), while ResNet-18 "
    "achieves 87.3% accuracy and macro-F1 0.83. The multi-class crop model is exported to "
    "ONNX for in-browser Scan inference with click-through care guides. Limitations include "
    "class imbalance, GT-crop rather than full-frame detection metrics, and unfinished "
    "species coverage."
)
KEYWORDS = (
    "Index Terms—aquarium species recognition, HOG+SVM, ResNet-18, transfer learning, "
    "ethical husbandry, ONNX"
)


def clear_body(doc: Document) -> None:
    """Remove body content but keep final sectPr (margins/columns from IEEE template)."""
    body = doc.element.body
    for child in list(body):
        if child.tag == qn("w:sectPr"):
            continue
        body.remove(child)


def add_p(doc: Document, text: str, style: str) -> None:
    p = doc.add_paragraph(text)
    try:
        p.style = doc.styles[style]
    except Exception:
        p.style = doc.styles["Normal"]


def add_heading1(doc: Document, text: str) -> None:
    add_p(doc, text.upper(), "Heading 1")


def add_heading2(doc: Document, text: str) -> None:
    # IEEE template uses Heading 2 for subsections
    add_p(doc, text, "Heading 2")


def add_text(doc: Document, text: str) -> None:
    add_p(doc, text, "Text")


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    try:
        table.style = "Table Grid"
    except Exception:
        pass
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            table.rows[r + 1].cells[c].text = val
    doc.add_paragraph()


def try_picture(doc: Document, path: Path, caption: str) -> None:
    if not path.is_file():
        return
    add_text(doc, caption)
    try:
        doc.add_picture(str(path), width=Inches(3.2))
    except Exception as err:
        add_text(doc, f"(Could not embed figure: {err})")
    doc.add_paragraph()


def main() -> None:
    if not TEMPLATE.is_file():
        raise SystemExit(
            f"Missing IEEE Word template: {TEMPLATE}\n"
            "Unzip course format.zip into docs/ieee_format/ first."
        )

    # Start from official two-column template so styles + w:cols=2 are preserved.
    shutil.copy2(TEMPLATE, OUT)
    doc = Document(str(OUT))
    clear_body(doc)

    add_p(doc, TITLE, "Title")
    add_p(doc, AUTHORS, "Authors")
    add_p(doc, ABSTRACT, "Abstract")
    add_p(doc, KEYWORDS, "Index Terms")

    add_heading1(doc, "Introduction")
    add_text(
        doc,
        "Misidentified livestock and shop-card husbandry contribute to poor welfare in home "
        "aquaria. Tannins aims to map a tank photograph to species identities and then to "
        "standalone care-guide pages (not an embedded panel inside the scanner UI). Ideal "
        "inputs are single, centered individuals; real photos often contain clutter and "
        "multiple animals, so localization-aware modeling is required.",
    )
    add_text(
        doc,
        "This paper reports (i) a graded Phase-1 frog-vs-shrimp baseline comparing HOG+SVM "
        "and ResNet-18, and (ii) a multi-species crop classification stage that supports live "
        "Scan predictions beyond binary frog/shrimp. Live demo: "
        "https://lwetherhold.github.io/Tannins/.",
    )

    add_heading1(doc, "Task Description")
    add_text(
        doc,
        "Input. An RGB photograph of an aquarium animal or tank scene. Output. One or more "
        "species labels with confidence, plus navigation to a care guide for the predicted "
        "species. Learning setting. Supervised multi-class recognition; Phase 1 is binary "
        "whole-image classification; Phase 2 uses padded bounding-box crops with taxonomy "
        "merges (e.g., dumbo guppy→male guppy for training while preserving original labels "
        "on disk). Deployment. Static React site on GitHub Pages; live CNN via ONNX Runtime "
        "Web; labeling tool for box annotation.",
    )

    add_heading1(doc, "Major Challenges and Solutions")
    for bullet in [
        "Labeling cost / multi-animal frames — Built a local /label tool with per-box classes, "
        "hotkeys, and padded crop export; completed boxes on 302 owner frames and ingested "
        "partner annotations.",
        "Taxonomy consistency — Adopted partner fish-detect classes in labelClasses.json; "
        "merge look-alikes for training via classifierId; keep Endlers separate.",
        "Near-duplicate leakage — Phase 1 groups near-duplicates (average hash) into one split.",
        "Class imbalance — Neo/shrimp dominate crop counts; use class-weighted losses / "
        "balanced SVM options; report macro-F1, not accuracy alone.",
        "Browser constraints — Export int8 ONNX (~11 MB) for Pages; full-frame YOLO deferred.",
        "Care UX — Guides are full-page routes opened from Scan (including new-tab).",
    ]:
        add_text(doc, "• " + bullet)

    add_heading1(doc, "Method")
    add_heading2(doc, "Phase 1: Whole-image Frog vs. Shrimp")
    add_text(
        doc,
        "Images (384 px long side) are labeled from filename prefixes. HOG features feed a "
        "linear SVM selected on validation. ResNet-18 is ImageNet-initialized, fine-tuned "
        "with AdamW, cosine schedule, augmentation, and class weights; best epoch chosen by "
        "validation macro-F1.",
    )
    add_heading2(doc, "Phase 2: Multi-species Padded Crops")
    add_text(
        doc,
        "Owner boxes.json and partner annotations yield padded (10%) crops. Frames are split "
        "70/15/15 so all crops from one frame share a split. Classical baseline: HOG+SVM over "
        "11 classifierId classes. Deep baseline: ResNet-18 fine-tuned 8 epochs on the same "
        "crops; best validation macro-F1 epoch evaluated once on test. The deep crop model is "
        "exported to ONNX for Scan.",
    )

    add_heading1(doc, "Experiments")
    add_heading2(doc, "Datasets")
    add_text(
        doc,
        "Phase 1: 302 images (103 frog / 199 shrimp), 244 near-duplicate groups, seed 42, "
        "target 70/15/15. Phase 2: 1,300 crops from 421 frames (owner + partner); "
        "train/val/test crops 905/182/213; classes include African dwarf frog, Neocaridina, "
        "betta, guppies (male/female/Endler; dumbo merged to male), platies, tetras, kuhli "
        "loach, zebra danio.",
    )
    add_heading2(doc, "Metrics")
    add_text(
        doc,
        "Accuracy, macro-F1, per-class precision/recall, confusion matrices; Phase 1 also "
        "reports 95% accuracy CI. Detection mAP is deferred (GT-crop ID is not a "
        "sliding-window detector).",
    )
    add_heading2(doc, "Major Results")
    add_table(
        doc,
        ["Model", "Accuracy", "Macro-F1"],
        [
            ["Phase 1 HOG+SVM", "0.689", "0.602"],
            ["Phase 1 ResNet-18", "0.911", "0.900"],
            ["Phase 2 crop HOG+SVM", "0.568", "0.165"],
            ["Phase 2 crop ResNet-18", "0.873", "0.825"],
        ],
    )
    add_text(
        doc,
        "Phase 1 confirms a large classical–deep gap on the binary task. Phase 2 shows HOG "
        "fails to separate rare fish classes under imbalance, while ResNet-18 recovers strong "
        "macro-F1 (best epoch 6 of 8). Qualitatively, failures concentrate on small/rare "
        "classes (e.g., Endler, golden tetra) and cluttered whole-frame uploads that are not "
        "tight crops.",
    )
    try_picture(doc, FIG / "confusion_cnn_test.png", "Fig. 1. Phase-1 ResNet-18 test confusion.")
    try_picture(doc, FIG / "cnn_curves.png", "Fig. 2. Phase-1 CNN training/validation curves.")

    add_heading2(doc, "Analysis")
    add_text(
        doc,
        "Transfer learning and class weighting matter when minority aquarium classes are "
        "scarce. GT crops simplify localization but inflate optimism relative to a true "
        "detector. Partner and owner domains differ (tank vs. framed livestock), contributing "
        "to residual error.",
    )

    add_heading1(doc, "Conclusion")
    add_text(
        doc,
        "Tannins demonstrates a reproducible classical vs. deep Phase-1 baseline and a "
        "multi-species crop classifier wired to ethical care guides in the browser. Future "
        "work: full-frame detection with mAP, more balanced data (e.g., celestial pearl danio; "
        "deferred ghost/pinocchio shrimp), multi-seed evaluation, and care-guide fact-checking.",
    )

    add_heading1(doc, "Acknowledgment")
    add_text(
        doc,
        "Course project for CS 559. Partner annotations from Adelina's fish-detect dataset. "
        "Live site: https://lwetherhold.github.io/Tannins/ ; submission package: "
        "https://lwetherhold.github.io/Tannins/#/submit .",
    )

    add_heading1(doc, "References")
    refs = [
        "[1] N. Dalal and B. Triggs, “Histograms of oriented gradients for human detection,” CVPR, 2005.",
        "[2] K. He et al., “Deep residual learning for image recognition,” CVPR, 2016.",
        "[3] J. Deng et al., “ImageNet: A large-scale hierarchical image database,” CVPR, 2009.",
        "[4] C. Cortes and V. Vapnik, “Support-vector networks,” Machine Learning, 1995.",
        "[5] ONNX Runtime, “ONNX Runtime documentation,” Microsoft, 2024.",
        "[6] S. van der Walt et al., “scikit-image: image processing in Python,” PeerJ, 2014.",
    ]
    for r in refs:
        add_text(doc, r)

    # Verify two-column setting survived
    for i, section in enumerate(doc.sections):
        cols = section._sectPr.find(qn("w:cols"))
        n = cols.get(qn("w:num")) if cols is not None else "?"
        print(f"section {i}: columns={n}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"Wrote IEEE two-column Word draft: {OUT}")


if __name__ == "__main__":
    main()
