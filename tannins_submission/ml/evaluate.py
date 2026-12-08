"""Step 3: score the HOG + SVM baseline on the held-out test split.

Writes ml/results/test_metrics.json. (The ResNet-18 equivalent is evaluate_cnn.py,
and export_site.py combines both for the website.)
"""

from __future__ import annotations

import json

import joblib
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix

from common import CLASSES, MODELS_DIR, RESULTS_DIR, SEED, read_manifest, rows_for
from train_hog_svm import build_xy

BOOTSTRAP = 2000


def bootstrap_accuracy_ci(y_true: np.ndarray, y_pred: np.ndarray) -> tuple[float, float]:
    rng = np.random.default_rng(SEED)
    correct = (np.asarray(y_true) == np.asarray(y_pred)).astype(float)
    means = [correct[rng.integers(0, len(correct), len(correct))].mean() for _ in range(BOOTSTRAP)]
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def main() -> None:
    bundle = joblib.load(MODELS_DIR / "hog_svm.joblib")
    model, hog = bundle["model"], bundle["hog"]

    test_rows = rows_for(read_manifest(), "test")
    X, y = build_xy(test_rows, hog)
    pred = model.predict(X)
    margin = np.abs(model.decision_function(X))

    acc = float((y == pred).mean())
    report = classification_report(y, pred, labels=list(CLASSES), output_dict=True, zero_division=0)
    ci_low, ci_high = bootstrap_accuracy_ci(y, pred)

    per_image = [
        {
            "filename": r["filename"],
            "source": r["source"],
            "true": r["label"],
            "pred": str(p),
            "correct": bool(p == r["label"]),
            "margin": round(float(m), 3),
        }
        for r, p, m in zip(test_rows, pred, margin)
    ]

    metrics = {
        "split": "test",
        "n_images": len(test_rows),
        "accuracy": acc,
        "accuracy_ci95": [ci_low, ci_high],
        "macro_f1": float(report["macro avg"]["f1-score"]),
        "per_class": {
            c: {
                "precision": float(report[c]["precision"]),
                "recall": float(report[c]["recall"]),
                "f1": float(report[c]["f1-score"]),
                "support": int(report[c]["support"]),
            }
            for c in CLASSES
        },
        "confusion_matrix": {"labels": list(CLASSES), "matrix": confusion_matrix(y, pred, labels=list(CLASSES)).tolist()},
        "top5_accuracy": None,
        "map": None,
        "note_top5": "Two classes, so top-5 accuracy is trivially 100% and is not reported.",
        "note_map": "Classification only (no boxes), so mAP does not apply.",
        "predictions": per_image,
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "test_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"HOG + SVM test: n={len(test_rows)}  accuracy={acc:.3f} (95% CI {ci_low:.3f}-{ci_high:.3f})  macro F1={metrics['macro_f1']:.3f}")
    print(f"Confusion (rows=true, cols=pred, order {list(CLASSES)}): {metrics['confusion_matrix']['matrix']}")


if __name__ == "__main__":
    main()
