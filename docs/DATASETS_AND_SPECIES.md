# Datasets & species coverage

Living tracker for training data sources and which care-guide animals are actually in the model head.
Update when imports or taxonomy change. Product decisions stay in `docs/PRODUCT.md`.

**Local raw status (this machine, 2026-12-08):** `data/external/ikan-hias/`, `aquariumai/`, and `aquaai-fresh-water/` are **missing** until fetch/ZIP completes. Inventory crops + annotation JSON for those three are in-repo. YOLO needs the raw COCO frames; crop CNN/HOG do not.

**Active retrain plan:** Phase‑2 **CNN** + **HOG** on current detect_manifest (parallel chats). **YOLO** expand to Ikan/AquariumAI/AquaAI frames after raw lands — exclude AquaAI ADF. Do not run YOLO on the same laptop CPU while CNN/HOG train.

---

## In use (ingested)

| Dataset | Universe / source | Status | What we keep | Inventory prefix | Raw path (gitignored) | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Owner boxes | personal + iNat + rf neo | In detect_manifest | ADF, neo, some guppies | `own_*`, `frog_inat*`, `neo_inat*`, `rf_neo_*` | `data/images/` (resized) | Phase‑1 + boxes |
| Partner fish-detect | Adelina | In detect_manifest | Multi-species fish + boxes | `adelina_*` | `data/partner_raw/` | Annotations committed |
| **Ikan Hias v2** | [ikan-hias](https://universe.roboflow.com/aquarium-ikan-hias/ikan-hias) | Crops+ann in repo; **raw missing locally** | guppy, neon_tetra, platy | `rf_ikan_*` | `data/external/ikan-hias/` | Exclude generic Ikan / Angelfish |
| **AquariumAI v2** | [aquariumai](https://universe.roboflow.com/aquariumai/aquariumai) | Crops+ann in repo; **raw missing locally** | ADF, betta, guppy | `rf_aquariumai_*` | `data/external/aquariumai/` | Exclude plants/snails/objects |
| **AquaAI Fresh Water v1** | [aquaai_fresh_water](https://universe.roboflow.com/aqua-phjzv/aquaai_fresh_water-sapes) | Crops+ann in repo; **raw missing locally** | betta, guppy, endler, neon, platy, zebra, kuhli, CPD, neo (+ ADF inventory only) | `rf_aquaai_*` | `data/external/aquaai-fresh-water/` | **AquaAI ADF held out of detect_manifest** (Xenopus mix). Never map Xenopus→ADF |

Fetch helpers: `ml/fetch_ikan_hias.py`, `ml/fetch_aquariumai.py`, `ml/fetch_aquaai_fresh_water.py` (`ROBOFLOW_API_KEY` or `--zip`).

Detect crop counts (current `detect_manifest.csv`): **5286 crops / 2233 frames** (AquaAI ADF excluded).

---

## Candidate / not ingested

Linked in partner batch or wishlist — **not** in Tannins training yet.

| Dataset | Universe | License (page) | Classes (Universe) | Fit for Tannins? |
| --- | --- | --- | --- | --- |
| **EDISON Fish** | [edison-vnlss/fish-wmles](https://universe.roboflow.com/edison-vnlss/fish-wmles) | Public Domain | Altum angelfish, black molly, guppy morphs, black skirt tetra, blue gourami, clownfish, pygmy cory, platy, veil-tail betta, zebra danio, + tilapia/tuna | Partial overlap (betta, guppy, platy, danio, molly). Molly not a Scan class yet. Saltwater / food-fish noise. |
| **Fish ID Testing** | [classification-llepq/fish-id-testing](https://universe.roboflow.com/classification-llepq/fish-id-testing) | (check page) | Angelfish, blue tang, butterflyfish, catfish, goldfish, gourami, lionfish, neon tetra, clown, damselfish, yellow tang, zebrafish | Mostly **marine / non-Scan**. Neon tetra + goldfish + zebrafish only weak overlaps. Low priority. |

Do not download these for YOLO until we decide an ingest map.

---

## Species: training vs care guide only

Canonical taxonomy: `src/data/labelClasses.json`. Care pages: `src/data/content.js`.

### In training head (`classifierId` → detect_manifest)

| Care slug | classifierId | ~crops in manifest | Notes |
| --- | --- | ---: | --- |
| african-dwarf-frog | african_dwarf_frog | 271 | No AquaAI ADF in manifest |
| betta | betta | 340 | |
| celestial-pearl-danio | celestial_pearl_danio | 150 | From AquaAI FW |
| danio | zebra_danio | 229 | |
| endler-guppy | endler_guppy | 12 | Still thin |
| golden-tetra | golden_tetra | 12 | Still thin; not in AquaAI map |
| guppy | guppy | 1009 | Shared male/female/dumbo/unsexed |
| kuhli-loach | kuhli_loach | 148 | |
| neocaridina | neocaridina | 1122 | |
| neon-tetra | neon_tetra | 1212 | |
| platy | platy | 781 | |

### Care guide on site, **not** in training / Scan head

| Care slug | Why |
| --- | --- |
| goldfish | Guide only |
| panda-cory | Guide only |
| chili-rasbora | Guide only |
| bristlenose | Guide only |
| molly | Guide only (EDISON has molly if we ever import) |
| microfauna pages | Not Scan species |

### Wishlist / deferred (taxonomy note, not trained)

ghost shrimp, pinocchio shrimp — see `deferredSpecies` in `labelClasses.json`.

---

## Fetch checklist (raw for YOLO)

```bash
# Needs ROBOFLOW_API_KEY in the environment, or a manual Universe COCO ZIP each:

python ml/fetch_ikan_hias.py
# or: python ml/fetch_ikan_hias.py --zip path\to\ikan-hias-v2.coco.zip

python ml/fetch_aquariumai.py --version 2
# or: python ml/fetch_aquariumai.py --version 2 --zip path\to\aquariumai.v2.coco.zip

python ml/fetch_aquaai_fresh_water.py --version 1
# or: python ml/fetch_aquaai_fresh_water.py --version 1 --zip path\to\aquaai.v1.coco.zip
```

After raw lands, YOLO export must still **exclude AquaAI ADF**.
