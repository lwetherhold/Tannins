# AquaAI Fresh Water dataset provenance

- **Project:** [AquaAI_fresh_water](https://universe.roboflow.com/aqua-phjzv/aquaai_fresh_water-sapes)
- **Version used:** **1** (prefer v1 — no augmentations)
- **Export format:** COCO JSON
- **Download / selective extract files:** 1078 image files; **1063** distinct original stems
- **License:** CC BY 4.0 (verify before redistributing; see `data/external/aquaai-fresh-water/SOURCE.txt`)
- **Citation:** Roboflow Universe BibTeX (`aquaai_fresh_water-sapes_dataset`)

## Class map (Tannins)

| Roboflow class | Taxonomy id | classifierId | Notes |
| --- | --- | --- | --- |
| African Dwarf Frog Hymenochirus spp | `african_dwarf_frog` | `african_dwarf_frog` | **Exclude** Xenopus / clawed frog |
| Siamese Fighting Fish … Betta splendens (×2 labels) | `betta` | `betta` | Not B. albimarginata |
| poecilia reticulata | `guppy` | `guppy` | Unsexed; Endlers separate |
| Endlers Guppy Poecilia wingei | `endler_guppy` | `endler_guppy` | Keep separate |
| Neon Tetra_ Paracheirodon innesi | `neon_tetra` | `neon_tetra` | Not cardinal/green neon |
| Platy - Xiphophorus maculatus | `platy` | `platy` | Not variatus |
| Danio rerio / Zebra Danio-Danio rerio | `zebra_danio` | `zebra_danio` | |
| pangio kuhlii | `kuhli_loach` | `kuhli_loach` | Not P. oblonga |
| Danio margaritatus | `celestial_pearl_danio` | `celestial_pearl_danio` | |
| Neocaridina davidi (+ Rili / yellow fire) | `neocaridina` | `neocaridina` | Not Caridina/Amano |
| African Clawed Frog - Xenopus laevis | — | — | **Excluded** |
| golden tetra | — | — | **Unresolved** — no clear class |

## Import results (v1 COCO)

| Kept class | Export images (≥1 kept box) | Original groups | Usable crops |
| --- | ---: | ---: | ---: |
| african_dwarf_frog | 98 | 98 | 127 |
| betta | 197 | 182 | 243 |
| celestial_pearl_danio | 87 | 87 | 150 |
| endler_guppy | 1 | 1 | 1 |
| guppy | 91 | 91 | 135 |
| kuhli_loach | 97 | 97 | 136 |
| neocaridina | 233 | 233 | 316 |
| neon_tetra | 86 | 86 | 96 |
| platy | 60 | 60 | 117 |
| zebra_danio | 128 | 128 | 214 |
| **Total** | **1078** frames | **1063** groups | **1535** |

Xenopus/clawed **class** boxes on kept frames: 0 (Xenopus never mapped).
Near-duplicate aHash hits vs existing `data/images/`: 40
Detect-manifest excludes: all AquaAI ADF frames (**98** groups) — spot-check found Xenopus lookalikes inside the source “Hymenochirus” class; plus **1** betta original_group near-dup vs reserved Scan pilot. See `aquaai_fresh_water_exclude_frames.json`.
Ambiguous report: `ml/labels/aquaai_fresh_water_ambiguous.json`

### Detect contribution (after excludes)

| Class in detect from this source | Notes |
| --- | --- |
| betta, guppy, endler_guppy, neon_tetra, platy, zebra_danio, kuhli_loach, celestial_pearl_danio, neocaridina | Included |
| african_dwarf_frog | Inventory only; **held out** of `detect_manifest` until manual review |

## How teammates get the raw images

Raw COCO frames are **gitignored** under `data/external/aquaai-fresh-water/`. Resized inventory crops `data/images/rf_aquaai_*` and box JSON `ml/labels/aquaai_fresh_water_annotations.json` are committed when size allows.

```bash
# Free Roboflow account → Universe → AquaAI_fresh_water → Dataset v1 → Download → COCO
# Or set ROBOFLOW_API_KEY (never commit keys / signed URLs)
python ml/fetch_aquaai_fresh_water.py --version 1
# or: python ml/fetch_aquaai_fresh_water.py --version 1 --zip /path/to/coco.zip

python ml/ingest_aquaai_fresh_water.py
python ml/audit_aquaai_fresh_water_near_dups.py
python ml/prepare_detection_dataset.py
```
