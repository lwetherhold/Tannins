"""Ingest AquaAI Fresh Water COCO into Tannins annotations + resized inventory crops.

Maps (existing taxonomy only — no new classifier categories):

  African Dwarf Frog Hymenochirus spp          → african_dwarf_frog
  Siamese Fighting Fish Betta-Betta splendens  → betta
  Siamese Fighting Fish_Betta - Betta splendens → betta
  poecilia reticulata                          → guppy  (unsexed; shared classifierId)
  Endlers Guppy Poecilia wingei                → endler_guppy  (separate)
  Neon Tetra_ Paracheirodon innesi             → neon_tetra
  Platy - Xiphophorus maculatus                → platy
  Danio rerio / Zebra Danio-Danio rerio        → zebra_danio
  pangio kuhlii                                → kuhli_loach
  Danio margaritatus                           → celestial_pearl_danio
  Neocaridina davidi (+ Rili / yellow fire)    → neocaridina

Explicitly EXCLUDES:
  African Clawed Frog - Xenopus laevis  (never → ADF)
  White-seam Betta (B. albimarginata), Variatus Platy, Picta Swamp Guppy,
  other Betta/Pangio/Caridina/Paracheirodon species, and anything unmapped.

Writes:
  ml/labels/aquaai_fresh_water_annotations.json
  data/images/rf_aquaai_<taxonomyId>_<stem>_boxN.jpg  (max side 384)

Does not overwrite Ikan (`rf_ikan_*`) or AquariumAI (`rf_aquariumai_*`) imports.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

from common import IMAGE_EXTS, IMAGES_DIR, REPO_DIR, load_image
from fetch_aquaai_fresh_water import (
    OUT_ROOT,
    SOURCE_TXT,
    UNIVERSE_URL,
    count_images,
    find_coco_json,
    norm_class,
    out_dir,
    write_provenance,
)

MAX_SIDE = 384
JPEG_QUALITY = 90
NEAR_DUP_HAMMING = 5
CROP_PREFIX = "rf_aquaai_"

ANN_DST = REPO_DIR / "ml" / "labels" / "aquaai_fresh_water_annotations.json"
INGEST_SUMMARY = REPO_DIR / "ml" / "labels" / "aquaai_fresh_water_ingest_summary.json"
SOURCE_MD = REPO_DIR / "ml" / "labels" / "aquaai_fresh_water_SOURCE.md"
AMBIGUOUS_REPORT = REPO_DIR / "ml" / "labels" / "aquaai_fresh_water_ambiguous.json"

# Keys must be norm_class()-normalized.
CLASS_MAP = {
    "african dwarf frog hymenochirus spp": "african_dwarf_frog",
    "siamese fighting fish betta-betta splendens": "betta",
    "siamese fighting fish_betta - betta splendens": "betta",
    "poecilia reticulata": "guppy",
    "endlers guppy poecilia wingei": "endler_guppy",
    "neon tetra_ paracheirodon innesi": "neon_tetra",
    "platy - xiphophorus maculatus": "platy",
    "danio rerio": "zebra_danio",
    "zebra danio-danio rerio": "zebra_danio",
    "pangio kuhlii": "kuhli_loach",
    "danio margaritatus": "celestial_pearl_danio",
    "neocaridina davidi": "neocaridina",
    "rili shrimp - neocaridina davidi var rili": "neocaridina",
    "yellow fire shrimp neocaridina davidi": "neocaridina",
}

# Related labels seen on Universe — do NOT map; report as ambiguous/excluded.
AMBIGUOUS_OR_EXCLUDED = {
    "african clawed frog - xenopus laevis": {
        "reason": "Different species (Xenopus). Explicitly excluded from african_dwarf_frog.",
        "action": "exclude",
    },
    "white-seam betta-betta albimarginata": {
        "reason": "Betta albimarginata ≠ Betta splendens; not mapped to betta.",
        "action": "ambiguous",
    },
    "variatus platy-xiphophorus variatus": {
        "reason": "Xiphophorus variatus ≠ X. maculatus; not mapped to platy.",
        "action": "ambiguous",
    },
    "picta swamp guppy_micropoecilia picta": {
        "reason": "Micropoecilia picta ≠ Poecilia reticulata / Endler; not mapped.",
        "action": "ambiguous",
    },
    "pangio oblonga": {
        "reason": "Different Pangio species; not mapped to kuhli_loach.",
        "action": "ambiguous",
    },
    "paracheirodon axelrodi": {
        "reason": "Cardinal tetra ≠ Neon (P. innesi); not mapped to neon_tetra.",
        "action": "ambiguous",
    },
    "paracheirodon simulans": {
        "reason": "Green neon ≠ Neon (P. innesi); not mapped to neon_tetra.",
        "action": "ambiguous",
    },
    "amano shrimp - caridina multidentata - 2025-07-31t221948": {
        "reason": "Caridina (Amano) ≠ Neocaridina; not mapped.",
        "action": "exclude",
    },
    "amano shrimp - caridina multidentata - 2025-07-31t221948-362-jpg": {
        "reason": "Caridina (Amano) ≠ Neocaridina; not mapped.",
        "action": "exclude",
    },
}


def safe_stem(name: str) -> str:
    stem = Path(name).stem
    stem = re.sub(r"\s+", "_", stem)
    return re.sub(r"[^A-Za-z0-9._-]+", "_", stem)


def original_group_id(file_name: str) -> str:
    name = Path(file_name).name
    if ".rf." in name:
        return name.split(".rf.")[0]
    stem = Path(name).stem
    stem = re.sub(r"_(aug|flip|bright|blur|noise)\d*$", "", stem, flags=re.I)
    return stem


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
        if path.name.startswith(CROP_PREFIX):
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
    matches = list(coco_root.rglob(Path(file_name).name))
    return matches[0] if matches else None


def coco_box_to_norm(bbox: list[float], width: int, height: int) -> dict | None:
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


def detect_version(root: Path) -> int:
    for path in sorted(OUT_ROOT.glob("v*")):
        if path.is_dir() and find_coco_json(path):
            ver_file = path / "VERSION"
            if ver_file.is_file():
                try:
                    return int(json.loads(ver_file.read_text(encoding="utf-8")).get("version"))
                except (json.JSONDecodeError, TypeError, ValueError):
                    pass
            m = re.match(r"v(\d+)$", path.name)
            if m:
                return int(m.group(1))
    raise SystemExit(
        f"AquaAI Fresh Water COCO not found under {OUT_ROOT}.\n"
        "Run: python ml/fetch_aquaai_fresh_water.py --version 1   # or --zip /path/to/coco.zip"
    )


def main() -> None:
    version = detect_version(OUT_ROOT)
    dest = out_dir(version)
    coco_path = find_coco_json(dest)
    if not coco_path:
        raise SystemExit(f"No COCO JSON under {dest}")
    coco_root = coco_path.parent
    download_stats = count_images(dest)

    ann_files = sorted(dest.rglob("_annotations.coco.json"))
    if not ann_files:
        ann_files = [coco_path]

    if len(ann_files) > 1:
        images: dict[int, dict] = {}
        categories: dict[int, dict] = {}
        annotations: list[dict] = []
        # Avoid id collisions across split JSONs by namespacing image ids.
        next_id = 1
        id_remap: dict[tuple[str, int], int] = {}
        for path in ann_files:
            blob = json.loads(path.read_text(encoding="utf-8"))
            split_name = path.parent.name
            for cat in blob.get("categories") or []:
                categories[int(cat["id"])] = cat
            for im in blob.get("images") or []:
                old_id = int(im["id"])
                new_id = next_id
                next_id += 1
                id_remap[(str(path), old_id)] = new_id
                im = dict(im)
                im["id"] = new_id
                im["_split"] = split_name
                im["_ann_dir"] = str(path.parent)
                images[new_id] = im
            for ann in blob.get("annotations") or []:
                ann = dict(ann)
                key = (str(path), int(ann["image_id"]))
                if key in id_remap:
                    ann["image_id"] = id_remap[key]
                    annotations.append(ann)
        data = {
            "images": list(images.values()),
            "categories": list(categories.values()),
            "annotations": annotations,
        }
        resolve_root_by_id = {int(im["id"]): Path(im["_ann_dir"]) for im in images.values()}
    else:
        data = json.loads(coco_path.read_text(encoding="utf-8"))
        resolve_root_by_id = {int(im["id"]): coco_root for im in data.get("images") or []}

    cat_by_id = {int(c["id"]): c for c in data.get("categories") or []}
    category_names = sorted({(c.get("name") or "").strip() for c in cat_by_id.values() if c.get("name")})
    anns_by_image: dict[int, list[dict]] = defaultdict(list)
    for ann in data.get("annotations") or []:
        anns_by_image[int(ann["image_id"])].append(ann)

    # Report which Universe classes we saw vs map / ambiguous.
    seen_keys = {norm_class(n) for n in category_names}
    mapped_present = sorted(k for k in CLASS_MAP if k in seen_keys)
    ambiguous_hits = []
    for key, meta in AMBIGUOUS_OR_EXCLUDED.items():
        # fuzzy: allow substring match on seen names
        hits = [n for n in category_names if norm_class(n) == key or key in norm_class(n)]
        if hits or key in seen_keys:
            ambiguous_hits.append({"key": key, "seen_as": hits or [key], **meta})
    unresolved_golden = {
        "taxonomy_id": "golden_tetra",
        "reason": (
            "No clear AquaAI Fresh Water class for golden tetra "
            "(Hemigrammus pulcher / similar). Lemon/other tetras left unmapped."
        ),
        "action": "unresolved",
    }

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    for old in IMAGES_DIR.glob(f"{CROP_PREFIX}*"):
        old.unlink()

    existing_hashes = load_existing_hashes()

    out_ann: dict[str, dict] = {}
    images_kept: set[str] = set()
    images_with_excluded_only: set[str] = set()
    crop_counts: Counter[str] = Counter()
    image_counts: Counter[str] = Counter()
    group_counts: Counter[str] = Counter()
    groups_kept: set[str] = set()
    excluded_box_counts: Counter[str] = Counter()
    skipped_boxes = 0
    missing_images = 0
    near_dup_hits: list[dict] = []
    groups_with_taxonomy: dict[str, set[str]] = defaultdict(set)
    xenopus_boxes_excluded = 0

    for im in data.get("images") or []:
        image_id = int(im["id"])
        file_name = im["file_name"]
        width = int(im.get("width") or 0)
        height = int(im.get("height") or 0)
        split_hint = im.get("_split")
        root = resolve_root_by_id.get(image_id, coco_root)
        src = resolve_image_path(root, file_name, split_hint)
        if not src:
            src = resolve_image_path(dest, file_name, split_hint)
        if not src:
            # Frame may exist in COCO but was not selectively extracted — skip quietly.
            if anns_by_image.get(image_id):
                # Only count missing if it had a mapped box
                has_mapped = False
                for ann in anns_by_image[image_id]:
                    cat = cat_by_id.get(int(ann["category_id"]), {})
                    if norm_class(cat.get("name") or "") in CLASS_MAP:
                        has_mapped = True
                        break
                if has_mapped:
                    missing_images += 1
            continue

        try:
            img = load_image(src)
        except OSError:
            missing_images += 1
            continue
        if not width or not height:
            width, height = img.size

        group_id = original_group_id(file_name)
        rel_frame = f"external/aquaai-fresh-water/v{version}/{src.relative_to(dest).as_posix()}"

        boxes_out: list[dict] = []
        crop_paths: list[str] = []
        tax_on_frame: set[str] = set()

        for i, ann in enumerate(anns_by_image.get(image_id, []), start=1):
            cat = cat_by_id.get(int(ann["category_id"]), {})
            original = (cat.get("name") or "").strip()
            key = norm_class(original)
            if key not in CLASS_MAP:
                if "xenopus" in key or "clawed frog" in key:
                    xenopus_boxes_excluded += 1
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
            out_name = f"{CROP_PREFIX}{tid}_{safe_stem(file_name)}_box{i}.jpg"
            out_path = IMAGES_DIR / out_name
            crop.save(out_path, "JPEG", quality=JPEG_QUALITY)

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
                            "original_group_id": group_id,
                            "frame_id": rel_frame,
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
                images_with_excluded_only.add(rel_frame)
            continue

        for tid in tax_on_frame:
            image_counts[tid] += 1
            groups_with_taxonomy[tid].add(group_id)
        images_kept.add(rel_frame)
        groups_kept.add(group_id)
        out_ann[rel_frame] = {
            "status": "imported",
            "source_dataset": "aquaai_fresh_water",
            "version": version,
            "coco_image_id": image_id,
            "file_name": file_name,
            "original_group_id": group_id,
            "width": width,
            "height": height,
            "boxes": boxes_out,
            "crops": crop_paths,
        }

    for tid, groups in groups_with_taxonomy.items():
        group_counts[tid] = len(groups)

    ANN_DST.parent.mkdir(parents=True, exist_ok=True)
    ANN_DST.write_text(json.dumps(out_ann, indent=2), encoding="utf-8")
    write_provenance(version, extra=f"Ingest wrote {ANN_DST.relative_to(REPO_DIR)} ({len(out_ann)} frames).")

    ambiguous_doc = {
        "mapped_keys_present_in_coco": mapped_present,
        "class_map": CLASS_MAP,
        "ambiguous_or_excluded_known": ambiguous_hits,
        "unresolved": [unresolved_golden],
        "note": (
            "Do not invent male/female/dumbo guppy labels. Endlers stay separate. "
            "Xenopus never maps to ADF."
        ),
    }
    AMBIGUOUS_REPORT.write_text(json.dumps(ambiguous_doc, indent=2) + "\n", encoding="utf-8")

    summary = {
        "dataset": "aquaai_fresh_water",
        "version": version,
        "universe_url": UNIVERSE_URL,
        "coco_annotations": str(coco_path.relative_to(REPO_DIR)),
        "download_image_files": download_stats["image_files"],
        "download_distinct_original_stems": download_stats["distinct_original_stems"],
        "coco_categories_count": len(category_names),
        "mapped_keys_present": mapped_present,
        "frames_with_usable_boxes": len(out_ann),
        "original_groups_with_usable_boxes": len(groups_kept),
        "frames_excluded_only": len(images_with_excluded_only),
        "missing_or_unreadable_images": missing_images,
        "skipped_boxes": skipped_boxes,
        "xenopus_clawed_frog_boxes_excluded": xenopus_boxes_excluded,
        "original_images_per_taxonomy": dict(sorted(image_counts.items())),
        "original_groups_per_taxonomy": dict(sorted(group_counts.items())),
        "usable_crops_per_taxonomy": dict(sorted(crop_counts.items())),
        "excluded_boxes_by_original_class": dict(sorted(excluded_box_counts.items())),
        "near_duplicate_hits_vs_existing_images": len(near_dup_hits),
        "near_duplicate_examples": near_dup_hits[:40],
        "class_map": CLASS_MAP,
        "note": (
            "Selective taxonomy map only. Xenopus excluded from ADF. "
            "guppy unsexed; Endlers separate. No new taxonomy categories."
        ),
    }
    INGEST_SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    source_md = f"""# AquaAI Fresh Water dataset provenance

