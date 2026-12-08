# Tannins: Multi-Species Aquarium Animal Identification for Ethical Care Guidance

**Official IEEE two-column:** open `tannins_ieee.docx` (built from course `trans_jour.docx`) or `tannins_ieee.pdf` (from IEEEtran LaTeX). Rebuild with `python scripts/build_report_docx.py` and `python scripts/build_ieee_pdf.py`. Target: **≤8 pages**, 12 pt, single spacing, two-column.

**Authors:** [Your full name], Adelina [Last name]  
**Course:** CS 559 Visual Perception and Learning  
**Live site:** https://lwetherhold.github.io/Tannins/ · Submit: https://lwetherhold.github.io/Tannins/#/submit  

---

## Abstract (≈300 words)

Pet-store care cards often give incomplete or wrong advice about aquarium animals. Keepers then buy the wrong species, mix incompatible fish, or follow husbandry that harms welfare. Tannins is a web application that takes a tank photograph, predicts which animals are present, and opens a standalone ethical care guide for each prediction. The product goal is multi-species identification with click-through care pages, not a binary frog-versus-shrimp demo. Clear photos of one centered animal work best, but real uploads are often cluttered and may contain several animals, so localization matters.

This report follows the CS 559 comparative plan: at least one classical baseline and one deep model under a shared split discipline. Phase 1 is whole-image binary classification of African dwarf frog versus Neocaridina shrimp on 302 images (103 frog, 199 shrimp). Near-duplicate photos are grouped so the same shot cannot leak across train, validation, and test. Classical features use Histogram of Oriented Gradients (HOG) with a linear support vector machine (SVM). The deep model is ResNet-18 fine-tuned from ImageNet. On the held-out test set, HOG+SVM reaches 68.9% accuracy (macro-F1 0.60) while ResNet-18 reaches 91.1% accuracy (macro-F1 0.90). We report confidence intervals, confusion matrices, learning curves, HOG hyperparameter sensitivity, and CNN ablations.

Phase 2 uses padded ground-truth crops from the full detect manifest (5,270 crops, 2,232 frames, 11 classes after Ikan/AquariumAI/AquaAI imports; AquaAI ADF held out). Multi-class HOG+SVM reaches 70.3% accuracy and macro-F1 0.55. Crop ResNet-18 reaches 88.0% accuracy and macro-F1 0.83. Live Scan also runs a fine-tuned YOLOv8n detector in ONNX so the browser draws boxes and opens care guides. Limits include class imbalance, domain shift, and the gap between crop ID scores and full-tank detection difficulty.

**Keywords:** aquarium species recognition, HOG+SVM, ResNet-18, YOLO, transfer learning, ethical husbandry, ONNX

---

## 1. Introduction

Home aquaria depend on correct species identity. Mislabels and shop-card care text lead to poor stocking, bad water chemistry targets, and avoidable animal stress. A keeper who thinks a Xenopus frog is an African dwarf frog, or who stocks Endlers as if they were ordinary guppies, can create welfare problems that are hard to reverse. Computer vision can help if that keeper can upload a phone photo and reach a trustworthy care page instead of a marketing card.

Tannins is built for that path: photograph in, species prediction out, then a full care-guide page as a separate destination (not a panel trapped inside the scanner). The site is public on GitHub Pages. Scan runs models in the browser through ONNX Runtime Web. Lab shows the classical versus deep numbers the course requires. Guides are standalone routes so the product story stays clear: identify, then teach.

The course asks for a classical versus deep comparison with a clear experimental protocol. The instructor guide emphasizes train/validation/test discipline, convergence curves for deep models, hyperparameter sensitivity for classical models, quantitative tables, qualitative failure cases, and ablation for deep networks. We treat Phase 1 frog-versus-shrimp recognition as the graded Lab baseline that satisfies that compare. The product path is multi-species detection and identification with care redirects. Ideal inputs are single centered individuals. Multi-animal and cluttered tanks are expected and must be handled, which motivates box labels, crop classification, and a live detector.

