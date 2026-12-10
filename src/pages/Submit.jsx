import { useEffect, useMemo, useState } from "react";
import { renderMarkdown } from "../components/Markdown.jsx";

const BASE = `${import.meta.env.BASE_URL}submission`;
const SHOWCASE = `${import.meta.env.BASE_URL}label-showcase`;

const TABS = [
  { id: "overview", label: "Overview" },
  { id: "package", label: "Package checklist" },
  { id: "dataset", label: "Dataset + boxes" },
  { id: "report", label: "Full report" },
  { id: "presentation", label: "Presentation" },
  { id: "figures", label: "Figures / data" },
  { id: "code", label: "Source code" },
  { id: "contributions", label: "Contributions" },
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
  "audit_aquaai_fresh_water_near_dups.py",
  "audit_aquariumai_near_dups.py",
  "cnn_common.py",
  "common.py",
  "diagnose_scan_pilot.py",
  "evaluate_cnn.py",
  "evaluate_scan_gallery.py",
  "evaluate.py",
  "export_detect_onnx.py",
  "export_detect_site.py",
  "export_label_crops.py",
  "export_onnx.py",
  "export_site.py",
  "export_yolo_detect.py",
  "export_yolo_onnx.py",
  "fetch_aquaai_fresh_water.py",
  "fetch_aquariumai.py",
  "fetch_ikan_hias.py",
  "ingest_aquaai_fresh_water.py",
  "ingest_aquariumai.py",
  "ingest_ikan_hias.py",
  "ingest_partner.py",
  "isolate_pt_onnx_disagreement.py",
  "make_data.py",
  "plot_detect_cnn_examples.py",
  "prepare_detection_dataset.py",
  "verify_detection_crops.py",
  "train_detect_hog_svm.py",
  "train_detect_cnn.py",
  "prepare_dataset.py",
  "train_hog_svm.py",
  "train_cnn.py",
  "run_cnn_experiments.py",
  "smoke_yolo_onnx.py",
  "train_yolo_detect.py",
  "visualize.py",
];

const RESULT_FILES = [
  "detect_cnn_train.json",
  "detect_hog_train.json",
  "test_metrics.json",
  "train_summary.json",
  "detect_summary.json",
  "labResults.json",
];

const LIVE_SITE = "https://lwetherhold.github.io/Tannins/";
const LIVE_SUBMIT = "https://lwetherhold.github.io/Tannins/#/submit";

const PACKAGE_ITEMS = [
  { name: "Live site / HTML entry", path: "index.html + live URL", note: "Full project package is available on this page" },
  { name: "Source code", path: "code/", note: "ML scripts + GitHub repo for the full React site" },
  { name: "Written report", path: "generated_report/tannins_ieee.docx (+ .pdf / .tex / .md)", note: "IEEE two-column Word + PDF from IEEEtran" },
  { name: "Presentation", path: "generated_presentation/Tannins_CS559_presentation.pptx", note: "Blackwater cover plus six timed sections" },
  {
    name: "Data / results",
    path: "results/ + figures/ + Dataset tab",
    note: "Metrics JSON, Lab figures, and all labeled frames with boxes",
  },
  { name: "Statement of contributions", path: "statement_of_contributions.md", note: "Team roles and contribution shares" },
  { name: "Project check-in", path: "docs/project_checkin1/response1.txt", note: "Full supplied text, unchanged" },
];

const PAGE_SIZE = 24;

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

function BoxedThumb({ src, boxes, caption, labelLookup }) {
  return (
    <figure className="submit-fig submit-boxed">
      <div className="submit-boxed-frame">
        <img src={src} alt={caption} loading="lazy" />
        {(boxes || []).map((b, i) => (
          <span
            key={i}
            className="submit-box"
            style={{
              left: `${b.x * 100}%`,
              top: `${b.y * 100}%`,
              width: `${b.w * 100}%`,
              height: `${b.h * 100}%`,
            }}
            title={labelLookup?.(b.label) || b.label}
          >
            <em>{labelLookup?.(b.label) || b.label}</em>
          </span>
        ))}
      </div>
      <figcaption>
        {caption}
        {boxes?.length ? ` · ${boxes.length} box${boxes.length === 1 ? "" : "es"}` : ""}
      </figcaption>
    </figure>
  );
}

