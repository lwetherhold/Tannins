# Tannins

https://lwetherhold.github.io/Tannins/#/

A CS 559 project: identify aquarium animals from a photo, then open an ethical care guide. The site is a React
app, and the models are trained by the Python scripts in `ml/`.

Phase 1 compares a classical baseline (HOG + SVM) with a fine-tuned ResNet-18 on African dwarf frog vs
Neocaridina shrimp photos. The Lab page shows the real results. The Scan page still uses staged sample
detections on licensed sample photos, and the care-guide text is draft copy. Care-guide, Home, Scan,
and Microfauna photographs are credited in `public/guides/CREDITS.md`.

## Website

```bash
npm install
npm run dev
```

Opens at [http://localhost:5173](http://localhost:5173). Results on the Lab page are precomputed
(`src/data/labResults.json`). The Scan page can also run a live ResNet-18 ONNX model in the browser when
you upload a photo (frog vs shrimp; ~11 MB int8 under `public/models/`). Client routes use a hash
(`#/scan`, `#/lab`) so they work on GitHub Pages.

When the dev server is running, a **Label** link appears in the nav. It opens a tool for drawing bounding boxes
around animals. Boxes save to `ml/labels/boxes.json`. The tool works only on your own computer (the save API
accepts local requests only) and is not part of the production build.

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