**Contributions.** (1) A reproducible Phase-1 HOG+SVM versus ResNet-18 comparison with near-duplicate-aware splits, curves, sensitivity, ablation, and failure analysis. (2) A multi-species crop pipeline grounded in hand boxes and partner annotations, with classical and deep crop models under the same frame-grouped splits. (3) A public web app that runs ONNX models in the browser and opens standalone care guides, including a YOLO detector on Scan. (4) Tooling for labeling (/label), package export, and a live Submit mirror so graders can inspect figures, boxes, and code without hunting through the repo.

---

## 2. Related Work

Hand-crafted descriptors such as HOG remain a standard classical baseline for recognition when paired with linear or kernel SVMs [1], [4]. Before deep learning dominated vision benchmarks, sliding-window or whole-image HOG+SVM systems were common for pedestrian and object cues. We keep that classical line because the course explicitly asks for a classical versus deep compare, not a deep-only demo.

Deep residual networks trained on ImageNet transfer well to small domain datasets when fine-tuned carefully [2], [3]. ResNet-18 is small enough to export and run in a browser after quantization, which matters for a static Pages deploy. Larger backbones might raise accuracy a few points but would fight the size budget.

For localization, modern one-stage detectors such as YOLO provide real-time boxes [7], [8]. We use a small YOLOv8n model for browser-friendly ONNX export rather than a heavy two-stage detector. ONNX Runtime enables client-side inference without a GPU server [5]. Scientific image tooling (scikit-image, OpenCV, PyTorch) supports both classical and deep pipelines [6].

Aquarium photos are not clean ImageNet crops. Glass reflections, plants, driftwood, and uneven lighting create clutter. Class counts are skewed toward common shrimp and livestock fish. Public datasets can also mix look-alike species under one label, which is why we held out contaminated AquaAI frog frames. Those domain facts shape every design choice below.

---

## 3. Task Description

| Item | Definition |
| --- | --- |
| Problem level | High-level recognition (and detection for live Scan) |
| Learning | Supervised multi-class; Phase 1 is binary whole-image |
| Input | RGB photo of an aquarium animal or tank scene |
| Output | Species label(s) with confidence; open matching care guide |
| Taxonomy | Partner fish-detect classes + Neocaridina; training uses `classifierId` merges (dumbo guppy → male guppy); Endlers stay separate; original ids kept on disk |
| Deploy | React + GitHub Pages; ONNX Runtime Web; `/label` annotation tool |

Phase 1 expected output is a single class label for a whole resized image. Phase 2 Lab output is a class label for a padded crop. Live Scan output is one or more boxes with class labels and care-guide links.

In course terms this is a supervised high-level recognition problem, with a detection front end on the live path. We are not solving low-level filtering or generative editing. The comparative core is classification: classical HOG+SVM versus deep ResNet. Detection is included because the product needs boxes on cluttered tanks, and because the guide lists detection as a standard high-level vision topic when localization is required.

---

## 4. Major Challenges and Solutions

1. **Labeling cost and multi-animal frames.** Built a local `/label` tool with per-box classes, hotkeys, and padded crop export. Completed boxes on 302 owner frames and ingested partner boxes.  
2. **Taxonomy consistency.** Canonical classes live in `src/data/labelClasses.json`. Training merges look-alikes via `classifierId` while preserving original ids.  
3. **Train/test leakage.** Phase 1 groups near-duplicates (average hash) into one split so copies of the same photo cannot appear in both train and test.  
4. **Class imbalance.** Shrimp and common fish dominate counts. We use class weights / balanced SVM options and report macro-F1, not accuracy alone.  
5. **Browser size and latency.** Export int8 ONNX for Pages. Live Scan uses YOLOv8n ONNX for boxes; crop ResNet remains Lab / fallback.  
6. **Care UX.** Guides are full-page routes (including new-tab) so Scan never embeds the guide.  
7. **Contaminated public labels.** AquaAI “African dwarf frog” frames are held out of training after spot-checks suggested Xenopus contamination.

---



### 4.1 Practical tooling notes

Building `/label` was as important as picking ResNet. Without fast box editing, hotkeys, and crop export, Phase 2 would have stalled on annotation cost. The tool stores boxes in JSON, preserves original class ids, and feeds `prepare_detection_dataset.py`. Partner annotations arrive in a compatible schema so we merge instead of redraw. The public label showcase then proves the boxes exist for graders without shipping every raw megabyte of training imagery.

