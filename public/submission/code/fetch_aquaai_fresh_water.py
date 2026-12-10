"""Download Roboflow Universe AquaAI Fresh Water COCO into data/external/aquaai-fresh-water/.

Requires ROBOFLOW_API_KEY for the automated path, or pass --zip to a manual
Universe download (Dataset version → COCO JSON).

Prefer **v1** (2025-09-15): stretch 640×640, **no augmentations**, 77,296 images.
v2 is the same image count with a marine-invertebrate label note — still full-size.

This collection is huge. Prefer selective extract after download:
  only keep frames that contain taxonomy-mapped classes (see ingest CLASS_MAP).
Never commit the raw ZIP/extract (gitignored under data/external/**).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import zipfile
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from common import REPO_DIR

WORKSPACE = "aqua-phjzv"
PROJECT = "aquaai_fresh_water-sapes"
FORMAT = "coco"
UNIVERSE_URL = f"https://universe.roboflow.com/{WORKSPACE}/{PROJECT}"

OUT_ROOT = REPO_DIR / "data" / "external" / "aquaai-fresh-water"
SOURCE_TXT = OUT_ROOT / "SOURCE.txt"

def selective_class_keys() -> set[str]:
    """Reuse ingest CLASS_MAP keys so selective extract stays in sync."""
    try:
        from ingest_aquaai_fresh_water import CLASS_MAP

        return set(CLASS_MAP.keys())
    except Exception:
        # Fallback if ingest import fails during partial checkout.
        return {
            "african dwarf frog hymenochirus spp",
            "siamese fighting fish betta-betta splendens",
            "siamese fighting fish_betta - betta splendens",
            "poecilia reticulata",
            "endlers guppy poecilia wingei",
            "neon tetra_ paracheirodon innesi",
            "platy - xiphophorus maculatus",
            "danio rerio",
            "zebra danio-danio rerio",
            "pangio kuhlii",
            "danio margaritatus",
            "neocaridina davidi",
            "rili shrimp - neocaridina davidi var rili",
            "yellow fire shrimp neocaridina davidi",
        }


def is_selective_class(name: str) -> bool:
    key = norm_class(name)
    if key in selective_class_keys():
        return True
    # Light aliases for COCO spelling drift (still never maps Xenopus → ADF).
    if "xenopus" in key or "clawed frog" in key:
        return False
    needles = (
        "hymenochirus",
        "betta splendens",
        "poecilia reticulata",
        "poecilia wingei",
        "paracheirodon innesi",
        "xiphophorus maculatus",
        "danio rerio",
        "pangio kuhlii",
        "danio margaritatus",
        "neocaridina davidi",
    )
    return any(n in key for n in needles)


def dataset_url(version: int) -> str:
    return f"{UNIVERSE_URL}/dataset/{version}"


def out_dir(version: int) -> Path:
    return OUT_ROOT / f"v{version}"


def norm_class(name: str) -> str:
    return " ".join((name or "").strip().lower().split())


def write_provenance(version: int, extra: str = "") -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    dest = out_dir(version)
    text = f"""AquaAI Fresh Water (Roboflow Universe)
URL: {UNIVERSE_URL}
Dataset version: {version} ({dataset_url(version)})
Export format: {FORMAT}
Visited / fetched for Tannins training-data import.
License: CC BY 4.0 (shown on the Universe project page as of 2026-12-07).
  Attribute: Aqua / Roboflow Universe. Verify before redistributing.
