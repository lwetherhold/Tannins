"""Diagnose external-pilot Scan accuracy without retraining.

1. Verify ONNX/meta/class order vs train JSON + optional detect_cnn.pt
2. Preserve original pilot eval JSON (v1)
3. Align tile math with cnnInfer.js; re-score ONNX
4. If checkpoint present: PT vs ONNX on same pilot images (identical tiles)
5. Separate diagnostic: full-photo tiles vs GT animal crops on detect test frames

Writes:
  ml/results/scan_gallery_eval_v1_original.json  (copy of first published pilot result)
  ml/results/scan_pilot_diagnosis.json
  updates ml/results/scan_gallery_eval.json + src/data/scanEvalResults.json
"""

from __future__ import annotations

import hashlib
import json
import shutil
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_recall_fscore_support

from common import DETECT_CROPS_DIR, DETECT_MANIFEST, MODELS_DIR, REPO_DIR, RESULTS_DIR, read_manifest, rows_for

GALLERY = REPO_DIR / "public" / "scan-gallery"
MANIFEST = GALLERY / "manifest.json"
META_PATH = REPO_DIR / "public" / "models" / "resnet18_detect_multiclass.json"
ONNX_INT8 = REPO_DIR / "public" / "models" / "resnet18_detect_multiclass_int8.onnx"
ONNX_FP32 = REPO_DIR / "public" / "models" / "resnet18_detect_multiclass.onnx"
CKPT = MODELS_DIR / "detect_cnn.pt"
TRAIN_JSON = RESULTS_DIR / "detect_cnn_train.json"
EVAL_OUT = RESULTS_DIR / "scan_gallery_eval.json"
EVAL_V1 = RESULTS_DIR / "scan_gallery_eval_v1_original.json"
DIAG_OUT = RESULTS_DIR / "scan_pilot_diagnosis.json"
SITE = REPO_DIR / "src" / "data" / "scanEvalResults.json"

TILE_FRAC = 0.72
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

# Confirmed multi-animal / non-single-label pilot photos (visual review 2026-12-07)
CONFIRMED_MULTI = {
    "external_pilot/guppy/guppy__04.jpg",
    "external_pilot/endler_guppy/endler_guppy__04.jpg",
    "external_pilot/neocaridina/neocaridina__04.jpg",
    "external_pilot/zebra_danio/zebra_danio__02.jpg",
}

