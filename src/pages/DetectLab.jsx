import { useMemo, useState } from "react";
import detect from "../data/detectLabResults.json";
import scanEval from "../data/scanEvalResults.json";

const pct = (x) => (x == null ? "—" : `${(x * 100).toFixed(1)}%`);
const num = (x) => (x == null ? "—" : Number(x).toFixed(3));

const tabs = [
  { id: "compare", label: "Compare methods" },
  { id: "perclass", label: "Per-class" },
  { id: "curves", label: "Curves & matrices" },
  { id: "data", label: "Dataset snapshot" },
  { id: "examples", label: "Success / failure" },
  { id: "deployed", label: "Deployed Scan" },
];

function ConfusionHeat({ matrix, labels }) {
  if (!matrix?.length) return <p className="tiny muted">No confusion matrix in artifacts.</p>;
  const n = labels.length;
  const rowSums = matrix.map((row) => row.reduce((a, b) => a + b, 0) || 1);
  const short = (id) => id.replace(/_/g, " ").replace("african dwarf frog", "ADF").replace("neocaridina", "neo");
  return (
    <div style={{ overflowX: "auto" }}>
      <table className="table" style={{ fontSize: "0.72rem" }}>
        <thead>
          <tr>
            <th>true \\ pred</th>
            {labels.map((l) => (
              <th key={l} title={l}>
                {short(l).slice(0, 8)}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matrix.map((row, i) => (
            <tr key={labels[i]}>
              <th title={labels[i]}>{short(labels[i]).slice(0, 12)}</th>
              {row.map((v, j) => {
                const shade = v / rowSums[i];
                return (
                  <td
                    key={`${i}-${j}`}
                    style={{
                      background: `rgba(224,179,106,${0.08 + shade * 0.55})`,
                      textAlign: "center",
                      fontWeight: i === j ? 700 : 400,
                    }}
                  >
                    {v}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="tiny muted">{n}×{n} on the crop test split ({detect.models[1].test.nCrops} crops).</p>
    </div>
  );
}

function LineChart({ series, xDomain, xTicks, xLabel, yLabel, yMax = 1 }) {
  const W = 400;
  const H = 220;
  const L = 52;
  const R = 14;
  const T = 14;
  const B = 40;
  const [x0, x1] = xDomain;
  const sx = (x) => L + ((x - x0) / (x1 - x0)) * (W - L - R);
  const sy = (y) => T + (1 - y / yMax) * (H - T - B);
  const yTicks = [0, 0.25, 0.5, 0.75, 1].map((t) => t * yMax);

  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="plot" role="img" aria-label={`${yLabel} vs ${xLabel}`}>
      <rect x="0" y="0" width={W} height={H} rx="16" fill="rgba(8,3,2,0.35)" />
      {yTicks.map((t) => (
        <g key={t}>
          <line x1={L} x2={W - R} y1={sy(t)} y2={sy(t)} stroke="rgba(255,214,160,0.1)" strokeWidth="1" />
          <text x={L - 6} y={sy(t) + 4} textAnchor="end" fill="#d8c3a4" fontSize="11">
            {Number(t.toFixed(2))}
          </text>
        </g>
      ))}
      {xTicks.map((t) => (
        <text key={t.x} x={sx(t.x)} y={H - B + 16} textAnchor="middle" fill="#d8c3a4" fontSize="11">
          {t.label}
        </text>
      ))}
      <text x={W / 2} y={H - 6} textAnchor="middle" fill="#d8c3a4" fontSize="11">
        {xLabel}
      </text>
      <text
        x={14}
        y={H / 2}
        textAnchor="middle"
        fill="#d8c3a4"
        fontSize="11"
        transform={`rotate(-90 14 ${H / 2})`}
      >
        {yLabel}
      </text>
      {series.map((s) => (
        <polyline
          key={s.label}
          fill="none"
          stroke={s.color}
          strokeWidth="2"
          points={s.points.map(([x, y]) => `${sx(x)},${sy(y)}`).join(" ")}
        />
      ))}
    </svg>
  );
}

export default function DetectLab() {
  const [tab, setTab] = useState("compare");
  const hog = detect.models.find((m) => m.id === "detect_hog_svm");
  const cnn = detect.models.find((m) => m.id === "detect_cnn");
  const hist = cnn?.val?.history ?? [];
  const lossMax = hist.length
    ? Math.max(0.5, Math.ceil(Math.max(...hist.map((h) => Math.max(h.train_loss, h.val_loss))) * 5) / 5)
    : 1;
  const epochTicks = hist.map((h) => ({ x: h.epoch, label: String(h.epoch) }));
  const classNames = useMemo(
    () => Object.fromEntries((detect.dataset.classList || []).map((c) => [c.id, c.name])),
    []
  );
  const tinySet = new Set(detect.limitations?.tinyTestSupport || []);

  return (
    <>
      <div className="notice">
        <b>{detect.experiment.title}</b> — {detect.dataset.crops} crops / {detect.dataset.frames} frames /{" "}
        {detect.dataset.classes} classes. Snapshot: <code>{detect.dataset.snapshot}</code>. Seed{" "}
        {detect.experiment.seed}. {detect.experiment.note}
      </div>

      <div className="tabs">
        {tabs.map((t) => (
          <button key={t.id} className={`chip ${tab === t.id ? "active" : ""}`} onClick={() => setTab(t.id)}>
            {t.label}
          </button>
        ))}
      </div>

      {tab === "compare" && (
        <>
          <div className="grid three">
            <article className="card">
              <div className="kicker">{hog.kind}</div>
              <h3>{hog.name}</h3>
              <p>Classical baseline on the same padded GT crops as the CNN.</p>
              <div className="stat">
                <span className="tiny muted">test accuracy · macro F1</span>
                <b>
                  {pct(hog.test.accuracy)} · {num(hog.test.macroF1)}
                </b>
              </div>
            </article>
            <article className="card">
              <div className="kicker">{cnn.kind}</div>
              <h3>{cnn.name}</h3>
              <p>ResNet-18 fine-tuned on crops. Artifact: {cnn.artifact}.</p>
              <div className="stat">
                <span className="tiny muted">test accuracy · macro F1</span>
                <b>
                  {pct(cnn.test.accuracy)} · {num(cnn.test.macroF1)}
                </b>
              </div>
            </article>
            <article className="card">
              <div className="kicker">crop test split</div>
              <h3>
                {cnn.test.nCrops} crops · {detect.dataset.framesBySplit?.test ?? "?"} frames
              </h3>
              <p>
                Splits {detect.dataset.bySplit.train} / {detect.dataset.bySplit.val} / {detect.dataset.bySplit.test}. Best
                CNN epoch {cnn.config.bestEpoch} by val macro-F1.
              </p>
            </article>
          </div>

          <section className="section card">
            <div className="kicker">quantitative comparison · crop test · same split</div>
            <table className="table">
              <thead>
                <tr>
                  <th>Method</th>
                  <th>Role</th>
                  <th>Accuracy</th>
                  <th>Macro F1</th>
                  <th>n test crops</th>
                  <th>Artifact</th>
                </tr>
              </thead>
              <tbody>
                {[hog, cnn].map((m) => (
                  <tr key={m.id}>
                    <td>{m.name}</td>
                    <td>{m.role}</td>
                    <td>{pct(m.test.accuracy)}</td>
                    <td>{num(m.test.macroF1)}</td>
                    <td>{m.test.nCrops}</td>
                    <td>
                      <code className="tiny">{m.artifact}</code>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="tiny muted">
              These are crop-ID scores. Scan uses the deployed ONNX with a different full-photo tile protocol — see
              Deployed Scan.
            </p>
          </section>

          {detect.limitations?.tinyTestSupport?.length > 0 && (
            <section className="section card">
              <div className="kicker">limitations · tiny test support</div>
              <h3>Do not over-read rare classes</h3>
              <p>
                Test support &lt; {detect.limitations.tinySupportThreshold}:{" "}
                {detect.limitations.tinyTestSupport.map((id) => classNames[id] || id).join(", ")}.{" "}
                {detect.limitations.note}
              </p>
            </section>
          )}
        </>
      )}

      {tab === "perclass" && (
        <section className="section card">
          <div className="kicker">per-class · crop test</div>
          <h3>Precision / recall / F1 / support</h3>
          <table className="table">
            <thead>
              <tr>
                <th>Class</th>
                <th colSpan={4}>CNN</th>
                <th colSpan={4}>HOG</th>
              </tr>
              <tr>
                <th />
                <th>P</th>
                <th>R</th>
                <th>F1</th>
                <th>n</th>
                <th>P</th>
                <th>R</th>
                <th>F1</th>
                <th>n</th>
              </tr>
            </thead>
            <tbody>
              {detect.dataset.classList.map((c) => {
                const a = cnn.test.perClass[c.id];
                const b = hog.test.perClass[c.id];
                return (
                  <tr key={c.id} className={tinySet.has(c.id) ? "tag-partial" : undefined}>
                    <td>
                      {c.name}
                      {tinySet.has(c.id) ? " · tiny" : ""}
                    </td>
                    <td>{num(a?.precision)}</td>
                    <td>{num(a?.recall)}</td>
                    <td>{num(a?.f1)}</td>
                    <td>{a?.support ?? "—"}</td>
                    <td>{num(b?.precision)}</td>
                    <td>{num(b?.recall)}</td>
                    <td>{num(b?.f1)}</td>
                    <td>{b?.support ?? "—"}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </section>
      )}

      {tab === "curves" && (
        <>
          <section className="section grid two">
            <article className="card">
              <div className="kicker">CNN training</div>
              <h3>Loss vs epochs</h3>
              {hist.length ? (
                <LineChart
                  xLabel="epoch"
                  yLabel="loss"
                  yMax={lossMax}
                  xDomain={[1, hist.length]}
                  xTicks={epochTicks}
                  series={[
                    { label: "train", color: "#e0b36a", points: hist.map((h) => [h.epoch, h.train_loss]) },
                    { label: "validation", color: "#d08a78", points: hist.map((h) => [h.epoch, h.val_loss]) },
                  ]}
                />
              ) : (
                <p className="tiny muted">No history in artifact.</p>
              )}
            </article>
            <article className="card">
              <div className="kicker">CNN training</div>
              <h3>Accuracy / macro F1 vs epochs</h3>
              {hist.length ? (
                <LineChart
                  xLabel="epoch"
                  yLabel="score"
                  yMax={1}
                  xDomain={[1, hist.length]}
                  xTicks={epochTicks}
                  series={[
                    { label: "val acc", color: "#e0b36a", points: hist.map((h) => [h.epoch, h.val_accuracy]) },
                    { label: "val macro F1", color: "#d08a78", points: hist.map((h) => [h.epoch, h.val_macro_f1]) },
                  ]}
                />
              ) : (
                <p className="tiny muted">No history in artifact.</p>
              )}
            </article>
          </section>
          <section className="section card">
            <div className="kicker">confusion · CNN crop test</div>
            <ConfusionHeat matrix={cnn.test.confusion} labels={cnn.test.confusionLabels} />
          </section>
          <section className="section card">
            <div className="kicker">confusion · HOG crop test</div>
            <ConfusionHeat matrix={hog.test.confusion} labels={hog.test.confusionLabels} />
          </section>
          {detect.figures?.curves && (
            <section className="section card">
              <div className="kicker">saved figure</div>
              <img
                src={`${import.meta.env.BASE_URL}${detect.figures.curves}`}
                alt="Detect CNN training curves"
                style={{ width: "100%", borderRadius: 12 }}
              />
            </section>
          )}
        </>
      )}

      {tab === "data" && (
        <>
          <section className="section card">
            <div className="kicker">dataset snapshot</div>
            <h3>
              {detect.dataset.crops} crops from {detect.dataset.frames} frames
            </h3>
            <table className="table">
              <thead>
                <tr>
                  <th>Class</th>
                  <th>Crops</th>
                </tr>
              </thead>
              <tbody>
                {detect.dataset.classList.map((c) => (
                  <tr key={c.id}>
                    <td>{c.name}</td>
                    <td>{c.crops}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="tiny muted">
              By source:{" "}
              {Object.entries(detect.dataset.bySource || {})
                .map(([k, v]) => `${k} ${v}`)
                .join(" · ")}
              . Padding {detect.dataset.padding}. Near-dup exclusions:{" "}
              {detect.dataset.nearDupExclusions?.excluded_frame_count ?? 0} frames /{" "}
              {detect.dataset.nearDupExclusions?.excluded_crops ?? 0} crops.
            </p>
          </section>
        </>
      )}

      {tab === "examples" && (
        <>
          <section className="section card">
            <div className="kicker">success montage ({(detect.examples?.correct || []).length} crops)</div>
            <h3>Current crop ResNet-18 · correct predictions</h3>
            <p className="tiny muted">
              All unique test crops from prior Phase-2 montages, re-scored by the current rebuilt model (2026-12-10).
            </p>
            {detect.figures?.correct && (
              <img
                src={`${import.meta.env.BASE_URL}${detect.figures.correct}`}
                alt="Current crop ResNet-18 correct predictions"
                style={{ width: "100%", borderRadius: 12 }}
              />
            )}
          </section>

          <section className="section card">
            <div className="kicker">failure montage ({(detect.examples?.incorrect || []).length} crops)</div>
            <h3>Current crop ResNet-18 · incorrect predictions</h3>
            {detect.figures?.incorrect && (
              <img
                src={`${import.meta.env.BASE_URL}${detect.figures.incorrect}`}
                alt="Current crop ResNet-18 incorrect predictions"
                style={{ width: "100%", borderRadius: 12 }}
              />
            )}
          </section>

          <section className="section grid two">
            <article className="card">
              <div className="kicker">correct ({(detect.examples?.correct || []).length})</div>
              <ul className="tiny">
                {(detect.examples?.correct || []).map((ex) => (
                  <li key={ex.crop_path} title={ex.crop_path}>
                    {classNames[ex.true] || ex.true} · confidence {num(ex.confidence)} · {ex.source}
                  </li>
                ))}
              </ul>
            </article>
            <article className="card">
              <div className="kicker">incorrect ({(detect.examples?.incorrect || []).length})</div>
              <ul className="tiny">
                {(detect.examples?.incorrect || []).map((ex) => (
                  <li key={ex.crop_path} title={ex.crop_path}>
                    {classNames[ex.true] || ex.true} → {classNames[ex.pred] || ex.pred} · confidence{" "}
                    {num(ex.confidence)} · {ex.source}
                  </li>
                ))}
              </ul>
            </article>
          </section>
        </>
      )}

      {tab === "deployed" && (
        <section className="section card">
          <div className="kicker">deployed browser model</div>
          <h3>Scan ONNX ≠ crop-test table above</h3>
          <p>
            Deployed file: <code>{detect.deployedScan.file}</code> (checkpoint{" "}
            <code>{detect.deployedScan.checkpoint}</code>). Protocol: {detect.deployedScan.protocol}.
          </p>
          <p>
            Crop-test numbers above score single GT crops from <code>{detect.deployedScan.cropTestArtifact}</code>.
            ONNX parity: <b>{detect.deployedScan.onnxParity.status}</b> — {detect.deployedScan.onnxParity.note}
          </p>
          <p className="tiny muted">
            Scan gallery / external pilot scoring status:{" "}
            <b>
              {typeof detect.deployedScan.scanGalleryEval === "object"
                ? detect.deployedScan.scanGalleryEval.status
                : detect.deployedScan.scanGalleryEval}
            </b>
            . Site summary: <code>src/data/scanEvalResults.json</code>.
          </p>
          {scanEval?.sets?.external_pilot?.status === "evaluated" && (
            <>
              <p>
                External pilot v{scanEval.sets.external_pilot.version || "?"} (full-photo tiles): n=
                {scanEval.sets.external_pilot.nImages}, accuracy {scanEval.sets.external_pilot.accuracy}, macro-F1{" "}
                {scanEval.sets.external_pilot.macroF1} averaged over the full 10-class head.
              </p>
              {scanEval.sets.external_pilot.preservesOriginalV1 && (
                <p className="tiny muted">
                  Original v1 preserved: n={scanEval.sets.external_pilot.preservesOriginalV1.nImages}, acc=
                  {scanEval.sets.external_pilot.preservesOriginalV1.accuracy}, macro-F1=
                  {scanEval.sets.external_pilot.preservesOriginalV1.macroF1} (
                  {scanEval.sets.external_pilot.preservesOriginalV1.artifact}).
                </p>
              )}
              {scanEval.sets.external_pilot.classesWithSupportZeroF1?.length > 0 && (
                <p className="tiny muted">
                  Evaluated classes with support but F1=0:{" "}
                  {scanEval.sets.external_pilot.classesWithSupportZeroF1.join(", ")}. Uncovered (support 0):{" "}
                  {(scanEval.sets.external_pilot.uncoveredClasses || []).join(", ") || "none"}.
                </p>
              )}
              {scanEval.diagnostics?.cropVsFullPhoto?.status === "evaluated" && (
                <p className="tiny muted">
                  Separate diagnostic (detect test frames, not pilot): full-photo tiles acc=
                  {scanEval.diagnostics.cropVsFullPhoto.fullPhotoAccuracy} vs GT-crop acc=
                  {scanEval.diagnostics.cropVsFullPhoto.gtCropAccuracy}; agreement=
                  {scanEval.diagnostics.cropVsFullPhoto.agreement}.
                </p>
              )}
              {scanEval.diagnostics?.ptOnnxIsolation && (
                <p className="tiny muted">
                  PT↔ONNX isolation (identical float32 tiles): PT≡fp32 agree=
                  {scanEval.diagnostics.ptOnnxIsolation.ptVsFp32Agree}; fp32 vs published int8 agree=
                  {scanEval.diagnostics.ptOnnxIsolation.fp32VsPublishedInt8Agree}
                  {scanEval.diagnostics.ptOnnxIsolation.cause
                    ? ` — cause: ${scanEval.diagnostics.ptOnnxIsolation.cause}`
                    : ""}
                  . Same-20 acc PT/fp32=
                  {scanEval.diagnostics.ptOnnxIsolation.accuracy?.pt}/
                  {scanEval.diagnostics.ptOnnxIsolation.accuracy?.fp32} vs int8=
                  {scanEval.diagnostics.ptOnnxIsolation.accuracy?.publishedInt8}; size ~fp32{" "}
                  {scanEval.diagnostics.ptOnnxIsolation.sizeBytes?.fp32
                    ? `${(scanEval.diagnostics.ptOnnxIsolation.sizeBytes.fp32 / 1e6).toFixed(1)}MB`
                    : "—"}{" "}
                  vs int8{" "}
                  {scanEval.diagnostics.ptOnnxIsolation.sizeBytes?.publishedInt8
                    ? `${(scanEval.diagnostics.ptOnnxIsolation.sizeBytes.publishedInt8 / 1e6).toFixed(1)}MB`
                    : "—"}
                  . Published int8 not replaced.
                </p>
              )}
              <p className="tiny muted">
                Held-out personal / challenge / demo sets remain unevaluated or exploratory-only. Details:{" "}
                <code>{scanEval.diagnostics?.artifact || "ml/results/scan_pilot_diagnosis.json"}</code>.
              </p>
            </>
          )}
        </section>
      )}
    </>
  );
}
