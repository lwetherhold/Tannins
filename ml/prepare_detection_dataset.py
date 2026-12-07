"""A1: build a detection/localization crop dataset from boxed frames.

Reads owner boxes (ml/labels/boxes.json) + partner_annotations.json, exports
padded crops under data/detect_crops/<classifierId>/, and writes a frame-grouped
train/val/test split:

  ml/splits/detect_manifest.csv
  ml/splits/detect_summary.json

All crops from the same source frame stay in one split (no leakage).
Labels use classifierId (dumbo_guppy → male_guppy; Endlers stay separate).
"""

from __future__ import annotations

import json
import shutil
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from common import (
    DETECT_CROPS_DIR,
    DETECT_MANIFEST,
    IMAGES_DIR,
    LABELS_BOXES,
    PARTNER_ANN,
    PARTNER_RAW_DIR,
    SEED,
    SPLITS_DIR,
    classifier_id_for_taxonomy,
    load_label_classes,
)

PADDING = 0.10
TARGET = {"train": 0.70, "val": 0.15, "test": 0.15}
JPEG_QUALITY = 92


def crop_box(img: Image.Image, box: dict, padding: float = PADDING) -> Image.Image | None:
    w, h = img.size
    x, y, bw, bh = float(box["x"]), float(box["y"]), float(box["w"]), float(box["h"])
    px, py = bw * padding, bh * padding
    left = max(0, (x - px) * w)
    top = max(0, (y - py) * h)
    right = min(w, (x + bw + px) * w)
    bottom = min(h, (y + bh + py) * h)
    if right <= left + 1 or bottom <= top + 1:
        return None
    return img.crop((int(left), int(top), int(right), int(bottom)))


def resolve_frame(image_id: str, filename_hint: str | None = None) -> Path | None:
    if image_id.startswith("images/"):
        path = IMAGES_DIR / Path(image_id).name
        return path if path.is_file() else None
    if image_id.startswith("partner_raw/"):
        name = Path(image_id).name
        path = PARTNER_RAW_DIR / name
        if path.is_file():
            return path
        # Fall back to original partner filename (spaces etc.)
        if filename_hint:
            alt = PARTNER_RAW_DIR / filename_hint
            if alt.is_file():
                return alt
        matches = [p for p in PARTNER_RAW_DIR.iterdir() if p.is_file() and p.name.lower() == name.lower()]
        return matches[0] if matches else None
    # Bare partner filename key
    path = PARTNER_RAW_DIR / image_id
    if path.is_file():
        return path
    path = IMAGES_DIR / Path(image_id).name
    return path if path.is_file() else None


def collect_entries() -> list[dict]:
    entries: list[dict] = []
    if LABELS_BOXES.is_file():
        data = json.loads(LABELS_BOXES.read_text(encoding="utf-8"))
        for image_id, ann in (data.get("images") or {}).items():
            if not ann or ann.get("status") == "no_animal":
                continue
            boxes = ann.get("boxes") or []
            if not boxes:
                continue
            entries.append(
                {
                    "frame_id": image_id if "/" in image_id else f"images/{image_id}",
                    "source": "owner",
                    "boxes": boxes,
                    "filename_hint": Path(image_id).name,
                }
            )
    if PARTNER_ANN.is_file():
        partner = json.loads(PARTNER_ANN.read_text(encoding="utf-8"))
        for filename, ann in partner.items():
            boxes = (ann or {}).get("boxes") or []
            if not boxes:
                continue
            status = (ann or {}).get("status") or ""
            if status in ("no_fish", "no_animal"):
                continue
            entries.append(
                {
                    "frame_id": f"partner_raw/{filename}",
                    "source": "partner",
                    "boxes": boxes,
                    "filename_hint": filename,
                }
            )
    return entries


