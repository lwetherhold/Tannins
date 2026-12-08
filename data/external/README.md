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
