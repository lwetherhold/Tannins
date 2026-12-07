"""Build docs/presentation/Tannins_CS559_presentation.pptx from slides + figures."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "presentation" / "Tannins_CS559_presentation.pptx"
FIG = ROOT / "ml" / "figures"
EX = ROOT / "public" / "examples"
SHOW = ROOT / "public" / "label-showcase" / "images"


def set_run(run, size=18, bold=False, color=(40, 28, 20)):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*color)
    run.font.name = "Calibri"


def add_title(slide, text, top=0.35, size=28):
    box = slide.shapes.add_textbox(Inches(0.5), Inches(top), Inches(9), Inches(0.7))
    p = box.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=True)


def add_bullets(slide, lines, left=0.55, top=1.15, width=9.0, height=4.5, size=16):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = 0
        run = p.add_run()
        run.text = line
        set_run(run, size=size)
        p.space_after = Pt(8)


def add_pic(slide, path: Path, left, top, width=None, height=None):
    if not path.is_file():
        return False
    kwargs = {"left": Inches(left), "top": Inches(top)}
    if width is not None:
        kwargs["width"] = Inches(width)
    if height is not None:
        kwargs["height"] = Inches(height)
    slide.shapes.add_picture(str(path), **kwargs)
    return True


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])  # blank


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # 1 Title / task
    s = blank(prs)
    add_title(s, "Tannins: Species ID → Ethical Care Guide", size=30)
    add_bullets(
        s,
        [
            "CS 559 · identify aquarium animals from a photo, then open a standalone care guide",
            "Ideal input: one centered individual · real photos often cluttered / multi-animal",
            "Not frog-vs-shrimp-only as the product — multi-species path + Phase-1 Lab baseline",
            "Team: [Your name], Adelina [Last name]",
        ],
        top=1.3,
    )
    add_pic(s, SHOW / "own_frog_018.jpg", 6.6, 4.6, width=1.5)
    add_pic(s, SHOW / "own_shrimp_004.jpg", 8.2, 4.6, width=1.5)

    # 2 Dataset
    s = blank(prs)
    add_title(s, "Dataset")
    add_bullets(
        s,
        [
            "Phase 1: 302 whole images (ADF vs Neocaridina), near-dup groups, 70/15/15",
            "Phase 2: 1,300 padded GT crops from 421 frames (owner + partner)",
            "11 classifierId classes (dumbo→male guppy; Endlers separate)",
            "Sources: personal, iNaturalist, Roboflow neo, Adelina fish-detect",
        ],
        width=5.2,
    )
    add_pic(s, FIG / "confusion_hog_svm_test.png", 5.6, 1.2, width=4.0)

    # 3 Methods
    s = blank(prs)
    add_title(s, "Methods — classical vs deep")
    add_bullets(
        s,
        [
            "Phase 1 whole-image: HOG+SVM  vs  ResNet-18 (ImageNet fine-tune)",
            "Phase 2 multi-species crops: HOG+SVM  vs  ResNet-18 (same split)",
            "Val for model selection; test scored once",
            "Live Scan: multi-class crop ResNet → ONNX → care-guide page",
        ],
        width=5.0,
    )
    add_pic(s, FIG / "cnn_curves.png", 5.4, 1.15, width=4.2)

    # 4 Results
    s = blank(prs)
    add_title(s, "Major results")
    add_bullets(
        s,
        [
            "Phase 1 HOG+SVM:  acc 0.69 · macro-F1 0.60",
            "Phase 1 ResNet-18: acc 0.91 · macro-F1 0.90",
            "Crop HOG+SVM:     acc 0.57 · macro-F1 0.17  (imbalance)",
            "Crop ResNet-18:   acc 0.87 · macro-F1 0.83  ← product path",
            "Deep models win both stages; crop HOG fails rare fish classes",
        ],
        width=5.1,
    )
    add_pic(s, FIG / "confusion_cnn_test.png", 5.5, 1.2, width=4.1)

    # 5 Success / failure
    s = blank(prs)
    add_title(s, "Success and failure cases")
    add_bullets(
        s,
        [
            "Works: clear neo/ADF; many partner fish crops; Scan → open guide",
            "Fails: rare classes (Endler, golden tetra…); cluttered whole-tank uploads",
            "GT crops help ID but are not full-frame mAP detection yet",
        ],
        top=1.05,
        height=1.6,
        size=15,
    )
    # Phase-1 failure collage + examples
    add_pic(s, FIG / "failures_comparison.png", 0.5, 2.7, width=4.6)
    add_pic(s, EX / "own_frog_038.jpg", 5.3, 2.7, width=2.1)
    add_pic(s, EX / "own_shrimp_055.jpg", 7.6, 2.7, width=2.1)

    # 6 Ablation / tuning (extra technical)
    s = blank(prs)
    add_title(s, "Sensitivity / ablation (Phase 1)")
    add_pic(s, FIG / "tuning_hog_svm.png", 0.4, 1.2, width=4.5)
    add_pic(s, FIG / "cnn_ablation.png", 5.1, 1.2, width=4.5)

    # 7 Future work
    s = blank(prs)
    add_title(s, "Future work")
    add_bullets(
        s,
        [
            "Full-frame detector + mAP (not only GT crops)",
            "More balanced data (celestial pearl danio; deferred ghost / pinocchio shrimp)",
            "Multi-seed evaluation; care-guide fact-check; license cleanup",
        ],
        top=1.4,
    )

    # 8 Takeaways / demo
    s = blank(prs)
    add_title(s, "Takeaways")
    add_bullets(
        s,
        [
            "Classical vs deep comparison completed (Phase 1 Lab)",
            "Multi-species crop CNN enables ID → standalone care guide",
            "Live site: multi-class ONNX on Scan (not frog/shrimp-only)",
            "Next bottleneck: true detection + class balance",
        ],
        top=1.3,
    )
    add_pic(s, SHOW / "frog_inat_011.jpg", 6.5, 4.4, width=1.5)
    add_pic(s, SHOW / "own_frog_045.jpg", 8.1, 4.4, width=1.5)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
