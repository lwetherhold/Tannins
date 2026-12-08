"""A1: build a detection/localization crop dataset from boxed frames.

Reads owner boxes (ml/labels/boxes.json) + partner_annotations.json +
ikan_hias_annotations.json + aquariumai_annotations.json +
aquaai_fresh_water_annotations.json, exports padded crops under
data/detect_crops/<classifierId>/, and writes a frame-grouped
train/val/test split:

  ml/splits/detect_manifest.csv
  ml/splits/detect_summary.json

All crops from the same source frame stay in one split (no leakage).
AquariumAI / AquaAI Fresh Water variants share original_group_id for split
assignment. Labels use classifierId (male/female/dumbo/unsexed → guppy;
Endlers stay separate).

All prior detect_manifest rows (owner/partner/ikan/aquariumai/…) are preserved
verbatim; only new AquaAI Fresh Water groups get fresh seed-42 stratified splits.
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
    DETECT_CROPS_DIR,
    DETECT_MANIFEST,
    IKAN_HIAS_ANN,
    IKAN_HIAS_RAW_DIR,
    IMAGES_DIR,
    LABELS_BOXES,
    PARTNER_ANN,
    PARTNER_RAW_DIR,
    REPO_DIR,
    SEED,
    SPLITS_DIR,
    classifier_id_for_taxonomy,
    load_label_classes,
)

PADDING = 0.10
TARGET = {"train": 0.70, "val": 0.15, "test": 0.15}
JPEG_QUALITY = 92
IKAN_EXCLUDE_FRAMES = REPO_DIR / "ml" / "labels" / "ikan_hias_exclude_frames.json"
AQUARIUMAI_EXCLUDE_FRAMES = REPO_DIR / "ml" / "labels" / "aquariumai_exclude_frames.json"
AQUAAI_FW_EXCLUDE_FRAMES = REPO_DIR / "ml" / "labels" / "aquaai_fresh_water_exclude_frames.json"

# Sources whose rows+splits are frozen from a prior detect_manifest.
PRIOR_SOURCES = {"owner", "partner", "roboflow_ikan_hias", "roboflow_aquariumai"}


def load_exclude_frames(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    data = json.loads(path.read_text(encoding="utf-8"))
    return {str(x) for x in (data.get("frames") or [])}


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


def _existing_image_path(name: str) -> Path | None:
    """Resolve an images/ filename, tolerating .jpg ↔ .jpeg mismatches."""
    path = IMAGES_DIR / name
    if path.is_file():
        return path
    stem = Path(name).stem
    for ext in (".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"):
        alt = IMAGES_DIR / f"{stem}{ext}"
        if alt.is_file():
            return alt
    return None


def canonical_images_frame_id(image_id: str) -> str:
    """Prefer the on-disk filename under images/ so splits match prior manifests."""
    if not image_id.startswith("images/"):
        return image_id
    path = _existing_image_path(Path(image_id).name)
    if path:
        return f"images/{path.name}"
    return image_id


def resolve_frame(image_id: str, filename_hint: str | None = None) -> Path | None:
    if image_id.startswith("images/"):
        return _existing_image_path(Path(image_id).name)
    if image_id.startswith("partner_raw/"):
        name = Path(image_id).name
        path = PARTNER_RAW_DIR / name
        if path.is_file():
            return path
        if filename_hint:
            alt = PARTNER_RAW_DIR / filename_hint
            if alt.is_file():
                return alt
        if PARTNER_RAW_DIR.is_dir():
            matches = [p for p in PARTNER_RAW_DIR.iterdir() if p.is_file() and p.name.lower() == name.lower()]
            return matches[0] if matches else None
        return None
    if image_id.startswith("external/"):
        path = REPO_DIR / "data" / image_id
        if path.is_file():
            return path
        name = Path(image_id).name
        for raw_dir in (IKAN_HIAS_RAW_DIR, AQUARIUMAI_RAW_DIR, AQUAAI_FW_RAW_DIR):
            if raw_dir.is_dir():
                matches = list(raw_dir.rglob(name))
                if matches:
                    return matches[0]
        return None
    path = PARTNER_RAW_DIR / image_id
    if path.is_file():
        return path
    path = IMAGES_DIR / Path(image_id).name
    return path if path.is_file() else None


def partner_inventory_crop(tid: str, filename_hint: str, box_index: int) -> Path | None:
    """Fall back to adelina_* inventory crops when partner_raw is unavailable."""
    stem = Path(filename_hint).stem.replace(" ", "_")
    patterns = [
        f"adelina_{tid}_{stem}_box{box_index}_{tid}.jpg",
        f"adelina_{tid}_{stem}_box{box_index}.jpg",
    ]
    for name in patterns:
        path = IMAGES_DIR / name
        if path.is_file():
            return path
    matches = sorted(IMAGES_DIR.glob(f"adelina_{tid}_{stem}_box{box_index}*.jpg"))
    return matches[0] if matches else None


def inventory_crop_fallback(prefix: str, tid: str, frame_id: str, box_index: int) -> Path | None:
    stem_hint = Path(frame_id).name
    if ".rf." in stem_hint:
        stem_hint = stem_hint.split(".rf.")[0]
    else:
        stem_hint = Path(stem_hint).stem
    matches = sorted(IMAGES_DIR.glob(f"{prefix}{tid}_*_box{box_index}.jpg"))
    tight = [p for p in matches if stem_hint[:40] in p.name]
    pick = tight or matches
    return pick[0] if pick else None


def collect_entries(frozen: dict[str, str] | None = None) -> list[dict]:
    entries: list[dict] = []
    frozen = frozen or {}
    if LABELS_BOXES.is_file():
        data = json.loads(LABELS_BOXES.read_text(encoding="utf-8"))
        for image_id, ann in (data.get("images") or {}).items():
            if not ann or ann.get("status") == "no_animal":
                continue
            boxes = ann.get("boxes") or []
            if not boxes:
                continue
            raw_id = image_id if "/" in image_id else f"images/{image_id}"
            stem = Path(raw_id).stem
            disk_siblings = []
            for ext in (".jpg", ".jpeg", ".png"):
                sibling = IMAGES_DIR / f"{stem}{ext}"
                if sibling.is_file():
                    disk_siblings.append(f"images/{sibling.name}")
            frozen_hits = [sid for sid in disk_siblings if sid in frozen]
            if frozen_hits:
                chosen = frozen_hits
            else:
                chosen = [canonical_images_frame_id(raw_id)]
            for fid in sorted(set(chosen)):
                if not _existing_image_path(Path(fid).name):
                    continue
                entries.append(
                    {
                        "frame_id": fid,
                        "source": "owner",
                        "boxes": boxes,
                        "filename_hint": Path(fid).name,
                        "split_key": fid,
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
            fid = f"partner_raw/{filename}"
            entries.append(
                {
                    "frame_id": fid,
                    "source": "partner",
                    "boxes": boxes,
                    "filename_hint": filename,
                    "split_key": fid,
                }
            )
    if IKAN_HIAS_ANN.is_file():
        exclude = load_exclude_frames(IKAN_EXCLUDE_FRAMES)
        ikan = json.loads(IKAN_HIAS_ANN.read_text(encoding="utf-8"))
        for frame_id, ann in ikan.items():
            boxes = (ann or {}).get("boxes") or []
            if not boxes:
                continue
            fid = frame_id if frame_id.startswith("external/") else f"external/{frame_id}"
            if fid in exclude:
                continue
            entries.append(
                {
                    "frame_id": fid,
                    "source": "roboflow_ikan_hias",
                    "boxes": boxes,
                    "filename_hint": (ann or {}).get("file_name") or Path(frame_id).name,
                    "split_key": fid,
                }
            )
    if AQUARIUMAI_ANN.is_file():
        exclude = load_exclude_frames(AQUARIUMAI_EXCLUDE_FRAMES)
        aqua = json.loads(AQUARIUMAI_ANN.read_text(encoding="utf-8"))
        for frame_id, ann in aqua.items():
            boxes = (ann or {}).get("boxes") or []
            if not boxes:
                continue
            fid = frame_id if frame_id.startswith("external/") else f"external/{frame_id}"
            if fid in exclude:
                continue
            group = (ann or {}).get("original_group_id") or Path(fid).stem
            entries.append(
                {
                    "frame_id": fid,
                    "source": "roboflow_aquariumai",
                    "boxes": boxes,
                    "filename_hint": (ann or {}).get("file_name") or Path(frame_id).name,
                    "split_key": f"aquariumai_group:{group}",
                    "original_group_id": group,
                }
            )
    if AQUAAI_FW_ANN.is_file():
        exclude = load_exclude_frames(AQUAAI_FW_EXCLUDE_FRAMES)
        aqua_fw = json.loads(AQUAAI_FW_ANN.read_text(encoding="utf-8"))
        for frame_id, ann in aqua_fw.items():
            boxes = (ann or {}).get("boxes") or []
            if not boxes:
                continue
            fid = frame_id if frame_id.startswith("external/") else f"external/{frame_id}"
            if fid in exclude:
                continue
            group = (ann or {}).get("original_group_id") or Path(fid).stem
            entries.append(
                {
                    "frame_id": fid,
                    "source": "roboflow_aquaai_fresh_water",
                    "boxes": boxes,
                    "filename_hint": (ann or {}).get("file_name") or Path(frame_id).name,
                    "split_key": f"aquaai_fw_group:{group}",
                    "original_group_id": group,
                }
            )
    return entries


def load_frozen_splits(path: Path = DETECT_MANIFEST) -> dict[str, str]:
    """Return frame_id → split for all prior-source rows from a prior manifest."""
    if not path.is_file():
        return {}
    frozen: dict[str, str] = {}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            source = row.get("source") or ""
            frame_id = row.get("frame_id") or ""
            split = row.get("split") or ""
            if source in PRIOR_SOURCES and frame_id and split in TARGET:
                frozen[frame_id] = split
    return frozen


def assign_splits(
    unit_labels: dict[str, str],
    rng: np.random.Generator,
    frozen_units: dict[str, str] | None = None,
) -> dict[str, str]:
    """Stratified split of split units by primary class; honor frozen assignments."""
    frozen_units = frozen_units or {}
    splits: dict[str, str] = {}
    remaining: dict[str, str] = {}

    for unit_id, label in unit_labels.items():
        if unit_id in frozen_units:
            splits[unit_id] = frozen_units[unit_id]
        else:
            remaining[unit_id] = label

    by_class: dict[str, list[str]] = defaultdict(list)
    for unit_id, label in remaining.items():
        by_class[label].append(unit_id)

    for label, units in sorted(by_class.items()):
        order = list(units)
        rng.shuffle(order)
        n = len(order)
        n_test = max(1, round(n * TARGET["test"])) if n >= 5 else (1 if n >= 3 else 0)
        n_val = max(1, round(n * TARGET["val"])) if n >= 5 else (1 if n >= 3 else 0)
        if n_test + n_val >= n:
            n_test = min(1, n // 3)
            n_val = min(1, max(0, n // 3))
        for i, unit_id in enumerate(order):
            if i < n_test:
                split = "test"
            elif i < n_test + n_val:
                split = "val"
            else:
                split = "train"
            splits[unit_id] = split
    return splits


def load_prior_rows(path: Path = DETECT_MANIFEST) -> list[dict]:
    """Keep prior owner/partner/ikan crop rows verbatim so eval splits stay stable."""
    if not path.is_file():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if (r.get("source") or "") in PRIOR_SOURCES]


def main() -> None:
    rng = np.random.default_rng(SEED)
    known = {c["id"] for c in load_label_classes()["classes"] if c.get("classifierId")}
    frozen = load_frozen_splits()
    prior_rows = load_prior_rows()
    prior_frame_ids = {r["frame_id"] for r in prior_rows}

    if DETECT_CROPS_DIR.exists():
        shutil.rmtree(DETECT_CROPS_DIR)
    DETECT_CROPS_DIR.mkdir(parents=True, exist_ok=True)

    entries = collect_entries(frozen=frozen)
    rows: list[dict] = []
    frame_box_labels: dict[str, list[str]] = defaultdict(list)
    frame_to_split_key: dict[str, str] = {}
    skipped_frames = 0
    skipped_boxes = 0

    entries_by_frame = {e["frame_id"]: e for e in entries}

    def export_crop_for_row(row: dict) -> bool:
        """Write detect_crops/<crop_path> for one manifest row. Returns ok."""
        entry = entries_by_frame.get(row["frame_id"])
        tid = row["taxonomy_id"]
        box_index = int(row["box_index"])
        rel = row["crop_path"]
        out_path = DETECT_CROPS_DIR / rel
        out_path.parent.mkdir(parents=True, exist_ok=True)

        crop = None
        if entry:
            src = resolve_frame(entry["frame_id"], entry.get("filename_hint"))
            full_img = None
            if src:
                try:
                    full_img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
                except OSError:
                    full_img = None
            boxes = entry.get("boxes") or []
            same = [b for b in boxes if b.get("label") == tid]
            box = same[box_index - 1] if len(same) >= box_index else (
                boxes[box_index - 1] if len(boxes) >= box_index else None
            )
            if full_img is not None and box is not None:
                crop = crop_box(full_img, box)
            if crop is None and entry["source"] == "partner":
                inv = partner_inventory_crop(str(tid), entry.get("filename_hint") or "", box_index)
                if inv:
                    try:
                        crop = ImageOps.exif_transpose(Image.open(inv)).convert("RGB")
                    except OSError:
                        crop = None
        if crop is None and row["source"] == "roboflow_ikan_hias":
            inv = inventory_crop_fallback("rf_ikan_", tid, row["frame_id"], box_index)
            if inv:
                try:
                    crop = ImageOps.exif_transpose(Image.open(inv)).convert("RGB")
                except OSError:
                    crop = None
        if crop is None and row["source"] == "roboflow_aquariumai":
            inv = inventory_crop_fallback("rf_aquariumai_", tid, row["frame_id"], box_index)
            if inv:
                try:
                    crop = ImageOps.exif_transpose(Image.open(inv)).convert("RGB")
                except OSError:
                    crop = None
        if crop is None and row["source"] == "roboflow_aquaai_fresh_water":
            inv = inventory_crop_fallback("rf_aquaai_", tid, row["frame_id"], box_index)
            if inv:
                try:
                    crop = ImageOps.exif_transpose(Image.open(inv)).convert("RGB")
                except OSError:
                    crop = None
        if crop is None:
            return False
        crop.save(out_path, "JPEG", quality=JPEG_QUALITY)
        return True

    # Only keep prior rows whose crops actually write (avoid orphaned manifest paths).
    for row in prior_rows:
        if export_crop_for_row(row):
            rows.append(dict(row))
            frame_box_labels[row["frame_id"]].append(row["label"])
            frame_to_split_key[row["frame_id"]] = row["frame_id"]
        else:
            skipped_boxes += 1

    for entry in entries:
        if entry["source"] in PRIOR_SOURCES and entry["frame_id"] in prior_frame_ids:
            continue  # row already preserved
        frame_id = entry["frame_id"]
        hint_path = Path(entry.get("filename_hint") or frame_id)
        stem = hint_path.stem.replace(" ", "_")
        suf = hint_path.suffix.lower().lstrip(".")
        if suf and suf != "jpg":
            stem = f"{stem}_{suf}"

        wrote_any = False
        for i, box in enumerate(entry["boxes"], start=1):
            tid = box.get("label")
            if tid not in known and tid not in {c["id"] for c in load_label_classes()["classes"]}:
                skipped_boxes += 1
                continue
            cid = classifier_id_for_taxonomy(tid)
            if not cid:
                skipped_boxes += 1
                continue
            rel = f"{cid}/{stem}_box{i}.jpg"
            row = {
                "crop_path": rel.replace("\\", "/"),
                "frame_id": frame_id,
                "source": entry["source"],
                "taxonomy_id": tid,
                "label": cid,
                "box_index": str(i),
            }
            if not export_crop_for_row(row):
                skipped_boxes += 1
                continue
            rows.append(row)
            frame_box_labels[frame_id].append(cid)
            frame_to_split_key[frame_id] = entry.get("split_key") or frame_id
            wrote_any = True

        if not wrote_any and entry["frame_id"] not in prior_frame_ids:
            skipped_frames += 1

    if not rows:
        raise SystemExit(
            "No detection crops written — check boxes.json / partner / ikan / "
            "aquariumai / aquaai_fresh_water annotations."
        )

    frame_primary = {}
    for frame_id, labels in frame_box_labels.items():
        frame_primary[frame_id] = Counter(labels).most_common(1)[0][0]

    # Build split units: prior frames stay 1:1; AquariumAI collapses by original_group_id.
    unit_labels: dict[str, str] = {}
    unit_members: dict[str, list[str]] = defaultdict(list)
    for frame_id, primary in frame_primary.items():
        unit = frame_to_split_key.get(frame_id, frame_id)
        unit_members[unit].append(frame_id)
        # Plurality across all frames in the unit
        if unit not in unit_labels:
            unit_labels[unit] = primary
        else:
            # Recompute later from aggregated labels
            pass

    unit_labels = {}
    for unit, members in unit_members.items():
        labels = []
        for fid in members:
            labels.extend(frame_box_labels[fid])
        unit_labels[unit] = Counter(labels).most_common(1)[0][0]

    frozen_units = {fid: split for fid, split in frozen.items()}
    # Also freeze prior units that match frame_ids
    split_of_units = assign_splits(unit_labels, rng, frozen_units=frozen_units)
    frame_split = {}
    for unit, members in unit_members.items():
        split = split_of_units[unit]
        for fid in members:
            frame_split[fid] = split

    frozen_used = sum(1 for fid in frame_primary if fid in frozen)
    for row in rows:
        if row["frame_id"] in prior_frame_ids and row.get("split") in TARGET:
            row["frame_primary"] = row.get("frame_primary") or frame_primary[row["frame_id"]]
            continue
        row["split"] = frame_split[row["frame_id"]]
        row["frame_primary"] = frame_primary[row["frame_id"]]

    SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    fields = ["crop_path", "frame_id", "source", "taxonomy_id", "label", "box_index", "frame_primary", "split"]
    with DETECT_MANIFEST.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    by_split = Counter(r["split"] for r in rows)
    by_label = Counter(r["label"] for r in rows)
    by_source = Counter(r["source"] for r in rows)
    by_taxonomy = Counter(r["taxonomy_id"] for r in rows)
    frames = len(frame_primary)
    aqua_groups = len([u for u in unit_members if str(u).startswith("aquariumai_group:")])
    aquaai_fw_groups = len([u for u in unit_members if str(u).startswith("aquaai_fw_group:")])
    summary = {
        "version": 4,
        "seed": SEED,
        "padding": PADDING,
        "crops": len(rows),
        "frames": frames,
        "aquariumai_original_groups": aqua_groups,
        "aquaai_fresh_water_original_groups": aquaai_fw_groups,
        "skipped_frames": skipped_frames,
        "skipped_boxes": skipped_boxes,
        "frozen_frames_reused": frozen_used,
        "frozen_split_pool": len(frozen),
        "by_split": dict(by_split),
        "by_label": dict(sorted(by_label.items())),
        "by_taxonomy_id": dict(sorted(by_taxonomy.items())),
        "by_source": dict(by_source),
        "frames_by_split": dict(Counter(frame_split.values())),
        "note": (
            "Padded GT crops for classical crop→HOG+SVM localization/ID baseline. "
            "classifierId merges male/female/dumbo/unsexed → guppy; Endlers separate. "
            "Prior owner/partner/ikan/aquariumai rows+splits preserved; AquaAI Fresh Water "
            "appends with original_group_id split units so related variants stay together."
        ),
    }
    (SPLITS_DIR / "detect_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote {len(rows)} crops from {frames} frames → {DETECT_CROPS_DIR}")
    print(f"Frozen prior frames reused: {frozen_used} / pool {len(frozen)}")
    print(f"AquariumAI original groups: {aqua_groups}")
    print(f"AquaAI Fresh Water original groups: {aquaai_fw_groups}")
    print(f"manifest {DETECT_MANIFEST}")
    print(json.dumps(summary["by_split"], indent=2))
    print("labels:", dict(sorted(by_label.items())))
    print("sources:", dict(by_source))


if __name__ == "__main__":
    main()
