import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { resolveDetection } from "../data/content.js";
import { classifyImage, warmupCnn } from "../lib/cnnInfer.js";
import scanEval from "../data/scanEvalResults.json";

const GALLERY_BASE = `${import.meta.env.BASE_URL}scan-gallery`;

const SET_LABELS = {
  held_out: "Held-out",
  external_pilot: "External pilot",
  challenge: "Challenge",
  demo_reference: "Demo / reference",
};

const OVERLAP_LABELS = {
  verified_held_out: "not used in training",
  training_seen: "seen in training",
  unknown: "overlap not checked",
};

function isPersonal(item) {
  return item.group === "personal";
}

function isPublicBucket(item) {
  return !isPersonal(item);
}

function publicKind(item) {
  if (item.set === "external_pilot" || item.group === "external_pilot") return "pilot";
  if (item.set === "challenge" || item.group === "challenge") return "challenge";
  return "demo";
}

function groupBadge(item) {
  if (item.group === "personal" && item.subgroup === "random") return "Random";
  if (item.group === "personal") return "Critters";
  const kind = publicKind(item);
  if (kind === "pilot") return "Pilot";
  if (kind === "challenge") return "Challenge";
  return "Demo";
}

function statusWord(status) {
  if (status === "ok" || status === "partial" || status === "unfilled") return status;
  return status || "unfilled";
}

function pct(n) {
  if (n == null || Number.isNaN(Number(n))) return "-";
  return `${Math.round(Number(n) * 100)}%`;
}

function hasExpectedLabel(item) {
  return Boolean(item.expectedClassifierId || item.expectedSlug);
}

