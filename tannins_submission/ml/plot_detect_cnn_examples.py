"""Render Phase-2 detect CNN figures and optionally refresh the test examples.

    python ml/plot_detect_cnn_examples.py
    python ml/plot_detect_cnn_examples.py --refresh
"""

from __future__ import annotations

import argparse
import json
import math
import random

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from common import DETECT_CROPS_DIR, DETECT_MANIFEST, FIGURES_DIR, MODELS_DIR, RESULTS_DIR, read_manifest, rows_for

EXAMPLES_JSON = RESULTS_DIR / "detect_cnn_examples.json"
HISTORY_DIR = RESULTS_DIR / "history"
TRAIN_JSON = RESULTS_DIR / "detect_cnn_train.json"
COLS = 4
EXAMPLES_PER_OUTCOME = 8


def collect_prior_example_paths() -> list[str]:
    """Collect every unique crop_path shown across history + current examples."""
    paths: list[str] = []
    seen: set[str] = set()
    sources = sorted(HISTORY_DIR.glob("detect_cnn_examples_*.json")) if HISTORY_DIR.is_dir() else []
    if EXAMPLES_JSON.is_file():
        sources.append(EXAMPLES_JSON)
    for src in sources:
        data = json.loads(src.read_text(encoding="utf-8"))
        for bucket in ("correct", "incorrect"):
            for item in data.get(bucket) or []:
                cp = item.get("crop_path")
                if cp and cp not in seen:
                    seen.add(cp)
                    paths.append(cp)
    return paths


def refresh_examples(result: dict, *, keep_all_unique: bool = True) -> None:
    import torch
    from sklearn.metrics import confusion_matrix
    from torch import nn
    from torch.utils.data import DataLoader
    from torchvision import models

    from train_detect_cnn import CropRows

    path = MODELS_DIR / "detect_cnn.pt"
    checkpoint = torch.load(path, map_location="cpu", weights_only=False)
    classes = checkpoint["classes"]
    if classes != result["classes"] or checkpoint["best_epoch"] != result["best_epoch"]:
        raise SystemExit("The CNN checkpoint and training results describe different runs.")
    rows = rows_for(read_manifest(DETECT_MANIFEST), "test")
    dataset = CropRows(rows, {label: i for i, label in enumerate(classes)}, train=False)
    loader = DataLoader(dataset, batch_size=32)

    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, len(classes))
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()
    predictions, scores, targets = [], [], []
    with torch.inference_mode():
        for images, labels in loader:
            score, prediction = model(images).softmax(dim=1).max(dim=1)
            predictions.extend(prediction.tolist())
            scores.extend(score.tolist())
            targets.extend(labels.tolist())

    matrix = confusion_matrix(targets, predictions, labels=range(len(classes))).tolist()
    if matrix != result["test"]["confusion_matrix"]["matrix"]:
        raise SystemExit("The checkpoint predictions do not match the recorded CNN test matrix.")

    by_path: dict[str, tuple[str, dict]] = {}
    outcomes = {"correct": [], "incorrect": []}
    for row, prediction, score in zip(rows, predictions, scores, strict=True):
        predicted_label = classes[prediction]
        outcome = "correct" if predicted_label == row["label"] else "incorrect"
        rec = {
            "crop_path": row["crop_path"],
            "true": row["label"],
            "pred": predicted_label,
            "confidence": round(score, 6),
            "taxonomy_id": row["taxonomy_id"],
            "source": row["source"],
            "frame_id": row["frame_id"],
        }
        outcomes[outcome].append(rec)
        by_path[row["crop_path"]] = (outcome, rec)

    prior_paths = collect_prior_example_paths() if keep_all_unique else []
    if prior_paths:
        examples = {"correct": [], "incorrect": []}
        for cp in prior_paths:
            hit = by_path.get(cp)
            if hit:
                outcome, rec = hit
                examples[outcome].append(rec)
        note = "All unique test crops from prior Phase-2 montages, re-scored by the current checkpoint."
    else:
        rng = random.Random(checkpoint["seed"])
        examples = {
            kind: rng.sample(items, min(EXAMPLES_PER_OUTCOME, len(items)))
            for kind, items in outcomes.items()
        }
        note = "Seeded test-split sample from the current checkpoint."

    EXAMPLES_JSON.write_text(json.dumps({
        "split": "test",
        "seed": checkpoint["seed"],
        "checkpoint": result["model"],
        "note": note,
        **examples,
        "counts": {f"{kind}_shown": len(items) for kind, items in examples.items()},
    }, indent=2) + "\n", encoding="utf-8")


