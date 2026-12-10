# AI Tool Usage Log

## 2026-10-29
- Scaffolded the Tannins website as a Vite + React app (`package.json`, `vite.config.js`, `index.html`, `src/`).
- Built a clickable prototype with a blackwater theme (dark brown gradient, round Sour Gummy and Fredoka type) and a tea-to-peat background.
- Added pages for Home, Scan (staged sample detections with CNN, HOG + SVM, and YOLO toggles), Care guides, species detail, Microfauna, Lab, About, and 404.
- Wrote draft species and care-guide copy and marked it as a draft to be checked against reputable sources.
- Added staged sample detections and a placeholder metrics table so the flow can be clicked before any model exists.
- Added placeholder photo slots and illustrated tank art for species and sample photos.
- Ran the dev server and checked each page in the in-app browser.

## 2026-10-30
- Replaced the nav and favicon mark with a frog illustration based on the ADF preview art, then changed its color to dark brown.
- Restarted the local dev server after it stopped.

## 2026-11-19
- Restarted the dev server on port 5173 with `--strictPort`.

## 2026-11-20
- Added placeholder panels to the Lab page for each rubric item: convergence curves, hyperparameter sensitivity, ablation table, data splits, and failure-case hypotheses.
- Created `docs/project_checkin1/` with the check-in prompt, a Markdown draft, and a plain-text draft.
- Added a Check-in route to the site and this AI tool log.
- Chose the first build scope with the user: offline ML pipeline first, frog vs shrimp only, precomputed results shown on the site, images referenced from the HA1 folder and not copied into the repo.
- Wrote `ml/` with four steps: `prepare_dataset.py` (labels from filenames, near-duplicate grouping, stratified 70/15/15 split), `train_hog_svm.py` (HOG + SVM sweeps, cell and orientation sensitivity, learning curve, validation only), `evaluate.py` (single test-split scoring, writes `src/data/labResults.json`), and `visualize.py` (report figures).
- Ran the HOG + SVM pipeline on 302 HA1 photos (103 frogs, 199 shrimp). The first run gave 60% test accuracy; after adding a class-weight option to the sweep, the final HOG + SVM result is 68.9% test accuracy (95% CI 55.6–82.2%) and 0.602 macro F1 on 45 images. Results are reported as measured, not tuned to look better.
- Wired the Lab page to the real results: comparison table, confusion matrix, learning and sensitivity curves, split counts, and the list of test errors. The CNN rows stay marked as pending.
- Used an AI assistant to write the pipeline scripts, the Lab changes, and this log. The user reviewed the design choices. Labels come from filenames and were confirmed by the user, not checked image by image.
- Made the project self-contained: added `ml/make_data.py`, which resizes the original photos (longest side 384 px) into `data/images/` (395 MB to 10 MB), and added `data/README.md` and `data/SOURCES.md`. Scripts now read from `data/images/` by default.
- Added a class-weight option to the HOG + SVM sweep and reran it (validation macro F1 0.641 unbalanced vs 0.659 balanced).
- Wrote the ResNet-18 pipeline: `ml/cnn_common.py`, `ml/train_cnn.py`, `ml/run_cnn_experiments.py` (learning-rate sweep and six ablations), and `ml/evaluate_cnn.py`. Ran it on CPU (nine runs, about 55 minutes). Learning rate and best epoch were chosen on validation macro F1. Test result: 91.1% accuracy (95% CI 82.2–97.8%), macro F1 0.900. Ablations are single runs on a 46-image validation and 45-image test set, so small differences are noise.
- Rewrote the Lab page for both models (comparison, curves and tuning, ablation, splits, failure cases with example photos) and added `ml/export_site.py`, which writes `src/data/labResults.json` and copies thumbnails of our own test photos to `public/examples/`. Photos from iNaturalist and Roboflow are not shown on the site.
- Built a local-only bounding-box labeling page at `/label` (draw, move, resize, undo, clear, save, no-animal flag) with a dev-server API that saves to `ml/labels/boxes.json`. The boxes are not used by any model yet.
- Updated the check-in draft (sections 4, 5, 6, 8, 9, 10) with real data counts, results, and limitations, and regenerated `response1.txt` from the Markdown.
- Disclosure: an AI assistant wrote the code in `ml/`, the site changes, and the docs. The user reviewed the design choices. Labels come from filenames and were confirmed by the user at the class level, not checked image by image.

