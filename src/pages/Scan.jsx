import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { resolveDetection } from "../data/content.js";
import { classifyImage, warmupCnn } from "../lib/cnnInfer.js";

const GALLERY_BASE = `${import.meta.env.BASE_URL}scan-gallery`;

export default function Scan() {
  const inputRef = useRef(null);
  const [phase, setPhase] = useState("ready");
  const [uploadUrl, setUploadUrl] = useState("");
  const [uploadFile, setUploadFile] = useState(null);
  const [galleryId, setGalleryId] = useState("");
  const [hot, setHot] = useState(false);
  const [liveDets, setLiveDets] = useState(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [gallery, setGallery] = useState([]);
  const [galleryFilter, setGalleryFilter] = useState("all");

  const active = liveDets?.[0];
  const filteredGallery =
    galleryFilter === "all" ? gallery : gallery.filter((g) => g.source === galleryFilter);

  useEffect(() => {
    warmupCnn();
  }, []);

  useEffect(() => {
    let cancelled = false;
    fetch(`${GALLERY_BASE}/manifest.json`)
      .then((r) => {
        if (!r.ok) throw new Error(`gallery HTTP ${r.status}`);
        return r.json();
      })
      .then((data) => {
        if (!cancelled) setGallery(Array.isArray(data.images) ? data.images : []);
      })
      .catch(() => {
        if (!cancelled) setGallery([]);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  async function runIdentify() {
    setError("");
    if (!uploadFile && !galleryId) {
      setError("Upload a photo or pick one from the held-out gallery.");
      return;
    }
    setPhase("analyzing");
    setStatus("Loading the ResNet-18 ONNX model…");
    try {
      const source = uploadFile || `${GALLERY_BASE}/${galleryId}`;
      const pred = await classifyImage(source);
      setStatus("");
      const det = resolveDetection({
        slug: pred.slug,
        conf: pred.confidence,
        box: [8, 8, 84, 84],
        live: true,
      });
      det.probs = pred.probs;
      det.top = pred.top;
      setLiveDets([det]);
      setPhase("results");
    } catch (err) {
      setPhase("ready");
      setStatus("");
      setError(err?.message || String(err));
    }
  }

  function onFile(file) {
    if (!file) return;
    const url = URL.createObjectURL(file);
    setUploadUrl((prev) => {
      if (prev?.startsWith("blob:")) URL.revokeObjectURL(prev);
      return url;
    });
    setUploadFile(file);
    setGalleryId("");
    setLiveDets(null);
    setError("");
    setPhase("ready");
  }

  function pickGallery(item) {
    setUploadUrl((prev) => {
      if (prev?.startsWith("blob:")) URL.revokeObjectURL(prev);
      return `${GALLERY_BASE}/${item.id}`;
    });
    setUploadFile(null);
    setGalleryId(item.id);
    setLiveDets(null);
    setError("");
    setPhase("ready");
    if (inputRef.current) inputRef.current.value = "";
  }

  function clearUpload() {
    setUploadUrl((prev) => {
      if (prev?.startsWith("blob:")) URL.revokeObjectURL(prev);
      return "";
    });
    setUploadFile(null);
    setGalleryId("");
    setLiveDets(null);
    setError("");
    setPhase("ready");
    if (inputRef.current) inputRef.current.value = "";
  }

  const canRun = Boolean(uploadFile || galleryId);
  const caption = uploadUrl
    ? liveDets
      ? galleryId
        ? `Gallery · ${galleryId} · live ONNX`
        : "Your upload · live multi-class ResNet-18 ONNX"
      : galleryId
        ? `Gallery · ${galleryId} · ready`
        : "Your upload · ready to identify"
    : "No photo yet";

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">identify</div>
        <div className="split-head">
          <h2>Scan a tank photo.</h2>
          <span className="chip quiet tag-partial">CNN · live ONNX</span>
        </div>
        <p>
          Upload a photo or pick a <strong>held-out gallery</strong> image (not used in training —
          yours and partner web photos). Then open a <strong>standalone care guide</strong>. Ideal
          input is one centered animal. Classical vs deep comparison lives on the{" "}
          <Link to="/lab">Lab</Link> page.
        </p>
        {error && (
          <p className="tiny" style={{ color: "var(--blush)" }}>
            {error}
          </p>
        )}

        <div className="scan-layout">
          <section className="card">
            {phase === "analyzing" ? (
              <div className="analyzing">
                <div>
                  <div className="spinner" />
                  <h3>reading the water…</h3>
                  <p className="tiny">{status || "Settling tea, looking for fins and legs."}</p>
                </div>
              </div>
            ) : (
              <>
                <div className="preview-wrap">
                  {uploadUrl ? (
                    <img src={uploadUrl} alt="Selected tank" />
                  ) : (
                    <div
                      className={`dropzone ${hot ? "hot" : ""}`}
                      style={{ minHeight: 260, border: "none", borderRadius: 0 }}
                      onClick={() => inputRef.current?.click()}
                      onDragOver={(e) => {
                        e.preventDefault();
                        setHot(true);
                      }}
                      onDragLeave={() => setHot(false)}
                      onDrop={(e) => {
                        e.preventDefault();
                        setHot(false);
                        onFile(e.dataTransfer.files?.[0]);
                      }}
                    >
                      <div>
                        <div className="kicker">drop a photo</div>
                        <p className="tiny">jpg, png · one centered animal works best</p>
                      </div>
                    </div>
                  )}
                  {phase === "results" &&
                    liveDets?.map((det, i) => (
                      <div
                        key={`${det.slug}-${i}`}
                        className={`bbox ${det.limited ? "limited" : ""} active`}
                        style={{
                          left: `${det.box[0]}%`,
                          top: `${det.box[1]}%`,
                          width: `${det.box[2]}%`,
                          height: `${det.box[3]}%`,
                        }}
                      >
                        <span>
                          {det.animal.commonName} {Math.round(det.conf * 100)}%
                        </span>
                      </div>
                    ))}
                </div>
                <p className="caption">{caption}</p>
                <div className="row left" style={{ marginTop: "0.8rem", flexWrap: "wrap", gap: "0.5rem" }}>
                  <button className="btn" onClick={runIdentify} disabled={!canRun}>
                    Run identification
                  </button>
                  <button className="btn ghost" onClick={() => inputRef.current?.click()}>
                    {canRun ? "Upload instead" : "Upload a photo"}
                  </button>
                  {canRun && (
                    <button className="btn ghost" onClick={clearUpload}>
                      Clear
                    </button>
                  )}
                </div>
                <input
                  ref={inputRef}
                  type="file"
                  accept="image/*"
                  hidden
                  onChange={(e) => onFile(e.target.files?.[0])}
                />
              </>
            )}
          </section>

          <aside className="card">
            {phase === "results" && active ? (
              <>
                <div className="kicker">live prediction</div>
                <div className="det-list">
                  <div className="det-item active">
                    <b>{active.animal.commonName}</b>
                    <div className="tiny muted">
                      {Math.round(active.conf * 100)}% · {active.animal.scientificName} · ONNX
                    </div>
                  </div>
                </div>
                {active.top && (
                  <ul className="tiny muted" style={{ marginTop: "0.75rem", paddingLeft: "1.1rem" }}>
                    {active.top.slice(0, 5).map((t) => (
                      <li key={t.classId}>
                        {t.label} {Math.round(t.confidence * 100)}%
                      </li>
                    ))}
                  </ul>
                )}
                {active.animal?.slug && active.animal.group !== "microfauna" ? (
                  <>
                    <Link
                      className="btn"
                      style={{ marginTop: "1rem", width: "100%" }}
                      to={`/guides/${active.animal.slug}`}
                    >
                      Open {active.animal.commonName} care guide
                    </Link>
                    <a
                      className="btn ghost"
                      style={{
                        marginTop: "0.55rem",
                        width: "100%",
                        display: "inline-block",
                        textAlign: "center",
                      }}
                      href={`#/guides/${active.animal.slug}`}
                      target="_blank"
                      rel="noreferrer"
                    >
                      Open guide in new tab
                    </a>
                    <p className="tiny muted" style={{ marginTop: "0.55rem" }}>
                      Care guides are standalone pages — leave Scan to read them.
                    </p>
                  </>
                ) : (
                  <Link
                    className="btn ghost"
                    style={{ marginTop: "1rem", width: "100%" }}
                    to="/microfauna"
                  >
                    This class is on the microfauna list
                  </Link>
                )}
              </>
            ) : (
              <>
                <div className="kicker">what happens</div>
                <p className="tiny muted">
                  1. Upload or pick a held-out gallery photo.
                  <br />
                  2. Run identification (multi-class ResNet ONNX).
                  <br />
                  3. Open the matching care guide as its own page.
                </p>
              </>
            )}
          </aside>
        </div>

        <section className="card scan-gallery-panel">
          <div className="split-head">
            <div>
              <div className="kicker">held-out gallery</div>
              <h3 style={{ margin: "0.2rem 0 0" }}>Choose a test photo</h3>
            </div>
            <span className="chip quiet">not in training</span>
          </div>
          <p className="tiny muted">
            Yours go in <code>mine/</code>; partner web / real photos in <code>partner/</code>. Empty
            until you add files + list them in <code>public/scan-gallery/manifest.json</code>.
          </p>
          <div className="tabs" style={{ marginBottom: "0.7rem" }}>
            {[
              { id: "all", label: `All (${gallery.length})` },
              {
                id: "mine",
                label: `Mine (${gallery.filter((g) => g.source === "mine").length})`,
              },
              {
                id: "partner",
                label: `Partner (${gallery.filter((g) => g.source === "partner").length})`,
              },
            ].map((t) => (
              <button
                key={t.id}
                type="button"
                className={`chip quiet ${galleryFilter === t.id ? "active" : ""}`}
                onClick={() => setGalleryFilter(t.id)}
              >
                {t.label}
              </button>
            ))}
          </div>
          {filteredGallery.length === 0 ? (
            <div className="scan-gallery-empty">
              <div className="kicker">gallery empty</div>
              <p className="tiny muted">
                Drop held-out jpgs into <code>public/scan-gallery/mine/</code> or{" "}
                <code>partner/</code>, then add entries to the manifest. They will show up here for
                one-click Scan tests.
              </p>
            </div>
          ) : (
            <div className="scan-gallery-grid">
              {filteredGallery.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  className={`scan-gallery-thumb ${galleryId === item.id ? "active" : ""}`}
                  onClick={() => pickGallery(item)}
                >
                  <img src={`${GALLERY_BASE}/${item.id}`} alt={item.caption || item.id} loading="lazy" />
                  <span>
                    <b>{item.source === "partner" ? "Partner" : "Mine"}</b>
                    <em>{item.caption || item.id.split("/").pop()}</em>
                  </span>
                </button>
              ))}
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
