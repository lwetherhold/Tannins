"""Fine-tune Ultralytics YOLO nano on ml/yolo_detect.

Starts from COCO-pretrained weights. Writes:
  ml/models/yolo_detect/  (gitignored run dir + best.pt copy)
  ml/results/yolo_detect_train.json
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from common import MODELS_DIR, REPO_DIR, RESULTS_DIR, SEED

YOLO_DATA = REPO_DIR / "ml" / "yolo_detect" / "data.yaml"
OUT_DIR = MODELS_DIR / "yolo_detect"
RESULTS_PATH = RESULTS_DIR / "yolo_detect_train.json"


def main() -> None:
    parser = argparse.ArgumentParser(description="Fine-tune YOLO nano for Tannins detect")
    parser.add_argument("--model", default="yolov8n.pt", help="pretrained checkpoint")
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--imgsz", type=int, default=416)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--device", default="cpu", help="cpu / mps / 0")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()

    if not YOLO_DATA.is_file():
        raise SystemExit(f"Missing {YOLO_DATA} — run ml/export_yolo_detect.py first")

    from ultralytics import YOLO

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Ultralytics resolves path: . against datasets/ — pin absolute dataset root.
    data_root = str(YOLO_DATA.parent.resolve()).replace("\\", "/")
    yaml_text = YOLO_DATA.read_text(encoding="utf-8")
    lines = []
    for line in yaml_text.splitlines():
        if line.startswith("path:"):
            lines.append(f"path: {data_root}")
        else:
            lines.append(line)
    YOLO_DATA.write_text("\n".join(lines) + "\n", encoding="utf-8")

    model = YOLO(args.model)
    results = model.train(
        data=str(YOLO_DATA),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        workers=args.workers,
        seed=SEED,
        project=str(OUT_DIR),
        name="train",
        exist_ok=True,
        pretrained=True,
        patience=15,
        save=True,
        plots=True,
        verbose=True,
        # Disk cache avoids repeated OneDrive/network reads on each epoch.
        cache="disk",
    )

    # best.pt lives under project/name/weights/
    run_dir = Path(results.save_dir)
    best = run_dir / "weights" / "best.pt"
    last = run_dir / "weights" / "last.pt"
    best_copy = OUT_DIR / "best.pt"
    if best.is_file():
        best_copy.write_bytes(best.read_bytes())

    # Validate best weights
    metrics = {}
    notes = []
    if best.is_file():
        val_model = YOLO(str(best))
        val = val_model.val(data=str(YOLO_DATA), split="val", imgsz=args.imgsz, device=args.device)
        box = getattr(val, "box", None)
        if box is not None:
            metrics = {
                "map50": float(getattr(box, "map50", 0) or 0),
                "map50_95": float(getattr(box, "map", 0) or 0),
                "precision": float(getattr(box, "mp", 0) or 0),
                "recall": float(getattr(box, "mr", 0) or 0),
            }
            # Per-class AP50 when available
            ap50 = getattr(box, "ap50", None)
            names = val_model.names if isinstance(val_model.names, dict) else {
                i: n for i, n in enumerate(val_model.names or [])
            }
            if ap50 is not None:
                try:
                    per = {}
                    for i, v in enumerate(list(ap50)):
                        per[names.get(i, str(i))] = float(v)
                    metrics["per_class_ap50"] = per
                    # Failure notes for rare / weak classes
                    for cls, ap in sorted(per.items(), key=lambda x: x[1]):
                        if ap < 0.25:
                            notes.append(f"{cls}: weak val AP50={ap:.3f} (rare or hard)")
                except Exception as exc:  # noqa: BLE001
                    notes.append(f"per-class AP parse skipped: {exc}")
        notes.append("neocaridina / neon / guppy dominate box count; rare fish stay weaker")
        notes.append(
            "Expanded full-frame train: owner+partner+Ikan+AquariumAI+AquaAI FW "
            "(AquaAI ADF held out); 11 classifierId classes incl. celestial_pearl_danio"
        )
    else:
        notes.append("best.pt missing after train")

    summary_path = YOLO_DATA.parent / "summary.json"
    data_summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.is_file() else {}

    payload = {
        "version": 1,
        "created": datetime.now(timezone.utc).isoformat(),
        "model": args.model,
        "epochs": args.epochs,
        "imgsz": args.imgsz,
        "batch": args.batch,
        "device": args.device,
        "seed": SEED,
        "data": str(YOLO_DATA).replace("\\", "/"),
        "run_dir": str(run_dir).replace("\\", "/"),
        "best_pt": str(best_copy if best_copy.is_file() else best).replace("\\", "/"),
        "last_pt": str(last).replace("\\", "/") if last.is_file() else None,
        "metrics_val": metrics,
        "notes": notes,
        "dataset": {
            "frames": data_summary.get("frames"),
            "boxes": data_summary.get("boxes"),
            "by_class_boxes": data_summary.get("by_class_boxes"),
            "by_split_frames": data_summary.get("by_split_frames"),
            "by_source_frames": data_summary.get("by_source_frames"),
        },
    }
    RESULTS_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"metrics_val": metrics, "best": str(best_copy), "results": str(RESULTS_PATH)}, indent=2))
    for n in notes:
        print("note:", n)


if __name__ == "__main__":
    main()
