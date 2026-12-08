#!/usr/bin/env python3
"""Enrich scan-gallery manifest, audit overlap, download external pilot + challenge photos.

Does not retrain models. Writes:
  public/scan-gallery/manifest.json
  public/scan-gallery/external_pilot/...
  public/scan-gallery/challenge/...
  ml/results/scan_gallery_overlap.json
  public/scan-gallery/CREDITS_EVAL.md
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import ssl
import subprocess
import time
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

from PIL import Image

try:
    import certifi

    SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except Exception:
    SSL_CTX = ssl.create_default_context()

REPO = Path(__file__).resolve().parents[1]
GALLERY = REPO / "public" / "scan-gallery"
MANIFEST = GALLERY / "manifest.json"
CREDITS = REPO / "public" / "guides" / "CREDITS.md"
ONNX_META = REPO / "public" / "models" / "resnet18_detect_multiclass.json"
DETECT_MANIFEST = REPO / "ml" / "splits" / "detect_manifest.csv"
IMAGES_DIR = REPO / "data" / "images"
GUIDES_DIR = REPO / "public" / "guides"
OVERLAP_OUT = REPO / "ml" / "results" / "scan_gallery_overlap.json"
EVAL_CREDITS = GALLERY / "CREDITS_EVAL.md"

UA = "TanninsEvalGallery/1.0 (course project; contact via GitHub lwetherhold/Tannins)"

# Care-guide slug → classifierId for supported ONNX classes (None => unsupported for Scan head)
SLUG_TO_CLASSIFIER = {
    "african-dwarf-frog": "african_dwarf_frog",
    "betta": "betta",
    "endler-guppy": "endler_guppy",
    "golden-tetra": "golden_tetra",
    "guppy": "guppy",
    "kuhli-loach": "kuhli_loach",
    "neocaridina": "neocaridina",
    "neon-tetra": "neon_tetra",
    "platy": "platy",
    "danio": "zebra_danio",
    # unsupported for current 10-class head
    "bristlenose": None,
    "celestial-pearl-danio": None,
    "chili-rasbora": None,
    "goldfish": None,
    "molly": None,
    "panda-cory": None,
    "home": None,
}

CLASSIFIER_LABELS = {
    "african_dwarf_frog": "African dwarf frog",
    "betta": "Betta",
    "endler_guppy": "Endler guppy",
    "golden_tetra": "Golden tetra",
    "guppy": "Guppy",
    "kuhli_loach": "Kuhli loach",
    "neocaridina": "Neocaridina shrimp",
    "neon_tetra": "Neon tetra",
    "platy": "Platy",
    "zebra_danio": "Zebra danio",
}

# Fresh Commons files for external pilot (distinct from CREDITS care-guide files where possible).
# identity_ok=False → skip download / leave unfilled.
# Prefer real Commons titles; search fallback fills gaps. Avoid files already listed in CREDITS.md.
EXTERNAL_PILOT = {
    "african_dwarf_frog": [
        {"file": "Hymenochirus boettgeri 01.jpg", "identity_ok": True, "search": "Hymenochirus boettgeri"},
        {"file": "Hymenochirus boettgeri.jpg", "identity_ok": True, "search": "Hymenochirus"},
        {"file": "African Dwarf Frogs.jpg", "identity_ok": True, "search": "African dwarf frog aquarium"},
        {"file": "Hymenochirus curtipes.jpg", "identity_ok": True, "search": "Hymenochirus curtipes"},
    ],
    "betta": [
        {"file": "Betta splendens - male.jpg", "identity_ok": True, "search": "Betta splendens"},
        {"file": "Siamese fighting fish.jpg", "identity_ok": True, "search": "Betta splendens aquarium"},
        {"file": "Betta splendens Crowntail.jpg", "identity_ok": True, "search": "Crowntail Betta"},
        {"file": "Betta imbellis.jpg", "identity_ok": False, "search": "Betta imbellis"},
        {"file": "Fighting fish.jpg", "identity_ok": True, "search": "Betta splendens male"},
    ],
    "endler_guppy": [
        {"file": "Poecilia wingei Campoma N1 blackbar.jpg", "identity_ok": True, "search": "Poecilia wingei"},
        {"file": "Endler guppy.jpg", "identity_ok": True, "search": "Endler livebearer"},
        {"file": "Poecilia wingei male 2.jpg", "identity_ok": True, "search": "Poecilia wingei male"},
        {"file": "Poecilia wingei pair.jpg", "identity_ok": True, "search": "Poecilia wingei aquarium"},
    ],
    "golden_tetra": [
        {"file": "Hemigrammus rodwayi 1.jpg", "identity_ok": True, "search": "Hemigrammus rodwayi"},
        {"file": "Hemigrammus rodwayi.jpg", "identity_ok": True, "search": "Golden tetra Hemigrammus"},
        {"file": "Hemigrammus pulcher.jpg", "identity_ok": False, "search": "Hemigrammus pulcher"},
    ],
    "guppy": [
        {"file": "Poecilia reticulata - male wild type.jpg", "identity_ok": True, "search": "Poecilia reticulata"},
        {"file": "Guppy in aquarium.jpg", "identity_ok": True, "search": "guppy Poecilia reticulata aquarium"},
        {"file": "Poecilia reticulata 2.jpg", "identity_ok": True, "search": "Poecilia reticulata male"},
        {"file": "Millionfish.jpg", "identity_ok": True, "search": "Millionfish guppy"},
    ],
    "kuhli_loach": [
        {"file": "Pangio kuhlii.jpg", "identity_ok": False, "search": "Pangio kuhlii"},  # CREDITS rejected lookalike risk
        {"file": "Pangio oblonga.jpg", "identity_ok": True, "search": "Pangio kuhlii aquarium"},
        {"file": "Coolie loach.jpg", "identity_ok": True, "search": "kuhli loach Pangio"},
        {"file": "Pangio shelfordii.jpg", "identity_ok": True, "search": "Pangio aquarium"},
    ],
    "neocaridina": [
        {"file": "Neocaridina davidi var. red.jpg", "identity_ok": True, "search": "Neocaridina davidi"},
        {"file": "Red Cherry Shrimp.jpg", "identity_ok": True, "search": "cherry shrimp Neocaridina"},
        {"file": "Neocaridina heteropoda.jpg", "identity_ok": True, "search": "Neocaridina heteropoda"},
        {"file": "Freshwater shrimp aquarium.jpg", "identity_ok": True, "search": "Neocaridina aquarium"},
    ],
    "neon_tetra": [
        {"file": "Paracheirodon innesi 2.jpg", "identity_ok": True, "search": "Paracheirodon innesi"},
        {"file": "Neon tetra closeup.jpg", "identity_ok": True, "search": "neon tetra aquarium"},
        {"file": "Paracheirodon innesi aquarium.jpg", "identity_ok": True, "search": "Paracheirodon innesi aquarium"},
        {"file": "Cardinal vs neon.jpg", "identity_ok": False, "search": "Paracheirodon"},
    ],
    "platy": [
        {"file": "Xiphophorus maculatus.jpg", "identity_ok": True, "search": "Xiphophorus maculatus"},
        {"file": "Platy Xiphophorus maculatus.jpg", "identity_ok": True, "search": "platy fish aquarium"},
        {"file": "Xiphophorus variatus male.jpg", "identity_ok": True, "search": "Xiphophorus variatus"},
        {"file": "Southern platyfish.jpg", "identity_ok": True, "search": "Southern platyfish"},
    ],
    "zebra_danio": [
        {"file": "Danio rerio.jpg", "identity_ok": True, "search": "Danio rerio"},
        {"file": "Zebrafish.jpg", "identity_ok": True, "search": "zebrafish aquarium"},
        {"file": "Danio rerio aquarium.jpg", "identity_ok": True, "search": "Danio rerio aquarium"},
        {"file": "Brachydanio rerio.jpg", "identity_ok": True, "search": "Brachydanio rerio"},
    ],
}

# Challenge downloads for difficulty types that personal/random may not cover well.
CHALLENGE_DOWNLOADS = [
    {
        "id": "challenge/reflection_glass_glare.jpg",
        "file": "Aquarium glass reflection.jpg",
        "difficulty": ["reflection"],
        "displayName": "Aquarium glass reflection",
        "supported": False,
        "expectedClassifierId": None,
        "multiAnimal": False,
        "ambiguous": True,
        "identity_ok": True,
    },
    {
        "id": "challenge/busy_planted_tank.jpg",
        "file": "Planted aquarium densely planted.jpg",
        "difficulty": ["busy_tank"],
        "displayName": "Dense planted aquarium",
        "supported": False,
        "expectedClassifierId": None,
        "multiAnimal": True,
        "ambiguous": True,
        "identity_ok": True,
    },
    {
        "id": "challenge/multi_neon_school.jpg",
        "file": "School of neon tetras.jpg",
        "difficulty": ["multiple_animals"],
        "displayName": "Neon tetra school (multi-animal)",
        "supported": True,
        "expectedClassifierId": "neon_tetra",
        "multiAnimal": True,
        "ambiguous": True,
        "identity_ok": True,
    },
    {
        "id": "challenge/occlusion_plants.jpg",
        "file": "Fish behind aquarium plants.jpg",
        "difficulty": ["occlusion"],
        "displayName": "Fish occluded by plants",
        "supported": False,
        "expectedClassifierId": None,
        "multiAnimal": False,
        "ambiguous": True,
        "identity_ok": True,
    },
    {
        "id": "challenge/unsupported_goldfish.jpg",
        "file": "Oranda goldfish swimming.jpg",
        "difficulty": ["unsupported_species"],
        "displayName": "Oranda goldfish (unsupported)",
        "supported": False,
        "expectedClassifierId": None,
        "expectedSlug": "goldfish",
        "multiAnimal": False,
        "ambiguous": False,
        "identity_ok": True,
    },
    {
        "id": "challenge/unsupported_angelfish.jpg",
        "file": "Pterophyllum scalare aquarium.jpg",
        "difficulty": ["unsupported_species"],
        "displayName": "Angelfish (unsupported)",
        "supported": False,
        "expectedClassifierId": None,
        "multiAnimal": False,
        "ambiguous": False,
        "identity_ok": True,
    },
    {
        "id": "challenge/blur_motion_fish.jpg",
        "file": "Motion blur aquarium fish.jpg",
        "difficulty": ["blur"],
        "displayName": "Motion-blurred aquarium fish",
        "supported": False,
        "expectedClassifierId": None,
        "multiAnimal": False,
        "ambiguous": True,
        "identity_ok": True,
    },
]


def ah_hash(path: Path, hash_size: int = 8) -> int | None:
    try:
        img = Image.open(path).convert("L").resize((hash_size, hash_size), Image.Resampling.BILINEAR)
        pixels = list(img.getdata())
        avg = sum(pixels) / len(pixels)
        bits = 0
        for i, p in enumerate(pixels):
            if p >= avg:
                bits |= 1 << i
        return bits
    except Exception:
        return None


def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def http_bytes(url: str, retries: int = 6) -> bytes:
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60, context=SSL_CTX) as resp:
                return resp.read()
        except Exception as err:
            last_err = err
            msg = str(err)
            # Fallback when local Python SSL store is incomplete / rate limited
            try:
                return subprocess.check_output(
                    ["curl", "-fsSL", "-A", UA, url],
                    timeout=90,
                )
            except Exception as curl_err:
                last_err = curl_err
                msg = f"{err} | curl: {curl_err}"
            if "429" in msg or "Too Many" in msg or "22" in msg:
                time.sleep(2.5 * (attempt + 1))
                continue
            time.sleep(1.0 * (attempt + 1))
    raise RuntimeError(f"HTTP failed for {url}: {last_err}")


def http_json(url: str) -> dict:
    return json.loads(http_bytes(url).decode("utf-8"))


def commons_file_info(title: str) -> dict | None:
    """Return imageinfo for a Commons File: title (with or without File: prefix)."""
    if not title.startswith("File:"):
        title = f"File:{title}"
    params = {
        "action": "query",
        "format": "json",
        "titles": title,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata|size|mime|sha1",
        "iiurlwidth": 1280,
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    data = http_json(url)
    pages = data.get("query", {}).get("pages", {})
    for page in pages.values():
        if "missing" in page:
            return None
        infos = page.get("imageinfo") or []
        if not infos:
            return None
        info = infos[0]
        meta = info.get("extmetadata") or {}

        def meta_val(key: str) -> str:
            return (meta.get(key) or {}).get("value") or ""

        license_short = re.sub(r"<[^>]+>", "", meta_val("LicenseShortName")).strip()
        artist = re.sub(r"<[^>]+>", "", meta_val("Artist")).strip()
        return {
            "title": page.get("title") or title,
            "url": info.get("thumburl") or info.get("url"),
            "fullurl": info.get("url"),
            "descriptionurl": info.get("descriptionurl")
            or f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}",
            "license": license_short or "unknown",
            "artist": artist,
            "sha1": info.get("sha1"),
            "mime": info.get("mime"),
        }
    return None


def commons_search(query: str, limit: int = 8) -> list[str]:
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": query,
        "srnamespace": 6,
        "srlimit": limit,
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    data = http_json(url)
    return [hit["title"].removeprefix("File:") for hit in data.get("query", {}).get("search", [])]


def download_image(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = http_bytes(url)
    tmp = dest.with_suffix(dest.suffix + ".part")
    tmp.write_bytes(data)
    # normalize to jpeg RGB
    img = Image.open(tmp).convert("RGB")
    img.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
    img.save(dest, "JPEG", quality=88)
    tmp.unlink(missing_ok=True)


def parse_credits() -> dict[str, dict]:
    """Map local basename → credit row from CREDITS.md."""
    text = CREDITS.read_text(encoding="utf-8") if CREDITS.exists() else ""
    out = {}
    for line in text.splitlines():
        if not line.startswith("|") or "Local file" in line or "---" in line:
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 6:
            continue
        local = parts[1].strip("`")
        out[Path(local).name] = {
            "animal": parts[0],
            "commons": parts[2],
            "photographer": parts[3],
            "license": parts[4],
            "sourceUrl": parts[5],
        }
    return out


def build_reference_hashes() -> tuple[list[tuple[str, int]], set[str]]:
    """aHash index over training images + care-guide stills; sha1 of guide files."""
    hashes: list[tuple[str, int]] = []
    guide_sha: set[str] = set()

    if IMAGES_DIR.exists():
        for p in IMAGES_DIR.rglob("*"):
            if p.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
                continue
            h = ah_hash(p)
            if h is not None:
                hashes.append((f"data/images/{p.relative_to(IMAGES_DIR).as_posix()}", h))

    if GUIDES_DIR.exists():
        for p in GUIDES_DIR.rglob("*"):
            if p.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
                continue
            h = ah_hash(p)
            if h is not None:
                hashes.append((f"public/guides/{p.relative_to(GUIDES_DIR).as_posix()}", h))
            guide_sha.add(hashlib.sha1(p.read_bytes()).hexdigest())

    # also hash existing gallery public copies
    public_dir = GALLERY / "public"
    if public_dir.exists():
        for p in public_dir.glob("*.jpg"):
            h = ah_hash(p)
            if h is not None:
                hashes.append((f"scan-gallery/public/{p.name}", h))
            guide_sha.add(hashlib.sha1(p.read_bytes()).hexdigest())

    return hashes, guide_sha


def nearest_overlap(path: Path, ref_hashes: list[tuple[str, int]], threshold: int = 6) -> tuple[str, int] | None:
    h = ah_hash(path)
    if h is None:
        return None
    best = None
    for name, rh in ref_hashes:
        d = hamming(h, rh)
        if best is None or d < best[1]:
            best = (name, d)
    if best and best[1] <= threshold:
        return best
    return None


def detect_train_val_stems() -> set[str]:
    stems = set()
    if not DETECT_MANIFEST.exists():
        return stems
    with DETECT_MANIFEST.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("split") in {"train", "val"}:
                frame = Path(row["frame_id"]).name
                stems.add(Path(frame).stem.lower())
    return stems


def enrich_existing(images: list[dict], credits: dict, ref_hashes, train_stems) -> list[dict]:
    out = []
    for item in images:
        path = GALLERY / item["id"]
        entry = dict(item)
        group = entry.get("group")
        subgroup = entry.get("subgroup") or ""

        entry.setdefault("frameGroupId", Path(entry["id"]).stem)
        entry.setdefault("difficulty", [])
        entry.setdefault("multiAnimal", False)
        entry.setdefault("ambiguous", False)
        entry.setdefault("sourceUrl", None)
        entry.setdefault("license", None)

        if group == "public":
            m = re.match(r"public/guide_([^_]+)__(.+)\.jpg$", entry["id"])
            slug = m.group(1) if m else None
            stem = m.group(2) if m else Path(entry["id"]).stem
            classifier = SLUG_TO_CLASSIFIER.get(slug) if slug else None
            credit_key = f"{stem}.jpg"
            # CREDITS paths are like guides/betta/betta-splendens-hero.jpg
            credit = None
            for k, v in credits.items():
                if k == f"{stem}.jpg" or stem in k:
                    credit = v
                    break
            display = CLASSIFIER_LABELS.get(classifier) if classifier else (credit["animal"] if credit else (slug or "Demo photo").replace("-", " ").title())
            if slug == "home":
                display = "Community tank (demo)"
            entry.update(
                {
                    "displayName": display,
                    "set": "demo_reference",
                    "overlapStatus": "unknown",  # care-guide stills are site demos; not formal held-out
                    "supported": classifier is not None,
                    "expectedClassifierId": classifier,
                    "expectedSlug": slug if slug != "home" else None,
                    "source": "wikimedia_commons_care_guide_copy",
                    "license": credit["license"] if credit else "see public/guides/CREDITS.md",
                    "sourceUrl": credit["sourceUrl"] if credit else None,
                    "photographer": credit["photographer"] if credit else None,
                    "scorable": False,
                    "note": "Care-guide / demo reference still — not an independent formal test image.",
                }
            )
            hit = nearest_overlap(path, ref_hashes) if path.exists() else None
            if hit:
                entry["overlapStatus"] = "training_seen" if "data/images" in hit[0] else "unknown"
                entry["overlapMatch"] = {"path": hit[0], "hamming": hit[1]}

        elif group == "personal" and subgroup == "random":
            entry.update(
                {
                    "displayName": "Non-target / random",
                    "set": "challenge",
                    "overlapStatus": "unknown",
                    "supported": False,
                    "expectedClassifierId": None,
                    "expectedSlug": None,
                    "source": "personal",
                    "license": "owner",
                    "difficulty": ["unsupported_species"],
                    "scorable": False,
                    "note": "Exploratory challenge (non-livestock / odd shot). Not scored with single-label accuracy.",
                }
            )
            hit = nearest_overlap(path, ref_hashes) if path.exists() else None
            if hit and "data/images" in hit[0]:
                entry["overlapStatus"] = "training_seen"
                entry["overlapMatch"] = {"path": hit[0], "hamming": hit[1]}

        elif group == "personal":
            # Critters: aspirational held-out tank photos; independence not verified per-file.
            stem = Path(entry["id"]).stem.lower()
            overlap = "unknown"
            match = None
            if stem in train_stems:
                overlap = "training_seen"
            elif path.exists():
                hit = nearest_overlap(path, ref_hashes)
                if hit and "data/images" in hit[0]:
                    overlap = "training_seen"
                    match = {"path": hit[0], "hamming": hit[1]}
            entry.update(
                {
                    "displayName": "Personal tank photo",
                    "set": "held_out" if overlap != "training_seen" else "challenge",
                    "overlapStatus": "verified_held_out" if overlap == "verified_held_out" else overlap,
                    "supported": True,  # presumed livestock; label unknown
                    "expectedClassifierId": None,
                    "expectedSlug": None,
                    "source": "personal",
                    "license": "owner",
                    "scorable": False,
                    "ambiguous": True,
                    "note": (
                        "Personal gallery photo without a verified species label. "
                        "Independence from training is "
                        + (
                            "NOT verified (aHash/path overlap with training inventory)."
                            if overlap == "training_seen"
                            else "unknown — not claimed as formal held-out until labeled + audited."
                        )
                    ),
                }
            )
            if match:
                entry["overlapMatch"] = match
            # Do not claim verified_held_out without labels + clean audit
            if entry["overlapStatus"] == "unknown":
                entry["set"] = "held_out"
                entry["note"] = (
                    "Candidate personal held-out photo. Expected label missing; "
                    "overlap vs detect train/val not proven clean — excluded from formal metrics."
                )

        out.append(entry)
    return out


def credits_commons_titles(credits: dict) -> set[str]:
    return {(v.get("commons") or "").strip() for v in credits.values() if v.get("commons")}


def fetch_with_fallback(preferred: str, search_query: str, skip_titles: set[str] | None = None) -> dict | None:
    skip = {t.lower() for t in (skip_titles or set()) if t}

    def ok(info: dict) -> bool:
        title = (info.get("title") or "").removeprefix("File:").strip()
        if title.lower() in skip:
            return False
        lic = (info.get("license") or "").lower()
        return any(x in lic for x in ("cc", "public domain", "pd", "cc0"))

    try:
        info = commons_file_info(preferred)
        if info and info.get("url") and ok(info):
            return info
    except Exception as e:
        print(f"  commons lookup fail ({preferred}): {e}")
        return None
    try:
        titles = commons_search(search_query, limit=8)
    except Exception as e:
        print(f"  commons search fail ({search_query}): {e}")
        return None
    for title in titles:
        if title.lower() in skip:
            continue
        try:
            info = commons_file_info(title)
        except Exception as e:
            print(f"  commons info fail ({title}): {e}")
            return None
        time.sleep(1.0)
        if not info or not info.get("url"):
            continue
        if ok(info):
            return info
    return None


def pilot_entry(classifier: str, rel: str, info: dict) -> dict:
    label = CLASSIFIER_LABELS[classifier]
    slug = {v: k for k, v in SLUG_TO_CLASSIFIER.items() if v}.get(classifier)
    return {
        "id": rel,
        "group": "external_pilot",
        "subgroup": classifier,
        "caption": label,
        "displayName": label,
        "source_name": Path(info.get("title") or rel).name,
        "set": "external_pilot",
        "overlapStatus": "verified_held_out",
        "supported": True,
        "expectedClassifierId": classifier,
        "expectedSlug": slug,
        "source": "wikimedia_commons",
        "license": info.get("license") or "see CREDITS_EVAL.md",
        "sourceUrl": info.get("descriptionurl"),
        "photographer": info.get("artist") or "see Commons",
        "frameGroupId": f"ext-{classifier}",
        "multiAnimal": False,
        "ambiguous": False,
        "difficulty": [],
        "scorable": True,
        "note": "Small licensed external pilot photo; single-animal assumption.",
    }


def load_pilot_meta() -> dict:
    path = GALLERY / "external_pilot" / "meta.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def save_pilot_meta(meta: dict) -> None:
    path = GALLERY / "external_pilot" / "meta.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(meta, indent=2), encoding="utf-8")


def download_external_pilot(ref_hashes, existing_sha: set[str], skip_titles: set[str]) -> tuple[list[dict], dict]:
    images = []
    coverage = {}
    used_titles: set[str] = set()
    meta = load_pilot_meta()
    credit_lines = ["# External pilot & challenge photo credits", "", "| Set | Class | Local file | Commons | License | Source |", "| --- | --- | --- | --- | --- | --- |"]

    for classifier in EXTERNAL_PILOT:
        kept = []
        class_dir = GALLERY / "external_pilot" / classifier
        # Resume: existing files with saved meta first
        if class_dir.exists():
            for path in sorted(class_dir.glob("*.jpg")):
                rel = path.relative_to(GALLERY).as_posix()
                info = meta.get(rel) or {
                    "title": path.name,
                    "license": "see CREDITS_EVAL.md",
                    "descriptionurl": None,
                    "artist": "see Commons",
                }
                entry = pilot_entry(classifier, rel, info)
                images.append(entry)
                kept.append(entry)
                existing_sha.add(hashlib.sha1(path.read_bytes()).hexdigest())
                if info.get("title"):
                    used_titles.add(str(info["title"]).removeprefix("File:").strip().lower())
                credit_lines.append(
                    f"| external_pilot | {CLASSIFIER_LABELS[classifier]} | `{rel}` | {info.get('title')} | {info.get('license')} | {info.get('descriptionurl')} |"
                )
                print(f"  = resume {rel}")

        for cand in EXTERNAL_PILOT[classifier]:
            if not cand.get("identity_ok", True):
                continue
            if len(kept) >= 4:
                break
            label = CLASSIFIER_LABELS[classifier]
            info = fetch_with_fallback(
                cand["file"],
                cand.get("search") or f"{label} aquarium",
                skip_titles | used_titles,
            )
            time.sleep(2.0)
            if not info:
                print(f"  skip missing: {classifier} / {cand['file']}")
                continue
            local_name = f"{classifier}__{len(kept)+1:02d}.jpg"
            rel = f"external_pilot/{classifier}/{local_name}"
            dest = GALLERY / rel
            if dest.exists():
                continue
            try:
                download_image(info["url"], dest)
            except Exception as e:
                print(f"  download fail {cand['file']}: {e}")
                continue
            file_sha = hashlib.sha1(dest.read_bytes()).hexdigest()
            if file_sha in existing_sha:
                print(f"  exact duplicate: {rel}")
                dest.unlink(missing_ok=True)
                used_titles.add((info["title"] or "").removeprefix("File:").strip().lower())
                continue
            hit = nearest_overlap(dest, ref_hashes, threshold=5)
            if hit and ("data/images" in hit[0] or "public/guides" in hit[0] or "scan-gallery/public" in hit[0]):
                print(f"  near-dup overlap {rel} ↔ {hit[0]} d={hit[1]}")
                dest.unlink(missing_ok=True)
                used_titles.add((info["title"] or "").removeprefix("File:").strip().lower())
                continue
            entry = pilot_entry(classifier, rel, info)
            images.append(entry)
            kept.append(entry)
            existing_sha.add(file_sha)
            used_titles.add((info["title"] or "").removeprefix("File:").strip().lower())
            meta[rel] = {
                "title": info.get("title"),
                "license": info.get("license"),
                "descriptionurl": info.get("descriptionurl"),
                "artist": info.get("artist"),
                "url": info.get("url"),
            }
            save_pilot_meta(meta)
            credit_lines.append(
                f"| external_pilot | {label} | `{rel}` | {info['title']} | {info['license']} | {info['descriptionurl']} |"
            )
            print(f"  + {rel} ({info['license']})")

        while len(kept) < 3:
            info = fetch_with_fallback(
                f"{classifier} aquarium.jpg",
                f"{CLASSIFIER_LABELS[classifier]} fish aquarium",
                skip_titles | used_titles,
            )
            time.sleep(2.5)
            if not info:
                break
            local_name = f"{classifier}__{len(kept)+1:02d}.jpg"
            rel = f"external_pilot/{classifier}/{local_name}"
            dest = GALLERY / rel
            if dest.exists():
                break
            try:
                download_image(info["url"], dest)
            except Exception as e:
                print(f"  search-fill fail {classifier}: {e}")
                break
            file_sha = hashlib.sha1(dest.read_bytes()).hexdigest()
            if file_sha in existing_sha:
                dest.unlink(missing_ok=True)
                used_titles.add((info["title"] or "").removeprefix("File:").strip().lower())
                continue
            hit = nearest_overlap(dest, ref_hashes, threshold=5)
            if hit and ("data/images" in hit[0] or "public/guides" in hit[0] or "scan-gallery/public" in hit[0]):
                dest.unlink(missing_ok=True)
                used_titles.add((info["title"] or "").removeprefix("File:").strip().lower())
                continue
            entry = pilot_entry(classifier, rel, info)
            images.append(entry)
            kept.append(entry)
            existing_sha.add(file_sha)
            used_titles.add((info["title"] or "").removeprefix("File:").strip().lower())
            meta[rel] = {
                "title": info.get("title"),
                "license": info.get("license"),
                "descriptionurl": info.get("descriptionurl"),
                "artist": info.get("artist"),
                "url": info.get("url"),
            }
            save_pilot_meta(meta)
            credit_lines.append(
                f"| external_pilot | {CLASSIFIER_LABELS[classifier]} | `{rel}` | {info['title']} | {info['license']} | {info['descriptionurl']} |"
            )
            print(f"  + {rel} (search fill, {info['license']})")

        coverage[classifier] = {
            "target": "3-5",
            "downloaded": len(kept),
            "status": "ok" if len(kept) >= 3 else ("partial" if kept else "unfilled"),
        }

    EVAL_CREDITS.write_text("\n".join(credit_lines) + "\n", encoding="utf-8")
    save_pilot_meta(meta)
    return images, coverage


def download_challenges(ref_hashes, existing_sha: set[str], credit_path: Path, skip_titles: set[str]) -> list[dict]:
    images = []
    lines = credit_path.read_text(encoding="utf-8").splitlines() if credit_path.exists() else []
    used = set(skip_titles)
    for spec in CHALLENGE_DOWNLOADS:
        if not spec.get("identity_ok", True):
            continue
        query = spec["displayName"]
        info = fetch_with_fallback(spec["file"], query, used)
        time.sleep(0.35)
        if not info:
            info = fetch_with_fallback(spec["file"], " ".join(spec["difficulty"] + ["aquarium"]), used)
            time.sleep(0.35)
        if not info:
            print(f"  challenge unfilled: {spec['id']}")
            continue
        dest = GALLERY / spec["id"]
        try:
            download_image(info["url"], dest)
        except Exception as e:
            print(f"  challenge download fail {spec['id']}: {e}")
            continue
        file_sha = hashlib.sha1(dest.read_bytes()).hexdigest()
        if file_sha in existing_sha:
            dest.unlink(missing_ok=True)
            print(f"  challenge dup skipped: {spec['id']}")
            continue
        hit = nearest_overlap(dest, ref_hashes, threshold=5)
        overlap = "verified_held_out"
        match = None
        if hit and "data/images" in hit[0]:
            overlap = "training_seen"
            match = {"path": hit[0], "hamming": hit[1]}
        entry = {
            "id": spec["id"],
            "group": "challenge",
            "subgroup": (spec["difficulty"] or ["other"])[0],
            "caption": spec["displayName"],
            "displayName": spec["displayName"],
            "source_name": Path(info["title"]).name,
            "set": "challenge",
            "overlapStatus": overlap,
            "supported": bool(spec.get("supported")),
            "expectedClassifierId": spec.get("expectedClassifierId"),
            "expectedSlug": spec.get("expectedSlug"),
            "source": "wikimedia_commons",
            "license": info["license"],
            "sourceUrl": info["descriptionurl"],
            "photographer": info.get("artist") or "see Commons",
            "frameGroupId": Path(spec["id"]).stem,
            "multiAnimal": bool(spec.get("multiAnimal")),
            "ambiguous": bool(spec.get("ambiguous")),
            "difficulty": list(spec.get("difficulty") or []),
            "scorable": False,
            "note": "Exploratory challenge example — excluded from formal single-label metrics.",
        }
        if match:
            entry["overlapMatch"] = match
        images.append(entry)
        existing_sha.add(file_sha)
        used.add((info["title"] or "").removeprefix("File:").strip().lower())
        lines.append(
            f"| challenge | {spec['displayName']} | `{spec['id']}` | {info['title']} | {info['license']} | {info['descriptionurl']} |"
        )
        print(f"  + {spec['id']}")
    credit_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return images


def main() -> None:
    onnx = json.loads(ONNX_META.read_text(encoding="utf-8"))
    supported = list(onnx["classes"])
    old = json.loads(MANIFEST.read_text(encoding="utf-8"))
    credits = parse_credits()
    print("Building reference hashes (may take a minute)…")
    ref_hashes, guide_sha = build_reference_hashes()
    print(f"  {len(ref_hashes)} reference hashes")
    train_stems = detect_train_val_stems()

    enriched = enrich_existing(old.get("images") or [], credits, ref_hashes, train_stems)

    skip_titles = credits_commons_titles(credits)
    print("Downloading external pilot…")
    external, coverage = download_external_pilot(ref_hashes, set(guide_sha), skip_titles)
    print("Downloading challenge extras…")
    ext_sha = {hashlib.sha1((GALLERY / e["id"]).read_bytes()).hexdigest() for e in external if (GALLERY / e["id"]).exists()}
    challenges = download_challenges(ref_hashes, set(guide_sha) | ext_sha, EVAL_CREDITS, skip_titles)

    # Re-hash new files into overlap report
    all_images = enriched + external + challenges

    overlap_report = {
        "generatedAt": time.strftime("%Y-%m-%d"),
        "referenceHashCount": len(ref_hashes),
        "countsBySet": dict(Counter(i.get("set") for i in all_images)),
        "countsByOverlap": dict(Counter(i.get("overlapStatus") for i in all_images)),
        "externalPilotCoverage": coverage,
        "supportedClasses": supported,
        "notes": [
            "Personal critters without verified labels are not scorable.",
            "Demo/reference care-guide copies are never formal test data.",
            "Challenge and training_seen/unknown images are excluded from formal metrics.",
            "Global 'not used for training' is invalid; use overlapStatus per image.",
        ],
        "trainingSeenIds": [i["id"] for i in all_images if i.get("overlapStatus") == "training_seen"],
    }
    OVERLAP_OUT.parent.mkdir(parents=True, exist_ok=True)
    OVERLAP_OUT.write_text(json.dumps(overlap_report, indent=2), encoding="utf-8")

    manifest = {
        "version": 3,
        "note": (
            "Scan evaluation gallery. Sets: held_out (candidate personal), external_pilot (licensed Commons pilot), "
            "challenge (exploratory), demo_reference (care-guide stills). Independence is per-image via overlapStatus; "
            "do not treat the whole gallery as unused for training."
        ),
        "supportedClasses": supported,
        "labels": onnx.get("labels"),
        "slugs": onnx.get("slugs"),
        "externalPilotCoverage": coverage,
        "images": all_images,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {MANIFEST} ({len(all_images)} images)")
    print(f"Wrote {OVERLAP_OUT}")
    print("Coverage:", coverage)


if __name__ == "__main__":
    main()
