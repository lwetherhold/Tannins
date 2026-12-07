import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import TankArt from "../components/TankArt.jsx";
import { models, resolveDetection, sampleScans } from "../data/content.js";
import { classifyImage, warmupCnn } from "../lib/cnnInfer.js";

export default function Scan() {
  const inputRef = useRef(null);
  const [sampleId, setSampleId] = useState("skittles");
  const [modelId, setModelId] = useState("cnn");
  const [phase, setPhase] = useState("ready");
  const [activeIndex, setActiveIndex] = useState(0);
  const [uploadUrl, setUploadUrl] = useState("");
  const [uploadFile, setUploadFile] = useState(null);
  const [hot, setHot] = useState(false);
  const [liveDets, setLiveDets] = useState(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  const sample = sampleScans.find((s) => s.id === sampleId) || sampleScans[0];
  const stagedDetections = useMemo(() => {
    const raw = sample.detections[modelId] || [];
    return raw.map(resolveDetection);
  }, [sample, modelId]);

  const detections = liveDets ?? stagedDetections;
  const active = detections[activeIndex] || detections[0];
  const liveCnn = modelId === "cnn" && Boolean(uploadFile);

  useEffect(() => {
    warmupCnn();
  }, []);

  async function runIdentify() {
    setError("");
    setActiveIndex(0);

    if (modelId === "cnn" && uploadFile) {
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
      return;
    }

    setLiveDets(null);
    setPhase("analyzing");
    window.setTimeout(() => setPhase("results"), 900);
  }

  function chooseSample(id) {
    setSampleId(id);
    setUploadUrl("");
    setUploadFile(null);
    setLiveDets(null);
    setError("");
    setPhase("ready");
    setActiveIndex(0);
  }

  function onFile(file) {
    if (!file) return;
    const url = URL.createObjectURL(file);
    setUploadUrl(url);
    setUploadFile(file);
    setLiveDets(null);
    setError("");
    setSampleId("skittles");
    setPhase("ready");
  }

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">identify</div>
        <div className="split-head">
          <h2>Scan a tank photo.</h2>
          <span className={`chip quiet ${liveCnn ? "tag-partial" : ""}`}>
            {liveCnn ? "CNN · live ONNX" : "prototype · staged when no upload"}
          </span>
        </div>
        <p>
          Identify species in a photo, then open a <strong>standalone care guide</strong> for
          what was found. Upload + CNN runs the <strong>multi-class</strong> ResNet ONNX (Adelina
          taxonomy + shrimp/frog — not frog-vs-shrimp only). Ideal input is one centered animal;
          cluttered tanks still work but are harder. Sample tanks and HOG / YOLO use staged boxes
          so you can click identify → guide without an upload.
        </p>

        <div className="tabs">
          {models.map((m) => (
            <button
              key={m.id}
              className={`chip ${modelId === m.id ? "active" : ""}`}
              onClick={() => {
                setModelId(m.id);
                setLiveDets(null);
                setActiveIndex(0);
                setPhase("ready");
                setError("");
              }}
            >
              {m.name}
            </button>
          ))}
        </div>
        <p className="tiny muted">{models.find((m) => m.id === modelId)?.blurb}</p>
        {modelId === "cnn" && !uploadFile && (
          <p className="tiny muted">
            Upload a photo to run the real ONNX model. Without an upload, the CNN
            tab shows staged sample results.
          </p>
        )}
        {error && <p className="tiny" style={{ color: "var(--blush)" }}>{error}</p>}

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
                    <div className="tank-fill">
                      <TankArt variant={sample.art} />
                    </div>
                  )}
                  {phase === "results" &&
                    detections.map((det, i) => (
                      <button
                        key={`${det.slug}-${i}`}
                        className={`bbox ${det.limited ? "limited" : ""} ${
                          i === activeIndex ? "active" : ""
                        }`}
                        style={{
                          left: `${det.box[0]}%`,
                          top: `${det.box[1]}%`,
                          width: `${det.box[2]}%`,
                          height: `${det.box[3]}%`,
                        }}
                        onClick={() => setActiveIndex(i)}
                      >
                        <span>
                          {det.animal.commonName} {Math.round(det.conf * 100)}%
                        </span>
                      </button>
                    ))}
                </div>
                <p className="caption">
                  {uploadUrl
                    ? liveDets
                      ? "Your upload · live ResNet-18 ONNX"
                      : "Your upload"
                    : sample.note}
                </p>
                <div className="row left" style={{ marginTop: "0.8rem" }}>
                  <button className="btn" onClick={runIdentify}>
                    Run identification
                  </button>
                  <button
                    className="btn ghost"
                    onClick={() => inputRef.current?.click()}
                  >
                    Upload a photo
                  </button>
                </div>
                <input
                  ref={inputRef}
                  type="file"
                  accept="image/*"
                  hidden
                  onChange={(e) => onFile(e.target.files?.[0])}
                />
                <div
                  className={`dropzone ${hot ? "hot" : ""}`}
                  style={{ marginTop: "1rem", minHeight: 120 }}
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
                    <div className="kicker">or drop a file here</div>
                    <p className="tiny">jpg, png · one animal centered is ideal; cluttered tanks are OK</p>
                  </div>
                </div>
              </>
            )}
          </section>

          <aside className="card">
            <div className="kicker">sample tanks</div>
            <div className="det-list" style={{ marginBottom: "1rem" }}>
              {sampleScans.map((s) => (
                <button
                  key={s.id}
                  className={`det-item ${sampleId === s.id && !uploadUrl ? "active" : ""}`}
                  onClick={() => chooseSample(s.id)}
                >
                  <b>{s.title}</b>
                  <div className="tiny muted">{s.caption}</div>
                </button>
              ))}
            </div>

            {phase === "results" ? (
              <>
                <div className="kicker">{liveDets ? "live prediction" : "detections"}</div>
                <div className="det-list">
                  {detections.map((det, i) => (
                    <button
                      key={`${det.slug}-${i}`}
                      className={`det-item ${i === activeIndex ? "active" : ""}`}
                      onClick={() => setActiveIndex(i)}
                    >
                      <b>{det.animal.commonName}</b>
                      <div className="tiny muted">
                        {Math.round(det.conf * 100)}% · {det.animal.scientificName}
                        {det.live ? " · ONNX" : ""}
                        {det.limited ? " · limited class" : ""}
                        {det.falsePositive ? " · likely false positive" : ""}
                      </div>
                    </button>
                  ))}
                </div>
                {liveDets?.[0]?.top && (
                  <ul className="tiny muted" style={{ marginTop: "0.75rem", paddingLeft: "1.1rem" }}>
                    {liveDets[0].top.slice(0, 5).map((t) => (
                      <li key={t.classId}>
                        {t.label} {Math.round(t.confidence * 100)}%
                      </li>
                    ))}
                  </ul>
                )}
                {active?.animal?.slug && active.animal.group !== "microfauna" ? (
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
                      style={{ marginTop: "0.55rem", width: "100%", display: "inline-block", textAlign: "center" }}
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
              <p className="tiny muted">
                Results land here after you run a method. Then jump to that species&apos; care
                guide as its own page. Upload + CNN uses the live multi-class ONNX model; samples /
                HOG / YOLO stay staged.
              </p>
            )}
          </aside>
        </div>
      </div>
    </main>
  );
}
