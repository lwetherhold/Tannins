# Tannins — saved for later

Checkbox backlog. **Product decisions and clarifications:** see [`docs/PRODUCT.md`](docs/PRODUCT.md) (source of truth).  
Course deliverables: [`docs/class_project_instructions.md`](docs/class_project_instructions.md).

**Doc sync rule:** when something ships or a product decision lands, update `PRODUCT.md` → this file → `README.md` (one-liner) → `ai_tool_log.md` (dated note). Skip rewriting check-in.

## Hosting and repo

- [x] Create the GitHub remote for this folder and push `main` (`lwetherhold/Tannins`).
- [x] Turn on Pages via GitHub Actions (deploy workflow live).
- [x] Confirm the live URL: https://lwetherhold.github.io/Tannins/ (HashRouter routes work).
- [ ] Decide **public vs private** / license cleanup. Repo is currently **public**, so iNaturalist and Roboflow images in `data/images/` still need a license check (or removal).

## Live predictions (ONNX)

- [x] Export the trained ResNet-18 checkpoint to ONNX (`ml/export_onnx.py` → `public/models/resnet18_adf_neo_int8.onnx` ~11 MB).
- [x] Load ONNX in the browser (`onnxruntime-web`) on the Scan page for uploads.
- [x] Upload → live frog/shrimp class + confidence on Scan (CNN tab). Sample tanks / HOG / YOLO stay staged.
- [ ] Replace 2-class Scan path with **multi-species detection** (or detect → care-guide redirect). See `docs/PRODUCT.md`.
- [ ] Decide whether HOG + SVM also runs in-browser or stays Lab-only / precomputed.

## Bounding boxes and labeling

- [x] Upgrade `/label`: per-box class, number-key hotkeys, export crops with 10% padding.
- [x] Jump-to-filename dropdown, unreviewed-only filter, warn before leave with unsaved boxes.
- [x] Auto-export crops on each save; list `data/partner_raw/` alongside `data/images/`.
- [x] Hand-draw / confirm boxes for the original ~302 frog/shrimp full frames (your set) — **302/302 done 2026-12-07**.
- [x] Public `/label` showcase: mine + teammate, interactive demo (no server save), export + deploy.
- [ ] Review / confirm seeded Adelina boxes on partner raw frames (Save & next clears “seeded”) — optional quality pass.
- [ ] After boxes: cropping experiment — train/eval on box crops vs full frames (secondary / report ablation).
- [ ] **Primary:** detection model using those boxes (+ partner) → Scan → care guide.

### `/label` nice-to-haves (optional polish)

- [x] Zoom / pan on the stage for tight boxes on large frames.
- [x] Copy boxes from previous image (same tank / consecutive shots).
- [x] Thumbnail strip or prev/next preview beside the stage.
- [x] Keyboard cycle selected box (`[` / `]`) without clicking the list.

## After labeling (due-today ML / product work)

Order matches `docs/PRODUCT.md` (due-today section):

- [x] **A1** `python ml/prepare_detection_dataset.py` — 3297 crops / 1054 frames after Ikan + near-dup exclusions (`detect_manifest.csv`)
- [x] **A2** `python ml/train_detect_hog_svm.py` — classical crop HOG+SVM; post-Ikan test ~0.512 / F1 ~0.225 (`ml/results/detect_hog_train.json`)
- [x] **A3** `python ml/train_detect_cnn.py` — ResNet‑18 crops; post-Ikan test ~0.752 / F1 ~0.424 (`ml/results/detect_cnn_train.json`)
- [x] **A4** Scan → standalone care-guide click-through (+ new tab)
- [x] Multi-class crop CNN → ONNX on Scan (not frog/shrimp-only); Ikan 10-class head on `feat/ikan-hias-training-data`
- [x] Lab Phase‑2 multiclass crop results on site (`detectLabResults.json` from verified artifacts)
- [x] Scan gallery v3: sets, filters, expected labels, loading state, honest overlap claims
- [x] External pilot + challenge galleries + Scan tile eval on scorable pilot only (`scan_gallery_eval.json`)
- [ ] Fill remaining external-pilot class gaps (ADF/betta/golden/kuhli/neon/zebra still partial); re-query licenses for early pilot files marked pending
- [ ] Label personal held-out critters for formal Scan scoring
- [x] **A5** Draft IEEE report (`docs/report/`), slides (`docs/presentation/slides.md`), contributions (`docs/statement_of_contributions.md`)
- [x] Real PPTX with figures (`docs/presentation/Tannins_CS559_presentation.pptx`)
- [x] HA-style `Tannins_submission/` + zip builder (`scripts/build_submission_package.py`)
- [x] Live **Submit** page (`#/submit`) with untruncated package tabs + `public/submission/` mirror
- [x] `docs/ieee_format/` home for course IEEE template (README tracked; files gitignored)
- [ ] Fill author names / %; paste report into official IEEE template → final PDF/DOCX for Canvas
- [ ] Do **not** commit/upload course `format.zip` (template only; same as HAs)

