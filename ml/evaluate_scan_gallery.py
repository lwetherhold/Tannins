"""Evaluate deployed Scan ONNX on scorable gallery images (tile-average protocol).

Mirrors src/lib/cnnInfer.js cover-crop tiles. Does not retrain. Writes:
  ml/results/scan_gallery_eval.json
  src/data/scanEvalResults.json
"""

from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_recall_fscore_support

from common import REPO_DIR, RESULTS_DIR

GALLERY = REPO_DIR / "public" / "scan-gallery"
MANIFEST = GALLERY / "manifest.json"
META = REPO_DIR / "public" / "models" / "resnet18_detect_multiclass.json"
ONNX = REPO_DIR / "public" / "models" / "resnet18_detect_multiclass_int8.onnx"
OUT = RESULTS_DIR / "scan_gallery_eval.json"
SITE = REPO_DIR / "src" / "data" / "scanEvalResults.json"

TILE_FRAC = 0.72
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def cover_tiles(img: Image.Image) -> list[Image.Image]:
    """Match src/lib/cnnInfer.js tileRects (including Math.round center)."""
    w, h = img.size
    short = min(w, h)
    side = max(1, int(round(short * TILE_FRAC)))
    max_x = max(0, w - side)
    max_y = max(0, h - side)
    cx = int(round(max_x / 2))
    cy = int(round(max_y / 2))
    coords = [
        (cx, cy),
        (0, 0),
        (max_x, 0),
        (0, max_y),
        (max_x, max_y),
    ]
    return [img.crop((x, y, x + side, y + side)) for x, y in coords]


def preprocess(tile: Image.Image, size: int) -> np.ndarray:
    tile = tile.convert("RGB").resize((size, size), Image.Resampling.BILINEAR)
    arr = np.asarray(tile).astype(np.float32) / 255.0
    arr = (arr - MEAN) / STD
    return np.transpose(arr, (2, 0, 1))[None, ...]


def predict(session, meta, path: Path) -> tuple[str, float, list]:
    img = Image.open(path).convert("RGB")
    size = int(meta.get("imgSize") or 224)
    logits = None
    for tile in cover_tiles(img):
        x = preprocess(tile, size)
        out = session.run([meta["outputName"]], {meta["inputName"]: x})[0]
        logits = out if logits is None else logits + out
    logits = logits / 5.0
    # softmax
    e = np.exp(logits - logits.max())
    probs = (e / e.sum()).ravel()
    classes = meta["classes"]
    idx = int(probs.argmax())
    top = sorted(
        [{"classId": classes[i], "label": meta["labels"][classes[i]], "confidence": float(probs[i])} for i in range(len(classes))],
        key=lambda r: -r["confidence"],
    )[:5]
    return classes[idx], float(probs[idx]), top


