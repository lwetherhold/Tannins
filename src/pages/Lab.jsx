import { useState } from "react";
import { Link } from "react-router-dom";
import lab from "../data/labResults.json";
import DetectLab from "./DetectLab.jsx";

const CLASS_KEYS = ["adf", "neo"];
const CLASS_NAME = Object.fromEntries(lab.dataset.classes.map((c) => [c.key, c.name]));
const hog = lab.models.find((m) => m.id === "hog_svm");
const cnn = lab.models.find((m) => m.id === "cnn");
const cnnOn = cnn.status === "trained";
const hogTune = lab.tuning.hog;
const cnnTune = lab.tuning.cnn;
const valCount = lab.dataset.classes.reduce((a, c) => a + c.val, 0);

const pct = (x) => (x == null ? "n/a" : `${(x * 100).toFixed(1)}%`);
const num = (x) => (x == null ? "n/a" : x.toFixed(3));
const signed = (x) => (x == null ? "n/a" : `${x > 0 ? "+" : ""}${x.toFixed(3)}`);
const ciText = (m) => (m.test ? `${m.test.accuracyCI95.map((v) => (v * 100).toFixed(0)).join("–")}%` : "");
const mark = (ok) => (ok ? "✓" : "✗");

const tabs = [
  { id: "compare", label: "Compare methods" },
  { id: "curves", label: "Curves & tuning" },
  { id: "ablation", label: "Ablation" },
  { id: "data", label: "Datasets & splits" },
  { id: "errors", label: "Failure cases" },
  { id: "plan", label: "Experiment plan" },
];

const rubric = [
  {
    item: "Classical baseline + deep model",
    where: "Compare methods",
    status: cnnOn ? "done" : "partial",
    note: cnnOn ? "both scored on the same test split" : "HOG + SVM done, ResNet-18 not run",
  },
  { item: "Train / val / test split", where: "Datasets & splits", status: "done", note: "grouped by near-duplicates, 70 / 15 / 15" },
  { item: "Accuracy, top-5, F1, confusion matrix", where: "Compare methods", status: "partial", note: "top-5 and mAP do not apply to 2 classes" },
  {
    item: "Convergence curves",
    where: "Curves & tuning",
    status: cnnOn ? "done" : "partial",
    note: cnnOn ? "CNN loss and accuracy per epoch, SVM data-size curve" : "SVM data-size curve done, CNN epochs pending",
  },
  {
    item: "Hyperparameter sensitivity",
    where: "Curves & tuning",
    status: cnnOn ? "done" : "partial",
    note: cnnOn ? "SVM kernel, C, HOG settings, CNN learning rate" : "SVM done, CNN learning rate pending",
  },
  {
    item: "Quantitative comparison table",
    where: "Compare methods",
    status: cnnOn ? "done" : "partial",
    note: cnnOn ? "two methods, best hyperparameters" : "one method so far",
  },
  {
    item: "Qualitative visuals (success / failure)",
    where: "Failure cases",
    status: lab.examples.length ? "done" : "partial",
    note: "example photos from the owner's own test images",
  },
  {
    item: "Ablation table (deep model)",
    where: "Ablation",
    status: cnnOn && lab.ablation.length ? "done" : "pending",
    note: cnnOn ? "one component changed at a time" : "needs the CNN first",
  },
  { item: "Failure case analysis + hypotheses", where: "Failure cases", status: "partial", note: "some hypotheses tested, crop test pending" },
];

const statusClass = { done: "tag-have", partial: "tag-partial", pending: "tag-need" };

const blurbs = {
  hog_svm: "Hand-built HOG features with a linear or radial basis function (RBF) SVM. This is a fast, readable baseline for the deep model.",
  cnn: "ResNet-18 starts with pretrained weights, then is fine-tuned on the same split with image augmentation.",
};

const exampleLabels = {
  both_wrong: "Both models wrong",
  hog_only_wrong: "HOG wrong, CNN right",
  cnn_only_wrong: "CNN wrong, HOG right",
  both_right: "Both right",
  hog_wrong: "HOG wrong",
  hog_right: "HOG right",
};