Browser deployment forced other practical choices. A Python server model would be easier to update, but Pages hosting and offline classroom demos favor ONNX in the browser. That constraint selected ResNet-18 and YOLOv8n over heavier families. Int8 export is not free accuracy-wise, yet it is the difference between a clickable demo and a multi-hundred-megabyte download.

### 3.1 Product constraints on the learning task

Care guides must open as standalone destinations. That product rule does not change the loss function, but it changes how we present outputs: Scan returns labels and links, not a paragraph of care text inline. Taxonomy merges (dumbo into male guppy for training) keep the head small while still sending users to the right guide slug. Endlers stay separate because husbandry and appearance differ enough that merging would teach the wrong care page.

Ideal photos are one centered individual. We still evaluate on messier images because that is what users upload. The gap between ideal and real is exactly why detection belongs on the live path even when classification alone can satisfy a rubric.

### 6.5 Threats to validity

Results depend on seed 42 splits and single-run deep training for several ablations. Small validation sets make hyperparameter winners noisy. Partner and owner domains are not randomly mixed in equal proportion. Public dataset labels can be wrong, which we only partially catch through spot checks. ONNX export and browser preprocessing may differ slightly from PyTorch eval, so Lab numbers and Scan feelings can diverge on edge images.

These threats do not erase the main Phase 1 finding that ResNet beats HOG by a wide margin, nor the Phase 2 finding that macro-F1 requires a deep crop model. They do mean we should not oversell absolute percentages as final biology-grade identifiers.

The Lab page remains the graded home for classical versus deep numbers, including confusion matrices and curves linked from this report. Scan remains the product home for boxes and care redirects. Keeping those roles separate prevents the demo from hiding weak baselines and prevents the Lab from pretending crop accuracy is already full-tank detection. That separation is a writing choice as much as an engineering choice: the course wants solid statements about what was measured.


## 5. Method

### 5.1 Preprocessing and features

We follow the course guidance on preparing visual data before learning. Phase 1 images are loaded and resized so the longest side is 384 px, which keeps file sizes small while preserving enough shape for both HOG and a compact CNN. Deep training normalizes pixels with ImageNet mean and standard deviation. Classical Phase 1 converts to grayscale before HOG so gradient features are less tied to tank color casts.

HOG uses 9 orientation bins, 8×8 pixel cells, and 2×2 cells per block. That setting is a common default for small animal photos and was kept fixed while we swept SVM hyperparameters on validation. Crop pipelines extract each ground-truth box with a 10% pad so a little background context remains. Deep models use random horizontal flips and color jitter during training. We did not require exotic color-space features for the graded compare, but HSV/LAB variants remain optional future ablations.

### 5.2 Phase 1: Whole-image frog vs shrimp

HOG features feed a linear SVM. We select C and class-weight options on the validation split only. The deep model is ResNet-18 with ImageNet initialization, AdamW, a cosine learning-rate schedule, augmentation, and class weights. Epoch choice uses validation macro-F1. The held-out test set is scored once after selection so we do not tune on test.

This design matches the guide's comparative strategy: one classical recognition baseline (HOG+SVM) and one deep recognition model (CNN), evaluated under the same split discipline with both quantitative tables and qualitative failure views.



### 5.2.1 Classical pipeline details

HOG turns each grayscale image into a stacked descriptor of local gradient histograms. That representation is sensitive to silhouette and edge structure, which helps separate a pale frog body from a shrimp outline when the animal is large in frame. It is weaker when the subject is tiny, translucent, or buried in plants. The linear SVM then finds a hyperplane in that feature space. We sweep C on validation and keep the setting with the best validation macro-F1, breaking ties toward simpler models when scores are equal.

For multi-class crops the classical path becomes one-vs-rest or multi-class SVM over eleven labels. Rare classes then suffer because HOG+SVM has no shared visual prior like ImageNet. That is exactly why the deep crop model is needed for the product taxonomy even though classical methods remain required for the course compare.

