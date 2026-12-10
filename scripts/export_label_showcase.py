"""Build a public Label-page snapshot under public/label-showcase/.

Includes:
  - Your confirmed labeled frames from ml/labels/boxes.json (data/images/)
  - Teammate (Adelina) full frames + boxes from partner_annotations.json

Images are resized (longest side MAX_SIDE) so Pages stays small. Edit for real
with `npm run dev`; the live site can demo edits in-memory only.
"""

from __future__ import annotations

import json
import hashlib
import shutil
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageOps

REPO = Path(__file__).resolve().parents[1]
LABELS = REPO / "ml" / "labels" / "boxes.json"
PARTNER_ANN = REPO / "ml" / "labels" / "partner_annotations.json"
CLASSES = REPO / "src" / "data" / "labelClasses.json"
IMAGES_DIR = REPO / "data" / "images"
PARTNER_RAW = REPO / "data" / "partner_raw"
OUT_DIR = REPO / "public" / "label-showcase"

MAX_SIDE = 640
JPEG_QUALITY = 85
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def read_json(path: Path, fallback):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return fallback


def clear_out():
    """Clear previous export. On Windows, OneDrive/dev servers can lock dirs — remove files best-effort."""
    if OUT_DIR.exists():
        for path in sorted(OUT_DIR.rglob("*"), reverse=True):
            try:
                if path.is_file() or path.is_symlink():
                    path.unlink()
                elif path.is_dir():
                    path.rmdir()
            except OSError as err:
                print(f"warn: could not remove {path.relative_to(REPO)}: {err}")
        try:
            OUT_DIR.rmdir()
        except OSError:
            pass
    OUT_DIR.mkdir(parents=True, exist_ok=True)


def write_resized(src: Path, dest: Path) -> str:
    """Save a web-friendly JPEG next to dest stem; return the written filename."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    out = dest.with_suffix(".jpg")
    with Image.open(src) as im:
        img = ImageOps.exif_transpose(im).convert("RGB")
        img.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
        img.save(out, "JPEG", quality=JPEG_QUALITY, optimize=True)
    return out.name


def output_name(filename: str, stem_counts: Counter[str]) -> str:
    """Keep same-stem source files distinct after converting them to JPEG."""
    path = Path(filename)
    stem = path.stem
    if stem_counts[stem.casefold()] <= 1:
        return f"{stem}.jpg"
    extension = path.suffix.lower().lstrip(".") or "file"
    digest = hashlib.sha1(filename.encode("utf-8")).hexdigest()[:8]
    return f"{stem}__{extension}_{digest}.jpg"


def main() -> None:
    labels = read_json(LABELS, {"version": 2, "images": {}})
    partner = read_json(PARTNER_ANN, {})
    classes = read_json(CLASSES, {"classes": []})

    clear_out()
    images = []
    annotations = {}

    mine_entries = [
        (id_, ann)
        for id_, ann in (labels.get("images") or {}).items()
        if ann
        and not ann.get("seeded")
        and ann.get("status") != "no_animal"
        and ann.get("boxes")
        and id_.startswith("images/")
    ]
    mine_stem_counts = Counter(
        Path(id_.split("/", 1)[1]).stem.casefold() for id_, _ in mine_entries
    )
    partner_entries = [
        (filename, ann)
        for filename, ann in sorted(partner.items())
        if ann.get("status") not in ("no_fish", "no_animal") and ann.get("boxes")
    ]
    partner_stem_counts = Counter(Path(filename).stem.casefold() for filename, _ in partner_entries)

    # --- Mine: confirmed labeled frames only ---
    for id_, ann in mine_entries:
        boxes = ann.get("boxes") or []
        filename = id_.split("/", 1)[1]
        src = IMAGES_DIR / filename
        if not src.is_file():
            print(f"skip missing mine: {filename}")
            continue
        out_name = write_resized(
            src, OUT_DIR / "images" / Path(output_name(filename, mine_stem_counts)).stem
        )
        file_id = f"images/{out_name}"
        images.append(
            {
                "id": file_id,
                "filename": filename,
                "source": "images",
                "label": boxes[0].get("label"),
            }
        )
        annotations[file_id] = {
            "status": ann.get("status") or "labeled",
            "boxes": boxes,
            "updated": ann.get("updated"),
            "seeded": False,
        }

    # --- Teammate: partner raw + partner_annotations ---
    if not PARTNER_RAW.is_dir():
        print("warn: data/partner_raw missing — teammate frames skipped")
    else:
        for filename, ann in partner_entries:
            src = PARTNER_RAW / filename
            if not src.is_file():
                # try case / extension variants
                matches = [
                    p
                    for p in PARTNER_RAW.iterdir()
                    if p.is_file() and p.name.lower() == filename.lower()
                ]
                if not matches:
                    print(f"skip missing partner: {filename}")
                    continue
                src = matches[0]
            boxes = ann.get("boxes") or []
            safe_stem = Path(output_name(filename, partner_stem_counts)).stem.replace(" ", "_")
            out_name = write_resized(src, OUT_DIR / "partner_raw" / safe_stem)
            file_id = f"partner_raw/{out_name}"
            images.append(
                {
                    "id": file_id,
                    "filename": filename,
                    "source": "partner_raw",
                    "label": boxes[0].get("label"),
                }
            )
            annotations[file_id] = {
                "status": "labeled",
                "boxes": [
                    {
                        "x": round(float(b["x"]), 5),
                        "y": round(float(b["y"]), 5),
                        "w": round(float(b["w"]), 5),
                        "h": round(float(b["h"]), 5),
                        "label": b["label"],
                    }
                    for b in boxes
                    if b.get("label")
                ],
                "updated": None,
                "seeded": True,
            }

    manifest = {
        "version": 2,
        "generated": datetime.now(timezone.utc).isoformat(),
        "note": (
            "Public Label showcase (mine + teammate). Live site supports an in-browser "
            "demo; lasting edits need npm run dev."
        ),
        "images": images,
        "annotations": annotations,
        "classes": classes,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    mine_n = sum(1 for i in images if i["source"] == "images")
    partner_n = sum(1 for i in images if i["source"] == "partner_raw")
    size_mb = sum(p.stat().st_size for p in OUT_DIR.rglob("*") if p.is_file()) / (1024 * 1024)
    print(
        f"Wrote {len(images)} frame(s) "
        f"(mine={mine_n}, teammate={partner_n}) -> public/label-showcase/ "
        f"({size_mb:.1f} MB)"
    )


if __name__ == "__main__":
    main()