def main() -> None:
    if not ONNX.exists():
        raise SystemExit(f"Missing ONNX {ONNX}")
    meta = json.loads(META.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    images = manifest.get("images") or []
    scorable = [
        i
        for i in images
        if i.get("scorable")
        and i.get("set") == "external_pilot"
        and i.get("overlapStatus") == "verified_held_out"
        and i.get("expectedClassifierId")
        and not i.get("multiAnimal")
        and not i.get("ambiguous")
    ]

    session = ort.InferenceSession(str(ONNX), providers=["CPUExecutionProvider"])
    y_true, y_pred = [], []
    rows = []
    for item in scorable:
        path = GALLERY / item["id"]
        if not path.exists():
            continue
        pred, conf, top = predict(session, meta, path)
        true = item["expectedClassifierId"]
        y_true.append(true)
        y_pred.append(pred)
        rows.append(
            {
                "id": item["id"],
                "true": true,
                "pred": pred,
                "confidence": round(conf, 4),
                "correct": pred == true,
                "top": top,
            }
        )

    classes = meta["classes"]
    if not rows:
        result = {
            "generatedAt": time.strftime("%Y-%m-%d"),
            "status": "unevaluated",
            "note": "No scorable external_pilot images found.",
            "nImages": 0,
        }
    else:
        labels = sorted(set(y_true) | set(y_pred))
        acc = float(accuracy_score(y_true, y_pred))
        macro = float(f1_score(y_true, y_pred, labels=classes, average="macro", zero_division=0))
        p, r, f1, support = precision_recall_fscore_support(
            y_true, y_pred, labels=classes, zero_division=0
        )
        per_class = {
            c: {
                "precision": round(float(p[i]), 3),
                "recall": round(float(r[i]), 3),
                "f1": round(float(f1[i]), 3),
                "support": int(support[i]),
            }
            for i, c in enumerate(classes)
        }
        cm = confusion_matrix(y_true, y_pred, labels=classes).tolist()
        by_true = defaultdict(int)
        for t in y_true:
            by_true[t] += 1
        result = {
            "generatedAt": time.strftime("%Y-%m-%d"),
            "status": "evaluated",
            "protocol": "full-photo cover-crop tile average (5 tiles, frac=0.72) matching cnnInfer.js",
            "model": {
                "file": str(ONNX.relative_to(REPO_DIR)),
                "meta": str(META.relative_to(REPO_DIR)),
                "role": "deployed_browser_onnx",
                "checkpoint": meta.get("checkpoint"),
            },
            "set": "external_pilot",
            "nImages": len(rows),
            "accuracy": round(acc, 4),
            "macroF1": round(macro, 4),
            "perClass": per_class,
            "supportByClass": dict(by_true),
            "confusion": {"labels": classes, "matrix": cm},
            "predictions": rows,
            "note": (
                "Small pilot set only. Partial class coverage remains unfilled. "
                "Do not compare to crop-test Lab numbers as the same task."
            ),
        }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")

    site = {
        "generatedAt": result.get("generatedAt"),
        "status": "partial" if result.get("status") == "evaluated" else result.get("status"),
        "note": "Scan full-photo scores on scorable external_pilot images only. Crop Lab metrics stay separate.",
        "protocol": result.get("protocol"),
        "model": result.get("model"),
        "sets": {
            "external_pilot": {
                "status": result.get("status"),
                "nImages": result.get("nImages", 0),
                "accuracy": result.get("accuracy"),
                "macroF1": result.get("macroF1"),
                "supportByClass": result.get("supportByClass"),
                "perClass": result.get("perClass"),
            },
            "held_out": {
                "status": "unevaluated",
                "note": "Personal candidates lack verified labels — not scored.",
            },
            "challenge": {
                "status": "exploratory_only",
                "note": "Not scored with single-label accuracy.",
            },
            "demo_reference": {
                "status": "not_formal_test",
                "note": "Care-guide stills are demonstration/reference only.",
            },
        },
        "externalPilot": {"coverage": manifest.get("externalPilotCoverage") or {}},
        "cropEvalSeparate": {
            "artifact": "src/data/detectLabResults.json",
            "note": "Phase-2 crop CNN/HOG numbers are not Scan full-photo scores.",
        },
        "artifact": str(OUT.relative_to(REPO_DIR)),
    }
    SITE.write_text(json.dumps(site, indent=2), encoding="utf-8")

    # Update detectLabResults deployed pointer if present
    detect_site = REPO_DIR / "src" / "data" / "detectLabResults.json"
    if detect_site.exists():
        d = json.loads(detect_site.read_text(encoding="utf-8"))
        d.setdefault("deployedScan", {})["scanGalleryEval"] = {
            "status": site["status"],
            "artifact": str(OUT.relative_to(REPO_DIR)),
            "externalPilotAccuracy": result.get("accuracy"),
            "externalPilotMacroF1": result.get("macroF1"),
            "nImages": result.get("nImages"),
        }
        detect_site.write_text(json.dumps(d, indent=2), encoding="utf-8")

    print(f"Wrote {OUT}")
    print(f"Wrote {SITE}")
    if rows:
        print(f"n={len(rows)} acc={result['accuracy']} macroF1={result['macroF1']}")


if __name__ == "__main__":
    main()
