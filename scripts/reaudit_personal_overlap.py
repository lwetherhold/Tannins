"""Re-check personal scan-gallery photos vs training inventory.

Marks training_seen only on:
  - filename/stem match to detect_manifest / boxes / data/images, or
  - strong perceptual match (aHash AND dHash hamming <= 2)

Weak aHash-only hits (old thr=5) are treated as non-matches.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

from PIL import Image, ImageOps

REPO = Path(__file__).resolve().parents[1]
GALLERY = REPO / "public" / "scan-gallery"
MANIFEST = GALLERY / "manifest.json"
OVERLAP_OUT = REPO / "ml" / "results" / "scan_gallery_overlap.json"
IMAGES = REPO / "data" / "images"
DETECT_MANIFEST = REPO / "ml" / "splits" / "detect_manifest.csv"
BOXES = REPO / "ml" / "labels" / "boxes.json"
STRONG = 2


def ahash(path: Path, size: int = 8) -> int | None:
    try:
        with Image.open(path) as im:
            img = ImageOps.exif_transpose(im).convert("L").resize((size, size), Image.Resampling.BILINEAR)
            pixels = list(img.getdata())
        avg = sum(pixels) / len(pixels)
        bits = 0
        for i, p in enumerate(pixels):
            if p >= avg:
                bits |= 1 << i
        return bits
    except Exception:
        return None


def dhash(path: Path, size: int = 8) -> int | None:
    try:
        with Image.open(path) as im:
            img = ImageOps.exif_transpose(im).convert("L").resize((size + 1, size), Image.Resampling.BILINEAR)
            pixels = list(img.getdata())
        bits = 0
        bit = 0
        for row in range(size):
            row_off = row * (size + 1)
            for col in range(size):
                left = pixels[row_off + col]
                right = pixels[row_off + col + 1]
                if left > right:
                    bits |= 1 << bit
                bit += 1
        return bits
    except Exception:
        return None


def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def load_train_stems() -> set[str]:
    stems: set[str] = set()
    if DETECT_MANIFEST.exists():
        with DETECT_MANIFEST.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                for key in ("frame_id", "crop_path", "source_path", "image"):
                    val = (row.get(key) or "").strip()
                    if val:
                        stems.add(Path(val).stem.lower())
                        stems.add(Path(val).name.lower())
    if BOXES.exists():
        data = json.loads(BOXES.read_text(encoding="utf-8"))
        keys = data.keys() if isinstance(data, dict) else []
        for k in keys:
            stems.add(Path(str(k)).stem.lower())
            stems.add(Path(str(k)).name.lower())
    if IMAGES.exists():
        for p in IMAGES.glob("*.jpg"):
            stems.add(p.stem.lower())
            stems.add(p.name.lower())
    return stems


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    images = manifest.get("images", [])
    personal = [i for i in images if i.get("group") == "personal"]
    print(f"Personal gallery photos: {len(personal)}")

    train_stems = load_train_stems()
    print(f"Training stem/name tokens: {len(train_stems)}")

    print("Hashing training images…")
    train_hashes: list[tuple[str, int, int]] = []
    train_files = sorted(IMAGES.glob("*.jpg")) if IMAGES.exists() else []
    for i, p in enumerate(train_files):
        ah = ahash(p)
        dh = dhash(p)
        if ah is not None and dh is not None:
            train_hashes.append((f"data/images/{p.name}", ah, dh))
        if (i + 1) % 400 == 0:
            print(f"  {i + 1}/{len(train_files)}")
    print(f"Train hash pairs: {len(train_hashes)}")

    strong_hits = []
    weak_only = []
    stem_hits = []
    changed = 0

    for entry in personal:
        path = GALLERY / entry["id"]
        stem = Path(entry["id"]).stem.lower()
        name = Path(entry["id"]).name.lower()
        stem_hit = stem in train_stems or name in train_stems

        best = None
        weak = None
        if path.exists():
            ah = ahash(path)
            dh = dhash(path)
            if ah is not None and dh is not None:
                for ref_path, rah, rdh in train_hashes:
                    da = hamming(ah, rah)
                    dd = hamming(dh, rdh)
                    if da <= STRONG and dd <= STRONG:
                        cand = (ref_path, da, dd)
                        if best is None or (da + dd) < (best[1] + best[2]):
                            best = cand
                    elif da <= 5:
                        cand = (ref_path, da, dd)
                        if weak is None or da < weak[1] or (da == weak[1] and dd < weak[2]):
                            weak = cand

        old = entry.get("overlapStatus")
        if stem_hit or best:
            entry["overlapStatus"] = "training_seen"
            if entry.get("subgroup") != "random":
                entry["set"] = "challenge"
            if best:
                entry["overlapMatch"] = {
                    "path": best[0],
                    "ahash_hamming": best[1],
                    "dhash_hamming": best[2],
                    "method": "strong_ahash_dhash",
                }
                strong_hits.append((entry["id"], best))
            else:
                entry["overlapMatch"] = {"method": "stem_or_filename", "stem": stem}
                stem_hits.append(entry["id"])
            entry["note"] = (
                "Matched training inventory by filename/stem or strong aHash+dHash "
                "(<=2). Not formal held-out."
            )
        else:
            entry["overlapStatus"] = "unknown"
            entry.pop("overlapMatch", None)
            if entry.get("subgroup") == "random":
                entry["set"] = "challenge"
                entry["note"] = "Exploratory challenge. Excluded from formal single-label metrics."
            else:
                entry["set"] = "held_out"
                entry["note"] = (
                    "Personal photo; no filename match and no strong perceptual match "
                    "to data/images. Overlap not proven either way until labeled."
                )
            if weak:
                entry["weakOverlapHint"] = {
                    "path": weak[0],
                    "ahash_hamming": weak[1],
                    "dhash_hamming": weak[2],
                    "note": "Weak aHash-only hint; ignored for training_seen.",
                }
                weak_only.append((entry["id"], weak))

        if entry.get("overlapStatus") != old:
            changed += 1

    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    overlap_report = {
        "generatedAt": "2026-12-08",
        "method": "stem/filename OR (aHash<=2 AND dHash<=2) vs data/images + detect_manifest/boxes stems",
        "strongThreshold": STRONG,
        "countsByOverlap": dict(Counter(i.get("overlapStatus") for i in images)),
        "personalCountsByOverlap": dict(Counter(i.get("overlapStatus") for i in personal)),
        "strongHits": [{"id": i, "match": m} for i, m in strong_hits],
        "stemHits": stem_hits,
        "weakHintsIgnored": [
            {"id": i, "match": {"path": m[0], "ahash": m[1], "dhash": m[2]}} for i, m in weak_only
        ],
        "changedEntries": changed,
        "trainingSeenIds": [i["id"] for i in images if i.get("overlapStatus") == "training_seen"],
        "notes": [
            "Previous thr=5 aHash-only matches to own_frog/own_shrimp were false positives.",
            "Personal photos without strong proof stay overlapStatus=unknown.",
        ],
    }
    OVERLAP_OUT.write_text(json.dumps(overlap_report, indent=2), encoding="utf-8")

    print("Strong hits", len(strong_hits), strong_hits)
    print("Stem hits", len(stem_hits), stem_hits)
    print("Weak hints ignored", len(weak_only))
    for i, w in weak_only[:12]:
        print(f"  weak {i} -> {w[0]} a={w[1]} d={w[2]}")
    print("Personal overlap", overlap_report["personalCountsByOverlap"])
    print("Changed", changed)
    print("Wrote", MANIFEST, "and", OVERLAP_OUT)


if __name__ == "__main__":
    main()