def plot_metrics(result: dict) -> None:
    history = result["history"]
    epochs = [epoch["epoch"] for epoch in history]
    fig, (loss, score) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    loss.plot(epochs, [epoch["train_loss"] for epoch in history], "o-", label="Training")
    loss.plot(epochs, [epoch["val_loss"] for epoch in history], "o-", label="Validation")
    loss.set(xlabel="Epoch", ylabel="Loss", xticks=epochs)
    score.plot(epochs, [epoch["val_accuracy"] for epoch in history], "o-", label="Validation accuracy")
    score.plot(epochs, [epoch["val_macro_f1"] for epoch in history], "o-", label="Validation macro-F1")
    score.axvline(result["best_epoch"], color="gray", linestyle="--", label="Selected epoch")
    score.set(xlabel="Epoch", ylabel="Score", xticks=epochs, ylim=(0, 1))
    for axis in (loss, score):
        axis.legend()
    fig.suptitle("Phase 2 crop ResNet-18 training")
    fig.savefig(FIGURES_DIR / "detect_cnn_curves.png", dpi=150)
    plt.close(fig)

    from sklearn.metrics import ConfusionMatrixDisplay

    confusion = result["test"]["confusion_matrix"]
    labels = [label.replace("_", " ") for label in confusion["labels"]]
    fig, axis = plt.subplots(figsize=(10, 8), layout="constrained")
    ConfusionMatrixDisplay(np.asarray(confusion["matrix"]), display_labels=labels).plot(
        ax=axis, cmap="copper_r", xticks_rotation=45, colorbar=False, values_format="d",
    )
    axis.set_title(f"Phase 2 crop ResNet-18 test predictions (n={result['n_test']})")
    fig.savefig(FIGURES_DIR / "detect_cnn_confusion.png", dpi=150)
    plt.close(fig)


def _load_crop(crop_path: str) -> Image.Image:
    path = DETECT_CROPS_DIR / crop_path
    if not path.is_file():
        raise FileNotFoundError(f"Missing crop: {path}")
    img = Image.open(path).convert("RGB")
    img.thumbnail((360, 360))
    return img


def _grid(rows: list[dict], title: str, out_name: str) -> None:
    if not rows:
        print(f"Skip {out_name}: no rows")
        return
    n = len(rows)
    ncols = min(COLS, n)
    nrows = math.ceil(n / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(ncols * 3.2, nrows * 3.6))
    flat = np.atleast_1d(axes).ravel()
    for ax in flat:
        ax.axis("off")
    for ax, row in zip(flat, rows):
        img = _load_crop(row["crop_path"])
        ax.imshow(img)
        conf = float(row.get("confidence") or 0)
        ax.set_title(
            f"t={row['true']}\np={row['pred']} ({conf:.2f})",
            fontsize=8,
        )
    fig.suptitle(title, fontsize=12)
    fig.tight_layout()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    out = FIGURES_DIR / out_name
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"Wrote {out} ({n} panels)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Regenerate examples from the trained checkpoint.")
    args = parser.parse_args()
    if args.refresh:
        result = json.loads(TRAIN_JSON.read_text(encoding="utf-8"))
        refresh_examples(result)
        FIGURES_DIR.mkdir(parents=True, exist_ok=True)
        plot_metrics(result)
    if not EXAMPLES_JSON.is_file():
        raise SystemExit(f"Missing {EXAMPLES_JSON}")
    data = json.loads(EXAMPLES_JSON.read_text(encoding="utf-8"))
    _grid(list(data.get("correct") or []), "Detect CNN — correct (test)", "detect_cnn_correct.png")
    _grid(
        list(data.get("incorrect") or []),
        "Detect CNN — incorrect (test)",
        "detect_cnn_incorrect.png",
    )


if __name__ == "__main__":
    main()
