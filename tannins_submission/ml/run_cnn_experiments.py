"""Step 6: ResNet-18 experiments (train + val only; the test split is never read here).

1. Learning-rate sweep. The best learning rate by validation macro F1 becomes the
   "full" model.
2. Ablation. Starting from the full model, change one thing at a time.

Runs are skipped if their results already exist (use --force to retrain everything),
so an interrupted run can be resumed.

Writes ml/results/cnn/experiments.json plus one history file per run.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import replace

from cnn_common import CNN_DIR, CnnConfig, checkpoint_path, history_path, read_json
from common import read_manifest
from train_cnn import train

LEARNING_RATES = [1e-4, 3e-4, 1e-3]

# name -> (description, config overrides)
ABLATIONS = {
    "no_augmentation": ("remove crop / flip / color jitter", {"augment": False, "color_jitter": False}),
    "no_color_jitter": ("keep crop + flip only", {"color_jitter": False}),
    "frozen_backbone": ("train the final layer only", {"freeze_backbone": True}),
    "from_scratch": ("random init instead of ImageNet weights", {"pretrained": False}),
    "smaller_input": ("112 px input instead of 224 px", {"img_size": 112}),
    "no_class_weights": ("plain cross-entropy, no class weights", {"class_weights": False}),
}


def run_or_load(name: str, cfg: CnnConfig, rows: list[dict], force: bool) -> dict:
    if not force and history_path(name).exists() and checkpoint_path(name).exists():
        print(f"[{name}] found existing results, skipping", flush=True)
        return read_json(history_path(name))
    return train(name, cfg, rows)


def brief(summary: dict) -> dict:
    return {k: v for k, v in summary.items() if k != "history"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="retrain even if results exist")
    parser.add_argument("--epochs", type=int, default=CnnConfig().epochs)
    args = parser.parse_args()

    rows = read_manifest()
    base = CnnConfig(epochs=args.epochs)

    lr_runs = []
    for lr in LEARNING_RATES:
        name = f"lr_{lr:g}"
        lr_runs.append(brief(run_or_load(name, replace(base, lr=lr), rows, args.force)))

    best = max(lr_runs, key=lambda r: (r["best_val_macro_f1"], -r["best_val_loss"]))
    best_lr = best["config"]["lr"]
    full_name = best["name"]
    print(f"best learning rate: {best_lr:g} (val macro F1 {best['best_val_macro_f1']:.3f})", flush=True)

    full_cfg = replace(base, lr=best_lr)
    ablations = {}
    for variant, (change, overrides) in ABLATIONS.items():
        name = f"abl_{variant}"
        summary = brief(run_or_load(name, replace(full_cfg, **overrides), rows, args.force))
        ablations[variant] = {"name": name, "change": change, **summary}

    out = {
        "learning_rates": lr_runs,
        "full": full_name,
        "best_lr": best_lr,
        "ablations": ablations,
    }
    CNN_DIR.mkdir(parents=True, exist_ok=True)
    (CNN_DIR / "experiments.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Wrote experiments.json", flush=True)


if __name__ == "__main__":
    main()
