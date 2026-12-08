# Tannins — saved for later

Checkbox backlog. **Product decisions and clarifications:** see [`docs/PRODUCT.md`](docs/PRODUCT.md) (source of truth).  
Course deliverables: [`docs/class_project_instructions.md`](docs/class_project_instructions.md).

**Doc sync rule:** when something ships or a product decision lands, update `PRODUCT.md` → this file → `README.md` (one-liner) → `ai_tool_log.md` (dated note) → `docs/DATASETS_AND_SPECIES.md` if data/species coverage changed — **same turn**, don’t wait to be asked. Skip rewriting check-in.

## Hosting and repo

- [x] Create the GitHub remote for this folder and push `main` (`lwetherhold/Tannins`).
- [x] Turn on Pages via GitHub Actions (deploy workflow live).
- [x] Confirm the live URL: https://lwetherhold.github.io/Tannins/ (HashRouter routes work).
- [ ] Decide **public vs private** / license cleanup. Repo is currently **public**, so iNaturalist and Roboflow images in `data/images/` still need a license check (or removal).

## Live predictions (ONNX)

- [x] Export the trained ResNet-18 checkpoint to ONNX (`ml/export_onnx.py` → `public/models/resnet18_adf_neo_int8.onnx` ~11 MB).
- [x] Load ONNX in the browser (`onnxruntime-web`) on the Scan page for uploads.
- [x] Upload → live frog/shrimp class + confidence on Scan (CNN tab). Sample tanks / HOG / YOLO stay staged.
- [x] Replace 2-class Scan path with **multi-species detection** (YOLO boxes → care-guide redirect). See `docs/PRODUCT.md`.
- [ ] Decide whether HOG + SVM also runs in-browser or stays Lab-only / precomputed.

## Bounding boxes and labeling

- [x] Upgrade `/label`: per-box class, number-key hotkeys, export crops with 10% padding.
- [x] Jump-to-filename dropdown, unreviewed-only filter, warn before leave with unsaved boxes.
- [x] Auto-export crops on each save; list `data/partner_raw/` alongside `data/images/`.
- [x] Hand-draw / confirm boxes for the original ~302 frog/shrimp full frames (your set) — **302/302 done 2026-12-07**.
- [x] Public `/label` showcase: mine + teammate, interactive demo (no server save), export + deploy.
- [ ] Review / confirm seeded Adelina boxes on partner raw frames (Save & next clears “seeded”) — optional quality pass.
- [ ] After boxes: cropping experiment — train/eval on box crops vs full frames (secondary / report ablation).
- [x] **Primary:** detection model using those boxes (+ partner) → Scan → care guide (YOLOv8n ONNX 2026-12-08; expand data later).

### `/label` nice-to-haves (optional polish)

- [x] Zoom / pan on the stage for tight boxes on large frames.
- [x] Copy boxes from previous image (same tank / consecutive shots).
- [x] Thumbnail strip or prev/next preview beside the stage.
- [x] Keyboard cycle selected box (`[` / `]`) without clicking the list.

## After labeling (due-today ML / product work)

Order matches `docs/PRODUCT.md` (due-today section):

