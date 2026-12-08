"""Audit AquariumAI near-dup hits vs existing inventories and Scan gallery.

Writes:
  ml/results/aquariumai_near_dup_audit.json
  ml/labels/aquariumai_exclude_frames.json  (cross-split / reserved-eval conflicts)

Policy (Ikan precedent): exclude NEW AquariumAI frames/groups only; never move
prior held-out assignments. If a whole original_group overlaps reserved eval /
pilot photos, exclude that family.
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

from common import DETECT_MANIFEST, IMAGES_DIR, REPO_DIR, RESULTS_DIR, load_image

ANN = REPO_DIR / "ml" / "labels" / "aquariumai_annotations.json"
INGEST_SUMMARY = REPO_DIR / "ml" / "labels" / "aquariumai_ingest_summary.json"
EXCLUDE_OUT = REPO_DIR / "ml" / "labels" / "aquariumai_exclude_frames.json"
AUDIT_OUT = RESULTS_DIR / "aquariumai_near_dup_audit.json"
GALLERY_MANIFEST = REPO_DIR / "public" / "scan-gallery" / "manifest.json"
NEAR_DUP_HAMMING = 5


def average_hash(img: Image.Image) -> np.ndarray:
    small = img.convert("L").resize((8, 8), Image.Resampling.LANCZOS)
    px = np.asarray(small, dtype=np.float32)
    return (px > px.mean()).flatten()


def hash_path(path: Path) -> np.ndarray | None:
    try:
        return average_hash(load_image(path))
    except OSError:
        return None


def load_split_by_frame() -> dict[str, str]:
    if not DETECT_MANIFEST.is_file():
        return {}
    out: dict[str, str] = {}
    with DETECT_MANIFEST.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            fid = row.get("frame_id") or ""
            split = row.get("split") or ""
            if fid and split:
                out[fid] = split
    return out


def gallery_reserved_paths() -> list[Path]:
    paths: list[Path] = []
    if not GALLERY_MANIFEST.is_file():
        return paths
    data = json.loads(GALLERY_MANIFEST.read_text(encoding="utf-8"))
    root = GALLERY_MANIFEST.parent
    for img in data.get("images") or []:
        rel = img.get("src") or img.get("path") or img.get("file")
        if not rel:
            continue
        # Prefer reserved sets
        aset = img.get("set") or ""
        overlap = img.get("overlapStatus") or ""
        if aset in {"external_pilot", "held_out", "challenge"} or overlap in {
            "verified_held_out",
            "training_seen",
        }:
            p = root / rel if not str(rel).startswith("/") else Path(rel)
            # Also try relative to public/
            if not p.is_file():
                p = REPO_DIR / "public" / "scan-gallery" / rel
            if not p.is_file() and isinstance(rel, str):
                p = root / Path(rel).name
            if p.is_file():
                paths.append(p)
    # Always include external_pilot / challenge / personal trees if present
    for sub in ("external_pilot", "challenge", "personal", "mine", "partner"):
        d = root / sub
        if d.is_dir():
            for p in d.rglob("*"):
                if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
                    paths.append(p)
    # Dedupe
    seen = set()
    uniq = []
    for p in paths:
        rp = p.resolve()
        if rp not in seen:
            seen.add(rp)
            uniq.append(p)
    return uniq


def main() -> None:
    if not ANN.is_file():
        raise SystemExit(f"Missing {ANN} — run ingest_aquariumai.py first")
    aqua = json.loads(ANN.read_text(encoding="utf-8"))
    ingest = json.loads(INGEST_SUMMARY.read_text(encoding="utf-8")) if INGEST_SUMMARY.is_file() else {}
    prior_splits = load_split_by_frame()

    # Index existing inventory hashes (exclude aquariumai crops)
    inventory: list[tuple[str, np.ndarray, str | None]] = []
    for path in sorted(IMAGES_DIR.iterdir()):
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        if path.name.startswith("rf_aquariumai_"):
            continue
        h = hash_path(path)
        if h is None:
            continue
        # Infer prior split if this inventory crop appears in detect manifest crop stems
        inventory.append((path.name, h, None))

    # Hash detect-manifest frame associations via inventory names when possible
    name_to_split: dict[str, set[str]] = defaultdict(set)
    if DETECT_MANIFEST.is_file():
        with DETECT_MANIFEST.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                src = row.get("source") or ""
                if src == "roboflow_aquariumai":
                    continue
                split = row.get("split") or ""
                # Match inventory filenames loosely via taxonomy crops already in images/
                # Owner/partner inventory often share stems with frame_id
                fid = row.get("frame_id") or ""
                if fid.startswith("images/"):
                    name_to_split[Path(fid).name].add(split)

    reserved = gallery_reserved_paths()
    reserved_hashes: list[tuple[str, np.ndarray]] = []
    for p in reserved:
        h = hash_path(p)
        if h is not None:
            reserved_hashes.append((str(p.relative_to(REPO_DIR)) if p.is_relative_to(REPO_DIR) else str(p), h))

    hits: list[dict] = []
    exclude_frames: set[str] = set()
    exclude_groups: set[str] = set()
    reasons: dict[str, str] = {}

    for frame_id, ann in aqua.items():
        group = (ann or {}).get("original_group_id") or ""
        crops = (ann or {}).get("crops") or []
        for crop_rel in crops:
            path = REPO_DIR / "data" / crop_rel if not Path(crop_rel).is_absolute() else Path(crop_rel)
            if not path.is_file():
                path = IMAGES_DIR / Path(crop_rel).name
            h = hash_path(path)
            if h is None:
                continue
            # vs inventory
            for other_name, oh, _ in inventory:
                dist = int(np.count_nonzero(h != oh))
                if dist > NEAR_DUP_HAMMING:
                    continue
                matched_splits = sorted(name_to_split.get(other_name, set()) | (
                    {prior_splits[f"images/{other_name}"]} if f"images/{other_name}" in prior_splits else set()
                ))
                hit = {
                    "frame_id": frame_id,
                    "original_group_id": group,
                    "crop": path.name,
                    "matched": other_name,
                    "hamming": dist,
                    "matched_splits": matched_splits,
                    "kind": "inventory",
                }
                hits.append(hit)
                # Cross-split risk: matched inventory tied to multiple prior splits or any prior split
                # Conservative: if matched to any prior-split image family spanning >1 split, exclude group
                if len(matched_splits) > 1:
                    exclude_frames.add(frame_id)
                    exclude_groups.add(group)
                    reasons[frame_id] = f"near-dup vs {other_name} spans splits {matched_splits}"
                break
            # vs reserved gallery
            for rname, rh in reserved_hashes:
                dist = int(np.count_nonzero(h != rh))
                if dist <= NEAR_DUP_HAMMING:
                    hits.append(
                        {
                            "frame_id": frame_id,
                            "original_group_id": group,
                            "crop": path.name,
                            "matched": rname,
                            "hamming": dist,
                            "matched_splits": [],
                            "kind": "reserved_eval",
                        }
                    )
                    exclude_frames.add(frame_id)
                    exclude_groups.add(group)
                    reasons[frame_id] = f"near-dup vs reserved eval {rname}"
                    break

    # Exclude ALL frames in a flagged original_group
    if exclude_groups:
        for frame_id, ann in aqua.items():
            group = (ann or {}).get("original_group_id") or ""
            if group in exclude_groups:
                exclude_frames.add(frame_id)
                reasons.setdefault(frame_id, f"same original_group_id as excluded family ({group})")

    exclude_list = sorted(exclude_frames)
    EXCLUDE_OUT.write_text(
        json.dumps(
            {
                "frames": exclude_list,
                "original_groups": sorted(exclude_groups),
                "reasons": reasons,
                "policy": (
                    "Exclude AquariumAI frames/groups that near-dup reserved Scan eval "
                    "or conflict across prior detect splits. Prior splits untouched."
                ),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_OUT.write_text(
        json.dumps(
            {
                "ingest_near_dup_reported": ingest.get("near_duplicate_hits_vs_existing_images"),
                "audit_hits": hits,
                "excluded_frames": exclude_list,
                "excluded_groups": sorted(exclude_groups),
                "reserved_gallery_files_hashed": len(reserved_hashes),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Hits: {len(hits)}; exclude frames: {len(exclude_list)}; groups: {len(exclude_groups)}")
    print(f"Wrote {EXCLUDE_OUT}")
    print(f"Wrote {AUDIT_OUT}")


if __name__ == "__main__":
    main()