Citation:
  @misc{{ aquaai_fresh_water-sapes_dataset,
    title = {{ AquaAI_fresh_water Dataset }},
    type = {{ Open Source Dataset }},
    author = {{ Aqua }},
    howpublished = {{ \\url{{ {UNIVERSE_URL} }} }},
    url = {{ {UNIVERSE_URL} }},
    journal = {{ Roboflow Universe }},
    publisher = {{ Roboflow }},
    year = {{ 2025 }},
    month = {{ sep }}
  }}
{extra}
"""
    SOURCE_TXT.write_text(text, encoding="utf-8")
    version_txt = dest / "VERSION"
    version_txt.parent.mkdir(parents=True, exist_ok=True)
    version_txt.write_text(
        json.dumps(
            {
                "workspace": WORKSPACE,
                "project": PROJECT,
                "version": version,
                "format": FORMAT,
                "universe_url": UNIVERSE_URL,
                "dataset_url": dataset_url(version),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def find_coco_json(root: Path) -> Path | None:
    candidates = sorted(root.rglob("_annotations.coco.json"))
    if candidates:
        return candidates[0]
    candidates = sorted(
        p for p in root.rglob("*.json") if "coco" in p.name.lower() or p.name == "annotations.json"
    )
    return candidates[0] if candidates else None


def download_via_api(api_key: str, version: int, dest_zip: Path) -> None:
    url = f"https://api.roboflow.com/{WORKSPACE}/{PROJECT}/{version}/{FORMAT}?api_key={api_key}"
    req = Request(url, headers={"User-Agent": "Tannins-aquaai-fresh-water-fetch/1.0"})
    try:
        with urlopen(req, timeout=120) as resp:
            ctype = (resp.headers.get("Content-Type") or "").lower()
            data = resp.read()
    except HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:500]
        raise SystemExit(f"Roboflow API HTTP {e.code}: {body}") from e
    except URLError as e:
        raise SystemExit(f"Roboflow API network error: {e}") from e

    if "json" in ctype or data[:1] == b"{":
        try:
            payload = json.loads(data.decode("utf-8"))
        except json.JSONDecodeError as e:
            raise SystemExit(f"Unexpected Roboflow response (not JSON/zip): {e}") from e
        link = payload.get("export") or payload.get("link") or payload.get("url")
        if not link:
            raise SystemExit(f"Roboflow API JSON had no download link: {payload!r}")
        req2 = Request(link, headers={"User-Agent": "Tannins-aquaai-fresh-water-fetch/1.0"})
        with urlopen(req2, timeout=600) as resp2:
            data = resp2.read()

    dest_zip.parent.mkdir(parents=True, exist_ok=True)
    dest_zip.write_bytes(data)
    if not zipfile.is_zipfile(dest_zip):
        preview = data[:200]
        dest_zip.unlink(missing_ok=True)
        raise SystemExit(f"Download did not produce a ZIP (preview={preview!r})")


def list_coco_categories(root: Path) -> list[str]:
    names: set[str] = set()
    for path in sorted(root.rglob("_annotations.coco.json")):
        blob = json.loads(path.read_text(encoding="utf-8"))
        for cat in blob.get("categories") or []:
            name = (cat.get("name") or "").strip()
            if name:
                names.add(name)
    return sorted(names, key=str.lower)


def count_images(root: Path) -> dict:
    exts = {".jpg", ".jpeg", ".png"}
    files = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts]
    groups: set[str] = set()
    for p in files:
        stem = p.name
        if ".rf." in stem:
            groups.add(stem.split(".rf.")[0])
        else:
            groups.add(Path(stem).stem)
    return {
        "image_files": len(files),
        "distinct_original_stems": len(groups),
        "categories": list_coco_categories(root),
    }


def _wanted_names_from_coco(blob: dict) -> tuple[set[int], set[int], list[str]]:
    """Return (wanted_cat_ids, wanted_image_ids, matched_original_names)."""
    cat_by_id = {int(c["id"]): c for c in blob.get("categories") or []}
    wanted_cats: set[int] = set()
    matched_names: list[str] = []
    for cid, cat in cat_by_id.items():
        name = cat.get("name") or ""
        if is_selective_class(name):
            wanted_cats.add(cid)
            matched_names.append(name)
    wanted_images: set[int] = set()
    for ann in blob.get("annotations") or []:
        if int(ann.get("category_id", -1)) in wanted_cats:
            wanted_images.add(int(ann["image_id"]))
    return wanted_cats, wanted_images, sorted(set(matched_names))


def selective_extract_zip(zip_path: Path, dest: Path) -> dict:
    """Extract only COCO JSONs + images that carry a mapped-class annotation."""
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        ann_members = [n for n in names if n.endswith("_annotations.coco.json") or n.endswith("annotations.json")]
        if not ann_members:
            # Fallback: any *coco*.json
            ann_members = [n for n in names if "coco" in Path(n).name.lower() and n.endswith(".json")]
        if not ann_members:
            raise SystemExit(f"No COCO JSON inside {zip_path}")

        keep_files: set[str] = set(ann_members)
        matched_class_names: set[str] = set()
        total_wanted_images = 0
        file_name_to_members: dict[str, list[str]] = {}
        for member in names:
            base = Path(member).name
            file_name_to_members.setdefault(base, []).append(member)

        for ann_member in ann_members:
            with zf.open(ann_member) as fh:
                blob = json.loads(fh.read().decode("utf-8"))
            _cats, wanted_images, matched = _wanted_names_from_coco(blob)
            matched_class_names.update(matched)
            total_wanted_images += len(wanted_images)
            id_to_file = {int(im["id"]): im.get("file_name") for im in blob.get("images") or []}
            for iid in wanted_images:
                fname = id_to_file.get(iid)
                if not fname:
                    continue
                base = Path(fname).name
                # Prefer members under the same split folder as the annotation JSON.
                ann_dir = str(Path(ann_member).parent).replace("\\", "/")
                candidates = file_name_to_members.get(base) or file_name_to_members.get(fname) or []
                chosen = None
                for c in candidates:
                    if str(Path(c).parent).replace("\\", "/") == ann_dir or c.endswith("/" + base) or c == base:
                        chosen = c
                        break
                if chosen is None and candidates:
                    chosen = candidates[0]
                if chosen:
                    keep_files.add(chosen)

        for member in sorted(keep_files):
            target = dest / member
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(member) as src, target.open("wb") as out:
                shutil.copyfileobj(src, out)

    stats = count_images(dest)
    stats["selective"] = True
    stats["matched_class_names"] = sorted(matched_class_names)
    stats["annotation_jsons"] = len(ann_members)
    stats["wanted_image_refs_sum_over_splits"] = total_wanted_images
    return stats


def full_extract_zip(zip_path: Path, dest: Path) -> dict:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest)
    stats = count_images(dest)
    stats["selective"] = False
    return stats


def manual_instructions(version: int) -> str:
    return f"""
