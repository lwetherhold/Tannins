"""Export the best ResNet-18 checkpoint to ONNX for in-browser Scan predictions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import torch

from cnn_common import CLASSES, IMAGENET_MEAN, IMAGENET_STD, load_checkpoint
from common import CLASS_LABELS, REPO_DIR, SEED

OUT_DIR = REPO_DIR / "public" / "models"
DEFAULT_NAME = "lr_0.0003"  # best by validation macro-F1


def export(name: str, quantize: bool) -> Path:
    model, cfg = load_checkpoint(name)
    model.eval()
    size = cfg.img_size
    dummy = torch.zeros(1, 3, size, size)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stem = "resnet18_adf_neo"
    fp32_path = OUT_DIR / f"{stem}.onnx"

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
    if quantize:
        try:
            from onnxruntime.quantization import QuantType, quantize_dynamic
        except ImportError:
            print("onnxruntime not installed; skipping dynamic quantization", file=sys.stderr)
        else:
            q_path = OUT_DIR / f"{stem}_int8.onnx"
            quantize_dynamic(str(fp32_path), str(q_path), weight_type=QuantType.QUInt8)
            print(f"Wrote {q_path} ({q_path.stat().st_size / 1e6:.1f} MB)")
            out_path = q_path

    meta = {
        "file": out_path.name,
        "fp32File": fp32_path.name,
        "checkpoint": name,
        "classes": list(CLASSES),
        "labels": {c: CLASS_LABELS[c] for c in CLASSES},
        "slugs": {"adf": "african-dwarf-frog", "neo": "neocaridina"},
        "imgSize": size,
        "mean": list(IMAGENET_MEAN),
        "std": list(IMAGENET_STD),
        "seed": SEED,
        "inputName": "input",
        "outputName": "logits",
        "task": "binary classification: African dwarf frog vs Neocaridina shrimp",
        "note": "Whole-image classifier. No bounding boxes. Softmax over logits in the browser.",
    }
    meta_path = OUT_DIR / "resnet18_adf_neo.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Wrote {meta_path}")
    return out_path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--name", default=DEFAULT_NAME, help="checkpoint name under ml/models/cnn_<name>.pt")
    p.add_argument("--no-quantize", action="store_true", help="skip int8 dynamic quantization")
    args = p.parse_args()
    export(args.name, quantize=not args.no_quantize)


if __name__ == "__main__":
    main()
