"""Quick ORT decode smoke test matching browser yoloInfer.js letterbox path."""
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps

IMGSZ = 416
MODEL = Path("public/models/yolov8n_detect_int8.onnx")
VAL = Path("ml/yolo_detect/images/val")


def main() -> None:
    imgs = sorted(VAL.glob("*.jpg"))
    if not imgs:
        raise SystemExit("no val images")
    # Prefer a neo-heavy filename if present
    img_path = next((p for p in imgs if "neo" in p.name.lower() or "shrimp" in p.name.lower()), imgs[0])
    print("img", img_path)
    im = ImageOps.exif_transpose(Image.open(img_path)).convert("RGB")
    iw, ih = im.size
    scale = min(IMGSZ / iw, IMGSZ / ih)
    nw, nh = round(iw * scale), round(ih * scale)
    padx, pady = (IMGSZ - nw) / 2, (IMGSZ - nh) / 2
    canvas = Image.new("RGB", (IMGSZ, IMGSZ), (114, 114, 114))
    canvas.paste(im.resize((nw, nh)), (int(padx), int(pady)))
    arr = np.asarray(canvas).astype("float32") / 255.0
    chw = arr.transpose(2, 0, 1)[None]
    sess = ort.InferenceSession(str(MODEL), providers=["CPUExecutionProvider"])
    inp = sess.get_inputs()[0].name
    out = sess.run(None, {inp: chw})[0]
    print("out", out.shape)
    _, c, n = out.shape
    conf_thr = 0.25
    dets = []
    for i in range(n):
        scores = out[0, 4:, i]
        best = int(scores.argmax())
        conf = float(scores[best])
        if conf < conf_thr:
            continue
        cx, cy, bw, bh = out[0, 0:4, i]
        x1 = (cx - bw / 2 - padx) / scale
        y1 = (cy - bh / 2 - pady) / scale
        x2 = (cx + bw / 2 - padx) / scale
        y2 = (cy + bh / 2 - pady) / scale
        dets.append((best, conf, max(0.0, x1) / iw, max(0.0, y1) / ih, min(iw, x2) / iw, min(ih, y2) / ih))
    dets.sort(key=lambda d: -d[1])
    print("raw dets", len(dets), "top", dets[:8])


if __name__ == "__main__":
    main()
