import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const IMAGES_DIR = path.join(ROOT, "data", "images");
const PARTNER_RAW_DIR = path.join(ROOT, "data", "partner_raw");
const LABELS_FILE = path.join(ROOT, "ml", "labels", "boxes.json");
const PARTNER_ANN = path.join(ROOT, "ml", "labels", "partner_annotations.json");
const CLASSES_FILE = path.join(ROOT, "src", "data", "labelClasses.json");
const IMAGE_EXT = /\.(jpe?g|png|webp)$/i;

function readClasses() {
  return JSON.parse(fs.readFileSync(CLASSES_FILE, "utf-8"));
}

function classIds() {
  return new Set(readClasses().classes.map((c) => c.id).filter((id) => id !== "no_fish"));
}

function classFor(name) {
  const n = name.toLowerCase();
  if (n.startsWith("own_frog") || n.startsWith("frog_inat")) return "african_dwarf_frog";
  if (n.startsWith("own_shrimp") || n.startsWith("neo_inat") || n.startsWith("rf_neo")) return "neocaridina";
  if (n.startsWith("adelina_")) {
    const rest = name.slice("adelina_".length);
    const known = [...classIds()].sort((a, b) => b.length - a.length);
    for (const id of known) {
      const low = id.toLowerCase();
      if (rest.toLowerCase().startsWith(low + "_") || rest.toLowerCase().startsWith(low + ".")) return id;
    }
  }
  return null;
}

function readLabels() {
  try {
    return JSON.parse(fs.readFileSync(LABELS_FILE, "utf-8"));
  } catch {
    return { version: 2, images: {} };
  }
}