function DatasetGallery() {
  const [manifest, setManifest] = useState(null);
  const [err, setErr] = useState("");
  const [filter, setFilter] = useState("all");
  const [page, setPage] = useState(0);

  useEffect(() => {
    let cancelled = false;
    fetch(`${SHOWCASE}/manifest.json`)
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((data) => {
        if (!cancelled) setManifest(data);
      })
      .catch((e) => {
        if (!cancelled) setErr(String(e.message || e));
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const labelLookup = useMemo(() => {
    const map = {};
    for (const c of manifest?.classes?.classes || []) map[c.id] = c.name || c.id;
    return (id) => map[id] || id;
  }, [manifest]);

  const frames = useMemo(() => {
    if (!manifest) return [];
    const anns = manifest.annotations || {};
    // Only labeled frames with boxes (HA-style: annotated set, not unlabeled raw).
    const seen = new Set();
    const out = [];
    for (const img of manifest.images || []) {
      if (seen.has(img.id)) continue;
      const boxes = anns[img.id]?.boxes || [];
      if (!boxes.length) continue;
      seen.add(img.id);
      out.push({ ...img, boxes });
    }
    return out;
  }, [manifest]);

  const filtered = useMemo(() => {
    if (filter === "all") return frames;
    return frames.filter((f) => f.source === filter);
  }, [frames, filter]);

  const pageCount = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const safePage = Math.min(page, pageCount - 1);
  const slice = filtered.slice(safePage * PAGE_SIZE, safePage * PAGE_SIZE + PAGE_SIZE);

  if (err) return <p className="notice">{err}</p>;
  if (!manifest) return <p className="muted">Loading labeled frames…</p>;

  return (
    <>
      <p>
        This gallery shows <strong>{frames.length}</strong> labeled frames with
        bounding boxes from the owner and partner sets. It includes annotated
        frames; unlabeled raw images are not part of this gallery.
      </p>
      <p className="tiny muted">
        Images come from <code>public/label-showcase/</code>, and box
        coordinates come from its manifest. The full annotation JSON is also
        in <code>submission/dataset/</code>.
      </p>
      <div className="tabs" style={{ marginBottom: "0.6rem" }}>
        {[
          { id: "all", label: `All (${frames.length})` },
          {
            id: "images",
            label: `Owner (${frames.filter((f) => f.source === "images").length})`,
          },
          {
            id: "partner_raw",
            label: `Partner (${frames.filter((f) => f.source === "partner_raw").length})`,
          },
        ].map((t) => (
          <button
            key={t.id}
            type="button"
            className={`chip quiet ${filter === t.id ? "active" : ""}`}
            onClick={() => {
              setFilter(t.id);
              setPage(0);
            }}
          >
            {t.label}
          </button>
        ))}
      </div>
      <div className="submit-gallery">
        {slice.map((img) => (
          <BoxedThumb
            key={img.id}
            src={`${SHOWCASE}/${img.id}`}
            boxes={img.boxes}
            caption={img.filename}
            labelLookup={labelLookup}
          />
        ))}
      </div>
      <div className="row left" style={{ gap: "0.5rem", flexWrap: "wrap", marginTop: "0.6rem" }}>
        <button
          type="button"
          className="chip"
          disabled={safePage <= 0}
          onClick={() => setPage((p) => Math.max(0, p - 1))}
        >
          Prev
        </button>
        <span className="tiny muted">
          Page {safePage + 1} / {pageCount} · showing {slice.length} of {filtered.length}
        </span>
        <button
          type="button"
          className="chip"
          disabled={safePage >= pageCount - 1}
          onClick={() => setPage((p) => Math.min(pageCount - 1, p + 1))}
        >
          Next
        </button>
        <FileLink href={`${BASE}/dataset/annotations.json`}>annotations.json</FileLink>
        <FileLink href={`${SHOWCASE}/manifest.json`}>full showcase manifest</FileLink>
      </div>
    </>
  );
}

export default function Submit() {
  const [tab, setTab] = useState("overview");
  const [codeFile, setCodeFile] = useState(CODE_FILES[0]);
  const [resultFile, setResultFile] = useState(RESULT_FILES[0]);

  const report = useText(`${BASE}/generated_report/tannins_ieee.md`);
  const contrib = useText(`${BASE}/statement_of_contributions.md`);
  const slidesMd = useText(`${BASE}/generated_presentation/slides.md`);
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
          <h2>Project materials</h2>
          <span className="chip quiet">Full files and results</span>
        </div>
        <p>
          Open the tabs to read the report, figures, metrics, presentation,
          contribution statement, labeled dataset, and source files. The page
          includes the full materials rather than a shortened preview.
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
                <b>7</b>
                <span>presentation slides</span>
              </div>
              <div className="submit-stat">
                <b>415</b>
                <span>labeled frames with boxes</span>
              </div>
              <div className="submit-stat">
                <b>0.829</b>
                <span>crop ResNet test acc</span>
              </div>
            </div>
            <p>
              Official required set: <strong>source code</strong>, <strong>written report</strong>,{" "}
              <strong>slide presentation</strong>, <strong>data</strong>, and{" "}
              <strong>statement of contributions</strong>. Results JSON, Lab figures, and the labeled
              photo set with boxes are the data artifacts (full unlabeled raw dumps are not shipped).
            </p>
            <p className="tiny muted">
              Package entry HTML (also in the zip):{" "}
              <a href={`${BASE}/index.html`} target="_blank" rel="noreferrer">
                submission/index.html
              </a>
              {" · "}
              <a href={LIVE_SITE} target="_blank" rel="noreferrer">
                {LIVE_SITE}
              </a>
              {" · "}
              <a href={LIVE_SUBMIT} target="_blank" rel="noreferrer">
                Submit tabs
              </a>
            </p>
            <div className="row left" style={{ marginTop: "0.8rem", flexWrap: "wrap", gap: "0.5rem" }}>
              <FileLink href={`${BASE}/generated_presentation/Tannins_CS559_presentation.pptx`}>Download PPTX</FileLink>
              <FileLink href={`${BASE}/tannins_submission.zip`}>Download full submission ZIP</FileLink>
              <FileLink href={`${BASE}/generated_report/tannins_ieee.docx`}>Report Word (2-col)</FileLink>
              <FileLink href={`${BASE}/generated_report/tannins_ieee.pdf`}>Report PDF</FileLink>
              <FileLink href={`${BASE}/generated_report/tannins_ieee.tex`}>Report TeX</FileLink>
              <FileLink href={`${BASE}/generated_report/tannins_ieee.md`}>Report markdown</FileLink>
              <FileLink href={`${BASE}/index.html`}>Package index.html</FileLink>
              <FileLink href={`${BASE}/checkin/project_checkin_response.txt`}>Project check-in text</FileLink>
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
              IEEE templates are in <code>docs/ieee_format/format/</code> and
              are not a graded deliverable. Use <code>IEEEtran/bare_conf.tex</code>{" "}
              or <code>trans_jour.docx</code> to produce the final PDF or DOCX.
            </p>
          </section>
        )}

        {tab === "dataset" && (
          <section className="card submit-panel">
            <div className="kicker">dataset · labeled frames with boxes</div>
            <DatasetGallery />
          </section>
        )}

        {tab === "report" && (
          <section className="card submit-panel">
            <div className="kicker">full report · untruncated</div>
            <p className="tiny muted" style={{ marginBottom: "0.8rem" }}>
              Official IEEE two-column look:{" "}
              <a href={`${BASE}/generated_report/tannins_ieee.docx`} target="_blank" rel="noreferrer">
                Word
              </a>
              {" · "}
              <a href={`${BASE}/generated_report/tannins_ieee.pdf`} target="_blank" rel="noreferrer">
                PDF
              </a>
              {" · "}
              <a href={`${BASE}/generated_report/tannins_ieee.tex`} target="_blank" rel="noreferrer">
                LaTeX
              </a>
              . The report lists all three team members.
            </p>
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
              <FileLink href={`${BASE}/generated_presentation/Tannins_CS559_presentation.pptx`}>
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

      </div>
    </main>
  );
}
