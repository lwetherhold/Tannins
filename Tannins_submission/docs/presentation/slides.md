# Tannins — Project Presentation (6–8 slides, ~6 minutes)

Copy into PowerPoint / Google Slides. Keep visuals heavy; short bullets.

---

## Slide 1 — Task Description (~45s)

**Title:** Tannins: Identify aquarium species → ethical care guide  

- **Problem:** Shop cards mislead; keepers need honest species ID + care.  
- **Goal:** Photo → species → **standalone** care-guide page (not embedded in Scan).  
- **Ideal input:** one centered animal; real data often multi-animal / cluttered.  
- **Team:** [Name], Adelina [Last] · CS 559  

*Visual:* site Scan → guide screenshot, or tank photo + guide card.

---

## Slide 2 — Dataset (~45s)

- **Phase 1:** 302 whole images — ADF vs Neocaridina; near-dup groups; 70/15/15.  
- **Phase 2:** **1,300 padded GT crops** from **421 frames** (owner boxes + partner).  
- **11 classes** via `classifierId` (dumbo→male guppy; Endlers separate).  
- Sources: personal, iNaturalist, Roboflow neo, Adelina fish-detect.  

*Visual:* gallery of boxes / class count bar (neo dominates).

---

## Slide 3 — Methods (~90s)

**Classical + deep (required comparison)**  

| Stage | Classical | Deep |
| --- | --- | --- |
| Phase 1 whole-image | HOG + SVM | ResNet-18 (ImageNet FT) |
| Phase 2 multi-species crops | HOG + SVM | ResNet-18 on same crops |

- Val for selection; test once.  
- Live Scan: multi-class crop ResNet → **ONNX** in browser → care guide.  

*Visual:* pipeline diagram (photo → model → guide).

---

## Slide 4 — Major Results (~90s)

| Model | Test acc | Macro-F1 |
| --- | ---: | ---: |
| P1 HOG+SVM | 0.69 | 0.60 |
| P1 ResNet-18 | **0.91** | **0.90** |
| P2 crop HOG | 0.57 | 0.17 |
| P2 crop ResNet | **0.87** | **0.83** |

- Deep >> classical in both stages.  
- Crop HOG fails rare fish classes (imbalance).  

*Visual:* table + optional confusion / val curve (epoch 6 best for crop CNN).

---

## Slide 5 — Success & Failure Cases (~60s)

**Works:** clear neo/ADF; many partner fish crops; Scan → open guide.  

**Fails / hard:**  
- Rare classes (Endler, golden tetra, …)  
- Cluttered whole-tank upload (model trained on crops)  
- Neo-heavy prior  

*Visual:* 2 success + 2 failure images with predicted vs true.

---

## Slide 6 — Future Work (~30s)

- Full-frame **detector** + mAP (not only GT crops)  
- More data: celestial pearl danio; deferred ghost / pinocchio shrimp  
- Multi-seed / stronger leakage checks; care-guide fact-check; licenses  

---

## Optional Slide 7 — Demo / Site

- Live Pages: upload → multi-class ONNX → **Open care guide**  
- `/label` showcase for annotations  

## Optional Slide 8 — Takeaways

1. Classical vs deep comparison completed (Phase 1).  
2. Multi-species crop CNN enables product path beyond frog/shrimp.  
3. Detection + data balance remain the next bottleneck.  
