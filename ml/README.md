# Tannins ML pipeline

Phase 1: frog vs shrimp (African dwarf frog vs Neocaridina). A classical baseline (HOG + SVM) is compared
with a fine-tuned ResNet-18 on the same photos and the same split. Training, evaluation, and visualization
are separate scripts. Run them from the repo root, in order.

## Setup

```bash
pip install -r ml/requirements.txt
```

`requirements.txt` installs the CPU build of PyTorch from PyPI. A GPU is not needed: the whole pipeline runs on
a laptop CPU, and ResNet-18 trains at roughly 30 to 40 seconds per epoch on this dataset.

## Data

The project is self-contained. Resized photos (longest side 384 px, about 10 MB total) are in `data/images/`, with
sources and licenses in `data/README.md`. You do not need the original photos to reproduce the results.

`make_data.py` is only for rebuilding `data/images/` from the originals (the CS 559 HA1 folder next to this repo,
or `TANNINS_SOURCE_DIR`). Skip it if `data/images/` already exists.

## Run

```bash
python ml/prepare_dataset.py        # 1. labels from filenames, near-duplicate groups, train/val/test split
python ml/train_hog_svm.py          # 2. HOG + SVM: sweeps, sensitivity, learning curve (train + val only)
python ml/evaluate.py               # 3. score HOG + SVM on the test split
python ml/run_cnn_experiments.py    # 4. ResNet-18: learning-rate sweep, then ablation (train + val only)
python ml/evaluate_cnn.py           # 5. score the ResNet-18 runs on val and test
python ml/export_site.py            # 6. write src/data/labResults.json and public/examples/ for the website
python ml/visualize.py              # 7. figures for the report (ml/figures/)
python ml/export_onnx.py            # 8. ONNX for the Scan page (public/models/, ~11 MB int8)
python ml/ingest_partner.py         # optional: Adelina fish-detect crops -> data/images/
python ml/export_label_crops.py     # optional: export padded crops from ml/labels/boxes.json
python ml/fetch_ikan_hias.py        # optional: Roboflow Ikan Hias v2 COCO -> data/external/ikan-hias/
python ml/ingest_ikan_hias.py       # optional: boxes + rf_ikan_* crops (guppy/neon_tetra/platy)
python ml/fetch_aquariumai.py --version 2  # optional: AquariumAI v2 COCO -> data/external/aquariumai/
python ml/ingest_aquariumai.py      # optional: ADF/betta/guppy boxes + rf_aquariumai_* crops
python ml/audit_aquariumai_near_dups.py
python ml/fetch_aquaai_fresh_water.py --version 1  # optional: AquaAI Fresh Water v1 COCO (selective extract)
python ml/ingest_aquaai_fresh_water.py  # optional: taxonomy-mapped boxes + rf_aquaai_* crops
python ml/audit_aquaai_fresh_water_near_dups.py

# Detection path (Lab): GT padded crops → classical HOG+SVM + ResNet multi-class
python ml/prepare_detection_dataset.py   # rebuild crops from annotated frames and preserve existing splits
python ml/verify_detection_crops.py      # require every manifest row to pass the raw-frame pixel check
python ml/train_detect_hog_svm.py
python ml/train_detect_cnn.py            # ResNet-18; val macro-F1 checkpoint
python ml/export_detect_onnx.py          # crop CNN ONNX (Lab / Scan fallback)
python ml/plot_detect_cnn_examples.py --refresh  # sample correct/incorrect test predictions and render figures
python ml/export_detect_site.py          # Lab Phase-2 JSON and three montage sets

# Scan detector: fine-tune YOLO nano on full frames + boxes
python ml/export_yolo_detect.py     # owner+partner+Ikan+AquariumAI+AquaAI FW (fails if raw missing; no ADF)
python ml/train_yolo_detect.py      # YOLOv8n fine-tune → ml/models/yolo_detect/
python ml/export_yolo_onnx.py       # browser ONNX + meta → public/models/yolov8n_detect*
```

