# External datasets (gitignored payloads)

Large Roboflow exports live here and are **not** committed.

## Ikan Hias v2 (COCO)

- Universe: https://universe.roboflow.com/aquarium-ikan-hias/ikan-hias  
- Version: **2** (1046 images, stretch 640×640, no augmentations)  
- License (Universe page): **CC BY 4.0**  
- Place extract at: `data/external/ikan-hias/v2/`

```bash
# Automated (free Roboflow account API key):
export ROBOFLOW_API_KEY=...
python ml/fetch_ikan_hias.py

# Or manual ZIP from Universe → Dataset v2 → Download → COCO:
python ml/fetch_ikan_hias.py --zip ~/Downloads/ikan-hias-v2.coco.zip

python ml/ingest_ikan_hias.py
python ml/prepare_detection_dataset.py
```

Kept classes: Ikan Guppi → `guppy`, Ikan Neon Tatra → `neon_tetra`, Ikan Platy → `platy`.  
Excluded: generic `Ikan`, `Ikan Angelfish`.