PROTOCOL_V1 = "full-photo cover-crop tile average (5 tiles, frac=0.72) matching cnnInfer.js"
PROTOCOL_V2 = (
    "full-photo cover-crop tile average (5 tiles, frac=0.72); "
    "center tile uses JS Math.round parity; multi-animal pilot images excluded from formal score"
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def js_tile_rects(width: int, height: int, frac: float = TILE_FRAC) -> list[tuple[int, int, int, int]]:
    """Match src/lib/cnnInfer.js tileRects exactly."""
    short = min(width, height)
    side = max(1, int(round(short * frac)))
    max_x = max(0, width - side)
    max_y = max(0, height - side)
    cx = int(round(max_x / 2))
    cy = int(round(max_y / 2))
    return [
        (cx, cy, side, side),
        (0, 0, side, side),
        (max_x, 0, side, side),
        (0, max_y, side, side),
        (max_x, max_y, side, side),
    ]


def preprocess_tile(tile: Image.Image, size: int) -> np.ndarray:
    tile = tile.convert("RGB").resize((size, size), Image.Resampling.BILINEAR)
    arr = np.asarray(tile).astype(np.float32) / 255.0
    arr = (arr - MEAN) / STD
    return np.transpose(arr, (2, 0, 1))[None, ...]


def avg_logits_from_image(img: Image.Image, size: int, run_fn) -> np.ndarray:
    logits = None
    for x, y, w, h in js_tile_rects(*img.size):
        tile = img.crop((x, y, x + w, y + h))
        out = run_fn(preprocess_tile(tile, size))
        logits = out if logits is None else logits + out
    return logits / 5.0


def softmax(logits: np.ndarray) -> np.ndarray:
    e = np.exp(logits - logits.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def pred_from_logits(logits: np.ndarray, classes: list[str]) -> tuple[str, float, list]:
    probs = softmax(logits).ravel()
    idx = int(probs.argmax())
    top = sorted(
        [{"classId": classes[i], "confidence": float(probs[i])} for i in range(len(classes))],
        key=lambda r: -r["confidence"],
    )[:5]
    return classes[idx], float(probs[idx]), top


def metrics_bundle(y_true, y_pred, classes):
    present = sorted(set(y_true))
    zero_f1 = []
    per = {}
    p, r, f1, support = precision_recall_fscore_support(y_true, y_pred, labels=classes, zero_division=0)
    for i, c in enumerate(classes):
        row = {
            "precision": round(float(p[i]), 3),
            "recall": round(float(r[i]), 3),
            "f1": round(float(f1[i]), 3),
            "support": int(support[i]),
        }
        per[c] = row
        if support[i] > 0 and f1[i] == 0:
            zero_f1.append(c)
    uncovered = [c for c in classes if int(support[classes.index(c)]) == 0]
    # Macro-F1 over the fixed 10-class head (sklearn labels=classes), including zeros for present-but-wrong.
    macro_all = float(f1_score(y_true, y_pred, labels=classes, average="macro", zero_division=0))
    # Macro-F1 only over classes with support > 0 (same as all here if every class appears)
    supported = [c for c in classes if per[c]["support"] > 0]
    macro_supported = float(f1_score(y_true, y_pred, labels=supported, average="macro", zero_division=0)) if supported else None
    return {
        "nImages": len(y_true),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4) if y_true else None,
        "macroF1_over_full_head": round(macro_all, 4),
        "macroF1_labels": classes,
        "macroF1_note": (
            "macroF1_over_full_head averages F1 across all 10 head classes (zero_division=0). "
            "Classes with support>0 and F1=0 are evaluated failures, not uncovered. "
            "Uncovered = support 0 in this scored set."
        ),
        "macroF1_over_supported_only": round(macro_supported, 4) if macro_supported is not None else None,
        "perClass": per,
        "supportByClass": {c: per[c]["support"] for c in classes},
        "classesWithSupportZeroF1": zero_f1,
        "uncoveredClasses": uncovered,
        "confusion": {
            "labels": classes,
            "matrix": confusion_matrix(y_true, y_pred, labels=classes).tolist() if y_true else [],
        },
        "predCounts": dict(Counter(y_pred)),
        "trueCounts": dict(Counter(y_true)),
    }


def load_pt(classes: list[str]):
    import torch
    from torch import nn
    from torchvision import models

    blob = torch.load(CKPT, map_location="cpu", weights_only=False)
    ckpt_classes = list(blob["classes"])
    if ckpt_classes != classes:
        raise SystemExit(f"Checkpoint classes != meta: {ckpt_classes} vs {classes}")
    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, len(classes))
    model.load_state_dict(blob["state_dict"])
    model.eval()

    def run(x: np.ndarray) -> np.ndarray:
        with torch.no_grad():
            t = torch.from_numpy(x)
            return model(t).numpy()

    return run, ckpt_classes, blob.get("img_size", 224)


def onnx_runner(path: Path, input_name: str, output_name: str):
    sess = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])

    def run(x: np.ndarray) -> np.ndarray:
        return sess.run([output_name], {input_name: x})[0]

    return run


def scorable_items(manifest: dict) -> list[dict]:
    return [
        i
        for i in (manifest.get("images") or [])
        if i.get("scorable")
        and i.get("set") == "external_pilot"
        and i.get("overlapStatus") == "verified_held_out"
        and i.get("expectedClassifierId")
        and not i.get("multiAnimal")
        and not i.get("ambiguous")
        and i["id"] not in CONFIRMED_MULTI
    ]


def mark_multi_in_manifest(manifest: dict) -> int:
    n = 0
    for i in manifest.get("images") or []:
        if i["id"] not in CONFIRMED_MULTI:
            continue
        i["set"] = "challenge"
        i["group"] = "challenge"
        i["subgroup"] = "multiple_animals"
        i["multiAnimal"] = True
        i["ambiguous"] = True
        i["scorable"] = False
        i["difficulty"] = sorted(set((i.get("difficulty") or []) + ["multiple_animals"]))
        i["note"] = (
            "Confirmed multi-animal / busy-frame pilot photo after visual review; "
            "moved to challenge — excluded from formal single-label pilot metrics."
        )
        n += 1
    # refresh coverage from remaining external_pilot
    cov = Counter(
        i["expectedClassifierId"]
        for i in manifest["images"]
        if i.get("set") == "external_pilot" and i.get("expectedClassifierId")
    )
    manifest["externalPilotCoverage"] = {
        c: {
            "target": "3-5",
            "downloaded": cov.get(c, 0),
            "status": "ok" if cov.get(c, 0) >= 3 else ("partial" if cov.get(c, 0) else "unfilled"),
        }
        for c in (manifest.get("supportedClasses") or [])
    }
    return n