Manual download (login required; no ROBOFLOW_API_KEY):
  1. Open {dataset_url(version)}
  2. Click Download Dataset → format **COCO** (not the inference API)
  3. Prefer **v1** (no augmentations; 77,296 images; stretch 640×640)
  4. Save the ZIP (likely multi-GB). Do NOT commit it.
  5. Then:
       python ml/fetch_aquaai_fresh_water.py --version {version} --zip /path/to/coco.zip
     (default: selective extract of taxonomy-mapped classes only)

Optional smaller export (recommended if Universe UI allows):
  Fork the project → create a new version including ONLY mapped classes
  (ADF Hymenochirus, Betta splendens, Poecilia reticulata, Endler, Neon tetra,
   Platy maculatus, Danio rerio, Pangio kuhlii, Danio margaritatus, Neocaridina davidi*)
  EXCLUDE African Clawed Frog / Xenopus. Download that version as COCO instead.

API path:
  export ROBOFLOW_API_KEY=...   # never commit
  python ml/fetch_aquaai_fresh_water.py --version {version}
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--version",
        type=int,
        default=1,
        help="Universe dataset version (default 1 = unaugmented 77296)",
    )
    parser.add_argument("--zip", type=Path, help="Path to a manually downloaded COCO ZIP")
    parser.add_argument("--force", action="store_true", help="Re-download / re-extract even if present")
    parser.add_argument(
        "--full-extract",
        action="store_true",
        help="Extract entire ZIP (discouraged; ~77k images). Default is selective.",
    )
    parser.add_argument(
        "--inspect-only",
        action="store_true",
        help="Only print image/category stats for an existing extract",
    )
    args = parser.parse_args()
    version = int(args.version)
    dest = out_dir(version)

    if args.inspect_only:
        if not dest.exists():
            raise SystemExit(f"No extract at {dest}")
        stats = count_images(dest)
        print(json.dumps({"version": version, **stats}, indent=2))
        return

    existing = find_coco_json(dest) if dest.exists() else None
    if existing and not args.force and not args.zip:
        write_provenance(version, extra=f"Existing extract reused: {existing.relative_to(REPO_DIR)}")
        stats = count_images(dest)
        print(f"Already present: {existing}")
        print(json.dumps(stats, indent=2))
        print(f"Provenance: {SOURCE_TXT}")
        return

    zip_path = args.zip
    if zip_path is None:
        api_key = os.environ.get("ROBOFLOW_API_KEY", "").strip()
        if not api_key:
            write_provenance(version, extra="Automated fetch not run — API key missing.")
            print(manual_instructions(version), file=sys.stderr)
            raise SystemExit(
                "Set ROBOFLOW_API_KEY or pass --zip /path/to/coco.zip\n"
                f"Target directory: {dest}"
            )
        zip_path = OUT_ROOT / f"aquaai_fresh_water-v{version}-{FORMAT}.zip"
        print(f"Downloading {WORKSPACE}/{PROJECT}/{version} ({FORMAT}) …")
        print("NOTE: full export is ~77k images; this may take a long time / many GB.")
        download_via_api(api_key, version, zip_path)
        print(f"Wrote {zip_path} ({zip_path.stat().st_size / 1e6:.1f} MB)")

    if not zip_path.is_file():
        raise SystemExit(f"ZIP not found: {zip_path}")

    if args.full_extract:
        print(f"FULL extract {zip_path} → {dest}")
        stats = full_extract_zip(zip_path, dest)
    else:
        print(f"SELECTIVE extract {zip_path} → {dest}")
        stats = selective_extract_zip(zip_path, dest)

    coco = find_coco_json(dest)
    if not coco:
        raise SystemExit(f"No COCO annotations JSON found under {dest}")
    write_provenance(
        version,
        extra=(
            f"Extracted annotations: {coco.relative_to(REPO_DIR)}; "
            f"selective={stats.get('selective')}; "
            f"matched_classes={stats.get('matched_class_names')}"
        ),
    )
    print(f"COCO annotations: {coco}")
    print(json.dumps(stats, indent=2))
    print(f"Provenance: {SOURCE_TXT}")


if __name__ == "__main__":
    main()
