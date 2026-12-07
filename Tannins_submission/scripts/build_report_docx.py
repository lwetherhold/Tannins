"""Build an openable Word report from docs/report/tannins_ieee.md.

This is a readable draft you can edit in Word. For Canvas grading, still paste /
tighten into the course IEEE Word template (docs/ieee_format/format/trans_jour.docx)
or compile the .tex with IEEEtran for the official two-column PDF.

    python scripts/build_report_docx.py
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "docs" / "report" / "tannins_ieee.md"
OUT = ROOT / "docs" / "report" / "tannins_ieee.docx"
FIG = ROOT / "ml" / "figures"


def set_run_font(run, *, size=11, bold=False, italic=False, color=None, name="Times New Roman"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        set_run_font(run, size=14 if level == 1 else 12, bold=True, name="Times New Roman")
    return p


def add_para(doc, text, *, bold=False, italic=False, size=11, space_after=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    # simple **bold** and *italic* segments
    parts = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text)
    for part in parts:
        if not part:
            continue
        run = p.add_run()
        if part.startswith("**") and part.endswith("**"):
            run.text = part[2:-2]
            set_run_font(run, size=size, bold=True)
        elif part.startswith("*") and part.endswith("*"):
            run.text = part[1:-1]
            set_run_font(run, size=size, italic=True)
        else:
            run.text = part
            set_run_font(run, size=size, bold=bold, italic=italic)
    return p


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        set_run_font(run, size=10, bold=True)
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = table.rows[r + 1].cells[c]
            cell.text = ""
            run = cell.paragraphs[0].add_run(val)
            set_run_font(run, size=10)
    doc.add_paragraph()


def main() -> None:
    md = MD.read_text(encoding="utf-8")
    doc = Document()

    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    # Title block
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(
        "Tannins: Multi-Species Aquarium Animal Identification for Ethical Care Guidance"
    )
    set_run_font(run, size=16, bold=True)

    authors = doc.add_paragraph()
    authors.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = authors.add_run("[Your full name], Adelina [Last name]\nCS 559 Visual Perception and Learning")
    set_run_font(run, size=11, italic=True)

    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = note.add_run(
        "Editable Word draft · for final Canvas PDF use course IEEE template "
        "(docs/ieee_format/format/) or compile tannins_ieee.tex\n"
        "Live site: https://lwetherhold.github.io/Tannins/  ·  Submit: …/#/submit"
    )
    set_run_font(run, size=9, color=RGBColor(0x5A, 0x2A, 0x14))

    # Parse markdown body (skip the header meta before Abstract)
    lines = md.splitlines()
    i = 0
    while i < len(lines) and not lines[i].startswith("## Abstract"):
        i += 1

    in_refs = False
    while i < len(lines):
        line = lines[i].rstrip()
        i += 1

        if not line.strip() or line.strip() == "---":
            continue

        if line.startswith("## "):
            heading = re.sub(r"^##\s+", "", line)
            heading = re.sub(r"\s*\(.*?\)\s*$", "", heading).strip()
            add_heading(doc, heading, level=1)
            in_refs = heading.lower().startswith("references")
            continue

        if line.startswith("### "):
            add_heading(doc, re.sub(r"^###\s+", "", line), level=2)
            continue

        if line.startswith("**Keywords:**"):
            add_para(doc, line.replace("**Keywords:**", "Keywords:"), italic=True, size=10)
            continue

        # tables
        if line.startswith("|") and i < len(lines) and lines[i].strip().startswith("|"):
            rows_raw = [line]
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows_raw.append(lines[i].rstrip())
                i += 1
            # drop separator row
            parsed = []
            for raw in rows_raw:
                if re.match(r"^\|\s*-+", raw):
                    continue
                cells = [c.strip().replace("**", "") for c in raw.strip("|").split("|")]
                parsed.append(cells)
            if parsed:
                add_table(doc, parsed[0], parsed[1:])
            continue

        # numbered / bulleted
        if re.match(r"^\d+\.\s+", line) or line.startswith("- "):
            text = re.sub(r"^\d+\.\s+", "", line)
            text = re.sub(r"^-\s+", "", text)
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(4)
            parts = re.split(r"(\*\*[^*]+\*\*)", text)
            for part in parts:
                if not part:
                    continue
                run = p.add_run()
                if part.startswith("**") and part.endswith("**"):
                    run.text = part[2:-2]
                    set_run_font(run, size=11, bold=True)
                else:
                    run.text = part
                    set_run_font(run, size=11)
            continue

        add_para(doc, line)

    # Optional figures at end for easy viewing
    doc.add_page_break()
    add_heading(doc, "Appendix — experiment figures", level=1)
    add_para(
        doc,
        "Figures cited in the Lab / report (also on the live Submit page).",
        size=10,
        italic=True,
    )
    for name, caption in [
        ("confusion_cnn_test.png", "Phase-1 CNN confusion (test)"),
        ("confusion_hog_svm_test.png", "Phase-1 HOG+SVM confusion (test)"),
        ("cnn_curves.png", "CNN training curves"),
        ("cnn_ablation.png", "CNN ablation"),
        ("tuning_hog_svm.png", "HOG+SVM tuning"),
        ("failures_comparison.png", "Failure comparison collage"),
    ]:
        path = FIG / name
        if not path.is_file():
            continue
        add_para(doc, caption, bold=True, size=10, space_after=4)
        try:
            doc.add_picture(str(path), width=Inches(5.8))
        except Exception as err:
            add_para(doc, f"(Could not embed {name}: {err})", size=9, italic=True)
        doc.add_paragraph()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
