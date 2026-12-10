"""Compare Phase-2 JPEGs against their annotated raw-frame crops."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from common import DETECT_CROPS_DIR, DETECT_MANIFEST, load_image
from prepare_detection_dataset import collect_entries, crop_box, resolve_frame


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DETECT_MANIFEST)
    parser.add_argument("--crops", type=Path, default=DETECT_CROPS_DIR)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    with args.manifest.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    frozen = {row["frame_id"]: row["split"] for row in rows}
    entries = {entry["frame_id"]: entry for entry in collect_entries(frozen=frozen)}
    counts = defaultdict(Counter)
    failures = []

    for row in rows:
        source_counts = counts[row["source"]]
        source_counts["total"] += 1
        entry = entries.get(row["frame_id"])
        reason, diff = check_row(row, entry, args.crops)
        if reason:
            source_counts[reason] += 1
            failures.append({**row, "reason": reason, "mean_absolute_diff": diff})
        else:
            source_counts["matched"] += 1

    print(json.dumps(counts, indent=2))
    if args.output:
        args.output.write_text(
            json.dumps({"by_source": counts, "failures": failures}, indent=2) + "\n",
            encoding="utf-8",
        )
    return int(bool(failures))


def check_row(row: dict, entry: dict | None, crops: Path) -> tuple[str | None, float | None]:
    if entry is None:
        return "missing_annotation", None
    raw_path = resolve_frame(entry["frame_id"], entry.get("filename_hint"))
    if raw_path is None:
        return "missing_raw_frame", None

    boxes = entry["boxes"]
    index = int(row["box_index"]) - 1
    matching_boxes = [box for box in boxes if box.get("label") == row["taxonomy_id"]]
    candidates = matching_boxes if index < len(matching_boxes) else boxes
    if not 0 <= index < len(candidates):
        return "missing_box", None
    try:
        expected = crop_box(load_image(raw_path), candidates[index])
    except OSError:
        return "unreadable_raw_frame", None
    if expected is None:
        return "invalid_box", None
    try:
        actual = load_image(crops / row["crop_path"])
    except OSError:
        return "missing_or_unreadable_crop", None
    if expected.size != actual.size:
        return "size_mismatch", None
    diff = float(np.abs(np.asarray(expected, dtype=np.int16) - np.asarray(actual, dtype=np.int16)).mean())
    return (None if diff < 12 else "pixel_mismatch"), diff


if __name__ == "__main__":
    raise SystemExit(main())
