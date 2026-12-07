"""Build a Tannins-themed CS 559 deck (matches site colors / mood).

    python scripts/build_presentation_pptx.py
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import nsmap
from pptx.oxml import parse_xml
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "presentation" / "Tannins_CS559_presentation.pptx"
FIG = ROOT / "ml" / "figures"
EX = ROOT / "public" / "examples"
SHOW = ROOT / "public" / "label-showcase" / "images"

# Site tokens (src/styles.css)
ABYSS = RGBColor(0x09, 0x04, 0x03)
DEPTHS = RGBColor(0x16, 0x09, 0x05)
WOOD = RGBColor(0x3A, 0x1A, 0x0E)
PEAT = RGBColor(0x5A, 0x2A, 0x14)
RUST = RGBColor(0x9A, 0x4E, 0x1F)
AMBER = RGBColor(0xC6, 0x7A, 0x38)
TEA = RGBColor(0xF0, 0xD3, 0xA0)
TEA_DEEP = RGBColor(0xE0, 0xB3, 0x6A)
FOAM = RGBColor(0xF7, 0xEB, 0xD6)
FOAM_DIM = RGBColor(0xD8, 0xC3, 0xA4)
MOSS = RGBColor(0x7D, 0x9A, 0x68)
GLASS = RGBColor(0x28, 0x10, 0x08)

DISPLAY = "Georgia"
UI = "Calibri"


def solid(shape, color: RGBColor):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def rect(slide, left, top, width, height, color):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    solid(shape, color)
    # Softer corners
    try:
        shape.adjustments[0] = 0.12
    except Exception:
        pass
    return shape


def bar(slide, left, top, width, height, color):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    solid(shape, color)
    return shape


def paint_bg(slide):
    """Full-bleed abyss + peat top wash + tea accent strip."""
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(7.5)
    )
    solid(bg, ABYSS)
    # Send to back
    spTree = slide.shapes._spTree
    sp = bg._element
    spTree.remove(sp)
    spTree.insert(2, sp)

    wash = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(1.15)
    )
    solid(wash, DEPTHS)
    spTree.remove(wash._element)
    spTree.insert(3, wash._element)

    bar(slide, 0, 0, 10, 0.08, TEA_DEEP)
    bar(slide, 0, 7.42, 10, 0.08, AMBER)


def run_style(run, *, size=18, bold=False, color=FOAM, font=UI):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font


def textbox(slide, left, top, width, height):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    return box, tf


def set_para(p, text, *, size=18, bold=False, color=FOAM, font=UI, align=PP_ALIGN.LEFT, space_after=6):
    p.alignment = align
    p.space_after = Pt(space_after)
    # clear default empty run if needed
    if p.runs:
        run = p.runs[0]
        run.text = text
    else:
        run = p.add_run()
        run.text = text
    run_style(run, size=size, bold=bold, color=color, font=font)
    return run


def kicker(slide, text, left=0.55, top=0.22):
    _, tf = textbox(slide, left, top, 8.5, 0.35)
    set_para(tf.paragraphs[0], text.upper(), size=11, bold=True, color=TEA, font=UI, space_after=0)


def title(slide, text, left=0.55, top=0.48, width=9.0, size=30):
    _, tf = textbox(slide, left, top, width, 0.7)
    set_para(
        tf.paragraphs[0],
        text,
        size=size,
        bold=True,
        color=FOAM,
        font=DISPLAY,
        space_after=0,
    )


def bullets(slide, lines, left=0.7, top=1.35, width=8.6, height=4.8, size=17):
    _, tf = textbox(slide, left, top, width, height)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = 0
        set_para(p, f"•  {line}", size=size, color=FOAM_DIM, font=UI, space_after=10)


def chip(slide, text, left, top, width=1.7):
    shape = rect(slide, left, top, width, 0.38, WOOD)
    shape.line.color.rgb = TEA_DEEP
    shape.line.width = Pt(1)
    tf = shape.text_frame
    tf.word_wrap = False
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    set_para(tf.paragraphs[0], text, size=11, bold=True, color=TEA, align=PP_ALIGN.CENTER, space_after=0)
    tf.paragraphs[0].space_before = Pt(4)


def metric_card(slide, left, top, width, height, value, label):
    shape = rect(slide, left, top, width, height, GLASS)
    shape.line.color.rgb = TEA_DEEP
    shape.line.width = Pt(1.25)
    _, tf = textbox(slide, left + 0.12, top + 0.18, width - 0.2, height - 0.25)
    set_para(tf.paragraphs[0], value, size=26, bold=True, color=TEA, font=DISPLAY, space_after=2)
    p2 = tf.add_paragraph()
    set_para(p2, label, size=11, color=FOAM_DIM, font=UI, space_after=0)


def add_pic(slide, path: Path, left, top, width=None, height=None):
    if not path or not path.is_file():
        return False
    kwargs = {"left": Inches(left), "top": Inches(top)}
    if width is not None:
        kwargs["width"] = Inches(width)
    if height is not None:
        kwargs["height"] = Inches(height)
    slide.shapes.add_picture(str(path), **kwargs)
    return True


def framed_pic(slide, path: Path, left, top, width, height=None):
    """Dark rounded frame behind image."""
    h = height or width * 0.75
    frame = rect(slide, left - 0.06, top - 0.06, width + 0.12, h + 0.12, WOOD)
    frame.line.color.rgb = AMBER
    frame.line.width = Pt(1)
    return add_pic(slide, path, left, top, width=width, height=height)


def blank(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    paint_bg(slide)
    return slide


def first_existing(*paths: Path) -> Path | None:
    for p in paths:
        if p.is_file():
            return p
    return None


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    frog = first_existing(SHOW / "own_frog_018.jpg", SHOW / "own_frog_005.jpg", EX / "own_frog_038.jpg")
    shrimp = first_existing(SHOW / "own_shrimp_004.jpg", SHOW / "own_shrimp_001.jpg", EX / "own_shrimp_055.jpg")
    frog2 = first_existing(SHOW / "frog_inat_011.jpg", SHOW / "own_frog_045.jpg", EX / "own_frog_049.jpg")
    shrimp2 = first_existing(EX / "own_shrimp_055.jpg", SHOW / "own_shrimp_005.jpg")

    # —— 1 Title ——
    s = blank(prs)
    kicker(s, "CS 559 · Visual Perception and Learning")
    title(s, "tannins", size=54, top=1.5, left=0.7)
    _, tf = textbox(s, 0.7, 2.35, 6.2, 1.2)
    set_para(
        tf.paragraphs[0],
        "Photo in. Species out. Honest care guides.",
        size=22,
        bold=True,
        color=TEA,
        font=DISPLAY,
        space_after=8,
    )
    p = tf.add_paragraph()
    set_para(
        p,
        "Multi-species aquarium ID → standalone care guide.\nNot frog-vs-shrimp as the product — that stays Lab history.",
        size=15,
        color=FOAM_DIM,
        space_after=0,
    )
    chip(s, "Scan → guide", 0.7, 4.0, 1.55)
    chip(s, "HOG vs ResNet", 2.4, 4.0, 1.7)
    chip(s, "ONNX live", 4.25, 4.0, 1.4)
    _, tf = textbox(s, 0.7, 4.7, 5.5, 0.8)
    set_para(
        tf.paragraphs[0],
        "Team: [Your name] · Adelina [Last name]\nIdeal input: one centered individual",
        size=13,
        color=FOAM_DIM,
        space_after=0,
    )
    if frog:
        framed_pic(s, frog, 6.55, 1.55, 2.85, 2.85)
    if shrimp:
        framed_pic(s, shrimp, 7.55, 4.55, 1.9, 1.9)

    # —— 2 Dataset ——
    s = blank(prs)
    kicker(s, "Data")
    title(s, "Dataset")
    bullets(
        s,
        [
            "Phase 1: 302 whole images (ADF vs Neocaridina), near-dup groups, 70/15/15",
            "Phase 2: 1,300 padded GT crops from 421 labeled frames (owner + partner)",
            "11 classifierId classes · dumbo→male guppy · Endlers separate",
            "Sources: personal, iNaturalist, Roboflow neo, Adelina fish-detect",
        ],
        width=5.0,
        top=1.35,
        height=3.6,
        size=15,
    )
    metric_card(s, 0.7, 5.35, 2.0, 1.35, "421", "frames w/ boxes")
    metric_card(s, 2.9, 5.35, 2.0, 1.35, "1,300", "padded crops")
    metric_card(s, 5.1, 5.35, 2.0, 1.35, "11", "train classes")
    add_pic(s, FIG / "confusion_hog_svm_test.png", 5.9, 1.25, width=3.7)

    # —— 3 Methods ——
    s = blank(prs)
    kicker(s, "Approach")
    title(s, "Classical vs deep")
    # two glass cards
    rect(s, 0.55, 1.35, 4.35, 2.55, GLASS).line.color.rgb = TEA_DEEP
    _, tf = textbox(s, 0.75, 1.5, 4.0, 2.2)
    set_para(tf.paragraphs[0], "Phase 1 · whole image", size=14, bold=True, color=TEA, space_after=8)
    set_para(tf.add_paragraph(), "HOG + linear SVM", size=16, color=FOAM, space_after=4)
    set_para(tf.add_paragraph(), "vs ResNet-18 ImageNet fine-tune", size=16, color=FOAM, space_after=10)
    set_para(tf.add_paragraph(), "Binary ADF / Neocaridina Lab baseline", size=13, color=FOAM_DIM, space_after=0)

    rect(s, 5.1, 1.35, 4.35, 2.55, GLASS).line.color.rgb = AMBER
    _, tf = textbox(s, 5.3, 1.5, 4.0, 2.2)
    set_para(tf.paragraphs[0], "Phase 2 · padded crops", size=14, bold=True, color=TEA, space_after=8)
    set_para(tf.add_paragraph(), "HOG + SVM (11-class)", size=16, color=FOAM, space_after=4)
    set_para(tf.add_paragraph(), "vs ResNet-18 on same crops", size=16, color=FOAM, space_after=10)
    set_para(tf.add_paragraph(), "Product path → ONNX Scan → care guide", size=13, color=FOAM_DIM, space_after=0)

    bullets(
        s,
        [
            "Val for selection; held-out test scored once",
            "Live site: multi-class crop ResNet in the browser (not frog/shrimp-only)",
        ],
        top=4.2,
        height=1.4,
        size=15,
    )
    add_pic(s, FIG / "cnn_curves.png", 5.5, 4.15, width=4.1)

    # —— 4 Results ——
    s = blank(prs)
    kicker(s, "Numbers")
    title(s, "Major results")
    rows = [
        ("Phase 1 HOG+SVM", "0.69", "0.60"),
        ("Phase 1 ResNet-18", "0.91", "0.90"),
        ("Crop HOG+SVM", "0.57", "0.17"),
        ("Crop ResNet-18", "0.87", "0.83"),
    ]
    y = 1.35
    # header
    rect(s, 0.55, y, 5.2, 0.42, WOOD)
    _, tf = textbox(s, 0.7, y + 0.05, 5.0, 0.35)
    set_para(tf.paragraphs[0], "Model          Acc          Macro-F1", size=13, bold=True, color=TEA, space_after=0)
    y += 0.5
    for i, (name, acc, f1) in enumerate(rows):
        bg = GLASS if i % 2 == 0 else PEAT
        rect(s, 0.55, y, 5.2, 0.48, bg)
        _, tf = textbox(s, 0.7, y + 0.08, 5.0, 0.35)
        accent = TEA if "ResNet" in name and "Crop" in name else FOAM
        set_para(tf.paragraphs[0], f"{name:<22}  {acc}          {f1}", size=14, bold=("ResNet" in name), color=accent, space_after=0)
        y += 0.52
    _, tf = textbox(s, 0.7, 5.6, 5.0, 1.2)
    set_para(
        tf.paragraphs[0],
        "Deep wins both stages. Crop HOG collapses on rare fish under imbalance — ResNet is the product path.",
        size=14,
        color=FOAM_DIM,
        space_after=0,
    )
    add_pic(s, FIG / "confusion_cnn_test.png", 5.95, 1.3, width=3.7)

    # —— 5 Success / failure ——
    s = blank(prs)
    kicker(s, "Qualitative")
    title(s, "What works · what breaks")
    bullets(
        s,
        [
            "Works: clear neo/ADF; many partner fish crops; Scan → open guide",
            "Fails: rare classes (Endler, golden tetra…); cluttered whole-tank uploads",
            "GT crops help ID but are not full-frame mAP detection yet",
        ],
        top=1.25,
        height=1.55,
        size=15,
        width=9.0,
    )
    add_pic(s, FIG / "failures_comparison.png", 0.5, 3.0, width=4.7)
    if frog2:
        framed_pic(s, frog2, 5.45, 3.05, 2.0, 2.0)
    if shrimp2:
        framed_pic(s, shrimp2, 7.65, 3.05, 2.0, 2.0)
    _, tf = textbox(s, 5.45, 5.25, 4.2, 0.8)
    set_para(tf.paragraphs[0], "Example subjects from the labeled set", size=12, color=FOAM_DIM, space_after=0)

    # —— 6 Ablation ——
    s = blank(prs)
    kicker(s, "Diagnostics")
    title(s, "Sensitivity · ablation")
    add_pic(s, FIG / "tuning_hog_svm.png", 0.4, 1.35, width=4.55)
    add_pic(s, FIG / "cnn_ablation.png", 5.15, 1.35, width=4.45)
    _, tf = textbox(s, 0.55, 6.4, 9.0, 0.5)
    set_para(
        tf.paragraphs[0],
        "Phase-1 HOG tuning (left) · ResNet ablation (right) — classical vs deep under the same split discipline.",
        size=13,
        color=FOAM_DIM,
        space_after=0,
    )

    # —— 7 Future ——
    s = blank(prs)
    kicker(s, "Next")
    title(s, "Future work")
    cards = [
        ("01", "Full-frame detector", "mAP on whole tanks — not only GT crops"),
        ("02", "Balance the tail", "Celestial pearl danio; deferred ghost / pinocchio"),
        ("03", "Hardening", "Multi-seed eval · care-guide fact-check · licenses"),
    ]
    x = 0.55
    for num, head, body in cards:
        rect(s, x, 1.55, 2.95, 3.4, GLASS).line.color.rgb = TEA_DEEP
        _, tf = textbox(s, x + 0.2, 1.8, 2.55, 2.9)
        set_para(tf.paragraphs[0], num, size=28, bold=True, color=AMBER, font=DISPLAY, space_after=12)
        set_para(tf.add_paragraph(), head, size=16, bold=True, color=FOAM, font=DISPLAY, space_after=10)
        set_para(tf.add_paragraph(), body, size=13, color=FOAM_DIM, space_after=0)
        x += 3.15

    # —— 8 Takeaways / live ——
    s = blank(prs)
    kicker(s, "Close")
    title(s, "Takeaways")
    bullets(
        s,
        [
            "Classical vs deep comparison completed (Phase 1 Lab)",
            "Multi-species crop CNN enables ID → standalone care guide",
            "Live Scan runs multi-class ONNX — not frog/shrimp-only",
            "Next bottleneck: true detection + class balance",
        ],
        top=1.3,
        width=5.4,
        height=3.2,
        size=16,
    )
    rect(s, 0.55, 4.7, 5.5, 1.55, WOOD).line.color.rgb = TEA
    _, tf = textbox(s, 0.75, 4.9, 5.1, 1.2)
    set_para(tf.paragraphs[0], "Live site", size=12, bold=True, color=TEA, space_after=4)
    set_para(
        tf.add_paragraph(),
        "https://lwetherhold.github.io/Tannins/\nSubmit package → #/submit",
        size=15,
        bold=True,
        color=FOAM,
        space_after=0,
    )
    if frog:
        framed_pic(s, frog, 6.5, 1.4, 2.9, 2.9)
    if shrimp:
        framed_pic(s, shrimp, 7.4, 4.5, 2.1, 2.1)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
