"""Shared paths, labels, and feature code for the Tannins ML pipeline.

Images are read from data/images/ inside this repo (built by make_data.py).
Override with the TANNINS_IMAGES_DIR environment variable.
"""

from __future__ import annotations

import csv
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from skimage.feature import hog

ML_DIR = Path(__file__).resolve().parent
REPO_DIR = ML_DIR.parent

IMAGES_DIR = Path(os.environ.get("TANNINS_IMAGES_DIR", REPO_DIR / "data" / "images"))

SPLITS_DIR = ML_DIR / "splits"
RESULTS_DIR = ML_DIR / "results"
FIGURES_DIR = ML_DIR / "figures"
MODELS_DIR = ML_DIR / "models"  # gitignored
MANIFEST = SPLITS_DIR / "manifest.csv"
DETECT_MANIFEST = SPLITS_DIR / "detect_manifest.csv"
DETECT_CROPS_DIR = Path(os.environ.get("TANNINS_DETECT_CROPS_DIR", REPO_DIR / "data" / "detect_crops"))
SITE_JSON = REPO_DIR / "src" / "data" / "labResults.json"
LABELS_BOXES = ML_DIR / "labels" / "boxes.json"
PARTNER_ANN = ML_DIR / "labels" / "partner_annotations.json"
PARTNER_RAW_DIR = REPO_DIR / "data" / "partner_raw"

SEED = 42
IMG_SIZE = 128  # every image is resized to IMG_SIZE x IMG_SIZE before HOG
IMAGE_EXTS = {".jpg", ".jpeg", ".png"}

# Phase-1 binary classes (frog vs shrimp). Still used by the current HOG/CNN scripts.
CLASSES = ("adf", "neo")
CLASS_LABELS = {"adf": "African dwarf frog", "neo": "Neocaridina shrimp"}

# Multi-class taxonomy (Adelina + shrimp). See src/data/labelClasses.json.
LABEL_CLASSES_PATH = REPO_DIR / "src" / "data" / "labelClasses.json"
_LABEL_CLASSES_CACHE: dict | None = None

DEFAULT_HOG = {"orientations": 9, "pixels_per_cell": 8, "cells_per_block": 2}


def load_label_classes() -> dict:
    global _LABEL_CLASSES_CACHE
    if _LABEL_CLASSES_CACHE is None:
        import json

        _LABEL_CLASSES_CACHE = json.loads(LABEL_CLASSES_PATH.read_text(encoding="utf-8"))
    return _LABEL_CLASSES_CACHE


def taxonomy_id_for(filename: str) -> str | None:
    """Return the preserved taxonomy id (e.g. dumbo_guppy, african_dwarf_frog)."""
    name = filename.lower()
    if name.startswith(("own_frog", "frog_inat")):
        return "african_dwarf_frog"
    if name.startswith(("own_shrimp", "neo_inat", "rf_neo")):
        return "neocaridina"
    if name.startswith("adelina_"):
        # adelina_<class>_<rest>.jpg — class may itself contain underscores
        rest = filename[len("adelina_") :]
        known = {c["id"] for c in load_label_classes()["classes"] if c["id"] != "no_fish"}
        # longest match first so male_guppy wins over hypothetical male_
        for cid in sorted(known, key=len, reverse=True):
            if rest.lower().startswith(cid.lower() + "_") or rest.lower().startswith(cid.lower() + "."):
                return cid
            if rest.lower() == cid.lower() or Path(rest).stem.lower() == cid.lower():
                return cid
    return None


def classifier_id_for_taxonomy(tid: str | None) -> str | None:
    """Map a taxonomy id through classifierId (dumbo_guppy → male_guppy)."""
    if not tid:
        return None
    for c in load_label_classes()["classes"]:
        if c["id"] == tid:
            return c.get("classifierId") or tid
    return tid


def classifier_id_for(filename: str) -> str | None:
    """Taxonomy id after merge map (dumbo_guppy → male_guppy)."""
    return classifier_id_for_taxonomy(taxonomy_id_for(filename))


def label_for(filename: str) -> str | None:
    """Phase-1 binary label (adf/neo), or None if the file is not in that task."""
    tid = taxonomy_id_for(filename)
    if tid == "african_dwarf_frog":
        return "adf"
    if tid == "neocaridina":
        return "neo"
    return None


def source_for(filename: str) -> str:
    name = filename.lower()
    if name.startswith("adelina_"):
        return "partner"
    if name.startswith("own_"):
        return "personal"
    if name.startswith("rf_"):
        return "roboflow"
    return "inaturalist"


def load_image(path: Path) -> Image.Image:
    """Open an image, apply EXIF rotation (phone photos), and return RGB."""
    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img)
        return img.convert("RGB")


def hog_vector(
    path: Path,
    orientations: int = DEFAULT_HOG["orientations"],
    pixels_per_cell: int = DEFAULT_HOG["pixels_per_cell"],
    cells_per_block: int = DEFAULT_HOG["cells_per_block"],
) -> np.ndarray:
    gray = load_image(path).convert("L").resize((IMG_SIZE, IMG_SIZE), Image.Resampling.BILINEAR)
    arr = np.asarray(gray, dtype=np.float32) / 255.0
    return hog(
        arr,
        orientations=orientations,
        pixels_per_cell=(pixels_per_cell, pixels_per_cell),
        cells_per_block=(cells_per_block, cells_per_block),
    )


def read_manifest(path: Path | None = None) -> list[dict]:
    manifest = path or MANIFEST
    if not manifest.exists():
        raise SystemExit(f"No manifest found at {manifest}. Run the matching prepare_* script first.")
    with manifest.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def rows_for(rows: list[dict], split: str) -> list[dict]:
    return [r for r in rows if r["split"] == split]


def hog_vector_from_image(
    img: Image.Image,
    orientations: int = DEFAULT_HOG["orientations"],
    pixels_per_cell: int = DEFAULT_HOG["pixels_per_cell"],
    cells_per_block: int = DEFAULT_HOG["cells_per_block"],
) -> np.ndarray:
    gray = img.convert("L").resize((IMG_SIZE, IMG_SIZE), Image.Resampling.BILINEAR)
    arr = np.asarray(gray, dtype=np.float32) / 255.0
    return hog(
        arr,
        orientations=orientations,
        pixels_per_cell=(pixels_per_cell, pixels_per_cell),
        cells_per_block=(cells_per_block, cells_per_block),
    )
