"""Ingest Ikan Hias v2 COCO into Tannins annotations + resized inventory crops.

Maps:
  Ikan Guppi      → guppy       (unsexed; do not invent male/female)
  Ikan Neon Tatra → neon_tetra
  Ikan Platy      → platy

Excludes: Ikan (generic), Ikan Angelfish, and any other class.

Writes:
  ml/labels/ikan_hias_annotations.json
  data/images/rf_ikan_<taxonomyId>_<stem>_boxN.jpg  (max side 384)

Reports original-image counts vs usable crop counts and near-duplicates
against existing data/images/.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

from common import IMAGE_EXTS, IMAGES_DIR, REPO_DIR, load_image
from fetch_ikan_hias import OUT_DIR, SOURCE_TXT, VERSION, find_coco_json, write_provenance

MAX_SIDE = 384
JPEG_QUALITY = 90
NEAR_DUP_HAMMING = 5

ANN_DST = REPO_DIR / "ml" / "labels" / "ikan_hias_annotations.json"
INGEST_SUMMARY = REPO_DIR / "ml" / "labels" / "ikan_hias_ingest_summary.json"

CLASS_MAP = {
    "ikan guppi": "guppy",
    "ikan neon tatra": "neon_tetra",
    "ikan platy": "platy",
}
EXCLUDE = {
    "ikan",
    "ikan angelfish",
}


def safe_stem(name: str) -> str:
    stem = Path(name).stem
    stem = re.sub(r"\s+", "_", stem)
    return re.sub(r"[^A-Za-z0-9._-]+", "_", stem)


def average_hash(img: Image.Image) -> np.ndarray:
    small = img.convert("L").resize((8, 8), Image.Resampling.LANCZOS)
    px = np.asarray(small, dtype=np.float32)
    return (px > px.mean()).flatten()


def load_existing_hashes() -> list[tuple[str, np.ndarray]]:
    out: list[tuple[str, np.ndarray]] = []
    if not IMAGES_DIR.is_dir():
        return out
    for path in sorted(IMAGES_DIR.iterdir()):
        if path.suffix.lower() not in IMAGE_EXTS:
            continue
        if path.name.startswith("rf_ikan_"):
            continue
        try:
            img = load_image(path)
        except OSError:
            continue
        out.append((path.name, average_hash(img)))
    return out


def resolve_image_path(coco_root: Path, file_name: str, split_hint: str | None) -> Path | None:
    direct = coco_root / file_name
    if direct.is_file():
        return direct
    if split_hint:
        cand = coco_root / split_hint / file_name
        if cand.is_file():
            return cand
    matches = list(coco_root.rglob(file_name))
    return matches[0] if matches else None


def coco_box_to_norm(bbox: list[float], width: int, height: int) -> dict | None:
    # COCO bbox: [x, y, w, h] in pixels
    x, y, w, h = bbox
    if width <= 0 or height <= 0 or w <= 1 or h <= 1:
        return None
    return {
        "x": max(0.0, x / width),
        "y": max(0.0, y / height),
        "w": min(1.0, w / width),
        "h": min(1.0, h / height),
    }


def crop_norm(img: Image.Image, box: dict, padding: float = 0.10) -> Image.Image | None:
    W, H = img.size
    x, y, bw, bh = box["x"], box["y"], box["w"], box["h"]
    px, py = bw * padding, bh * padding
    left = max(0, (x - px) * W)
    top = max(0, (y - py) * H)
    right = min(W, (x + bw + px) * W)
    bottom = min(H, (y + bh + py) * H)
    if right <= left + 1 or bottom <= top + 1:
        return None
    return img.crop((int(left), int(top), int(right), int(bottom)))


def main() -> None:
    coco_path = find_coco_json(OUT_DIR) if OUT_DIR.exists() else None
    if not coco_path:
        raise SystemExit(
            f"Ikan Hias COCO not found under {OUT_DIR}.\n"
            "Run: python ml/fetch_ikan_hias.py   # or --zip /path/to/coco.zip"
        )
    coco_root = coco_path.parent
    # Roboflow often nests train/valid/test each with their own JSON; prefer root that
    # contains images. If annotations sit inside a split folder, coco_root is that folder.
    data = json.loads(coco_path.read_text(encoding="utf-8"))

    # Some exports ship one JSON per split — merge siblings if present.
    ann_files = sorted(OUT_DIR.rglob("_annotations.coco.json"))
    if len(ann_files) > 1:
        images: dict[int, dict] = {}
        categories: dict[int, dict] = {}
        annotations: list[dict] = []
        for path in ann_files:
            blob = json.loads(path.read_text(encoding="utf-8"))
            split_name = path.parent.name
            for cat in blob.get("categories") or []:
                categories[int(cat["id"])] = cat
            for im in blob.get("images") or []:
                im = dict(im)
                im["_split"] = split_name
                im["_ann_dir"] = str(path.parent)
                images[int(im["id"])] = im
            for ann in blob.get("annotations") or []:
                annotations.append(ann)
        data = {
            "images": list(images.values()),
            "categories": list(categories.values()),
            "annotations": annotations,
        }
        # resolve paths relative to each image's ann dir
        resolve_root_by_id = {int(im["id"]): Path(im["_ann_dir"]) for im in images.values()}
    else:
        resolve_root_by_id = {int(im["id"]): coco_root for im in data.get("images") or []}

    cat_by_id = {int(c["id"]): c for c in data.get("categories") or []}
    anns_by_image: dict[int, list[dict]] = defaultdict(list)
    for ann in data.get("annotations") or []:
        anns_by_image[int(ann["image_id"])].append(ann)

    # Clear prior rf_ikan_ inventory crops for a clean re-run.
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    for old in IMAGES_DIR.glob("rf_ikan_*"):
        old.unlink()

    existing_hashes = load_existing_hashes()

    out_ann: dict[str, dict] = {}
    images_kept: set[str] = set()
    images_with_excluded_only: set[str] = set()
    crop_counts: Counter[str] = Counter()
    image_counts: Counter[str] = Counter()  # taxonomy ids with ≥1 kept box
    excluded_box_counts: Counter[str] = Counter()
    skipped_boxes = 0
    missing_images = 0
    near_dup_hits: list[dict] = []

    for im in data.get("images") or []:
        image_id = int(im["id"])
        file_name = im["file_name"]
        width = int(im.get("width") or 0)
        height = int(im.get("height") or 0)
        split_hint = im.get("_split")
        root = resolve_root_by_id.get(image_id, coco_root)
        src = resolve_image_path(root, file_name, split_hint)
        if not src:
            # try OUT_DIR-wide
            src = resolve_image_path(OUT_DIR, file_name, split_hint)
        if not src:
            missing_images += 1
            continue

        try:
            img = load_image(src)
        except OSError:
            missing_images += 1
            continue
        if not width or not height:
            width, height = img.size

        frame_key = f"ikan_hias/{safe_stem(file_name)}{Path(file_name).suffix.lower()}"
        # Prefer a stable relative name under external storage
        rel_frame = f"external/ikan-hias/v{VERSION}/{src.relative_to(OUT_DIR).as_posix()}"

        boxes_out: list[dict] = []
        crop_paths: list[str] = []
        tax_on_frame: set[str] = set()

        for i, ann in enumerate(anns_by_image.get(image_id, []), start=1):
            cat = cat_by_id.get(int(ann["category_id"]), {})
            original = (cat.get("name") or "").strip()
            key = original.lower()
            if key in EXCLUDE or key not in CLASS_MAP:
                if original:
                    excluded_box_counts[original] += 1
                else:
                    excluded_box_counts["<unknown>"] += 1
                skipped_boxes += 1
                continue
            tid = CLASS_MAP[key]
            bbox = ann.get("bbox")
            if not bbox or len(bbox) != 4:
                skipped_boxes += 1
                continue
            norm = coco_box_to_norm([float(v) for v in bbox], width, height)
            if not norm:
                skipped_boxes += 1
                continue
            crop = crop_norm(img, norm)
            if crop is None:
                skipped_boxes += 1
                continue

            crop.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
            out_name = f"rf_ikan_{tid}_{safe_stem(file_name)}_box{i}.jpg"
            out_path = IMAGES_DIR / out_name
            crop.save(out_path, "JPEG", quality=JPEG_QUALITY)

            # Near-dup vs existing inventory (report only).
            ch = average_hash(crop)
            for other_name, oh in existing_hashes:
                dist = int(np.count_nonzero(ch != oh))
                if dist <= NEAR_DUP_HAMMING:
                    near_dup_hits.append(
                        {
                            "crop": out_name,
                            "matched_existing": other_name,
                            "hamming": dist,
                            "taxonomy_id": tid,
                        }
                    )
                    break

            boxes_out.append(
                {
                    "x": norm["x"],
                    "y": norm["y"],
                    "w": norm["w"],
                    "h": norm["h"],
                    "label": tid,
                    "original_class": original,
                    "coco_ann_id": ann.get("id"),
                }
            )
            crop_paths.append(f"images/{out_name}")
            crop_counts[tid] += 1
            tax_on_frame.add(tid)

        if not boxes_out:
            if anns_by_image.get(image_id):
                images_with_excluded_only.add(frame_key)
            continue

        for tid in tax_on_frame:
            image_counts[tid] += 1
        images_kept.add(frame_key)
        out_ann[rel_frame] = {
            "status": "imported",
            "source_dataset": "ikan-hias",
            "version": VERSION,
            "coco_image_id": image_id,
            "file_name": file_name,
            "width": width,
            "height": height,
            "boxes": boxes_out,
            "crops": crop_paths,
        }

    ANN_DST.parent.mkdir(parents=True, exist_ok=True)
    ANN_DST.write_text(json.dumps(out_ann, indent=2), encoding="utf-8")
    write_provenance(extra=f"Ingest wrote {ANN_DST.relative_to(REPO_DIR)} ({len(out_ann)} frames).")

    summary = {
        "dataset": "ikan-hias",
        "version": VERSION,
        "coco_annotations": str(coco_path.relative_to(REPO_DIR)),
        "frames_with_usable_boxes": len(out_ann),
        "frames_excluded_only": len(images_with_excluded_only),
        "missing_or_unreadable_images": missing_images,
        "skipped_boxes": skipped_boxes,
        "original_images_per_taxonomy": dict(sorted(image_counts.items())),
        "usable_crops_per_taxonomy": dict(sorted(crop_counts.items())),
        "excluded_boxes_by_original_class": dict(sorted(excluded_box_counts.items())),
        "near_duplicate_hits_vs_existing_images": len(near_dup_hits),
        "near_duplicate_examples": near_dup_hits[:25],
        "class_map": CLASS_MAP,
        "excluded_classes": sorted(EXCLUDE),
        "note": (
            "Ikan Guppi → taxonomy guppy (unsexed). "
            "Training merges male/female/dumbo/unsexed via classifierId=guppy; Endlers separate."
        ),
    }
    INGEST_SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Append SOURCES.md section if missing.
    sources = REPO_DIR / "data" / "SOURCES.md"
    marker = "## Ikan Hias (Roboflow Universe)"
    note = (
        f"\n\n{marker}\n\n"
        f"- Dataset: [{UNIVERSE_LABEL}]({UNIVERSE_URL_CONST}) **v{VERSION}** (COCO, no augmentations)\n"
        f"- Kept: Ikan Guppi → `guppy`, Ikan Neon Tatra → `neon_tetra`, Ikan Platy → `platy`\n"
        f"- Excluded: Ikan (generic), Ikan Angelfish\n"
        f"- Raw: `data/external/ikan-hias/` (gitignored); annotations: `ml/labels/ikan_hias_annotations.json`\n"
        f"- Inventory crops: `data/images/rf_ikan_*`\n"
        f"- License: verify on Universe before redistributing (see `data/external/ikan-hias/SOURCE.txt`)\n"
        f"- Frames with usable boxes: **{len(out_ann)}**; "
        f"crops: {dict(sorted(crop_counts.items()))}\n"
    )
    if sources.exists():
        cur = sources.read_text(encoding="utf-8")
        if marker not in cur:
            sources.write_text(cur + note, encoding="utf-8")

    print(f"Wrote {ANN_DST} ({len(out_ann)} frames)")
    print(f"Usable crops: {dict(sorted(crop_counts.items()))}  total={sum(crop_counts.values())}")
    print(f"Original images (per taxonomy, ≥1 kept box): {dict(sorted(image_counts.items()))}")
    print(f"Excluded boxes: {dict(sorted(excluded_box_counts.items()))}")
    print(f"Near-dup hits vs existing images/: {len(near_dup_hits)}")
    print(f"Summary: {INGEST_SUMMARY}")
    if SOURCE_TXT.exists():
        print(f"Provenance: {SOURCE_TXT}")


UNIVERSE_LABEL = "Ikan Hias"
UNIVERSE_URL_CONST = "https://universe.roboflow.com/aquarium-ikan-hias/ikan-hias"


if __name__ == "__main__":
    main()