## 2026-11-21
- Added partner species stubs on the site (danio, molly, guppy, kuhli loach; frogs already present as ADF) and updated the check-in candidate list.
- Set up GitHub Pages: HashRouter, Vite base /Tannins/ under GitHub Actions, .github/workflows/deploy.yml, TODO.md, git init on main.
- Disclosure: AI assistant wrote these changes; team reviews before submit.


## 2026-11-30
- Exported best ResNet-18 (lr_0.0003) to ONNX via ml/export_onnx.py (fp32 ~45 MB gitignored; int8 ~11 MB in public/models/).
- Wired Scan page CNN uploads to live in-browser inference with onnxruntime-web from CDN.
- Disclosure: AI assistant wrote the export script and Scan wiring; team reviews before submit.


## 2026-12-06
- Ingested Adelina805/fish-detect: 312 crops into data/images as adelina_<class>_*, partner_annotations.json, partner_raw gitignored.
- Taxonomy in src/data/labelClasses.json; dumbo_guppy classifierId -> male_guppy; Endlers separate; original labels preserved in filenames.
- Upgraded /label: per-box class, hotkeys 1-9/0/z/n/x, export crops with 10% padding (ml/export_label_crops.py).
- Disclosure: AI assistant wrote ingest + label upgrades; team reviews.

## 2026-12-07 (HA-style package + real PPTX)
- Matched CS559 HA1–HA3 packaging: scripts/build_submission_package.py → tannins_submission/ + tannins_submission.zip; SUBMISSION_README explains layout.
- Built real 8-slide PPTX with Lab figures/examples (scripts/build_presentation_pptx.py → docs/presentation/Tannins_CS559_presentation.pptx).
- Guidance: do not commit course format.zip (template only); ship finished report PDF/DOCX like HAs.
- Disclosure: AI assistant; team reviews package before Canvas upload.

## 2026-12-07 (A5 submission drafts)
- Wrote IEEE-style report draft (docs/report/tannins_ieee.tex + .md) with Phase-1 Lab metrics and Phase-2 crop HOG vs ResNet comparison.
- Wrote 6–8 slide outline (docs/presentation/slides.md) and statement_of_contributions.md (names/% TBD by team).
- Disclosure: AI drafted from repo metrics; team must edit authors, paste into official IEEE template, and agree contributions.

## 2026-12-07 (multi-class Scan ONNX + species list)
- Exported detect_cnn → public/models/resnet18_detect_multiclass(_int8).onnx + JSON; Scan cnnInfer uses argmax over 11 classes + top-5 + care-guide slug.
- Added celestial pearl danio to labelClasses + Guides content + incoming folder; deferred ghost shrimp + pinocchio shrimp in PRODUCT/TODO.
- Disclosure: AI assistant; team reviews live Scan behavior.

## 2026-12-07 (detection A1–A4)
- Added ml/prepare_detection_dataset.py: owner + partner boxes → padded crops, classifierId labels, frame-grouped split (1300 crops, 11 classes).
- Added ml/train_detect_hog_svm.py: classical HOG+SVM multi-class; test ~0.57 acc / ~0.17 macro-F1.
- Added ml/train_detect_cnn.py: ResNet-18 multi-class on same crops; best epoch 6; test ~0.87 acc / ~0.83 macro-F1 (beats HOG).
- Scan: copy updated for detect → standalone care guide; “Open guide in new tab” to `#/guides/<slug>`.
- Documented due-today plan, deferred items (incl. multi-class ONNX), and cut-scope backlog in docs/PRODUCT.md + TODO.md.
- Disclosure: AI assistant implemented A1–A4; team reviews; next is A5 report/slides.

