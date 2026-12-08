"""Download Roboflow Universe AquariumAI COCO into data/external/aquariumai/.

Requires ROBOFLOW_API_KEY for the automated path, or pass --zip to a manual
Universe download (Dataset version → COCO JSON).

Does not call the hosted inference API — only the dataset export.

Version selection: prefer the earliest version whose COCO categories include
african dwarf frog + betta (and guppy when present). Published versions often
include Roboflow augmentations (v8 ≈ 756 = 3×252 sources); always report
distinct originals separately after extract.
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

WORKSPACE = "aquariumai"
PROJECT = "aquariumai"
FORMAT = "coco"
UNIVERSE_URL = f"https://universe.roboflow.com/{WORKSPACE}/{PROJECT}"

OUT_ROOT = REPO_DIR / "data" / "external" / "aquariumai"
SOURCE_TXT = OUT_ROOT / "SOURCE.txt"


def dataset_url(version: int) -> str:
    return f"{UNIVERSE_URL}/dataset/{version}"


def out_dir(version: int) -> Path:
    return OUT_ROOT / f"v{version}"


def write_provenance(version: int, extra: str = "") -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    dest = out_dir(version)
    text = f"""AquariumAI (Roboflow Universe)
URL: {UNIVERSE_URL}
Dataset version: {version} ({dataset_url(version)})
Export format: {FORMAT}
Visited / fetched for Tannins training-data import.
License: CC BY 4.0 (shown on the Universe project page as of 2026-12-07).
  Attribute: AquariumAI / Roboflow Universe. Verify before redistributing.
Citation:
  @misc{{ aquariumai_dataset,
    title = {{ AquariumAI Dataset }},
    type = {{ Open Source Dataset }},
    author = {{ AquariumAI }},
    howpublished = {{ \\url{{ {UNIVERSE_URL} }} }},
    url = {{ {UNIVERSE_URL} }},
    journal = {{ Roboflow Universe }},
    publisher = {{ Roboflow }},
    year = {{ 2026 }},
    month = {{ jan }}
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


def extract_zip(zip_path: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest)


def download_via_api(api_key: str, version: int, dest_zip: Path) -> None:
    url = f"https://api.roboflow.com/{WORKSPACE}/{PROJECT}/{version}/{FORMAT}?api_key={api_key}"
    req = Request(url, headers={"User-Agent": "Tannins-aquariumai-fetch/1.0"})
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
        req2 = Request(link, headers={"User-Agent": "Tannins-aquariumai-fetch/1.0"})
        with urlopen(req2, timeout=300) as resp2:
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
    """Count image files and distinct Roboflow original stems (pre-.rf.hash)."""
    exts = {".jpg", ".jpeg", ".png"}
    files = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts]
    groups: set[str] = set()
    for p in files:
        stem = p.name
        # Roboflow: name_jpg.rf.<hash>.jpg → group by prefix before .rf.
        if ".rf." in stem:
            groups.add(stem.split(".rf.")[0])
        else:
            groups.add(Path(stem).stem)
    return {
        "image_files": len(files),
        "distinct_original_stems": len(groups),
        "categories": list_coco_categories(root),
    }


def manual_instructions(version: int) -> str:
    return f"""
Manual download (no ROBOFLOW_API_KEY):
  1. Open {dataset_url(version)}
  2. Click Download Dataset → format **COCO** (not the inference API)
  3. Prefer the least-augmented published version that still has african dwarf frog + betta
     (project sources ≈ 252; v8 ≈ 756 with 3 outputs/example — neither number is ADF-only)
  4. Save the ZIP, then:
       python ml/fetch_aquariumai.py --version {version} --zip /path/to/aquariumai-v{version}.coco.zip
     or extract into:
       {out_dir(version)}/
     so that a COCO JSON (e.g. _annotations.coco.json) is under that tree.
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--version",
        type=int,
        default=2,
        help="Universe dataset version (default 2 ≈249 files near 252 sources; inspect after download)",
    )
    parser.add_argument("--zip", type=Path, help="Path to a manually downloaded COCO ZIP")
    parser.add_argument("--force", action="store_true", help="Re-download / re-extract even if present")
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
        zip_path = OUT_ROOT / f"aquariumai-v{version}-{FORMAT}.zip"
        print(f"Downloading {WORKSPACE}/{PROJECT}/{version} ({FORMAT}) …")
        download_via_api(api_key, version, zip_path)
        print(f"Wrote {zip_path} ({zip_path.stat().st_size / 1e6:.1f} MB)")

    if not zip_path.is_file():
        raise SystemExit(f"ZIP not found: {zip_path}")

    print(f"Extracting {zip_path} → {dest}")
    extract_zip(zip_path, dest)
    coco = find_coco_json(dest)
    if not coco:
        raise SystemExit(f"No COCO annotations JSON found under {dest}")
    write_provenance(version, extra=f"Extracted annotations: {coco.relative_to(REPO_DIR)}")
    stats = count_images(dest)
    print(f"COCO annotations: {coco}")
    print(json.dumps(stats, indent=2))
    print(f"Provenance: {SOURCE_TXT}")


if __name__ == "__main__":
    main()
