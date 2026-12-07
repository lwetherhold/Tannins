const META_URL = `${import.meta.env.BASE_URL}models/resnet18_detect_multiclass.json`;
const ORT_SCRIPT = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/ort.min.js";
const ORT_WASM = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/";

/** Fraction of the short side used for each square tile (cover crop). */
const TILE_FRAC = 0.72;

let metaPromise;
let sessionPromise;
let ortPromise;

function loadMeta() {
  if (!metaPromise) {
    metaPromise = fetch(META_URL).then(async (r) => {
      if (!r.ok) throw new Error(`Could not load model metadata (${r.status})`);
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

function softmax(logits) {
  const max = Math.max(...logits);
  const exps = logits.map((v) => Math.exp(v - max));
  const sum = exps.reduce((a, b) => a + b, 0);
  return exps.map((v) => v / sum);
}

async function sourceToBitmap(source) {
  if (source instanceof ImageBitmap) return { bitmap: source, owns: false };
  const blob = source instanceof Blob ? source : await fetch(source).then((r) => r.blob());
  const bitmap = await createImageBitmap(blob);
  return { bitmap, owns: true };
}

/**
 * Square cover-crop tiles: center + four corners.
 * Each tile is TILE_FRAC of the short side so animals keep closer-to-training scale.
 */
function tileRects(width, height) {
  const short = Math.min(width, height);
  const side = Math.max(1, Math.round(short * TILE_FRAC));
  const maxX = Math.max(0, width - side);
  const maxY = Math.max(0, height - side);
  const cx = Math.round(maxX / 2);
  const cy = Math.round(maxY / 2);
  return [
    { sx: cx, sy: cy, sw: side, sh: side }, // center
    { sx: 0, sy: 0, sw: side, sh: side }, // top-left
    { sx: maxX, sy: 0, sw: side, sh: side }, // top-right
    { sx: 0, sy: maxY, sw: side, sh: side }, // bottom-left
    { sx: maxX, sy: maxY, sw: side, sh: side }, // bottom-right
  ];
}

/** Cover-crop one square region to size×size RGB Float32 CHW (ImageNet-normalized). */
function regionToTensor(bitmap, rect, size, mean, std) {
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(bitmap, rect.sx, rect.sy, rect.sw, rect.sh, 0, 0, size, size);

  const { data } = ctx.getImageData(0, 0, size, size);
  const out = new Float32Array(3 * size * size);
  const plane = size * size;
  for (let i = 0, p = 0; i < data.length; i += 4, p += 1) {
    out[p] = (data[i] / 255 - mean[0]) / std[0];
    out[p + plane] = (data[i + 1] / 255 - mean[1]) / std[1];
    out[p + 2 * plane] = (data[i + 2] / 255 - mean[2]) / std[2];
  }
  return out;
}

/**
 * Run the multi-class ResNet-18 ONNX model on an image File, Blob, ImageBitmap, or URL.
 * Uses center + corner cover-crops and averages logits (crop-trained model, not a detector).
 * Returns { classId, slug, label, confidence, probs, top, tiles }.
 */
export async function classifyImage(source) {
  const { ort, session, meta } = await loadSession();
  const { bitmap, owns } = await sourceToBitmap(source);
  try {
    const rects = tileRects(bitmap.width, bitmap.height);
    const nClass = meta.classes.length;
    const sumLogits = new Float32Array(nClass);

    for (const rect of rects) {
      const tensorData = regionToTensor(bitmap, rect, meta.imgSize, meta.mean, meta.std);
      const input = new ort.Tensor("float32", tensorData, [1, 3, meta.imgSize, meta.imgSize]);
      const results = await session.run({ [meta.inputName]: input });
      const logits = results[meta.outputName].data;
      for (let i = 0; i < nClass; i += 1) sumLogits[i] += logits[i];
    }

    const avgLogits = Array.from(sumLogits, (v) => v / rects.length);
    const probs = softmax(avgLogits);
    let idx = 0;
    for (let i = 1; i < probs.length; i += 1) {
      if (probs[i] > probs[idx]) idx = i;
    }
    const classId = meta.classes[idx];
    const ranked = meta.classes
      .map((c, i) => ({
        classId: c,
        slug: meta.slugs[c],
        label: meta.labels[c],
        confidence: probs[i],
      }))
      .sort((a, b) => b.confidence - a.confidence);

    return {
      classId,
      slug: meta.slugs[classId],
      label: meta.labels[classId],
      confidence: probs[idx],
      probs: Object.fromEntries(meta.classes.map((c, i) => [c, probs[i]])),
      top: ranked.slice(0, 5),
      tiles: rects.length,
      meta,
    };
  } finally {
    if (owns) bitmap.close?.();
  }
}

export function warmupCnn() {
  return loadSession().catch(() => null);
}
