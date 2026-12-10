"""Export owner + partner + Ikan + AquariumAI + AquaAI FW boxes to YOLO detect.

Writes under ml/yolo_detect/:
  images/{train,val,test}/<safe_stem>.jpg
  labels/{train,val,test}/<safe_stem>.txt
  data.yaml
  summary.json

Full frames only — requires raw trees under data/external/ when those
annotation JSONs are present. Never substitutes inventory crops for frames.
AquaAI ADF frames stay excluded via aquaai_fresh_water_exclude_frames.json.
Boxes use classifierId taxonomy (shared guppy; Endler separate; CPD included).
Frame splits reuse detect_manifest.csv assignments when available (same freeze
policy as prepare_detection_dataset for owner/partner/ikan/aquariumai + AquaAI).
"""

from __future__ import annotations

import csv
import json
import shutil
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from common import (
    AQUAAI_FW_ANN,
    AQUAAI_FW_RAW_DIR,
    AQUARIUMAI_ANN,
    AQUARIUMAI_RAW_DIR,
    DETECT_MANIFEST,
    IKAN_HIAS_ANN,
    IKAN_HIAS_RAW_DIR,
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
    resolve_frame,
)

YOLO_DIR = REPO_DIR / "ml" / "yolo_detect"
IMG_DIR = YOLO_DIR / "images"
LBL_DIR = YOLO_DIR / "labels"

# Stable class order for YOLO head (matches crop ResNet 11-class taxonomy).
CLASS_ORDER = [
    "african_dwarf_frog",
    "betta",
    "celestial_pearl_danio",
    "endler_guppy",
    "golden_tetra",
    "guppy",
    "kuhli_loach",
    "neocaridina",
    "neon_tetra",
    "platy",
    "zebra_danio",
]

REQUIRED_RAW = (
    (IKAN_HIAS_ANN, IKAN_HIAS_RAW_DIR, "Ikan Hias", "data/external/ikan-hias"),
    (AQUARIUMAI_ANN, AQUARIUMAI_RAW_DIR, "AquariumAI", "data/external/aquariumai"),
    (AQUAAI_FW_ANN, AQUAAI_FW_RAW_DIR, "AquaAI Fresh Water", "data/external/aquaai-fresh-water"),
)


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
    labels["guppy"] = "Guppy"
    labels["neocaridina"] = "Neocaridina shrimp"
    return labels


def require_external_raw() -> None:
    """Fail clearly if annotation JSONs exist but full-frame raw trees are missing."""
    missing: list[str] = []
    for ann_path, raw_dir, title, rel in REQUIRED_RAW:
        if not ann_path.is_file():
            continue
        if not raw_dir.is_dir():
            missing.append(f"{title}: annotations at {ann_path.name} but raw missing ({rel}/)")
            continue
        # Cheap sanity: at least one image under the tree
        has_img = any(
            p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
            for p in raw_dir.rglob("*")
        )
        if not has_img:
            missing.append(f"{title}: {rel}/ exists but has no images (cannot use inventory crops)")
    if missing:
        raise SystemExit(
            "YOLO detect export needs full frames, not inventory crops.\n"
            + "\n".join(f"  - {m}" for m in missing)
        )


def load_manifest_frame_splits(path: Path = DETECT_MANIFEST) -> dict[str, str]:
    """frame_id → split for every row in detect_manifest (all sources)."""
    if not path.is_file():
        return {}
    out: dict[str, str] = {}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            frame_id = row.get("frame_id") or ""
            split = row.get("split") or ""
            if frame_id and split in TARGET:
                out[frame_id] = split
    return out