const ablationPlaceholders = [
  { variant: "no_augmentation", change: "remove crop / flip / color jitter" },
  { variant: "no_color_jitter", change: "keep crop + flip only" },
  { variant: "frozen_backbone", change: "train the final layer only" },
  { variant: "from_scratch", change: "random init instead of ImageNet weights" },
  { variant: "smaller_input", change: "112 px input instead of 224 px" },
  { variant: "no_class_weights", change: "plain cross-entropy, no class weights" },
];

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
      {series.map((s) => (
        <g key={s.label}>
          <polyline
            fill="none"
            stroke={s.color}
            strokeWidth="2.5"
            points={s.points.map(([x, y]) => `${sx(x)},${sy(y)}`).join(" ")}
          />
          {s.points.map(([x, y], i) => (
            <circle key={i} cx={sx(x)} cy={sy(y)} r="3.5" fill={s.color} />
          ))}
        </g>
      ))}
      <text x={(L + W - R) / 2} y={H - 6} textAnchor="middle" fill="#d8c3a4" fontSize="12">
        {xLabel}
      </text>
      <text transform={`translate(14 ${(T + H - B) / 2}) rotate(-90)`} textAnchor="middle" fill="#d8c3a4" fontSize="12">
        {yLabel}
      </text>
    </svg>
  );
}

function Legend({ series }) {
  return (
    <p className="tiny" style={{ display: "flex", gap: "1rem", flexWrap: "wrap", margin: "0.5rem 0 0" }}>
      {series.map((s) => (
        <span key={s.label} style={{ color: s.color }}>
          ● {s.label}
        </span>
      ))}
    </p>
  );
}

function EmptyPlot({ xLabel, yLabel }) {
  return (
    <svg viewBox="0 0 400 200" className="plot" role="img" aria-label={`${yLabel} vs ${xLabel} placeholder`}>
      <rect x="0" y="0" width="400" height="200" rx="16" fill="rgba(8,3,2,0.35)" />
      <line x1="56" y1="164" x2="380" y2="164" stroke="rgba(255,214,160,0.45)" strokeWidth="2" />
      <line x1="56" y1="16" x2="56" y2="164" stroke="rgba(255,214,160,0.45)" strokeWidth="2" />
      <text x="218" y="190" textAnchor="middle" fill="#d8c3a4" fontSize="13">
        {xLabel}
      </text>
      <text x="16" y="92" textAnchor="middle" fill="#d8c3a4" fontSize="13" transform="rotate(-90 16 92)">
        {yLabel}
      </text>
      <text x="200" y="100" textAnchor="middle" fill="rgba(247,235,214,0.55)" fontSize="15">
        CNN not run yet
      </text>
    </svg>
  );
}

