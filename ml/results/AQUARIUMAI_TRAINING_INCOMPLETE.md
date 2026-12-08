# AquariumAI training — incomplete (not for publication)

Dataset import on this branch is ready. **Model training is owned by a teammate.**

- `detect_hog_train.json` restored to **post-Ikan published** metrics.
- `detect_hog_train_aquariumai_INCOMPLETE.json` is a discarded HOG run on the AquariumAI-augmented manifest — **exclude from Lab/site**.
- CNN was **not** retrained for AquariumAI; `detect_cnn_train.json` remains post-Ikan.
- Any local `ml/models/detect_hog_svm.joblib` from the incomplete run should be deleted/retrained before use.

See the PR body for exact retrain commands.
