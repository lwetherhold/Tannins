# External datasets (gitignored payloads)

Large Roboflow exports live here and are **not** committed. Do not commit signed download URLs or API keys.

## Ikan Hias v2 (COCO)

- Universe: https://universe.roboflow.com/aquarium-ikan-hias/ikan-hias  
- Version: **2** (1046 images; train/valid/test 732/209/105; stretch 640×640; no augmentations)  
- License: **CC BY 4.0**  
- Place ZIP or extract under: `data/external/ikan-hias/` (see `ml/labels/ikan_hias_SOURCE.md`)

```bash
# Automated (free Roboflow API key — env only, never commit):
export ROBOFLOW_API_KEY=...
python ml/fetch_ikan_hias.py

# Or manual ZIP from Universe → Dataset v2 → Download → COCO:
python ml/fetch_ikan_hias.py --zip ~/Downloads/ikan-hias-v2.coco.zip

python ml/ingest_ikan_hias.py
python ml/prepare_detection_dataset.py
```

Kept: Ikan Guppi → `guppy`, Ikan Neon Tatra → `neon_tetra`, Ikan Platy → `platy`.  
Excluded: generic `Ikan`, `Ikan Angelfish`, and junk labels `-` / `w`.

Teammates who only need training crops can use committed `data/images/rf_ikan_*` + `ml/labels/ikan_hias_annotations.json` without the raw ZIP; re-download raw frames when re-cropping from boxes.

## AquariumAI v2 (COCO)

- Universe: https://universe.roboflow.com/aquariumai/aquariumai  
- Version used: **2** (`AquariumAI-Dataset-2`; **249** export files ≈ **83** distinct originals after stripping `.rf.<hash>`; project page lists **252** sources across all classes — not ADF-only; v8 is 756≈3×252 augmented)  
- License: **CC BY 4.0**  
- Place ZIP or extract under: `data/external/aquariumai/` (see `ml/labels/aquariumai_SOURCE.md`)

```bash
export ROBOFLOW_API_KEY=...   # optional; never commit
python ml/fetch_aquariumai.py --version 2
# or: python ml/fetch_aquariumai.py --version 2 --zip ~/Downloads/AquariumAI.v2-aquariumai-dataset-2.coco.zip

python ml/ingest_aquariumai.py
python ml/audit_aquariumai_near_dups.py
python ml/prepare_detection_dataset.py
# Training / ONNX export: teammate-owned — see PR body
```

Kept: `african dwarf frog` → `african_dwarf_frog`, `betta` → `betta`, `guppy` → `guppy` (shared `classifierId`; Endlers separate).  
Excluded: plants, snails, `objects`, and any non-map / Xenopus labels.  
Inventory crops: `data/images/rf_aquariumai_*`; annotations: `ml/labels/aquariumai_annotations.json`.

## AquaAI Fresh Water v1 (COCO)

- Universe: https://universe.roboflow.com/aqua-phjzv/aquaai_fresh_water-sapes  
- Version preferred: **1** (77,296 images; stretch 640×640; **no augmentations**)  
- License: **CC BY 4.0**  
- Place ZIP or selective extract under: `data/external/aquaai-fresh-water/` (see `ml/labels/aquaai_fresh_water_SOURCE.md`)

```bash
export ROBOFLOW_API_KEY=...   # optional; never commit
python ml/fetch_aquaai_fresh_water.py --version 1
# or: python ml/fetch_aquaai_fresh_water.py --version 1 --zip ~/Downloads/AquaAI_fresh_water.v1*.coco.zip

python ml/ingest_aquaai_fresh_water.py
python ml/audit_aquaai_fresh_water_near_dups.py
python ml/prepare_detection_dataset.py
# Training / ONNX export: out of scope for this import
```

Default fetch does a **selective extract** (only frames with taxonomy-mapped classes). Do **not** commit the full ~77k ZIP.  
Kept: ADF (*Hymenochirus*), Betta splendens, guppy (*P. reticulata*), Endler, neon tetra, platy (*X. maculatus*), zebra danio, kuhli, CPD (*D. margaritatus*), Neocaridina davidi*.  
**Excluded:** African Clawed Frog / Xenopus → never ADF.  
Inventory crops: `data/images/rf_aquaai_*`; annotations: `ml/labels/aquaai_fresh_water_annotations.json`.
