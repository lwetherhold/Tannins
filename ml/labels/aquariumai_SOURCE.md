# AquariumAI dataset provenance

- **Project:** [AquariumAI](https://universe.roboflow.com/aquariumai/aquariumai)
- **Version used:** **2**
- **Export format:** COCO JSON
- **Download files:** 249 image files; **83** distinct original stems (strip `.rf.<hash>`)
- **Project page sources:** 252 across all classes (not ADF-only); v8-style exports may be 3× augmented
- **License:** verify on Universe before redistributing (see `data/external/aquariumai/SOURCE.txt`)
- **Citation:** Roboflow Universe BibTeX (`aquariumai_dataset`)

## Class map (Tannins)

| Roboflow class | Taxonomy id | classifierId | Notes |
| --- | --- | --- | --- |
| african dwarf frog | `african_dwarf_frog` | `african_dwarf_frog` | Prioritize; spot-check vs clawed frogs |
| betta | `betta` | `betta` | |
| guppy | `guppy` | `guppy` | Unsexed; Endlers separate; only if present in COCO |
| plants / snails / objects / Xenopus | — | — | **Excluded** |

## Import results (v2 COCO)

| Kept class | Export images (≥1 kept box) | Original groups | Usable crops |
| --- | ---: | ---: | ---: |
| african_dwarf_frog | 72 | 24 | 75 |
| betta | 66 | 22 | 75 |
| guppy | 111 | 37 | 441 |
| **Total** | **201** frames | **67** groups | **591** |

Excluded boxes: {'anubias bartius': 129, 'java fern': 90, 'java moss': 99, 'mystery snail': 150, 'nerite snail': 9}
Near-duplicate aHash hits vs existing `data/images/`: 16
COCO categories seen: ['african dwarf frog', 'anubias bartius', 'betta', 'guppy', 'java fern', 'java moss', 'mystery snail', 'nerite snail', 'objects']

## How teammates get the raw images

Raw COCO frames are **gitignored** under `data/external/aquariumai/`. Resized inventory crops `data/images/rf_aquariumai_*` and box JSON `ml/labels/aquariumai_annotations.json` are committed when size allows.

```bash
# Free Roboflow account → Universe → AquariumAI → chosen Dataset version → Download → COCO
# Or set ROBOFLOW_API_KEY for the automated fetch (never commit keys / signed URLs)
python ml/fetch_aquariumai.py --version 2
# or: python ml/fetch_aquariumai.py --version 2 --zip /path/to/coco.zip

python ml/ingest_aquariumai.py
python ml/prepare_detection_dataset.py
```

## Training status

**Pending teammate retrain.** Published `detect_*_train.json` on this branch remain post-Ikan until HOG/CNN/ONNX are rerun on this manifest.
