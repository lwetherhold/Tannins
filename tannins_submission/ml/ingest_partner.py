"""Ingest Adelina's fish-detect crops (+ annotations) into Tannins.

Copies/resizes labeled crops into data/images/ as adelina_<class>_<file>.
Copies annotations.json to ml/labels/partner_annotations.json.
Optionally copies raw full frames into data/partner_raw/ (gitignored; large).

Source: sibling ../fish-detect, or TANNINS_PARTNER_DIR.
"""

from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path

from PIL import Image

from common import IMAGE_EXTS, IMAGES_DIR, REPO_DIR, load_image

MAX_SIDE = 384
JPEG_QUALITY = 90

PARTNER_DIR = Path(
    os.environ.get(
        "TANNINS_PARTNER_DIR",
        REPO_DIR.parent / "fish-detect",
    )
)
CROPS_DIR = PARTNER_DIR / "crops"
RAW_DIR = PARTNER_DIR / "data" / "raw"
ANN_SRC = PARTNER_DIR / "annotations.json"
ANN_DST = REPO_DIR / "ml" / "labels" / "partner_annotations.json"
RAW_DST = REPO_DIR / "data" / "partner_raw"
LABEL_CLASSES = REPO_DIR / "src" / "data" / "labelClasses.json"


def safe_stem(name: str) -> str:
    stem = Path(name).stem
    stem = re.sub(r"\s+", "_", stem)
    return re.sub(r"[^A-Za-z0-9._-]+", "_", stem)


def known_class_ids() -> set[str]:
    data = json.loads(LABEL_CLASSES.read_text(encoding="utf-8"))
    return {c["id"] for c in data["classes"] if c["id"] != "no_fish"}


def main() -> None:
    if not CROPS_DIR.exists():
        raise SystemExit(f"Partner crops not found: {CROPS_DIR}\nSet TANNINS_PARTNER_DIR.")

    classes = known_class_ids()
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    # Remove prior adelina_ ingest so re-runs are clean.
    for old in IMAGES_DIR.glob("adelina_*"):
        old.unlink()

    n = 0
    by_class: dict[str, int] = {}
    for folder in sorted(CROPS_DIR.iterdir()):
        if not folder.is_dir():
            continue
        slug = folder.name
        if slug == "no_fish":
            continue
        if slug not in classes:
            print(f"skip unknown class folder: {slug}")
            continue
        for path in sorted(folder.iterdir()):
            if path.suffix.lower() not in IMAGE_EXTS:
                continue
            img = load_image(path)
            img.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
            # Keep Adelina's original class in the filename even when classifierId merges
            # (e.g. dumbo_guppy → male_guppy for training).
            out_name = f"adelina_{slug}_{safe_stem(path.name)}.jpg"
            out = IMAGES_DIR / out_name
            img.save(out, "JPEG", quality=JPEG_QUALITY)
            n += 1
            by_class[slug] = by_class.get(slug, 0) + 1

    ANN_DST.parent.mkdir(parents=True, exist_ok=True)
    if ANN_SRC.exists():
        shutil.copyfile(ANN_SRC, ANN_DST)
        print(f"Copied annotations -> {ANN_DST}")

    # Raw frames stay local (often >200 MB); useful for re-boxing / detection.
    if RAW_DIR.exists():
        RAW_DST.mkdir(parents=True, exist_ok=True)
        copied = 0
        for path in RAW_DIR.iterdir():
            if path.suffix.lower() not in IMAGE_EXTS | {".jpeg", ".webp", ".gif"}:
                continue
            dest = RAW_DST / path.name
            if not dest.exists() or dest.stat().st_size != path.stat().st_size:
                shutil.copy2(path, dest)
            copied += 1
        print(f"Synced {copied} raw frames -> {RAW_DST} (gitignored)")

    sources = REPO_DIR / "data" / "SOURCES.md"
    note = (
        "\n\n## Partner crops (Adelina805/fish-detect)\n\n"
        "Ingested by `ml/ingest_partner.py`. Filenames: `adelina_<class>_<crop>.jpg`.\n"
        "Original annotations: `ml/labels/partner_annotations.json`.\n"
        "Taxonomy kept as labeled (guppy subtypes separate; Endlers separate).\n"
    )
    if sources.exists() and "Partner crops (Adelina805/fish-detect)" not in sources.read_text(encoding="utf-8"):
        with sources.open("a", encoding="utf-8") as f:
            f.write(note)

    print(f"Ingested {n} crops into {IMAGES_DIR}")
    for k, v in sorted(by_class.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