### Detector → classifier pipeline (next real Scan upgrade)

Today Scan only **classifies** square tiles of the whole photo. It does **not** find animals, so it cannot draw a true prediction box. A fake whole-frame box was removed on purpose.

- [ ] **Detector first:** find 0..N animal boxes in the photo (YOLO / similar; train on owner + partner boxes).
- [ ] **Classifier second:** run the existing crop CNN (or retrain) on each box → species + care guide.
- [ ] **Show real boxes** on Scan for each detection (only after the detector exists).
- [ ] Interim (optional): user-drawn crop before classify, so people can frame one animal without a detector.
- [ ] Keep multi-animal tanks in scope: several boxes → several IDs, not one whole-tank guess.

### Deferred if time dies

- [ ] Full YOLO polish / full-frame detector (same goal as pipeline above)
- [ ] More fish data (incl. celestial pearl danio photos for training)
- [ ] Ghost shrimp + pinocchio shrimp (wishlist)
- [ ] Care-guide fact-check
- [ ] License deep-clean

### Cut from due-today (track for later — see PRODUCT.md)

- [ ] Sliding-window / full-frame mAP detector
- [ ] Multi-seed / k-fold detection
- [ ] HSV/LAB variants; crop-vs-full classification chapter
- [ ] Partner seeded re-review; microfauna; separate guide domain
- [ ] Browser HOG / real detector ONNX replacing staged toggles

Phase-1 frog/shrimp remains Lab history. Product path is **multi-species detect → care guide**.

## More species and data

- [x] Set up species-level drop folders + Adelina taxonomy (`src/data/labelClasses.json`).
- [x] Ingest Adelina fish-detect crops (312) + annotations into Tannins (`ml/ingest_partner.py`).
- [ ] Train multi-species **detector** (Endlers separate; common guppies → shared `classifierId` `guppy`; then re-export Scan ONNX).
- [x] Import **Ikan Hias v2** (guppy / neon tetra / platy) via `ml/fetch_ikan_hias.py` + `ml/ingest_ikan_hias.py` (raw gitignored; annotations committed).
- [x] Import **AquariumAI v2** (ADF / betta / guppy) via `ml/fetch_aquariumai.py` + `ml/ingest_aquariumai.py` (raw gitignored; annotations + `rf_aquariumai_*` committed). **Retrain + ONNX = teammate.**
- [x] Import **AquaAI Fresh Water v1** (selective COCO) via `ml/fetch_aquaai_fresh_water.py` + ingest/audit (raw gitignored; `rf_aquaai_*` + annotations). ADF class **held out** of detect manifest (Xenopus contamination risk). **Retrain + ONNX = teammate.**
- [ ] Collect any remaining gaps. AquaAI FW fills CPD / kuhli / zebra / neo / betta / etc.; Endler still ~12; golden tetra still 12; molly not a Scan class; ghost/pinocchio deferred. Manual review AquaAI ADF crops if reclaiming.
- [ ] Find **public fish datasets** with checked licenses for remaining site species as needed.
- [ ] Verify **AquaAI Fresh Water** Roboflow license before redistributing raw images.
- [ ] Verify **Ikan Hias** Roboflow license before redistributing raw images.
- [ ] Wire Scan to real detections + care-guide redirects (detector → classifier).
- [ ] Optional: morph / species labels within shrimp or frogs (not needed while all frogs are ADF and all shrimp are neo).

## Models and evaluation

- [ ] Detection metrics: mAP, IoU; qualitative success/failure.
- [ ] Repeat key runs with **several seeds** or k-fold if time.
- [ ] HSV / LAB color-feature variant (mentioned in the check-in, not implemented) — optional.
- [ ] Use boxes in the main pipeline (detection), not only image-level labels.
- [ ] Optional crop-vs-full classification ablation for the report.

## Site and product

- [x] Replace staged Scan CNN path with real ONNX on uploads (2-class; HOG/YOLO/samples still staged).
- [ ] Scan click → **standalone care-guide destination** (full-page / redirect; not an in-Scan embed).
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
