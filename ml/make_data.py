"""Step 0: build the project's own image folder (data/images/) from the originals.

Originals are big (hundreds of MB). This writes resized JPEG copies (longest side
MAX_SIDE) so the project is self-contained and small enough to commit.
Run it once on a machine that has the originals. Everyone else just uses data/images/.

Source folder: TANNINS_SOURCE_DIR, or the CS 559 HA1 images folder next to this repo.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from PIL import Image

from common import IMAGE_EXTS, IMAGES_DIR, REPO_DIR, load_image

MAX_SIDE = 384
JPEG_QUALITY = 90

SOURCE_DIR = Path(
    os.environ.get(
        "TANNINS_SOURCE_DIR",
        REPO_DIR.parent / "CS559_HA1_ObjectDetectionForARealWorldApplication" / "images",
    )
)


def main() -> None:
    if not SOURCE_DIR.exists():
        raise SystemExit(f"Source folder not found: {SOURCE_DIR}\nSet TANNINS_SOURCE_DIR to override.")

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    n, before, after = 0, 0, 0
    for path in sorted(SOURCE_DIR.iterdir()):
        if path.suffix.lower() not in IMAGE_EXTS:
            continue
        img = load_image(path)  # applies EXIF rotation, RGB
        img.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
        # Keep the full original filename (some stems exist as both .jpg and .jpeg).
        out = IMAGES_DIR / (path.name if path.suffix.lower() in {".jpg", ".jpeg"} else path.stem + ".jpg")
        img.save(out, "JPEG", quality=JPEG_QUALITY)
        before += path.stat().st_size
        after += out.stat().st_size
        n += 1

    sources = SOURCE_DIR / "SOURCES.md"
    if sources.exists():
        shutil.copyfile(sources, IMAGES_DIR.parent / "SOURCES.md")

    print(f"Resized {n} images: {before / 1e6:.0f} MB -> {after / 1e6:.1f} MB in {IMAGES_DIR}")


if __name__ == "__main__":
    main()
