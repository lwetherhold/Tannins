"""Shared pieces for the ResNet-18 pipeline: config, data, model, prediction."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

from common import CLASSES, IMAGES_DIR, MODELS_DIR, RESULTS_DIR, load_image

CNN_DIR = RESULTS_DIR / "cnn"
CLASS_TO_IDX = {c: i for i, c in enumerate(CLASSES)}
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


@dataclass
class CnnConfig:
    lr: float = 3e-4
    epochs: int = 10
    batch_size: int = 16
    img_size: int = 224
    pretrained: bool = True  # ImageNet weights vs random init
    freeze_backbone: bool = False  # train only the final layer
    augment: bool = True  # random resized crop + horizontal flip
    color_jitter: bool = True  # brightness / contrast / saturation / hue (needs augment)
    class_weights: bool = True  # inverse-frequency loss weights (train is ~2:1 shrimp:frog)
    weight_decay: float = 1e-4
    seed: int = 42


_IMAGE_CACHE: dict[str, object] = {}


def cached_image(filename: str):
    if filename not in _IMAGE_CACHE:
        _IMAGE_CACHE[filename] = load_image(IMAGES_DIR / filename)
    return _IMAGE_CACHE[filename]


def make_transforms(cfg: CnnConfig, train: bool):
    size = cfg.img_size
    steps: list = []
    if train and cfg.augment:
        steps += [
            transforms.RandomResizedCrop(size, scale=(0.6, 1.0), ratio=(0.8, 1.25)),
            transforms.RandomHorizontalFlip(),
        ]
        if cfg.color_jitter:
            steps.append(transforms.ColorJitter(0.3, 0.3, 0.3, 0.05))
    else:
        steps.append(transforms.Resize((size, size)))
    steps += [transforms.ToTensor(), transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD)]
    return transforms.Compose(steps)


class ImageRows(Dataset):
    def __init__(self, rows: list[dict], tf):
        self.rows = rows
        self.tf = tf
        self.targets = [CLASS_TO_IDX[r["label"]] for r in rows]

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, i: int):
        return self.tf(cached_image(self.rows[i]["filename"])), self.targets[i]


def build_model(cfg: CnnConfig) -> nn.Module:
    weights = models.ResNet18_Weights.IMAGENET1K_V1 if cfg.pretrained else None
    model = models.resnet18(weights=weights)
    model.fc = nn.Linear(model.fc.in_features, len(CLASSES))
    if cfg.freeze_backbone:
        for name, param in model.named_parameters():
            param.requires_grad = name.startswith("fc.")
    return model


def set_train_mode(model: nn.Module, cfg: CnnConfig) -> None:
    model.train()
    if cfg.freeze_backbone:  # keep frozen BatchNorm layers on their ImageNet statistics
        for name, mod in model.named_modules():
            if not name.startswith("fc") and isinstance(mod, nn.BatchNorm2d):
                mod.eval()


def make_loader(rows: list[dict], cfg: CnnConfig, train: bool) -> DataLoader:
    ds = ImageRows(rows, make_transforms(cfg, train))
    return DataLoader(ds, batch_size=cfg.batch_size if train else 32, shuffle=train, num_workers=0)


@torch.no_grad()
def predict_probs(model: nn.Module, rows: list[dict], cfg: CnnConfig) -> np.ndarray:
    model.eval()
    probs = [torch.softmax(model(x), dim=1) for x, _ in make_loader(rows, cfg, train=False)]
    return torch.cat(probs).numpy()


def checkpoint_path(name: str):
    return MODELS_DIR / f"cnn_{name}.pt"


def history_path(name: str):
    return CNN_DIR / f"{name}_history.json"


def load_checkpoint(name: str) -> tuple[nn.Module, CnnConfig]:
    blob = torch.load(checkpoint_path(name), map_location="cpu", weights_only=True)
    cfg = CnnConfig(**blob["cfg"])
    cfg_no_download = CnnConfig(**{**blob["cfg"], "pretrained": False})  # weights come from the checkpoint
    model = build_model(cfg_no_download)
    model.load_state_dict(blob["state_dict"])
    model.eval()
    return model, cfg


def save_checkpoint(name: str, model: nn.Module, cfg: CnnConfig) -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "cfg": asdict(cfg)}, checkpoint_path(name))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))
