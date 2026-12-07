"""A2: classical baseline — padded detection crops → HOG + multi-class SVM.

Uses train/val only for model selection. Test metrics are written but chosen
settings come from validation accuracy / macro-F1.

Writes:
  ml/models/detect_hog_svm.joblib
  ml/results/detect_hog_train.json
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from common import (
    DEFAULT_HOG,
    DETECT_CROPS_DIR,
    DETECT_MANIFEST,
    MODELS_DIR,
    RESULTS_DIR,
    SEED,
    hog_vector,
    read_manifest,
    rows_for,
)

C_GRID = [0.1, 1.0, 10.0]
KERNELS = ["linear", "rbf"]


def build_xy(rows: list[dict], hog_params: dict) -> tuple[np.ndarray, np.ndarray, list[str]]:
    paths = []
    labels = []
    for r in rows:
        path = DETECT_CROPS_DIR / r["crop_path"]
        if not path.is_file():
            continue
        paths.append(path)
        labels.append(r["label"])
    if not paths:
        raise SystemExit("No crop files found — run prepare_detection_dataset.py first.")
    X = np.stack([hog_vector(p, **hog_params) for p in paths])
    y = np.array(labels)
    return X, y, [str(p) for p in paths]


def make_model(kernel: str, C: float, balanced: bool):
    svc = SVC(kernel=kernel, C=C, gamma="scale", class_weight="balanced" if balanced else None)
    return make_pipeline(StandardScaler(), svc)


def main() -> None:
    t0 = time.time()
    rows = read_manifest(DETECT_MANIFEST)
    train_rows = rows_for(rows, "train")
    val_rows = rows_for(rows, "val")
    test_rows = rows_for(rows, "test")
    classes = sorted({r["label"] for r in rows})

    Xtr, ytr, _ = build_xy(train_rows, DEFAULT_HOG)
    Xva, yva, _ = build_xy(val_rows, DEFAULT_HOG)
    Xte, yte, _ = build_xy(test_rows, DEFAULT_HOG)
    print(f"train {Xtr.shape} val {Xva.shape} test {Xte.shape} classes={len(classes)}")

    sweep = []
    best = None
    for balanced in (True, False):
        for kernel in KERNELS:
            for C in C_GRID:
                model = make_model(kernel, C, balanced).fit(Xtr, ytr)
                pred = model.predict(Xva)
                entry = {
                    "kernel": kernel,
                    "C": C,
                    "balanced": balanced,
                    "val_accuracy": float(accuracy_score(yva, pred)),
                    "val_macro_f1": float(f1_score(yva, pred, labels=classes, average="macro", zero_division=0)),
                }
                sweep.append(entry)
                print(
                    f"  bal={balanced!s:5} {kernel:6} C={C:<4g} "
                    f"acc={entry['val_accuracy']:.3f} f1={entry['val_macro_f1']:.3f}"
                )
                key = (entry["val_macro_f1"], entry["val_accuracy"])
                if best is None or key > best[0]:
                    best = (key, entry, model)

    assert best is not None
    _, best_cfg, best_model = best
    # Refit on train+val with chosen hyperparameters for final test report
    Xtv = np.concatenate([Xtr, Xva])
    ytv = np.concatenate([ytr, yva])
    final = make_model(best_cfg["kernel"], best_cfg["C"], best_cfg["balanced"]).fit(Xtv, ytv)
    test_pred = final.predict(Xte)
    test_metrics = {
        "accuracy": float(accuracy_score(yte, test_pred)),
        "macro_f1": float(f1_score(yte, test_pred, labels=classes, average="macro", zero_division=0)),
        "per_class": classification_report(
            yte, test_pred, labels=classes, output_dict=True, zero_division=0
        ),
        "confusion_matrix": {
            "labels": classes,
            "matrix": confusion_matrix(yte, test_pred, labels=classes).tolist(),
        },
    }
    print(
        f"BEST {best_cfg} → test acc={test_metrics['accuracy']:.3f} "
        f"macro_f1={test_metrics['macro_f1']:.3f}"
    )

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = MODELS_DIR / "detect_hog_svm.joblib"
    joblib.dump(
        {
            "model": final,
            "hog": DEFAULT_HOG,
            "classes": classes,
            "config": best_cfg,
            "task": "detect_crop_hog_svm",
        },
        model_path,
    )

    out = {
        "task": "multi-class padded GT crops → HOG + SVM (classical localization/ID baseline)",
        "seed": SEED,
        "hog": DEFAULT_HOG,
        "classes": classes,
        "n_train": int(len(ytr)),
        "n_val": int(len(yva)),
        "n_test": int(len(yte)),
        "sweep": sweep,
        "best": best_cfg,
        "test": test_metrics,
        "model": str(model_path.relative_to(Path(__file__).resolve().parents[1])).replace("\\", "/"),
        "seconds": round(time.time() - t0, 1),
        "note": (
            "This is a crop-classification baseline on ground-truth boxes (with padding), "
            "not a full sliding-window detector. It supports the due-today detection story "
            "alongside Phase-1 full-frame frog/shrimp models."
        ),
    }
    out_path = RESULTS_DIR / "detect_hog_train.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Wrote {model_path}")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
