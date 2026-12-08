# Data

Dataset + species coverage tracker (ingested vs candidate, trained vs guide-only): [`docs/DATASETS_AND_SPECIES.md`](../docs/DATASETS_AND_SPECIES.md).

`images/` holds 302 resized JPEG copies (longest side 384 px) for the phase-1 frog vs shrimp task.
Labels come from filename prefixes. Full per-file origins are in `SOURCES.md`.

`incoming/` is the species-level drop zone for new photos. See [`incoming/README.md`](incoming/README.md).
Partner crops from Adelina’s [fish-detect](https://github.com/Adelina805/fish-detect) are ingested into `images/`
as `adelina_<class>_*.jpg` (312 crops). Original box annotations: `ml/labels/partner_annotations.json`.
Raw partner frames sync to `partner_raw/` (gitignored). Taxonomy: `src/data/labelClasses.json`
(common guppies → shared `classifierId` `guppy`; Endlers stay separate).

| Prefix | Class | Count | Origin |
| --- | --- | --- | --- |
| `own_frog_*` | African dwarf frog | 85 | Project owner's own photos |
| `own_shrimp_*` | Neocaridina shrimp | 147 | Project owner's own photos |
| `frog_inat*` | African dwarf frog | 18 | iNaturalist observations |
| `neo_inat*` | Neocaridina shrimp | 27 | iNaturalist observations |
| `rf_neo_*` | Neocaridina shrimp | 25 | Roboflow Universe, "Dwarf-Shrimp Detection Dataset" |
| `rf_ikan_*` | guppy / neon_tetra / platy | see ingest | Roboflow Universe, [Ikan Hias](https://universe.roboflow.com/aquarium-ikan-hias/ikan-hias) **v2** |
| `rf_aquariumai_*` | african_dwarf_frog / betta / guppy | see ingest | Roboflow Universe, [AquariumAI](https://universe.roboflow.com/aquariumai/aquariumai) **v2** |
| `rf_aquaai_*` | ADF / betta / guppy / endler / neon / platy / zebra / kuhli / CPD / neo | see ingest | Roboflow Universe, [AquaAI Fresh Water](https://universe.roboflow.com/aqua-phjzv/aquaai_fresh_water-sapes) **v1** (selective) |

Ikan Hias raw COCO export lives in `external/ikan-hias/` (gitignored). Reproduce with:

```bash
python ml/fetch_ikan_hias.py   # needs ROBOFLOW_API_KEY, or --zip path
python ml/ingest_ikan_hias.py
python ml/prepare_detection_dataset.py
```

Annotations: `ml/labels/ikan_hias_annotations.json`. Excludes generic `Ikan` and `Ikan Angelfish`.

AquariumAI raw COCO lives in `external/aquariumai/` (gitignored). Reproduce with:

```bash
python ml/fetch_aquariumai.py --version 2   # or --zip path
python ml/ingest_aquariumai.py
python ml/audit_aquariumai_near_dups.py
python ml/prepare_detection_dataset.py
```

Annotations: `ml/labels/aquariumai_annotations.json`. Keeps ADF / betta / guppy; excludes plants, snails, objects.

AquaAI Fresh Water raw COCO lives in `external/aquaai-fresh-water/` (gitignored). Prefer **v1** (no augs). Reproduce with:

```bash
python ml/fetch_aquaai_fresh_water.py --version 1   # needs ROBOFLOW_API_KEY, or --zip path; selective extract by default
python ml/ingest_aquaai_fresh_water.py
python ml/audit_aquaai_fresh_water_near_dups.py
python ml/prepare_detection_dataset.py
```

Annotations: `ml/labels/aquaai_fresh_water_annotations.json`. Maps taxonomy matches only; **excludes Xenopus/clawed frog** from ADF.

## Before making this repository public

- **Own photos:** fine to share if you are comfortable with it. Check that no people or faces appear in the background.
- **iNaturalist:** photos carry per-observer licenses (some are non-commercial or require attribution). Verify each
  observation's license and credit the observers before redistributing the images.
- **Roboflow:** dwarf-shrimp, **Ikan Hias**, **AquariumAI**, and **AquaAI Fresh Water** show CC BY 4.0 on Universe but still verify
  before redistributing, or remove `rf_neo_*` / `rf_ikan_*` / `rf_aquariumai_*` / `rf_aquaai_*` (and skip external downloads).
- The website publishes thumbnails of a few **own** photos only (`public/examples/`). Public photos are not shown.

The original, full-size photos are not in this repository. `ml/make_data.py` rebuilds `images/` from them.

## Drive “Frogs & Shrimp” folder vs training (2026-12-07)

Perceptual aHash of the local Drive dump against HA1 + `data/images` frog/shrimp-related files:

| Drive folder | Total | Matched training | Unmatched |
| --- | ---: | ---: | ---: |
| Frog Pictures | 349 | **89** | 260 |
| Shrimp Pictures | 148 | **146** | 2 |

Matched shrimp map almost entirely to `own_shrimp_*`. Matched frogs map mostly to `own_frog_*`. The unmatched frog HEICs/JPGs were not used in Phase‑1 training.
