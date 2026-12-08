"""Step 5: fine-tune ResNet-18 (train + val only; the test split is never read here).

Trains one configuration. `run_cnn_experiments.py` calls `train()` many times for the
learning-rate sweep and the ablation. You can also run a single config directly:

    python ml/train_cnn.py --name demo --lr 3e-4 --epochs 10

Writes:
  ml/models/cnn_<name>.pt                   best-epoch weights (by validation macro F1)
  ml/results/cnn/<name>_history.json        per-epoch train/val loss, accuracy, macro F1
"""

from __future__ import annotations

import argparse
import copy
import json
import random
import time
from dataclasses import asdict

import numpy as np
import torch
from sklearn.metrics import f1_score
from torch import nn

from cnn_common import (
    CNN_DIR,
    CnnConfig,
    build_model,
    history_path,
    make_loader,
    save_checkpoint,
    set_train_mode,
)
from common import CLASSES, read_manifest, rows_for


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def class_weight_tensor(rows: list[dict]) -> torch.Tensor:
    counts = np.array([sum(1 for r in rows if r["label"] == c) for c in CLASSES], dtype=np.float32)
    weights = counts.sum() / (len(CLASSES) * counts)
    return torch.tensor(weights)


def run_epoch_eval(model: nn.Module, loader, criterion) -> tuple[float, float, float]:
    model.eval()
    losses, preds, targets = 0.0, [], []
    with torch.no_grad():
        for x, y in loader:
            out = model(x)
            losses += criterion(out, y).item() * len(y)
            preds += out.argmax(1).tolist()
            targets += y.tolist()
    n = len(targets)
    acc = float(np.mean(np.array(preds) == np.array(targets)))
    f1 = float(f1_score(targets, preds, labels=list(range(len(CLASSES))), average="macro"))
    return losses / n, acc, f1


def train(name: str, cfg: CnnConfig, rows: list[dict] | None = None, verbose: bool = True) -> dict:
    rows = rows or read_manifest()
    train_rows, val_rows = rows_for(rows, "train"), rows_for(rows, "val")
    seed_everything(cfg.seed)

    model = build_model(cfg)
    train_loader = make_loader(train_rows, cfg, train=True)
    val_loader = make_loader(val_rows, cfg, train=False)

    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(params, lr=cfg.lr, weight_decay=cfg.weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=cfg.epochs)
    weight = class_weight_tensor(train_rows) if cfg.class_weights else None
    criterion = nn.CrossEntropyLoss(weight=weight)

    history, best_state, best_key, best_epoch = [], None, None, 0
    t0 = time.time()
    for epoch in range(1, cfg.epochs + 1):
        set_train_mode(model, cfg)
        loss_sum, correct, seen = 0.0, 0, 0
        for x, y in train_loader:
            optimizer.zero_grad()
            out = model(x)
            loss = criterion(out, y)
            loss.backward()
            optimizer.step()
            loss_sum += loss.item() * len(y)
            correct += int((out.argmax(1) == y).sum())
            seen += len(y)
        scheduler.step()

        val_loss, val_acc, val_f1 = run_epoch_eval(model, val_loader, criterion)
        row = {
            "epoch": epoch,
            "train_loss": loss_sum / seen,
            "train_accuracy": correct / seen,
            "val_loss": val_loss,
            "val_accuracy": val_acc,
            "val_macro_f1": val_f1,
        }
        history.append(row)

        key = (val_f1, -val_loss)  # best macro F1, ties broken by lower validation loss
        if best_key is None or key > best_key:
            best_key, best_epoch, best_state = key, epoch, copy.deepcopy(model.state_dict())
        if verbose:
            print(
                f"[{name}] epoch {epoch:2d}/{cfg.epochs}  train loss {row['train_loss']:.3f} acc {row['train_accuracy']:.3f}"
                f"  val loss {val_loss:.3f} acc {val_acc:.3f} F1 {val_f1:.3f}  ({time.time() - t0:.0f}s)",
                flush=True,
            )

    model.load_state_dict(best_state)
    save_checkpoint(name, model, cfg)

    best_row = history[best_epoch - 1]
    summary = {
        "name": name,
        "config": asdict(cfg),
        "best_epoch": best_epoch,
        "best_val_macro_f1": best_row["val_macro_f1"],
        "best_val_accuracy": best_row["val_accuracy"],
        "best_val_loss": best_row["val_loss"],
        "seconds": round(time.time() - t0, 1),
        "history": history,
    }
    CNN_DIR.mkdir(parents=True, exist_ok=True)
    history_path(name).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Train one ResNet-18 configuration.")
    parser.add_argument("--name", default="demo")
    defaults = CnnConfig()
    parser.add_argument("--lr", type=float, default=defaults.lr)
    parser.add_argument("--epochs", type=int, default=defaults.epochs)
    parser.add_argument("--batch-size", type=int, default=defaults.batch_size)
    parser.add_argument("--img-size", type=int, default=defaults.img_size)
    parser.add_argument("--from-scratch", action="store_true")
    parser.add_argument("--freeze-backbone", action="store_true")
    parser.add_argument("--no-augment", action="store_true")
    parser.add_argument("--no-color-jitter", action="store_true")
    parser.add_argument("--no-class-weights", action="store_true")
    args = parser.parse_args()

    cfg = CnnConfig(
        lr=args.lr,
        epochs=args.epochs,
        batch_size=args.batch_size,
        img_size=args.img_size,
        pretrained=not args.from_scratch,
        freeze_backbone=args.freeze_backbone,
        augment=not args.no_augment,
        color_jitter=not args.no_color_jitter,
        class_weights=not args.no_class_weights,
    )
    summary = train(args.name, cfg)
    print(f"best epoch {summary['best_epoch']}  val macro F1 {summary['best_val_macro_f1']:.3f}")


if __name__ == "__main__":
    main()