function writeLabels(data) {
  fs.mkdirSync(path.dirname(LABELS_FILE), { recursive: true });
  const tmp = `${LABELS_FILE}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(data, null, 2));
  fs.renameSync(tmp, LABELS_FILE);
}

function readPartnerAnn() {
  try {
    return JSON.parse(fs.readFileSync(PARTNER_ANN, "utf-8"));
  } catch {
    return {};
  }
}

function resolveImage(id) {
  // id is "images/<file>" or "partner_raw/<file>"
  const slash = id.indexOf("/");
  if (slash < 0) {
    const file = path.join(IMAGES_DIR, path.basename(id));
    return fs.existsSync(file) ? file : null;
  }
  const source = id.slice(0, slash);
  const name = id.slice(slash + 1);
  const base = source === "partner_raw" ? PARTNER_RAW_DIR : IMAGES_DIR;
  const file = path.join(base, path.basename(name));
  return fs.existsSync(file) ? file : null;
}

function listImages() {
  const out = [];
  if (fs.existsSync(IMAGES_DIR)) {
    // Skip adelina_* crops here — /label shows her raw frames + real boxes instead.
    // Crops stay on disk for training.
    for (const filename of fs
      .readdirSync(IMAGES_DIR)
      .filter((f) => IMAGE_EXT.test(f) && !f.startsWith("adelina_") && classFor(f))
      .sort()) {
      out.push({
        id: `images/${filename}`,
        filename,
        source: "images",
        label: classFor(filename),
      });
    }
  }
  if (fs.existsSync(PARTNER_RAW_DIR)) {
    const pann = readPartnerAnn();
    for (const filename of fs.readdirSync(PARTNER_RAW_DIR).filter((f) => IMAGE_EXT.test(f)).sort()) {
      const id = `partner_raw/${filename}`;
      const ann = pann[filename];
      const firstLabel = ann?.boxes?.[0]?.label || null;
      out.push({
        id,
        filename,
        source: "partner_raw",
        label: firstLabel,
        partnerStatus: ann?.status || null,
      });
    }
  }
  return out;
}

function seedAnnotations(images, existing) {
  // Prefill Adelina's real boxes onto partner raw full frames.
  const pann = readPartnerAnn();
  const merged = { ...existing };
  for (const img of images) {
    if (merged[img.id]) continue;
    if (img.source !== "partner_raw") continue;
    const ann = pann[img.filename];
    if (!ann) continue;
    if (ann.status === "no_fish") {
      merged[img.id] = { status: "no_animal", boxes: [], updated: null, seeded: true };
    } else if (ann.boxes?.length) {
      merged[img.id] = {
        status: "labeled",
        boxes: ann.boxes.map((b) => ({
          x: +Number(b.x).toFixed(5),
          y: +Number(b.y).toFixed(5),
          w: +Number(b.w).toFixed(5),
          h: +Number(b.h).toFixed(5),
          label: b.label,
        })),
        updated: null,
        seeded: true,
      };
    }
  }
  return merged;
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let raw = "";
    req.on("data", (chunk) => {
      raw += chunk;
      if (raw.length > 1e6) reject(new Error("body too large"));
    });
    req.on("end", () => resolve(raw ? JSON.parse(raw) : {}));
    req.on("error", reject);
  });
}

function send(res, status, body, type = "application/json") {
  res.statusCode = status;
  res.setHeader("Content-Type", type);
  res.end(typeof body === "string" || Buffer.isBuffer(body) ? body : JSON.stringify(body));
}

function cleanBoxes(boxes, allowed) {
  if (!Array.isArray(boxes)) return [];
  const fallback = "african_dwarf_frog";
  return boxes
    .map((b) => ({
      x: Number(b.x),
      y: Number(b.y),
      w: Number(b.w),
      h: Number(b.h),
      label: allowed.has(b.label) ? b.label : fallback,
    }))
    .filter((b) => [b.x, b.y, b.w, b.h].every(Number.isFinite) && b.w > 0 && b.h > 0)
    .map((b) => ({
      x: +Math.min(Math.max(b.x, 0), 1).toFixed(5),
      y: +Math.min(Math.max(b.y, 0), 1).toFixed(5),
      w: +Math.min(b.w, 1).toFixed(5),
      h: +Math.min(b.h, 1).toFixed(5),
      label: b.label,
    }));
}

async function exportCrops(onlyId = null) {
  const { spawn } = await import("node:child_process");
  const args = ["ml/export_label_crops.py"];
  if (onlyId) args.push("--only", onlyId);
  return new Promise((resolve, reject) => {
    const child = spawn("python", args, {
      cwd: ROOT,
      env: { ...process.env, PYTHONPATH: path.join(ROOT, "ml") },
    });
    let out = "";
    let err = "";
    child.stdout.on("data", (d) => (out += d));
    child.stderr.on("data", (d) => (err += d));
    child.on("close", (code) => {
      if (code !== 0) return reject(new Error(err || `python exit ${code}`));
      try {
        resolve(JSON.parse(out.trim().split("\n").pop()));
      } catch {
        reject(new Error(`bad crop export output: ${out}\n${err}`));
      }
    });
  });
}

function labelApi() {
  return {
    name: "tannins-label-api",
    configureServer(server) {
      server.middlewares.use(async (req, res, next) => {
        const url = new URL(req.url, "http://localhost");
        const p = url.pathname;
        if (!p.startsWith("/api/label/")) return next();

        const remote = req.socket.remoteAddress || "";
        if (!["127.0.0.1", "::1", "::ffff:127.0.0.1"].includes(remote)) {
          return send(res, 403, { error: "label API is local-only" });
        }

        try {
          if (p === "/api/label/classes" && req.method === "GET") {
            return send(res, 200, readClasses());
          }

          if (p === "/api/label/images" && req.method === "GET") {
            const images = listImages();
            const annotations = seedAnnotations(images, readLabels().images || {});
            return send(res, 200, { images, annotations, classes: readClasses() });
          }

          if (p.startsWith("/api/label/image/") && req.method === "GET") {
            const id = decodeURIComponent(p.slice("/api/label/image/".length));
            const file = resolveImage(id);
            if (!file) return send(res, 404, { error: "not found" });
            const type = /\.png$/i.test(file)
              ? "image/png"
              : /\.webp$/i.test(file)
                ? "image/webp"
                : "image/jpeg";
            return send(res, 200, fs.readFileSync(file), type);
          }

          if (p === "/api/label/save" && req.method === "POST") {
            const body = await readBody(req);
            const id = String(body.id || body.filename || "");
            const file = resolveImage(id);
            if (!file) return send(res, 400, { error: "unknown image" });
            const status = body.status;
            if (!["labeled", "no_animal"].includes(status)) return send(res, 400, { error: "bad status" });
            const allowed = classIds();
            const clean = status === "labeled" ? cleanBoxes(body.boxes, allowed) : [];
            if (status === "labeled" && clean.length === 0) return send(res, 400, { error: "no valid boxes" });
            const data = readLabels();
            data.version = 2;
            const annotation = {
              status,
              boxes: clean,
              updated: new Date().toISOString(),
              source: id.startsWith("partner_raw/") ? "partner_raw" : "images",
              seeded: false,
            };
            data.images[id] = annotation;
            writeLabels(data);

            // Respond immediately — crop export can hang on missing python deps and
            // used to block Save & next entirely.
            if (status === "labeled") {
              exportCrops(id).catch(() => {});
            }
            return send(res, 200, { annotation, export: { pending: status === "labeled" } });
          }

          if (p === "/api/label/delete" && req.method === "POST") {
            const body = await readBody(req);
            const id = String(body.id || body.filename || "");
            const data = readLabels();
            delete data.images[id];
            writeLabels(data);
            return send(res, 200, { ok: true });
          }

          if (p === "/api/label/export-crops" && req.method === "POST") {
            const body = await readBody(req).catch(() => ({}));
            const result = await exportCrops(body.id || null);
            return send(res, 200, { ok: true, ...result, dir: "data/crops" });
          }

          return send(res, 404, { error: "unknown endpoint" });
        } catch (err) {
          return send(res, 500, { error: String(err.message || err) });
        }
      });
    },
  };
}

const base = process.env.GITHUB_ACTIONS ? "/Tannins/" : "/";

export default defineConfig({
  base,
  plugins: [react(), labelApi()],
  server: {
    port: 5173,
    host: true,
  },
});
