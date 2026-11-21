import { useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import TankArt from "../components/TankArt.jsx";
import { models, resolveDetection, sampleScans } from "../data/content.js";

export default function Scan() {
  const inputRef = useRef(null);
  const [sampleId, setSampleId] = useState("skittles");
  const [modelId, setModelId] = useState("cnn");
  const [phase, setPhase] = useState("ready");
  const [activeIndex, setActiveIndex] = useState(0);
  const [uploadUrl, setUploadUrl] = useState("");
  const [hot, setHot] = useState(false);

  const sample = sampleScans.find((s) => s.id === sampleId) || sampleScans[0];
  const detections = useMemo(() => {
    const raw = sample.detections[modelId] || [];
    return raw.map(resolveDetection);
  }, [sample, modelId]);

  const active = detections[activeIndex] || detections[0];

  function runIdentify() {
    setPhase("analyzing");
    setActiveIndex(0);
    window.setTimeout(() => setPhase("results"), 1400);
  }

  function chooseSample(id) {
    setSampleId(id);
    setUploadUrl("");
    setPhase("ready");
    setActiveIndex(0);
  }

  function onFile(file) {
    if (!file) return;
    const url = URL.createObjectURL(file);
    setUploadUrl(url);
    setSampleId("skittles");
    setPhase("ready");
  }

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">identify</div>
        <div className="split-head">
          <h2>Scan a tank photo.</h2>
          <span className="chip quiet">prototype · staged detections</span>
        </div>
        <p>
          Pick a sample, or drop your own picture. Then run a method. Boxes and
          scores are fake right now so the flow can be clicked. Real inference
          comes after the dataset is locked.
        </p>

        <div className="tabs">
          {models.map((m) => (
            <button
              key={m.id}
              className={`chip ${modelId === m.id ? "active" : ""}`}
              onClick={() => {
                setModelId(m.id);
                setActiveIndex(0);
              }}
            >
              {m.name}
            </button>
          ))}
        </div>
        <p className="tiny muted">{models.find((m) => m.id === modelId)?.blurb}</p>

        <div className="scan-layout">
          <section className="card">
            {phase === "analyzing" ? (
              <div className="analyzing">
                <div>
                  <div className="spinner" />
                  <h3>reading the water…</h3>
                  <p className="tiny">Settling tea, looking for fins and legs.</p>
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
                <p className="caption">{uploadUrl ? "Your upload" : sample.note}</p>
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
                    <p className="tiny">jpg, png, heic · one frame</p>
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
                <div className="kicker">detections</div>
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
                        {det.limited ? " · limited class" : ""}
                        {det.falsePositive ? " · likely false positive" : ""}
                      </div>
                    </button>
                  ))}
                </div>
                {active?.animal?.slug && active.animal.group !== "microfauna" ? (
                  <Link
                    className="btn"
                    style={{ marginTop: "1rem", width: "100%" }}
                    to={`/guides/${active.animal.slug}`}
                  >
                    Open {active.animal.commonName} guide
                  </Link>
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
                Results land here after you run a method. Click a box to jump
                into a care guide.
              </p>
            )}
          </aside>
        </div>
      </div>
    </main>
  );
}