Common guppies train as shared `classifierId` `guppy` (male/female/dumbo/unsexed); Endlers stay separate.
`prepare_detection_dataset.py` freezes prior owner/partner/**ikan**/**aquariumai** rows+splits when AquaAI Fresh Water is added;
AquaAI Fresh Water variants share one `original_group_id` split unit.
**Live Scan** uses the YOLO detector ONNX; crop ResNet stays Lab history (+ Scan fallback if YOLO fails to load).
The Lab and Scan fallback use the **11-class** crop ResNet trained on the December 10 raw-frame rebuild (`resnet18_detect_multiclass*`). The manifest has 5,271 crops from 2,233 frames and preserves the 760-row test split. It includes a shared guppy class, separate Endlers, and celestial pearl danio.




Steps 1 to 3 are enough for the baseline alone. `run_cnn_experiments.py` takes about 40 minutes on a CPU
(9 runs of 10 epochs). It skips runs that already finished, so you can stop and resume it. Use `--force` to retrain.
To train a single ResNet-18 configuration: `python ml/train_cnn.py --name demo --lr 3e-4 --epochs 10`.

| Script | Reads | Writes |
| --- | --- | --- |
| `common.py`, `cnn_common.py` | nothing (shared paths, labels, features, model code) | nothing |
| `make_data.py` (optional) | original photos | `data/images/`, `data/SOURCES.md` |
| `prepare_dataset.py` | `data/images/` | `splits/manifest.csv`, `splits/summary.json` |
| `train_hog_svm.py` | manifest, train + val images | `models/hog_svm.joblib`, `results/train_summary.json` |
| `evaluate.py` | HOG model, **test** images | `results/test_metrics.json` |
| `train_cnn.py` | manifest, train + val images | `models/cnn_<run>.pt`, `results/cnn/<run>_history.json` |
| `run_cnn_experiments.py` | manifest, train + val images | `results/cnn/experiments.json` |
| `evaluate_cnn.py` | CNN checkpoints, val + **test** images | `results/cnn/cnn_eval.json` |
| `export_site.py` | `results/` JSON | `src/data/labResults.json`, `public/examples/` |
| `visualize.py` | `results/` JSON | `figures/*.png` |
| `export_onnx.py` | `models/cnn_lr_0.0003.pt` | `public/models/resnet18_adf_neo_int8.onnx` (+ meta JSON) |

## Protocol

- Labels come from filename prefixes (`own_frog*`, `frog_inat*` are adf; `own_shrimp*`, `neo_inat*`, `rf_neo*` are neo).
  Frogs are confirmed as African dwarf frogs and shrimp as Neocaridina skittles. Nobody hand-checked every photo.
- Phase 1 here is **classification only** (frog vs shrimp); mAP does not apply. Top-5 is meaningless with 2 classes.
  Bounding boxes now exist (`ml/labels/boxes.json` + partner annotations) for the **detection → care guide**
  product path documented in `docs/PRODUCT.md`. The Lab scripts below still evaluate the Phase‑1 classifiers.
- Near-duplicates (identical files, or 8x8 average hash within 5 bits) are grouped and kept in one split.
  The split is greedy and stratified at group level, seed 42, targeting 70 / 15 / 15.
- Hyperparameters, the best epoch, and the final settings are chosen on validation only. The test split is read
  by `evaluate.py` and `evaluate_cnn.py`. Test scores of ablation variants are reported but never used to choose.
- HOG + SVM sweeps kernel, C, feature standardization, class weights, HOG cell size, and orientation bins.
  ResNet-18 sweeps the learning rate, then ablates augmentation, color jitter, pretraining, backbone freezing,
  input size, and class weights, one at a time.

## Limits to keep in mind

- The test split has 45 images and validation has 46, so every score moves a lot. Accuracy confidence intervals
  are about 25 points wide. One seed per run.
- Personal photos may come from the same tank sessions. Grouping only catches near-duplicates, not every
  same-session shot, so scores can still be optimistic.
- Public iNaturalist and Roboflow photos are pooled with personal photos. Their licenses are noted in
  `data/README.md`, and the Roboflow license has not been verified.