### 5.2.2 Deep pipeline details

ResNet-18 provides residual blocks that train stably on small data when pretrained weights are available. We fine-tune with AdamW and a cosine schedule so the learning rate decays smoothly. Class weights push the loss to care about minority frog or fish examples instead of only shrimp accuracy. Augmentation (flips and color jitter) reduces memorization of tank background color. Epoch selection uses validation macro-F1 rather than training loss, which is the guide's recommended way to catch overfitting.

Export uses ONNX so the same weights can run in Lab visualizations and as a Scan fallback when the detector is unavailable. Quantization keeps the download small enough for GitHub Pages.

### 6.3.2 Reading the quantitative gap

The Phase 1 gap (about 0.69 versus 0.91 accuracy, 0.60 versus 0.90 macro-F1) is large enough that we treat deep features as clearly stronger for this binary tank task. On the full Phase 2 manifest, crop HOG reaches about 0.70 accuracy and 0.55 macro-F1 while crop ResNet reaches about 0.88 / 0.83. Deep features still lead, especially on fairness across rare classes.

YOLO validation mAP on owner+partner boxes is useful for detector debugging but is not a substitute for the classification table above. Graders should read crop ID metrics and detector mAP as different questions: what is this crop, versus where are animals in a full frame.

### 6.4.2 Qualitative observations

Success panels usually show a high-contrast animal centered in frame with limited plant clutter. Failure panels often show Endlers confused with guppies, golden tetras underrepresented in training, or whole-tank uploads where the subject occupies only a few percent of the pixels. Reflections on glass create false edges that hurt HOG more than deep features, but deep models can still latch onto tank ornaments if they correlate with a class in the training set.

Those visuals are not decoration. The course guide says failure analysis demonstrates scientific rigor. We therefore state hypotheses and keep incorrect examples in the submission figures folder rather than only showing flattering successes.

### 5.3 Phase 2: Multi-species padded crops

Owner `boxes.json`, partner annotations, and later Roboflow imports produce padded crops. Frames are split about 70/15/15 so every crop from one frame stays in the same split. Classical baseline: multi-class HOG+SVM with a validation sweep over kernel, C, and balanced class weights (published full-manifest pick: RBF, C=10, balanced). Deep baseline: ResNet-18 fine-tuned on the same crops for 8 epochs (best epoch 8 by validation macro-F1). Crop models export to ONNX for Lab pages and Scan fallback.

### 5.4 Live Scan detector

YOLOv8n is fine-tuned on owner and partner boxes and exported to ONNX. The browser letterboxes the upload, runs non-maximum suppression, draws boxes, and opens care guides on click. Lab still owns the classical-versus-deep crop compare. Scan owns the product path of detect → guide.

---



### 5.5 Comparative strategy and hyperparameters

The instructor guide treats comparative evaluation as the heart of the project. We therefore keep Phase 1 and Phase 2 on shared split rules and report both models under their own best validation settings rather than a single shared hyperparameter. For HOG+SVM the main knobs are kernel type, regularization C, and whether class weights are balanced. For ResNet-18 the main knobs are learning rate schedule, epoch selection, augmentation, and whether the backbone starts from ImageNet. Ablations freeze or remove pieces of that deep recipe so we can show which choices actually move validation macro-F1.

We also separate training scripts from evaluation and visualization scripts. That matches the coding guidance in the course deck: self-contained reproduction, clear README notes, and no hidden test tuning. Metrics JSON files feed the Lab page so a grader can read numbers without re-running GPU jobs.

### 6.1.1 Data collection and annotation detail

Personal photos come from home tanks and staged livestock shots. Partner frames arrive with fish-detect style boxes and class names that we map into labelClasses.json. Public neo images and iNaturalist frogs/shrimp fill gaps for Phase 1. Later Roboflow-style imports (Ikan, AquariumAI, AquaAI freshwater) expand multi-species coverage for detector and crop retrain work. Those imports are tracked in docs/DATASETS_AND_SPECIES.md so trained versus guide-only species stay honest.

