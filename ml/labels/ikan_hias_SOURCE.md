# Ikan Hias dataset provenance

- **Project:** [Ikan Hias](https://universe.roboflow.com/aquarium-ikan-hias/ikan-hias) (Aquarium Ikan Hias)
- **Version used:** **2** (2024-11-25, 1046 images, stretch 640×640, **no augmentations**)
- **Export format:** COCO JSON
- **License:** CC BY 4.0 (Universe page, 2026-12-07)
- **Citation:** see Roboflow Universe BibTeX on the project page (`ikan-hias_dataset`)

## Class map (Tannins)

| Roboflow class | Taxonomy id | classifierId | Notes |
| --- | --- | --- | --- |
| Ikan Guppi | `guppy` | `guppy` | Unsexed; do not invent male/female |
| Ikan Neon Tatra | `neon_tetra` | `neon_tetra` | |
| Ikan Platy | `platy` | `platy` | |
| Ikan | — | — | **Excluded** (generic) |
| Ikan Angelfish | — | — | **Excluded** (unsupported) |

## Local paths

```bash
export ROBOFLOW_API_KEY=...   # free Universe download key
python ml/fetch_ikan_hias.py  # → data/external/ikan-hias/v2/ (gitignored)
# or: python ml/fetch_ikan_hias.py --zip ~/Downloads/<coco>.zip

python ml/ingest_ikan_hias.py              # → ml/labels/ikan_hias_annotations.json + data/images/rf_ikan_*
python ml/prepare_detection_dataset.py     # freezes prior owner/partner frame splits
```

Raw images stay under `data/external/` (gitignored). Annotations JSON is committed after a successful ingest.