## 2026-12-06–07 (label polish + showcase)
- /label UX: outside-box tags, gallery overlay sync, gallery deselect, non-scrolling gallery, save hang fix, fit/nav layout.
- Public /label showcase: mine + teammate resized frames, interactive demo edits (no server persist), export script + Pages deploy.
- Owner boxes completed: 302/302 in ml/labels/boxes.json; showcase refreshed (421 frames with partner).
- Product reframed in docs/PRODUCT.md: multi-species detection → standalone care guide (not frog-vs-shrimp product).
- Saved course assignment + instructor Project_559 deck as docs/class_project_instructions.* and docs/project_559_guide.*.
- Disclosure: AI assistant implemented showcase/demo/docs updates; team reviews.

## 2026-12-07 (celestial pearl danio care photos)
- Filled empty CPD guide photo slots: downloaded three Wikimedia Commons JPEGs into `public/guides/celestial-pearl-danio/`, wired hero + crops in `src/data/guidePhotos.js`, and credited them in `public/guides/CREDITS.md`.
- Left `content.js` `hasPhoto: false` (training photos still collecting); Guides UI shows “care photo ready” from `speciesPhotos`.
- Disclosure: AI assistant curated Commons files and wired the care set; team reviews.

## 2026-12-07 (Scan test gallery + copy)
- Built held-out Scan gallery from local Test Gallery zip under `public/scan-gallery/personal/`; Scan filters Personal/Public + Critters/Random; simpler Scan + footer copy.
- Drive Frogs & Shrimp overlap vs training (tracked in `docs/PRODUCT.md` + `data/README.md`): shrimp **146/148**; frogs **89/349**.
- Gallery refresh: moved 16 stems to Random; copied 49 Commons care-guide JPGs into Critters; expanded CNN/HOG/ONNX acronyms on Scan.
- Disclosure: AI assistant; team reviews live Scan gallery.

## 2026-12-07 (Scan cover-crop + no fake bbox)
- Replaced stretch-to-square inference with center + corner cover-crop tiles and averaged logits (`src/lib/cnnInfer.js`) to reduce full-frame frog bias from the crop-trained ONNX.
- Removed hardcoded whole-tank bounding box on Scan; copy states whole-photo ID, best on one clear animal.
- Documented domain gap + interim path in `docs/PRODUCT.md`.
- Disclosure: AI assistant; team hard-refreshes live Scan after Pages deploy.

## 2026-12-07 (Scan gallery UX + detector TODO)
- Restored Personal / Public (+ Critters / Random) gallery tabs; Public includes pilot + challenge + demo stills.
- Evaluation coverage collapsed to a `<details>` dropdown; restored CNN/HOG/ONNX acronyms; removed em dashes in quick steps.
- Added detector→classifier pipeline + real-bbox note to `TODO.md` / `PRODUCT.md`; noted Ikan only fills guppy/neon/platy.
- Disclosure: AI assistant; team reviews.

## 2026-12-07 (personal overlap re-audit)
- Re-checked all 94 personal gallery photos vs `data/images` + detect stems (`scripts/reaudit_personal_overlap.py`).
- Cleared 5 false `training_seen` flags (weak aHash-only; dHash 20–29). Strict rule: stem match or aHash+dHash ≤2 → **0** personal training matches.
- Disclosure: AI assistant; team reviews.

## 2026-12-07 (Ikan Hias training data)
- Added Roboflow **Ikan Hias v2** fetch/ingest (`ml/fetch_ikan_hias.py`, `ml/ingest_ikan_hias.py`); raw under gitignored `data/external/ikan-hias/`; annotations in `ml/labels/ikan_hias_annotations.json`.
- Training taxonomy v3: shared `classifierId` **`guppy`** for male/female/dumbo/unsexed; Endlers separate. Wired into `prepare_detection_dataset.py` with frozen prior frame splits.
- Did **not** retrain or replace deployed Scan ONNX (still old male/female head).
- Disclosure: AI assistant on branch `feat/ikan-hias-training-data`; teammate owns retrain + export.

