# Tannins - Project Presentation (~6 minutes)

Rebuild deck: `python scripts/build_presentation_pptx.py`
Blackwater tank theme (site gradient + caustics), tea/amber bands, big frog mark on cover.

Plain language. No em dashes. Aligns with course timed outline + `docs/project_559_guide.md`.

| Section | Content | Time |
| --- | --- | --- |
| Task Description | Problem, motivation, objectives | 45 sec |
| Dataset | Collection, annotations, train/test split | 45 sec |
| Methods | Classical vs deep, architecture, protocol | 90 sec |
| Major Results | Metrics, comparisons, curves/ablation | 90 sec |
| Success and Failure Cases | Examples + failure hypotheses | 60 sec |
| Future Work | Limits and next steps | 30 sec |

---

## Slide 1 - Task Description (~45s)

**Big logo + tannins**

- Problem: shop cards mislead; keepers need honest ID and care.
- Goal: photo -> species -> a separate care-guide tab.
- Best photos: one centered animal; real tanks are often busy.
- Lab keeps frog vs shrimp; product is multi-species detect -> guide.
- Team: Fish & Tips, Laura Wetherhold, Adelina Martinez, Hannah Martinez. CS 559.

---

## Slide 2 - Dataset (~45s)

- Collect: personal + partner + public neo/iNat.
- Annotate: `/label` on 302 owner frames; partner boxes ingested.
- Phase 1: 302 whole photos, near-dup groups, 70/15/15.
- Phase 2 rebuilt 5,271 crops from 2,233 annotated frames across 11 classes.
- Leakage control: near-dups stay in one split.

---

## Slide 3 - Methods (~90s)

| | Classical | Deep |
| --- | --- | --- |
| Phase 1 | HOG + SVM | ResNet-18 ImageNet FT |
| Phase 2 crops | HOG + SVM | ResNet-18 on same crops |

- Val for selection; test once.
- Live Scan: YOLO ONNX boxes -> care guide.
- Guide asks: curves, hyperparameter sweeps, ablation, qualitative failures.

---

## Slide 4 - Major Results (~90s)

| Model | Acc | Macro-F1 |
| --- | ---: | ---: |
| P1 HOG+SVM | 0.69 | 0.60 |
| P1 ResNet-18 | 0.91 | 0.90 |
| P2 crop HOG | 0.586 | 0.479 |
| P2 crop ResNet | 0.829 | 0.790 |

- Metrics: accuracy, macro-F1, confusion, Phase-1 CI.
- Show CNN curves + ablation on slide.

---

## Slide 5 - Success and Failure Cases (~60s)

- Works: clear neo/ADF; many partner fish crops; Scan opens guide.
- Fails: rare classes; busy whole-tank uploads.
- Why: imbalance, domain shift, reflections/occlusion, crop vs wide scene.

---

## Slide 6 - Future Work (~30s)

- Stronger detector + true tank mAP + multi-seed eval.
- Balance rare classes (CPD; deferred ghost/pinocchio).
- Care-guide fact-check + licenses.
- Note challenges faced: labeling, leakage, imbalance, ONNX size.
