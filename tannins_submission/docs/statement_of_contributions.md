# Statement of Contributions: Tannins (CS 559)

**Team:** Fish & Tips

**Members:** Laura Wetherhold, Adelina Martinez, Hannah Martinez

**Date:** December 10, 2026

The work descriptions below reflect the project materials and team information provided. The team has not supplied approved percentage shares.

## Laura Wetherhold

- Project concept, React/Vite website, blackwater styling, care-guide pages, Scan, Lab, and Label flows
- Phase-1 dataset curation for African dwarf frogs and Neocaridina, HOG+SVM and ResNet-18 training and evaluation, and Lab results export
- Bounding-box labeling of owner frames (302/302), public label showcase, and ONNX multi-class Scan wiring
- Detection-crop dataset scripts, crop HOG+SVM, and crop ResNet experiments
- Product documentation, READMEs, and GitHub Pages deployment

## Adelina Martinez

- Fish-detect dataset, raw frames, crop set, and partner box annotations for the multi-species fish taxonomy
- Species coverage for partner livestock, including guppies, Endlers, bettas, tetras, platies, danios, Celestial Pearl Danios, and kuhli loaches
- External dataset ingestion pipelines and near-duplicate audits for Ikan Hias v2, AquariumAI v2, and AquaAI Fresh Water v1 (with ADF quarantine flags and shared guppy `classifierId`)
- Multiclass Phase-2 Lab export (`export_detect_site.py`), honest Scan evaluation galleries, and PyTorch-to-ONNX int8 quantization diagnostics
- Licensed care-guide and microfauna photography integration and card layout polish
- Reference labeling and boxing workflow that informed Tannins `/label` upgrades and taxonomy review

## Hannah Martinez

- Led the final report writing and analysis of the team's model training and evaluation results, including the two experiment phases, class-level results, figures, and limitations
- Prepared the presentation slides covering the project task, datasets, methods, results, and future work

## Shared work

- Product direction: multi-species identification with species-specific care guides
- Taxonomy decisions, including the guppy training merge and keeping Endlers separate
- Final submission package review

## Tools disclosure

The team used AI coding assistance in Cursor for implementation and drafting. The team reviews the code, metrics, and written content. Image labels were not checked by hand one photo at a time. The AI tool log is in `docs/ai_tool_log.md`.

## Sign-off

| Member | Signature / initials | Date |
| --- | --- | --- |
| Laura Wetherhold | | |
| Adelina Martinez | | |
| Hannah Martinez | | |
