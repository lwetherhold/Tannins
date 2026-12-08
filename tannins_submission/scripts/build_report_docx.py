"""Build IEEE two-column Word report from course template + docs/report/tannins_ieee.md.

    python scripts/build_report_docx.py
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "docs" / "ieee_format" / "format" / "trans_jour.docx"
MD = ROOT / "docs" / "report" / "tannins_ieee.md"
OUT = ROOT / "docs" / "report" / "tannins_ieee.docx"
FIG = ROOT / "ml" / "figures"

FIG_MAP = {
    "cnn_curves": ("cnn_curves.png", "Fig. Phase-1 CNN training and validation curves."),
    "tuning_hog": ("tuning_hog_svm.png", "Fig. Phase-1 HOG+SVM hyperparameter sensitivity."),
    "confusion_cnn": ("confusion_cnn_test.png", "Fig. Phase-1 ResNet-18 test confusion."),
    "cnn_ablation": ("cnn_ablation.png", "Fig. Phase-1 CNN ablation study."),
    "failures": ("failures_comparison.png", "Fig. Qualitative success and failure examples."),
}


def clear_body(doc: Document) -> None:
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


def add_text(doc: Document, text: str) -> None:
    add_p(doc, text, "Text")


def try_picture(doc: Document, path: Path, caption: str) -> None:
    if not path.is_file():
        return
    add_text(doc, caption)
    try:
        # Near full text width so figures consume vertical space toward the 8-page budget.
        doc.add_picture(str(path), width=Inches(6.5))
    except Exception as err:
        add_text(doc, f"(Could not embed figure: {err})")
    doc.add_paragraph()
    doc.add_paragraph()


def parse_md(md: str) -> dict:
    lines = md.splitlines()
    title = "Tannins"
    authors = "[Author Name 1] and Adelina [Last Name]"
    abstract = ""
    keywords = ""
    sections: list[tuple[str, list[str]]] = []
    cur_name = None
    cur_blocks: list[str] = []
    mode = None
    abs_lines: list[str] = []

    def flush():
        nonlocal cur_name, cur_blocks
        if cur_name is not None:
            sections.append((cur_name, cur_blocks))
        cur_name, cur_blocks = None, []

    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("# ") and not line.startswith("##"):
            title = line[2:].strip()
        elif line.startswith("**Authors:**"):
            authors = line.split(":**", 1)[1].strip()
        elif line.startswith("## Abstract"):
            mode = "abstract"
            i += 1
            continue
        elif line.startswith("**Keywords:**"):
            keywords = line.split(":**", 1)[1].strip()
            mode = None
        elif re.match(r"^## \d+\.", line) or line.startswith("## References"):
            flush()
            cur_name = re.sub(r"^##\s+", "", line).strip()
            mode = "section"
        elif mode == "abstract":
            if line.startswith("**Keywords:**"):
                keywords = line.split(":**", 1)[1].strip()
                mode = None
            elif line.strip() and not line.startswith("---"):
                abs_lines.append(line.strip())
        elif mode == "section":
            if line.startswith("### "):
                cur_blocks.append(("h2", line[4:].strip()))
            elif line.startswith("|") and "---" not in line:
                # collect table
                rows = []
                while i < len(lines) and lines[i].startswith("|"):
                    row = [c.strip() for c in lines[i].strip("|").split("|")]
                    if not set(row[0]).issubset(set("-: ")):
                        rows.append(row)
                    i += 1
                i -= 1
                cur_blocks.append(("table", rows))
            elif line.startswith("---"):
                pass
            elif line.strip():
                # merge continued paragraphs later
                cur_blocks.append(("p", line.strip()))
            else:
                cur_blocks.append(("blank", ""))
        i += 1
    flush()
    abstract = " ".join(abs_lines)
    return {
        "title": title,
        "authors": authors,
        "abstract": abstract,
        "keywords": keywords,
        "sections": sections,
    }


def main() -> None:
    if not TEMPLATE.is_file():
        raise SystemExit(f"Missing IEEE Word template: {TEMPLATE}")
    if not MD.is_file():
        raise SystemExit(f"Missing {MD}")

    data = parse_md(MD.read_text(encoding="utf-8"))
    out_path = OUT
    try:
        shutil.copy2(TEMPLATE, OUT)
    except PermissionError:
        out_path = OUT.with_name(OUT.stem + ".rebuild.docx")
        shutil.copy2(TEMPLATE, out_path)
        print(f"Canonical DOCX locked; writing {out_path}")

    doc = Document(str(out_path))
    clear_body(doc)

    add_p(doc, data["title"], "Title")
    add_p(doc, data["authors"], "Authors")
    add_p(doc, "Abstract. " + data["abstract"], "Abstract")
    add_p(doc, "Index Terms. " + data["keywords"], "Index Terms")

    figs_inserted = set()
    for name, blocks in data["sections"]:
        if name.lower().startswith("references"):
            add_p(doc, "REFERENCES", "Heading 1")
        else:
            # strip leading number for style, keep text
            heading = re.sub(r"^\d+\.\s*", "", name).upper()
            add_p(doc, heading, "Heading 1")

        para_buf: list[str] = []

        def flush_para():
            nonlocal para_buf
            if para_buf:
                add_text(doc, " ".join(para_buf))
                para_buf = []

        for kind, payload in blocks:
            if kind == "blank":
                flush_para()
            elif kind == "h2":
                flush_para()
                add_p(doc, payload, "Heading 2")
                # insert figures near major-results / analysis
                key = payload.lower()
                if "major result" in key and "cnn_curves" not in figs_inserted:
                    for fid in ("cnn_curves", "tuning_hog", "confusion_cnn", "cnn_ablation", "failures"):
                        fn, cap = FIG_MAP[fid]
                        try_picture(doc, FIG / fn, cap)
                        figs_inserted.add(fid)
                if "analysis" in key and "hog_cm" not in figs_inserted:
                    try_picture(
                        doc,
                        FIG / "confusion_hog_svm_test.png",
                        "Fig. Phase-1 HOG+SVM test confusion.",
                    )
                    figs_inserted.add("hog_cm")
            elif kind == "table":
                flush_para()
                rows = payload
                if not rows:
                    continue
                table = doc.add_table(rows=len(rows), cols=len(rows[0]))
                try:
                    table.style = "Table Grid"
                except Exception:
                    pass
                for r, row in enumerate(rows):
                    for c, val in enumerate(row):
                        table.rows[r].cells[c].text = val
                doc.add_paragraph()
            elif kind == "p":
                # references as individual lines
                if name.lower().startswith("references") or payload[:1].isdigit() and payload[1:3] in (". ", ") "):
                    flush_para()
                    add_text(doc, payload)
                elif payload.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7.", "•", "- ")):
                    flush_para()
                    add_text(doc, payload)
                else:
                    para_buf.append(payload)
        flush_para()

    for i, section in enumerate(doc.sections):
        cols = section._sectPr.find(qn("w:cols"))
        n = cols.get(qn("w:num")) if cols is not None else "?"
        print(f"section {i}: columns={n}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)
    print(f"Wrote IEEE two-column Word draft: {out_path}")
    print(f"Approx words from md abstract+body source: {len(MD.read_text(encoding='utf-8').split())}")


if __name__ == "__main__":
    main()