- [x] **A1** `python ml/prepare_detection_dataset.py` — was 3297/1054 post-Ikan; after AquariumAI+AquaAI FW **5270 crops / 2232 frames** / **11** `classifierId`s (`detect_manifest.csv`; AquaAI ADF held out)
- [x] **A2** `python ml/train_detect_hog_svm.py` — full post-AquaAI HOG+SVM retrain: test **≈0.703 / F1 ≈0.555** (`detect_hog_train.json`); Lab classical baseline only
- [x] **A3** `python ml/train_detect_cnn.py` — full post-AquaAI ResNet‑18: test **≈0.880 / F1 ≈0.826** (11 classes incl. CPD; `detect_cnn_train.json`)
- [x] **A4** Scan → standalone care-guide click-through (+ new tab)
- [x] Multi-class crop CNN → ONNX (Lab / Scan fallback); **11-class** head deployed 2026-12-08; Scan **primary** remains YOLO
- [x] Lab Phase‑2 multiclass crop results on site (`detectLabResults.json` from HOG+CNN retrain artifacts)
- [x] Scan gallery v3: sets, filters, expected labels, loading state, honest overlap claims
- [x] External pilot + challenge galleries + Scan tile eval on scorable pilot only (`scan_gallery_eval.json`)
- [x] Personal/Public + Critters/Random gallery; Random gallery button; responsive Run/Upload/Clear vs Random placement
- [x] Scan cover-crop tile fix + remove fake whole-frame bbox (pre-YOLO); personal overlap re-audit → **0/94** training_seen
- [x] Drive Frogs & Shrimp vs train tracked: shrimp **146/148**, frogs **89/349** (`data/README.md` / PRODUCT)
- [ ] Fill remaining external-pilot class gaps (ADF/betta/golden/kuhli/neon/zebra still partial); re-query licenses for early pilot files marked pending
- [ ] Label personal held-out critters for formal Scan scoring
- [x] **A5** Draft IEEE report (`docs/report/`), slides (`docs/presentation/slides.md`), contributions (`docs/statement_of_contributions.md`)
- [x] Real PPTX with figures (`docs/presentation/Tannins_CS559_presentation.pptx`)
- [x] Blackwater PPTX + big frog mark + 6 timed talk sections (`build_presentation_pptx.py`)
- [x] Report expanded (~300w abstract, required sections + guide Method/Related Work/4 result types)
- [x] Drop assignment instruction md/txt from submission package + Submit tab
- [ ] Optional later: same voice pass on remaining site pages beyond Scan
- [x] HA-style `tannins_submission/` + zip builder (`scripts/build_submission_package.py`)
- [x] Live **Submit** page (`#/submit`) with untruncated package tabs + `public/submission/` mirror
- [ ] Spot-check submission package vs HA1–HA3 (`../CS559_HA1_*`, `../CS559_HA2_*`, `../CS559_HA3_*` — see PRODUCT)
- [x] `docs/ieee_format/` home for course IEEE template (README tracked; files gitignored)
- [x] IEEE draft in LaTeX + Word/PDF rebuild scripts (`docs/report/tannins_ieee.*`) — two-column via those scripts
- [ ] Fill author names / %; Word IEEE draft is **8 pages** (at the max).
- [ ] Do **not** commit/upload course `format.zip` (template only; same as HAs)

### Detector → care guide (Scan path)

- [x] **Detector first:** fine-tuned YOLOv8n; expanded to Ikan+AquariumAI+AquaAI FW (`ml/export_yolo_detect.py`, `ml/train_yolo_detect.py`).
- [x] **Show real boxes** on Scan + multi-det list; click opens care guide (`src/lib/yoloInfer.js`).
- [x] YOLO class head IDs species directly (no second-stage crop CNN required on Scan).
- [x] Crop CNN kept for Lab + Scan fallback if YOLO fails to load.
- [ ] Optional: detector → crop-CNN refine on each box (quality upgrade).
- [ ] Interim (optional): user-drawn crop before classify.
- [x] Multi-animal tanks in scope: several boxes → several IDs.

### Phase‑2 retrain (parallel chats)

- [x] **Crop CNN retrain** on full post-AquaAI manifest → `detect_cnn_train.json` + Lab/fallback ONNX (**11 classes**; test ≈0.880 / F1 ≈0.826). Done 2026-12-08 (`86ab512`); joint `export_detect_site` included.
- [x] **Crop HOG+SVM retrain** on same manifest → `detect_hog_train.json` (test ≈0.703 / F1 ≈0.555; 11 classes). Done 2026-12-08 (`30cd80b`).
- [x] Report/slides Phase‑2 numbers refreshed to full-manifest HOG+CNN (this chat).
- [x] Fetch **raw** Ikan + AquariumAI + AquaAI COCO locally (`data/external/…`) from Downloads ZIPs via `fetch_* --zip` (2026-12-08).
- [x] **YOLO retrain** on owner+partner+Ikan+AquariumAI+AquaAI full frames (**exclude AquaAI ADF**). **2233** frames / **5286** boxes / **11** classes; val **mAP50 ≈ 0.611 / mAP50-95 ≈ 0.415**; ONNX int8 redeployed 2026-12-08.

### Deferred if time dies

- [ ] Full YOLO polish (longer train / tuning beyond first expanded pass)
- [x] Celestial pearl danio training crops (via AquaAI FW; in manifest)
- [ ] Ghost shrimp + pinocchio shrimp (wishlist)
- [ ] Care-guide fact-check
- [ ] License deep-clean
- [x] Phase‑1 confusion PNG readability fix (`ml/visualize.py` luminance text; HOG 26 / CNN 28 visible)