Annotation quality matters as much as model choice. The /label tool lets us draw multiple boxes on one frame, assign a class per box, copy boxes across similar shots, and export padded crops. Owner frames reached 302/302 boxed coverage for the original frog/shrimp set. Partner boxes were ingested rather than redrawn. Public showcase images are limited to labeled overlays so the submission package does not dump unlabeled raw folders.

### 6.4.1 Challenges overcome and remaining gaps

Limited labels forced a staged plan: binary whole-image first, then multi-species crops, then a live detector. Computational constraints pushed us toward ResNet-18 and YOLOv8n with int8 ONNX instead of larger serverside models. Domain gaps between owner tanks and partner livestock photos remain visible in error panels. Contaminated public frog labels were handled by exclusion rather than silent inclusion.

Those choices solve enough of the problem to ship a working site, but they do not finish the research agenda. Full-tank mAP on rare classes, multi-seed stability, and care-text fact-checking are still open. The future-work section returns to those points in the language of the course guide: challenges overcome, long-term impact for ethical aquarist tools, and promising directions such as better detectors and less annotation cost.



### 5.4.1 Detector training notes

YOLOv8n is trained on owner and partner boxes with a frozen frame split that matches the crop pipeline where possible. We keep the nano backbone so the ONNX file stays small enough for Pages. Training runs on CPU in this project environment, which limits epoch count and batch size; the reported validation mAP is therefore a practical checkpoint rather than an exhaustive detector bake-off. Class imbalance still shows up as weak rare-class AP, especially for elongated or uncommon fish.

At inference time the browser letterboxes the photo, runs the ONNX graph, applies NMS, and maps each surviving box to a care-guide slug. If YOLO fails to load, Scan can fall back to the crop CNN path so the page does not go blank. That fallback is a product safety net, not a claim that tiles equal a detector.

### 5.5.1 Why classical still matters here

It is tempting to ship only YOLO and ResNet. The course would still accept a deep model, but the learning goal is the comparison. HOG+SVM forces us to state what hand-crafted gradients can and cannot see in tea-stained tank water. When classical macro-F1 collapses on rare crops, that failure teaches more than a single deep number: it shows that shared visual priors and class balance dominate once the label set grows past frog-versus-shrimp.

Keeping classical scripts, figures, and Lab cards also makes the submission self-explanatory. A grader can open sensitivity plots without reverse-engineering a notebook. That packaging discipline matches the earlier HA workflow the team already used.

### 6.5.1 External data caution

Public Roboflow and similar exports accelerate coverage, but they are not free of risk. Augmented duplicates can leak across splits if stems are ignored. Class names can hide look-alike species. Our AquaAI frog holdout is one concrete example of refusing bad labels. The dataset tracker in the repo records what is ingested, what is held out, and what remains guide-only so the report does not silently inflate training claims.

## 6. Experiments

### 6.1 Dataset description

**Phase 1.** 302 images (103 African dwarf frog, 199 Neocaridina), 244 near-duplicate groups, seed 42, target fractions 70/15/15. Sources include personal photos, iNaturalist, and a small Roboflow Neocaridina set.

**Phase 2 crops (full detect manifest cited in tables).** 5,270 padded crops from 2,232 frames; train/val/test crops 3,752/758/760; 11 `classifierId` classes (African dwarf frog, Neocaridina, betta, guppy, Endler, platy, golden tetra, neon tetra, kuhli loach, zebra danio, celestial pearl danio). Sources include owner, partner, Ikan, AquariumAI, and AquaAI freshwater. AquaAI ADF remains held out.

**Annotations.** Owner frames boxed in `/label`. Partner fish-detect boxes ingested. Public showcase publishes labeled overlays only (no unlabeled dumps).

### 6.2 Evaluation metrics

Classification: accuracy, macro-F1, per-class precision/recall, confusion matrices. Phase 1 also reports a 95% accuracy confidence interval. Detection: validation mAP for YOLO is tracked separately from crop ID scores. We do not treat crop accuracy as full-frame mAP.

### 6.3 Major results