## 2026-12-07 (Ikan Hias v2 import completed)
- Downloaded Ikan Hias **v2** COCO locally (gitignored raw); verified 1046 images / 732+209+105.
- Ingested 2034 usable crops (guppy 280, neon_tetra 1103, platy 651) from 640 frames; excluded Angelfish/Ikan/junk labels.
- detect_manifest initially 3334 crops / 1061 frames; owner/partner splits preserved; Endlers separate; Scan ONNX untouched.
- Disclosure: AI assistant; signed download URLs never committed.

## 2026-12-07 (Ikan retrain + eval on PR #4)
- Audited 21 near-dup aHash hits: 13 same-split kept; cross-split / unresolved Ikan frames excluded (7 frames / 34 crops). Dropped 3 unrecoverable owner `neo_inat_*_box2` → **3297 / 1054**.
- Retrained detect HOG+SVM (seed 42; best val RBF C=1 balanced) and ResNet-18 (seed 42, lr 3e-4, 8 epochs, MPS, ~477s; best val macro-F1 epoch 5).
- Held-out test: CNN **0.752 acc / 0.424 macro-F1**; HOG **0.512 / 0.225**. Endler 11 crops (7/2/2); test F1 0.
- Exported matching ONNX int8 + meta (10 classes, shared `guppy`); Python/ONNX agree 12/12 samples; local Scan loads head (care-guide redirect OK). Artifacts on branch only — no Pages deploy / no merge.
- Disclosure: AI assistant on `feat/ikan-hias-training-data`.

