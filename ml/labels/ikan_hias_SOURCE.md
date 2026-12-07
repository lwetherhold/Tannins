# Ikan Hias dataset provenance

- **Project:** [Ikan Hias](https://universe.roboflow.com/aquarium-ikan-hias/ikan-hias) (Aquarium Ikan Hias)
- **Version used:** **2** (2024-11-25; **1046** images; train/valid/test **732 / 209 / 105**; stretch 640×640; **no augmentations**)
- **Export format:** COCO JSON
- **License:** CC BY 4.0 (Universe page, verified 2026-12-07)
- **Citation:** Roboflow Universe BibTeX on the project page (`ikan-hias_dataset`)

## Class map (Tannins)

| Roboflow class | Taxonomy id | classifierId | Notes |
| --- | --- | --- | --- |
| Ikan Guppi | `guppy` | `guppy` | Unsexed; do not invent male/female |
| Ikan Neon Tatra | `neon_tetra` | `neon_tetra` | |
| Ikan Platy | `platy` | `platy` | |
| Ikan | — | — | **Excluded** (generic) |
| Ikan Angelfish | — | — | **Excluded** (unsupported) |
| `-`, `w` | — | — | **Excluded** (junk labels in export) |

## Import results (v2 COCO)

| Kept class | Original images (≥1 kept box) | Usable crops |
| --- | ---: | ---: |
| guppy | 218 | 280 |
| neon_tetra | 600 | 1103 |
| platy | 386 | 651 |
| **Total** | **640 frames** (multi-label frames counted per taxonomy above) | **2034** |

Excluded boxes: Ikan Angelfish 1853, Ikan 39, `w` 3, `-` 1.  
Near-duplicate aHash hits vs existing `data/images/`: 21 (reported; crops kept; frame-grouped splits).

## How teammates get the raw images

Raw COCO frames are **gitignored** under `data/external/ikan-hias/`. Resized inventory crops `data/images/rf_ikan_*` and box JSON `ml/labels/ikan_hias_annotations.json` are committed when size allows.

```bash
# Free Roboflow account → Universe → Ikan Hias → Dataset v2 → Download → COCO
# Or set ROBOFLOW_API_KEY for the automated fetch (never commit keys / signed URLs)
python ml/fetch_ikan_hias.py
# or: python ml/fetch_ikan_hias.py --zip /path/to/coco.zip

python ml/ingest_ikan_hias.py
python ml/prepare_detection_dataset.py
```

Owner/partner detect rows and splits are preserved; Ikan frames are appended with seed-42 stratified splits.
