"""Export multiclass crop-experiment results into src/data/detectLabResults.json.

Reads verified artifacts only (detect_*_train.json, detect_summary.json, examples, ONNX meta).
Does not retrain or invent metrics. Copies figure PNGs into public/examples/detect/.
"""

from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

from common import REPO_DIR, RESULTS_DIR, SPLITS_DIR

SITE_JSON = REPO_DIR / "src" / "data" / "detectLabResults.json"
FIGURES_DIR = REPO_DIR / "ml" / "figures"
PUBLIC_DETECT = REPO_DIR / "public" / "examples" / "detect"
ONNX_META = REPO_DIR / "public" / "models" / "resnet18_detect_multiclass.json"

FIGURE_MAP = {
    "confusion": "detect_cnn_confusion.png",
    "curves": "detect_cnn_curves.png",
    "correct": "detect_cnn_correct.png",
    "incorrect": "detect_cnn_incorrect.png",
}

FIGURE_HISTORY = (
    ("2026-12-07", "Owner, partner, and Ikan Hias crops", "4001474"),
    ("2026-12-08", "Expanded crops with inventory fallbacks", "3060be6"),
    ("2026-12-10", "Crops rebuilt from annotated raw frames", None),
)

TINY_SUPPORT_THRESHOLD = 10


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def round_pc(per_class: dict, classes: list[str]) -> dict:
    out = {}
    for c in classes:
        row = per_class.get(c) or {}
        out[c] = {
            "precision": round(float(row.get("precision", 0)), 3),
            "recall": round(float(row.get("recall", 0)), 3),
            "f1": round(float(row.get("f1-score", row.get("f1", 0))), 3),
            "support": int(row.get("support", 0)),
        }
    return out


def copy_figures() -> dict:
    PUBLIC_DETECT.mkdir(parents=True, exist_ok=True)
    urls = {}
    for key, name in FIGURE_MAP.items():
        src = FIGURES_DIR / name
        if not src.exists():
            continue
        dst = PUBLIC_DETECT / name
        shutil.copy2(src, dst)
        urls[key] = f"examples/detect/{name}"
    return urls


def copy_figure_history() -> list[dict]:
    sources = {
        "correct": FIGURES_DIR / FIGURE_MAP["correct"],
        "incorrect": FIGURES_DIR / FIGURE_MAP["incorrect"],
        "examples": RESULTS_DIR / "detect_cnn_examples.json",
    }
    history = []
    for date, crop_set, commit in FIGURE_HISTORY:
        files = {}
        for kind, source in sources.items():
            if commit:
                source = source.parent / "history" / f"{source.stem}_{date}{source.suffix}"
            public_path = PUBLIC_DETECT / source.name
            shutil.copy2(source, public_path)
            files[kind] = f"examples/detect/{source.name}"
        history.append({
            "date": date,
            "cropSet": crop_set,
            "commit": commit,
            "figures": {kind: files[kind] for kind in ("correct", "incorrect")},
            "examplesFile": files["examples"],
            "examples": read(REPO_DIR / "public" / files["examples"]),
        })
    return history


