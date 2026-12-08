"""A3: deep baseline — ResNet-18 multi-class on padded detection crops.

Same split/crops as train_detect_hog_svm.py. Selects best epoch by val macro-F1,
then scores the held-out test split once.

Writes:
  ml/models/detect_cnn.pt
  ml/results/detect_cnn_train.json
"""

from __future__ import annotations

import copy
import json
import random
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

from common import DETECT_CROPS_DIR, DETECT_MANIFEST, MODELS_DIR, RESULTS_DIR, SEED, read_manifest, rows_for

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)
EPOCHS = 8
LR = 3e-4
BATCH = 16
IMG_SIZE = 224


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def make_tf(train: bool):
    if train:
        return transforms.Compose(
            [
                transforms.RandomResizedCrop(IMG_SIZE, scale=(0.7, 1.0)),
                transforms.RandomHorizontalFlip(),
                transforms.ColorJitter(0.25, 0.25, 0.25, 0.05),
                transforms.ToTensor(),
                transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
            ]
        )
    return transforms.Compose(
        [
            transforms.Resize((IMG_SIZE, IMG_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ]
    )


class CropRows(Dataset):
    def __init__(self, rows: list[dict], class_to_idx: dict[str, int], train: bool):
        self.rows = rows
        self.class_to_idx = class_to_idx
        self.tf = make_tf(train)

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, i: int):
        r = self.rows[i]
        img = Image.open(DETECT_CROPS_DIR / r["crop_path"]).convert("RGB")
        return self.tf(img), self.class_to_idx[r["label"]]


def class_weights(rows: list[dict], classes: list[str]) -> torch.Tensor:
    counts = np.array([sum(1 for r in rows if r["label"] == c) for c in classes], dtype=np.float64)
    counts = np.maximum(counts, 1.0)
    w = counts.sum() / (len(classes) * counts)
    return torch.tensor(w, dtype=torch.float32)


def pick_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if getattr(torch.backends, "mps", None) is not None and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def run_eval(model, loader, criterion, n_classes: int, device: torch.device):
    model.eval()
    loss_sum, preds, targets = 0.0, [], []
    with torch.no_grad():
        for x, y in loader:
            x = x.to(device)
            y = y.to(device)
            out = model(x)
            loss_sum += criterion(out, y).item() * len(y)
            preds.extend(out.argmax(1).cpu().tolist())
            targets.extend(y.cpu().tolist())
    n = max(len(targets), 1)
    acc = float(np.mean(np.array(preds) == np.array(targets)))
    f1 = float(f1_score(targets, preds, labels=list(range(n_classes)), average="macro", zero_division=0))
    return loss_sum / n, acc, f1, preds, targets


def main() -> None:
    t0 = time.time()
    seed_everything(SEED)
    device = pick_device()
    print(f"[detect_cnn] device={device}", flush=True)
    rows = read_manifest(DETECT_MANIFEST)
    train_rows = rows_for(rows, "train")
    val_rows = rows_for(rows, "val")
    test_rows = rows_for(rows, "test")
    classes = sorted({r["label"] for r in rows})
    class_to_idx = {c: i for i, c in enumerate(classes)}
    n_classes = len(classes)

    train_loader = DataLoader(CropRows(train_rows, class_to_idx, True), batch_size=BATCH, shuffle=True)
    val_loader = DataLoader(CropRows(val_rows, class_to_idx, False), batch_size=32, shuffle=False)
    test_loader = DataLoader(CropRows(test_rows, class_to_idx, False), batch_size=32, shuffle=False)

    model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
    model.fc = nn.Linear(model.fc.in_features, n_classes)
    model = model.to(device)
    weights = class_weights(train_rows, classes).to(device)
    criterion = nn.CrossEntropyLoss(weight=weights)
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)

    history = []
    best_state, best_key, best_epoch = None, None, 0
    for epoch in range(1, EPOCHS + 1):
        model.train()
        loss_sum, correct, seen = 0.0, 0, 0
        for x, y in train_loader:
            x = x.to(device)
            y = y.to(device)
            optimizer.zero_grad()
            out = model(x)
            loss = criterion(out, y)
            loss.backward()
            optimizer.step()
            loss_sum += loss.item() * len(y)
            correct += int((out.argmax(1) == y).sum())
            seen += len(y)
        scheduler.step()
        val_loss, val_acc, val_f1, _, _ = run_eval(model, val_loader, criterion, n_classes, device)
        row = {
            "epoch": epoch,
            "train_loss": loss_sum / max(seen, 1),
            "train_accuracy": correct / max(seen, 1),
            "val_loss": val_loss,
            "val_accuracy": val_acc,
            "val_macro_f1": val_f1,
        }
        history.append(row)
        key = (val_f1, -val_loss)
        if best_key is None or key > best_key:
            best_key, best_epoch, best_state = key, epoch, copy.deepcopy(model.state_dict())
        print(
            f"[detect_cnn] epoch {epoch}/{EPOCHS}  "
            f"train acc {row['train_accuracy']:.3f}  val acc {val_acc:.3f} F1 {val_f1:.3f}  "
            f"({time.time() - t0:.0f}s)",
            flush=True,
        )

    model.load_state_dict(best_state)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    ckpt = MODELS_DIR / "detect_cnn.pt"
    torch.save(
        {
            "state_dict": model.state_dict(),
            "classes": classes,
            "img_size": IMG_SIZE,
            "best_epoch": best_epoch,
            "lr": LR,
            "epochs": EPOCHS,
            "device": str(device),
            "seed": SEED,
        },
        ckpt,
    )

    # Test once with best weights
    criterion_eval = nn.CrossEntropyLoss()
    _, test_acc, test_f1, test_pred, test_true = run_eval(
        model, test_loader, criterion_eval, n_classes, device
    )
    # Also load HOG numbers for a side-by-side note if present
    hog_path = RESULTS_DIR / "detect_hog_train.json"
    hog_test = None
    if hog_path.is_file():
        hog = json.loads(hog_path.read_text(encoding="utf-8"))
        hog_test = hog.get("test")

    out = {
        "task": "multi-class padded GT crops → ResNet-18 (deep localization/ID baseline)",
        "seed": SEED,
        "classes": classes,
        "n_train": len(train_rows),
        "n_val": len(val_rows),
        "n_test": len(test_rows),
        "epochs": EPOCHS,
        "lr": LR,
        "best_epoch": best_epoch,
        "device": str(device),
        "history": history,
        "test": {
            "accuracy": test_acc,
            "macro_f1": test_f1,
            "per_class": classification_report(
                test_true, test_pred, labels=list(range(n_classes)), target_names=classes, output_dict=True, zero_division=0
            ),
            "confusion_matrix": {
                "labels": classes,
                "matrix": confusion_matrix(test_true, test_pred, labels=list(range(n_classes))).tolist(),
            },
        },
        "compare_to_hog_test": hog_test,
        "model": str(ckpt.relative_to(Path(__file__).resolve().parents[1])).replace("\\", "/"),
        "seconds": round(time.time() - t0, 1),
        "note": (
            "Deep counterpart to detect HOG+SVM on the same GT padded crops. "
            "Not a full-frame detector; due-today classical vs deep comparison for multi-species ID."
        ),
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RESULTS_DIR / "detect_cnn_train.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"BEST epoch {best_epoch} → test acc={test_acc:.3f} macro_f1={test_f1:.3f}")
    if hog_test:
        print(f"HOG test was acc={hog_test.get('accuracy')} macro_f1={hog_test.get('macro_f1')}")
    print(f"Wrote {ckpt}")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
