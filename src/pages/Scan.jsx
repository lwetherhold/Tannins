import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { resolveDetection } from "../data/content.js";
import { classifyImage, warmupCnn } from "../lib/cnnInfer.js";

export default function Scan() {
  const inputRef = useRef(null);
  const [phase, setPhase] = useState("ready");
  const [uploadUrl, setUploadUrl] = useState("");
  const [uploadFile, setUploadFile] = useState(null);
  const [hot, setHot] = useState(false);
  const [liveDets, setLiveDets] = useState(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  const active = liveDets?.[0];

  useEffect(() => {
    warmupCnn();
  }, []);

  async function runIdentify() {
    setError("");
    if (!uploadFile) {
      setError("Upload a photo first.");
      return;
    }
    setPhase("analyzing");
    setStatus("Loading the ResNet-18 ONNX model…");
    try {
      const pred = await classifyImage(uploadFile);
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
      if (prev) URL.revokeObjectURL(prev);
      return url;
    });
    setUploadFile(file);
    setLiveDets(null);
    setError("");
    setPhase("ready");
  }

  function clearUpload() {
    setUploadUrl((prev) => {
      if (prev) URL.revokeObjectURL(prev);
      return "";
    });
    setUploadFile(null);
    setLiveDets(null);
    setError("");
    setPhase("ready");
    if (inputRef.current) inputRef.current.value = "";
  }

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">identify</div>
        <div className="split-head">
          <h2>Scan a tank photo.</h2>
          <span className="chip quiet tag-partial">CNN · live ONNX</span>
        </div>
        <p>
          Upload a photo to run the multi-class ResNet in the browser, then open a{" "}
          <strong>standalone care guide</strong> for what it found. Ideal input is one centered
          animal; cluttered tanks are harder. Classical HOG+SVM vs deep comparison lives on the{" "}
          <Link to="/lab">Lab</Link> page — Scan is the live product path only.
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
                    <img src={uploadUrl} alt="Uploaded tank" />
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
                <p className="caption">
                  {uploadUrl
                    ? liveDets
                      ? "Your upload · live multi-class ResNet-18 ONNX"
                      : "Your upload · ready to identify"
                    : "No photo yet"}
                </p>
                <div className="row left" style={{ marginTop: "0.8rem", flexWrap: "wrap", gap: "0.5rem" }}>
                  <button className="btn" onClick={runIdentify} disabled={!uploadFile}>
                    Run identification
                  </button>
                  <button className="btn ghost" onClick={() => inputRef.current?.click()}>
                    {uploadFile ? "Replace photo" : "Upload a photo"}
                  </button>
                  {uploadFile && (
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
                {uploadUrl && (
                  <div
                    className={`dropzone ${hot ? "hot" : ""}`}
                    style={{ marginTop: "1rem", minHeight: 100 }}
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
                      <div className="kicker">or drop another file</div>
                      <p className="tiny">replaces the current upload</p>
                    </div>
                  </div>
                )}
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
                  1. Upload a tank / animal photo.
                  <br />
                  2. Run identification (multi-class ResNet ONNX).
                  <br />
                  3. Open the matching care guide as its own page.
                </p>
                <p className="tiny muted" style={{ marginTop: "0.8rem" }}>
                  Tip: the model was trained on <em>tight padded crops</em>. Whole-tank clutter
                  often confuses it — center one animal when you can. Method comparison (HOG vs
                  CNN) is documented on Lab, not as fake Scan toggles.
                </p>
              </>
            )}
          </aside>
        </div>
      </div>
    </main>
  );
}
