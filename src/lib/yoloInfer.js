/**
 * Browser YOLOv8 detect inference (onnxruntime-web).
 * Falls back is handled by callers via classifyImage when this fails to load.
 */

const META_URL = `${import.meta.env.BASE_URL}models/yolov8n_detect.json`;
const ORT_SCRIPT = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/ort.min.js";
const ORT_WASM = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/";

let metaPromise;
let sessionPromise;
let ortPromise;

function loadMeta() {
  if (!metaPromise) {
    metaPromise = fetch(META_URL).then(async (r) => {
      if (!r.ok) throw new Error(`Could not load YOLO metadata (${r.status})`);
      return r.json();
    });
  }
  return metaPromise;
}

function loadOrt() {
  if (!ortPromise) {
    ortPromise = new Promise((resolve, reject) => {
      if (window.ort) {
        resolve(window.ort);
        return;
      }
      const existing = document.querySelector(`script[src="${ORT_SCRIPT}"]`);
      if (existing) {
        existing.addEventListener("load", () => resolve(window.ort));
        existing.addEventListener("error", () => reject(new Error("Failed to load onnxruntime-web")));
        return;
      }
      const script = document.createElement("script");
      script.src = ORT_SCRIPT;
      script.async = true;
      script.onload = () => resolve(window.ort);
      script.onerror = () => reject(new Error("Failed to load onnxruntime-web from CDN"));
      document.head.appendChild(script);
    });
  }
  return ortPromise;
}

async function loadSession() {
  if (!sessionPromise) {
    sessionPromise = (async () => {
      const [ort, meta] = await Promise.all([loadOrt(), loadMeta()]);
      ort.env.wasm.wasmPaths = ORT_WASM;
      const modelUrl = `${import.meta.env.BASE_URL}models/${meta.file}`;
      const session = await ort.InferenceSession.create(modelUrl, {
        executionProviders: ["wasm"],
      });
      return { ort, session, meta };
    })();
  }
  return sessionPromise;
}

async function sourceToBitmap(source) {
  if (source instanceof ImageBitmap) return { bitmap: source, owns: false };
  const blob = source instanceof Blob ? source : await fetch(source).then((r) => r.blob());
  const bitmap = await createImageBitmap(blob);
  return { bitmap, owns: true };
}

/** Letterbox to imgsz×imgsz (YOLO style): gray pad, keep aspect. */
function letterboxToTensor(bitmap, imgsz) {
  const iw = bitmap.width;
  const ih = bitmap.height;
  const scale = Math.min(imgsz / iw, imgsz / ih);
  const nw = Math.round(iw * scale);
  const nh = Math.round(ih * scale);
  const padX = (imgsz - nw) / 2;
  const padY = (imgsz - nh) / 2;

  const canvas = document.createElement("canvas");
  canvas.width = imgsz;
  canvas.height = imgsz;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.fillStyle = "rgb(114,114,114)";
  ctx.fillRect(0, 0, imgsz, imgsz);
  ctx.drawImage(bitmap, padX, padY, nw, nh);

  const { data } = ctx.getImageData(0, 0, imgsz, imgsz);
  const out = new Float32Array(3 * imgsz * imgsz);
  const plane = imgsz * imgsz;
  for (let i = 0, p = 0; i < data.length; i += 4, p += 1) {
    out[p] = data[i] / 255;
    out[p + plane] = data[i + 1] / 255;
    out[p + 2 * plane] = data[i + 2] / 255;
  }
  return { tensor: out, scale, padX, padY, iw, ih };
}

function iou(a, b) {
  const x1 = Math.max(a.x1, b.x1);
  const y1 = Math.max(a.y1, b.y1);
  const x2 = Math.min(a.x2, b.x2);
  const y2 = Math.min(a.y2, b.y2);
  const inter = Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
  const areaA = Math.max(0, a.x2 - a.x1) * Math.max(0, a.y2 - a.y1);
  const areaB = Math.max(0, b.x2 - b.x1) * Math.max(0, b.y2 - b.y1);
  const uni = areaA + areaB - inter;
  return uni > 0 ? inter / uni : 0;
}

function nms(dets, iouThr, maxDet) {
  const sorted = [...dets].sort((a, b) => b.conf - a.conf);
  const keep = [];
  for (const d of sorted) {
    let ok = true;
    for (const k of keep) {
      if (k.classId === d.classId && iou(d, k) > iouThr) {
        ok = false;
        break;
      }
    }
    if (ok) {
      keep.push(d);
      if (keep.length >= maxDet) break;
    }
  }
  return keep;
}