def assign_splits(frame_labels: dict[str, str], rng: np.random.Generator) -> dict[str, str]:
    """Stratified greedy split of frames by their primary (majority) class."""
    by_class: dict[str, list[str]] = defaultdict(list)
    for frame_id, label in frame_labels.items():
        by_class[label].append(frame_id)

    splits: dict[str, str] = {}
    counts = {"train": 0, "val": 0, "test": 0}
    for label, frames in sorted(by_class.items()):
        order = list(frames)
        rng.shuffle(order)
        n = len(order)
        n_test = max(1, round(n * TARGET["test"])) if n >= 5 else (1 if n >= 3 else 0)
        n_val = max(1, round(n * TARGET["val"])) if n >= 5 else (1 if n >= 3 else 0)
        if n_test + n_val >= n:
            n_test = min(1, n // 3)
            n_val = min(1, max(0, n // 3))
        for i, frame_id in enumerate(order):
            if i < n_test:
                split = "test"
            elif i < n_test + n_val:
                split = "val"
            else:
                split = "train"
            splits[frame_id] = split
            counts[split] += 1
    return splits


def main() -> None:
    rng = np.random.default_rng(SEED)
    known = {c["id"] for c in load_label_classes()["classes"] if c.get("classifierId")}

    if DETECT_CROPS_DIR.exists():
        shutil.rmtree(DETECT_CROPS_DIR)
    DETECT_CROPS_DIR.mkdir(parents=True, exist_ok=True)

    entries = collect_entries()
    rows: list[dict] = []
    frame_box_labels: dict[str, list[str]] = defaultdict(list)
    skipped_frames = 0
    skipped_boxes = 0

    for entry in entries:
        src = resolve_frame(entry["frame_id"], entry.get("filename_hint"))
        if not src:
            skipped_frames += 1
            continue
        try:
            img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        except OSError:
            skipped_frames += 1
            continue

        frame_id = entry["frame_id"]
        stem = Path(entry.get("filename_hint") or frame_id).stem.replace(" ", "_")
        for i, box in enumerate(entry["boxes"], start=1):
            tid = box.get("label")
            if tid not in known and tid not in {c["id"] for c in load_label_classes()["classes"]}:
                skipped_boxes += 1
                continue
            cid = classifier_id_for_taxonomy(tid)
            if not cid:
                skipped_boxes += 1
                continue
            crop = crop_box(img, box)
            if crop is None:
                skipped_boxes += 1
                continue
            out_dir = DETECT_CROPS_DIR / cid
            out_dir.mkdir(parents=True, exist_ok=True)
            rel = f"{cid}/{stem}_box{i}.jpg"
            out_path = DETECT_CROPS_DIR / rel
            crop.save(out_path, "JPEG", quality=JPEG_QUALITY)
            rows.append(
                {
                    "crop_path": rel.replace("\\", "/"),
                    "frame_id": frame_id,
                    "source": entry["source"],
                    "taxonomy_id": tid,
                    "label": cid,
                    "box_index": str(i),
                }
            )
            frame_box_labels[frame_id].append(cid)

    if not rows:
        raise SystemExit("No detection crops written — check boxes.json / partner_raw.")

    # Primary frame label = majority classifierId on that frame
    frame_primary = {}
    for frame_id, labels in frame_box_labels.items():
        frame_primary[frame_id] = Counter(labels).most_common(1)[0][0]

    split_of = assign_splits(frame_primary, rng)
    for row in rows:
        row["split"] = split_of[row["frame_id"]]
        row["frame_primary"] = frame_primary[row["frame_id"]]

    SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    fields = ["crop_path", "frame_id", "source", "taxonomy_id", "label", "box_index", "frame_primary", "split"]
    with DETECT_MANIFEST.open("w", newline="", encoding="utf-8") as f:
        import csv

        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    by_split = Counter(r["split"] for r in rows)
    by_label = Counter(r["label"] for r in rows)
    by_source = Counter(r["source"] for r in rows)
    frames = len(frame_primary)
    summary = {
        "version": 1,
        "seed": SEED,
        "padding": PADDING,
        "crops": len(rows),
        "frames": frames,
        "skipped_frames": skipped_frames,
        "skipped_boxes": skipped_boxes,
        "by_split": dict(by_split),
        "by_label": dict(sorted(by_label.items())),
        "by_source": dict(by_source),
        "frames_by_split": dict(Counter(split_of.values())),
        "note": (
            "Padded GT crops for classical crop→HOG+SVM localization/ID baseline. "
            "classifierId merges dumbo→male_guppy; Endlers separate."
        ),
    }
    (SPLITS_DIR / "detect_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote {len(rows)} crops from {frames} frames → {DETECT_CROPS_DIR}")
    print(f"manifest {DETECT_MANIFEST}")
    print(json.dumps(summary["by_split"], indent=2))
    print("labels:", dict(sorted(by_label.items())))


if __name__ == "__main__":
    main()