def main() -> None:
    require_external_raw()

    rng = np.random.default_rng(SEED)
    class_to_idx = {c: i for i, c in enumerate(CLASS_ORDER)}
    known = set(CLASS_ORDER)

    manifest_splits = load_manifest_frame_splits(DETECT_MANIFEST)
    # collect_entries already skips AquaAI ADF + other exclude lists
    entries = collect_entries(frozen=manifest_splits)

    by_frame: dict[str, dict] = {}
    for e in entries:
        by_frame[e["frame_id"]] = e

    frame_labels: dict[str, str] = {}
    frame_lines: dict[str, list[str]] = {}
    frame_to_split_key: dict[str, str] = {}
    skipped_frames = 0
    skipped_boxes = 0
    missing_images = 0
    missing_by_source: Counter[str] = Counter()
    by_source_boxes: Counter[str] = Counter()
    by_class_boxes: Counter[str] = Counter()

    for frame_id, entry in sorted(by_frame.items()):
        src = resolve_frame(frame_id, entry.get("filename_hint"))
        if src is None or not src.is_file():
            missing_images += 1
            missing_by_source[entry["source"]] += 1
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
        frame_to_split_key[frame_id] = entry.get("split_key") or frame_id
        entry["_resolved"] = str(src)

    if missing_images:
        detail = ", ".join(f"{k}={v}" for k, v in sorted(missing_by_source.items()))
        raise SystemExit(
            f"YOLO export: {missing_images} annotated frames missing full-frame images "
            f"({detail}). Refusing to substitute inventory crops. Check data/external/."
        )

    if not frame_lines:
        raise SystemExit("No YOLO frames exported — check boxes / partner_raw / images / external.")

    # Split units: freeze any frame already in detect_manifest; group remaining
    # AquariumAI / AquaAI variants by split_key (same as prepare_detection_dataset).
    unit_members: dict[str, list[str]] = defaultdict(list)
    unit_box_labels: dict[str, list[str]] = defaultdict(list)
    for frame_id, primary in frame_labels.items():
        unit = frame_to_split_key.get(frame_id, frame_id)
        unit_members[unit].append(frame_id)
        # primary class for stratification of new units
        unit_box_labels[unit].append(primary)

    unit_labels = {
        unit: Counter(labs).most_common(1)[0][0] for unit, labs in unit_box_labels.items()
    }

    frozen_units: dict[str, str] = {}
    for unit, members in unit_members.items():
        # Prefer unanimous manifest split among members
        splits_seen = {manifest_splits[fid] for fid in members if fid in manifest_splits}
        if len(splits_seen) == 1:
            frozen_units[unit] = next(iter(splits_seen))
        elif len(splits_seen) > 1:
            # Conflict: freeze each member by its own frame split after unit assign
            # by picking majority vote so the unit stays together.
            votes = Counter(manifest_splits[fid] for fid in members if fid in manifest_splits)
            frozen_units[unit] = votes.most_common(1)[0][0]

    split_of_units = assign_splits(unit_labels, rng, frozen_units=frozen_units)
    split_of: dict[str, str] = {}
    for unit, members in unit_members.items():
        # Per-frame override when manifest already assigned that frame
        unit_split = split_of_units[unit]
        for fid in members:
            split_of[fid] = manifest_splits.get(fid, unit_split)

    frozen_used = sum(1 for fid in frame_labels if fid in manifest_splits)

    if YOLO_DIR.exists():
        try:
            shutil.rmtree(YOLO_DIR)
        except OSError:
            # Windows/OneDrive sometimes locks emptied dirs — move aside instead.
            bak = YOLO_DIR.with_name(YOLO_DIR.name + "_old")
            if bak.exists():
                shutil.rmtree(bak, ignore_errors=True)
            try:
                YOLO_DIR.rename(bak)
            except OSError as exc:
                raise SystemExit(f"Could not clear {YOLO_DIR}: {exc}") from exc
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
    # Portable path: train_yolo_detect.py rewrites this to an absolute dir at runtime.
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
        "version": 2,
        "seed": SEED,
        "frames": written,
        "boxes": sum(by_split_boxes.values()),
        "skipped_frames": skipped_frames,
        "skipped_boxes": skipped_boxes,
        "missing_images": missing_images,
        "frozen_frames_reused": frozen_used,
        "frozen_split_pool": len(manifest_splits),
        "classes": names,
        "class_labels": {c: display.get(c, c) for c in names},
        "by_split_frames": dict(by_split_frames),
        "by_split_boxes": dict(by_split_boxes),
        "by_class_boxes": dict(sorted(by_class_boxes.items())),
        "by_source_frames": dict(by_source_frames),
        "by_source_boxes": dict(by_source_boxes),
        "note": (
            "YOLO detect dataset from owner+partner+Ikan+AquariumAI+AquaAI FW full frames. "
            "AquaAI ADF excluded. classifierId merges; Endler separate; CPD included. "
            "Splits reuse detect_manifest frame assignments when available. "
            "Fails if external raw trees are missing (no inventory-crop substitute)."
        ),
    }
    (YOLO_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Wrote {written} frames / {summary['boxes']} boxes → {YOLO_DIR}")
    print(f"Frozen frames reused: {frozen_used} / pool {len(manifest_splits)}")
    print("frames by split:", dict(by_split_frames))
    print("boxes by class:", dict(sorted(by_class_boxes.items())))
    print("sources:", dict(by_source_frames))


if __name__ == "__main__":
    main()
