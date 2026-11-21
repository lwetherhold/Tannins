import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const IMAGES_DIR = path.join(ROOT, "data", "images");
const LABELS_FILE = path.join(ROOT, "ml", "labels", "boxes.json");
const IMAGE_EXT = /\.(jpe?g|png)$/i;

// Same filename-prefix rule as ml/common.py (label_for / source_for).
function classFor(name) {
  const n = name.toLowerCase();
  if (n.startsWith("own_frog") || n.startsWith("frog_inat")) return "adf";
  if (n.startsWith("own_shrimp") || n.startsWith("neo_inat") || n.startsWith("rf_neo")) return "neo";
  return null;
}

function readLabels() {
  try {
    return JSON.parse(fs.readFileSync(LABELS_FILE, "utf-8"));
  } catch {
    return { version: 1, images: {} };
  }
}

function writeLabels(data) {
  fs.mkdirSync(path.dirname(LABELS_FILE), { recursive: true });
  const tmp = `${LABELS_FILE}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(data, null, 2));
  fs.renameSync(tmp, LABELS_FILE);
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

function cleanBoxes(boxes) {
  if (!Array.isArray(boxes)) return [];
  return boxes
    .map((b) => ({ x: Number(b.x), y: Number(b.y), w: Number(b.w), h: Number(b.h) }))
    .filter((b) => [b.x, b.y, b.w, b.h].every(Number.isFinite) && b.w > 0 && b.h > 0)
    .map((b) => ({
      x: +Math.min(Math.max(b.x, 0), 1).toFixed(5),
      y: +Math.min(Math.max(b.y, 0), 1).toFixed(5),
      w: +Math.min(b.w, 1).toFixed(5),
      h: +Math.min(b.h, 1).toFixed(5),
    }));
}

// Local-only API used by the /label page. Only exists while `vite` dev server runs.
function labelApi() {
  return {
    name: "tannins-label-api",
    configureServer(server) {
      server.middlewares.use(async (req, res, next) => {
        const url = new URL(req.url, "http://localhost");
        const p = url.pathname;
        if (!p.startsWith("/api/label/")) return next();

        // The dev server listens on the network, so only this computer may use the label API.
        const remote = req.socket.remoteAddress || "";
        if (!["127.0.0.1", "::1", "::ffff:127.0.0.1"].includes(remote)) {
          return send(res, 403, { error: "label API is local-only" });
        }

        try {
          if (p === "/api/label/images" && req.method === "GET") {
            const images = fs
              .readdirSync(IMAGES_DIR)
              .filter((f) => IMAGE_EXT.test(f) && classFor(f))
              .sort()
              .map((filename) => ({ filename, label: classFor(filename) }));
            return send(res, 200, { images, annotations: readLabels().images });
          }

          if (p.startsWith("/api/label/image/") && req.method === "GET") {
            const name = path.basename(decodeURIComponent(p.slice("/api/label/image/".length)));
            const file = path.join(IMAGES_DIR, name);
            if (!IMAGE_EXT.test(name) || !fs.existsSync(file)) return send(res, 404, { error: "not found" });
            return send(res, 200, fs.readFileSync(file), /png$/i.test(name) ? "image/png" : "image/jpeg");
          }

          if (p === "/api/label/save" && req.method === "POST") {
            const { filename, status, boxes } = await readBody(req);
            const name = path.basename(String(filename || ""));
            if (!fs.existsSync(path.join(IMAGES_DIR, name))) return send(res, 400, { error: "unknown image" });
            if (!["labeled", "no_animal"].includes(status)) return send(res, 400, { error: "bad status" });
            const clean = status === "labeled" ? cleanBoxes(boxes) : [];
            if (status === "labeled" && clean.length === 0) return send(res, 400, { error: "no valid boxes" });
            const data = readLabels();
            const annotation = { status, boxes: clean, updated: new Date().toISOString() };
            data.images[name] = annotation;
            writeLabels(data);
            return send(res, 200, { annotation });
          }

          if (p === "/api/label/delete" && req.method === "POST") {
            const { filename } = await readBody(req);
            const name = path.basename(String(filename || ""));
            const data = readLabels();
            delete data.images[name];
            writeLabels(data);
            return send(res, 200, { ok: true });
          }

          return send(res, 404, { error: "unknown endpoint" });
        } catch (err) {
          return send(res, 500, { error: String(err.message || err) });
        }
      });
    },
  };
}

// Local/dev uses "/". GitHub Actions sets GITHUB_ACTIONS=true so assets resolve under /Tannins/.
const base = process.env.GITHUB_ACTIONS ? "/Tannins/" : "/";

export default defineConfig({
  base,
  plugins: [react(), labelApi()],
  server: {
    port: 5173,
    host: true,
  },
});
