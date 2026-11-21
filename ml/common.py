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
SITE_JSON = REPO_DIR / "src" / "data" / "labResults.json"

SEED = 42
IMG_SIZE = 128  # every image is resized to IMG_SIZE x IMG_SIZE before HOG
IMAGE_EXTS = {".jpg", ".jpeg", ".png"}

# Phase-1 classes (frog vs shrimp). Labels come from filename prefixes.
CLASSES = ("adf", "neo")
CLASS_LABELS = {"adf": "African dwarf frog", "neo": "Neocaridina shrimp"}

DEFAULT_HOG = {"orientations": 9, "pixels_per_cell": 8, "cells_per_block": 2}


def label_for(filename: str) -> str | None:
    """Return the class for a HA1 image filename, or None if it is not used."""
    name = filename.lower()
    if name.startswith(("own_frog", "frog_inat")):
        return "adf"
    if name.startswith(("own_shrimp", "neo_inat", "rf_neo")):
        return "neo"
    return None


def source_for(filename: str) -> str:
    name = filename.lower()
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


def read_manifest() -> list[dict]:
    if not MANIFEST.exists():
        raise SystemExit("No manifest found. Run `python ml/prepare_dataset.py` first.")
    with MANIFEST.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def rows_for(rows: list[dict], split: str) -> list[dict]:
    return [r for r in rows if r["split"] == split]
