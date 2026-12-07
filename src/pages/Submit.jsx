import { useEffect, useMemo, useState } from "react";
import { renderMarkdown } from "../components/Markdown.jsx";

const BASE = `${import.meta.env.BASE_URL}submission`;

const TABS = [
  { id: "overview", label: "Overview" },
  { id: "package", label: "Package checklist" },
  { id: "report", label: "Full report" },
  { id: "presentation", label: "Presentation" },
  { id: "figures", label: "Figures / data" },
  { id: "code", label: "Source code" },
  { id: "contributions", label: "Contributions" },
  { id: "instructions", label: "Assignment text" },
];

const FIGURES = [
  "cnn_ablation.png",
  "cnn_curves.png",
  "confusion_cnn_test.png",
  "confusion_hog_svm_test.png",
  "failures_comparison.png",
  "tuning_hog_svm.png",
];

const CODE_FILES = [
  "prepare_detection_dataset.py",
  "train_detect_hog_svm.py",
  "train_detect_cnn.py",
  "export_detect_onnx.py",
  "prepare_dataset.py",
  "train_hog_svm.py",
  "evaluate.py",
  "train_cnn.py",
  "evaluate_cnn.py",
  "export_site.py",
  "common.py",
  "cnn_common.py",
];

const RESULT_FILES = [
  "detect_cnn_train.json",
  "detect_hog_train.json",
  "test_metrics.json",
  "train_summary.json",
  "detect_summary.json",
  "labResults.json",
];

const PACKAGE_ITEMS = [
  { name: "Source code", path: "code/", note: "ML scripts + GitHub repo for the full React site" },
  { name: "Written report", path: "report/tannins_ieee.md", note: "IEEE draft (paste into course template → PDF)" },
  { name: "Presentation", path: "presentation/Tannins_CS559_presentation.pptx", note: "8 slides with figures" },
  { name: "Data / results", path: "results/ + figures/", note: "Metrics JSON + Lab figures (full image sets via repo / Drive if needed)" },
  { name: "Statement of contributions", path: "statement_of_contributions.md", note: "Fill names and %" },
];

function useText(url) {
  const [text, setText] = useState("");
  const [err, setErr] = useState("");
  useEffect(() => {
    let cancelled = false;
    setText("");
    setErr("");
    fetch(url)
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.text();
      })
      .then((t) => {
        if (!cancelled) setText(t);
      })
      .catch((e) => {
        if (!cancelled) setErr(String(e.message || e));
      });
    return () => {
      cancelled = true;
    };
  }, [url]);
  return { text, err };
}

function FileLink({ href, children }) {
  return (
    <a className="btn ghost submit-file" href={href} target="_blank" rel="noreferrer">
      {children}
    </a>
  );
}

