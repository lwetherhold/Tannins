# Tannins — product decisions & implementation plan

Living source of truth for **what we’re building** and **decisions from the team chat**.  
Update this file when goals change. Course rubrics live separately in `class_project_instructions.*` and `project_559_guide.*`. Checklist status lives in `TODO.md`.

Last reviewed: 2026-12-08 (YOLO Scan expand shipped).

---

## Product goal (current)

**Identify which aquarium species appear in a photo, then send the user to a standalone care guide for that species.**

Not the end goal anymore: binary frog-vs-shrimp classification as the product. Phase‑1 frog/shrimp HOG+SVM vs ResNet‑18 remains valid **Lab / report baseline history**, not the Scan product path.

### Happy path

1. User uploads a tank / animal photo on Scan.  
2. Model detects (boxes + species labels) — or classifies a clean solo crop.  
3. User clicks a species / detection → **opens / redirects to a standalone care-guide page** (own URL / own destination).  
4. Care guide is **not** an embedded panel inside Scan.

### Ideal input vs real data

- **Ideal input:** one good photo of a single species, individual centered, only that animal in frame.  
- **Reality:** many images have multiple animals / clutter because perfect solo shots are hard.  
- **Implication:** detection (or “find main animal → ID”) is the right core for messy photos; clean solo shots are the easy case. Training data can include both.

---

## Clarifications log (from conversation)

