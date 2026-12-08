"""Render Phase-2 detect CNN correct/incorrect grids from detect_cnn_examples.json.

    python ml/plot_detect_cnn_examples.py

Writes ml/figures/detect_cnn_{correct,incorrect}.png. Re-run after CNN retrain
whenever examples JSON changes; then python ml/export_detect_site.py.
"""

from __future__ import annotations

import json
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from common import DETECT_CROPS_DIR, FIGURES_DIR, RESULTS_DIR

EXAMPLES_JSON = RESULTS_DIR / "detect_cnn_examples.json"
COLS = 3


def _load_crop(crop_path: str) -> Image.Image:
    path = DETECT_CROPS_DIR / crop_path
    if not path.is_file():
        raise FileNotFoundError(f"Missing crop: {path}")
    img = Image.open(path).convert("RGB")
    img.thumbnail((360, 360))
    return img


def _grid(rows: list[dict], title: str, out_name: str) -> None:
    if not rows:
        print(f"Skip {out_name}: no rows")
        return
    n = len(rows)
    ncols = min(COLS, n)
    nrows = math.ceil(n / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(ncols * 3.2, nrows * 3.6))
    flat = np.atleast_1d(axes).ravel()
    for ax in flat:
        ax.axis("off")
    for ax, row in zip(flat, rows):
        img = _load_crop(row["crop_path"])
        ax.imshow(img)
        conf = float(row.get("confidence") or 0)
        ax.set_title(
            f"t={row['true']}\np={row['pred']} ({conf:.2f})",
            fontsize=8,
        )
    fig.suptitle(title, fontsize=12)
    fig.tight_layout()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    out = FIGURES_DIR / out_name
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"Wrote {out} ({n} panels)")


def main() -> None:
    if not EXAMPLES_JSON.is_file():
        raise SystemExit(f"Missing {EXAMPLES_JSON}")
    data = json.loads(EXAMPLES_JSON.read_text(encoding="utf-8"))
    _grid(list(data.get("correct") or []), "Detect CNN — correct (test)", "detect_cnn_correct.png")
    _grid(
        list(data.get("incorrect") or []),
        "Detect CNN — incorrect (test)",
        "detect_cnn_incorrect.png",
    )


if __name__ == "__main__":
    main()
