#!/usr/bin/env python3
"""Clean bad pilot downloads, fill with curated Commons FilePaths, rebuild manifest.

Uses Special:FilePath (no search API). Batches imageinfo sparsely for licenses.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import time
import urllib.parse
from collections import Counter
from pathlib import Path

from PIL import Image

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
META_PATH = GALLERY / "external_pilot" / "meta.json"
UA = "TanninsEvalGallery/1.0 (course project; GitHub lwetherhold/Tannins)"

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
SLUG = {
    "african_dwarf_frog": "african-dwarf-frog",
    "betta": "betta",
    "endler_guppy": "endler-guppy",
    "golden_tetra": "golden-tetra",
    "guppy": "guppy",
    "kuhli_loach": "kuhli-loach",
    "neocaridina": "neocaridina",
    "neon_tetra": "neon-tetra",
    "platy": "platy",
    "zebra_danio": "danio",
}
SLUG_TO_CLASSIFIER = {v: k for k, v in SLUG.items()} | {
    "bristlenose": None,
    "celestial-pearl-danio": None,
    "chili-rasbora": None,
    "goldfish": None,
    "molly": None,
    "panda-cory": None,
    "home": None,
}

# Files that failed visual/identity review
REMOVE = [
    "external_pilot/african_dwarf_frog/african_dwarf_frog__01.jpg",  # speaker icon
    "external_pilot/african_dwarf_frog/african_dwarf_frog__02.jpg",  # Xenopus illustration
    "external_pilot/betta/betta__01.jpg",
    "external_pilot/betta/betta__03.jpg",  # bottles
    "external_pilot/golden_tetra/golden_tetra__02.jpg",  # catalog PDF page
    "external_pilot/golden_tetra/golden_tetra__03.jpg",
    "external_pilot/kuhli_loach/kuhli_loach__01.jpg",  # weather loach
    "external_pilot/zebra_danio/zebra_danio__01.jpg",  # person in lab
    "external_pilot/zebra_danio/zebra_danio__03.jpg",  # disclaimer page
]

# Curated Commons titles (must be real File: names). Avoid CREDITS.md care-guide files.
CURATED = {
    "african_dwarf_frog": [
        "Hymenochirus boettgeri.jpg",
        "African dwarf frog in aquarium.jpg",
        "Hymenochirus.jpg",
    ],
    "betta": [
        "Betta splendens - Siamese fighting fish 3.jpg",
        "Betta splendens red.jpg",
        "Male Betta Fish.jpg",
        "Betta splendens blue.jpg",
    ],
    "endler_guppy": [
        "Campoma Bridge number 28 Poecilia Wingei.jpg",
        "Poecilia wingei Campoma Guppy male 008 en 20130428.jpg",
        "Poecilia wingei Cologne Zoo 1.jpg",
    ],
    "golden_tetra": [
        "Hemigrammus rodwayi.jpg",
        "Hemigrammus pulcher (cropped).jpg",  # may skip if wrong species
    ],
    "guppy": [
        "Guppy Poecilia reticulata.jpg",
        "Poecilia reticulata Colombia.png",
        "Guppy - Poecilia reticulata.jpg",
        "Golden guppies in tank.jpg",
    ],
    "kuhli_loach": [
        "Pangio kuhlii Bleeker.jpg",
        "Pangio semicincta.jpg",
        "Pangio kuhlii aquarium.jpg",
        "Coolie loach Pangio.jpg",
    ],
    "neocaridina": [
        "Red Cherry Shrimp.jpg",
        "Neocaridina heteropoda.jpg",
        "Blue N. Davidi Shrimps.jpg",
        "Neocaridina davidi.jpg",
    ],
    "neon_tetra": [
        "Paracheirodon innesi 2.jpg",
        "Paracheirodon innesi Natural History Museum University of Pisa.jpg",
        "Neonsalmler.jpg",
    ],
    "platy": [
        "Xiphophorus maculatus.jpg",
        "Xiphophorus maculatus in aqarium.JPG",
        "Xiphophorus variatus 3336391.jpg",
    ],
    "zebra_danio": [
        "Danio rerio aquarium for science.jpg",
        "Danio rerio.JPG",
        "Danio rerio port.jpg",
        "Zebrafish in aquarium lab.jpg",
    ],
}

CHALLENGE_CURATED = [
    {
        "id": "challenge/unsupported_goldfish.jpg",
        "file": "Fantail Goldfish Carrot.jpg",
        "displayName": "Fantail goldfish (unsupported)",
        "difficulty": ["unsupported_species"],
        "supported": False,
        "expectedSlug": "goldfish",
        "multiAnimal": False,
        "ambiguous": False,
    },
    {
        "id": "challenge/unsupported_angelfish.jpg",
        "file": "Pterophyllum scalare.jpg",
        "displayName": "Angelfish (unsupported)",
        "difficulty": ["unsupported_species"],
        "supported": False,
        "multiAnimal": False,
        "ambiguous": False,
    },
    {
        "id": "challenge/occlusion_plants.jpg",
        "file": "Fish in aquarium plants.jpg",
        "displayName": "Fish among plants (occlusion)",
        "difficulty": ["occlusion"],
        "supported": False,
        "multiAnimal": False,
        "ambiguous": True,
    },
    {
        "id": "challenge/blur_motion_fish.jpg",
        "file": "Blurred fish in aquarium.jpg",
        "displayName": "Blurred aquarium fish",
        "difficulty": ["blur"],
        "supported": False,
        "multiAnimal": False,
        "ambiguous": True,
    },
]


def curl_bytes(url: str) -> bytes:
    return subprocess.check_output(["curl", "-fsSL", "-L", "-A", UA, url], timeout=120)


def file_path_url(title: str) -> str:
    name = title.removeprefix("File:")
    return "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(name)


def batch_imageinfo(titles: list[str]) -> dict[str, dict]:
    out = {}
    # Commons allows multiple titles separated by |
    for i in range(0, len(titles), 8):
        chunk = titles[i : i + 8]
        joined = "|".join(f"File:{t.removeprefix('File:')}" for t in chunk)
        params = {
            "action": "query",
            "format": "json",
            "titles": joined,
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|mime|sha1",
            "iiurlwidth": 1280,
        }
        url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
        try:
            data = json.loads(curl_bytes(url).decode("utf-8"))
        except Exception as e:
            print("  imageinfo batch failed:", e)
            time.sleep(5)
            continue
        for page in (data.get("query") or {}).get("pages", {}).values():
            if "missing" in page:
                continue
            infos = page.get("imageinfo") or []
            if not infos:
                continue
            info = infos[0]
            meta = info.get("extmetadata") or {}

            def mv(k):
                return re.sub(r"<[^>]+>", "", (meta.get(k) or {}).get("value") or "").strip()

            title = (page.get("title") or "").removeprefix("File:")
            out[title] = {
                "title": page.get("title"),
                "url": info.get("thumburl") or info.get("url"),
                "license": mv("LicenseShortName") or "unknown",
                "artist": mv("Artist") or "see Commons",
                "descriptionurl": info.get("descriptionurl")
                or f"https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(title.replace(' ', '_'))}",
                "mime": info.get("mime"),
            }
        time.sleep(3.0)
    return out


def save_jpeg(data: bytes, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part")
    tmp.write_bytes(data)
    try:
        img = Image.open(tmp).convert("RGB")
    except Exception:
        tmp.unlink(missing_ok=True)
        return False
    # Reject tiny / icon-like
    if min(img.size) < 200:
        tmp.unlink(missing_ok=True)
        return False
    img.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
    img.save(dest, "JPEG", quality=88)
    tmp.unlink(missing_ok=True)
    return True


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


def build_ref_hashes():
    hashes = []
    for root, prefix in ((IMAGES_DIR, "data/images"), (GUIDES_DIR, "public/guides")):
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if p.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
                continue
            h = ah_hash(p)
            if h is not None:
                hashes.append((f"{prefix}/{p.relative_to(root).as_posix()}", h))
    pub = GALLERY / "public"
    if pub.exists():
        for p in pub.glob("*.jpg"):
            h = ah_hash(p)
            if h is not None:
                hashes.append((f"scan-gallery/public/{p.name}", h))
    return hashes


def nearest(path: Path, refs, thr=5):
    h = ah_hash(path)
    if h is None:
        return None
    best = None
    for name, rh in refs:
        d = hamming(h, rh)
        if best is None or d < best[1]:
            best = (name, d)
    if best and best[1] <= thr:
        return best
    return None


def parse_credits():
    text = CREDITS.read_text(encoding="utf-8") if CREDITS.exists() else ""
    out = {}
    for line in text.splitlines():
        if not line.startswith("|") or "Local file" in line or re.search(r"\|\s*---", line):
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


def credits_skip(credits):
    return {(v.get("commons") or "").strip().lower() for v in credits.values()}


def pilot_entry(classifier, rel, info):
    return {
        "id": rel,
        "group": "external_pilot",
        "subgroup": classifier,
        "caption": CLASSIFIER_LABELS[classifier],
        "displayName": CLASSIFIER_LABELS[classifier],
        "source_name": Path(info.get("title") or rel).name,
        "set": "external_pilot",
        "overlapStatus": "verified_held_out",
        "supported": True,
        "expectedClassifierId": classifier,
        "expectedSlug": SLUG[classifier],
        "source": "wikimedia_commons",
        "license": info.get("license") or "see CREDITS_EVAL.md",
        "sourceUrl": info.get("descriptionurl"),
        "photographer": info.get("artist") or "see Commons",
        "frameGroupId": f"ext-{classifier}",
        "multiAnimal": False,
        "ambiguous": False,
        "difficulty": [],
        "scorable": True,
        "note": "Small licensed external pilot photo (single-animal assumption).",
    }


def enrich_existing(images, credits, refs, train_stems):
    # reuse logic simplified from build_eval_gallery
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
        if group == "public":
            m = re.match(r"public/guide_([^_]+)__(.+)\.jpg$", entry["id"])
            slug = m.group(1) if m else None
            stem = m.group(2) if m else Path(entry["id"]).stem
            classifier = SLUG_TO_CLASSIFIER.get(slug) if slug else None
            credit = None
            for k, v in credits.items():
                if stem in k:
                    credit = v
                    break
            display = (
                CLASSIFIER_LABELS.get(classifier)
                if classifier
                else (credit["animal"] if credit else (slug or "Demo").replace("-", " ").title())
            )
            if slug == "home":
                display = "Community tank (demo)"
            entry.update(
                {
                    "displayName": display,
                    "set": "demo_reference",
                    "overlapStatus": "unknown",
                    "supported": classifier is not None,
                    "expectedClassifierId": classifier,
                    "expectedSlug": None if slug == "home" else slug,
                    "source": "wikimedia_commons_care_guide_copy",
                    "license": credit["license"] if credit else "see public/guides/CREDITS.md",
                    "sourceUrl": credit["sourceUrl"] if credit else None,
                    "scorable": False,
                    "note": "Care-guide / demo reference still — not independent formal test data.",
                }
            )
        elif subgroup == "random":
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
                    "note": "Exploratory challenge. Excluded from formal single-label metrics.",
                }
            )
        else:
            stem = Path(entry["id"]).stem.lower()
            overlap = "training_seen" if stem in train_stems else "unknown"
            hit = nearest(path, refs) if path.exists() else None
            if hit and "data/images" in hit[0]:
                overlap = "training_seen"
                entry["overlapMatch"] = {"path": hit[0], "hamming": hit[1]}
            entry.update(
                {
                    "displayName": "Personal tank photo",
                    "set": "held_out" if overlap != "training_seen" else "challenge",
                    "overlapStatus": overlap,
                    "supported": True,
                    "expectedClassifierId": None,
                    "expectedSlug": None,
                    "source": "personal",
                    "license": "owner",
                    "scorable": False,
                    "ambiguous": True,
                    "note": (
                        "Candidate personal photo without verified species label; "
                        "excluded from formal metrics until labeled."
                        if overlap != "training_seen"
                        else "aHash/path overlap with training inventory — not formal held-out."
                    ),
                }
            )
        out.append(entry)
    return out


def main():
    onnx = json.loads(ONNX_META.read_text(encoding="utf-8"))
    credits = parse_credits()
    skip = credits_skip(credits)
    old = json.loads(MANIFEST.read_text(encoding="utf-8"))
    # Prefer original 143 if already enriched larger
    base_images = [i for i in old.get("images", []) if i["id"].startswith("personal/") or i["id"].startswith("public/")]
    if len(base_images) < 100:
        # reload from git? assume personal/public still on disk and reconstruct minimal
        base_images = []
        for p in sorted((GALLERY / "personal").rglob("*.jpg")):
            rel = p.relative_to(GALLERY).as_posix()
            subgroup = "random" if "/random/" in rel else "critters"
            base_images.append(
                {
                    "id": rel,
                    "group": "personal",
                    "subgroup": subgroup,
                    "caption": p.stem,
                    "source_name": p.name,
                }
            )
        for p in sorted((GALLERY / "public").glob("*.jpg")):
            base_images.append(
                {
                    "id": p.relative_to(GALLERY).as_posix(),
                    "group": "public",
                    "subgroup": "",
                    "caption": p.stem,
                    "source_name": p.name,
                }
            )

    print("Removing bad files…")
    for rel in REMOVE:
        path = GALLERY / rel
        if path.exists():
            path.unlink()
            print("  -", rel)

    print("Building reference hashes…")
    refs = build_ref_hashes()
    train_stems = set()
    if DETECT_MANIFEST.exists():
        with DETECT_MANIFEST.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row.get("split") in {"train", "val"}:
                    train_stems.add(Path(row["frame_id"]).stem.lower())

    meta = json.loads(META_PATH.read_text()) if META_PATH.exists() else {}
    # Drop meta for removed
    for rel in REMOVE:
        meta.pop(rel, None)

    # Collect all curated titles for one metadata pass
    want_titles = []
    for titles in CURATED.values():
        want_titles.extend(titles)
    for c in CHALLENGE_CURATED:
        want_titles.append(c["file"])
    # Also titles already referenced in meta with real Commons names
    for info in meta.values():
        t = (info.get("title") or "").removeprefix("File:")
        if t and not t.endswith(".jpg") or True:
            if t and " " in t or t.lower().endswith((".jpg", ".jpeg", ".png", ".JPG")):
                want_titles.append(t)
    want_titles = sorted({t.removeprefix("File:") for t in want_titles if t})
    print(f"Fetching imageinfo for {len(want_titles)} titles…")
    time.sleep(8)
    info_map = batch_imageinfo(want_titles)

    existing_sha = set()
    for p in GALLERY.rglob("*.jpg"):
        existing_sha.add(hashlib.sha1(p.read_bytes()).hexdigest())

    external = []
    credit_lines = [
        "# External pilot & challenge photo credits",
        "",
        "| Set | Class | Local file | Commons | License | Source |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    coverage = {}

    for classifier, titles in CURATED.items():
        class_dir = GALLERY / "external_pilot" / classifier
        class_dir.mkdir(parents=True, exist_ok=True)
        # Keep existing good files
        kept_paths = sorted(class_dir.glob("*.jpg"))
        kept = []
        used = set()
        for path in kept_paths:
            rel = path.relative_to(GALLERY).as_posix()
            info = meta.get(rel) or {}
            title = (info.get("title") or "").removeprefix("File:")
            if title and title in info_map:
                info = {**info, **info_map[title]}
            # Reject if mime was pdf historically
            if str(info.get("title", "")).lower().endswith(".pdf") or "trade list" in str(info.get("title", "")).lower():
                path.unlink(missing_ok=True)
                meta.pop(rel, None)
                continue
            entry = pilot_entry(classifier, rel, info)
            # neon_tetra__02 was multi-animal green neon — keep but mark
            if "neon_tetra__02" in rel:
                entry["multiAnimal"] = True
                entry["ambiguous"] = True
                entry["scorable"] = False
                entry["note"] = "Multi-animal / busy frame — exploratory only, not formal pilot score."
                entry["set"] = "challenge"
                entry["group"] = "challenge"
            external.append(entry)
            kept.append(entry)
            used.add(title.lower())
            credit_lines.append(
                f"| {entry['set']} | {entry['displayName']} | `{rel}` | {info.get('title')} | {info.get('license')} | {info.get('descriptionurl')} |"
            )

        for title in titles:
            if len([e for e in kept if e.get("set") == "external_pilot" or e.get("expectedClassifierId") == classifier]) >= 4:
                break
            if title.lower() in skip or title.lower() in used:
                continue
            info = info_map.get(title)
            if not info or not info.get("url"):
                # try direct FilePath anyway
                try:
                    data = curl_bytes(file_path_url(title))
                except Exception as e:
                    print(f"  miss {classifier}/{title}: {e}")
                    continue
                info = {
                    "title": f"File:{title}",
                    "license": "see Commons file page",
                    "artist": "see Commons",
                    "descriptionurl": f"https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(title.replace(' ', '_'))}",
                }
            else:
                try:
                    data = curl_bytes(info["url"])
                except Exception:
                    try:
                        data = curl_bytes(file_path_url(title))
                    except Exception as e:
                        print(f"  download fail {title}: {e}")
                        continue
            n = len(list(class_dir.glob("*.jpg"))) + 1
            rel = f"external_pilot/{classifier}/{classifier}__{n:02d}.jpg"
            dest = GALLERY / rel
            if not save_jpeg(data, dest):
                print(f"  bad image bytes: {title}")
                continue
            sha = hashlib.sha1(dest.read_bytes()).hexdigest()
            if sha in existing_sha:
                print(f"  dup bytes {rel}")
                dest.unlink(missing_ok=True)
                continue
            hit = nearest(dest, refs, 5)
            if hit and ("data/images" in hit[0] or "public/guides" in hit[0] or "scan-gallery/public" in hit[0]):
                print(f"  near-dup {rel} ↔ {hit[0]} d={hit[1]}")
                dest.unlink(missing_ok=True)
                continue
            entry = pilot_entry(classifier, rel, info)
            external.append(entry)
            kept.append(entry)
            existing_sha.add(sha)
            used.add(title.lower())
            meta[rel] = info
            credit_lines.append(
                f"| external_pilot | {CLASSIFIER_LABELS[classifier]} | `{rel}` | {info.get('title')} | {info.get('license')} | {info.get('descriptionurl')} |"
            )
            print(f"  + {rel}")
            time.sleep(2.0)

        pilot_kept = [e for e in kept if e.get("set") == "external_pilot"]
        coverage[classifier] = {
            "target": "3-5",
            "downloaded": len(pilot_kept),
            "status": "ok" if len(pilot_kept) >= 3 else ("partial" if pilot_kept else "unfilled"),
        }

    # Challenges already on disk + curated fills
    challenges = []
    for path in sorted((GALLERY / "challenge").glob("*.jpg")):
        rel = path.relative_to(GALLERY).as_posix()
        info = meta.get(rel) or {"title": path.name, "license": "see CREDITS_EVAL.md"}
        # map known ids
        known = {c["id"]: c for c in CHALLENGE_CURATED}
        spec = known.get(rel, {
            "displayName": path.stem.replace("_", " ").title(),
            "difficulty": [path.stem.split("_")[0]],
            "supported": False,
            "multiAnimal": "multi" in path.stem,
            "ambiguous": True,
        })
        challenges.append(
            {
                "id": rel,
                "group": "challenge",
                "subgroup": (spec.get("difficulty") or ["other"])[0],
                "caption": spec["displayName"],
                "displayName": spec["displayName"],
                "source_name": Path(info.get("title") or path.name).name,
                "set": "challenge",
                "overlapStatus": "verified_held_out",
                "supported": bool(spec.get("supported")),
                "expectedClassifierId": spec.get("expectedClassifierId"),
                "expectedSlug": spec.get("expectedSlug"),
                "source": "wikimedia_commons",
                "license": info.get("license"),
                "sourceUrl": info.get("descriptionurl"),
                "frameGroupId": path.stem,
                "multiAnimal": bool(spec.get("multiAnimal")),
                "ambiguous": bool(spec.get("ambiguous")),
                "difficulty": list(spec.get("difficulty") or []),
                "scorable": False,
                "note": "Exploratory challenge — excluded from formal single-label metrics.",
            }
        )
        credit_lines.append(
            f"| challenge | {spec['displayName']} | `{rel}` | {info.get('title')} | {info.get('license')} | {info.get('descriptionurl')} |"
        )

    for spec in CHALLENGE_CURATED:
        dest = GALLERY / spec["id"]
        if dest.exists():
            continue
        title = spec["file"]
        info = info_map.get(title) or {
            "title": f"File:{title}",
            "license": "see Commons",
            "descriptionurl": f"https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(title.replace(' ', '_'))}",
        }
        try:
            data = curl_bytes(info.get("url") or file_path_url(title))
        except Exception as e:
            print(f"  challenge miss {spec['id']}: {e}")
            continue
        if not save_jpeg(data, dest):
            continue
        sha = hashlib.sha1(dest.read_bytes()).hexdigest()
        if sha in existing_sha:
            dest.unlink(missing_ok=True)
            continue
        challenges.append(
            {
                "id": spec["id"],
                "group": "challenge",
                "subgroup": (spec.get("difficulty") or ["other"])[0],
                "caption": spec["displayName"],
                "displayName": spec["displayName"],
                "source_name": title,
                "set": "challenge",
                "overlapStatus": "verified_held_out",
                "supported": bool(spec.get("supported")),
                "expectedClassifierId": spec.get("expectedClassifierId"),
                "expectedSlug": spec.get("expectedSlug"),
                "source": "wikimedia_commons",
                "license": info.get("license"),
                "sourceUrl": info.get("descriptionurl"),
                "frameGroupId": Path(spec["id"]).stem,
                "multiAnimal": bool(spec.get("multiAnimal")),
                "ambiguous": bool(spec.get("ambiguous")),
                "difficulty": list(spec.get("difficulty") or []),
                "scorable": False,
                "note": "Exploratory challenge — excluded from formal single-label metrics.",
            }
        )
        meta[spec["id"]] = info
        existing_sha.add(sha)
        credit_lines.append(
            f"| challenge | {spec['displayName']} | `{spec['id']}` | {info.get('title')} | {info.get('license')} | {info.get('descriptionurl')} |"
        )
        print(f"  + {spec['id']}")
        time.sleep(2.0)

    # Move multi-animal pilot entries already tagged challenge out of external list uniqueness
    external_only = [e for e in external if e.get("set") == "external_pilot"]
    challenge_from_pilot = [e for e in external if e.get("set") == "challenge"]
    challenges = challenges + challenge_from_pilot

    enriched = enrich_existing(base_images, credits, refs, train_stems)
    all_images = enriched + external_only + challenges

    META_PATH.parent.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    EVAL_CREDITS.write_text("\n".join(credit_lines) + "\n", encoding="utf-8")

    overlap_report = {
        "generatedAt": time.strftime("%Y-%m-%d"),
        "referenceHashCount": len(refs),
        "countsBySet": dict(Counter(i.get("set") for i in all_images)),
        "countsByOverlap": dict(Counter(i.get("overlapStatus") for i in all_images)),
        "externalPilotCoverage": coverage,
        "supportedClasses": onnx["classes"],
        "notes": [
            "Personal photos without verified labels are not scorable.",
            "Demo/reference care-guide copies are never formal test data.",
            "Challenge and training_seen/unknown images excluded from formal metrics.",
            "Do not claim the whole gallery is unused for training; use overlapStatus.",
            "Bad Commons search hits (icons, PDFs, wrong taxa) were removed after visual review.",
        ],
        "trainingSeenIds": [i["id"] for i in all_images if i.get("overlapStatus") == "training_seen"],
    }
    OVERLAP_OUT.write_text(json.dumps(overlap_report, indent=2), encoding="utf-8")

    manifest = {
        "version": 3,
        "note": (
            "Scan evaluation gallery. Sets: held_out (candidate personal), external_pilot (licensed Commons pilot), "
            "challenge (exploratory), demo_reference (care-guide stills). Independence is per-image via overlapStatus."
        ),
        "supportedClasses": onnx["classes"],
        "labels": onnx.get("labels"),
        "slugs": onnx.get("slugs"),
        "externalPilotCoverage": coverage,
        "images": all_images,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {MANIFEST} n={len(all_images)}")
    print("Coverage", coverage)
    print("Sets", overlap_report["countsBySet"])


if __name__ == "__main__":
    main()
