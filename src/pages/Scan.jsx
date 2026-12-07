import { useEffect, useMemo, useRef, useState } from "react";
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
  const [topFilter, setTopFilter] = useState("all");
  const [personalFilter, setPersonalFilter] = useState("all");

  const active = liveDets?.[0];

  const filteredGallery = useMemo(() => {
    return gallery.filter((g) => {
      if (topFilter === "personal" && g.group !== "personal") return false;
      if (topFilter === "public" && g.group !== "public") return false;
      if (topFilter === "personal" && personalFilter !== "all") {
        if (g.subgroup !== personalFilter) return false;
      }
      return true;
    });
  }, [gallery, topFilter, personalFilter]);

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
      setError("Add a photo first - upload one or pick from the test gallery.");
      return;
    }
    setPhase("analyzing");
    setStatus("Loading the model…");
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

  function pickRandomGallery() {
    const pool = filteredGallery.length ? filteredGallery : gallery;
    if (!pool.length) {
      setError("The test gallery is empty for this filter.");
      return;
    }
    let next = pool[Math.floor(Math.random() * pool.length)];
    if (pool.length > 1) {
      const others = pool.filter((item) => item.id !== galleryId);
      if (others.length) next = others[Math.floor(Math.random() * others.length)];
    }
    pickGallery(next);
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
  const counts = useMemo(() => {
    const personal = gallery.filter((g) => g.group === "personal");
    return {
      all: gallery.length,
      personal: personal.length,
      public: gallery.filter((g) => g.group === "public").length,
      critters: personal.filter((g) => g.subgroup === "critters").length,
      random: personal.filter((g) => g.subgroup === "random").length,
    };
  }, [gallery]);

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">identify</div>
        <div className="split-head">
          <h2>Scan a tank photo.</h2>
          <span className="chip quiet tag-partial">live CNN</span>
        </div>
        <p>
          Upload a photo or pick one from the test gallery, then open the care guide for what
          shows up. The live model is a CNN (Convolutional Neural Network, a neural net that
          looks at image patches) packaged as ONNX (Open Neural Network Exchange) so it can run
          in your browser without a server. For how HOG (Histogram of Oriented Gradients, a
          classical edge/shape feature) stacks up against the CNN, see the{" "}
          <Link to="/lab">Lab</Link>.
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
                  <h3>looking…</h3>
                  <p className="tiny">{status || "Give it a moment."}</p>
                </div>
              </div>
            ) : (
              <>
                <div className="preview-wrap">
                  {uploadUrl ? (
                    <img src={uploadUrl} alt="Selected photo" />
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
                        <div className="kicker">drop a photo here</div>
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
                {uploadUrl && (
                  <p className="caption">
                    {galleryId ? galleryId.split("/").pop() : "Your upload"}
                    {liveDets ? " · result ready" : ""}
                  </p>
                )}
                <div className="row left" style={{ marginTop: "0.8rem", flexWrap: "wrap", gap: "0.5rem" }}>
                  <button className="btn" onClick={runIdentify} disabled={!canRun}>
                    Run
                  </button>
                  <button className="btn ghost" onClick={() => inputRef.current?.click()}>
                    Upload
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
                <div className="kicker">result</div>
                <div className="det-list">
                  <div className="det-item active">
                    <b>{active.animal.commonName}</b>
                    <div className="tiny muted">
                      {Math.round(active.conf * 100)}% · {active.animal.scientificName}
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
                  </>
                ) : (
                  <Link
                    className="btn ghost"
                    style={{ marginTop: "1rem", width: "100%" }}
                    to="/microfauna"
                  >
                    See the microfauna list
                  </Link>
                )}
              </>
            ) : (
              <>
                <div className="kicker">quick steps</div>
                <p className="tiny muted">
                  1. Upload a photo or pick one below.
                  <br />
                  2. Hit Run - the CNN scores which animal it thinks it is.
                  <br />
                  3. Open the care guide for that animal.
                </p>
              </>
            )}
            <button
              type="button"
              className="btn ghost"
              style={{ marginTop: "1rem", width: "100%" }}
              onClick={pickRandomGallery}
              disabled={!gallery.length}
            >
              Random gallery photo
            </button>
          </aside>
        </div>

        <section className="card scan-gallery-panel">
          <div className="split-head">
            <div>
              <div className="kicker">test gallery</div>
              <h3 style={{ margin: "0.2rem 0 0" }}>Pick a photo</h3>
            </div>
            <span className="chip quiet">not used for training</span>
          </div>
          <div className="tabs" style={{ marginBottom: "0.55rem" }}>
            {[
              { id: "all", label: `All (${counts.all})` },
              { id: "personal", label: `Personal (${counts.personal})` },
              { id: "public", label: `Public (${counts.public})` },
            ].map((t) => (
              <button
                key={t.id}
                type="button"
                className={`chip quiet ${topFilter === t.id ? "active" : ""}`}
                onClick={() => {
                  setTopFilter(t.id);
                  if (t.id !== "personal") setPersonalFilter("all");
                }}
              >
                {t.label}
              </button>
            ))}
          </div>
          {topFilter === "personal" && (
            <div className="tabs" style={{ marginBottom: "0.7rem" }}>
              {[
                { id: "all", label: `All personal (${counts.personal})` },
                { id: "critters", label: `Critters (${counts.critters})` },
                { id: "random", label: `Random (${counts.random})` },
              ].map((t) => (
                <button
                  key={t.id}
                  type="button"
                  className={`chip quiet ${personalFilter === t.id ? "active" : ""}`}
                  onClick={() => setPersonalFilter(t.id)}
                >
                  {t.label}
                </button>
              ))}
            </div>
          )}
          {filteredGallery.length === 0 ? (
            <div className="scan-gallery-empty">
              <p className="tiny muted">No photos in this filter yet.</p>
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
                    <b>
                      {item.group === "public"
                        ? "Public"
                        : item.subgroup === "random"
                          ? "Random"
                          : "Critters"}
                    </b>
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
