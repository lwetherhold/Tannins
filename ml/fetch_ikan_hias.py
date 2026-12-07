"""Download Roboflow Universe Ikan Hias v2 (COCO) into data/external/ikan-hias/.

Requires ROBOFLOW_API_KEY for the automated path, or pass --zip to a manual
Universe download (Dataset v2 → COCO JSON).

Does not call the hosted inference API — only the dataset export.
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

WORKSPACE = "aquarium-ikan-hias"
PROJECT = "ikan-hias"
VERSION = 2
FORMAT = "coco"
UNIVERSE_URL = f"https://universe.roboflow.com/{WORKSPACE}/{PROJECT}"
DATASET_URL = f"{UNIVERSE_URL}/dataset/{VERSION}"

OUT_ROOT = REPO_DIR / "data" / "external" / "ikan-hias"
OUT_DIR = OUT_ROOT / f"v{VERSION}"
SOURCE_TXT = OUT_ROOT / "SOURCE.txt"
VERSION_TXT = OUT_DIR / "VERSION"


def write_provenance(extra: str = "") -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    text = f"""Ikan Hias (Roboflow Universe)
URL: {UNIVERSE_URL}
Dataset version: {VERSION} ({DATASET_URL})
Export format: {FORMAT}
Visited / fetched for Tannins training-data import.
License: CC BY 4.0 (shown on the Universe project page as of 2026-12-07).
  Attribute: Aquarium Ikan Hias / Roboflow Universe. Verify before redistributing.
Citation:
  @misc{{ ikan-hias_dataset,
    title = {{ Ikan Hias Dataset }},
    type = {{ Open Source Dataset }},
    author = {{ Aquarium Ikan Hias }},
    howpublished = {{ \\url{{ {UNIVERSE_URL} }} }},
    url = {{ {UNIVERSE_URL} }},
    journal = {{ Roboflow Universe }},
    publisher = {{ Roboflow }},
    year = {{ 2024 }},
    month = {{ nov }}
  }}
{extra}
"""
    SOURCE_TXT.write_text(text, encoding="utf-8")
    VERSION_TXT.parent.mkdir(parents=True, exist_ok=True)
    VERSION_TXT.write_text(
        json.dumps(
            {
                "workspace": WORKSPACE,
                "project": PROJECT,
                "version": VERSION,
                "format": FORMAT,
                "universe_url": UNIVERSE_URL,
                "dataset_url": DATASET_URL,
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
    candidates = sorted(p for p in root.rglob("*.json") if "coco" in p.name.lower() or p.name == "annotations.json")
    return candidates[0] if candidates else None


def extract_zip(zip_path: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest)


def download_via_api(api_key: str, dest_zip: Path) -> None:
    # Official export endpoint used by Universe / roboflow SDK.
    url = f"https://api.roboflow.com/{WORKSPACE}/{PROJECT}/{VERSION}/{FORMAT}?api_key={api_key}"
    req = Request(url, headers={"User-Agent": "Tannins-ikan-hias-fetch/1.0"})
    try:
        with urlopen(req, timeout=120) as resp:
            # API may return JSON with a link, or redirect to a zip.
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
        req2 = Request(link, headers={"User-Agent": "Tannins-ikan-hias-fetch/1.0"})
        with urlopen(req2, timeout=300) as resp2:
            data = resp2.read()

    dest_zip.parent.mkdir(parents=True, exist_ok=True)
    dest_zip.write_bytes(data)
    if not zipfile.is_zipfile(dest_zip):
        preview = data[:200]
        dest_zip.unlink(missing_ok=True)
        raise SystemExit(f"Download did not produce a ZIP (preview={preview!r})")


def manual_instructions() -> str:
    return f"""
Manual download (no ROBOFLOW_API_KEY):
  1. Open {DATASET_URL}
  2. Click Download Dataset → format **COCO** (not the inference API)
  3. Save the ZIP, then either:
       python ml/fetch_ikan_hias.py --zip /path/to/ikan-hias-v2.coco.zip
     or extract into:
       {OUT_DIR}/
     so that a COCO JSON (e.g. _annotations.coco.json) is under that tree.
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, help="Path to a manually downloaded COCO ZIP")
    parser.add_argument("--force", action="store_true", help="Re-download / re-extract even if present")
    args = parser.parse_args()

    existing = find_coco_json(OUT_DIR) if OUT_DIR.exists() else None
    if existing and not args.force and not args.zip:
        write_provenance(extra=f"Existing extract reused: {existing.relative_to(REPO_DIR)}")
        print(f"Already present: {existing}")
        print(f"Provenance: {SOURCE_TXT}")
        return

    zip_path = args.zip
    if zip_path is None:
        api_key = os.environ.get("ROBOFLOW_API_KEY", "").strip()
        if not api_key:
            write_provenance(extra="Automated fetch not run — API key missing.")
            print(manual_instructions(), file=sys.stderr)
            raise SystemExit(
                "Set ROBOFLOW_API_KEY or pass --zip /path/to/coco.zip\n"
                f"Target directory: {OUT_DIR}"
            )
        zip_path = OUT_ROOT / f"ikan-hias-v{VERSION}-{FORMAT}.zip"
        print(f"Downloading {WORKSPACE}/{PROJECT}/{VERSION} ({FORMAT}) …")
        download_via_api(api_key, zip_path)
        print(f"Wrote {zip_path} ({zip_path.stat().st_size / 1e6:.1f} MB)")

    if not zip_path.is_file():
        raise SystemExit(f"ZIP not found: {zip_path}")

    print(f"Extracting {zip_path} → {OUT_DIR}")
    extract_zip(zip_path, OUT_DIR)
    coco = find_coco_json(OUT_DIR)
    if not coco:
        raise SystemExit(f"No COCO annotations JSON found under {OUT_DIR}")
    write_provenance(extra=f"Extracted annotations: {coco.relative_to(REPO_DIR)}")
    print(f"COCO annotations: {coco}")
    print(f"Provenance: {SOURCE_TXT}")


if __name__ == "__main__":
    main()