## 2026-12-07 (Scan + Lab evaluation updates)
- Branch/worktree `feat/scan-lab-evaluation-updates` from merged `origin/main` (PR #4).
- Lab: Phase‑1 history kept; Phase‑2 multiclass crop UI from `ml/export_detect_site.py` → `detectLabResults.json` + figures under `public/examples/detect/`.
- Scan gallery v3: overlap audit, readable names, filters (set/animal/source), loading state, expected vs predicted; removed global “not used for training.”
- Added small Commons external pilot + challenge downloads (`scripts/finalize_eval_gallery.py`); visual cleanup of bad search hits; partial class coverage left explicit.
- Evaluated deployed ONNX tile protocol on scorable pilot only (`ml/evaluate_scan_gallery.py` → ~0.208 acc / 0.092 macro-F1 on n=24). No retrain / no weight replace.
- Disclosure: AI assistant; user reviews PR (no merge/deploy).

## 2026-12-07 (Pilot accuracy diagnosis on PR #5)
- Verified Scan ONNX/meta/`detect_cnn.pt` share the same 10-class order as `detect_cnn_train.json` (output shape `[batch,10]`; legacy binary unused).
- Preserved original pilot metrics as `ml/results/scan_gallery_eval_v1_original.json`.
- Confirmed bugs fixed (no retrain): JS `Math.round` tile-center parity in Python eval; moved 4 multi-animal pilot photos to challenge. Revised v2: n=20, acc≈0.25, macro-F1≈0.110.
- PT vs ONNX on same tiles: 6 argmax disagreements (low-confidence frog↔shrimp swaps). Crop-vs-full diagnostic on 40 detect test frames: full≈0.475 vs GT-crop≈0.825.
- Disclosure: AI assistant on `feat/scan-lab-evaluation-updates`; no merge/deploy.

## 2026-12-07 (PT↔ONNX isolation on PR #5)
- Script `ml/isolate_pt_onnx_disagreement.py`: export local fp32 from same checkpoint; feed identical float32 tiles to PT, fp32 ONNX, published int8 (+ local re-quant).
- Result: PT≡fp32 (20/20); 6/20 disagreements vs int8 caused by dynamic quantization; published int8 matches local re-quant behavior. No code fix; tradeoff documented; published weights untouched.
- Artifact `ml/results/scan_pt_onnx_isolation.json`; formal pilot v1/v2 preserved.
- Disclosure: AI assistant; user reviews/merges.

## 2026-12-07 (AquariumAI training-data import — dataset only)
- Branch `feat/aquariumai-training-data` (isolated worktree). Imported Roboflow AquariumAI **v2** COCO (CC BY 4.0): 249 files / 83 originals → 201 frames / 67 groups / 591 crops (ADF 75, betta 75, guppy 441).
- Scripts: `fetch_aquariumai.py`, `ingest_aquariumai.py`, `audit_aquariumai_near_dups.py`; `prepare_detection_dataset.py` freezes owner/partner/ikan and groups AquariumAI by `original_group_id`.
- Manifest **3888 / 1255**. Near-dup: 16 loose hits, 0 exclusions. Incomplete HOG retrain quarantined (`*_INCOMPLETE.json`); published detect metrics remain post-Ikan. **Teammate owns retrain + ONNX.**
- Disclosure: AI assistant; user reviews/merges; no deploy.

## 2026-12-07 (AquaAI Fresh Water training-data import — dataset only)
- Same branch `feat/aquariumai-training-data`. Manual v1 COCO ZIP (3.4GB) → selective extract 1078 frames / 1535 inventory crops; Xenopus class never mapped to ADF.
- Scripts: `fetch_aquaai_fresh_water.py`, `ingest_aquaai_fresh_water.py`, `audit_aquaai_fresh_water_near_dups.py`; prepare freezes owner/partner/ikan/aquariumai.
- Detect: held out all AquaAI ADF (Xenopus contamination risk on spot-check) + 1 betta group vs reserved pilot → manifest **5286 / 2233** (FW source 1398 crops). CPD 150, kuhli 148, zebra 229, etc. No training/ONNX/deploy.
- Disclosure: AI assistant; user reviews; no PR/deploy unless asked.

## 2026-12-08 (YOLO detector on Scan)
- Exported YOLO dataset from owner+partner boxes (`ml/export_yolo_detect.py`): 421 frames / 1297 boxes; frozen splits; Ikan skipped (raw missing).
- Fine-tuned YOLOv8n 30 epochs CPU (`ml/train_yolo_detect.py`): val mAP50≈0.491 / mAP50-95≈0.305; kuhli AP50=0; neo dominates.
- Exported ONNX int8 ~3.3 MB + meta (`ml/export_yolo_onnx.py` → `public/models/yolov8n_detect*`).
- Wired Scan (`src/lib/yoloInfer.js`): letterbox → NMS → real boxes + multi-det care-guide click-through; crop CNN fallback.
- Docs: PRODUCT / TODO / README / ml/README updated — detector is Scan path; crop CNN stays Lab.
- Disclosure: AI assistant implemented from approved detector plan; user reviews/deploys.

## 2026-12-08 (Phase-1 confusion figures + tracking catch-up)
- Fixed `ml/visualize.py` confusion matrices: luminance-based text so dark shrimp-correct cells show counts (HOG 26 / CNN 28); synced `public/submission/figures` + `tannins_submission`.
- Added `docs/DATASETS_AND_SPECIES.md` (ingested Ikan/AquariumAI/AquaAI; candidates EDISON + Fish ID Testing; trained vs guide-only species; raw-missing flags).
- Synced TODO/PRODUCT for parallel CNN+HOG retrain, YOLO blocked on raw fetch, AquaAI ADF leave-out confirmed; marked care-guide click-through done.
- Disclosure: AI assistant; user asked for tracker + todo audit while raw downloads pending.

## 2026-12-08 (full Dec-7 chat audit vs doc-sync rule)
- Audited 56 user messages from 2026-12-07 in agent transcript. Morning/afternoon product work was mostly in PRODUCT/ai_tool_log; **evening** YOLO/retrain/planning answers lagged in TODO until user called it out.
- Backfilled: rubric-without-detector note; Scan UX prefs (acronyms once, no em dashes, Random + responsive buttons); Drive 146/148 & 89/349 + overlap 0/94 already present — checked off in TODO; primary detect→guide marked done; partner “teammate retrain” wording updated.
- Strengthened `.cursor/rules/tannins-docs-and-product.mdc`: sync **same turn** as decisions; include DATASETS tracker.
- Disclosure: AI assistant; user correct that standing rule was not followed tightly enough.

## 2026-12-08 (voice prefs + deliverable clarifications)
- Logged standing **voice/copy** prefs in PRODUCT (no em dashes; de-sloppify; no AI-isms; brief/plain/digestible; acronym once + short gloss) from Scan messages 12/7 + today’s restatement; applies to site, slides, and report.
- Clarified IEEE two-column already comes from `build_report_docx.py` / `build_ieee_pdf.py`.
- Noted HA1–HA3 paths/links help the submission parity spot-check.

## 2026-12-08 (slides + report voice/logo pass)
- Embedded site frog mark into PPTX builder; rewrote slide/report copy (plain language, no em dashes); noted live YOLO Scan in report Method.
- Documented sibling HA1–HA3 repo paths in PRODUCT for submission parity.
- Rebuild: `build_presentation_pptx.py`, `build_report_docx.py`, `build_ieee_pdf.py`, then submission package sync.
- Disclosure: AI assistant under voice prefs; team still fills authors.

## 2026-12-08 (8-page report + blackwater deck + package cleanup)
- Expanded IEEE report (~300-word abstract; Related Work + Method; guide experiment types). Word two-column draft is **8 pages**.
- Rebuilt PPTX as 6 timed sections with blackwater gradient/caustics and large cover logo.
- Removed assignment instruction files from submission package and Submit “Assignment text” tab; swapped rebuild artifacts to canonical paths and deleted temps.
- Disclosure: AI assistant; authors still placeholders.

## 2026-12-08 (Phase-2 numbers into report/slides)
- After HOG (`30cd80b`) + CNN (`86ab512`) retrains and joint Lab export: updated report/slides Phase-2 table to HOG **0.703 / 0.555** and CNN **0.880 / 0.826** on 5270/2232/11; rebuilt PPTX/DOCX/package.
- Disclosure: AI assistant; Lab JSON already shipped by CNN chat.

## 2026-12-08 (submission package rename)
- Renamed package output to lowercase `tannins_submission/` + `tannins_submission.zip` (was `Tannins_submission`).

## 2026-12-08 (raw Ikan / AquariumAI / AquaAI ZIPs installed)
- Extracted user Downloads COCO ZIPs via `ml/fetch_ikan_hias.py --zip`, `fetch_aquariumai.py --version 2 --zip`, `fetch_aquaai_fresh_water.py --version 1 --zip`.
- Raw under gitignored `data/external/{ikan-hias,aquariumai,aquaai-fresh-water}/`. AquaAI selective extract ~1078 images.
- Updated DATASETS tracker + TODO: YOLO expand unblocked; AquaAI ADF still held out.
- Disclosure: AI assistant; no YOLO retrain started this turn.

## 2026-12-08 (Phase-2 HOG+SVM retrain on full detect_manifest)
- Confirmed `data/detect_crops` matches `ml/splits/detect_manifest.csv` (5270/5270 present; prepare not re-run). AquaAI ADF remains held out.
- Ran `python ml/train_detect_hog_svm.py` only (no YOLO, no crop CNN, no Phase-1 binary). Best: RBF C=10 balanced → test **acc ≈ 0.703 / macro-F1 ≈ 0.555** (11 classes, n_test=760).
- Wrote `ml/models/detect_hog_svm.joblib` + `ml/results/detect_hog_train.json`. Left `*_INCOMPLETE` HOG artifacts quarantined.
- Skipped `export_detect_site.py` because `detect_cnn_train.json` is still post-Ikan; Lab Phase-2 joint refresh waits for CNN chat.
- Disclosure: AI assistant; Scan primary remains YOLO.

## 2026-12-08 (Phase-2 crop ResNet retrain + Lab/fallback ONNX)
- Crops were stale (1294 on disk vs 5286-row prior manifest). Re-ran `prepare_detection_dataset.py` with inventory fallbacks (raw externals absent); dropped 16 unrecoverable prior boxes → **5270 / 2232 / 11** (CPD included; AquaAI ADF still held out). Prepare only keeps prior rows whose crops write.
- Trained `ml/train_detect_cnn.py` on CPU (seed 42, 8 epochs): best ep 8 → test **acc ≈ 0.880 / macro-F1 ≈ 0.826**.
- Exported `resnet18_detect_multiclass*` + JSON meta (11-class head); refreshed figures, examples, `export_detect_site.py` → `detectLabResults.json`.
- No YOLO retrain. Scan primary remains YOLO; crop ONNX is Lab + fallback only.
- Disclosure: AI assistant; commit/push for Pages deploy.

## 2026-12-08 (Phase-2 correct/incorrect grids catch-up)
- Partner noted Lab/submission `detect_cnn_{correct,incorrect}.png` still showed pre-AquaAI panels after the Dec-8 CNN retrain.
- Confusion/curves/examples JSON + metrics had been refreshed in `86ab512`; example grids had not.
- Added `ml/plot_detect_cnn_examples.py`, regenerated 8+8 panels from current `detect_cnn_examples.json`, re-ran `export_detect_site.py`, synced submission figures.
- Disclosure: AI assistant; commit/push for Pages.

## 2026-12-08 (YOLO Scan detector expand + redeploy)
- Confirmed raw trees `data/external/{ikan-hias,aquariumai,aquaai-fresh-water}/`. Extended `export_yolo_detect.py` to require those full frames (no inventory-crop substitute), freeze `detect_manifest` splits, exclude AquaAI ADF, include CPD (11-class head).
- Exported **2233** frames / **5286** boxes (owner 302 + partner 119 + Ikan 633 + AquariumAI 201 + AquaAI FW 978).
- Fine-tuned YOLOv8n from COCO (`yolov8n.pt`, 40 ep, imgsz 416, CPU, disk cache) → val **mAP50 ≈ 0.611 / mAP50-95 ≈ 0.415**. Weak: Endler AP50≈0.031.
- Exported `yolov8n_detect_int8.onnx` + meta (Scan primary); did **not** retrain crop CNN/HOG or reclaim AquaAI ADF.
- Disclosure: AI assistant; commit/push for Pages deploy.

## 2026-12-10 (Phase 2 crop rebuild)

- Codex archived the Dec 8 crops, manifest, results, and model files under the ignored `data/archive/2026-12-08-prerebuild/`. The raw-frame pixel check passed on 2,470 of 5,270 archived rows and all 5,271 rebuilt rows.
- The rebuild removed inventory substitutions for Ikan Hias, AquariumAI, and AquaAI Fresh Water. The partner path used raw frames. Six owner JPEG filename collisions received distinct crop paths. The 760 test rows kept their split membership, and one recovered AquaAI Fresh Water Endler crop joined training. The rebuild dropped zero rows.
- Seed-42 training produced test accuracy and macro-F1 of **0.586 and 0.479** for HOG+SVM and **0.829 and 0.790** for ResNet-18. The Lab shows the new examples alongside the archived December 7 and 8 montages.
- Disclosure. Codex edited the crop and verification code, ran the audit and training scripts, and updated the Lab and submission materials. The source annotations supplied the boxes.

## 2026-12-10 (Phase-2 unified current-model montages)
- Replaced stale dated-snapshot montage cards on Lab Examples tab with single current-model success (24 panels) and failure (18 panels) montages covering all 42 unique test crops from prior Phase-2 montages, re-scored with the rebuilt Dec-10 ResNet-18 checkpoint.
- Updated `ml/plot_detect_cnn_examples.py` (`--refresh` preserves all unique prior crop paths under current predictions), re-ran `ml/export_detect_site.py`, rebuilt `tannins_submission`, and verified `npm run build`.
- Disclosure: AI assistant.

## 2026-12-10 (Submission package and contributions sync)
- Codex updated the Submit tab, label showcase export, Scan and Label pages, and the submission package. Report and slide outputs now live under generated_report/ and generated_presentation/ in public/submission/ and 	annins_submission/docs/. The 8-page IEEE PDF was re-checked (8 pages).
- Statement of Contributions: Hannah Martinez is listed for report writing and slide preparation only. Codex's extra Hannah claims were removed because git history and team notes do not support them. Adelina and Laura entries are unchanged.
- Disclosure: AI assistant.
