"""Export owner + partner (+ Ikan when present) boxes to a YOLO detect dataset.

Writes under ml/yolo_detect/:
  images/{train,val,test}/<safe_stem>.jpg
  labels/{train,val,test}/<safe_stem>.txt
  data.yaml
  summary.json

Boxes use classifierId taxonomy (guppy shared; Endler separate). Frame splits
reuse frozen owner/partner assignments from detect_manifest.csv when available.
"""

from __future__ import annotations

import json
import shutil
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from common import (
    DETECT_MANIFEST,
    LABELS_BOXES,
    REPO_DIR,
    SEED,
    classifier_id_for_taxonomy,
    load_label_classes,
)
from prepare_detection_dataset import (
    TARGET,
    assign_splits,
    collect_entries,
    load_frozen_splits,
    resolve_frame,
)

YOLO_DIR = REPO_DIR / "ml" / "yolo_detect"
IMG_DIR = YOLO_DIR / "images"
LBL_DIR = YOLO_DIR / "labels"

# Stable class order for YOLO head (matches Scan multiclass taxonomy).
CLASS_ORDER = [
    "african_dwarf_frog",
    "betta",
    "endler_guppy",
    "golden_tetra",
    "guppy",
    "kuhli_loach",
    "neocaridina",
    "neon_tetra",
    "platy",
    "zebra_danio",
]


def safe_stem(frame_id: str) -> str:
    """Filesystem-safe unique stem from frame_id (keeps source prefix)."""
    return (
        frame_id.replace("\\", "/")
        .replace("/", "__")
        .replace(" ", "_")
        .replace(":", "_")
    )


def box_to_yolo(box: dict) -> tuple[float, float, float, float] | None:
    """Convert normalized top-left xywh → YOLO cxcywh; clamp to [0,1]."""
    try:
        x, y, w, h = float(box["x"]), float(box["y"]), float(box["w"]), float(box["h"])
    except (KeyError, TypeError, ValueError):
        return None
    if w <= 0 or h <= 0:
        return None
    cx = x + w / 2.0
    cy = y + h / 2.0
    cx = min(1.0, max(0.0, cx))
    cy = min(1.0, max(0.0, cy))
    w = min(1.0, max(1e-6, w))
    h = min(1.0, max(1e-6, h))
    # Keep box inside image after clamp
    if cx - w / 2 < 0:
        w = 2 * cx
    if cy - h / 2 < 0:
        h = 2 * cy
    if cx + w / 2 > 1:
        w = 2 * (1 - cx)
    if cy + h / 2 > 1:
        h = 2 * (1 - cy)
    if w <= 0 or h <= 0:
        return None
    return cx, cy, w, h


def classifier_names() -> dict[str, str]:
    labels = {}
    for c in load_label_classes()["classes"]:
        cid = c.get("classifierId")
        if cid:
            labels[cid] = c.get("name") or cid
    # Prefer short shared names for merged ids
    labels["guppy"] = "Guppy"
    return labels