| Model | Test accuracy | Macro-F1 |
| --- | ---: | ---: |
| Phase 1 HOG+SVM | 0.689 | 0.602 |
| Phase 1 ResNet-18 | 0.911 | 0.900 |
| Phase 2 crop HOG+SVM (full manifest) | 0.703 | 0.555 |
| Phase 2 crop ResNet-18 (full manifest) | **0.880** | **0.826** |

Phase 1 confirms a large classical versus deep gap on the binary task. Phase-1 ResNet-18 test accuracy has a 95% bootstrap-style interval reported on the Lab page (about 82–98% on 45 test images), which reminds us that the absolute accuracy number is still noisy even when the deep model clearly leads. Phase 2 on the full post-AquaAI manifest still favors ResNet (best epoch 8 of 8). HOG is stronger than the early owner+partner-only baseline but trails on macro-F1 when rare classes matter. Lab Phase-2 now shows both retrained models together via `export_detect_site.py`.

**Four result types (course guide).** (1) Convergence: Phase-1 CNN train/val curves (`cnn_curves.png`) show validation macro-F1 rising then flattening, which we use to pick the checkpoint. (2) Hyperparameter sensitivity: HOG/SVM sweeps (`tuning_hog_svm.png`) vary C, kernel, and class weighting on validation. (3) Quantitative comparison: table above under each model's selected settings. (4) Qualitative visuals: success/failure grids and incorrect crop panels for visual diagnosis.

**Ablation.** Phase-1 CNN ablations (frozen backbone, training from scratch without ImageNet weights, smaller input, color-jitter on/off, and related variants) show that ImageNet initialization and fine-tuning matter most on this small set (`cnn_ablation.png`). Removing pretraining or freezing the backbone hurts validation macro-F1 far more than modest augmentation changes. That matches the guide's request to show that design choices are not cosmetic.

### 6.3.1 Experimental protocol (course guide)

We follow the instructor guide's experimental checklist. Deep models report training and validation curves so overfitting is visible. Classical models report validation score against key hyperparameters such as SVM C and kernel. Every selected model is summarized in one quantitative table under its best validation settings. Qualitative panels show where each stage succeeds or fails. For the CNN we also run ablations that remove or change one design choice at a time.

Splits are fixed before test scoring. Phase 1 uses near-duplicate groups so nearly identical photos cannot appear in both train and test. Phase 2 uses frame identity for the same reason on crops. We do not retune after looking at test. That protocol is boring on purpose: it is how the guide asks students to avoid self-deception.



### 6.3.3 Additional diagnostics

Learning curves for Phase 1 show the CNN validation macro-F1 climbing through early epochs and then leveling off, which is why we pick a mid-run checkpoint instead of the last epoch. HOG sensitivity plots show that extreme C values either underfit or overfit the small validation set; mid-range C with class weighting is the stable region. Ablation bars make the same point for deep models: take away ImageNet initialization or freeze the backbone, and the gap to the full fine-tune is obvious even on this tiny frog-versus-shrimp set.

Taken together, the diagnostics answer the course ask to diagnose algorithms rather than only publish a leaderboard cell. A reader can see whether a model is still learning, which knobs matter, and which failures are structural (rare classes, clutter) versus fixable with more of the same data.

### 6.4 Analysis


Transfer learning helps when minority aquarium classes are scarce. Class weighting improves fairness metrics relative to accuracy that only chases the majority shrimp class. Ground-truth crops simplify localization and can overstate how easy full-tank photos are. Owner tank shots and partner livestock shots still differ in background and framing. Failures concentrate on rare classes (Endler, golden tetra), low-contrast animals against plants, and busy whole-frame uploads.

**Failure hypotheses.** (a) Domain shift between sources. (b) Severe imbalance so rare classes get few training crops. (c) Reflections and occlusion in tanks. (d) Crop models scored on tight boxes while Scan users upload wide scenes (addressed partly by YOLO boxes). These hypotheses are meant to show scientific rigor, not to excuse errors.

**Implementation notes.** Training and evaluation scripts are separated (`prepare_*`, `train_*`, `evaluate_*`, `visualize.py`, export scripts). The public site reads JSON metrics and ONNX weights so graders can inspect results without re-running every experiment. Reproduce Phase 1 with `python ml/prepare_dataset.py` and the Phase-1 train/eval scripts. Reproduce crops with `python ml/prepare_detection_dataset.py`, `train_detect_hog_svm.py`, and `train_detect_cnn.py`. Site numbers live in `src/data/labResults.json` and `ml/results/detect_*_train.json`.