function ConfusionTable({ matrix }) {
  return (
    <table className="table">
      <thead>
        <tr>
          <th />
          {CLASS_KEYS.map((c) => (
            <th key={c}>pred: {CLASS_NAME[c]}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {CLASS_KEYS.map((truth, i) => {
          const rowTotal = matrix[i].reduce((a, b) => a + b, 0);
          return (
            <tr key={truth}>
              <th style={{ fontWeight: 500 }}>true: {CLASS_NAME[truth]}</th>
              {matrix[i].map((v, j) => (
                <td
                  key={CLASS_KEYS[j]}
                  style={{
                    fontSize: "1.3rem",
                    textAlign: "center",
                    background: `rgba(224, 179, 106, ${rowTotal ? (0.12 + 0.6 * (v / rowTotal)).toFixed(2) : 0.1})`,
                  }}
                >
                  {v}
                </td>
              ))}
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}

const rate = (matrix, row) => {
  const total = matrix[row][0] + matrix[row][1];
  const wrong = matrix[row][1 - row];
  return { wrong, total };
};

export default function Lab() {
  const [experiment, setExperiment] = useState("phase2");
  const [tab, setTab] = useState("compare");

  const hogFrogs = rate(hog.test.confusion, 0);
  const hogShrimp = rate(hog.test.confusion, 1);
  const cnnFrogs = cnnOn ? rate(cnn.test.confusion, 0) : null;
  const cnnShrimp = cnnOn ? rate(cnn.test.confusion, 1) : null;

  const sources = ["personal", "inaturalist", "roboflow"];
  const bySource = sources.map((src) => {
    const rows = lab.comparison.filter((p) => p.source === src);
    return {
      src,
      n: rows.length,
      hogWrong: rows.filter((p) => !p.hogCorrect).length,
      cnnWrong: cnnOn ? rows.filter((p) => !p.cnnCorrect).length : null,
    };
  });
  const errorRows = lab.comparison.filter((p) => !p.hogCorrect || (cnnOn && !p.cnnCorrect));

  const comparisonNote = cnnOn
    ? (() => {
        const d = cnn.test.macroF1 - hog.test.macroF1;
        const overlap =
          cnn.test.accuracyCI95[0] <= hog.test.accuracyCI95[1] && hog.test.accuracyCI95[0] <= cnn.test.accuracyCI95[1];
        const fixed = lab.comparison.filter((p) => !p.hogCorrect && p.cnnCorrect).length;
        const broke = lab.comparison.filter((p) => p.hogCorrect && !p.cnnCorrect).length;
        return `On test, the CNN's macro F1 is ${signed(d)} versus HOG + SVM. Photo by photo, the CNN got ${fixed} photos right that HOG got wrong, and ${broke} wrong that HOG got right. ${
          overlap
            ? `The two accuracy confidence intervals still overlap, so with ${cnn.test.nImages} test images the size of the gap is uncertain.`
            : "The two accuracy confidence intervals do not overlap."
        }`;
      })()
    : "The CNN has not run yet, so there is nothing to compare against.";

  const sweepSeries = (kernel) =>
    hogTune.sweep.filter((s) => s.kernel === kernel && s.standardize && !s.balanced);
  const logC = (c) => Math.log10(c);
  const cTicks = [0.01, 0.1, 1, 10, 100].map((c) => ({ x: logC(c), label: String(c) }));
  const curve = hogTune.learningCurve;
  const lastCurve = curve[curve.length - 1];
  const bal = hogTune.balancedCheck;

  const hist = cnnTune?.history ?? [];
  const lossMax = hist.length
    ? Math.max(0.5, Math.ceil(Math.max(...hist.map((h) => Math.max(h.train_loss, h.val_loss))) * 5) / 5)
    : 1;
  const epochTicks = hist.map((h) => ({ x: h.epoch, label: String(h.epoch) }));
  const lrSweep = cnnTune?.lrSweep ?? [];
  const lrLogs = lrSweep.map((r) => Math.log10(r.lr));

  const ablationClear = lab.ablation.filter((a) => a.deltaValF1 <= -0.1 && a.deltaTestF1 <= -0.1);
  const ablationUnclear = lab.ablation.filter((a) => !(a.deltaValF1 <= -0.1 && a.deltaTestF1 <= -0.1));

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">CS 559 lab</div>
        <h2>Comparing image classification methods</h2>
        <p>
          The page compares Histogram of Oriented Gradients (HOG) with a support
          vector machine (SVM) to a convolutional neural network (CNN). Results
          come from the saved files in <code>ml/results/</code>. Phase 1
          classifies full images as frog or shrimp. Phase 2 classifies padded
          animal crops across multiple classes. The tasks use different data
          splits, so compare results within each phase.
        </p>

        <div className="tabs" style={{ marginBottom: "0.85rem" }}>
          <button
            type="button"
            className={`chip ${experiment === "phase2" ? "active" : ""}`}
            onClick={() => setExperiment("phase2")}
          >
            Phase 2 · multiclass crops
          </button>
          <button
            type="button"
            className={`chip ${experiment === "phase1" ? "active" : ""}`}
            onClick={() => setExperiment("phase1")}
          >
            Phase 1 · frog vs shrimp (history)
          </button>
        </div>

        {experiment === "phase2" ? (
          <DetectLab />
        ) : (
          <>
        <div className="notice">
          Phase 1 includes African dwarf frogs and Neocaridina shrimp. Its test
          set has {hog.test.nImages} images, and the validation set is smaller.
          Small score differences may be due to the limited sample. These scores
          are separate from Phase 2 crop metrics.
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
                <p>{blurbs.hog_svm}</p>
                <div className="stat">
                  <span className="tiny muted">test accuracy (95% CI)</span>
                  <b>
                    {pct(hog.test.accuracy)} <span className="tiny muted">{ciText(hog)}</span>
                  </b>
                </div>
              </article>
              <article className="card">
                <div className="kicker">{cnn.kind}</div>
                <h3>{cnn.name}</h3>
                <p>{blurbs.cnn}</p>
                <div className="stat">
                  <span className="tiny muted">{cnnOn ? "test accuracy (95% CI)" : "status"}</span>
                  <b>
                    {cnnOn ? pct(cnn.test.accuracy) : cnn.status}{" "}
                    {cnnOn && <span className="tiny muted">{ciText(cnn)}</span>}
                  </b>
                </div>
              </article>
              <article className="card">
                <div className="kicker">held-out test</div>
                <h3>{lab.dataset.total} photos total</h3>
                <p>
                  Test has {hog.test.nImages} images, scored once per model. Hyperparameters and the best epoch were
                  chosen using the validation set.
                </p>
              </article>
            </div>

            <section className="section card">
              <div className="kicker">quantitative comparison · test split · best hyperparameters</div>
              <table className="table">
                <thead>
                  <tr>
                    <th>Method</th>
                    <th>Task</th>
                    <th>Accuracy</th>
                    <th>Top-5</th>
                    <th>Macro F1</th>
                    <th>mAP</th>
                    <th>Val macro F1</th>
                  </tr>
                </thead>
                <tbody>
                  {[hog, cnn].map((m) => (
                    <tr key={m.id}>
                      <td>{m.name}</td>
                      <td>frog vs shrimp</td>
                      <td>{m.test ? pct(m.test.accuracy) : "n/a"}</td>
                      <td>n/a</td>
                      <td>{m.test ? num(m.test.macroF1) : "n/a"}</td>
                      <td>n/a</td>
                      <td>{m.val ? num(m.val.macroF1) : "n/a"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="tiny muted">
                {comparisonNote} Top-5 is trivially 100% with two classes, and mAP needs boxes, so both are marked n/a.
                Validation F1 is shown because the model and settings were picked on it, so it is optimistic.
              </p>
            </section>

            <section className="section grid two">
              <article className="card">
                <div className="kicker">confusion matrix · HOG + SVM · test</div>
                <h3>Where the baseline errs</h3>
                <ConfusionTable matrix={hog.test.confusion} />
                <p className="tiny muted">
                  {hogFrogs.wrong} of {hogFrogs.total} test frogs were called shrimp, and {hogShrimp.wrong} of{" "}
                  {hogShrimp.total} test shrimp were called frogs.
                </p>
              </article>
              <article className="card">
                <div className="kicker">confusion matrix · ResNet-18 · test</div>
                <h3>Where the CNN errs</h3>
                {cnnOn ? (
                  <>
                    <ConfusionTable matrix={cnn.test.confusion} />
                    <p className="tiny muted">
                      {cnnFrogs.wrong} of {cnnFrogs.total} test frogs were called shrimp, and {cnnShrimp.wrong} of{" "}
                      {cnnShrimp.total} test shrimp were called frogs. Shading is per true class.
                    </p>
                  </>
                ) : (
                  <p className="tiny muted">Appears once the CNN has been trained and evaluated.</p>
                )}
              </article>
            </section>

            <section className="section card">
              <div className="kicker">rubric checklist</div>
              <h3>What the guide asks for</h3>
              <ul className="checklist">
                {rubric.map((r) => (
                  <li key={r.item}>
                    <span className={`chip quiet ${statusClass[r.status]}`}>{r.status}</span> {r.item}
                    <span className="tiny muted">
                      {" "}· {r.where} · {r.note}
                    </span>
                  </li>
                ))}
              </ul>
            </section>
          </>
        )}

        {tab === "curves" && (
          <>
            <section className="section grid two">
              <article className="card">
                <div className="kicker">convergence · ResNet-18</div>
                <h3>Loss vs epochs</h3>
                {cnnOn ? (
                  <>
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
                    <Legend
                      series={[
                        { label: "train", color: "#e0b36a" },
                        { label: "validation", color: "#d08a78" },
                      ]}
                    />
                    <p className="tiny muted">
                      Best epoch by validation macro F1: {cnnTune.bestEpoch} of {hist.length} (learning rate{" "}
                      {cnn.config.lr}). A validation loss that stops falling while training loss keeps dropping is
                      overfitting.
                    </p>
                  </>
                ) : (
                  <EmptyPlot xLabel="epochs" yLabel="loss" />
                )}
              </article>
              <article className="card">
                <div className="kicker">convergence · ResNet-18</div>
                <h3>Accuracy vs epochs</h3>
                {cnnOn ? (
                  <>
                    <LineChart
                      xLabel="epoch"
                      yLabel="accuracy"
                      xDomain={[1, hist.length]}
                      xTicks={epochTicks}
                      series={[
                        { label: "train", color: "#e0b36a", points: hist.map((h) => [h.epoch, h.train_accuracy]) },
                        { label: "validation", color: "#d08a78", points: hist.map((h) => [h.epoch, h.val_accuracy]) },
                      ]}
                    />
                    <Legend
                      series={[
                        { label: "train", color: "#e0b36a" },
                        { label: "validation", color: "#d08a78" },
                      ]}
                    />
                    <p className="tiny muted">
                      The validation curve is jumpy because the validation set is only {valCount} images: one photo
                      is about {(100 / valCount).toFixed(1)} points of accuracy.
                    </p>
                  </>
                ) : (
                  <EmptyPlot xLabel="epochs" yLabel="accuracy" />
                )}
              </article>
            </section>

            <section className="section grid two">
              <article className="card">
                <div className="kicker">hyperparameter sensitivity · ResNet-18</div>
                <h3>Validation macro F1 vs learning rate</h3>
                {cnnOn ? (
                  <>
                    <LineChart
                      xLabel="learning rate (log scale)"
                      yLabel="best val macro F1"
                      xDomain={[Math.min(...lrLogs) - 0.2, Math.max(...lrLogs) + 0.2]}
                      xTicks={lrSweep.map((r) => ({ x: Math.log10(r.lr), label: String(r.lr) }))}
                      series={[
                        { label: "val macro F1", color: "#e0b36a", points: lrSweep.map((r) => [Math.log10(r.lr), r.valMacroF1]) },
                      ]}
                    />
                    <p className="tiny muted">
                      Each point is one full 10-epoch run at its best epoch. Selected learning rate:{" "}
                      {lrSweep.find((r) => r.selected)?.lr}. One seed per setting.
                    </p>
                  </>
                ) : (
                  <EmptyPlot xLabel="learning rate (log scale)" yLabel="val macro F1" />
                )}
              </article>
              <article className="card">
                <div className="kicker">hyperparameter sensitivity · SVM</div>
                <h3>Validation macro F1 vs C</h3>
                <LineChart
                  xLabel="SVM C (log scale)"
                  yLabel="val macro F1"
                  xDomain={[-2, 2]}
                  xTicks={cTicks}
                  series={[
                    { label: "linear", color: "#e0b36a", points: sweepSeries("linear").map((s) => [logC(s.C), s.macro_f1]) },
                    { label: "rbf", color: "#d08a78", points: sweepSeries("rbf").map((s) => [logC(s.C), s.macro_f1]) },
                  ]}
                />
                <Legend
                  series={[
                    { label: "linear", color: "#e0b36a" },
                    { label: "rbf", color: "#d08a78" },
                  ]}
                />
                <p className="tiny muted">
                  Standardized features, unweighted classes. Class-balanced weights were swept too: best validation macro
                  F1 was {num(bal.unbalanced.macroF1)} unweighted and {num(bal.balanced.macroF1)} weighted.
                </p>
              </article>
            </section>

            <section className="section grid two">
              <article className="card">
                <div className="kicker">convergence analogue · HOG + SVM</div>
                <h3>Learning curve: score vs training images</h3>
                <LineChart
                  xLabel="training images"
                  yLabel="score"
                  xDomain={[0, lastCurve.n_train * 1.08]}
                  xTicks={curve.map((c) => ({ x: c.n_train, label: String(c.n_train) }))}
                  series={[
                    { label: "val macro F1", color: "#e0b36a", points: curve.map((c) => [c.n_train, c.val_macro_f1_mean]) },
                    { label: "train accuracy", color: "#7d9a68", points: curve.map((c) => [c.n_train, c.train_accuracy_mean]) },
                  ]}
                />
                <Legend
                  series={[
                    { label: "val macro F1", color: "#e0b36a" },
                    { label: "train accuracy", color: "#7d9a68" },
                  ]}
                />
                <p className="tiny muted">
                  Training accuracy sits near {pct(lastCurve.train_accuracy_mean)} while validation F1 is{" "}
                  {num(lastCurve.val_macro_f1_mean)}. That gap is overfitting. An SVM has no epochs, so more data is
                  the closest thing to a convergence curve.
                </p>
              </article>
              <article className="card">
                <div className="kicker">HOG sensitivity</div>
                <h3>Cell size and orientation bins</h3>
                <LineChart
                  xLabel="setting (cell px, then orientation bins)"
                  yLabel="val macro F1"
                  xDomain={[0, hogTune.cellSize.length + hogTune.orientations.length - 1]}
                  xTicks={[
                    ...hogTune.cellSize.map((c, i) => ({ x: i, label: `${c.pixels_per_cell}px` })),
                    ...hogTune.orientations.map((o, i) => ({ x: hogTune.cellSize.length + i, label: `${o.orientations}b` })),
                  ]}
                  series={[
                    { label: "cell size", color: "#e0b36a", points: hogTune.cellSize.map((c, i) => [i, c.macro_f1]) },
                    {
                      label: "orientations",
                      color: "#d08a78",
                      points: hogTune.orientations.map((o, i) => [hogTune.cellSize.length + i, o.macro_f1]),
                    },
                  ]}
                />
                <Legend
                  series={[
                    { label: "cell size (px)", color: "#e0b36a" },
                    { label: "orientation bins (b)", color: "#d08a78" },
                  ]}
                />
                <p className="tiny muted">
                  One knob at a time, using the selected SVM. The final model keeps the default 8px cells and 9 bins.
                </p>
              </article>
            </section>
          </>
        )}

        {tab === "ablation" && (
          <section className="section card">
            <div className="kicker">ablation study · ResNet-18</div>
            <h3>Remove or replace one component at a time</h3>
            <p>
              Every row changes one thing relative to the full model, at the same learning rate and epochs. One seed per
              row. Test scores are shown for the table only. Nothing was chosen using them.
            </p>
            <table className="table">
              <thead>
                <tr>
                  <th>Variant</th>
                  <th>Change from full model</th>
                  <th>Val F1</th>
                  <th>Δ val F1</th>
                  <th>Test acc</th>
                  <th>Test F1</th>
                  <th>Δ test F1</th>
                </tr>
              </thead>
              <tbody>
                {cnnOn && (
                  <tr>
                    <td>
                      <b>full model</b>
                    </td>
                    <td>pretrained, augmentation, class weights, 224 px</td>
                    <td>{num(cnn.val.macroF1)}</td>
                    <td>n/a</td>
                    <td>{pct(cnn.test.accuracy)}</td>
                    <td>{num(cnn.test.macroF1)}</td>
                    <td>n/a</td>
                  </tr>
                )}
                {(lab.ablation.length ? lab.ablation : ablationPlaceholders).map((row) => (
                  <tr key={row.variant}>
                    <td>{row.variant.replaceAll("_", " ")}</td>
                    <td>{row.change}</td>
                    <td>{num(row.valMacroF1)}</td>
                    <td>{signed(row.deltaValF1)}</td>
                    <td>{pct(row.testAccuracy)}</td>
                    <td>{num(row.testMacroF1)}</td>
                    <td>{signed(row.deltaTestF1)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {lab.ablation.length > 0 && (
              <p className="tiny muted">
                Clear drops on both validation and test (0.10 F1 or more):{" "}
                {ablationClear.length ? ablationClear.map((a) => a.variant.replaceAll("_", " ")).join(", ") : "none"}.
                {ablationUnclear.length > 0 && (
                  <> Not clearly different from the full model: {ablationUnclear.map((a) => a.variant.replaceAll("_", " ")).join(", ")}.</>
                )}{" "}
                These are single runs on small sets, so differences of a few hundredths are within noise. Only large,
                consistent drops are evidence that a component helps.
              </p>
            )}
          </section>
        )}

        {tab === "data" && (
          <>
            <section className="card">
              <div className="kicker">class coverage</div>
              <table className="table">
                <thead>
                  <tr>
                    <th>Class</th>
                    <th>Personal</th>
                    <th>iNaturalist</th>
                    <th>Roboflow</th>
                    <th>Total</th>
                    <th>Boxes</th>
                  </tr>
                </thead>
                <tbody>
                  {lab.dataset.classes.map((c) => (
                    <tr key={c.key}>
                      <td>{c.name}</td>
                      <td className="tag-have">{c.sources.personal ?? 0}</td>
                      <td>{c.sources.inaturalist ?? 0}</td>
                      <td>{c.sources.roboflow ?? 0}</td>
                      <td>{c.train + c.val + c.test}</td>
                      <td className="tiny muted">none yet (classification only)</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="tiny muted">
                Phase 1 uses only the photos in <code>data/images/</code>. Labels come from filenames, and the frog and
                shrimp photos are confirmed as African dwarf frogs and Neocaridina skittles. Only the personal photos are
                the project owner&apos;s own.
              </p>
            </section>

            <section className="section card">
              <div className="kicker">train / validation / test split</div>
              <h3>Per-class image counts</h3>
              <table className="table">
                <thead>
                  <tr>
                    <th>Class</th>
                    <th>Train</th>
                    <th>Validation</th>
                    <th>Test</th>
                  </tr>
                </thead>
                <tbody>
                  {lab.dataset.classes.map((c) => (
                    <tr key={c.key}>
                      <td>{c.name}</td>
                      <td>{c.train}</td>
                      <td>{c.val}</td>
                      <td>{c.test}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="tiny muted">
                {lab.dataset.groups} groups from {lab.dataset.total} photos. Near-duplicates (average hash within{" "}
                {lab.dataset.nearDupHamming} bits, or identical files) stay in one split, so a copy of a training photo
                never lands in test. Largest group: {lab.dataset.largestGroup} photos. The split targets{" "}
                {Math.round(lab.dataset.targetFractions.train * 100)} / {Math.round(lab.dataset.targetFractions.val * 100)} /{" "}
                {Math.round(lab.dataset.targetFractions.test * 100)}, seed {lab.seed}. Both models use the same split.
              </p>
            </section>
          </>
        )}

        {tab === "errors" && (
          <>
            <div className="grid three">
              <article className="card">
                <div className="kicker">error rate by photo source · test</div>
                <h3>Personal vs public</h3>
                <table className="table">
                  <thead>
                    <tr>
                      <th>Source</th>
                      <th>Photos</th>
                      <th>HOG wrong</th>
                      {cnnOn && <th>CNN wrong</th>}
                    </tr>
                  </thead>
                  <tbody>
                    {bySource.map((b) => (
                      <tr key={b.src}>
                        <td>{b.src}</td>
                        <td>{b.n}</td>
                        <td>{b.hogWrong}</td>
                        {cnnOn && <td>{b.cnnWrong}</td>}
                      </tr>
                    ))}
                  </tbody>
                </table>
                <p className="tiny muted">Hypothesis (to test): public photos differ in framing and resolution from personal ones.</p>
              </article>
              <article className="card">
                <div className="kicker">hypothesis 1 · class imbalance</div>
                <h3>Tested</h3>
                <p className="tiny">
                  Training has about twice as many shrimp as frogs. For HOG + SVM, class-balanced weights moved the best
                  validation macro F1 from {num(bal.unbalanced.macroF1)} to {num(bal.balanced.macroF1)}.{" "}
                  {hogFrogs.wrong} of {hogFrogs.total} test frogs were still called shrimp
                  {cnnOn ? `, versus ${cnnFrogs.wrong} of ${cnnFrogs.total} for the CNN (which trained with class weights)` : ""}.
                </p>
              </article>
              <article className="card">
                <div className="kicker">hypothesis 2 · background clutter</div>
                <h3>Still to test</h3>
                <p className="tiny">
                  <b>Hypothesis:</b> busy tank backgrounds mislead the models. {hogShrimp.wrong} of {hogShrimp.total} test shrimp
                  were called frogs by HOG
                  {cnnOn ? `, and ${cnnShrimp.wrong} of ${cnnShrimp.total} by the CNN` : ""}. Test: crop to the animal using
                  hand-drawn boxes (labeling tool in <code>/label</code>) and compare.
                </p>
              </article>
            </div>

            <section className="section card">
              <div className="kicker">qualitative visuals · test photos from the owner&apos;s own set</div>
              <h3>Where each method succeeds or fails</h3>
              <div className="example-grid">
                {lab.examples.map((ex) => (
                  <figure key={ex.file}>
                    <div className="example-thumb">
                      <img src={`${import.meta.env.BASE_URL}${ex.file}`} alt={ex.filename} loading="lazy" />
                    </div>
                    <figcaption className="tiny">
                      <b>{exampleLabels[ex.category]}</b>
                      <br />
                      true: {CLASS_NAME[ex.true]}
                      <br />
                      HOG: {CLASS_NAME[ex.hogPred]}
                      {ex.cnnPred && (
                        <>
                          <br />
                          CNN: {CLASS_NAME[ex.cnnPred]}
                        </>
                      )}
                    </figcaption>
                  </figure>
                ))}
              </div>
              <p className="tiny muted">
                Only photos from the owner&apos;s own set are shown. Public photos stay out of the site to avoid
                republishing them. A larger gallery is in <code>ml/figures/</code>.
              </p>
            </section>

            <section className="section card">
              <div className="kicker">misclassified test photos</div>
              <h3>Every test photo either model got wrong</h3>
              <table className="table">
                <thead>
                  <tr>
                    <th>File</th>
                    <th>Source</th>
                    <th>True</th>
                    <th>HOG + SVM</th>
                    {cnnOn && <th>ResNet-18</th>}
                  </tr>
                </thead>
                <tbody>
                  {errorRows.map((p) => (
                    <tr key={p.filename}>
                      <td>{p.filename}</td>
                      <td>{p.source}</td>
                      <td>{CLASS_NAME[p.true]}</td>
                      <td className={p.hogCorrect ? "tag-have" : "tag-need"}>
                        {mark(p.hogCorrect)} {CLASS_NAME[p.hogPred]}
                      </td>
                      {cnnOn && (
                        <td className={p.cnnCorrect ? "tag-have" : "tag-need"}>
                          {mark(p.cnnCorrect)} {CLASS_NAME[p.cnnPred]}
                        </td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="tiny muted">
                {errorRows.length} of {lab.comparison.length} test photos.
              </p>
            </section>
          </>
        )}

        {tab === "plan" && (
          <div className="grid three steps">
            <article className="card">
              <h3>Done: both models</h3>
              <p>
                HOG + SVM test macro F1 {num(hog.test.macroF1)}
                {cnnOn ? `, ResNet-18 ${num(cnn.test.macroF1)}` : ", ResNet-18 not run yet"}. Same split, same test photos,
                everything chosen on validation.
              </p>
            </article>
            <article className="card">
              <h3>Done later: boxes and crops</h3>
              <p>
                Multiclass padded crops and classical vs deep crop baselines are now under Phase&nbsp;2 (separate
                experiment view).
              </p>
            </article>
            <article className="card">
              <h3>Still open</h3>
              <p>
                Full-frame detector, Scan gallery scoring on verified held-out photos, and care-guide redirects from real
                boxes are tracked in <code>TODO.md</code>.
              </p>
            </article>
          </div>
        )}
          </>
        )}

        <div className="row left" style={{ marginTop: "1.4rem" }}>
          <Link className="btn" to="/scan">
            Open the scan demo
          </Link>
          <Link className="btn ghost" to="/about">
            Project framing
          </Link>
        </div>
      </div>
    </main>
  );
}
