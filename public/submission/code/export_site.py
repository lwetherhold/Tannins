"""Step 8: combine HOG + SVM and ResNet-18 results into src/data/labResults.json.

Run after evaluate.py (and evaluate_cnn.py, if the CNN has been trained). The website
reads only this file, so the site shows precomputed results and needs no model at runtime.
"""

from __future__ import annotations

import json
import time

from PIL import Image

from cnn_common import CNN_DIR
from common import CLASS_LABELS, CLASSES, IMAGES_DIR, REPO_DIR, RESULTS_DIR, SEED, SITE_JSON, SPLITS_DIR, load_image

EXAMPLES_DIR = REPO_DIR / "public" / "examples"
EXAMPLES_PER_CATEGORY = 2
THUMB_SIDE = 320


def pick_examples(comparison: list[dict], has_cnn: bool) -> list[dict]:
    """A few test photos per outcome. Only the project owner's own photos are published as thumbnails."""
    personal = [c for c in comparison if c["source"] == "personal"]
    if has_cnn:
        buckets = {
            "both_wrong": [c for c in personal if not c["hogCorrect"] and not c["cnnCorrect"]],
            "hog_only_wrong": [c for c in personal if not c["hogCorrect"] and c["cnnCorrect"]],
            "cnn_only_wrong": [c for c in personal if c["hogCorrect"] and not c["cnnCorrect"]],
            "both_right": [c for c in personal if c["hogCorrect"] and c["cnnCorrect"]],
        }
    else:
        buckets = {
            "hog_wrong": [c for c in personal if not c["hogCorrect"]],
            "hog_right": [c for c in personal if c["hogCorrect"]],
        }

    EXAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    for old in EXAMPLES_DIR.glob("*.jpg"):  # clear stale thumbnails (the folder itself may be locked by the dev server)
        old.unlink()

    examples = []
    for category, items in buckets.items():
        chosen = []
        for cls in CLASSES:  # alternate classes so each outcome shows a frog and a shrimp
            chosen += sorted((c for c in items if c["true"] == cls), key=lambda c: c["filename"])[: EXAMPLES_PER_CATEGORY // 2]
        for item in chosen:
            img = load_image(IMAGES_DIR / item["filename"])
            img.thumbnail((THUMB_SIDE, THUMB_SIDE), Image.Resampling.LANCZOS)
            out_name = item["filename"].rsplit(".", 1)[0] + ".jpg"
            img.save(EXAMPLES_DIR / out_name, "JPEG", quality=82)
            examples.append(
                {
                    "category": category,
                    "file": f"examples/{out_name}",
                    "filename": item["filename"],
                    "true": item["true"],
                    "hogPred": item["hogPred"],
                    "cnnPred": item.get("cnnPred"),
                }
            )
    return examples


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def round_metrics(per_class: dict) -> dict:
    return {c: {k: round(v, 3) if isinstance(v, float) else v for k, v in per_class[c].items()} for c in CLASSES}


def best_val(sweep: list[dict], balanced: bool) -> dict:
    rows = [s for s in sweep if s["balanced"] == balanced]
    best = max(rows, key=lambda s: (s["macro_f1"], s["accuracy"], -s["C"]))
    return {"kernel": best["kernel"], "C": best["C"], "standardize": best["standardize"], "macroF1": best["macro_f1"]}


def main() -> None:
    train = read(RESULTS_DIR / "train_summary.json")
    hog_test = read(RESULTS_DIR / "test_metrics.json")
    dataset = read(SPLITS_DIR / "summary.json")
    experiments = read(CNN_DIR / "experiments.json")
    cnn_eval = read(CNN_DIR / "cnn_eval.json")
    if not (train and hog_test and dataset):
        raise SystemExit("Missing HOG results. Run train_hog_svm.py and evaluate.py first.")

    hog_model = {
        "id": "hog_svm",
        "name": "HOG + SVM",
        "kind": "classical baseline",
        "status": "trained",
        "config": {"hog": train["hog"], **train["selected"]},
        "val": {"accuracy": train["val"]["accuracy"], "macroF1": train["val"]["macro_f1"]},
        "test": {
            "nImages": hog_test["n_images"],
            "accuracy": hog_test["accuracy"],
            "accuracyCI95": [round(v, 3) for v in hog_test["accuracy_ci95"]],
            "macroF1": hog_test["macro_f1"],
            "top5": None,
            "map": None,
            "perClass": round_metrics(hog_test["per_class"]),
            "confusion": hog_test["confusion_matrix"]["matrix"],
            "predictions": hog_test["predictions"],
        },
    }

    cnn_model = {"id": "cnn", "name": "ResNet-18 (fine-tuned)", "kind": "deep model", "status": "not run yet", "config": None, "val": None, "test": None}
    cnn_tuning, ablation, comparison = None, [], []

    if experiments and cnn_eval:
        full = cnn_eval["full"]
        full_run = next(r for r in experiments["learning_rates"] if r["name"] == experiments["full"])
        history = json.loads((CNN_DIR / f"{experiments['full']}_history.json").read_text(encoding="utf-8"))
        cnn_model = {
            "id": "cnn",
            "name": "ResNet-18 (fine-tuned)",
            "kind": "deep model",
            "status": "trained",
            "config": {**full_run["config"], "bestEpoch": full_run["best_epoch"]},
            "val": {"accuracy": full["val"]["accuracy"], "macroF1": full["val"]["macro_f1"]},
            "test": {
                "nImages": full["test"]["n_images"],
                "accuracy": full["test"]["accuracy"],
                "accuracyCI95": [round(v, 3) for v in full["test"]["accuracy_ci95"]],
                "macroF1": full["test"]["macro_f1"],
                "top5": None,
                "map": None,
                "perClass": round_metrics(full["test"]["per_class"]),
                "confusion": full["test"]["confusion_matrix"]["matrix"],
                "predictions": full["test"]["predictions"],
            },
        }
        cnn_tuning = {
            "history": history["history"],
            "bestEpoch": full_run["best_epoch"],
            "lrSweep": [
                {
                    "lr": r["config"]["lr"],
                    "valMacroF1": r["best_val_macro_f1"],
                    "valAccuracy": r["best_val_accuracy"],
                    "bestEpoch": r["best_epoch"],
                    "selected": r["name"] == experiments["full"],
                }
                for r in experiments["learning_rates"]
            ],
        }
        ablation = [
            {
                "variant": a["variant"],
                "change": a["change"],
                "valAccuracy": a["val_accuracy"],
                "valMacroF1": a["val_macro_f1"],
                "testAccuracy": a["test_accuracy"],
                "testMacroF1": a["test_macro_f1"],
                "deltaValF1": a["delta_val_f1"],
                "deltaTestF1": a["delta_test_f1"],
            }
            for a in cnn_eval["ablations"]
        ]
        cnn_by_file = {p["filename"]: p for p in full["test"]["predictions"]}
        for h in hog_test["predictions"]:
            c = cnn_by_file[h["filename"]]
            comparison.append(
                {
                    "filename": h["filename"],
                    "source": h["source"],
                    "true": h["true"],
                    "hogPred": h["pred"],
                    "hogCorrect": h["correct"],
                    "hogMargin": h["margin"],
                    "cnnPred": c["pred"],
                    "cnnCorrect": c["correct"],
                    "cnnConfidence": c["confidence"],
                }
            )

    if not comparison:  # HOG-only export
        comparison = [
            {
                "filename": h["filename"],
                "source": h["source"],
                "true": h["true"],
                "hogPred": h["pred"],
                "hogCorrect": h["correct"],
                "hogMargin": h["margin"],
            }
            for h in hog_test["predictions"]
        ]
    examples = pick_examples(comparison, has_cnn=cnn_tuning is not None)

    site = {
        "generatedAt": time.strftime("%Y-%m-%d"),
        "seed": SEED,
        "dataset": {
            "total": dataset["total_images"],
            "groups": dataset["groups"],
            "largestGroup": dataset["largest_group"],
            "nearDupHamming": dataset["near_dup_hamming"],
            "targetFractions": dataset["target_fractions"],
            "classes": [
                {
                    "key": c,
                    "name": CLASS_LABELS[c],
                    "train": dataset["per_class_per_split"][c]["train"],
                    "val": dataset["per_class_per_split"][c]["val"],
                    "test": dataset["per_class_per_split"][c]["test"],
                    "sources": dataset["per_class_sources"][c],
                }
                for c in CLASSES
            ],
        },
        "models": [hog_model, cnn_model],
        "tuning": {
            "hog": {
                "sweep": train["sweep"],
                "cellSize": train["cell_size_sensitivity"],
                "orientations": train["orientation_sensitivity"],
                "learningCurve": train["learning_curve"],
                "balancedCheck": {"unbalanced": best_val(train["sweep"], False), "balanced": best_val(train["sweep"], True)},
            },
            "cnn": cnn_tuning,
        },
        "ablation": ablation,
        "comparison": comparison,
        "examples": examples,
    }
    SITE_JSON.parent.mkdir(parents=True, exist_ok=True)
    SITE_JSON.write_text(json.dumps(site, indent=2), encoding="utf-8")
    print(f"Wrote {SITE_JSON}  (CNN included: {cnn_tuning is not None})")


if __name__ == "__main__":
    main()
