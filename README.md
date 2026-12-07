# Tannins

https://lwetherhold.github.io/Tannins/#/

A CS 559 project: identify aquarium animals from a photo, then open an ethical care guide. The site is a React
app, and the models are trained by the Python scripts in `ml/`.

Phase 1 compares a classical baseline (HOG + SVM) with a fine-tuned ResNet-18 on African dwarf frog vs
Neocaridina shrimp photos. The Lab page shows the real results. The Scan page still uses staged sample
detections on licensed sample photos, and the care-guide text is draft copy. Care-guide, Home, Scan,
and Microfauna photographs are credited in `public/guides/CREDITS.md`.
A CS 559 project: **detect which aquarium species are in a photo, then open a standalone ethical care guide.**
The site is a React app; models are trained by the Python scripts in `ml/`.

Product decisions and clarifications: [`docs/PRODUCT.md`](docs/PRODUCT.md). Checklist: [`TODO.md`](TODO.md).

**Phase 1 (done, Lab history):** classical HOG + SVM vs fine-tuned ResNet-18 on African dwarf frog vs
Neocaridina (image classification). **Live Scan** uses the multi-class crop ResNet ONNX (species ID →
standalone care guide), not frog-vs-shrimp-only. Care-guide text is draft.

## Website

```bash
npm install
npm run dev
```

Opens at [http://localhost:5173](http://localhost:5173). Results on the Lab page are precomputed
(`src/data/labResults.json`). The Scan page can also run a live ResNet-18 ONNX model in the browser when
you upload a photo (frog vs shrimp; ~11 MB int8 under `public/models/`). Client routes use a hash
(`#/scan`, `#/lab`) so they work on GitHub Pages.

The **Label** page is always in the nav. Locally (`npm run dev`) it is the editable box tool and saves to
`ml/labels/boxes.json` (gitignored; save API is localhost-only). On the live site `/label` is an **interactive
demo** of a published snapshot under `public/label-showcase/` (your labeled frames + Adelina’s). Try the
controls there — changes stay in the browser tab only. Refresh the snapshot after labeling with
`npm run export:label-showcase`, then commit and push so presentations show the latest boxes.

### GitHub Pages

A workflow in `.github/workflows/deploy.yml` builds `dist/` and deploys it on every push to `main`.

1. Create a GitHub repo named **Tannins** and push this folder’s `main` branch.
2. Repo **Settings → Pages → Source: GitHub Actions**.
3. After the workflow succeeds, the site is at `https://<user-or-org>.github.io/Tannins/`.

Before making the repo public, check licenses for the iNaturalist and Roboflow photos in `data/images/`
(see `data/README.md`). The live Pages site only ships the built frontend (including thumbs of our own photos).

## Reproduce the experiments

See [`ml/README.md`](ml/README.md). In short:

```bash
pip install -r ml/requirements.txt
python ml/prepare_dataset.py
python ml/train_hog_svm.py
python ml/evaluate.py
python ml/run_cnn_experiments.py
python ml/evaluate_cnn.py
python ml/export_site.py
python ml/visualize.py
```

Images are in `data/images/` (resized copies; sources and licenses in `data/README.md`).

## Docs

- `docs/project_checkin1/` holds the check-in prompt and drafts.
- `docs/ai_tool_log.md` logs how AI tools were used.
