"""Export padded crops from ml/labels/boxes.json into data/crops/<label>/."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageOps

from common import IMAGES_DIR, REPO_DIR

CROPS_DIR = REPO_DIR / "data" / "crops"
PARTNER_RAW = REPO_DIR / "data" / "partner_raw"
LABELS_FILE = REPO_DIR / "ml" / "labels" / "boxes.json"
PADDING = 0.10


def resolve_source(image_id: str) -> Path | None:
    if "/" in image_id:
        source, name = image_id.split("/", 1)
        base = PARTNER_RAW if source == "partner_raw" else IMAGES_DIR
        path = base / Path(name).name
    else:
        path = IMAGES_DIR / Path(image_id).name
    return path if path.exists() else None


def crop_one(img: Image.Image, box: dict, padding: float = PADDING) -> Image.Image:
    w, h = img.size
    x, y, bw, bh = float(box["x"]), float(box["y"]), float(box["w"]), float(box["h"])
    px, py = bw * padding, bh * padding
    left = max(0, (x - px) * w)
    top = max(0, (y - py) * h)
    right = min(w, (x + bw + px) * w)
    bottom = min(h, (y + bh + py) * h)
    if right <= left or bottom <= top:
        raise ValueError("empty crop")
    return img.crop((int(left), int(top), int(right), int(bottom)))


def export_entry(image_id: str, entry: dict) -> list[str]:
    if entry.get("status") != "labeled":
        return []
    src = resolve_source(image_id)
    if not src:
        return []
    img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    stem = Path(image_id).name
    stem = Path(stem).stem
    saved: list[str] = []
    for i, box in enumerate(entry.get("boxes") or [], start=1):
        label = box.get("label") or "unknown"
        try:
            crop = crop_one(img, box)
        except ValueError:
            continue
        out_dir = CROPS_DIR / label
        out_dir.mkdir(parents=True, exist_ok=True)
        # Replace prior crops for this stem+index+label on re-save
        for old in out_dir.glob(f"{stem}_box{i}_*.jpg"):
            old.unlink(missing_ok=True)
        out = out_dir / f"{stem}_box{i}_{label}.jpg"
        crop.save(out, "JPEG", quality=92)
        saved.append(str(out.relative_to(REPO_DIR)).replace("\\", "/"))
    return saved


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default=None, help="Export a single image id")
    args = parser.parse_args()

    if not LABELS_FILE.exists():
        print(json.dumps({"saved": [], "count": 0, "error": "no boxes.json"}))
        return
    ann = json.loads(LABELS_FILE.read_text(encoding="utf-8"))
    images = ann.get("images", ann)
    saved: list[str] = []
    if args.only:
        entry = images.get(args.only)
        if entry:
            saved = export_entry(args.only, entry)
    else:
        for image_id, entry in images.items():
            saved.extend(export_entry(image_id, entry))
    print(json.dumps({"saved": saved, "count": len(saved)}))


if __name__ == "__main__":
    main()
