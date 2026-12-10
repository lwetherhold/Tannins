import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { resolveDetection } from "../data/content.js";
import { classifyImage, warmupCnn } from "../lib/cnnInfer.js";
import { detectImage, warmupYolo } from "../lib/yoloInfer.js";
import scanEval from "../data/scanEvalResults.json";

const GALLERY_BASE = `${import.meta.env.BASE_URL}scan-gallery`;
const COMPARISON_PAGE_SIZE = 25;
const FEATURED_COMPARISON_IDS = new Set([
  // Personal photos identified by filename.
  "personal/critters/IMG_0466.jpg",
  "personal/critters/IMG_0667.jpg",
  "personal/critters/IMG_0686.jpg",
  "personal/critters/IMG_0983.jpg",
  "personal/critters/IMG_1014.jpg",
  "personal/critters/IMG_1025.jpg",
  "personal/critters/IMG_1190.jpg",
  "personal/critters/IMG_1409.jpg",
  "personal/critters/IMG_1443.jpg",
  "personal/critters/IMG_1452.jpg",
  "personal/critters/IMG_1460.jpg",
  "personal/critters/IMG_1467.jpg",
  // Guide photos attached without IDs.
  "public/guide_african-dwarf-frog__adf-hero.jpg",
  "public/guide_betta__betta-splendens-bubble-nest.jpg",
  "public/guide_betta__betta-splendens-hero.jpg",
  "public/guide_betta__betta-splendens-male.jpg",
  "public/guide_celestial-pearl-danio__cpd-planted.jpg",
  "public/guide_chili-rasbora__chili-rasbora-planted.jpg",
  "public/guide_danio__danio-rerio-aquarium.jpg",
  "public/guide_danio__danio-rerio-lab-school.jpg",
  "public/guide_endler-guppy__endler-cologne-zoo.jpg",
  "public/guide_endler-guppy__endler-female.jpg",
  "public/guide_golden-tetra__golden-tetra-hero.jpg",
  "public/guide_golden-tetra__golden-tetra-wild.jpg",
  "public/guide_guppy__guppy-female.jpg",
  "public/guide_guppy__guppy-reticulata-hero.jpg",
  "public/guide_home__community-tank.jpg",
  // Page 6 and 7 examples identified by their current predictions.
  "public/guide_kuhli-loach__kuhli-aquarium.jpg",
  "public/guide_kuhli-loach__kuhli-hero.jpg",
  "public/guide_kuhli-loach__kuhli-pregnant.jpg",
  "public/guide_molly__molly-poecilia-sphenops-hero.jpg",
  "public/guide_molly__molly-poecilia-sphenops.jpg",
  "public/guide_neocaridina__neocaridina-eggs.jpg",
  "public/guide_neocaridina__neocaridina-hero.jpg",
  "public/guide_neon-tetra__neon-tetra-hero.jpg",
  "public/guide_neon-tetra__neon-tetra-side.jpg",
  "public/guide_panda-cory__panda-cory-gravel.jpg",
  "public/guide_platy__platy-maculatus-females.jpg",
  "external_pilot/african_dwarf_frog/african_dwarf_frog__03.jpg",
  "external_pilot/african_dwarf_frog/african_dwarf_frog__04.jpg",
  "external_pilot/betta/betta__02.jpg",
  "external_pilot/endler_guppy/endler_guppy__02.jpg",
  "external_pilot/endler_guppy/endler_guppy__03.jpg",
  "external_pilot/golden_tetra/golden_tetra__01.jpg",
  "external_pilot/guppy/guppy__01.jpg",
  "external_pilot/guppy/guppy__02.jpg",
  "external_pilot/guppy/guppy__03.jpg",
  "external_pilot/guppy/guppy__04.jpg",
  "external_pilot/kuhli_loach/kuhli_loach__02.jpg",
  "external_pilot/kuhli_loach/kuhli_loach__03.jpg",
  "external_pilot/neocaridina/neocaridina__01.jpg",
  "external_pilot/neocaridina/neocaridina__02.jpg",
  "external_pilot/neocaridina/neocaridina__03.jpg",
  "external_pilot/neon_tetra/neon_tetra__01.jpg",
  "external_pilot/neon_tetra/neon_tetra__03.jpg",
  "external_pilot/platy/platy__01.jpg",
  "external_pilot/platy/platy__03.jpg",
  "external_pilot/zebra_danio/zebra_danio__02.jpg",
  "challenge/busy_planted_tank.jpg",
]);