| When | Decision |
| --- | --- |
| 2026-10 (origin) | Website product: photo → species ID → ethical care guide; blackwater “Tannins” brand. |
| 2026-12-06 | Use **Adelina’s taxonomy** (fish-detect). Ingest her crops into Tannins; keep original class in filenames (`adelina_<class>_…`). Prefer our `/label` tool (improved), not switching to hers. |
| 2026-12-06 | **Per-box class** (frog / shrimp / guppy / …), not image-level frog-vs-shrimp. Number-key class hotkeys. Export padded crops (`ml/export_label_crops.py`, 10% padding). |
| 2026-12-06 | **Guppy mapping (initial):** keep `female_guppy` vs `male_guppy` on disk; keep **Endlers separate**. Merge `dumbo_guppy` via `classifierId`. Care guide slug for dumbo/male/female → `guppy`. |
| 2026-12-07 | **Guppy training merge (v3):** shared `classifierId` **`guppy`** for `male_guppy`, `female_guppy`, `dumbo_guppy`, and unsexed/`guppy` (Ikan Hias *Ikan Guppi*). **Preserve** original sex/variety ids in annotations/filenames; never invent sex for imports. **Endler stays `endler_guppy`**. |
| 2026-12-07 | **Ikan Hias** ([Universe](https://universe.roboflow.com/aquarium-ikan-hias/ikan-hias) **v2**, COCO, no augs): import `Ikan Guppi`→`guppy`, `Ikan Neon Tatra`→`neon_tetra`, `Ikan Platy`→`platy`. Exclude generic `Ikan` and `Ikan Angelfish`. Raw under `data/external/ikan-hias/` (gitignored); annotations `ml/labels/ikan_hias_annotations.json`. Freeze prior detect frame splits when adding. |
| 2026-12-07 | **Ikan retrain (PR #4 branch):** near-dup audit excluded 7 conflicting Ikan frames (−34 crops) + 3 unrecoverable owner `neo_inat_*_box2` → **3297 crops / 1054 frames** (10 `classifierId`s with shared `guppy`). ResNet-18 best val epoch 5 → test **acc ≈ 0.752 / macro-F1 ≈ 0.424**; HOG+SVM test **≈ 0.512 / 0.225**. ONNX int8 re-exported on branch (not merged/deployed). Endler remains 11 crops (train7/val2/test2); test F1 = 0. |
| 2026-12-06 | Partner **raw** frames live in `data/partner_raw/` (gitignored, large); annotations in `ml/labels/partner_annotations.json`; crops in `data/images/adelina_*`. |
| 2026-12-06 | Public `/label` is interactive demo (controls on); lasting saves only via `npm run dev`. Showcase = **mine + teammate**. |
| 2026-12-06 | **Ops rule:** after labeling / showcase changes, always `npm run export:label-showcase`, commit, **push/deploy** (don’t wait to be asked). Enforced by `.cursor/rules/label-showcase-deploy.mdc`. |
| 2026-12-07 | All **302** owner frames labeled in `ml/labels/boxes.json` (local + backup + published showcase snapshot). |
| 2026-12-07 | Product is **multi-species detection → care guide**, not frog-vs-shrimp as the product. Phase‑1 binary models stay Lab history. |
| 2026-12-07 | Live Scan ONNX switched to **multi-class** detect crop model. Celestial pearl danio added to taxonomy/guides; ghost + pinocchio shrimp deferred. Post-Ikan head uses **10** `classifierId`s (shared `guppy`). |
| 2026-12-07 | Scan UI: **upload-only** (no staged sample tanks; no HOG/YOLO toggles). Classical vs deep stays on Lab. (YOLO detector later shipped 2026-12-08.) |
| 2026-12-07 | Scan **held-out gallery** (`public/scan-gallery/`: `mine/` + `partner/`) for photos never used in training; empty until filled. |
| 2026-12-07 | Test gallery categories: **Personal** (Critters / Random) and **Public**. Personal = held-out tank dump; Random = non-target; Public = Commons care-guide stills. |
| 2026-12-07 | **Scan/Lab evaluation PR:** Lab shows Phase‑1 history + Phase‑2 multiclass crop results from verified `detect_*` JSON (not chat-copied). Gallery manifest v3 adds sets (`held_out` / `external_pilot` / `challenge` / `demo_reference`), readable names, expected labels, licenses, `overlapStatus`. Global “not used for training” removed — independence is per image. Small Commons **external pilot** (partial class coverage OK) + challenge extras; care-guide stills stay demo-only. Deployed Scan ONNX scored on scorable pilot tiles only (`ml/evaluate_scan_gallery.py`); crop metrics stay separate. |
| 2026-12-07 | **Pilot accuracy diagnosis:** ONNX/meta/checkpoint are the intended **10-class** head (not stale 11-class). Original pilot v1 preserved (`scan_gallery_eval_v1_original.json`: n=24, acc≈0.208, macro-F1≈0.092). Confirmed eval fixes → v2 (n=20, acc≈0.25, macro-F1≈0.110): JS tile-center parity + exclude multi-animal pilots from formal score. Macro-F1 averages all 10 head classes; uncovered in v2 = `zebra_danio` only; several classes have support but F1=0. PT vs ONNX: 6 argmax disagreements on low-confidence cases (no retrain). Separate diagnostic on detect test frames: full-photo tiles ~0.475 vs GT-crop ~0.825. |
| 2026-12-07 | **PT↔ONNX isolation:** Same `detect_cnn.pt` → local fp32 ONNX candidate (gitignored). Identical float32 tiles into PT / fp32 / published int8. **PT≡fp32** (agree 20/20; smoke maxAbs≈7e-7). **6/20** PT/fp32 vs published int8 argmax flips are from **dynamic int8 weight quantization** (published int8 ≡ local re-quant from same export). No preprocess/export/aggregation code bug. Tradeoff on same 20: PT/fp32 acc 0.15 vs int8 0.25; fp32 ~44.7 MB vs int8 ~11.2 MB; CPU 5-tile ~0.09s fp32 vs ~0.055s int8. Keep published int8; do not silently replace. Formal pilot v1/v2 unchanged. Artifact: `ml/results/scan_pt_onnx_isolation.json`. |
| 2026-12-07 | **Drive Frogs & Shrimp vs training (aHash):** shrimp **146/148** matched HA1/train; frogs **89/349** matched (mostly `own_frog_*`). Unmatched frogs ≈ unused for Phase‑1. Also noted in `data/README.md` + `docs/ai_tool_log.md`. |
| 2026-12-07 | Ideal photo = one centered individual; multi-animal images still exist and must be handled. |
| 2026-12-07 | **Scan full-frame frog bias:** crop-trained ResNet + stretch-to-square made busy tanks look ADF. Interim fix: center/corner **cover-crop tiles** + logit average in `cnnInfer.js`; **removed fake whole-frame bbox** (was hardcoded `[8,8,84,84]`). Superseded by YOLO boxes on 2026-12-08. |
| 2026-12-07 | **Next Scan architecture:** detector (boxes) → classifier (crop CNN) → care guide. Until then Scan cannot show a real prediction box; classification alone has no localization. Tracked in `TODO.md`. |
| 2026-12-08 | **Scan detector shipped:** fine-tuned YOLOv8n on owner+partner boxes (421 frames / 1297 boxes; Ikan raw absent). Val **mAP50 ≈ 0.491 / mAP50-95 ≈ 0.305**. ONNX int8 ~3.3 MB → `public/models/yolov8n_detect*`. Scan draws real boxes + multi-det care-guide click-through; crop ResNet stays Lab (+ Scan fallback). Rare classes (esp. kuhli) remain weak. |
| 2026-12-08 | **YOLO Scan retrain (expanded):** owner+partner+Ikan+AquariumAI+AquaAI FW full frames (**2233** / **5286** boxes; **11** `classifierId`s incl. CPD). AquaAI ADF still held out. Frozen `detect_manifest` splits reused (2232/2232). COCO-pretrained YOLOv8n → val **mAP50 ≈ 0.611 / mAP50-95 ≈ 0.415**. Weak: Endler (AP50≈0.031; n≈12). ONNX int8 + meta redeployed; Scan wiring unchanged. No crop CNN/HOG retrain. |
| 2026-12-07 | **Ikan coverage:** dataset only contributes guppy / neon / platy. Does not fill ADF, neo, Endler, golden tetra, kuhli, zebra danio, betta, CPD, molly, ghost/pinocchio. |
| 2026-12-07 | **Personal gallery overlap re-audit:** prior 5 `training_seen` flags were weak aHash-only false positives (dHash ≫ 2). Stricter check (stem match or aHash+dHash ≤2) → **0/94** personal photos proven in training; all personal overlap = `unknown` until labeled. Script: `scripts/reaudit_personal_overlap.py`. |
| 2026-12-07 | **AquariumAI** ([Universe](https://universe.roboflow.com/aquariumai/aquariumai) **v2** COCO, CC BY 4.0): import `african dwarf frog`→`african_dwarf_frog`, `betta`→`betta`, `guppy`→`guppy`. Exclude plants/snails/objects. Download **249** files / **83** distinct originals (`.rf.` stems); **201** frames / **67** groups / **591** usable crops kept. Manifest after prepare: **3888 crops / 1255 frames** (prior owner/partner/ikan frozen). Near-dup audit: 16 loose aHash hits, **0** frames excluded. Import-only at merge; Phase‑2 CNN/HOG retrain owned later (parallel chats 12/7 evening). |
| 2026-12-07 | **AquaAI Fresh Water** ([Universe](https://universe.roboflow.com/aqua-phjzv/aquaai_fresh_water-sapes) **v1** COCO, CC BY 4.0, no augs, ~77k full set): selective extract → **1078** frames / **1063** groups / **1535** inventory crops. Map Hymenochirus/Betta splendens/reticulata/Endler/neon/platy/zebra/kuhli/CPD/Neocaridina davidi*. **Never** map Xenopus class → ADF. Spot-check: source ADF class looks **Xenopus-contaminated** → **all AquaAI ADF frames held out** of detect manifest (98 groups). Also excluded 1 betta group near-dup vs reserved golden_tetra pilot. Manifest after prepare: **5270 crops / 2232 frames** (prior owner/partner/ikan/aquariumai frozen; FW **1397** crops). Golden tetra still unresolved in this dataset. |
| 2026-12-08 | **Phase‑2 HOG+SVM retrain** on full post-AquaAI `detect_manifest` (5270 crops / 2232 frames / 11 `classifierId`s; AquaAI ADF still held out). Best val: RBF C=10 balanced → **test acc ≈ 0.703 / macro‑F1 ≈ 0.555**. Artifacts: `ml/models/detect_hog_svm.joblib`, `ml/results/detect_hog_train.json`. Quarantine any `*_INCOMPLETE` HOG runs. Scan primary remains YOLO. |
| 2026-12-08 | **Phase‑2 crop ResNet retrain** on same 11-class manifest (CPU, seed 42, 8 epochs; best ep 8). Test **acc ≈ 0.880 / macro‑F1 ≈ 0.826**. Rebuilt stale `data/detect_crops` via prepare (inventory fallback; 16 unrecoverable prior boxes dropped → 5270/2232). Exported `resnet18_detect_multiclass*` + Lab `detectLabResults.json`. **Scan primary remains YOLO**; crop ONNX is Lab + fallback only. AquaAI ADF still held out. |
| 2026-12-07 | Care guides = **standalone pages you redirect/click into**, not embedded inside Scan. |
| 2026-12-07 | Course assignment brief → `docs/class_project_instructions.*`; instructor deck → `docs/project_559_guide.*`. |
| 2026-12-08 | Dataset/species tracker: `docs/DATASETS_AND_SPECIES.md` (ingested Ikan/AquariumAI/AquaAI + candidate EDISON / Fish ID Testing; trained vs care-guide-only). AquaAI ADF stays held out (confirmed). |
| 2026-12-08 | Phase‑1 confusion PNGs fixed (white text on dark cells); HOG shrimp-correct **26**, CNN **28**. |
| 2026-12-08 | Parallel retrain plan: **HOG done** (test ≈0.703 / F1 ≈0.555); **CNN done** (test ≈0.880 / F1 ≈0.826, 11-class Lab/fallback ONNX); **YOLO expanded** (val mAP50≈0.611 / mAP50-95≈0.415 on 2233 frames). |
| 2026-12-08 | Raw COCO installed from Downloads ZIPs: Ikan → `data/external/ikan-hias/`, AquariumAI → `aquariumai/`, AquaAI FW selective → `aquaai-fresh-water/` (~1078 images). YOLO retrain unblocked; still exclude AquaAI ADF. |
| 2026-12-08 | After HOG+CNN chats: report/slides Phase‑2 table updated to full-manifest **HOG 0.703 / 0.555** and **CNN 0.880 / 0.826** (Lab export already shipped in CNN commit). |
| 2026-12-10 | **Phase 2 raw-frame rebuild.** The Dec 8 archive passed the raw crop check on 2,470 of 5,270 rows. All 5,271 rebuilt crops passed. The rebuild removed inventory fallbacks for the three Roboflow sources and bypassed the partner fallback because partner raw frames were present. All 760 held-out rows kept their assignments. The rebuild recovered one AquaAI Fresh Water Endler training crop and dropped no rows. |
| 2026-12-10 | **Phase 2 retrain.** Both models used seed 42 and the verified manifest. Test accuracy and macro-F1 were **0.586 and 0.479** for HOG+SVM, and **0.829 and 0.790** for ResNet-18. The Lab retains both previous montage sets alongside the rebuilt examples. |
| 2026-12-07 | **Course rubric** can be met with classical + deep **classification** compare (Phase‑1 + Phase‑2 crops) without a detector; **product** still wants detect→care guide. Detector was deferred for rubric, then shipped YOLO evening of 12/7. |
| 2026-12-07 | Scan UX prefs: expand CNN/HOG/ONNX **once** at first mention (no repeat expansions); **no em dashes** in Scan copy; **Random gallery** button; mobile = Random with Run/Upload/Clear on preview card; desktop = Run group under quick-steps. |
| 2026-12-07 | Partner Ikan/AquariumAI/AquaAI imports left **retrain to teammate**; Phase‑2 published metrics stayed post-Ikan until parallel CNN/HOG chats (evening). |
| 2026-12-07 | **Slides:** blackwater-tank PPTX via `scripts/build_presentation_pptx.py` (site gradient/caustics, tea/amber bands, big frog mark on cover). Six timed sections from course outline. |
| 2026-12-07 | **Report:** IEEE two-column ≤8 pages; abstract ~300 words; required sections + Related Work/Method from `project_559_guide.md`. Rebuild: `build_report_docx.py` / `build_ieee_pdf.py`. Authors still open. |
| 2026-12-07 | **Submission package:** source, report, presentation, data/results, contributions as `tannins_submission/` + `tannins_submission.zip`. Do **not** ship assignment instruction md/txt or `format.zip`. HA parity refs: sibling `CS559_HA1_*` / `HA2_*` / `HA3_*`. |
| 2026-12-07 | **Voice / copy (site + slides + report):** no **em dashes**; de-sloppify; no AI-isms / chatbot tone / common AI conventions; prefer **brief, plain, digestible** language anyone can get. Expand a technical term **once** with a short human gloss (CNN/HOG/ONNX), then use the short form. Avoid filler subtext and extra sentences. Site/slides: whole simple sentences. Report: same anti-slop bar (clear academic prose, not AI filler). Originated Scan 12/7 (“simpler, humanlike… prefer plainer… avoid unnecessary subtext”; “de-sloppify”; “NO EM DASHES”; restore acronym+brief explain). |

### Taxonomy / training classes (canonical)

Source of truth: `src/data/labelClasses.json`.

- Label UI uses full `id`s (including `dumbo_guppy`, sexed guppies, unsexed `guppy`).  
- Training / detector heads should use `classifierId` (`male_guppy` / `female_guppy` / `dumbo_guppy` / unsexed `guppy` → shared **`guppy`**; Endler stays `endler_guppy`).  
- Care redirects use `careGuideSlug` (male/female/dumbo/unsexed → shared `guppy` guide; Endler has its own slug).  
- Live Scan detector class list lives in `public/models/yolov8n_detect.json` (must match the exported YOLO head). Crop ResNet meta remains `public/models/resnet18_detect_multiclass.json` for Lab / fallback.

---

## Implementation plan (suitable order)

Aligned with course guide: classical baseline + deep model, train/val/test, metrics, ablations, failure cases, ≤8‑page IEEE report, 6‑min talk.

### Done (foundation)

- [x] Site scaffold, care-guide draft pages, Lab with phase‑1 results  
- [x] Phase‑1 frog vs shrimp: HOG+SVM + ResNet‑18, ONNX Scan (2-class)  
- [x] Partner ingest (Adelina taxonomy + boxes)  
- [x] `/label` tool; **302/302** owner frames boxed; showcase published  
- [x] **A1** Detection crop dataset rebuilt from annotated frames. **5,271 verified crops from 2,233 frames across 11 classes** in `detect_manifest.csv`. AquaAI ADF remains held out.
- [x] **A2** HOG+SVM on verified crops. Validation selected RBF with C=10 and balanced class weights. Test accuracy **0.586** and macro-F1 **0.479** in `ml/results/detect_hog_train.json`.
- [x] **A3** ResNet-18 on verified crops. Validation selected epoch 8. Test accuracy **0.829** and macro-F1 **0.790** in `ml/results/detect_cnn_train.json`. The 11-class ONNX export serves the Lab and Scan fallback.

- [x] **A4** Scan → standalone care guide click-through  
- [x] **Live Scan = multi-class crop ONNX** (`resnet18_detect_multiclass_int8.onnx`) — Lab / fallback; not frog-vs-shrimp-only  
- [x] **Live Scan = YOLOv8n detector ONNX** (`yolov8n_detect_int8.onnx`) — real boxes + species → care guide  

### Due-today build order (active)

1. ~~A1–A4 + multi-class Scan ONNX~~ done.  
2. ~~YOLO nano fine-tune + Scan wire-up~~ done; ~~expanded Ikan/AquariumAI/AquaAI retrain~~ done (val mAP50≈0.611; Endler still weak).  
3. ~~**A5**~~ Report + real PPTX + contributions; HA-style package via `scripts/build_submission_package.py` → `tannins_submission/` + `tannins_submission.zip` + live mirror at `public/submission/` (site **Submit** tabs, `#/submit`). **Do not ship course `format.zip`** — unzip to `docs/ieee_format/` locally to format the final PDF/DOCX. Fill author names before Canvas upload.  

### Deferred if time dies (explicit)

- Full **YOLO polish** (longer train / tuning beyond expanded nano pass)  
- **More fish data** collection / public licensed sets (Endler support still tiny)  
- **Ghost shrimp** and **pinocchio shrimp** (wishlist classes — not in taxonomy training yet)  
- Care-guide **fact-check** against primary sources  
- **License deep-clean** (Roboflow + per-observation iNaturalist) before relying on a public dump  

### Cut from due-today scope (could implement later — not forgotten)

These fit the product/rubric but were **not** scheduled for tonight so the submission stays shippable:

- Longer YOLO / heavier detectors; richer full-frame mAP studies beyond the nano baseline  
- Multi-seed / k-fold for detection models  
- HSV/LAB classical variants  
- Crop-vs-full-frame **classification** ablation as its own experiment chapter  
- Partner raw **re-review** pass (clear all seeded flags)  
- Microfauna / pest scan path  
- Separate care-guide **domain** (vs same-origin full-page routes)  
- In-browser HOG  
- Molly + other missing species; morph-level shrimp/frog labels  

### Explicitly not the primary path anymore

- Shipping Scan as frog-vs-shrimp only.  
- Treating detection as a vague “optional extension” while classification is the product.  

---

## Doc map (what to trust)

| Doc | Role | Trust for current goal |
| --- | --- | --- |
| **`docs/PRODUCT.md` (this file)** | Product + clarifications + plan | **Primary** |
| `docs/DATASETS_AND_SPECIES.md` | Ingested / candidate datasets; trained vs guide-only species | Data coverage |
| `TODO.md` | Checkbox backlog | Status tracking; keep in sync with this file |
| `README.md` / `ml/README.md` | How to run Phase 1 | Accurate for Phase 1; may still say frog/shrimp product language until rewritten |
| `docs/project_checkin1/response1.*` | Check-in snapshot | **Historical / partly stale** (boxes “none yet”, other species “0”) |
| `docs/class_project_instructions.*` | Official due date / deliverables | Rubric |
| `docs/project_559_guide.*` | Instructor how-to deck | Methods / report advice |
| `docs/ai_tool_log.md` | AI disclosure chronology | History, not product truth |

---

## Open questions (not yet decided)

- ~~Detector architecture choice~~ → **YOLOv8n fine-tune** chosen and shipped on Scan; crop CNN remains Lab.  
- Whether care guides stay on the same GitHub Pages host at `/guides/<slug>` (standalone full pages) vs a wholly separate site/domain. **Decision so far:** standalone *destination* on click — same origin full-page routes are OK if they feel like leaving Scan.  
- Which species ship in v1 given class imbalance (neo/ADF dominate; some fish classes are small).  
- Partner morph specificity for remaining collection (e.g. gray zebra danio vs fancy; molly still missing).  

---

## Doc maintenance (keep these in sync)

When product decisions or major milestones happen, update in this order:

1. **`docs/PRODUCT.md`** — clarifications + plan (this file)  
2. **`TODO.md`** — checkbox status  
3. **`README.md`** — user-facing product one-liner + how to run (not a full plan dump)  
4. **`docs/ai_tool_log.md`** — short dated entry when AI helped with a chunk of work  
5. **`ml/README.md` / `data/README.md`** — only when pipeline or dataset facts change  

Do **not** rewrite check-in responses for day-to-day tracking (historical snapshot).
