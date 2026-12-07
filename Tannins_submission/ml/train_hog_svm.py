"""Step 2: train the classical baseline (HOG features + SVM).

Everything here uses the train and val splits only. The test split is scored
once, in evaluate.py.

Writes:
  ml/models/hog_svm.joblib        fitted pipeline + HOG settings
  ml/results/train_summary.json   sweeps, sensitivity, learning curve, val scores
"""

from __future__ import annotations

import json
import time

import joblib
import numpy as np
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from common import (
    CLASSES,
    DEFAULT_HOG,
    IMAGES_DIR,
    MODELS_DIR,
    RESULTS_DIR,
    SEED,
    hog_vector,
    read_manifest,
    rows_for,
)

C_GRID = [0.01, 0.1, 1.0, 10.0, 100.0]
KERNELS = ["linear", "rbf"]
SCALING = [True, False]  # z-score HOG features before the SVM, or use raw HOG
BALANCED = [False, True]  # class-balanced weights (tests the class-imbalance hypothesis)
CELL_SIZES = [4, 8, 16]
ORIENTATIONS = [6, 9, 12]
TRAIN_FRACTIONS = [0.2, 0.4, 0.6, 0.8, 1.0]
REPEATS = 5


def build_xy(rows: list[dict], hog_params: dict) -> tuple[np.ndarray, np.ndarray]:
    X = np.stack([hog_vector(IMAGES_DIR / r["filename"], **hog_params) for r in rows])
    y = np.array([r["label"] for r in rows])
    return X, y


def make_model(kernel: str, C: float, scale: bool = True, balanced: bool = False):
    svc = SVC(kernel=kernel, C=C, gamma="scale", class_weight="balanced" if balanced else None)
    return make_pipeline(StandardScaler(), svc) if scale else make_pipeline(svc)


def scores(y_true, y_pred) -> dict:
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, labels=list(CLASSES), average="macro")),
    }


def stratified_subsample(y: np.ndarray, fraction: float, rng: np.random.Generator) -> np.ndarray:
    picked = []
    for label in CLASSES:
        idx = np.flatnonzero(y == label)
        k = max(2, round(fraction * len(idx)))
        picked.append(rng.choice(idx, size=k, replace=False))
    return np.concatenate(picked)


def main() -> None:
    t0 = time.time()
    rows = read_manifest()
    train_rows = rows_for(rows, "train")
    val_rows = rows_for(rows, "val")

    Xtr, ytr = build_xy(train_rows, DEFAULT_HOG)
    Xva, yva = build_xy(val_rows, DEFAULT_HOG)
    print(f"train {Xtr.shape}  val {Xva.shape}  HOG dims={Xtr.shape[1]}")

    # 1) Kernel / regularization / feature-scaling sweep on validation (default HOG).
    sweep = []
    for balanced in BALANCED:
        for scale in SCALING:
            for kernel in KERNELS:
                for C in C_GRID:
                    model = make_model(kernel, C, scale, balanced).fit(Xtr, ytr)
                    sweep.append(
                        {
                            "kernel": kernel,
                            "C": C,
                            "standardize": scale,
                            "balanced": balanced,
                            **scores(yva, model.predict(Xva)),
                        }
                    )
                    s = sweep[-1]
                    print(
                        f"  sweep bal={str(balanced):5s} scale={str(scale):5s} {kernel:6s} C={C:<6g} "
                        f"val F1={s['macro_f1']:.3f} acc={s['accuracy']:.3f}"
                    )

    best = max(sweep, key=lambda s: (s["macro_f1"], s["accuracy"], -s["C"], not s["balanced"]))
    best_scale = best["standardize"]
    best_balanced = best["balanced"]
    print(f"best: {best['kernel']} C={best['C']} standardize={best_scale} balanced={best_balanced}")

    # 2) HOG sensitivity (one knob at a time, with the best SVM settings).
    def score_with(hog_params: dict) -> dict:
        Xa, ya = build_xy(train_rows, hog_params)
        Xb, yb = build_xy(val_rows, hog_params)
        model = make_model(best["kernel"], best["C"], best_scale, best_balanced).fit(Xa, ya)
        return {"dims": int(Xa.shape[1]), **scores(yb, model.predict(Xb))}

    cell_sensitivity = []
    for cs in CELL_SIZES:
        params = {**DEFAULT_HOG, "pixels_per_cell": cs}
        cell_sensitivity.append({"pixels_per_cell": cs, **score_with(params)})
        print(f"  cell {cs}px val F1={cell_sensitivity[-1]['macro_f1']:.3f}")

    orient_sensitivity = []
    for o in ORIENTATIONS:
        params = {**DEFAULT_HOG, "orientations": o}
        orient_sensitivity.append({"orientations": o, **score_with(params)})
        print(f"  orient {o} val F1={orient_sensitivity[-1]['macro_f1']:.3f}")

    # 3) Convergence analogue: performance vs amount of training data.
    #    Each fraction is repeated with different random subsets.
    learning_curve = []
    for frac in TRAIN_FRACTIONS:
        train_scores, val_scores, sizes = [], [], []
        reps = 1 if frac == 1.0 else REPEATS
        for rep in range(reps):
            rng = np.random.default_rng(SEED + rep)
            idx = stratified_subsample(ytr, frac, rng)
            model = make_model(best["kernel"], best["C"], best_scale, best_balanced).fit(Xtr[idx], ytr[idx])
            train_scores.append(accuracy_score(ytr[idx], model.predict(Xtr[idx])))
            val_scores.append(f1_score(yva, model.predict(Xva), labels=list(CLASSES), average="macro"))
            sizes.append(len(idx))
        learning_curve.append(
            {
                "fraction": frac,
                "n_train": int(np.mean(sizes)),
                "train_accuracy_mean": float(np.mean(train_scores)),
                "val_macro_f1_mean": float(np.mean(val_scores)),
                "val_macro_f1_std": float(np.std(val_scores)),
                "repeats": reps,
            }
        )
        print(f"  curve frac={frac} n={learning_curve[-1]['n_train']} val F1={learning_curve[-1]['val_macro_f1_mean']:.3f}")

    # 4) Final model: refit on train only with the selected settings.
    final = make_model(best["kernel"], best["C"], best_scale, best_balanced).fit(Xtr, ytr)
    val_final = scores(yva, final.predict(Xva))

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": final, "hog": DEFAULT_HOG, "classes": list(CLASSES)}, MODELS_DIR / "hog_svm.joblib")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    summary = {
        "seed": SEED,
        "train_images": len(train_rows),
        "val_images": len(val_rows),
        "hog": DEFAULT_HOG,
        "selected": {
            "kernel": best["kernel"],
            "C": best["C"],
            "standardize": best_scale,
            "balanced": best_balanced,
            "gamma": "scale",
        },
        "sweep": sweep,
        "cell_size_sensitivity": cell_sensitivity,
        "orientation_sensitivity": orient_sensitivity,
        "learning_curve": learning_curve,
        "val": val_final,
        "seconds": round(time.time() - t0, 1),
    }
    (RESULTS_DIR / "train_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Saved model and train_summary.json  val F1={val_final['macro_f1']:.3f}  ({summary['seconds']}s)")


if __name__ == "__main__":
    main()
