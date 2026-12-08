"""Compile docs/report/tannins_ieee.tex with the course IEEEtran class → PDF.

    python scripts/build_ieee_pdf.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs" / "report"
TEX = REPORT / "tannins_ieee.tex"
CLS_DIR = ROOT / "docs" / "ieee_format" / "format" / "IEEEtran"
FIG = ROOT / "ml" / "figures"


def main() -> None:
    if not TEX.is_file():
        raise SystemExit(f"missing {TEX}")
    if not (CLS_DIR / "IEEEtran.cls").is_file():
        raise SystemExit(
            f"missing {CLS_DIR / 'IEEEtran.cls'} — unzip course format.zip into docs/ieee_format/"
        )

    pdflatex = shutil.which("pdflatex")
    if not pdflatex:
        raise SystemExit("pdflatex not found (install MiKTeX / TeX Live)")

    # Local figures copy so \graphicspath can also use ./figures
    fig_dest = REPORT / "figures"
    fig_dest.mkdir(exist_ok=True)
    for name in (
        "confusion_cnn_test.png",
        "cnn_curves.png",
        "confusion_hog_svm_test.png",
        "cnn_ablation.png",
        "tuning_hog_svm.png",
        "failures_comparison.png",
    ):
        src = FIG / name
        if src.is_file():
            shutil.copy2(src, fig_dest / name)

    env = os.environ.copy()
    # Prefer course class over any system IEEEtran
    texinputs = str(CLS_DIR) + os.pathsep + env.get("TEXINPUTS", "")
    env["TEXINPUTS"] = texinputs

    cmd = [
        pdflatex,
        "-interaction=nonstopmode",
        "-halt-on-error",
        TEX.name,
    ]
    for pass_i in (1, 2):
        print(f"pdflatex pass {pass_i}…")
        proc = subprocess.run(
            cmd,
            cwd=REPORT,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if proc.returncode != 0:
            print(proc.stdout[-4000:])
            print(proc.stderr[-2000:])
            raise SystemExit(f"pdflatex failed (pass {pass_i})")

    pdf = REPORT / "tannins_ieee.pdf"
    print(f"Wrote {pdf} ({pdf.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
