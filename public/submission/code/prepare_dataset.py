"""Step 1: inventory the images, group near-duplicates, and write a stratified split.

Near-duplicates (identical files, or average hashes within NEAR_DUP_HAMMING bits)
are placed in the same split. This stops near-copies of one photo from landing
in both train and test, which would inflate the scores.

Outputs:
  ml/splits/manifest.csv   one row per image: filename, label, source, group, split
  ml/splits/summary.json   counts per class and split, group statistics
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict

import numpy as np
from PIL import Image

from common import (
    CLASSES,
    IMAGE_EXTS,
    IMAGES_DIR,
    SEED,
    SPLITS_DIR,
    label_for,
    load_image,
    source_for,
)

NEAR_DUP_HAMMING = 5  # out of 64 bits for the 8x8 average hash
TARGET_FRACTIONS = {"train": 0.70, "val": 0.15, "test": 0.15}


def average_hash(img: Image.Image) -> np.ndarray:
    small = img.convert("L").resize((8, 8), Image.Resampling.LANCZOS)
    px = np.asarray(small, dtype=np.float32)
    return (px > px.mean()).flatten()


class UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))

    def find(self, i: int) -> int:
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def union(self, i: int, j: int) -> None:
        ri, rj = self.find(i), self.find(j)
        if ri != rj:
            self.parent[rj] = ri


def main() -> None:
    if not IMAGES_DIR.exists():
        raise SystemExit(f"Image folder not found: {IMAGES_DIR}\nRun `python ml/make_data.py` first (needs the original photos).")

    items, skipped = [], []
    for path in sorted(IMAGES_DIR.iterdir()):
        if path.suffix.lower() not in IMAGE_EXTS:
            continue
        label = label_for(path.name)
        if label is None:
            skipped.append(path.name)
            continue
        img = load_image(path)
        items.append(
            {
                "filename": path.name,
                "label": label,
                "source": source_for(path.name),
                "width": img.width,
                "height": img.height,
                "ahash": average_hash(img),
                "md5": hashlib.md5(path.read_bytes()).hexdigest(),
            }
        )

    n = len(items)
    hashes = np.stack([it["ahash"] for it in items])
    hamming = (hashes[:, None, :] != hashes[None, :, :]).sum(axis=-1)
    labels = np.array([it["label"] for it in items])
    md5s = [it["md5"] for it in items]
    uf = UnionFind(n)
    for i, j in zip(*np.nonzero(np.triu(hamming <= NEAR_DUP_HAMMING, k=1) & (labels[:, None] == labels[None, :]))):
        uf.union(int(i), int(j))
    for i in range(n):
        for j in range(i + 1, n):
            if md5s[i] == md5s[j] and labels[i] == labels[j]:
                uf.union(i, j)

    for i, it in enumerate(items):
        it["root"] = uf.find(i)

    group_sizes = Counter(it["root"] for it in items)
    group_ids = {root: f"g{k:03d}" for k, root in enumerate(sorted(group_sizes))}
    for it in items:
        it["group"] = group_ids[it["root"]]

    # Greedy stratified split at the group level: per class, assign the biggest
    # groups first to whichever split is furthest below its target share.
    rng = np.random.default_rng(SEED)
    for label in CLASSES:
        members = defaultdict(list)
        for it in items:
            if it["label"] == label:
                members[it["group"]].append(it)
        keys = list(members)
        rng.shuffle(keys)
        keys.sort(key=lambda k: -len(members[k]))  # stable: biggest first, random ties
        total = sum(len(members[k]) for k in keys)
        counts = {s: 0 for s in TARGET_FRACTIONS}
        for key in keys:
            split = max(TARGET_FRACTIONS, key=lambda s: TARGET_FRACTIONS[s] * total - counts[s])
            for it in members[key]:
                it["split"] = split
            counts[split] += len(members[key])

    items.sort(key=lambda it: (it["split"], it["label"], it["filename"]))

    SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    fields = ["filename", "label", "source", "group", "split", "width", "height"]
    with (SPLITS_DIR / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(items)

    counts = {
        label: {s: sum(1 for it in items if it["label"] == label and it["split"] == s) for s in TARGET_FRACTIONS}
        for label in CLASSES
    }
    multi = [g for g, c in group_sizes.items() if c > 1]
    summary = {
        "seed": SEED,
        "near_dup_hamming": NEAR_DUP_HAMMING,
        "target_fractions": TARGET_FRACTIONS,
        "total_images": n,
        "per_class_per_split": counts,
        "per_class_sources": {
            label: dict(Counter(it["source"] for it in items if it["label"] == label)) for label in CLASSES
        },
        "groups": len(group_sizes),
        "images_in_multi_image_groups": sum(group_sizes[g] for g in multi),
        "largest_group": max(group_sizes.values()),
        "skipped_files": skipped,
    }
    (SPLITS_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Images used: {n}  (skipped: {len(skipped)})")
    print(f"Groups: {len(group_sizes)}  images in multi-image groups: {summary['images_in_multi_image_groups']}  largest: {summary['largest_group']}")
    for label in CLASSES:
        print(f"  {label}: {counts[label]}")


if __name__ == "__main__":
    main()
