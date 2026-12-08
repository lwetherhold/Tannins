"""Export fine-tuned YOLO detect weights to browser ONNX + meta JSON.

Writes into public/models/:
  yolov8n_detect.onnx          (fp32 / simplified)
  yolov8n_detect_int8.onnx     (dynamic int8 when onnxruntime available)
  yolov8n_detect.json          (class list, input size, box format)
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from common import MODELS_DIR, REPO_DIR, load_label_classes

PUBLIC_MODELS = REPO_DIR / "public" / "models"
DEFAULT_WEIGHTS = MODELS_DIR / "yolo_detect" / "best.pt"
YOLO_SUMMARY = REPO_DIR / "ml" / "yolo_detect" / "summary.json"
TRAIN_RESULTS = REPO_DIR / "ml" / "results" / "yolo_detect_train.json"

CLASS_ORDER = [
    "african_dwarf_frog",
    "betta",
    "celestial_pearl_danio",
    "endler_guppy",
    "golden_tetra",
    "guppy",
    "kuhli_loach",
    "neocaridina",
    "neon_tetra",
    "platy",
    "zebra_danio",
]


def care_slugs() -> dict[str, str]:
    data = load_label_classes()
    guide = data.get("careGuideSlug") or {}
    # Ensure every classifierId has a slug
    out = dict(guide)
    for c in data["classes"]:
        cid = c.get("classifierId")
        if cid and cid not in out and c.get("slug"):
            out[cid] = c["slug"]
    out.setdefault("guppy", "guppy")
    return out


def display_labels() -> dict[str, str]:
    labels = {}
    for c in load_label_classes()["classes"]:
        cid = c.get("classifierId")
        if cid:
            labels.setdefault(cid, c.get("name") or cid)
    labels["guppy"] = "Guppy"
    labels["neocaridina"] = "Neocaridina shrimp"
    return labels


def quantize_dynamic(src: Path, dst: Path) -> bool:
    try:
        from onnxruntime.quantization import QuantType, quantize_dynamic
    except ImportError:
        print("onnxruntime quantization unavailable — skipping int8")
        return False
    quantize_dynamic(
        model_input=str(src),
        model_output=str(dst),
        weight_type=QuantType.QUInt8,
    )
    return dst.is_file()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", type=Path, default=DEFAULT_WEIGHTS)
    parser.add_argument("--imgsz", type=int, default=416)
    parser.add_argument("--skip-int8", action="store_true")
    args = parser.parse_args()

    weights = args.weights
    if not weights.is_file():
        # fallback to ultralytics run path
        alt = MODELS_DIR / "yolo_detect" / "train" / "weights" / "best.pt"
        if alt.is_file():
            weights = alt
        else:
            raise SystemExit(f"Missing weights: {args.weights}")

    from ultralytics import YOLO

    PUBLIC_MODELS.mkdir(parents=True, exist_ok=True)
    model = YOLO(str(weights))

    # Export ONNX (simplify when onnxsim available)
    export_path = model.export(
        format="onnx",
        imgsz=args.imgsz,
        simplify=True,
        opset=12,
        dynamic=False,
    )
    export_path = Path(export_path)
    fp32_name = "yolov8n_detect.onnx"
    int8_name = "yolov8n_detect_int8.onnx"
    fp32_dst = PUBLIC_MODELS / fp32_name
    shutil.copy2(export_path, fp32_dst)

    used_file = fp32_name
    int8_ok = False
    if not args.skip_int8:
        int8_dst = PUBLIC_MODELS / int8_name
        int8_ok = quantize_dynamic(fp32_dst, int8_dst)
        if int8_ok:
            used_file = int8_name
            # Prefer shipping int8; keep fp32 gitignored via .gitignore pattern if large
            print(f"int8: {int8_dst} ({int8_dst.stat().st_size / 1e6:.1f} MB)")

    names = CLASS_ORDER
    # Prefer names from checkpoint if they match length
    ckpt_names = model.names
    if isinstance(ckpt_names, dict) and len(ckpt_names) == len(CLASS_ORDER):
        names = [ckpt_names[i] for i in range(len(ckpt_names))]
    elif isinstance(ckpt_names, (list, tuple)) and len(ckpt_names) == len(CLASS_ORDER):
        names = list(ckpt_names)

    labels = display_labels()
    slugs = care_slugs()
    train_metrics = {}
    if TRAIN_RESULTS.is_file():
        train_metrics = json.loads(TRAIN_RESULTS.read_text(encoding="utf-8")).get("metrics_val") or {}

    meta = {
        "file": used_file,
        "fp32File": fp32_name,
        "int8File": int8_name if int8_ok else None,
        "checkpoint": "yolo_detect",
        "architecture": "yolov8n",
        "task": "detect",
        "classes": names,
        "labels": {c: labels.get(c, c) for c in names},
        "slugs": {c: slugs.get(c, c.replace("_", "-")) for c in names},
        "imgSize": args.imgsz,
        "inputName": "images",
        "outputName": "output0",
        "boxFormat": "yolov8",
        "boxLayout": "channels_first_cxcywh_abs_then_class_scores",
        "note": (
            "Fine-tuned YOLOv8n multi-class detector for Scan. "
            "Output tensor is [1, 4+nc, N] (cx,cy,w,h in input pixels + class scores). "
            "Browser applies confidence threshold + NMS. Crop ResNet remains Lab path."
        ),
        "confThreshold": 0.25,
        "iouThreshold": 0.45,
        "maxDetections": 30,
        "valMetrics": train_metrics,
        "taxonomyFile": "src/data/labelClasses.json",
        "weightsSource": str(weights).replace("\\", "/"),
    }
    meta_path = PUBLIC_MODELS / "yolov8n_detect.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Wrote {fp32_dst} ({fp32_dst.stat().st_size / 1e6:.1f} MB)")
    print(f"Wrote {meta_path}")
    print(f"Serving file field: {used_file}")


if __name__ == "__main__":
    main()