def score_set(items, classes, size, run_fn, label_key="expectedClassifierId"):
    y_true, y_pred, rows = [], [], []
    for item in items:
        path = GALLERY / item["id"]
        if not path.exists():
            continue
        img = Image.open(path).convert("RGB")
        logits = avg_logits_from_image(img, size, run_fn)
        pred, conf, top = pred_from_logits(logits, classes)
        true = item[label_key]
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
                "size": list(img.size),
            }
        )
    return metrics_bundle(y_true, y_pred, classes), rows


def _padded_crop(img: Image.Image, box: dict, padding: float = 0.1) -> Image.Image | None:
    w, h = img.size
    x, y, bw, bh = float(box["x"]), float(box["y"]), float(box["w"]), float(box["h"])
    px, py = bw * padding, bh * padding
    left = max(0, (x - px) * w)
    top = max(0, (y - py) * h)
    right = min(w, (x + bw + px) * w)
    bottom = min(h, (y + bh + py) * h)
    if right <= left + 1 or bottom <= top + 1:
        return None
    return img.crop((int(left), int(top), int(right), int(bottom)))


def crop_vs_full_diagnostic(classes, size, run_fn, n_frames: int = 40):
    """Full-photo tiles vs GT padded crop on detect test frames (separate from pilot)."""
    boxes_path = REPO_DIR / "ml" / "labels" / "boxes.json"
    if not DETECT_MANIFEST.exists():
        return {"status": "unevaluated", "note": "detect_manifest missing"}

    boxes_by_stem = {}
    if boxes_path.exists():
        raw = json.loads(boxes_path.read_text(encoding="utf-8"))
        # boxes.json is typically {filename: {boxes: [...]}} or similar inventory map
        if isinstance(raw, dict):
            for k, v in raw.items():
                stem = Path(str(k)).stem.replace(" ", "_")
                boxes_by_stem[stem] = v

    rows = rows_for(read_manifest(DETECT_MANIFEST), "test")
    by_frame = {}
    for r in rows:
        fid = r["frame_id"]
        if fid in by_frame:
            continue
        frame_candidates = [
            REPO_DIR / "data" / r["frame_id"],
            REPO_DIR / r["frame_id"],
            REPO_DIR / "data" / "images" / Path(r["frame_id"]).name,
        ]
        frame_path = next((p for p in frame_candidates if p.exists()), None)
        if frame_path is None:
            continue

        crop_path = DETECT_CROPS_DIR / r["crop_path"]
        crop_img = None
        crop_source = None
        if crop_path.exists():
            crop_img = Image.open(crop_path).convert("RGB")
            crop_source = "detect_crops"
        else:
            # On-the-fly GT crop from boxes.json when detect_crops/ is absent
            stem = Path(r["frame_id"]).stem
            entry = boxes_by_stem.get(stem) or boxes_by_stem.get(stem.replace("_", " "))
            boxes = None
            if isinstance(entry, dict):
                boxes = entry.get("boxes") or entry.get("annotations")
            elif isinstance(entry, list):
                boxes = entry
            if boxes:
                idx = max(0, int(r.get("box_index") or 1) - 1)
                if idx < len(boxes):
                    full = Image.open(frame_path).convert("RGB")
                    crop_img = _padded_crop(full, boxes[idx], padding=0.1)
                    crop_source = "boxes.json_onthefly"

        if crop_img is None:
            continue
        by_frame[fid] = {
            **r,
            "frame_path": str(frame_path),
            "crop_img": crop_img,
            "crop_source": crop_source,
        }
        if len(by_frame) >= n_frames:
            break

    if not by_frame:
        return {
            "status": "unevaluated",
            "note": "No paired frame+GT-box crops available locally (detect_crops missing; boxes unmatched).",
        }

    agree = 0
    full_correct = 0
    crop_correct = 0
    details = []
    for fid, r in by_frame.items():
        true = r["label"]
        full_img = Image.open(r["frame_path"]).convert("RGB")
        crop_img = r["crop_img"]
        full_logits = avg_logits_from_image(full_img, size, run_fn)
        crop_logits = run_fn(preprocess_tile(crop_img, size))
        full_pred, full_conf, _ = pred_from_logits(full_logits, classes)
        crop_pred, crop_conf, _ = pred_from_logits(crop_logits, classes)
        same = full_pred == crop_pred
        agree += int(same)
        full_correct += int(full_pred == true)
        crop_correct += int(crop_pred == true)
        details.append(
            {
                "frame_id": fid,
                "true": true,
                "fullPred": full_pred,
                "fullConf": round(full_conf, 4),
                "cropPred": crop_pred,
                "cropConf": round(crop_conf, 4),
                "agree": same,
                "cropSource": r["crop_source"],
            }
        )
    n = len(details)
    return {
        "status": "evaluated",
        "note": (
            "Separate diagnostic on detect TEST frames with GT boxes/crops. "
            "Not the external pilot set. Full = Scan tile average; crop = single GT padded crop resize."
        ),
        "nFrames": n,
        "fullPhotoAccuracy": round(full_correct / n, 4),
        "gtCropAccuracy": round(crop_correct / n, 4),
        "fullVsCropAgreement": round(agree / n, 4),
        "sample": details[:12],
    }


