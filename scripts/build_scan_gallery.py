"""Convert Test Gallery photos into public/scan-gallery/ for the live Scan page.

Expects a local Test Gallery folder (HEIC/JPG/PNG). Writes web JPEGs + manifest.json.

    python scripts/build_scan_gallery.py "C:/Users/.../Test Gallery"
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import pillow_heif
from PIL import Image, ImageOps

pillow_heif.register_heif_opener()

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "scan-gallery"
MAX_SIDE = 960
JPEG_QUALITY = 85
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".heic"}

# Known non-target / odd personal photos in this dump (birds, dog, misc).
RANDOM_STEMS = {
    "img_0858",
    "img_0859",
    "img_0877",
    "img_1035",
    "img_1038",
    "img_1170",
    "img_1223",
    "img_1224",
    "img_1262",
    "img_1324",
    "img_1359",
    "img_1375",
    "img_1380",
    "img_2918",
    "img_2997",
    "img_3463",  # bird feeder
    "img_3464",  # bird feeder
    "img_3624",  # dog in tub
    "img_6249",
}


def safe_stem(name: str) -> str:
    stem = Path(name).stem
    stem = re.sub(r"[^\w\-]+", "_", stem, flags=re.UNICODE)
    return stem.strip("_") or "photo"


def convert(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        img = ImageOps.exif_transpose(im).convert("RGB")
        img.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
        img.save(dest, "JPEG", quality=JPEG_QUALITY, optimize=True)


def main() -> None:
    src_root = Path(sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\marga\Downloads\Test Gallery\Test Gallery")
    if not src_root.is_dir():
        raise SystemExit(f"missing source folder: {src_root}")

    # Clear previous published gallery images (keep README)
    for sub in ("personal", "public"):
        target = OUT / sub
        if target.exists():
            shutil.rmtree(target, ignore_errors=True)
    (OUT / "personal" / "critters").mkdir(parents=True, exist_ok=True)
    (OUT / "personal" / "random").mkdir(parents=True, exist_ok=True)
    (OUT / "public").mkdir(parents=True, exist_ok=True)

    files = sorted(
        [f for f in src_root.iterdir() if f.is_file() and f.suffix.lower() in IMG_EXT],
        key=lambda p: p.name.lower(),
    )
    images = []
    for src in files:
        stem = src.stem.lower()
        subgroup = "random" if stem in RANDOM_STEMS else "critters"
        out_name = f"{safe_stem(src.name)}.jpg"
        rel = f"personal/{subgroup}/{out_name}"
        dest = OUT / rel
        try:
            convert(src, dest)
        except Exception as err:
            print(f"skip {src.name}: {err}")
            continue
        images.append(
            {
                "id": rel.replace("\\", "/"),
                "group": "personal",
                "subgroup": subgroup,
                "caption": src.name,
                "source_name": src.name,
            }
        )
        print(f"ok {rel}")

    manifest = {
        "version": 2,
        "note": "Personal test photos not used for training. Public reserved for partner web photos.",
        "images": images,
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    n_c = sum(1 for i in images if i["subgroup"] == "critters")
    n_r = sum(1 for i in images if i["subgroup"] == "random")
    size_mb = sum(p.stat().st_size for p in OUT.rglob("*.jpg") if p.is_file()) / (1024 * 1024)
    print(f"Wrote {len(images)} images (critters={n_c}, random={n_r}) → {OUT} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
