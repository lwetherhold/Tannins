"""Build a blackwater-tank themed CS 559 deck (site gradient + frog mark).

Six timed sections from the course talk outline:
  Task Description 45s · Dataset 45s · Methods 90s · Major Results 90s ·
  Success/Failure 60s · Future Work 30s

    python scripts/build_presentation_pptx.py
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import nsmap
from pptx.oxml import parse_xml
from pptx.util import Inches, Pt, Emu

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "presentation" / "Tannins_CS559_presentation.pptx"
ASSETS = ROOT / "docs" / "presentation" / "assets"
LOGO = ASSETS / "frog_mark.png"
FIG = ROOT / "ml" / "figures"
EX = ROOT / "public" / "examples"
SHOW = ROOT / "public" / "label-showcase" / "images"

# Site tokens
ABYSS = RGBColor(0x07, 0x03, 0x02)
DEPTHS = RGBColor(0x16, 0x09, 0x05)
WOOD = RGBColor(0x3A, 0x1A, 0x0E)
PEAT = RGBColor(0x5A, 0x2A, 0x14)
RUST = RGBColor(0x9A, 0x4E, 0x1F)
AMBER = RGBColor(0xC6, 0x7A, 0x38)
TEA = RGBColor(0xF0, 0xD3, 0xA0)
TEA_DEEP = RGBColor(0xE0, 0xB3, 0x6A)
FOAM = RGBColor(0xF7, 0xEB, 0xD6)
FOAM_DIM = RGBColor(0xD8, 0xC3, 0xA4)
GLASS = RGBColor(0x1C, 0x0C, 0x06)

DISPLAY = "Georgia"
UI = "Calibri"


def solid(shape, color: RGBColor, alpha: float | None = None):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    if alpha is not None:
        # Set fill transparency via drawingML
        try:
            solidFill = shape.fill._xPr.solidFill
            srgb = solidFill.find(qn_a("srgbClr"))
            if srgb is None:
                return
            # alpha is 0..1 transparent amount in OOXML (opposite of opacity in some APIs)
            # a:alpha val is in 1000ths of a percent; opacity 0.2 => alpha 20000
            opacity = max(0.0, min(1.0, alpha))
            alpha_el = srgb.find(qn_a("alpha"))
            if alpha_el is None:
                alpha_el = parse_xml(
                    f'<a:alpha xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" val="{int(opacity * 100000)}"/>'
                )
                srgb.append(alpha_el)
            else:
                alpha_el.set("val", str(int(opacity * 100000)))
        except Exception:
            pass


def qn_a(tag: str) -> str:
    return "{http://schemas.openxmlformats.org/drawingml/2006/main}" + tag


def rect(slide, left, top, width, height, color, alpha: float | None = None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    solid(shape, color, alpha=alpha)
    return shape


def round_rect(slide, left, top, width, height, color, alpha: float | None = None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    solid(shape, color, alpha=alpha)
    try:
        shape.adjustments[0] = 0.12
    except Exception:
        pass
    return shape


def oval(slide, left, top, width, height, color, alpha: float | None = None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    solid(shape, color, alpha=alpha)
    return shape


def send_back(slide, shape, index: int = 2):
    spTree = slide.shapes._spTree
    el = shape._element
    spTree.remove(el)
    spTree.insert(index, el)


def paint_tank(slide):
    """Blackwater tank: tea-to-abyss gradient bands + soft water caustics."""
    # Base abyss
    bg = rect(slide, 0, 0, 10, 7.5, ABYSS)
    send_back(slide, bg, 2)

    # Vertical tea → peat → abyss wash (site body gradient feel)
    bands = [
        (0.00, 1.15, RGBColor(0xC0, 0x7A, 0x36), 0.55),
        (0.90, 1.40, RGBColor(0x8B, 0x45, 0x1C), 0.45),
        (2.00, 1.80, RGBColor(0x4A, 0x20, 0x10), 0.55),
        (3.40, 2.00, RGBColor(0x1A, 0x0A, 0x06), 0.70),
        (5.00, 2.60, ABYSS, 1.0),
    ]
    z = 3
    for top, height, color, alpha in bands:
        b = rect(slide, 0, top, 10, height, color, alpha=alpha)
        send_back(slide, b, z)
        z += 1

    # Soft light bloom near surface
    bloom = oval(slide, 1.5, -0.8, 7.0, 2.4, TEA, alpha=0.18)
    send_back(slide, bloom, z)

    # Water caustic ellipses
    caustics = [
        (0.4, 1.8, 3.2, 0.55, 0.10),
        (4.2, 2.4, 4.0, 0.45, 0.08),
        (1.2, 3.6, 2.6, 0.40, 0.07),
        (6.0, 4.2, 3.4, 0.50, 0.09),
        (2.8, 5.5, 3.8, 0.45, 0.06),
        (-0.5, 4.8, 2.4, 0.70, 0.08),
        (7.5, 1.6, 2.8, 0.60, 0.07),
    ]
    for left, top, w, h, a in caustics:
        c = oval(slide, left, top, w, h, TEA, alpha=a)
        send_back(slide, c, z)
        z += 1

    # Keep yellow-looking bands (tea/amber strips)
    top_band = rect(slide, 0, 0, 10, 0.09, TEA_DEEP)
    bot_band = rect(slide, 0, 7.41, 10, 0.09, AMBER)
    send_back(slide, top_band, z)
    send_back(slide, bot_band, z + 1)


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
    if p.runs:
        run = p.runs[0]
        run.text = text
    else:
        run = p.add_run()
        run.text = text
    run_style(run, size=size, bold=bold, color=color, font=font)
    return run


def kicker(slide, text, left=1.15, top=0.22):
    _, tf = textbox(slide, left, top, 8.2, 0.35)
    set_para(tf.paragraphs[0], text.upper(), size=11, bold=True, color=TEA, font=UI, space_after=0)


def title(slide, text, left=0.55, top=0.48, width=9.0, size=30):
    _, tf = textbox(slide, left, top, width, 0.7)
    set_para(tf.paragraphs[0], text, size=size, bold=True, color=FOAM, font=DISPLAY, space_after=0)


def bullets(slide, lines, left=0.7, top=1.35, width=8.6, height=4.8, size=17):
    _, tf = textbox(slide, left, top, width, height)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = 0
        set_para(p, f"•  {line}", size=size, color=FOAM_DIM, font=UI, space_after=10)


def chip(slide, text, left, top, width=1.7):
    shape = round_rect(slide, left, top, width, 0.38, WOOD, alpha=0.85)
    shape.line.color.rgb = TEA_DEEP
    shape.line.width = Pt(1)
    tf = shape.text_frame
    tf.word_wrap = False
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    set_para(tf.paragraphs[0], text, size=11, bold=True, color=TEA, align=PP_ALIGN.CENTER, space_after=0)
    tf.paragraphs[0].space_before = Pt(4)


def metric_card(slide, left, top, width, height, value, label):
    shape = round_rect(slide, left, top, width, height, GLASS, alpha=0.8)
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
    h = height or width * 0.75
    frame = round_rect(slide, left - 0.06, top - 0.06, width + 0.12, h + 0.12, WOOD, alpha=0.9)
    frame.line.color.rgb = AMBER
    frame.line.width = Pt(1)
    return add_pic(slide, path, left, top, width=width, height=height)


def blank(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    paint_tank(slide)
    return slide


def first_existing(*paths: Path) -> Path | None:
    for p in paths:
        if p.is_file():
            return p
    return None


def ensure_frog_mark(path: Path = LOGO) -> Path:
    if path.is_file():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    scale = 12
    w, h = 116 * scale, 76 * scale
    ox, oy = 148, 148
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def xy(x, y):
        return ((x - ox) * scale, (y - oy) * scale)

    def ellipse(cx, cy, rx, ry, fill):
        x0, y0 = xy(cx - rx, cy - ry)
        x1, y1 = xy(cx + rx, cy + ry)
        draw.ellipse([x0, y0, x1, y1], fill=fill)

    ellipse(206, 176, 40, 22, (0x4A, 0x24, 0x10, 255))
    ellipse(176, 164, 16, 12, (0x8B, 0x4A, 0x22, 255))
    ellipse(236, 164, 16, 12, (0x8B, 0x4A, 0x22, 255))
    ellipse(172, 160, 4, 4, (0x1A, 0x09, 0x06, 255))
    ellipse(240, 160, 4, 4, (0x1A, 0x09, 0x06, 255))
    draw.polygon(
        [xy(170, 190), xy(152, 206), xy(160, 218), xy(180, 208)],
        fill=(0x2A, 0x12, 0x08, 255),
    )
    draw.polygon(
        [xy(242, 190), xy(260, 206), xy(252, 218), xy(232, 208)],
        fill=(0x2A, 0x12, 0x08, 255),
    )
    img.save(path)
    return path


def brand_mark(slide, left=0.55, top=0.18, size=0.42):
    if LOGO.is_file():
        add_pic(slide, LOGO, left, top, width=size, height=size * (76 / 116))


def footer_brand(slide):
    brand_mark(slide, left=9.15, top=6.95, size=0.35)
    _, tf = textbox(slide, 7.6, 7.0, 1.5, 0.3)
    set_para(
        tf.paragraphs[0],
        "tannins",
        size=11,
        bold=True,
        color=TEA,
        font=DISPLAY,
        align=PP_ALIGN.RIGHT,
        space_after=0,
    )


def main() -> None:
    summary = json.loads((ROOT / "ml/splits/detect_summary.json").read_text(encoding="utf-8"))
    crop_counts = {
        "crops": f"{summary['crops']:,}",
        "frames": f"{summary['frames']:,}",
        "classes": len(summary["by_label"]),
    }
    hog_test = json.loads((ROOT / "ml/results/detect_hog_train.json").read_text(encoding="utf-8"))["test"]
    cnn_test = json.loads((ROOT / "ml/results/detect_cnn_train.json").read_text(encoding="utf-8"))["test"]
    ensure_frog_mark()
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    frog = first_existing(SHOW / "own_frog_018.jpg", SHOW / "own_frog_005.jpg", EX / "own_frog_038.jpg")
    shrimp = first_existing(SHOW / "own_shrimp_004.jpg", SHOW / "own_shrimp_001.jpg", EX / "own_shrimp_055.jpg")
    frog2 = first_existing(SHOW / "frog_inat_011.jpg", SHOW / "own_frog_045.jpg", EX / "own_frog_049.jpg")
    shrimp2 = first_existing(EX / "own_shrimp_055.jpg", SHOW / "own_shrimp_005.jpg")

    # 0 Brand cover - big centered logo + "tannins" only
    s = blank(prs)
    logo_w = 4.2
    logo_h = logo_w * (76 / 116)
    logo_left = (10.0 - logo_w) / 2.0
    logo_top = 1.55
    if LOGO.is_file():
        add_pic(s, LOGO, logo_left, logo_top, width=logo_w, height=logo_h)
    _, tf = textbox(s, 0.5, logo_top + logo_h + 0.35, 9.0, 1.0)
    set_para(
        tf.paragraphs[0],
        "tannins",
        size=60,
        bold=True,
        color=FOAM,
        font=DISPLAY,
        align=PP_ALIGN.CENTER,
        space_after=0,
    )

    # 1 Task Description cover (~45s) - restored original layout
    s = blank(prs)
    if LOGO.is_file():
        add_pic(s, LOGO, 0.7, 0.55, width=2.6, height=2.6 * (76 / 116))
    kicker(s, "CS 559  ·  Task Description  ·  ~45 sec", left=3.5)
    title(s, "tannins", size=58, top=1.55, left=3.5, width=6.0)
    _, tf = textbox(s, 3.5, 2.45, 5.8, 1.6)
    set_para(
        tf.paragraphs[0],
        "Photo in. Species out. Honest care guides.",
        size=22,
        bold=True,
        color=TEA,
        font=DISPLAY,
        space_after=10,
    )
    set_para(
        tf.add_paragraph(),
        "Problem: shop cards mislead keepers.\n"
        "Goal: upload a tank photo → name the animals → open a separate care-guide tab.\n"
        "Best photos: one centered animal. Real tanks are often busy or multi-animal.",
        size=15,
        color=FOAM_DIM,
        space_after=0,
    )
    chip(s, "Classical vs deep", 3.5, 4.45, 1.9)
    chip(s, "Detect → guide", 5.55, 4.45, 1.7)
    chip(s, "ONNX live", 7.4, 4.45, 1.4)
    _, tf = textbox(s, 3.5, 5.15, 5.8, 1.0)
    set_para(
        tf.paragraphs[0],
        "Fish & Tips\nLaura Wetherhold · Adelina Martinez · Hannah Martinez\n"
        "Lab keeps frog vs shrimp history. Product path is multi-species ID.",
        size=14,
        color=FOAM_DIM,
        space_after=0,
    )
    if frog:
        framed_pic(s, frog, 0.55, 3.55, 2.35, 2.35)
    if shrimp:
        framed_pic(s, shrimp, 0.95, 5.55, 1.55, 1.55)

    # 2 Dataset (~45s)
    s = blank(prs)
    brand_mark(s)
    kicker(s, "Dataset  ·  ~45 sec")
    title(s, "Dataset")
    bullets(
        s,
        [
            "Collect: personal tank photos + partner livestock frames + public neo/iNat",
            "Annotate: /label boxes on 302 owner frames; partner boxes ingested",
            "Phase 1: 302 whole photos (ADF vs Neocaridina), near-dup groups, 70/15/15",
            f"Phase 2 rebuilt {crop_counts['crops']} crops from {crop_counts['frames']} annotated frames "
            f"across {crop_counts['classes']} classes",
            "Leakage control: near-duplicate groups stay in one split",
        ],
        width=5.1,
        top=1.25,
        height=4.0,
        size=15,
    )
    metric_card(s, 0.7, 5.55, 1.9, 1.2, "302", "Phase-1 images")
    metric_card(s, 2.75, 5.55, 1.9, 1.2, crop_counts["frames"], "boxed frames")
    metric_card(s, 4.8, 5.55, 1.9, 1.2, crop_counts["crops"], "padded crops")
    add_pic(s, FIG / "confusion_hog_svm_test.png", 6.1, 1.35, width=3.5)
    footer_brand(s)

    # 3 Methods (~90s)
    s = blank(prs)
    brand_mark(s)
    kicker(s, "Methods  ·  ~90 sec")
    title(s, "Classical vs deep")
    round_rect(s, 0.55, 1.3, 4.35, 2.7, GLASS, alpha=0.82).line.color.rgb = TEA_DEEP
    _, tf = textbox(s, 0.75, 1.45, 4.0, 2.4)
    set_para(tf.paragraphs[0], "Classical", size=14, bold=True, color=TEA, space_after=6)
    set_para(tf.add_paragraph(), "HOG + linear / RBF SVM", size=16, color=FOAM, space_after=4)
    set_para(tf.add_paragraph(), "Val sweep on C, kernel, class weight", size=13, color=FOAM_DIM, space_after=8)
    set_para(tf.add_paragraph(), "Phase 1 whole image · Phase 2 crops", size=13, color=FOAM_DIM, space_after=0)

    round_rect(s, 5.1, 1.3, 4.35, 2.7, GLASS, alpha=0.82).line.color.rgb = AMBER
    _, tf = textbox(s, 5.3, 1.45, 4.0, 2.4)
    set_para(tf.paragraphs[0], "Deep", size=14, bold=True, color=TEA, space_after=6)
    set_para(tf.add_paragraph(), "ResNet-18 ImageNet fine-tune", size=16, color=FOAM, space_after=4)
    set_para(tf.add_paragraph(), "AdamW · cosine LR · augment · class weights", size=13, color=FOAM_DIM, space_after=8)
    set_para(tf.add_paragraph(), "Best epoch by val macro-F1; test once", size=13, color=FOAM_DIM, space_after=0)

    bullets(
        s,
        [
            "Preprocess: resize, normalize; crops get 10% pad around each box",
            "Live Scan: YOLOv8n ONNX draws boxes → open care guide (Lab keeps crop CNN)",
            "Course ask: compare classical vs deep with curves, sweeps, ablation, failures",
        ],
        top=4.25,
        height=2.0,
        size=15,
    )
    footer_brand(s)

    # 4 Major Results (~90s)
    s = blank(prs)
    brand_mark(s)
    kicker(s, "Major Results  ·  ~90 sec")
    title(s, "Key numbers")
    rows = [
        ("Model", "Accuracy", "Macro-F1"),
        ("Phase 1 HOG+SVM", "0.69", "0.60"),
        ("Phase 1 ResNet-18", "0.91", "0.90"),
        ("Crop HOG+SVM", f"{hog_test['accuracy']:.3f}", f"{hog_test['macro_f1']:.3f}"),
        ("Crop ResNet-18", f"{cnn_test['accuracy']:.3f}", f"{cnn_test['macro_f1']:.3f}"),
    ]
    y = 1.25
    columns = [(0.7, 2.2, PP_ALIGN.LEFT), (2.95, 1.1, PP_ALIGN.CENTER), (4.08, 1.5, PP_ALIGN.CENTER)]
    for i, row in enumerate(rows):
        is_header = i == 0
        name = row[0]
        bg = WOOD if is_header else (GLASS if i % 2 else PEAT)
        round_rect(s, 0.55, y, 5.2, 0.42 if is_header else 0.48, bg, alpha=0.85)
        accent = TEA if is_header or name == "Crop ResNet-18" else FOAM
        for value, (left, width, align) in zip(row, columns, strict=True):
            _, tf = textbox(s, left, y + 0.06, width, 0.35)
            set_para(
                tf.paragraphs[0], value, size=13 if is_header else 14,
                bold=is_header or "ResNet" in name, color=accent, align=align, space_after=0,
            )
        y += 0.5 if is_header else 0.52
    _, tf = textbox(s, 0.7, 5.45, 5.1, 1.3)
    set_para(
        tf.paragraphs[0],
        "Metrics: accuracy, macro-F1, confusion, 95% CI (Phase 1).\n"
        "Also: CNN curves, HOG sensitivity, CNN ablation (guide's four result types).",
        size=14,
        color=FOAM_DIM,
        space_after=0,
    )
    add_pic(s, FIG / "cnn_curves.png", 5.95, 1.25, width=3.7)
    add_pic(s, FIG / "cnn_ablation.png", 5.95, 4.15, width=3.7)
    footer_brand(s)

    # 5 Success / Failure (~60s)
    s = blank(prs)
    brand_mark(s)
    kicker(s, "Success and Failure Cases  ·  ~60 sec")
    title(s, "What works · what breaks")
    bullets(
        s,
        [
            "Works: clear shrimp/frog shots; many partner fish crops; Scan opens a guide",
            "Fails: rare classes (Endler, golden tetra); busy whole-tank uploads",
            "Why: imbalance, domain shift, reflections/occlusion, crop vs wide scene",
        ],
        top=1.2,
        height=1.55,
        size=15,
        width=9.0,
    )
    add_pic(s, FIG / "failures_comparison.png", 0.5, 2.95, width=4.7)
    if frog2:
        framed_pic(s, frog2, 5.45, 3.0, 2.0, 2.0)
    if shrimp2:
        framed_pic(s, shrimp2, 7.65, 3.0, 2.0, 2.0)
    _, tf = textbox(s, 5.45, 5.2, 4.2, 0.9)
    set_para(
        tf.paragraphs[0],
        "Failure analysis is part of the graded rigor (hypotheses, not only scores).",
        size=13,
        color=FOAM_DIM,
        space_after=0,
    )
    footer_brand(s)

    # 6 Future Work (~30s)
    s = blank(prs)
    brand_mark(s)
    kicker(s, "Future Work  ·  ~30 sec")
    title(s, "Limits and next steps")
    cards = [
        ("01", "Stronger detector", "More rare-class boxes, true tank mAP, multi-seed eval"),
        ("02", "Balance the tail", "Celestial pearl danio; deferred ghost / pinocchio shrimp"),
        ("03", "Care + licenses", "Fact-check guides; tighten public-data licensing notes"),
    ]
    x = 0.55
    for num, head, body in cards:
        round_rect(s, x, 1.55, 2.95, 3.5, GLASS, alpha=0.82).line.color.rgb = TEA_DEEP
        _, tf = textbox(s, x + 0.2, 1.85, 2.55, 3.0)
        set_para(tf.paragraphs[0], num, size=28, bold=True, color=AMBER, font=DISPLAY, space_after=12)
        set_para(tf.add_paragraph(), head, size=16, bold=True, color=FOAM, font=DISPLAY, space_after=10)
        set_para(tf.add_paragraph(), body, size=14, color=FOAM_DIM, space_after=0)
        x += 3.15
    _, tf = textbox(s, 0.7, 5.4, 8.5, 1.2)
    set_para(
        tf.paragraphs[0],
        "Live: https://lwetherhold.github.io/Tannins/   ·   Submit package: #/submit\n"
        "Challenges faced: labeling cost, leakage, imbalance, browser ONNX size.",
        size=14,
        color=FOAM_DIM,
        space_after=0,
    )
    footer_brand(s)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    try:
        prs.save(OUT)
        print(f"Wrote {OUT}")
    except PermissionError:
        alt = OUT.with_name(OUT.stem + ".rebuild.pptx")
        prs.save(alt)
        print(f"Wrote {alt} (canonical PPTX locked; close PowerPoint and rename)")


if __name__ == "__main__":
    main()