def main() -> None:
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    train = json.loads(TRAIN_JSON.read_text(encoding="utf-8")) if TRAIN_JSON.exists() else {}
    classes = list(meta["classes"])
    size = int(meta.get("imgSize") or 224)

    # Preserve original published pilot result
    if EVAL_OUT.exists() and not EVAL_V1.exists():
        shutil.copy2(EVAL_OUT, EVAL_V1)
    elif EVAL_OUT.exists() and EVAL_V1.exists():
        pass
    else:
        raise SystemExit("Missing prior scan_gallery_eval.json to archive")

    original = json.loads(EVAL_V1.read_text(encoding="utf-8"))

    verification = {
        "metaClasses": classes,
        "metaClassCount": len(classes),
        "trainClasses": train.get("classes"),
        "metaMatchesTrainOrder": classes == train.get("classes"),
        "onnxInt8": {
            "path": str(ONNX_INT8.relative_to(REPO_DIR)),
            "sha256": sha256(ONNX_INT8),
            "bytes": ONNX_INT8.stat().st_size,
        },
        "legacyBinaryPresent": (REPO_DIR / "public/models/resnet18_adf_neo_int8.onnx").exists(),
        "legacyBinaryUsedByScan": False,
        "scanMetaUrl": "public/models/resnet18_detect_multiclass.json",
        "stale11ClassMapping": False,
        "notes": [],
    }
    sess = ort.InferenceSession(str(ONNX_INT8), providers=["CPUExecutionProvider"])
    out_shape = sess.get_outputs()[0].shape
    verification["onnxOutputShape"] = out_shape
    verification["onnxNClasses"] = int(out_shape[-1]) if out_shape[-1] is not None else None
    if verification["onnxNClasses"] != 10:
        verification["notes"].append("UNEXPECTED class count in ONNX output")
    if classes != train.get("classes"):
        verification["notes"].append("Meta class order differs from detect_cnn_train.json")
    else:
        verification["notes"].append("10-class head matches train JSON order; not an 11-class/guppy-split mapping.")

    # Manifest cleanup for confirmed multi-animal
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    moved = mark_multi_in_manifest(manifest)
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    items = scorable_items(manifest)
    run_int8 = onnx_runner(ONNX_INT8, meta["inputName"], meta["outputName"])
    m_int8, rows_int8 = score_set(items, classes, size, run_int8)

    pt_block = {"status": "unevaluated", "note": f"Checkpoint not found at {CKPT}"}
    disagreements = []
    if CKPT.exists():
        run_pt, ckpt_classes, _ = load_pt(classes)
        m_pt, rows_pt = score_set(items, classes, size, run_pt)
        by_id = {r["id"]: r for r in rows_pt}
        for r in rows_int8:
            other = by_id.get(r["id"])
            if not other:
                continue
            if other["pred"] != r["pred"]:
                disagreements.append(
                    {
                        "id": r["id"],
                        "true": r["true"],
                        "onnxPred": r["pred"],
                        "onnxConf": r["confidence"],
                        "ptPred": other["pred"],
                        "ptConf": other["confidence"],
                    }
                )
        pt_block = {
            "status": "evaluated",
            "checkpoint": str(CKPT.relative_to(REPO_DIR)),
            "classesMatchMeta": ckpt_classes == classes,
            "metrics": m_pt,
            "disagreementsWithOnnxInt8": disagreements,
            "nDisagreements": len(disagreements),
            "note": "Same JS-parity tiles + ImageNet normalize; no retraining.",
        }
        verification["checkpointClasses"] = ckpt_classes
        verification["checkpointMatchesMeta"] = ckpt_classes == classes

    fp32_block = {"status": "unevaluated"}
    if ONNX_FP32.exists():
        run_fp32 = onnx_runner(ONNX_FP32, meta["inputName"], meta["outputName"])
        m_fp32, rows_fp32 = score_set(items, classes, size, run_fp32)
        fp32_block = {"status": "evaluated", "metrics": m_fp32, "path": str(ONNX_FP32.relative_to(REPO_DIR))}

    crop_diag = crop_vs_full_diagnostic(classes, size, run_int8)

    # Error review notes (confirmed vs hypothesis)
    error_review = {
        "confirmedBugsFixed": [
            {
                "id": "tile_center_parity",
                "detail": "Python eval used (w-side)//2; browser uses Math.round(max/2). Diagnose+eval now match JS.",
            },
            {
                "id": "multi_animal_scored_as_single_label",
                "detail": f"Moved {moved} confirmed multi-animal pilot images to challenge/unscorable: {sorted(CONFIRMED_MULTI)}",
            },
        ],
        "hypotheses": [
            {
                "id": "domain_shift_illustration_museum",
                "detail": "B&W scientific plates / atypical studio crops (e.g. golden_tetra__01, some kuhli plates) differ from training tank crops.",
            },
            {
                "id": "full_frame_frog_shrimp_prior",
                "detail": "Crop-trained head + tile average still collapses many busy/full frames to african_dwarf_frog or neocaridina (known Scan limitation).",
            },
            {
                "id": "extreme_aspect_ratio_stretch",
                "detail": "Very wide plates (e.g. kuhli_loach__02 ~990x238) stretch heavily when each square tile is resized to 224.",
            },
        ],
        "incorrectExamples": [r for r in rows_int8 if not r["correct"]],
        "correctExamples": [r for r in rows_int8 if r["correct"]],
    }

    revised = {
        "generatedAt": time.strftime("%Y-%m-%d"),
        "status": "evaluated",
        "version": 2,
        "protocol": PROTOCOL_V2,
        "preservesOriginal": {
            "artifact": str(EVAL_V1.relative_to(REPO_DIR)),
            "protocol": original.get("protocol"),
            "nImages": original.get("nImages"),
            "accuracy": original.get("accuracy"),
            "macroF1": original.get("macroF1"),
        },
        "model": {
            "file": str(ONNX_INT8.relative_to(REPO_DIR)),
            "meta": str(META_PATH.relative_to(REPO_DIR)),
            "role": "deployed_browser_onnx",
            "checkpoint": meta.get("checkpoint"),
            "verification": verification,
        },
        "set": "external_pilot",
        "pilotImagesExcludedFromTraining": True,
        **{k: m_int8[k] for k in m_int8},
        "accuracy": m_int8["accuracy"],
        "macroF1": m_int8["macroF1_over_full_head"],
        "predictions": rows_int8,
        "metricDeltaVsV1": {
            "nImages": {"v1": original.get("nImages"), "v2": m_int8["nImages"]},
            "accuracy": {"v1": original.get("accuracy"), "v2": m_int8["accuracy"]},
            "macroF1": {"v1": original.get("macroF1"), "v2": m_int8["macroF1_over_full_head"]},
            "cause": "JS tile-center parity + exclude confirmed multi-animal photos from formal pilot score",
        },
        "note": (
            "Revised formal pilot score after confirmed eval fixes. Original v1 preserved. "
            "Do not compare to crop-test Lab numbers as the same task."
        ),
    }

    EVAL_OUT.write_text(json.dumps(revised, indent=2), encoding="utf-8")

    diagnosis = {
        "generatedAt": time.strftime("%Y-%m-%d"),
        "verification": verification,
        "originalV1": {
            "artifact": str(EVAL_V1.relative_to(REPO_DIR)),
            "nImages": original.get("nImages"),
            "accuracy": original.get("accuracy"),
            "macroF1": original.get("macroF1"),
            "protocol": original.get("protocol"),
        },
        "revisedV2": {
            "artifact": str(EVAL_OUT.relative_to(REPO_DIR)),
            "metrics": m_int8,
            "protocol": PROTOCOL_V2,
            "movedToChallenge": sorted(CONFIRMED_MULTI),
        },
        "pytorchVsOnnx": pt_block,
        "onnxFp32": fp32_block,
        "cropVsFullPhotoDiagnostic": crop_diag,
        "errorReview": error_review,
        "externalPilotCoverage": manifest.get("externalPilotCoverage"),
    }
    DIAG_OUT.write_text(json.dumps(diagnosis, indent=2), encoding="utf-8")

    site = {
        "generatedAt": revised["generatedAt"],
        "status": "partial",
        "note": (
            "Scan full-photo scores on scorable external_pilot images. "
            "v1 original preserved; v2 applies confirmed eval fixes only (no retrain)."
        ),
        "protocol": PROTOCOL_V2,
        "model": revised["model"],
        "sets": {
            "external_pilot": {
                "status": "evaluated",
                "version": 2,
                "nImages": m_int8["nImages"],
                "accuracy": m_int8["accuracy"],
                "macroF1": m_int8["macroF1_over_full_head"],
                "macroF1Labels": m_int8["macroF1_labels"],
                "macroF1Note": m_int8["macroF1_note"],
                "classesWithSupportZeroF1": m_int8["classesWithSupportZeroF1"],
                "uncoveredClasses": m_int8["uncoveredClasses"],
                "supportByClass": m_int8["supportByClass"],
                "perClass": m_int8["perClass"],
                "confusion": m_int8["confusion"],
                "predCounts": m_int8["predCounts"],
                "preservesOriginalV1": revised["preservesOriginal"],
                "metricDeltaVsV1": revised["metricDeltaVsV1"],
            },
            "held_out": {"status": "unevaluated", "note": "Personal candidates lack verified labels."},
            "challenge": {"status": "exploratory_only", "note": "Includes confirmed multi-animal pilot moves."},
            "demo_reference": {"status": "not_formal_test"},
        },
        "diagnostics": {
            "artifact": str(DIAG_OUT.relative_to(REPO_DIR)),
            "pytorchVsOnnx": {
                "status": pt_block.get("status"),
                "nDisagreements": pt_block.get("nDisagreements"),
            },
            "cropVsFullPhoto": {
                "status": crop_diag.get("status"),
                "fullPhotoAccuracy": crop_diag.get("fullPhotoAccuracy"),
                "gtCropAccuracy": crop_diag.get("gtCropAccuracy"),
                "agreement": crop_diag.get("fullVsCropAgreement"),
            },
        },
        "externalPilot": {"coverage": manifest.get("externalPilotCoverage") or {}},
        "cropEvalSeparate": {
            "artifact": "src/data/detectLabResults.json",
            "note": "Phase-2 crop CNN/HOG numbers are not Scan full-photo scores.",
        },
        "artifact": str(EVAL_OUT.relative_to(REPO_DIR)),
    }
    SITE.write_text(json.dumps(site, indent=2), encoding="utf-8")

    # Point Lab deployed summary at diagnosis
    detect_site = REPO_DIR / "src" / "data" / "detectLabResults.json"
    if detect_site.exists():
        d = json.loads(detect_site.read_text(encoding="utf-8"))
        d.setdefault("deployedScan", {})["scanGalleryEval"] = {
            "status": "evaluated_v2",
            "artifact": str(EVAL_OUT.relative_to(REPO_DIR)),
            "originalV1": str(EVAL_V1.relative_to(REPO_DIR)),
            "diagnosis": str(DIAG_OUT.relative_to(REPO_DIR)),
            "externalPilotAccuracy": m_int8["accuracy"],
            "externalPilotMacroF1": m_int8["macroF1_over_full_head"],
            "nImages": m_int8["nImages"],
            "ptOnnxDisagreements": pt_block.get("nDisagreements"),
        }
        detect_site.write_text(json.dumps(d, indent=2), encoding="utf-8")

    print("verification", json.dumps(verification, indent=2))
    print("v1", original.get("nImages"), original.get("accuracy"), original.get("macroF1"))
    print("v2", m_int8["nImages"], m_int8["accuracy"], m_int8["macroF1_over_full_head"])
    print("zero-F1 with support", m_int8["classesWithSupportZeroF1"])
    print("uncovered", m_int8["uncoveredClasses"])
    print("PT disagreements", pt_block.get("nDisagreements"))
    print("crop-vs-full", crop_diag.get("status"), crop_diag.get("fullPhotoAccuracy"), crop_diag.get("gtCropAccuracy"))
    print(f"Wrote {EVAL_V1}")
    print(f"Wrote {EVAL_OUT}")
    print(f"Wrote {DIAG_OUT}")
    print(f"Wrote {SITE}")


if __name__ == "__main__":
    main()
