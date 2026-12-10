"""Isolate remaining PT ↔ ONNX disagreements on the 20 scorable pilot photos.

No retrain / no replace of published Scan assets / no deploy.

Steps:
1. Confirm checkpoint, class order, eval mode, JS-parity tiles, logit average.
2. Export a LOCAL float32 ONNX from the same detect_cnn.pt (ml/models/, gitignored).
3. Feed identical float32 tile tensors into PT, local fp32 ONNX, and published int8.
4. Attribute differences (preprocess / export / quantization / aggregation).
5. Document size + runtime tradeoffs; preserve v1/v2 pilot scores separately.

Writes:
  ml/results/scan_pt_onnx_isolation.json
  updates diagnosis + site JSON diagnostics (does not rewrite formal pilot v1/v2 numbers)
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch
from PIL import Image
from torch import nn
from torchvision import models

from diagnose_scan_pilot import (
    CONFIRMED_MULTI,
    GALLERY,
    MANIFEST,
    META_PATH,
    ONNX_INT8,
    PROTOCOL_V1,
    PROTOCOL_V2,
    TILE_FRAC,
    avg_logits_from_image,
    js_tile_rects,
    metrics_bundle,
    pred_from_logits,
    preprocess_tile,
    scorable_items,
    sha256,
    softmax,
)
from common import MODELS_DIR, REPO_DIR, RESULTS_DIR

CKPT = MODELS_DIR / "detect_cnn.pt"
FP32_CANDIDATE = MODELS_DIR / "resnet18_detect_multiclass_fp32_candidate.onnx"
LOCAL_INT8_FROM_CANDIDATE = MODELS_DIR / "resnet18_detect_multiclass_int8_from_candidate.onnx"
OUT = RESULTS_DIR / "scan_pt_onnx_isolation.json"
DIAG = RESULTS_DIR / "scan_pilot_diagnosis.json"
SITE = REPO_DIR / "src" / "data" / "scanEvalResults.json"
DETECT_SITE = REPO_DIR / "src" / "data" / "detectLabResults.json"
EVAL_V1 = RESULTS_DIR / "scan_gallery_eval_v1_original.json"
EVAL_V2 = RESULTS_DIR / "scan_gallery_eval.json"


def load_checkpoint(classes: list[str]):
    blob = torch.load(CKPT, map_location="cpu", weights_only=False)
    ckpt_classes = list(blob["classes"])
    if ckpt_classes != classes:
        raise SystemExit(f"Checkpoint classes != meta: {ckpt_classes} vs {classes}")
    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, len(classes))
    model.load_state_dict(blob["state_dict"])
    model.eval()
    return model, blob


def export_fp32(model: nn.Module, img_size: int) -> Path:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    dummy = torch.zeros(1, 3, img_size, img_size, dtype=torch.float32)
    model.eval()
    torch.onnx.export(
        model,
        dummy,
        FP32_CANDIDATE,
        input_names=["input"],
        output_names=["logits"],
        dynamic_axes={"input": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=17,
        dynamo=False,
    )
    return FP32_CANDIDATE


def quantize_local_int8(fp32_path: Path) -> Path | None:
    try:
        from onnxruntime.quantization import QuantType, quantize_dynamic
    except ImportError:
        return None
    quantize_dynamic(str(fp32_path), str(LOCAL_INT8_FROM_CANDIDATE), weight_type=QuantType.QUInt8)
    return LOCAL_INT8_FROM_CANDIDATE


def ort_session(path: Path):
    return ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])


def run_pt(model: nn.Module, x: np.ndarray) -> np.ndarray:
    with torch.no_grad():
        t = torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32))
        return model(t).detach().cpu().numpy().astype(np.float32)


def run_ort(sess, input_name: str, output_name: str, x: np.ndarray) -> np.ndarray:
    x = np.ascontiguousarray(x, dtype=np.float32)
    return sess.run([output_name], {input_name: x})[0].astype(np.float32)


def tiles_for_image(img: Image.Image, size: int) -> list[np.ndarray]:
    tensors = []
    for x, y, w, h in js_tile_rects(*img.size):
        tile = img.crop((x, y, x + w, y + h))
        tensors.append(preprocess_tile(tile, size))
    return tensors


def avg_from_tile_logits(tile_logits: list[np.ndarray]) -> np.ndarray:
    stacked = np.stack([t.reshape(-1) for t in tile_logits], axis=0)
    return stacked.mean(axis=0, keepdims=True).astype(np.float32)


def summarize_pair(a: np.ndarray, b: np.ndarray) -> dict:
    da = a.reshape(-1).astype(np.float64)
    db = b.reshape(-1).astype(np.float64)
    diff = np.abs(da - db)
    return {
        "maxAbsLogitDiff": float(diff.max()) if diff.size else None,
        "meanAbsLogitDiff": float(diff.mean()) if diff.size else None,
        "argmaxAgree": bool(int(da.argmax()) == int(db.argmax())) if diff.size else None,
        "aArgmax": int(da.argmax()) if diff.size else None,
        "bArgmax": int(db.argmax()) if diff.size else None,
    }


def time_image_pass(run_fn, img: Image.Image, size: int, repeats: int = 1) -> float:
    # warmup
    avg_logits_from_image(img, size, run_fn)
    t0 = time.perf_counter()
    for _ in range(repeats):
        avg_logits_from_image(img, size, run_fn)
    return (time.perf_counter() - t0) / repeats


def main() -> None:
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    classes = list(meta["classes"])
    size = int(meta.get("imgSize") or 224)
    input_name = meta["inputName"]
    output_name = meta["outputName"]

    if not CKPT.exists():
        raise SystemExit(f"Missing checkpoint {CKPT}")
    if not ONNX_INT8.exists():
        raise SystemExit(f"Missing published int8 {ONNX_INT8}")

    model, blob = load_checkpoint(classes)
    img_size = int(blob.get("img_size") or size)

    setup = {
        "checkpoint": str(CKPT.relative_to(REPO_DIR)),
        "checkpointSha256": sha256(CKPT),
        "checkpointBytes": CKPT.stat().st_size,
        "publishedInt8": {
            "path": str(ONNX_INT8.relative_to(REPO_DIR)),
            "sha256": sha256(ONNX_INT8),
            "bytes": ONNX_INT8.stat().st_size,
        },
        "metaClasses": classes,
        "ckptClasses": list(blob["classes"]),
        "classOrderMatch": list(blob["classes"]) == classes,
        "evalMode": "torch.nn.Module.eval() + torch.no_grad()",
        "tileFrac": TILE_FRAC,
        "tileCount": 5,
        "aggregation": "mean of 5 tile logits (not probs)",
        "preprocess": "RGB bilinear resize → /255 → ImageNet mean/std → NCHW float32",
        "sameCheckpointForFp32Export": True,
        "publishedAssetsPreserved": True,
        "note": (
            "Published int8 is not overwritten. Local fp32 (+ optional re-quant int8) "
            "live under ml/models/ (gitignored)."
        ),
    }

    print("Exporting local float32 ONNX from checkpoint…")
    fp32_path = export_fp32(model, img_size)
    print(f"  {fp32_path} ({fp32_path.stat().st_size / 1e6:.2f} MB)")
    local_int8 = quantize_local_int8(fp32_path)
    if local_int8:
        print(f"  {local_int8} ({local_int8.stat().st_size / 1e6:.2f} MB) [local re-quant only]")

    sess_fp32 = ort_session(fp32_path)
    sess_int8 = ort_session(ONNX_INT8)
    sess_local_q = ort_session(local_int8) if local_int8 else None

    # Single random tensor smoke: PT vs fp32 should be near-exact
    rng = np.random.default_rng(0)
    smoke = rng.standard_normal((1, 3, img_size, img_size), dtype=np.float32)
    pt_smoke = run_pt(model, smoke)
    fp_smoke = run_ort(sess_fp32, input_name, output_name, smoke)
    iq_smoke = run_ort(sess_int8, input_name, output_name, smoke)
    smoke_report = {
        "ptVsFp32": summarize_pair(pt_smoke, fp_smoke),
        "ptVsPublishedInt8": summarize_pair(pt_smoke, iq_smoke),
        "fp32VsPublishedInt8": summarize_pair(fp_smoke, iq_smoke),
    }
    if sess_local_q is not None:
        lq_smoke = run_ort(sess_local_q, input_name, output_name, smoke)
        smoke_report["publishedInt8VsLocalRequant"] = summarize_pair(iq_smoke, lq_smoke)
        smoke_report["ptVsLocalRequant"] = summarize_pair(pt_smoke, lq_smoke)

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    items = scorable_items(manifest)
    if len(items) != 20:
        print(f"WARN: expected 20 scorable pilot photos, got {len(items)}")

    rows = []
    y_true = []
    preds = {"pt": [], "fp32": [], "int8": [], "local_int8": []}
    tile_stats = {
        "ptVsFp32": [],
        "ptVsInt8": [],
        "fp32VsInt8": [],
        "ptVsLocalInt8": [],
        "publishedVsLocalInt8": [],
    }
    agg_stats = {k: [] for k in tile_stats}

    for item in items:
        path = GALLERY / item["id"]
        img = Image.open(path).convert("RGB")
        true = item["expectedClassifierId"]
        tensors = tiles_for_image(img, img_size)

        tile_pt, tile_fp, tile_iq, tile_lq = [], [], [], []
        for x in tensors:
            # identical buffer for all runners
            x = np.ascontiguousarray(x, dtype=np.float32)
            lp = run_pt(model, x)
            lf = run_ort(sess_fp32, input_name, output_name, x)
            li = run_ort(sess_int8, input_name, output_name, x)
            tile_pt.append(lp)
            tile_fp.append(lf)
            tile_iq.append(li)
            tile_stats["ptVsFp32"].append(summarize_pair(lp, lf))
            tile_stats["ptVsInt8"].append(summarize_pair(lp, li))
            tile_stats["fp32VsInt8"].append(summarize_pair(lf, li))
            if sess_local_q is not None:
                ll = run_ort(sess_local_q, input_name, output_name, x)
                tile_lq.append(ll)
                tile_stats["ptVsLocalInt8"].append(summarize_pair(lp, ll))
                tile_stats["publishedVsLocalInt8"].append(summarize_pair(li, ll))

        agg_pt = avg_from_tile_logits(tile_pt)
        agg_fp = avg_from_tile_logits(tile_fp)
        agg_iq = avg_from_tile_logits(tile_iq)
        agg_lq = avg_from_tile_logits(tile_lq) if tile_lq else None

        # Also verify aggregation path matches avg_logits_from_image helpers
        def _pt(x):
            return run_pt(model, x)

        def _fp(x):
            return run_ort(sess_fp32, input_name, output_name, x)

        def _iq(x):
            return run_ort(sess_int8, input_name, output_name, x)

        helper_pt = avg_logits_from_image(img, img_size, _pt)
        helper_fp = avg_logits_from_image(img, img_size, _fp)
        helper_iq = avg_logits_from_image(img, img_size, _iq)
        agg_check = {
            "ptHelperMatchesManual": summarize_pair(agg_pt, helper_pt)["maxAbsLogitDiff"] < 1e-5,
            "fp32HelperMatchesManual": summarize_pair(agg_fp, helper_fp)["maxAbsLogitDiff"] < 1e-5,
            "int8HelperMatchesManual": summarize_pair(agg_iq, helper_iq)["maxAbsLogitDiff"] < 1e-5,
        }

        pair_pt_fp = summarize_pair(agg_pt, agg_fp)
        pair_pt_iq = summarize_pair(agg_pt, agg_iq)
        pair_fp_iq = summarize_pair(agg_fp, agg_iq)
        agg_stats["ptVsFp32"].append(pair_pt_fp)
        agg_stats["ptVsInt8"].append(pair_pt_iq)
        agg_stats["fp32VsInt8"].append(pair_fp_iq)

        pt_pred, pt_conf, pt_top = pred_from_logits(agg_pt, classes)
        fp_pred, fp_conf, fp_top = pred_from_logits(agg_fp, classes)
        iq_pred, iq_conf, iq_top = pred_from_logits(agg_iq, classes)

        y_true.append(true)
        preds["pt"].append(pt_pred)
        preds["fp32"].append(fp_pred)
        preds["int8"].append(iq_pred)

        row = {
            "id": item["id"],
            "true": true,
            "pt": {"pred": pt_pred, "confidence": round(pt_conf, 4), "correct": pt_pred == true, "top": pt_top[:3]},
            "fp32": {"pred": fp_pred, "confidence": round(fp_conf, 4), "correct": fp_pred == true, "top": fp_top[:3]},
            "publishedInt8": {
                "pred": iq_pred,
                "confidence": round(iq_conf, 4),
                "correct": iq_pred == true,
                "top": iq_top[:3],
            },
            "agg": {
                "ptVsFp32": pair_pt_fp,
                "ptVsPublishedInt8": pair_pt_iq,
                "fp32VsPublishedInt8": pair_fp_iq,
            },
            "perTileMaxAbs": {
                "ptVsFp32": max(s["maxAbsLogitDiff"] for s in tile_stats["ptVsFp32"][-5:]),
                "ptVsPublishedInt8": max(s["maxAbsLogitDiff"] for s in tile_stats["ptVsInt8"][-5:]),
                "fp32VsPublishedInt8": max(s["maxAbsLogitDiff"] for s in tile_stats["fp32VsInt8"][-5:]),
            },
            "aggregationParity": agg_check,
            "agreements": {
                "ptEqFp32": pt_pred == fp_pred,
                "ptEqInt8": pt_pred == iq_pred,
                "fp32EqInt8": fp_pred == iq_pred,
            },
        }

        if agg_lq is not None:
            lq_pred, lq_conf, lq_top = pred_from_logits(agg_lq, classes)
            preds["local_int8"].append(lq_pred)
            pair_pt_lq = summarize_pair(agg_pt, agg_lq)
            pair_iq_lq = summarize_pair(agg_iq, agg_lq)
            agg_stats["ptVsLocalInt8"].append(pair_pt_lq)
            agg_stats["publishedVsLocalInt8"].append(pair_iq_lq)
            row["localRequantInt8"] = {
                "pred": lq_pred,
                "confidence": round(lq_conf, 4),
                "correct": lq_pred == true,
                "top": lq_top[:3],
            }
            row["agg"]["ptVsLocalRequant"] = pair_pt_lq
            row["agg"]["publishedInt8VsLocalRequant"] = pair_iq_lq
            row["agreements"]["ptEqLocalInt8"] = pt_pred == lq_pred
            row["agreements"]["publishedInt8EqLocalInt8"] = iq_pred == lq_pred

        rows.append(row)

    def agreement_rate(a_key: str, b_key: str) -> float:
        n = len(rows)
        if a_key == "fp32":
            left = [r["fp32"]["pred"] for r in rows]
        elif a_key == "pt":
            left = [r["pt"]["pred"] for r in rows]
        else:
            left = [r["publishedInt8"]["pred"] for r in rows]
        if b_key == "fp32":
            right = [r["fp32"]["pred"] for r in rows]
        elif b_key == "pt":
            right = [r["pt"]["pred"] for r in rows]
        elif b_key == "local_int8":
            right = [r.get("localRequantInt8", {}).get("pred") for r in rows]
        else:
            right = [r["publishedInt8"]["pred"] for r in rows]
        return round(sum(1 for x, y in zip(left, right) if x == y) / n, 4) if n else None

    def max_of(stats_list, field="maxAbsLogitDiff"):
        vals = [s[field] for s in stats_list if s.get(field) is not None]
        return {
            "max": float(max(vals)) if vals else None,
            "mean": float(sum(vals) / len(vals)) if vals else None,
            "argmaxAgreeRate": round(sum(1 for s in stats_list if s.get("argmaxAgree")) / len(stats_list), 4)
            if stats_list
            else None,
        }

    # Runtime on first pilot image (CPU), 3 repeats after warmup inside helper
    sample_img = Image.open(GALLERY / items[0]["id"]).convert("RGB")
    runtime = {
        "device": "CPU",
        "image": items[0]["id"],
        "repeats": 3,
        "secondsPerImage5Tiles": {
            "pytorch": round(time_image_pass(lambda x: run_pt(model, x), sample_img, img_size, 3), 4),
            "onnxFp32": round(
                time_image_pass(lambda x: run_ort(sess_fp32, input_name, output_name, x), sample_img, img_size, 3),
                4,
            ),
            "onnxPublishedInt8": round(
                time_image_pass(lambda x: run_ort(sess_int8, input_name, output_name, x), sample_img, img_size, 3),
                4,
            ),
        },
        "note": "Rough local CPU wall time for one 5-tile pass; not browser WASM.",
    }
    if sess_local_q is not None:
        runtime["secondsPerImage5Tiles"]["onnxLocalRequantInt8"] = round(
            time_image_pass(lambda x: run_ort(sess_local_q, input_name, output_name, x), sample_img, img_size, 3),
            4,
        )

    metrics = {
        "pt": metrics_bundle(y_true, preds["pt"], classes),
        "fp32": metrics_bundle(y_true, preds["fp32"], classes),
        "publishedInt8": metrics_bundle(y_true, preds["int8"], classes),
    }
    if preds["local_int8"] and len(preds["local_int8"]) == len(y_true):
        metrics["localRequantInt8"] = metrics_bundle(y_true, preds["local_int8"], classes)

    disagreements = {
        "ptVsFp32": [r for r in rows if not r["agreements"]["ptEqFp32"]],
        "ptVsPublishedInt8": [r for r in rows if not r["agreements"]["ptEqInt8"]],
        "fp32VsPublishedInt8": [r for r in rows if not r["agreements"]["fp32EqInt8"]],
    }
    if any("ptEqLocalInt8" in r["agreements"] for r in rows):
        disagreements["ptVsLocalRequant"] = [r for r in rows if not r["agreements"].get("ptEqLocalInt8")]
        disagreements["publishedInt8VsLocalRequant"] = [
            r for r in rows if not r["agreements"].get("publishedInt8EqLocalInt8")
        ]

    # Causal attribution from evidence (not assumed)
    attribution = []
    pt_fp_agree = agreement_rate("pt", "fp32")
    fp_iq_agree = agreement_rate("fp32", "int8")
    pt_iq_agree = agreement_rate("pt", "int8")
    smoke_pt_fp = smoke_report["ptVsFp32"]["maxAbsLogitDiff"]

    if smoke_pt_fp is not None and smoke_pt_fp < 1e-4 and pt_fp_agree == 1.0:
        attribution.append(
            {
                "ruledOut": "export_graph_mismatch",
                "evidence": f"PT vs freshly-exported fp32 ONNX: smoke maxAbs={smoke_pt_fp:.2e}, pilot argmax agree={pt_fp_agree}",
            }
        )
        attribution.append(
            {
                "ruledOut": "preprocessing_or_tile_or_aggregation_mismatch_between_pt_and_onnx",
                "evidence": "Identical float32 tile tensors fed to all runners; aggregation is shared mean of logits",
            }
        )
    elif pt_fp_agree != 1.0:
        attribution.append(
            {
                "suspect": "export_or_ort_fp32_numerics",
                "evidence": f"PT vs fp32 argmax agree={pt_fp_agree}; smoke maxAbs={smoke_pt_fp}",
            }
        )

    if pt_fp_agree == 1.0 and fp_iq_agree < 1.0:
        attribution.append(
            {
                "cause": "dynamic_weight_quantization_int8",
                "evidence": (
                    f"PT≡fp32 on all {len(rows)} pilots, but fp32 vs published int8 agree={fp_iq_agree}; "
                    f"agg maxAbs logit diffs are larger for *VsInt8 than PT vs fp32"
                ),
            }
        )

    published_vs_local = agreement_rate("int8", "local_int8") if preds["local_int8"] else None
    if published_vs_local is not None:
        attribution.append(
            {
                "publishedVsLocalRequantArgmaxAgree": published_vs_local,
                "note": (
                    "Local int8 re-quantized from the same fp32 export. "
                    "Exact bitwise match to published int8 is not required; "
                    "compare behavior to see if published int8 is consistent with this checkpoint."
                ),
            }
        )

    # Preserve references to prior protocols
    v1 = json.loads(EVAL_V1.read_text()) if EVAL_V1.exists() else {}
    v2 = json.loads(EVAL_V2.read_text()) if EVAL_V2.exists() else {}

    sizes = {
        "pytorchCheckpointBytes": CKPT.stat().st_size,
        "fp32CandidateBytes": fp32_path.stat().st_size,
        "publishedInt8Bytes": ONNX_INT8.stat().st_size,
        "fp32CandidatePath": str(fp32_path.relative_to(REPO_DIR)),
        "publishedInt8Path": str(ONNX_INT8.relative_to(REPO_DIR)),
        "sizeRatioInt8OverFp32": round(ONNX_INT8.stat().st_size / fp32_path.stat().st_size, 4),
    }
    if local_int8:
        sizes["localRequantInt8Bytes"] = local_int8.stat().st_size
        sizes["localRequantInt8Path"] = str(local_int8.relative_to(REPO_DIR))

    coverage = {
        "nImages": len(rows),
        "supportByClass": metrics["publishedInt8"]["supportByClass"],
        "uncoveredClasses": metrics["publishedInt8"]["uncoveredClasses"],
        "classesWithSupportZeroF1_publishedInt8": metrics["publishedInt8"]["classesWithSupportZeroF1"],
        "macroF1_labels": classes,
        "macroF1_note": metrics["publishedInt8"]["macroF1_note"],
    }

    tradeoff = {
        "publishedInt8Kept": True,
        "doNotSilentlyReplaceDeployedModel": True,
        "accuracyOnSame20Pilot": {
            "pt": metrics["pt"]["accuracy"],
            "fp32": metrics["fp32"]["accuracy"],
            "publishedInt8": metrics["publishedInt8"]["accuracy"],
            "localRequantInt8": (metrics.get("localRequantInt8") or {}).get("accuracy"),
        },
        "macroF1_full_head": {
            "pt": metrics["pt"]["macroF1_over_full_head"],
            "fp32": metrics["fp32"]["macroF1_over_full_head"],
            "publishedInt8": metrics["publishedInt8"]["macroF1_over_full_head"],
            "localRequantInt8": (metrics.get("localRequantInt8") or {}).get("macroF1_over_full_head"),
        },
        "sizeBytes": sizes,
        "runtime": runtime,
        "recommendation": (
            "Keep published int8 as the browser artifact for size. "
            "Document that on soft/full-frame pilot tiles, dynamic int8 can flip argmax vs PT/fp32 "
            "(frog↔shrimp). Float32 matches PT; shipping fp32 would grow ~4× on disk vs int8."
        ),
    }

    report = {
        "generatedAt": time.strftime("%Y-%m-%d"),
        "purpose": "Isolate PT↔ONNX disagreements with identical float32 tile tensors",
        "setup": setup,
        "smokeIdenticalRandomTensor": smoke_report,
        "localArtifacts": {
            "fp32Candidate": str(fp32_path.relative_to(REPO_DIR)),
            "fp32Sha256": sha256(fp32_path),
            "localRequantInt8": str(local_int8.relative_to(REPO_DIR)) if local_int8 else None,
            "localRequantSha256": sha256(local_int8) if local_int8 else None,
            "gitignored": True,
        },
        "agreement": {
            "ptVsFp32": agreement_rate("pt", "fp32"),
            "ptVsPublishedInt8": agreement_rate("pt", "int8"),
            "fp32VsPublishedInt8": agreement_rate("fp32", "int8"),
            "ptVsLocalRequant": agreement_rate("pt", "local_int8") if preds["local_int8"] else None,
            "publishedInt8VsLocalRequant": published_vs_local,
            "nImages": len(rows),
        },
        "logitDiffSummary": {
            "perTile": {k: max_of(v) for k, v in tile_stats.items() if v},
            "aggregated": {k: max_of(v) for k, v in agg_stats.items() if v},
        },
        "metrics": metrics,
        "classCoverage": coverage,
        "disagreements": {
            k: [
                {
                    "id": r["id"],
                    "true": r["true"],
                    "pt": r["pt"],
                    "fp32": r["fp32"],
                    "publishedInt8": r["publishedInt8"],
                    "localRequantInt8": r.get("localRequantInt8"),
                    "agg": r["agg"],
                }
                for r in v
            ]
            for k, v in disagreements.items()
        },
        "attribution": attribution,
        "tradeoff": tradeoff,
        "preservedProtocols": {
            "pilotV1": {
                "artifact": str(EVAL_V1.relative_to(REPO_DIR)) if EVAL_V1.exists() else None,
                "protocol": v1.get("protocol") or PROTOCOL_V1,
                "nImages": v1.get("nImages"),
                "accuracy": v1.get("accuracy"),
                "macroF1": v1.get("macroF1"),
            },
            "pilotV2": {
                "artifact": str(EVAL_V2.relative_to(REPO_DIR)) if EVAL_V2.exists() else None,
                "protocol": v2.get("protocol") or PROTOCOL_V2,
                "nImages": v2.get("nImages"),
                "accuracy": v2.get("accuracy"),
                "macroF1": v2.get("macroF1"),
                "uncoveredClasses": (v2.get("uncoveredClasses") or coverage["uncoveredClasses"]),
                "classesWithSupportZeroF1": v2.get("classesWithSupportZeroF1"),
            },
            "cropVsFull40": {
                "note": "Separate diagnostic in scan_pilot_diagnosis.json; not rewritten here",
                "artifact": "ml/results/scan_pilot_diagnosis.json#cropVsFullPhotoDiagnostic",
            },
        },
        "rows": rows,
        "confirmedCodeErrorsFound": [],
        "note": (
            "Formal external_pilot v1/v2 metrics unchanged by this isolation run. "
            "Published int8 weights untouched."
        ),
    }

    # If PT≡fp32 and helper aggregation checks all true, no code fix needed for this path
    bad_agg = [r["id"] for r in rows if not all(r["aggregationParity"].values())]
    if bad_agg:
        report["confirmedCodeErrorsFound"].append(
            {"id": "aggregation_helper_mismatch", "ids": bad_agg}
        )

    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"agreement": report["agreement"], "attribution": attribution, "tradeoffAccuracy": tradeoff["accuracyOnSame20Pilot"]}, indent=2))
    print(f"Wrote {OUT}")

    # Merge into diagnosis + site diagnostics without altering v1/v2 formal scores
    if DIAG.exists():
        diag = json.loads(DIAG.read_text(encoding="utf-8"))
        diag["ptOnnxIsolation"] = {
            "artifact": str(OUT.relative_to(REPO_DIR)),
            "agreement": report["agreement"],
            "attribution": attribution,
            "tradeoff": {
                "accuracyOnSame20Pilot": tradeoff["accuracyOnSame20Pilot"],
                "macroF1_full_head": tradeoff["macroF1_full_head"],
                "sizeBytes": {
                    "fp32": sizes["fp32CandidateBytes"],
                    "publishedInt8": sizes["publishedInt8Bytes"],
                    "ratioInt8OverFp32": sizes["sizeRatioInt8OverFp32"],
                },
                "runtimeSecondsPerImage5Tiles": runtime["secondsPerImage5Tiles"],
                "recommendation": tradeoff["recommendation"],
            },
            "smokeIdenticalRandomTensor": smoke_report,
            "nDisagreementRows": {k: len(v) for k, v in disagreements.items()},
        }
        DIAG.write_text(json.dumps(diag, indent=2), encoding="utf-8")
        print(f"Updated {DIAG}")

    if SITE.exists():
        site = json.loads(SITE.read_text(encoding="utf-8"))
        site.setdefault("diagnostics", {})["ptOnnxIsolation"] = {
            "artifact": str(OUT.relative_to(REPO_DIR)),
            "ptVsFp32Agree": report["agreement"]["ptVsFp32"],
            "fp32VsPublishedInt8Agree": report["agreement"]["fp32VsPublishedInt8"],
            "ptVsPublishedInt8Agree": report["agreement"]["ptVsPublishedInt8"],
            "cause": next((a.get("cause") for a in attribution if a.get("cause")), None),
            "accuracy": tradeoff["accuracyOnSame20Pilot"],
            "macroF1": tradeoff["macroF1_full_head"],
            "sizeBytes": {
                "fp32": sizes["fp32CandidateBytes"],
                "publishedInt8": sizes["publishedInt8Bytes"],
            },
            "note": "Identical tile tensors; published int8 not replaced. Formal pilot v1/v2 unchanged.",
        }
        # Keep class coverage next to macro-F1 on the pilot set block
        ep = site.setdefault("sets", {}).setdefault("external_pilot", {})
        ep["classCoverageAlongsideMacroF1"] = {
            "macroF1": ep.get("macroF1"),
            "macroF1Labels": ep.get("macroF1Labels") or classes,
            "supportByClass": ep.get("supportByClass") or coverage["supportByClass"],
            "uncoveredClasses": ep.get("uncoveredClasses") or coverage["uncoveredClasses"],
            "classesWithSupportZeroF1": ep.get("classesWithSupportZeroF1")
            or coverage["classesWithSupportZeroF1_publishedInt8"],
        }
        SITE.write_text(json.dumps(site, indent=2), encoding="utf-8")
        print(f"Updated {SITE}")

    if DETECT_SITE.exists():
        d = json.loads(DETECT_SITE.read_text(encoding="utf-8"))
        d.setdefault("deployedScan", {}).setdefault("scanGalleryEval", {})["ptOnnxIsolation"] = {
            "artifact": str(OUT.relative_to(REPO_DIR)),
            "ptVsFp32Agree": report["agreement"]["ptVsFp32"],
            "fp32VsPublishedInt8Agree": report["agreement"]["fp32VsPublishedInt8"],
            "cause": next((a.get("cause") for a in attribution if a.get("cause")), None),
        }
        DETECT_SITE.write_text(json.dumps(d, indent=2), encoding="utf-8")
        print(f"Updated {DETECT_SITE}")


if __name__ == "__main__":
    main()