/**
 * Decode YOLOv8 ONNX output [1, 4+nc, N] → detections in original image coords.
 * Returns boxes as fractions of original width/height: {x,y,w,h} top-left.
 */
function decodeYoloOutput(output, meta, geom) {
  const dims = output.dims || [];
  // Expect [1, C, N] or [1, N, C]
  let data = output.data;
  let numPred;
  let channels;
  let channelsFirst = true;
  if (dims.length === 3) {
    if (dims[1] < dims[2]) {
      // [1, 4+nc, N]
      channels = dims[1];
      numPred = dims[2];
      channelsFirst = true;
    } else {
      // [1, N, 4+nc]
      numPred = dims[1];
      channels = dims[2];
      channelsFirst = false;
    }
  } else {
    throw new Error(`Unexpected YOLO output shape: ${dims}`);
  }

  const nc = meta.classes.length;
  const expected = 4 + nc;
  if (channels !== expected) {
    // Some exports include an objectness channel — tolerate 5+nc by skipping obj
    if (channels !== expected && channels !== 5 + nc) {
      throw new Error(`YOLO channels ${channels} != 4+${nc}`);
    }
  }
  const hasObj = channels === 5 + nc;
  const scoreOffset = hasObj ? 5 : 4;

  const confThr = meta.confThreshold ?? 0.25;
  const { scale, padX, padY, iw, ih } = geom;
  const raw = [];

  for (let i = 0; i < numPred; i += 1) {
    const at = (c) => (channelsFirst ? data[c * numPred + i] : data[i * channels + c]);
    let best = 0;
    let bestScore = -Infinity;
    for (let c = 0; c < nc; c += 1) {
      const s = at(scoreOffset + c);
      if (s > bestScore) {
        bestScore = s;
        best = c;
      }
    }
    let conf = bestScore;
    if (hasObj) conf *= at(4);
    if (conf < confThr) continue;

    const cx = at(0);
    const cy = at(1);
    const bw = at(2);
    const bh = at(3);
    // Map from letterboxed pixels → original image pixels
    const x1 = (cx - bw / 2 - padX) / scale;
    const y1 = (cy - bh / 2 - padY) / scale;
    const x2 = (cx + bw / 2 - padX) / scale;
    const y2 = (cy + bh / 2 - padY) / scale;
    const nx1 = Math.min(iw, Math.max(0, x1)) / iw;
    const ny1 = Math.min(ih, Math.max(0, y1)) / ih;
    const nx2 = Math.min(iw, Math.max(0, x2)) / iw;
    const ny2 = Math.min(ih, Math.max(0, y2)) / ih;
    const w = nx2 - nx1;
    const h = ny2 - ny1;
    if (w <= 0.002 || h <= 0.002) continue;

    const classId = meta.classes[best];
    raw.push({
      classId,
      slug: meta.slugs[classId],
      label: meta.labels[classId],
      conf,
      x1: nx1,
      y1: ny1,
      x2: nx2,
      y2: ny2,
      box: { x: nx1, y: ny1, w, h },
    });
  }

  const kept = nms(raw, meta.iouThreshold ?? 0.45, meta.maxDetections ?? 30);
  return kept.map(({ x1: _a, y1: _b, x2: _c, y2: _d, ...rest }) => rest);
}

/**
 * Run YOLO detector. Returns { detections, meta, engine: 'yolo' }.
 * Each detection: { classId, slug, label, conf, box: {x,y,w,h} } (normalized).
 */
export async function detectImage(source) {
  const { ort, session, meta } = await loadSession();
  const { bitmap, owns } = await sourceToBitmap(source);
  try {
    const imgsz = meta.imgSize || 416;
    const { tensor, scale, padX, padY, iw, ih } = letterboxToTensor(bitmap, imgsz);
    const inputName = meta.inputName || session.inputNames[0];
    const outputName = meta.outputName || session.outputNames[0];
    const input = new ort.Tensor("float32", tensor, [1, 3, imgsz, imgsz]);
    const results = await session.run({ [inputName]: input });
    const output = results[outputName];
    const detections = decodeYoloOutput(output, meta, { scale, padX, padY, iw, ih });
    return { detections, meta, engine: "yolo", imageSize: { w: iw, h: ih } };
  } finally {
    if (owns) bitmap.close?.();
  }
}

export function warmupYolo() {
  return loadSession().catch(() => null);
}

export function yoloMetaReady() {
  return loadMeta().then(() => true).catch(() => false);
}
