const META_URL = `${import.meta.env.BASE_URL}models/resnet18_detect_multiclass.json`;
const ORT_SCRIPT = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/ort.min.js";
const ORT_WASM = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/";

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

/** Resize the image to size×size RGB and return a Float32 CHW tensor (ImageNet-normalized). */
async function imageToTensor(source, size, mean, std) {
  const bitmap =
    source instanceof ImageBitmap
      ? source
      : await createImageBitmap(source instanceof Blob ? source : await fetch(source).then((r) => r.blob()));

  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(bitmap, 0, 0, size, size);
  bitmap.close?.();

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
 * Returns { classId, slug, label, confidence, probs, top }.
 */
export async function classifyImage(source) {
  const { ort, session, meta } = await loadSession();
  const tensorData = await imageToTensor(source, meta.imgSize, meta.mean, meta.std);
  const input = new ort.Tensor("float32", tensorData, [1, 3, meta.imgSize, meta.imgSize]);
  const results = await session.run({ [meta.inputName]: input });
  const logits = Array.from(results[meta.outputName].data);
  const probs = softmax(logits);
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
    meta,
  };
}

export function warmupCnn() {
  return loadSession().catch(() => null);
}