export default function Submit() {
  const [tab, setTab] = useState("overview");
  const [codeFile, setCodeFile] = useState(CODE_FILES[0]);
  const [resultFile, setResultFile] = useState(RESULT_FILES[0]);

  const report = useText(`${BASE}/report/tannins_ieee.md`);
  const contrib = useText(`${BASE}/statement_of_contributions.md`);
  const instructions = useText(`${BASE}/class_project_instructions.md`);
  const slidesMd = useText(`${BASE}/presentation/slides.md`);
  const code = useText(`${BASE}/code/${codeFile}`);
  const resultJson = useText(`${BASE}/results/${resultFile}`);

  const packageRows = useMemo(
    () =>
      PACKAGE_ITEMS.map((item) => (
        <tr key={item.name}>
          <td>{item.name}</td>
          <td>
            <code>{item.path}</code>
          </td>
          <td className="tiny muted">{item.note}</td>
        </tr>
      )),
    []
  );

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">CS 559 · submission package</div>
        <div className="split-head">
          <h2>Full package on the live site.</h2>
          <span className="chip quiet">untruncated · HA-style tabs</span>
        </div>
        <p>
          Same idea as your HA1–HA3 <code>index.html</code> packages: the grader can open this page and
          read the <strong>entire</strong> report, figures, metrics, presentation, contributions, and source
          without a truncated zip view. The rest of Tannins (Scan, guides, Lab, Label) stays as-is.
        </p>

        <div className="tabs submit-tabs" role="tablist" aria-label="Submission sections">
          {TABS.map((t) => (
            <button
              key={t.id}
              type="button"
              className={`chip ${tab === t.id ? "active" : ""}`}
              onClick={() => setTab(t.id)}
            >
              {t.label}
            </button>
          ))}
        </div>

        {tab === "overview" && (
          <section className="card submit-panel">
            <div className="kicker">overview</div>
            <div className="submit-stats">
              <div className="submit-stat">
                <b>5</b>
                <span>required deliverable types</span>
              </div>
              <div className="submit-stat">
                <b>8</b>
                <span>presentation slides</span>
              </div>
              <div className="submit-stat">
                <b>11</b>
                <span>multi-class species IDs</span>
              </div>
              <div className="submit-stat">
                <b>0.87</b>
                <span>crop ResNet test acc</span>
              </div>
            </div>
            <p>
              Official required set: <strong>source code</strong>, <strong>written report</strong>,{" "}
              <strong>slide presentation</strong>, <strong>data</strong>, and{" "}
              <strong>statement of contributions</strong>. Results JSON and Lab figures are shipped here as
              experimental <em>data artifacts</em>; full photo sets stay in the GitHub repo (and local
              gitignored labels) with a link if Canvas size caps bite.
            </p>
            <p className="tiny muted">
              Zip mirror: <code>Tannins_submission.zip</code> in the repo. Live site is the reviewable
              index.
            </p>
            <div className="row left" style={{ marginTop: "0.8rem", flexWrap: "wrap", gap: "0.5rem" }}>
              <FileLink href={`${BASE}/presentation/Tannins_CS559_presentation.pptx`}>Download PPTX</FileLink>
              <FileLink href={`${BASE}/report/tannins_ieee.md`}>Report markdown</FileLink>
              <FileLink href={`${BASE}/report/tannins_ieee.tex`}>Report TeX</FileLink>
              <FileLink href="https://github.com/lwetherhold/Tannins">GitHub repo</FileLink>
            </div>
          </section>
        )}

        {tab === "package" && (
          <section className="card submit-panel">
            <div className="kicker">checklist · maps to course instructions</div>
            <div className="table-wrap">
              <table className="submit-table">
                <thead>
                  <tr>
                    <th>Required</th>
                    <th>In this package</th>
                    <th>Notes</th>
                  </tr>
                </thead>
                <tbody>{packageRows}</tbody>
              </table>
            </div>
            <p className="tiny muted" style={{ marginTop: "0.8rem" }}>
              IEEE <code>format.zip</code> / <code>docs/ieee_format/</code> is the course template only —
              not a graded deliverable. Use it locally to produce the final PDF/DOCX.
            </p>
          </section>
        )}

        {tab === "report" && (
          <section className="card submit-panel">
            <div className="kicker">full report · untruncated</div>
            {report.err ? (
              <p className="notice">{report.err}</p>
            ) : (
              <div className="submit-prose">{renderMarkdown(report.text || "Loading…")}</div>
            )}
          </section>
        )}

        {tab === "presentation" && (
          <section className="card submit-panel">
            <div className="kicker">presentation</div>
            <p>
              <FileLink href={`${BASE}/presentation/Tannins_CS559_presentation.pptx`}>
                Download Tannins_CS559_presentation.pptx
              </FileLink>
            </p>
            <div className="kicker" style={{ marginTop: "1rem" }}>
              slide outline (full text)
            </div>
            {slidesMd.err ? (
              <p className="notice">{slidesMd.err}</p>
            ) : (
              <div className="submit-prose">{renderMarkdown(slidesMd.text || "Loading…")}</div>
            )}
          </section>
        )}

        {tab === "figures" && (
          <section className="card submit-panel">
            <div className="kicker">figures (Lab + experiments)</div>
            <div className="submit-gallery">
              {FIGURES.map((name) => (
                <figure key={name} className="submit-fig">
                  <a href={`${BASE}/figures/${name}`} target="_blank" rel="noreferrer">
                    <img src={`${BASE}/figures/${name}`} alt={name} loading="lazy" />
                  </a>
                  <figcaption>{name}</figcaption>
                </figure>
              ))}
            </div>
            <div className="kicker" style={{ marginTop: "1.2rem" }}>
              metrics JSON (full files)
            </div>
            <div className="tabs" style={{ marginBottom: "0.6rem" }}>
              {RESULT_FILES.map((f) => (
                <button
                  key={f}
                  type="button"
                  className={`chip quiet ${resultFile === f ? "active" : ""}`}
                  onClick={() => setResultFile(f)}
                >
                  {f}
                </button>
              ))}
            </div>
            {resultJson.err ? (
              <p className="notice">{resultJson.err}</p>
            ) : (
              <pre className="submit-code">{resultJson.text || "Loading…"}</pre>
            )}
          </section>
        )}

        {tab === "code" && (
          <section className="card submit-panel">
            <div className="kicker">source · ML pipeline scripts</div>
            <p className="tiny muted">
              Full React app lives in the GitHub repo. These are the experiment scripts included in the
              package (complete file text below).
            </p>
            <div className="tabs" style={{ marginBottom: "0.6rem" }}>
              {CODE_FILES.map((f) => (
                <button
                  key={f}
                  type="button"
                  className={`chip quiet ${codeFile === f ? "active" : ""}`}
                  onClick={() => setCodeFile(f)}
                >
                  {f}
                </button>
              ))}
            </div>
            {code.err ? (
              <p className="notice">{code.err}</p>
            ) : (
              <pre className="submit-code">{code.text || "Loading…"}</pre>
            )}
          </section>
        )}

        {tab === "contributions" && (
          <section className="card submit-panel">
            <div className="kicker">statement of contributions · full text</div>
            {contrib.err ? (
              <p className="notice">{contrib.err}</p>
            ) : (
              <div className="submit-prose">{renderMarkdown(contrib.text || "Loading…")}</div>
            )}
          </section>
        )}

        {tab === "instructions" && (
          <section className="card submit-panel">
            <div className="kicker">course assignment text</div>
            {instructions.err ? (
              <p className="notice">{instructions.err}</p>
            ) : (
              <div className="submit-prose">{renderMarkdown(instructions.text || "Loading…")}</div>
            )}
          </section>
        )}
      </div>
    </main>
  );
}
