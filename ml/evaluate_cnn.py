"""Step 7: score the trained ResNet-18 runs on val and test.

The full model gets complete test metrics and per-image predictions. Each ablation
variant gets validation and test accuracy / macro F1. Test scores of ablation runs are
reported for the table only; no model or setting was chosen using the test split.

Writes ml/results/cnn/cnn_eval.json
"""

from __future__ import annotations

import json

import numpy as np
from sklearn.metrics import classification_report, confusion_matrix

from cnn_common import CNN_DIR, load_checkpoint, predict_probs, read_json
from common import CLASSES, read_manifest, rows_for
from evaluate import bootstrap_accuracy_ci


def split_metrics(rows: list[dict], probs: np.ndarray, detail: bool) -> dict:
    y = np.array([r["label"] for r in rows])
    pred = np.array([CLASSES[i] for i in probs.argmax(1)])
    report = classification_report(y, pred, labels=list(CLASSES), output_dict=True, zero_division=0)
    out = {
        "n_images": len(rows),
        "accuracy": float((y == pred).mean()),
        "macro_f1": float(report["macro avg"]["f1-score"]),
    }
    if detail:
        lo, hi = bootstrap_accuracy_ci(y, pred)
        out["accuracy_ci95"] = [lo, hi]
        out["per_class"] = {
            c: {
                "precision": float(report[c]["precision"]),
                "recall": float(report[c]["recall"]),
                "f1": float(report[c]["f1-score"]),
                "support": int(report[c]["support"]),
            }
            for c in CLASSES
        }
        out["confusion_matrix"] = {"labels": list(CLASSES), "matrix": confusion_matrix(y, pred, labels=list(CLASSES)).tolist()}
        out["predictions"] = [
            {
                "filename": r["filename"],
                "source": r["source"],
                "true": r["label"],
                "pred": str(p),
                "correct": bool(p == r["label"]),
                "confidence": round(float(pr.max()), 3),
            }
            for r, p, pr in zip(rows, pred, probs)
        ]
    return out


def evaluate_run(name: str, val_rows: list[dict], test_rows: list[dict], detail: bool) -> dict:
    model, cfg = load_checkpoint(name)
    return {
        "name": name,
        "val": split_metrics(val_rows, predict_probs(model, val_rows, cfg), detail),
        "test": split_metrics(test_rows, predict_probs(model, test_rows, cfg), detail),
    }


def main() -> None:
    experiments = read_json(CNN_DIR / "experiments.json")
    rows = read_manifest()
    val_rows, test_rows = rows_for(rows, "val"), rows_for(rows, "test")

    full = evaluate_run(experiments["full"], val_rows, test_rows, detail=True)
    print(f"full ({experiments['full']}): test acc {full['test']['accuracy']:.3f}  macro F1 {full['test']['macro_f1']:.3f}")

    ablations = []
    for variant, info in experiments["ablations"].items():
        res = evaluate_run(info["name"], val_rows, test_rows, detail=False)
        ablations.append(
            {
                "variant": variant,
                "change": info["change"],
                "best_epoch": info["best_epoch"],
                "val_accuracy": res["val"]["accuracy"],
                "val_macro_f1": res["val"]["macro_f1"],
                "test_accuracy": res["test"]["accuracy"],
                "test_macro_f1": res["test"]["macro_f1"],
                "delta_val_f1": res["val"]["macro_f1"] - full["val"]["macro_f1"],
                "delta_test_f1": res["test"]["macro_f1"] - full["test"]["macro_f1"],
            }
        )
        print(f"  {variant:18s} val F1 {res['val']['macro_f1']:.3f}  test F1 {res['test']['macro_f1']:.3f}")

    out = {"full": full, "ablations": ablations}
    (CNN_DIR / "cnn_eval.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Wrote cnn_eval.json")


if __name__ == "__main__":
    main()