---



### 6.1.2 Split statistics and class balance

Phase 1 contains 103 frog images and 199 shrimp images before grouping. After near-duplicate grouping we have 244 groups. The target split fractions are 70% train, 15% validation, and 15% test. Because groups vary in size, exact image counts per split are close to those fractions rather than exact quotas. Seed 42 makes the split reproducible across machines.

Phase 2 crops in the published table use 3,752 train, 758 validation, and 760 test crops. Neo, neon tetra, and guppy dominate. Endler, golden tetra, and similar tail classes stay sparse, which still shows up in errors even after the larger import. More frames help common classes more than they fix the long tail.

### 6.2.1 Metric choices and what we avoid

Accuracy alone is misleading under imbalance, so macro-F1 is required in every table. Confusion matrices show which pairs swap. Phase 1 also reports a confidence interval on accuracy because the test set is only 45 images. Top-5 accuracy is irrelevant for binary Phase 1 and not meaningful for eleven classes when the useful question is whether the top-1 care guide is correct.

We avoid claiming full-frame detector performance from crop classification numbers. That claim would violate the spirit of the guide's call for honest evaluation metrics by task. Detection gets mAP/IoU style metrics; classification gets accuracy and F1; we keep them separate in Lab and in this report.

### 7.1 Impact and future directions (guide)

If Tannins works, a keeper spends less time trusting pet-store cards and more time reading species-appropriate care. That is a small but concrete welfare impact. Longer term, the same detect-to-guide pattern could extend to invertebrates, plants, or disease signs, but those tasks need new labels and new ethics review.

Promising directions from the course future-work slide include scaling to larger and cleaner datasets, replacing remaining classical stages with learned detectors end-to-end, and reducing annotation cost with better prelabels. Self-supervised pretraining on unlabeled tank video is attractive but out of scope for this term. For now the honest next mile is rare-class data, stronger full-frame detection, and care-text sourcing.

### 7.2 Reproducibility checklist

A grader should be able to (1) open the live site and run Scan, (2) open Lab for Phase-1 and Phase-2 tables, (3) open the Submit package for the report, slides, figures, boxed dataset gallery, and ML scripts, and (4) re-run prepare/train/eval scripts from `ml/` with `ml/requirements.txt`. Author names and contribution percentages must be filled before Canvas upload. Course `format.zip` stays local for template polishing and is not part of the submission zip.

## 7. Conclusion

Tannins delivers a clear classical versus deep Phase-1 baseline, a multi-species crop path for Lab, and a live Scan experience that draws boxes and opens ethical care guides. Challenges around labeling, leakage, imbalance, and browser deployment were handled with tooling and split discipline rather than ignored.

Looking ahead, the largest product gap is still full-frame detection quality on rare classes and messy tanks. Promising directions include more balanced rare-class data (celestial pearl danio; deferred ghost/pinocchio shrimp), multi-seed evaluation, tighter near-duplicate audits across partner sessions, stronger detector training once raw external datasets are local, and care-guide fact-checking against reputable sources. Those next steps keep the project aligned with both the course experiment guide and the welfare goal of the site.

---

## References

1. N. Dalal and B. Triggs, “Histograms of oriented gradients for human detection,” CVPR, 2005.  
2. K. He et al., “Deep residual learning for image recognition,” CVPR, 2016.  
3. J. Deng et al., “ImageNet: A large-scale hierarchical image database,” CVPR, 2009.  
4. C. Cortes and V. Vapnik, “Support-vector networks,” *Machine Learning*, 1995.  
5. ONNX Runtime documentation, Microsoft.  
6. S. van der Walt et al., “scikit-image: image processing in Python,” *PeerJ*, 2014.  
7. J. Redmon et al., “You only look once: Unified, real-time object detection,” CVPR, 2016.  
8. G. Jocher et al., Ultralytics YOLOv8, 2023.  
