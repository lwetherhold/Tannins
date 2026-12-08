"""Export the multi-class detect crop ResNet to ONNX for in-browser Scan."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import torch
from torch import nn
from torchvision import models

from common import LABEL_CLASSES_PATH, MODELS_DIR, REPO_DIR, SEED, load_label_classes
from cnn_common import IMAGENET_MEAN, IMAGENET_STD

OUT_DIR = REPO_DIR / "public" / "models"
CKPT = MODELS_DIR / "detect_cnn.pt"
STEM = "resnet18_detect_multiclass"


def care_slug(class_id: str) -> str:
    data = load_label_classes()
    mapping = data.get("careGuideSlug") or {}
    if class_id in mapping:
        return mapping[class_id]
    for c in data["classes"]:
        if c["id"] == class_id and c.get("slug"):
            return c["slug"]
    return class_id.replace("_", "-")


def display_name(class_id: str) -> str:
    if class_id == "guppy":
        return "Guppy"
    classes = load_label_classes()["classes"]
    for c in classes:
        if c["id"] == class_id:
            return c["name"]
    for c in classes:
        if c.get("classifierId") == class_id:
            return c["name"]
    return class_id.replace("_", " ").title()


def main() -> None:
    if not CKPT.is_file():
        raise SystemExit(f"Missing {CKPT} — run ml/train_detect_cnn.py first.")

    blob = torch.load(CKPT, map_location="cpu", weights_only=False)
    classes = list(blob["classes"])
    img_size = int(blob.get("img_size") or 224)

    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, len(classes))
    model.load_state_dict(blob["state_dict"])
    model.eval()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fp32_path = OUT_DIR / f"{STEM}.onnx"
    dummy = torch.zeros(1, 3, img_size, img_size)
    torch.onnx.export(
        model,
        dummy,
        fp32_path,
        input_names=["input"],
        output_names=["logits"],
        dynamic_axes={"input": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=17,
        dynamo=False,
    )
    print(f"Wrote {fp32_path} ({fp32_path.stat().st_size / 1e6:.1f} MB)")

    out_path = fp32_path
    try:
        from onnxruntime.quantization import QuantType, quantize_dynamic
    except ImportError:
        print("onnxruntime not installed; skipping int8", file=sys.stderr)
    else:
        q_path = OUT_DIR / f"{STEM}_int8.onnx"
        quantize_dynamic(str(fp32_path), str(q_path), weight_type=QuantType.QUInt8)
        print(f"Wrote {q_path} ({q_path.stat().st_size / 1e6:.1f} MB)")
        out_path = q_path

    meta = {
        "file": out_path.name,
        "fp32File": fp32_path.name,
        "checkpoint": "detect_cnn",
        "classes": classes,
        "labels": {c: display_name(c) for c in classes},
        "slugs": {c: care_slug(c) for c in classes},
        "imgSize": img_size,
        "mean": list(IMAGENET_MEAN),
        "std": list(IMAGENET_STD),
        "seed": SEED,
        "inputName": "input",
        "outputName": "logits",
        "task": "multi-class species ID on a tank/animal photo (best used on a centered animal / crop)",
        "note": (
            "Softmax over classifierId classes from the detection-crop ResNet "
            "(Lab + Scan fallback). Live Scan primary path is YOLOv8n; "
            "ideal input for this crop head is one centered individual."
        ),
        "taxonomyFile": str(LABEL_CLASSES_PATH.relative_to(REPO_DIR)).replace("\\", "/"),
    }
    meta_path = OUT_DIR / f"{STEM}.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Wrote {meta_path}")


if __name__ == "__main__":
    main()