function matchesAnimal(item, animalFilter) {
  if (animalFilter === "all") return true;
  if (animalFilter === "personal_tank") return !hasExpectedLabel(item);
  if (animalFilter === "supported") return Boolean(item.supported);
  if (animalFilter === "unsupported") return !item.supported;
  return (item.expectedClassifierId || item.expectedSlug || "") === animalFilter;
}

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
  const [galleryMeta, setGalleryMeta] = useState(null);
  const [galleryLoading, setGalleryLoading] = useState(true);
  const [topFilter, setTopFilter] = useState("all");
  const [personalFilter, setPersonalFilter] = useState("all");
  const [publicFilter, setPublicFilter] = useState("all");
  const [animalFilter, setAnimalFilter] = useState("all");
  const [sourceFilter, setSourceFilter] = useState("all");
  const [overlapFilter, setOverlapFilter] = useState("all");

  const active = liveDets?.[0];
  const selected = useMemo(() => gallery.find((g) => g.id === galleryId) || null, [gallery, galleryId]);

  const scopedGallery = useMemo(() => {
    return gallery.filter((g) => {
      if (topFilter === "personal" && !isPersonal(g)) return false;
      if (topFilter === "public" && !isPublicBucket(g)) return false;
      if (topFilter === "personal" && personalFilter !== "all") {
        if ((g.subgroup || "critters") !== personalFilter) return false;
      }
      if (topFilter === "public" && publicFilter !== "all") {
        if (publicKind(g) !== publicFilter) return false;
      }
      return true;
    });
  }, [gallery, topFilter, personalFilter, publicFilter]);

  const animalScopedGallery = useMemo(
    () => scopedGallery.filter((g) => matchesAnimal(g, animalFilter)),
    [scopedGallery, animalFilter],
  );

  const sourceScopedGallery = useMemo(
    () =>
      animalScopedGallery.filter((g) => sourceFilter === "all" || (g.source || "") === sourceFilter),
    [animalScopedGallery, sourceFilter],
  );

  const filteredGallery = useMemo(
    () =>
      sourceScopedGallery.filter(
        (g) => overlapFilter === "all" || (g.overlapStatus || "unknown") === overlapFilter,
      ),
    [sourceScopedGallery, overlapFilter],
  );

  useEffect(() => {
    warmupCnn();
  }, []);

  useEffect(() => {
    let cancelled = false;
    setGalleryLoading(true);
    fetch(`${GALLERY_BASE}/manifest.json`)
      .then((r) => {
        if (!r.ok) throw new Error(`gallery HTTP ${r.status}`);
        return r.json();
      })
      .then((data) => {
        if (cancelled) return;
        setGallery(Array.isArray(data.images) ? data.images : []);
        setGalleryMeta(data);
        setGalleryLoading(false);
      })
      .catch(() => {
        if (cancelled) return;
        setGallery([]);
        setGalleryMeta(null);
        setGalleryLoading(false);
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
    setStatus("Scoring photo tiles…");
    try {
      const source = uploadFile || `${GALLERY_BASE}/${galleryId}`;
      const pred = await classifyImage(source);
      setStatus("");
      const det = resolveDetection({
        slug: pred.slug,
        conf: pred.confidence,
        live: true,
      });
      det.probs = pred.probs;
      det.top = pred.top;
      det.classId = pred.classId;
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
    const personal = gallery.filter(isPersonal);
    const pub = gallery.filter(isPublicBucket);
    const countOverlap = (list, status) =>
      list.filter((g) => (g.overlapStatus || "unknown") === status).length;
    return {
      all: gallery.length,
      personal: personal.length,
      public: pub.length,
      critters: personal.filter((g) => (g.subgroup || "critters") === "critters").length,
      random: personal.filter((g) => g.subgroup === "random").length,
      pilot: pub.filter((g) => publicKind(g) === "pilot").length,
      challenge: pub.filter((g) => publicKind(g) === "challenge").length,
      demo: pub.filter((g) => publicKind(g) === "demo").length,
      scopeAll: scopedGallery.length,
      trainingSeen: countOverlap(sourceScopedGallery, "training_seen"),
      heldOut: countOverlap(sourceScopedGallery, "verified_held_out"),
      unknownOverlap: countOverlap(sourceScopedGallery, "unknown"),
      personalTank: scopedGallery.filter((g) => !hasExpectedLabel(g)).length,
      supported: scopedGallery.filter((g) => g.supported).length,
      unsupported: scopedGallery.filter((g) => !g.supported).length,
    };
  }, [gallery, scopedGallery, sourceScopedGallery]);

  const pilotPerClass = scanEval?.sets?.external_pilot?.perClass || {};
  const pilotSet = scanEval?.sets?.external_pilot || {};

  const animalOptions = useMemo(() => {
    const labels = galleryMeta?.labels || {};
    const countsById = {};
    for (const g of scopedGallery) {
      const id = g.expectedClassifierId || g.expectedSlug;
      if (!id) continue;
      countsById[id] = (countsById[id] || 0) + 1;
    }
    return Object.keys(countsById)
      .sort((a, b) => (labels[a] || a).localeCompare(labels[b] || b))
      .map((id) => ({ id, label: `${labels[id] || id} (${countsById[id]})` }));
  }, [galleryMeta, scopedGallery]);

  const sourceOptions = useMemo(() => {
    const countsBySource = {};
    for (const g of animalScopedGallery) {
      const s = g.source || "unknown";
      countsBySource[s] = (countsBySource[s] || 0) + 1;
    }
    return Object.keys(countsBySource)
      .sort()
      .map((s) => ({ id: s, label: `${s} (${countsBySource[s]})` }));
  }, [animalScopedGallery]);

  function applyTopFilter(next) {
    setTopFilter(next);
    if (next !== "personal") setPersonalFilter("all");
    if (next !== "public") setPublicFilter("all");
    if (next === "personal") {
      setAnimalFilter("personal_tank");
      setSourceFilter("all");
      setOverlapFilter("all");
    } else if (animalFilter === "personal_tank") {
      setAnimalFilter("all");
    }
  }

  const expectedMatch = useMemo(() => {
    if (!selected || !active) return null;
    if (!selected.expectedClassifierId && !selected.expectedSlug) return null;
    const predId = active.classId;
    const predSlug = active.animal?.slug;
    const idOk = selected.expectedClassifierId ? selected.expectedClassifierId === predId : null;
    const slugOk = selected.expectedSlug ? selected.expectedSlug === predSlug : null;
    const ok = idOk === true || (idOk == null && slugOk === true);
    const wrong = idOk === false || (idOk == null && slugOk === false);
    return { ok, wrong, idOk, slugOk };
  }, [selected, active]);

  const pilotCoverage = galleryMeta?.externalPilotCoverage || scanEval?.externalPilot?.coverage || {};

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
          in your browser without a server. It scores a few square crops of the photo, not a
          real detector box, so one clear animal works best. For how HOG (Histogram of Oriented
          Gradients, a classical edge/shape feature) stacks up against the CNN, see the{" "}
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
                </div>
                {uploadUrl && (
                  <p className="caption">
                    {selected?.displayName || (galleryId ? galleryId.split("/").pop() : "Your upload")}
                    {liveDets
                      ? ` · predicted ${active?.animal?.commonName || "result"} ${Math.round((active?.conf || 0) * 100)}%`
                      : ""}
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
                <div className="kicker">photo guess</div>
                <div className="det-list">
                  <div className="det-item active">
                    <b>{active.animal.commonName}</b>
                    <div className="tiny muted">
                      {Math.round(active.conf * 100)}% confidence · {active.animal.scientificName}
                    </div>
                    <div className="tiny muted" style={{ marginTop: "0.35rem" }}>
                      Guess from photo crops. There is no real bounding box yet.
                    </div>
                  </div>
                </div>
                {selected && (
                  <div className="notice" style={{ marginTop: "0.85rem" }}>
                    <div className="tiny muted">Selected gallery label</div>
                    <b>{selected.displayName}</b>
                    <div className="tiny muted">
                      {SET_LABELS[selected.set] || selected.set || "gallery"}
                      {" · "}
                      {OVERLAP_LABELS[selected.overlapStatus] || selected.overlapStatus || "overlap unknown"}
                      {selected.expectedClassifierId || selected.expectedSlug
                        ? ` · expected ${selected.expectedClassifierId || selected.expectedSlug}`
                        : " · no expected class yet"}
                    </div>
                    {expectedMatch && (
                      <div className="tiny" style={{ marginTop: "0.35rem" }}>
                        {expectedMatch.ok && "Matches the expected label."}
                        {expectedMatch.wrong && "Does not match the expected label."}
                        {!selected.scorable && " Not used in the formal pilot score."}
                      </div>
                    )}
                    {!selected.supported && (
                      <div className="tiny" style={{ marginTop: "0.35rem" }}>
                        Outside the species this Scan model was trained on.
                      </div>
                    )}
                  </div>
                )}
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
                  <Link className="btn ghost" style={{ marginTop: "1rem", width: "100%" }} to="/microfauna">
                    See the microfauna list
                  </Link>
                )}
              </>
            ) : (
              <>
                <div className="kicker">quick steps</div>
                <p className="tiny muted">
                  1. Upload a photo or pick one below (one clear animal works best).
                  <br />
                  2. Hit Run (the CNN scores a few square crops of the photo).
                  <br />
                  3. Open the care guide for that guess.
                </p>
                {selected && (
                  <div className="notice" style={{ marginTop: "0.75rem" }}>
                    <b>{selected.displayName}</b>
                    <div className="tiny muted">
                      {SET_LABELS[selected.set] || selected.set} ·{" "}
                      {OVERLAP_LABELS[selected.overlapStatus] || "overlap unknown"}
                    </div>
                  </div>
                )}
              </>
            )}
            <button
              type="button"
              className="btn ghost"
              style={{ marginTop: "1rem", width: "100%" }}
              onClick={pickRandomGallery}
              disabled={galleryLoading || !filteredGallery.length}
            >
              Random gallery photo
            </button>
          </aside>
        </div>

        <section className="card" style={{ marginTop: "1rem" }}>
          <details>
            <summary className="kicker" style={{ cursor: "pointer" }}>
              Evaluation coverage
            </summary>
            <h3 style={{ margin: "0.7rem 0 0.35rem" }}>Pilot checklist</h3>
            <p className="tiny muted">
              Outside photos with known labels, kept out of training, used only to spot-check Scan.
              Lab crop scores are a different test.
            </p>
            {pilotSet.status === "evaluated" && (
              <p className="tiny muted">
                Latest pilot score: {pilotSet.nImages} photos, {pct(pilotSet.accuracy)} correct overall.
                Macro-F1 {pilotSet.macroF1} is the average of each species' F1 (balance score). Rare or
                missed species pull that number down. Only single-animal photos with a clear expected
                label count.
              </p>
            )}
            <p className="tiny muted">
              Status is about how full the photo set is: <b>ok</b> = about 3-5 photos, <b>partial</b> =
              fewer than that, <b>unfilled</b> = none yet. Correct and F1 are from the scored pilot run.
            </p>
            <table className="table">
              <thead>
                <tr>
                  <th>Species</th>
                  <th>Pilot photos</th>
                  <th>Target</th>
                  <th>Status</th>
                  <th>Correct in pilot</th>
                  <th>F1</th>
                </tr>
              </thead>
              <tbody>
                {(galleryMeta?.supportedClasses || Object.keys(pilotCoverage)).map((id) => {
                  const row = pilotCoverage[id] || {};
                  const scores = pilotPerClass[id] || {};
                  const support = scores.support ?? 0;
                  const recall = scores.recall;
                  const correct =
                    support > 0 && recall != null ? `${Math.round(Number(recall) * support)} / ${support}` : "-";
                  return (
                    <tr key={id}>
                      <td>{galleryMeta?.labels?.[id] || id}</td>
                      <td>{row.downloaded ?? 0}</td>
                      <td>{row.target || "3-5"}</td>
                      <td>{statusWord(row.status)}</td>
                      <td>{correct}</td>
                      <td>{support > 0 ? scores.f1 ?? "-" : "-"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </details>
        </section>

        <section className="card scan-gallery-panel">
          <div className="split-head">
            <div>
              <div className="kicker">test gallery</div>
              <h3 style={{ margin: "0.2rem 0 0" }}>Pick a photo</h3>
            </div>
            <span className="chip quiet">{counts.trainingSeen} seen in training here</span>
          </div>
          <p className="tiny muted" style={{ marginTop: 0 }}>
            Personal is your tank dump (Critters / Random). Public is web photos: Demo care-guide
            stills, Pilot (labeled outside tests), and Challenge (hard or unsupported shots). "Seen in
            training" means an overlap check matched that photo (by image fingerprint or filename) to
            something already in the training set. The model was not trained on only those 5; those are
            just the gallery photos that look like training images. Most personal photos are still "not
            checked yet." Challenge on a personal photo only means hard/non-target test case, not
            training use.
          </p>

          <div className="tabs" style={{ marginBottom: "0.55rem", flexWrap: "wrap" }}>
            {[
              { id: "all", label: `All (${counts.all})` },
              { id: "personal", label: `Personal (${counts.personal})` },
              { id: "public", label: `Public (${counts.public})` },
            ].map((t) => (
              <button
                key={t.id}
                type="button"
                className={`chip quiet ${topFilter === t.id ? "active" : ""}`}
                onClick={() => applyTopFilter(t.id)}
              >
                {t.label}
              </button>
            ))}
          </div>

          {topFilter === "personal" && (
            <div className="tabs" style={{ marginBottom: "0.7rem", flexWrap: "wrap" }}>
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

          {topFilter === "public" && (
            <div className="tabs" style={{ marginBottom: "0.7rem", flexWrap: "wrap" }}>
              {[
                { id: "all", label: `All public (${counts.public})` },
                { id: "pilot", label: `Pilot (${counts.pilot})` },
                { id: "challenge", label: `Challenge (${counts.challenge})` },
                { id: "demo", label: `Demo (${counts.demo})` },
              ].map((t) => (
                <button
                  key={t.id}
                  type="button"
                  className={`chip quiet ${publicFilter === t.id ? "active" : ""}`}
                  onClick={() => setPublicFilter(t.id)}
                >
                  {t.label}
                </button>
              ))}
            </div>
          )}

          <div className="scan-filters">
            <label className="scan-filter-label">
              Animal
              <select
                className="scan-select"
                value={animalFilter}
                onChange={(e) => {
                  setAnimalFilter(e.target.value);
                  setSourceFilter("all");
                  setOverlapFilter("all");
                }}
              >
                <option value="all">All ({counts.scopeAll})</option>
                <option value="personal_tank">Personal tank photo ({counts.personalTank})</option>
                <option value="supported">Supported only ({counts.supported})</option>
                <option value="unsupported">Unsupported / non-target ({counts.unsupported})</option>
                {animalOptions.map((o) => (
                  <option key={o.id} value={o.id}>
                    {o.label}
                  </option>
                ))}
              </select>
            </label>
            <label className="scan-filter-label">
              Source
              <select
                className="scan-select"
                value={sourceFilter}
                onChange={(e) => {
                  setSourceFilter(e.target.value);
                  setOverlapFilter("all");
                }}
              >
                <option value="all">All sources ({animalScopedGallery.length})</option>
                {sourceOptions.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.label}
                  </option>
                ))}
              </select>
            </label>
            <label className="scan-filter-label">
              Training overlap
              <select
                className="scan-select"
                value={overlapFilter}
                onChange={(e) => setOverlapFilter(e.target.value)}
              >
                <option value="all">All ({sourceScopedGallery.length})</option>
                <option value="training_seen">Seen in training ({counts.trainingSeen})</option>
                <option value="verified_held_out">Not used in training ({counts.heldOut})</option>
                <option value="unknown">Not checked yet ({counts.unknownOverlap})</option>
              </select>
            </label>
          </div>

          {galleryLoading ? (
            <div className="scan-gallery-empty">
              <div className="spinner" style={{ margin: "0 auto 0.6rem" }} />
              <p className="tiny muted">Loading gallery…</p>
            </div>
          ) : filteredGallery.length === 0 ? (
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
                  <img
                    src={`${GALLERY_BASE}/${item.id}`}
                    alt={item.displayName || item.caption || item.id}
                    loading="lazy"
                  />
                  <span>
                    <b>{groupBadge(item)}</b>
                    <em>{item.displayName || item.caption || item.id.split("/").pop()}</em>
                    {item.overlapStatus === "training_seen" && (
                      <span className="overlap-tag">seen in training</span>
                    )}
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