const SET_LABELS = {
  held_out: "Held-out",
  external_pilot: "External pilot",
  challenge: "Challenge",
  demo_reference: "Demo / reference",
};

function isPersonal(item) {
  return item.group === "personal";
}

function isComparisonFeatured(item) {
  return FEATURED_COMPARISON_IDS.has(item.id);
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
  const previewPanelRef = useRef(null);
  const [phase, setPhase] = useState("ready");
  const [uploadUrl, setUploadUrl] = useState("");
  const [uploadFile, setUploadFile] = useState(null);
  const [galleryId, setGalleryId] = useState("");
  const [hot, setHot] = useState(false);
  const [liveDets, setLiveDets] = useState(null);
  const [activeIdx, setActiveIdx] = useState(0);
  const [engine, setEngine] = useState("");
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
  const [comparisonOpen, setComparisonOpen] = useState(false);
  const [comparisonPage, setComparisonPage] = useState(1);
  const [comparisonFocus, setComparisonFocus] = useState("all");
  const [comparisonModelFilter, setComparisonModelFilter] = useState("all");
  const [comparisonResults, setComparisonResults] = useState({});
  const comparisonStartedIdsRef = useRef(new Set());

  const active = liveDets?.[activeIdx] || liveDets?.[0] || null;
  const selected = useMemo(() => gallery.find((g) => g.id === galleryId) || null, [gallery, galleryId]);
  const comparisonFocusItems = useMemo(
    () => gallery.filter((item) => {
      if (comparisonFocus === "featured") return isComparisonFeatured(item);
      if (comparisonFocus === "random") return isPersonal(item) && item.subgroup === "random";
      return true;
    }),
    [gallery, comparisonFocus],
  );
  const comparisonPageCount = Math.max(1, Math.ceil(comparisonFocusItems.length / COMPARISON_PAGE_SIZE));
  const comparisonPageItems = useMemo(
    () => comparisonFocusItems.slice(
      (comparisonPage - 1) * COMPARISON_PAGE_SIZE,
      comparisonPage * COMPARISON_PAGE_SIZE,
    ),
    [comparisonFocusItems, comparisonPage],
  );
  const comparisonVisiblePageItems = comparisonPageItems.filter((item) => {
    if (comparisonModelFilter === "all") return true;
    const result = comparisonResults[item.id];
    if (!result) return false;
    return comparisonModelFilter === "CNN" ? result.model === "CNN fallback" : result.model === "YOLO";
  });
  const comparisonPagePending = comparisonPageItems.some((item) => !comparisonResults[item.id]);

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

  const filteredGallery = useMemo(
    () => animalScopedGallery.filter((g) => sourceFilter === "all" || (g.source || "") === sourceFilter),
    [animalScopedGallery, sourceFilter],
  );

  function fileLabel(item) {
    return item.source_name || item.caption || item.id.split("/").pop();
  }

  function thumbSubtitle(item) {
    if (isPersonal(item) && !hasExpectedLabel(item)) {
      return item.displayName || "Personal tank photo";
    }
    return item.displayName || item.caption || fileLabel(item);
  }

  function expectedTruth(item) {
    const expectedId = item.expectedClassifierId;
    if (expectedId) return galleryMeta?.labels?.[expectedId] || expectedId;
    if (item.expectedSlug) {
      const id = Object.keys(galleryMeta?.slugs || {}).find((key) => galleryMeta.slugs[key] === item.expectedSlug);
      return id ? galleryMeta?.labels?.[id] || id : item.expectedSlug;
    }
    return null;
  }

  useEffect(() => {
    warmupYolo().then((ok) => {
      if (!ok) warmupCnn();
    });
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

  useEffect(() => {
    if (!comparisonOpen || galleryLoading || !comparisonPageItems.length) return;
    const pageItems = comparisonPageItems.filter((item) => !comparisonStartedIdsRef.current.has(item.id));
    if (!pageItems.length) return;
    pageItems.forEach((item) => comparisonStartedIdsRef.current.add(item.id));

    async function compareGallery() {
      for (const item of pageItems) {
        const source = `${GALLERY_BASE}/${item.id}`;
        let result;
        try {
          let detections = null;
          let model = "YOLO";
          try {
            const yolo = await detectImage(source);
            if (yolo.detections?.length) {
              detections = yolo.detections
                .slice()
                .sort((a, b) => b.conf - a.conf)
                .map((d) => {
                  const resolved = resolveDetection({ slug: d.slug, conf: d.conf, live: true });
                  resolved.classId = d.classId;
                  resolved.box = d.box;
                  resolved.label = d.label;
                  return resolved;
                });
            } else {
              model = "CNN fallback";
            }
          } catch {
            model = "CNN fallback";
          }

          if (!detections) {
            const pred = await classifyImage(source);
            const det = resolveDetection({ slug: pred.slug, conf: pred.confidence, live: true });
            det.probs = pred.probs;
            det.top = pred.top;
            det.classId = pred.classId;
            det.box = null;
            detections = [det];
          }
          result = { item, detections, model, error: "" };
        } catch (err) {
          result = { item, detections: [], model: "Unavailable", error: err?.message || String(err) };
        }
        setComparisonResults((previous) => ({ ...previous, [item.id]: result }));
      }
    }

    compareGallery();
  }, [comparisonOpen, galleryLoading, comparisonPageItems]);

  async function runIdentify() {
    setError("");
    if (!uploadFile && !galleryId) {
      setError("Add a photo first - upload one or pick from the test gallery.");
      return;
    }
    setPhase("analyzing");
    setStatus("Running detector…");
    setActiveIdx(0);
    setEngine("");
    try {
      const source = uploadFile || `${GALLERY_BASE}/${galleryId}`;
      let dets = null;
      try {
        const yolo = await detectImage(source);
        if (yolo.detections?.length) {
          dets = yolo.detections
            .slice()
            .sort((a, b) => b.conf - a.conf)
            .map((d) => {
              const resolved = resolveDetection({
                slug: d.slug,
                conf: d.conf,
                live: true,
              });
              resolved.classId = d.classId;
              resolved.box = d.box;
              resolved.label = d.label;
              return resolved;
            });
          setEngine("yolo");
        } else {
          // Detector loaded but found nothing — still surface empty + fallback classify for a guess
          setStatus("No boxes — trying crop classifier…");
          const pred = await classifyImage(source);
          const det = resolveDetection({
            slug: pred.slug,
            conf: pred.confidence,
            live: true,
          });
          det.probs = pred.probs;
          det.top = pred.top;
          det.classId = pred.classId;
          det.box = null;
          dets = [det];
          setEngine("cnn-fallback");
        }
      } catch {
        setStatus("Detector unavailable — scoring crops…");
        const pred = await classifyImage(source);
        const det = resolveDetection({
          slug: pred.slug,
          conf: pred.confidence,
          live: true,
        });
        det.probs = pred.probs;
        det.top = pred.top;
        det.classId = pred.classId;
        det.box = null;
        dets = [det];
        setEngine("cnn-fallback");
      }
      setStatus("");
      setLiveDets(dets);
      setActiveIdx(0);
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
    setActiveIdx(0);
    setEngine("");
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
    setActiveIdx(0);
    setEngine("");
    setError("");
    setPhase("ready");
    if (inputRef.current) inputRef.current.value = "";
  }

  function showComparisonResult(result) {
    setUploadUrl((prev) => {
      if (prev?.startsWith("blob:")) URL.revokeObjectURL(prev);
      return `${GALLERY_BASE}/${result.item.id}`;
    });
    setUploadFile(null);
    setGalleryId(result.item.id);
    setLiveDets(result.detections);
    setActiveIdx(0);
    setEngine(result.model === "YOLO" ? "yolo" : result.model === "CNN fallback" ? "cnn-fallback" : "");
    setStatus("");
    setError(result.error || "");
    setPhase("results");
    if (inputRef.current) inputRef.current.value = "";
    requestAnimationFrame(() => {
      previewPanelRef.current?.scrollIntoView({ behavior: "smooth", block: "center" });
    });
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
    setActiveIdx(0);
    setEngine("");
    setError("");
    setPhase("ready");
    if (inputRef.current) inputRef.current.value = "";
  }

  const canRun = Boolean(uploadFile || galleryId);

  const counts = useMemo(() => {
    const personal = gallery.filter(isPersonal);
    const pub = gallery.filter(isPublicBucket);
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
      personalTank: scopedGallery.filter((g) => !hasExpectedLabel(g)).length,
      supported: scopedGallery.filter((g) => g.supported).length,
      unsupported: scopedGallery.filter((g) => !g.supported).length,
    };
  }, [gallery, scopedGallery]);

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
          <span className="chip quiet tag-partial">live YOLO</span>
        </div>
        <p>
          Upload a photo or pick one from the test gallery, then open the care guide for what
          shows up. The live model is a fine-tuned YOLO (You Only Look Once, an object detector
          that finds bounding boxes and species) packaged as ONNX (Open Neural Network Exchange, a
          portable format for trained models) so it can run in your browser without a server. Busy
          tanks can show several boxes, so click one to open its care guide. However, rare classes
          and tiny animals may still miss. If no bounding boxes are found, there is a crop
          fallback with a different model. This live model is a CNN (Convolutional Neural Network,
          a neural net that looks at image patches), also packaged as ONNX. It scores the photo as
          a whole from a few square crops (not a real detector), so it works best on one clear
          animal and can struggle with busy tanks or many shrimp at once. For how HOG (Histogram
          of Oriented Gradients, a classical edge/shape feature) stacks up against the CNN, see
          the <Link to="/lab">Lab</Link>.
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
                <div className="preview-wrap" ref={previewPanelRef}>
                  {uploadUrl ? (
                    <>
                      <img src={uploadUrl} alt="Selected photo" />
                      {liveDets?.map((d, i) => {
                        if (!d.box) return null;
                        const { x, y, w, h } = d.box;
                        return (
                          <button
                            type="button"
                            key={`${d.classId}-${i}`}
                            className={`bbox${i === activeIdx ? " active" : ""}`}
                            style={{
                              left: `${x * 100}%`,
                              top: `${y * 100}%`,
                              width: `${w * 100}%`,
                              height: `${h * 100}%`,
                            }}
                            onClick={() => setActiveIdx(i)}
                            title={d.animal?.commonName || d.label}
                          >
                            <span>
                              {d.animal?.commonName || d.label} {Math.round((d.conf || 0) * 100)}%
                            </span>
                          </button>
                        );
                      })}
                    </>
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
                    {selected
                      ? `${thumbSubtitle(selected)}${
                          isPersonal(selected) && !hasExpectedLabel(selected)
                            ? ` · ${fileLabel(selected)}`
                            : ""
                        }`
                      : galleryId
                        ? galleryId.split("/").pop()
                        : "Your upload"}
                    {liveDets && (
                      <>
                        {` · ${liveDets.length} detection${liveDets.length === 1 ? "" : "s"}`}
                        {active && (
                          <>
                            {` · ${active.animal?.commonName || "result"}`}
                            {active.animal?.scientificName && (
                              <span
                                style={{
                                  marginLeft: "0.35rem",
                                  fontSize: "0.9em",
                                  color: "rgba(255, 255, 255, 0.62)",
                                  fontStyle: "italic",
                                }}
                              >
                                {active.animal.scientificName}
                              </span>
                            )}
                            {` ${Math.round((active.conf || 0) * 100)}%`}
                          </>
                        )}
                      </>
                    )}
                  </p>
                )}
                <div className="scan-preview-actions">
                  <div className="scan-run-group scan-run-mobile">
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
                  <button
                    type="button"
                    className="btn ghost scan-random-mobile"
                    onClick={pickRandomGallery}
                    disabled={galleryLoading || !filteredGallery.length}
                  >
                    Random gallery photo
                  </button>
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
                <div className="kicker">
                  {engine === "yolo" ? "detections" : "photo guess"}
                  {engine === "cnn-fallback" ? " · crop fallback" : ""}
                </div>
                <div className="det-list">
                  {(liveDets || []).map((d, i) => (
                    <button
                      type="button"
                      key={`${d.classId}-${i}`}
                      className={`det-item${i === activeIdx ? " active" : ""}`}
                      onClick={() => setActiveIdx(i)}
                    >
                      <b>{d.animal?.commonName || d.label}</b>
                      <div className="tiny muted">
                        {Math.round((d.conf || 0) * 100)}% confidence
                        {d.box ? " · boxed" : " · no box"}
                      </div>
                      {d.animal?.scientificName && (
                        <div
                          className="tiny"
                          style={{
                            marginTop: "0.1rem",
                            fontSize: "0.9em",
                            color: "rgba(255, 255, 255, 0.62)",
                            fontStyle: "italic",
                          }}
                        >
                          {d.animal.scientificName}
                        </div>
                      )}
                    </button>
                  ))}
                </div>
                {selected && (
                  <div className="notice" style={{ marginTop: "0.85rem" }}>
                    <div className="tiny muted">Selected gallery label</div>
                    <b>{thumbSubtitle(selected)}</b>
                    {isPersonal(selected) && !hasExpectedLabel(selected) && (
                      <div className="tiny muted">{fileLabel(selected)}</div>
                    )}
                    <div className="tiny muted">
                      {SET_LABELS[selected.set] || selected.set || "gallery"}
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
                  2. Hit Run (YOLO finds animals and labels them, or falls back to the CNN, the CNN scores a few square crops of the photo).
                  <br />
                  3. Click on a bounding box or species card to open the care guide for that guess.
                </p>
                {selected && (
                  <div className="notice" style={{ marginTop: "0.75rem" }}>
                    <b>{thumbSubtitle(selected)}</b>
                    {isPersonal(selected) && !hasExpectedLabel(selected) && (
                      <div className="tiny muted">{fileLabel(selected)}</div>
                    )}
                    <div className="tiny muted">{SET_LABELS[selected.set] || selected.set}</div>
                  </div>
                )}
              </>
            )}
            <div className="scan-run-group scan-run-desktop">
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
            <button
              type="button"
              className="btn ghost scan-random-desktop"
              onClick={pickRandomGallery}
              disabled={galleryLoading || !filteredGallery.length}
            >
              Random gallery photo
            </button>
          </aside>
        </div>

        <section className="card" style={{ marginTop: "1rem" }}>
          <details className="scan-eval-details">
            <summary className="kicker" style={{ cursor: "pointer" }}>
              Evaluation coverage
            </summary>
            <h3 style={{ margin: "0.7rem 0 0.35rem" }}>Pilot checklist</h3>
            <p className="tiny muted">
              These outside photos have known labels, were not used for training, and provide a spot-check of Scan.
              This score uses full photos; Lab scores use cropped images.
            </p>
            {pilotSet.status === "evaluated" && (
              <p className="tiny muted">
                Latest pilot score: {pilotSet.nImages} photos, {pct(pilotSet.accuracy)} correct overall.
                Macro-F1 {pilotSet.macroF1} is the average of each species' F1 (balance score). Species with
                few photos or low scores can lower the average. Only single-animal photos with a clear
                expected label are counted.
              </p>
            )}
            <p className="tiny muted">
              Status is about how full the photo set is: <b>ok</b> = about 3-5 photos, <b>partial</b> =
              fewer than that, <b>unfilled</b> = none yet. The Correct and F1 columns show results from the
              scored pilot run.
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

        <section className="card" style={{ marginTop: "0.75rem" }}>
          <details
            className="scan-eval-details"
            onToggle={(event) => setComparisonOpen(event.currentTarget.open)}
          >
            <summary className="kicker" style={{ cursor: "pointer" }}>
              Comparison
            </summary>
            <p className="tiny muted" style={{ marginTop: "0.7rem" }}>
              Scan results are shown 25 photos at a time. YOLO draws boxes around detected animals.
              Photos without boxes use the CNN classifier. The gallery label is shown when available.
              Featured marks selected examples. CNN and YOLO filter the current page. Random shows non-target photos.
            </p>
            {galleryLoading ? (
              <p className="tiny muted">Loading gallery photos…</p>
            ) : !gallery.length ? (
              <p className="tiny muted">No gallery photos are available for comparison.</p>
            ) : (
              <>
                <div className="tabs scan-comparison-filters" aria-label="Comparison filters">
                  <button
                    type="button"
                    className={`chip ${comparisonFocus === "featured" ? "active" : ""}`}
                    aria-pressed={comparisonFocus === "featured"}
                    onClick={() => {
                      setComparisonFocus((focus) => focus === "featured" ? "all" : "featured");
                      setComparisonPage(1);
                    }}
                  >
                    Featured
                  </button>
                  <button
                    type="button"
                    className={`chip ${comparisonModelFilter === "CNN" ? "active" : ""}`}
                    aria-pressed={comparisonModelFilter === "CNN"}
                    onClick={() => setComparisonModelFilter((model) => model === "CNN" ? "all" : "CNN")}
                  >
                    CNN
                  </button>
                  <button
                    type="button"
                    className={`chip ${comparisonModelFilter === "YOLO" ? "active" : ""}`}
                    aria-pressed={comparisonModelFilter === "YOLO"}
                    onClick={() => setComparisonModelFilter((model) => model === "YOLO" ? "all" : "YOLO")}
                  >
                    YOLO
                  </button>
                  <button
                    type="button"
                    className={`chip ${comparisonFocus === "random" ? "active" : ""}`}
                    aria-pressed={comparisonFocus === "random"}
                    onClick={() => {
                      setComparisonFocus((focus) => focus === "random" ? "all" : "random");
                      setComparisonPage(1);
                    }}
                  >
                    Random
                  </button>
                </div>
                <p className="tiny muted">
                  {Object.keys(comparisonResults).length} of {gallery.length} photos processed.
                </p>
                <div className="tabs" style={{ margin: "0.7rem 0" }}>
                  <button
                    type="button"
                    className="btn ghost"
                    disabled={comparisonPage <= 1}
                    onClick={() => setComparisonPage((page) => Math.max(1, page - 1))}
                  >
                    Previous
                  </button>
                  <span className="tiny muted" style={{ alignSelf: "center" }}>
                    Page {comparisonPage} / {comparisonPageCount}
                  </span>
                  <button
                    type="button"
                    className="btn ghost"
                    disabled={comparisonPage >= comparisonPageCount}
                    onClick={() => setComparisonPage((page) => Math.min(comparisonPageCount, page + 1))}
                  >
                    Next
                  </button>
                </div>
                <div className="scan-gallery-grid scan-comparison-grid" style={{ gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))" }}>
                  {comparisonVisiblePageItems.map((item) => {
                    const result = comparisonResults[item.id];
                    if (!result) return null;
                    const { detections, model, error } = result;
                    const truth = expectedTruth(item);
                    const featured = isComparisonFeatured(item);
                    return (
                      <button
                        type="button"
                        className={`card scan-comparison-card ${featured ? "featured" : ""}`}
                        key={item.id}
                        onClick={() => showComparisonResult(result)}
                        style={{ display: "block", width: "100%", padding: "0.6rem", minWidth: 0, textAlign: "left", color: "inherit", cursor: "pointer" }}
                      >
                        <div style={{ position: "relative", overflow: "hidden", borderRadius: "0.7rem" }}>
                          <img
                            src={`${GALLERY_BASE}/${item.id}`}
                            alt={`${thumbSubtitle(item)} with Scan predictions`}
                            loading="lazy"
                            style={{ display: "block", width: "100%", height: "auto" }}
                          />
                          {featured && <span className="scan-comparison-featured-badge">Featured</span>}
                          {detections.map((d, index) => {
                            if (!d.box) return null;
                            const { x, y, w, h } = d.box;
                            return (
                              <div
                                key={`${d.classId}-${index}`}
                                className="bbox"
                                style={{ left: `${x * 100}%`, top: `${y * 100}%`, width: `${w * 100}%`, height: `${h * 100}%` }}
                              >
                                <span>{d.animal?.commonName || d.label} {Math.round((d.conf || 0) * 100)}%</span>
                              </div>
                            );
                          })}
                        </div>
                        <div className="tiny" style={{ marginTop: "0.55rem" }}>
                          <b>{thumbSubtitle(item)}</b>
                          <div className="muted">Model: {model}</div>
                          {truth && <div>Truth: {truth}</div>}
                          {detections.some((d) => !d.box) && (
                            <div className="muted">
                              Prediction: {detections.map((d) => `${d.animal?.commonName || d.label} (${Math.round((d.conf || 0) * 100)}%)`).join(", ")}
                            </div>
                          )}
                          {error && <div style={{ color: "var(--blush)" }}>Error: {error}</div>}
                        </div>
                      </button>
                    );
                  })}
                </div>
                {!comparisonVisiblePageItems.length && comparisonModelFilter !== "all" && (
                  <p className="tiny muted">
                    {comparisonPagePending
                      ? `Checking this page for ${comparisonModelFilter} results…`
                      : `No ${comparisonModelFilter} results on this page.`}
                  </p>
                )}
              </>
            )}
          </details>
        </section>

        <section className="card scan-gallery-panel">
          <div className="split-head">
            <div>
              <div className="kicker">test gallery</div>
              <h3 style={{ margin: "0.2rem 0 0" }}>Pick a photo</h3>
            </div>
            <span className="chip quiet">not used for training</span>
          </div>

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
                onChange={(e) => setSourceFilter(e.target.value)}
              >
                <option value="all">All sources ({animalScopedGallery.length})</option>
                {sourceOptions.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.label}
                  </option>
                ))}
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
                    <em>{thumbSubtitle(item)}</em>
                    {isPersonal(item) && !hasExpectedLabel(item) && (
                      <em className="file-tag">{fileLabel(item)}</em>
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