- **Project:** [AquaAI_fresh_water]({UNIVERSE_URL})
- **Version used:** **{version}** (prefer v1 — no augmentations)
- **Export format:** COCO JSON
- **Download / selective extract files:** {download_stats["image_files"]} image files; **{download_stats["distinct_original_stems"]}** distinct original stems
- **License:** CC BY 4.0 (verify before redistributing; see `data/external/aquaai-fresh-water/SOURCE.txt`)
- **Citation:** Roboflow Universe BibTeX (`aquaai_fresh_water-sapes_dataset`)

## Class map (Tannins)

| Roboflow class | Taxonomy id | classifierId | Notes |
| --- | --- | --- | --- |
| African Dwarf Frog Hymenochirus spp | `african_dwarf_frog` | `african_dwarf_frog` | **Exclude** Xenopus / clawed frog |
| Siamese Fighting Fish … Betta splendens (×2 labels) | `betta` | `betta` | Not B. albimarginata |
| poecilia reticulata | `guppy` | `guppy` | Unsexed; Endlers separate |
| Endlers Guppy Poecilia wingei | `endler_guppy` | `endler_guppy` | Keep separate |
| Neon Tetra_ Paracheirodon innesi | `neon_tetra` | `neon_tetra` | Not cardinal/green neon |
| Platy - Xiphophorus maculatus | `platy` | `platy` | Not variatus |
| Danio rerio / Zebra Danio-Danio rerio | `zebra_danio` | `zebra_danio` | |
| pangio kuhlii | `kuhli_loach` | `kuhli_loach` | Not P. oblonga |
| Danio margaritatus | `celestial_pearl_danio` | `celestial_pearl_danio` | |
| Neocaridina davidi (+ Rili / yellow fire) | `neocaridina` | `neocaridina` | Not Caridina/Amano |
| African Clawed Frog - Xenopus laevis | — | — | **Excluded** |
| golden tetra | — | — | **Unresolved** — no clear class |