def main() -> None:
    rng = np.random.default_rng(SEED)
    class_to_idx = {c: i for i, c in enumerate(CLASS_ORDER)}
    known = set(CLASS_ORDER)

    frozen = load_frozen_splits(DETECT_MANIFEST)
    entries = collect_entries(frozen=frozen)

    # One entry per frame_id (collect_entries already expands owner stems)
    by_frame: dict[str, dict] = {}
    for e in entries:
        by_frame[e["frame_id"]] = e

    frame_labels: dict[str, str] = {}
    frame_lines: dict[str, list[str]] = {}
    skipped_frames = 0
    skipped_boxes = 0
    missing_images = 0
    by_source_boxes: Counter[str] = Counter()
    by_class_boxes: Counter[str] = Counter()

    for frame_id, entry in sorted(by_frame.items()):
        src = resolve_frame(frame_id, entry.get("filename_hint"))
        if src is None or not src.is_file():
            missing_images += 1
            skipped_frames += 1
            continue

        lines: list[str] = []
        labels_for_frame: list[str] = []
        for box in entry.get("boxes") or []:
            tid = box.get("label")
            cid = classifier_id_for_taxonomy(tid)
            if not cid or cid not in known:
                skipped_boxes += 1
                continue
            yolo = box_to_yolo(box)
            if yolo is None:
                skipped_boxes += 1
                continue
            cx, cy, w, h = yolo
            cls_i = class_to_idx[cid]
            lines.append(f"{cls_i} {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}")
            labels_for_frame.append(cid)
            by_source_boxes[entry["source"]] += 1
            by_class_boxes[cid] += 1

        if not lines:
            skipped_frames += 1
            continue

        frame_lines[frame_id] = lines
        frame_labels[frame_id] = Counter(labels_for_frame).most_common(1)[0][0]
        # stash resolved path for copy
        entry["_resolved"] = str(src)

    if not frame_lines:
        raise SystemExit("No YOLO frames exported — check boxes / partner_raw / images.")

    split_of = assign_splits(frame_labels, rng, frozen=frozen)
    frozen_used = sum(1 for fid in frame_labels if fid in frozen)

    # Clean + recreate dirs
    if YOLO_DIR.exists():
        shutil.rmtree(YOLO_DIR)
    for split in ("train", "val", "test"):
        (IMG_DIR / split).mkdir(parents=True, exist_ok=True)
        (LBL_DIR / split).mkdir(parents=True, exist_ok=True)

    written = 0
    by_split_frames: Counter[str] = Counter()
    by_split_boxes: Counter[str] = Counter()
    by_source_frames: Counter[str] = Counter()

    for frame_id, lines in frame_lines.items():
        split = split_of[frame_id]
        entry = by_frame[frame_id]
        src = Path(entry["_resolved"])
        stem = safe_stem(frame_id)
        # Always write .jpg for YOLO (convert if needed)
        dst_img = IMG_DIR / split / f"{stem}.jpg"
        dst_lbl = LBL_DIR / split / f"{stem}.txt"

        try:
            img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            img.save(dst_img, "JPEG", quality=92)
        except OSError:
            skipped_frames += 1
            continue

        dst_lbl.write_text("\n".join(lines) + "\n", encoding="utf-8")
        written += 1
        by_split_frames[split] += 1
        by_split_boxes[split] += len(lines)
        by_source_frames[entry["source"]] += 1

    names = CLASS_ORDER
    display = classifier_names()
    # path: . so the yaml is portable when the dataset folder moves
    yaml_text = (
        "# Auto-generated by export_yolo_detect.py — do not edit by hand\n"
        "path: .\n"
        "train: images/train\n"
        "val: images/val\n"
        "test: images/test\n"
        f"nc: {len(names)}\n"
        "names:\n"
        + "".join(f"  {i}: {n}\n" for i, n in enumerate(names))
    )
    (YOLO_DIR / "data.yaml").write_text(yaml_text, encoding="utf-8")

    summary = {
        "version": 1,
        "seed": SEED,
        "frames": written,
        "boxes": sum(by_split_boxes.values()),
        "skipped_frames": skipped_frames,
        "skipped_boxes": skipped_boxes,
        "missing_images": missing_images,
        "frozen_frames_reused": frozen_used,
        "frozen_split_pool": len(frozen),
        "classes": names,
        "class_labels": {c: display.get(c, c) for c in names},
        "by_split_frames": dict(by_split_frames),
        "by_split_boxes": dict(by_split_boxes),
        "by_class_boxes": dict(sorted(by_class_boxes.items())),
        "by_source_frames": dict(by_source_frames),
        "by_source_boxes": dict(by_source_boxes),
        "note": (
            "YOLO detect dataset from owner+partner(+Ikan if present) full frames. "
            "classifierId merges; Endler separate. Splits reuse detect_manifest frozen "
            "owner/partner frame assignments when available. Ikan skipped when raw missing."
        ),
    }
    (YOLO_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Wrote {written} frames / {summary['boxes']} boxes → {YOLO_DIR}")
    print(f"Frozen frames reused: {frozen_used} / pool {len(frozen)}")
    print("frames by split:", dict(by_split_frames))
    print("boxes by class:", dict(sorted(by_class_boxes.items())))
    print("sources:", dict(by_source_frames))
    if missing_images:
        print(f"missing images skipped: {missing_images} (Ikan raw absent is expected)")


if __name__ == "__main__":
    main()