def main() -> None:
    summary = read(SPLITS_DIR / "detect_summary.json")
    cnn = read(RESULTS_DIR / "detect_cnn_train.json")
    hog = read(RESULTS_DIR / "detect_hog_train.json")
    examples = read(RESULTS_DIR / "detect_cnn_examples.json")
    onnx_parity = read(RESULTS_DIR / "detect_onnx_parity.json")
    onnx_meta = read(ONNX_META)

    if not (summary and cnn and hog):
        raise SystemExit(
            "Missing detect artifacts. Need ml/splits/detect_summary.json and "
            "ml/results/detect_{cnn,hog}_train.json"
        )

    classes = list(cnn["classes"])
    labels = {
        c: (onnx_meta or {}).get("labels", {}).get(c, c.replace("_", " ").title()) for c in classes
    }
    figures = copy_figures()

    tiny = [
        c
        for c in classes
        if int((cnn["test"]["per_class"].get(c) or {}).get("support", 0)) < TINY_SUPPORT_THRESHOLD
    ]

    site = {
        "generatedAt": time.strftime("%Y-%m-%d"),
        "experiment": {
            "id": "phase2_multiclass_crops",
            "title": "Phase 2 · multiclass padded crops",
            "task": cnn.get("task"),
            "note": (
                "This comparison uses crops rebuilt from annotated raw frames. "
                "The Scan fallback averages tiles from full photos. Phase 1 evaluates whole-image "
                "frog versus shrimp identification on its own split."
            ),
            "seed": cnn.get("seed", summary.get("seed")),
        },
        "dataset": {
            "snapshot": "ml/splits/detect_summary.json + detect_manifest.csv",
            "crops": summary["crops"],
            "frames": summary["frames"],
            "classes": len(classes),
            "bySplit": summary["by_split"],
            "framesBySplit": summary.get("frames_by_split"),
            "byLabel": summary["by_label"],
            "bySource": summary.get("by_source"),
            "padding": summary.get("padding"),
            "nearDupExclusions": summary.get("near_dup_exclusions"),
            "ikanHias": summary.get("ikan_hias"),
            "classList": [{"id": c, "name": labels[c], "crops": summary["by_label"].get(c, 0)} for c in classes],
        },
        "models": [
            {
                "id": "detect_hog_svm",
                "name": "HOG + SVM",
                "kind": "classical crop baseline",
                "role": "candidate_crop_eval",
                "status": "trained",
                "artifact": "ml/results/detect_hog_train.json",
                "nTrain": hog["n_train"],
                "nVal": hog["n_val"],
                "nTest": hog["n_test"],
                "config": hog.get("selected") or hog.get("best") or hog.get("hog"),
                "test": {
                    "nCrops": hog["n_test"],
                    "accuracy": round(hog["test"]["accuracy"], 4),
                    "macroF1": round(hog["test"]["macro_f1"], 4),
                    "perClass": round_pc(hog["test"]["per_class"], classes),
                    "confusion": hog["test"]["confusion_matrix"]["matrix"],
                    "confusionLabels": hog["test"]["confusion_matrix"]["labels"],
                },
            },
            {
                "id": "detect_cnn",
                "name": "ResNet-18 (crop)",
                "kind": "deep crop model",
                "role": "candidate_crop_eval",
                "status": "trained",
                "artifact": "ml/results/detect_cnn_train.json",
                "checkpoint": cnn.get("model", "detect_cnn.pt"),
                "nTrain": cnn["n_train"],
                "nVal": cnn["n_val"],
                "nTest": cnn["n_test"],
                "config": {"lr": cnn.get("lr"), "epochs": cnn.get("epochs"), "bestEpoch": cnn.get("best_epoch")},
                "val": {
                    "bestEpoch": cnn.get("best_epoch"),
                    "history": cnn.get("history"),
                },
                "test": {
                    "nCrops": cnn["n_test"],
                    "accuracy": round(cnn["test"]["accuracy"], 4),
                    "macroF1": round(cnn["test"]["macro_f1"], 4),
                    "perClass": round_pc(cnn["test"]["per_class"], classes),
                    "confusion": cnn["test"]["confusion_matrix"]["matrix"],
                    "confusionLabels": cnn["test"]["confusion_matrix"]["labels"],
                },
            },
        ],
        "deployedScan": {
            "role": "deployed_browser_onnx",
            "file": (onnx_meta or {}).get("file"),
            "metaFile": "public/models/resnet18_detect_multiclass.json",
            "checkpoint": (onnx_meta or {}).get("checkpoint"),
            "classes": (onnx_meta or {}).get("classes"),
            "protocol": "full-photo cover-crop tile average (cnnInfer.js) — not single-crop test eval",
            "cropTestArtifact": "ml/results/detect_cnn_train.json",
            "onnxParity": {
                "status": "sampled" if onnx_parity else "unevaluated",
                "artifact": "ml/results/detect_onnx_parity.json" if onnx_parity else None,
                "note": (
                    "Small PT vs ONNX crop parity check only; not a full Scan-gallery score."
                    if onnx_parity
                    else "No ONNX parity artifact found."
                ),
            },
            "scanGalleryEval": "unevaluated_until_labeled_sets_scored",
        },
        "limitations": {
            "tinyTestSupport": tiny,
            "tinySupportThreshold": TINY_SUPPORT_THRESHOLD,
            "note": (
                "Classes with fewer than "
                f"{TINY_SUPPORT_THRESHOLD} test crops have unstable precision/recall/F1. "
                "Macro-F1 is dragged down by rare classes even when accuracy looks decent on majority classes."
            ),
        },
        "figures": figures,
        "figureHistory": copy_figure_history(),
        "examples": {
            "correct": (examples or {}).get("correct") or [],
            "incorrect": (examples or {}).get("incorrect") or [],
            "counts": (examples or {}).get("counts"),
            "note": "Representative crop paths from detect_cnn_examples.json (not republished as individual thumbs).",
        },
    }

    SITE_JSON.parent.mkdir(parents=True, exist_ok=True)
    SITE_JSON.write_text(json.dumps(site, indent=2), encoding="utf-8")
    print(f"Wrote {SITE_JSON}")
    print(f"Figures copied: {sorted(figures)}")
    print(
        f"CNN test acc={site['models'][1]['test']['accuracy']} "
        f"macroF1={site['models'][1]['test']['macroF1']} | "
        f"HOG acc={site['models'][0]['test']['accuracy']} "
        f"macroF1={site['models'][0]['test']['macroF1']}"
    )


if __name__ == "__main__":
    main()