## Import results (v{version} COCO)

| Kept class | Export images (≥1 kept box) | Original groups | Usable crops |
| --- | ---: | ---: | ---: |
"""
    for tid in sorted(set(crop_counts) | set(image_counts)):
        source_md += (
            f"| {tid} | {image_counts.get(tid, 0)} | {group_counts.get(tid, 0)} | "
            f"{crop_counts.get(tid, 0)} |\n"
        )
    source_md += (
        f"| **Total** | **{len(out_ann)}** frames | **{len(groups_kept)}** groups | "
        f"**{sum(crop_counts.values())}** |\n\n"
        f"Xenopus/clawed boxes excluded: {xenopus_boxes_excluded}\n"
        f"Near-duplicate aHash hits vs existing `data/images/`: {len(near_dup_hits)}\n"
        f"Ambiguous report: `ml/labels/aquaai_fresh_water_ambiguous.json`\n\n"
        "## How teammates get the raw images\n\n"
        "Raw COCO frames are **gitignored** under `data/external/aquaai-fresh-water/`. "
        "Resized inventory crops `data/images/rf_aquaai_*` and box JSON "
        "`ml/labels/aquaai_fresh_water_annotations.json` are committed when size allows.\n\n"
        "```bash\n"
        "# Free Roboflow account → Universe → AquaAI_fresh_water → Dataset v1 → Download → COCO\n"
        "# Or set ROBOFLOW_API_KEY (never commit keys / signed URLs)\n"
        f"python ml/fetch_aquaai_fresh_water.py --version {version}\n"
        f"# or: python ml/fetch_aquaai_fresh_water.py --version {version} --zip /path/to/coco.zip\n\n"
        "python ml/ingest_aquaai_fresh_water.py\n"
        "python ml/audit_aquaai_fresh_water_near_dups.py\n"
        "python ml/prepare_detection_dataset.py\n"
        "```\n"
    )
    SOURCE_MD.write_text(source_md, encoding="utf-8")

    sources = REPO_DIR / "data" / "SOURCES.md"
    marker = "## AquaAI Fresh Water (Roboflow Universe)"
    note = (
        f"\n\n{marker}\n\n"
        f"- Dataset: [AquaAI_fresh_water]({UNIVERSE_URL}) **v{version}** (COCO; prefer unaugmented v1)\n"
        f"- Selective extract files: {download_stats['image_files']}; distinct originals: "
        f"{download_stats['distinct_original_stems']}\n"
        f"- Kept taxonomy map: ADF Hymenochirus, Betta splendens, guppy (reticulata), Endler, "
        f"neon tetra, platy (maculatus), zebra danio, kuhli, CPD, Neocaridina davidi*\n"
        f"- Excluded: Xenopus/clawed frog, unmapped/ambiguous relatives; golden tetra unresolved\n"
        f"- Raw: `data/external/aquaai-fresh-water/` (gitignored); "
        f"annotations: `ml/labels/aquaai_fresh_water_annotations.json`\n"
        f"- Inventory crops: `data/images/rf_aquaai_*`\n"
        f"- Frames with usable boxes: **{len(out_ann)}**; groups: **{len(groups_kept)}**; "
        f"crops: {dict(sorted(crop_counts.items()))}\n"
    )
    if sources.exists():
        cur = sources.read_text(encoding="utf-8")
        if marker not in cur:
            sources.write_text(cur + note, encoding="utf-8")
        else:
            # Replace existing section through EOF-ish: append-only if already present once
            pass

    print(f"Wrote {ANN_DST} ({len(out_ann)} frames, {len(groups_kept)} original groups)")
    print(f"Download: files={download_stats['image_files']} originals={download_stats['distinct_original_stems']}")
    print(f"Usable crops: {dict(sorted(crop_counts.items()))}  total={sum(crop_counts.values())}")
    print(f"Original images (per taxonomy): {dict(sorted(image_counts.items()))}")
    print(f"Original groups (per taxonomy): {dict(sorted(group_counts.items()))}")
    print(f"Xenopus boxes excluded: {xenopus_boxes_excluded}")
    print(f"Near-dup hits vs existing images/: {len(near_dup_hits)}")
    print(f"Mapped keys present: {mapped_present}")
    print(f"Summary: {INGEST_SUMMARY}")
    if SOURCE_TXT.exists():
        print(f"Provenance: {SOURCE_TXT}")


if __name__ == "__main__":
    main()