### Cut from due-today (track for later — see PRODUCT.md)

- [ ] Heavier / longer YOLO or other detectors; richer mAP studies
- [ ] Multi-seed / k-fold detection
- [ ] HSV/LAB variants; crop-vs-full classification chapter
- [ ] Partner seeded re-review; microfauna; separate guide domain
- [ ] Browser HOG

Phase-1 frog/shrimp remains Lab history. Product path is **multi-species detect → care guide**.

## More species and data

- [x] Set up species-level drop folders + Adelina taxonomy (`src/data/labelClasses.json`).
- [x] Ingest Adelina fish-detect crops (312) + annotations into Tannins (`ml/ingest_partner.py`).
- [x] Train multi-species **detector** (Endlers separate; common guppies → shared `classifierId` `guppy`; YOLO ONNX on Scan).
- [x] Import **Ikan Hias v2** (guppy / neon tetra / platy) via `ml/fetch_ikan_hias.py` + `ml/ingest_ikan_hias.py` (raw gitignored; annotations committed).
- [x] Import **AquariumAI v2** (ADF / betta / guppy) via `ml/fetch_aquariumai.py` + `ml/ingest_aquariumai.py` (raw gitignored; annotations + `rf_aquariumai_*` committed).
- [x] Import **AquaAI Fresh Water v1** (selective COCO) via `ml/fetch_aquaai_fresh_water.py` + ingest/audit (raw gitignored; `rf_aquaai_*` + annotations). **AquaAI ADF stays held out** (Xenopus mix — confirmed leave out).
- [x] Tracker: `docs/DATASETS_AND_SPECIES.md` (ingested vs candidate; trained vs care-guide-only).
- [ ] Collect remaining gaps. Endler ~12; golden tetra ~12; molly / goldfish / cory / chili / bristlenose = **guides only**. Candidates not ingested: EDISON Fish, Fish ID Testing (see tracker). Do **not** reclaim AquaAI ADF without manual clean.
- [ ] Find **public fish datasets** with checked licenses for remaining site species as needed.
- [ ] Verify **AquaAI Fresh Water** Roboflow license before redistributing raw images.
- [ ] Verify **Ikan Hias** Roboflow license before redistributing raw images.
- [x] Wire Scan to real detections + care-guide redirects (YOLO boxes).
- [ ] Optional: morph / species labels within shrimp or frogs (not needed while all frogs are ADF and all shrimp are neo).

## Models and evaluation

- [x] Detection metrics: val mAP50 / mAP50-95 logged in `ml/results/yolo_detect_train.json` (expanded nano ≈0.611 / 0.415; Endler weak).
- [ ] Broader detection metrics / qualitative failure gallery.
- [ ] Repeat key runs with **several seeds** or k-fold if time.
- [ ] HSV / LAB color-feature variant (mentioned in the check-in, not implemented) — optional.
- [x] Use boxes in the main pipeline (YOLO detection on Scan), not only image-level labels.
- [ ] Optional crop-vs-full classification ablation for the report.

## Site and product

- [x] Replace staged Scan path with live models (YOLO primary; crop CNN fallback).
- [x] Scan click → **standalone care-guide destination** (full-page / redirect; not an in-Scan embed).
- [ ] Fact-check and cite **care-guide draft copy** against reputable sources (not pet-shop cards).
- [ ] Microfauna / food / pest scan idea — may stay out of scope.
- [ ] Fill check-in blanks: team name, your full name, Adelina’s last name.
- [ ] Final report + presentation once detection experiments settle.

## Licensing and data hygiene

- [ ] Verify **Roboflow** “Dwarf-Shrimp Detection Dataset” license before redistributing.
- [ ] Check **per-observation iNaturalist** licenses before a public repo or public Pages source dump.
- [ ] Spot-check image-level labels (filenames) by hand; they were confirmed at class level, not photo by photo.
- [ ] Stronger near-duplicate / same-tank leakage checks if partner photos share sessions.

## Docs / polish

- [x] Save course assignment + instructor deck as plain text/md under `docs/`.
- [x] Save product clarifications + plan in `docs/PRODUCT.md`.
- [ ] Keep `docs/project_checkin1/response1.*` marked historical or refresh if still submitted as current.
- [ ] Keep `docs/ai_tool_log.md` updated when AI helps with new chunks of work.
- [ ] Soften frog/shrimp-only wording in `README.md` / `ml/README.md` when detection lands.
