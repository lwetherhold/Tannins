# Tannins: Multi-Species Aquarium Animal Identification for Ethical Care Guidance

**How to view:** open `tannins_ieee.docx` in Word, read this markdown / the live **Submit → Full report** tab, or compile `tannins_ieee.tex`.  
**Final graded PDF:** still use the course IEEE template under `docs/ieee_format/format/` (≤8 pages) if Canvas requires the official look.

**Authors:** [Your full name], Adelina [Last name]  
**Course:** CS 559 Visual Perception and Learning  
**Live site:** https://lwetherhold.github.io/Tannins/ · Submit package: https://lwetherhold.github.io/Tannins/#/submit  

---

## Abstract (≈180 words)

Aquarium keepers often receive incomplete or misleading species advice from retail sources. We present *Tannins*, a web application that identifies aquarium animals in a photograph and redirects the user to a standalone ethical care guide. We first complete a Phase-1 classical-versus-deep comparison on whole-image African dwarf frog vs. Neocaridina shrimp classification (302 images): HOG+SVM reaches 68.9% test accuracy (macro-F1 0.60), while fine-tuned ResNet-18 reaches 91.1% (macro-F1 0.90) under a near-duplicate-aware train/val/test split. We then extend toward the product goal—multi-species identification—using 1,300 padded ground-truth crops from 421 owner and partner frames spanning 11 classifier classes. On the same crop split, multi-class HOG+SVM is weak under severe imbalance (56.8% accuracy, macro-F1 0.17), while ResNet-18 achieves 87.3% accuracy and macro-F1 0.83. The multi-class crop model is exported to ONNX for in-browser Scan inference with click-through care guides. Limitations include class imbalance, GT-crop rather than full-frame detection metrics, and unfinished species coverage.

**Keywords:** aquarium species recognition, HOG+SVM, ResNet-18, transfer learning, ethical husbandry, ONNX

---

## 1. Introduction

Misidentified livestock and shop-card husbandry contribute to poor welfare in home aquaria. Tannins aims to map a tank photograph to species identities and then to *standalone* care-guide pages (not an embedded panel inside the scanner UI). Ideal inputs are single, centered individuals; real photos often contain clutter and multiple animals, so localization-aware modeling is required.

This report covers (i) a Phase-1 frog-vs-shrimp baseline comparing HOG+SVM and ResNet-18, and (ii) a multi-species crop classification stage that supports live Scan predictions beyond binary frog/shrimp.

---

## 2. Task Description

| Item | Definition |
| --- | --- |
| Input | RGB photo of an aquarium animal or tank scene |
| Output | Species label(s) + confidence; open matching care guide |
| Learning | Supervised; Phase 1 binary whole-image; Phase 2 multi-class padded crops |
| Taxonomy | Partner fish-detect classes + Neocaridina; `classifierId` merges (dumbo→male guppy); Endlers separate |
| Deploy | React + GitHub Pages; ONNX Runtime Web; `/label` annotation tool |

---

## 3. Major Challenges and Solutions

1. **Labeling / multi-animal frames** — Built `/label` (per-box class, hotkeys, padded crops); boxed 302 owner frames; ingested partner boxes.  
2. **Taxonomy** — `src/data/labelClasses.json`; preserve original ids on disk.  
3. **Leakage** — Near-duplicate grouping for Phase-1 splits.  
4. **Imbalance** — Class weights / balanced SVM; report macro-F1.  
5. **Browser size** — int8 ONNX (~11 MB); full YOLO deferred.  
6. **Care UX** — Full-page / new-tab guides from Scan.

---

## 4. Method

### 4.1 Phase 1 — Whole-image frog vs shrimp
HOG (9 orientations, 8×8 cells) + linear SVM (val-selected). ResNet-18 ImageNet init, AdamW, cosine LR, augmentation, class weights; best epoch by val macro-F1.

### 4.2 Phase 2 — Multi-species padded crops
10% padded GT crops from owner + partner frames; frame-grouped 70/15/15 split. Classical: multi-class HOG+SVM. Deep: ResNet-18, 8 epochs, lr \(3\times10^{-4}\); test once at best val epoch. Export ONNX for Scan.

---

## 5. Experiments

### 5.1 Dataset description
- **Phase 1:** 302 images (103 ADF / 199 neo), 244 groups, seed 42, ~70/15/15.  
- **Phase 2:** 1,300 crops / 421 frames; train/val/test = 905/182/213; 11 classes (ADF, neo, betta, guppies, Endler, platy, tetras, kuhli, zebra danio).

### 5.2 Evaluation metrics
Accuracy, macro-F1, per-class P/R, confusion matrices; Phase-1 accuracy 95% CI. mAP deferred (not a sliding-window detector yet).

### 5.3 Major results

| Model | Test accuracy | Macro-F1 |
| --- | ---: | ---: |
| Phase 1 HOG+SVM | 0.689 | 0.602 |
| Phase 1 ResNet-18 | 0.911 | 0.900 |
| Phase 2 crop HOG+SVM | 0.568 | 0.165 |
| Phase 2 crop ResNet-18 | **0.873** | **0.825** |

Reproduce: `python ml/prepare_dataset.py` … Phase-1 pipeline; `python ml/prepare_detection_dataset.py`, `train_detect_hog_svm.py`, `train_detect_cnn.py`. Site numbers: `src/data/labResults.json`, `ml/results/detect_*_train.json`.

### 5.4 Analysis
Deep models dominate both stages. Crop HOG collapses under minority fish classes. GT crops help ID but overstate full-frame detector performance. Domain shift (owner vs partner) remains.

**Success / failure (qualitative):** Success on clear neo/ADF crops and many partner fish crops; failures on rare classes (Endler, golden tetra, etc.) and cluttered whole-tank uploads without a tight subject.

---

## 6. Conclusion

Tannins delivers a reproducible classical vs deep Phase-1 baseline and a multi-species crop classifier wired to ethical care guides. Future work: full-frame detection (mAP), more balanced data (celestial pearl danio; deferred ghost/pinocchio shrimp), multi-seed eval, and care-guide fact-checking.

---

## References (≥5)

1. N. Dalal and B. Triggs, “Histograms of oriented gradients for human detection,” CVPR, 2005.  
2. K. He et al., “Deep residual learning for image recognition,” CVPR, 2016.  
3. J. Deng et al., “ImageNet: A large-scale hierarchical image database,” CVPR, 2009.  
4. C. Cortes and V. Vapnik, “Support-vector networks,” *Machine Learning*, 1995.  
5. ONNX Runtime documentation, Microsoft.  
6. S. van der Walt et al., “scikit-image: image processing in Python,” *PeerJ*, 2014.  
