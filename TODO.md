# Tannins — saved for later

Things mentioned in this project that are **not done yet**. Check items off when finished.

## Hosting and repo

- [x] Create the GitHub remote for this folder and push `main` (`lwetherhold/Tannins`).
- [x] Turn on Pages via GitHub Actions (deploy workflow live).
- [x] Confirm the live URL: https://lwetherhold.github.io/Tannins/ (HashRouter routes work).
- [ ] Decide **public vs private** / license cleanup. Repo is currently **public**, so iNaturalist and Roboflow images in `data/images/` still need a license check (or removal).

## Live predictions (ONNX)

- [x] Export the trained ResNet-18 checkpoint to ONNX (`ml/export_onnx.py` → `public/models/resnet18_adf_neo_int8.onnx` ~11 MB).
- [x] Load ONNX in the browser (`onnxruntime-web`) on the Scan page for uploads.
- [x] Upload → live frog/shrimp class + confidence on Scan (CNN tab). Sample tanks / HOG / YOLO stay staged.
- [ ] Decide whether HOG + SVM also runs in-browser or stays Lab-only / precomputed.

## Bounding boxes and labeling

- [x] Upgrade `/label`: per-box class, number-key hotkeys, export crops with 10% padding.
- [x] Jump-to-filename dropdown, unreviewed-only filter, warn before leave with unsaved boxes.
- [x] Auto-export crops on each save; list `data/partner_raw/` alongside `data/images/`.
- [ ] Hand-draw / confirm boxes for the original ~302 frog/shrimp full frames (your set).
- [ ] Review / confirm seeded Adelina boxes on partner raw frames (Save & next clears “seeded”).
- [ ] After boxes: cropping experiment — train/eval on box crops vs full frames (background-clutter hypothesis).
- [ ] Optional detection extension using those boxes.

### `/label` nice-to-haves (optional polish)

- [x] Zoom / pan on the stage for tight boxes on large frames.
- [x] Copy boxes from previous image (same tank / consecutive shots).
- [x] Thumbnail strip or prev/next preview beside the stage.
- [x] Keyboard cycle selected box (`[` / `]`) without clicking the list.

## After you finish labeling (main remaining ML work)

1. **Retrain multi-class** — use taxonomy `classifierId` (dumbo → male_guppy; Endlers stay separate). Export new ONNX to `public/models/`.
2. **Crop vs full-frame experiment** — report whether padded box crops beat full frames.
3. **Eval write-up** — accuracy / confusion; multi-seed or k-fold if time.
4. **Fill data gaps** if needed (molly missing; public licensed sets for Betta, goldfish, neon tetra, etc.).
5. **Site polish** — fact-check care guides; fill check-in blanks; final report (≤8 pages, ≥5 citations).
6. **Licenses** — Roboflow + per-observation iNaturalist before relying on a public dump.

Phase-1 frog/shrimp Scan is already live. You are **not** “almost done” with the whole project: labeling is the bottleneck before the multi-class retrain and the final report. Tooling for labeling is done; the human box work + retrain + write-up are still ahead.

## More species and data

- [x] Set up species-level drop folders + Adelina taxonomy (`src/data/labelClasses.json`).
- [x] Ingest Adelina fish-detect crops (312) + annotations into Tannins (`ml/ingest_partner.py`).
- [ ] Retrain multi-class model (keep Endlers separate; merge dumbo → male_guppy via classifierId).
- [ ] Collect any remaining gaps (e.g. molly — not in her set).
- [ ] Find **public fish datasets** with checked licenses for remaining site species (Betta, goldfish, neon tetra, panda cory, chili rasbora, bristlenose, plus partner species as needed).
- [ ] Expand the classifier past 2 classes so **top-5 accuracy** becomes meaningful (~6+ classes).
- [ ] Wire Scan / Lab to real image folders for demos (beyond Lab’s precomputed JSON and example thumbs).
- [ ] Optional: morph / species labels within shrimp or frogs (not needed while all frogs are ADF and all shrimp are neo).

## Models and evaluation

- [ ] Repeat key CNN runs with **several seeds** or k-fold to tighten intervals (single seed, 45 test photos today).
- [ ] HSV / LAB color-feature variant (mentioned in the check-in, not implemented).
- [ ] Use boxes (once drawn) in preprocessing, not only image-level labels.
- [ ] Optional Python upload server (rejected for now in favor of Pages + later ONNX).

## Site and product

- [x] Replace staged Scan CNN path with real ONNX on uploads (HOG/YOLO/samples still staged).
- [ ] Fact-check and cite **care-guide draft copy** against reputable sources (not pet-shop cards).
- [ ] Microfauna / food / pest scan idea (scuds, worms, etc.) — likely needs public data; may stay out of scope.
- [ ] Fill check-in blanks: team name, your full name, Adelina’s last name.
- [ ] Final report (≤8 pages, ≥5 related-work citations) once experiments settle.

## Licensing and data hygiene

- [ ] Verify **Roboflow** “Dwarf-Shrimp Detection Dataset” license before redistributing.
- [ ] Check **per-observation iNaturalist** licenses before a public repo or public Pages source dump.
- [ ] Spot-check image-level labels (filenames) by hand; they were confirmed at class level, not photo by photo.
- [ ] Stronger near-duplicate / same-tank leakage checks if partner photos share sessions.

## Docs / polish (only if still stale)

- [ ] Keep `docs/project_checkin1/response1.txt` in sync when `response1.md` changes again.
- [ ] Keep `docs/ai_tool_log.md` updated when AI helps with new chunks of work.
