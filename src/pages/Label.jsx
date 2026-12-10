import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";

const MIN_SIZE = 0.01;
const MIN_ZOOM = 1;
const MAX_ZOOM = 6;
const HANDLES = ["nw", "n", "ne", "e", "se", "s", "sw", "w"];
/** Lasting saves only work under `npm run dev`. Public site is an interactive demo. */
const CAN_PERSIST = import.meta.env.DEV;
const SHOWCASE_BASE = `${import.meta.env.BASE_URL}label-showcase`;

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

function imageUrl(id) {
  if (CAN_PERSIST) return `/api/label/image/${encodeURIComponent(id)}`;
  // Showcase keeps source folders: images/… and partner_raw/…
  const parts = String(id).split("/").map((p) => encodeURIComponent(p));
  return `${SHOWCASE_BASE}/${parts.join("/")}`;
}

function GalleryTile({ img, boxes, active, done, seeded, classLabels, onSelect }) {
  const frameRef = useRef(null);
  const imgRef = useRef(null);
  const [overlay, setOverlay] = useState(null);

  const syncOverlay = () => {
    const frame = frameRef.current;
    const image = imgRef.current;
    if (!frame || !image || !image.naturalWidth) return;
    // Map boxes onto the rendered image box (not the tile), so gallery matches editor.
    setOverlay({
      left: image.offsetLeft,
      top: image.offsetTop,
      width: image.clientWidth,
      height: image.clientHeight,
    });
  };

  useLayoutEffect(() => {
    syncOverlay();
    const image = imgRef.current;
    if (!image) return undefined;
    const ro = typeof ResizeObserver !== "undefined" ? new ResizeObserver(syncOverlay) : null;
    ro?.observe(image);
    window.addEventListener("resize", syncOverlay);
    return () => {
      ro?.disconnect();
      window.removeEventListener("resize", syncOverlay);
    };
  }, [img.id]);

  return (
    <button
      type="button"
      className={`label-gallery-tile${active ? " active" : ""}${done ? " done" : ""}${seeded ? " seeded" : ""}`}
      onClick={() => onSelect(img.id)}
      title={img.filename}
    >
      <span className="label-gallery-frame" ref={frameRef}>
        <img
          ref={imgRef}
          src={imageUrl(img.id)}
          alt=""
          loading="lazy"
          draggable={false}
          onLoad={syncOverlay}
        />
        {overlay ? (
          <span
            className="label-gallery-overlay"
            style={{
              left: overlay.left,
              top: overlay.top,
              width: overlay.width,
              height: overlay.height,
            }}
          >
            {(boxes || []).map((b, i) => (
              <span
                key={i}
                className="label-gallery-box"
                style={{
                  left: `${b.x * 100}%`,
                  top: `${b.y * 100}%`,
                  width: `${b.w * 100}%`,
                  height: `${b.h * 100}%`,
                }}
                title={classLabels[b.label] || b.label}
              />
            ))}
          </span>
        ) : null}
      </span>
      <span className="label-gallery-name">{img.filename}</span>
    </button>
  );
}

function matchesSource(i, sourceFilter) {
  // Adelina view = her raw full frames with real boxes (not the training crops).
  if (sourceFilter === "adelina" || sourceFilter === "partner_raw") return i.source === "partner_raw";
  return i.source === "images";
}

export default function Label() {
  return <LabelTool canPersist={CAN_PERSIST} />;
}

function LabelTool({ canPersist }) {
  const demo = !canPersist;
  const [images, setImages] = useState([]);
  const [annotations, setAnnotations] = useState({});
  const [classes, setClasses] = useState([]);
  const [loadError, setLoadError] = useState("");
  const [classFilter, setClassFilter] = useState("all");
  const [sourceFilter, setSourceFilter] = useState("mine"); // mine | adelina
  const [unreviewedOnly, setUnreviewedOnly] = useState(canPersist);
  const [currentId, setCurrentId] = useState(null);
  const [boxes, setBoxes] = useState([]);
  const [selected, setSelected] = useState(-1);
  const [defaultLabel, setDefaultLabel] = useState("african_dwarf_frog");
  const [history, setHistory] = useState([]);
  const [message, setMessage] = useState("");
  const [view, setView] = useState({ scale: 1, x: 0, y: 0 });
  const [uiMode, setUiMode] = useState("split");
  const [fitSize, setFitSize] = useState(null); // cover-fit px size so photo fills the panel

  const stageRef = useRef(null);
  const viewportRef = useRef(null);
  const stageCardRef = useRef(null);
  const galleryRef = useRef(null);
  const imgRef = useRef(null);
  const dragRef = useRef(null);
  const boxesRef = useRef([]);
  const dirtyRef = useRef(false);
  const viewRef = useRef(view);
  const baselineRef = useRef({});
  boxesRef.current = boxes;
  viewRef.current = view;

  const className = useMemo(
    () => Object.fromEntries(classes.map((c) => [c.id, c.name])),
    [classes]
  );
  const keyToId = useMemo(
    () => Object.fromEntries(classes.map((c) => [String(c.key).toLowerCase(), c.id])),
    [classes]
  );
  const animalClasses = useMemo(() => classes.filter((c) => c.id !== "no_fish"), [classes]);

  useEffect(() => {
    const url = canPersist ? "/api/label/images" : `${SHOWCASE_BASE}/manifest.json`;
    fetch(url)
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((data) => {
        const anns = data.annotations || {};
        setImages(data.images || []);
        setAnnotations(anns);
        baselineRef.current = JSON.parse(JSON.stringify(anns));
        setClasses(data.classes?.classes || data.classes || []);
        const mine = (data.images || []).filter((i) => i.source === "images");
        const first = canPersist
          ? (mine.find((i) => !anns[i.id]) ?? mine[0] ?? data.images?.[0])
          : (mine[0] ?? data.images?.[0]);
        setCurrentId(first ? first.id : null);
        setUiMode(first ? "split" : "gallery");
        if (first?.label) setDefaultLabel(first.label);
        if (demo) {
          setMessage("Demo mode — try the controls; changes stay in this tab until you reset.");
        }
      })
      .catch((e) =>
        setLoadError(
          canPersist
            ? String(e.message || e)
            : "Showcase not published yet. From the repo run `npm run export:label-showcase`, commit `public/label-showcase/`, and redeploy."
        )
      );
  }, [canPersist, demo]);

  // Unreviewed = no annotation yet. Adelina-seeded boxes count as already reviewed/boxed.
  const isUnreviewed = (id, annMap = annotations) => {
    const ann = annMap[id];
    return !ann;
  };

  const visible = useMemo(() => {
    return images.filter((i) => {
      if (!matchesSource(i, sourceFilter)) return false;
      if (classFilter !== "all" && i.label !== classFilter) return false;
      if (unreviewedOnly && !isUnreviewed(i.id)) return false;
      return true;
    });
  }, [images, classFilter, sourceFilter, unreviewedOnly, annotations]);

  const current = images.find((i) => i.id === currentId) || null;
  const saved = current ? annotations[current.id] : undefined;
  const position = visible.findIndex((i) => i.id === currentId);
  const prevImage = position > 0 ? visible[position - 1] : null;
  const prevBoxes = prevImage ? annotations[prevImage.id]?.boxes : null;
  const dirty = !same(
    boxes,
    (saved?.boxes ?? []).map((b) => ({ ...b, label: b.label || current?.label || defaultLabel }))
  );
  dirtyRef.current = dirty;

  const filteredPool = useMemo(
    () =>
      images
        .filter((i) => matchesSource(i, sourceFilter))
        .filter((i) => classFilter === "all" || i.label === classFilter),
    [images, sourceFilter, classFilter]
  );
  const total = filteredPool.length;
  const doneCount = filteredPool.filter((i) => !isUnreviewed(i.id)).length;

  const firstVisibleId = (src, cls, onlyUnreviewed) => {
    for (const i of images) {
      if (!matchesSource(i, src)) continue;
      if (cls !== "all" && i.label !== cls) continue;
      if (onlyUnreviewed && !isUnreviewed(i.id)) continue;
      return i.id;
    }
    return null;
  };

  const jumpIfHidden = (src, cls, onlyUnreviewed) => {
    if (currentId == null) {
      if (uiMode === "gallery") return;
      const next = firstVisibleId(src, cls, onlyUnreviewed);
      if (next) setCurrentId(next);
      return;
    }
    const stillVisible = images.some((i) => {
      if (i.id !== currentId) return false;
      if (!matchesSource(i, src)) return false;
      if (cls !== "all" && i.label !== cls) return false;
      if (onlyUnreviewed && !isUnreviewed(i.id)) return false;
      return true;
    });
    if (stillVisible) return;
    if (uiMode === "gallery") {
      setCurrentId(null);
      return;
    }
    const next = firstVisibleId(src, cls, onlyUnreviewed);
    setCurrentId(next);
  };

  // Safety net if filters change without going through the handlers below.
  // Allow null currentId in gallery mode (deselected / full gallery browse).
  useEffect(() => {
    if (!visible.length) return;
    if (currentId == null) return;
    if (visible.some((i) => i.id === currentId)) return;
    if (uiMode === "gallery") {
      setCurrentId(null);
      return;
    }
    setCurrentId(visible[0].id);
  }, [visible, currentId, uiMode]);

  const changeSourceFilter = (next) => {
    if (next === sourceFilter) return;
    if (dirtyRef.current && !window.confirm("Change filter and discard unsaved boxes on this image?")) return;
    setSourceFilter(next);
    if (next === "adelina") {
      setUnreviewedOnly(false);
      setUiMode("gallery");
      setCurrentId(null);
      setBoxes([]);
      setSelected(-1);
      setHistory([]);
      setView({ scale: 1, x: 0, y: 0 });
    } else {
      jumpIfHidden(next, classFilter, unreviewedOnly);
    }
  };
  const changeClassFilter = (next) => {
    if (next === classFilter) return;
    if (dirtyRef.current && !window.confirm("Change filter and discard unsaved boxes on this image?")) return;
    setClassFilter(next);
    jumpIfHidden(sourceFilter, next, unreviewedOnly);
  };
  const changeUnreviewedOnly = (next) => {
    if (next === unreviewedOnly) return;
    if (dirtyRef.current && !window.confirm("Change filter and discard unsaved boxes on this image?")) return;
    setUnreviewedOnly(next);
    jumpIfHidden(sourceFilter, classFilter, next);
  };

  useEffect(() => {
    if (!currentId) return;
    const ann = annotations[currentId];
    const img = images.find((i) => i.id === currentId);
    const loaded = (ann?.boxes ?? []).map((b) => ({
      ...b,
      label: b.label || img?.label || defaultLabel,
    }));
    setBoxes(loaded);
    setSelected(loaded.length ? 0 : -1);
    setHistory([]);
    setView({ scale: 1, x: 0, y: 0 });
    setMessage(ann?.seeded ? "Loaded Adelina’s boxes — already boxed." : "");
    if (img?.label) setDefaultLabel(img.label);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentId, annotations, images]);

  useEffect(() => {
    setFitSize(null);
  }, [currentId]);

  const fitImageToPanel = () => {
    const img = imgRef.current;
    const card = stageCardRef.current;
    if (!img?.naturalWidth || !img.naturalHeight || !card) return false;
    // Use the card column width — never the fit-content nav (that shrinks with the image
    // and creates a feedback loop that keeps zooming out).
    const sideChrome = 2 * 44 + 2 * 8;
    const availW = Math.max(1, card.clientWidth - sideChrome);
    const availH = Math.max(1, Math.round(window.innerHeight * 0.7));
    if (availW < 2 || availH < 2) return false;
    const scale = Math.min(availW / img.naturalWidth, availH / img.naturalHeight);
    const w = Math.max(1, Math.round(img.naturalWidth * scale));
    const h = Math.max(1, Math.round(img.naturalHeight * scale));
    setFitSize((prev) => (prev && prev.w === w && prev.h === h ? prev : { w, h }));
    return true;
  };

  useEffect(() => {
    if (uiMode !== "split" || !currentId) return;
    const card = stageCardRef.current;
    if (!card) return;
    let cancelled = false;
    const tryFit = () => {
      if (cancelled) return;
      if (fitImageToPanel()) return;
      requestAnimationFrame(() => {
        if (!cancelled) fitImageToPanel();
      });
    };
    const ro = new ResizeObserver(tryFit);
    ro.observe(card);
    tryFit();
    const t = window.setTimeout(tryFit, 80);
    return () => {
      cancelled = true;
      ro.disconnect();
      window.clearTimeout(t);
    };
  }, [currentId, uiMode]);

  useEffect(() => {
    const onBeforeUnload = (e) => {
      if (!dirtyRef.current) return;
      e.preventDefault();
      e.returnValue = "";
    };
    window.addEventListener("beforeunload", onBeforeUnload);
    return () => window.removeEventListener("beforeunload", onBeforeUnload);
  }, []);

  useEffect(() => {
    if (uiMode !== "gallery") return;
    galleryRef.current?.querySelector(".label-gallery-tile.active")?.scrollIntoView({
      block: "nearest",
      behavior: "smooth",
    });
  }, [currentId, uiMode]);

  const requestNavigate = (nextId) => {
    if (nextId === currentId) return;
    if (dirtyRef.current && !window.confirm("You have unsaved boxes. Leave without saving?")) return;
    setCurrentId(nextId);
  };

  const pushHistory = () => {
    setHistory((h) => [...h.slice(-49), boxes]);
  };

  const resetView = () => setView({ scale: 1, x: 0, y: 0 });

  const PAN_STEP = 72;

  const zoomBy = (factor) => {
    setView((v) => {
      const next = clamp(+(v.scale * factor).toFixed(3), MIN_ZOOM, MAX_ZOOM);
      if (next === v.scale) return v;
      if (next === 1) return { scale: 1, x: 0, y: 0 };
      return { ...v, scale: next };
    });
  };

  const panBy = (dx, dy) => {
    setView((v) => {
      if (v.scale <= 1) return v;
      return { ...v, x: v.x + dx, y: v.y + dy };
    });
  };

  const toFrac = (e) => {
    const r = stageRef.current.getBoundingClientRect();
    return { x: clamp((e.clientX - r.left) / r.width, 0, 1), y: clamp((e.clientY - r.top) / r.height, 0, 1) };
  };

  const onPointerDown = (e) => {
    if (!current) return;
    // Middle-click pans when zoomed; left-click draws/moves boxes (demo + local).
    if (e.button === 1) {
      e.preventDefault();
      try {
        stageRef.current.setPointerCapture(e.pointerId);
      } catch {
        /* ignore */
      }
      dragRef.current = {
        mode: "pan",
        startX: e.clientX,
        startY: e.clientY,
        origX: viewRef.current.x,
        origY: viewRef.current.y,
      };
      return;
    }
    if (e.button !== 0) return;
    e.preventDefault();
    const p = toFrac(e);
    const { handle, index } = e.target.dataset;
    try {
      stageRef.current.setPointerCapture(e.pointerId);
    } catch {
      /* ignore */
    }
    const before = boxesRef.current;
    if (handle !== undefined) {
      const i = Number(index);
      setSelected(i);
      dragRef.current = { mode: "resize", i, handle, before, start: p, orig: before[i] };
    } else if (index !== undefined) {
      const i = Number(index);
      setSelected(i);
      dragRef.current = { mode: "move", i, before, start: p, orig: before[i] };
    } else {
      setSelected(-1);
      dragRef.current = { mode: "draw", i: -1, before, start: p };
    }
  };

  const onPointerMove = (e) => {
    const d = dragRef.current;
    if (!d) return;
    if (d.mode === "pan") {
      setView({
        scale: viewRef.current.scale,
        x: d.origX + (e.clientX - d.startX),
        y: d.origY + (e.clientY - d.startY),
      });
      return;
    }
    const p = toFrac(e);
    if (d.mode === "draw") {
      const w = Math.abs(p.x - d.start.x);
      const h = Math.abs(p.y - d.start.y);
      if (d.i === -1 && w < 0.005 && h < 0.005) return;
      if (d.i === -1) d.i = d.before.length;
      setBoxes([
        ...d.before,
        { x: Math.min(d.start.x, p.x), y: Math.min(d.start.y, p.y), w, h, label: defaultLabel },
      ]);
      setSelected(d.i);
    } else if (d.mode === "move") {
      const o = d.orig;
      const x = clamp(o.x + (p.x - d.start.x), 0, 1 - o.w);
      const y = clamp(o.y + (p.y - d.start.y), 0, 1 - o.h);
      setBoxes(d.before.map((b, i) => (i === d.i ? { ...o, x, y } : b)));
    } else if (d.mode === "resize") {
      const o = d.orig;
      let x1 = o.x;
      let y1 = o.y;
      let x2 = o.x + o.w;
      let y2 = o.y + o.h;
      if (d.handle.includes("w")) x1 = clamp(p.x, 0, x2 - MIN_SIZE);
      if (d.handle.includes("e")) x2 = clamp(p.x, x1 + MIN_SIZE, 1);
      if (d.handle.includes("n")) y1 = clamp(p.y, 0, y2 - MIN_SIZE);
      if (d.handle.includes("s")) y2 = clamp(p.y, y1 + MIN_SIZE, 1);
      setBoxes(d.before.map((b, i) => (i === d.i ? { ...o, x: x1, y: y1, w: x2 - x1, h: y2 - y1 } : b)));
    }
  };

  const onPointerUp = () => {
    const d = dragRef.current;
    dragRef.current = null;
    if (d && d.mode !== "pan" && !same(boxesRef.current, d.before)) {
      setHistory((h) => [...h.slice(-49), d.before]);
    }
  };

  const setLabel = (id) => {
    if (id === "no_fish") return;
    setDefaultLabel(id);
    if (selected >= 0) {
      pushHistory();
      setBoxes((prev) => prev.map((b, i) => (i === selected ? { ...b, label: id } : b)));
    }
  };

  const cycleSelected = (delta) => {
    if (!boxes.length) return;
    setSelected((s) => {
      if (s < 0) return delta > 0 ? 0 : boxes.length - 1;
      return (s + delta + boxes.length) % boxes.length;
    });
  };

  const undo = () => {
    if (!history.length) return;
    setBoxes(history[history.length - 1]);
    setHistory(history.slice(0, -1));
    setSelected(-1);
  };
  const deleteSelected = () => {
    if (selected < 0) return;
    pushHistory();
    setBoxes(boxes.filter((_, i) => i !== selected));
    setSelected(-1);
  };
  const clearAll = () => {
    if (!boxes.length) return;
    pushHistory();
    setBoxes([]);
    setSelected(-1);
  };
  const resetToSaved = () => {
    if (!dirty) return;
    pushHistory();
    setBoxes(saved?.boxes ?? []);
    setSelected(-1);
  };

  const copyFromPrev = () => {
    if (!prevBoxes?.length) {
      setMessage(prevImage ? "Previous image has no boxes to copy." : "No previous image in this filter.");
      return;
    }
    pushHistory();
    const copied = prevBoxes.map((b) => ({
      x: b.x,
      y: b.y,
      w: b.w,
      h: b.h,
      label: b.label || defaultLabel,
    }));
    setBoxes(copied);
    setSelected(0);
    setMessage(`Copied ${copied.length} box(es) from previous image.`);
  };

  const step = (delta) => {
    if (!visible.length) return;
    const i = position === -1 ? 0 : clamp(position + delta, 0, visible.length - 1);
    requestNavigate(visible[i].id);
  };

  const goNextUnlabeled = (fromId, ann) => {
    const start = visible.findIndex((i) => i.id === fromId);
    for (let k = 1; k <= visible.length; k++) {
      const cand = visible[(start + k) % visible.length];
      if (isUnreviewed(cand.id, ann)) {
        setCurrentId(cand.id);
        return;
      }
    }
    setMessage("Every image in this filter has a confirmed save.");
    if (uiMode === "gallery") setCurrentId(null);
  };

  const save = async (status) => {
    if (!current) {
      setMessage("No image selected — open one from the gallery first.");
      return;
    }
    if (status === "labeled" && boxes.length === 0) {
      setMessage("Draw at least one box, or use “No animal visible”.");
      return;
    }
    if (demo) {
      const nextAnn = {
        status,
        boxes: status === "no_animal" ? [] : boxes.map((b) => ({ ...b })),
        updated: new Date().toISOString(),
        seeded: false,
      };
      const next = { ...annotations, [current.id]: nextAnn };
      setAnnotations(next);
      setMessage(status === "labeled" ? "Demo apply — not saved to the server." : "Demo: marked no animal (not saved).");
      goNextUnlabeled(current.id, next);
      return;
    }
    setMessage("Saving…");
    try {
      const res = await fetch("/api/label/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id: current.id, status, boxes }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
      const next = { ...annotations, [current.id]: { ...data.annotation, seeded: false } };
      setAnnotations(next);
      setMessage(status === "labeled" ? "Saved." : "Marked no animal.");
      goNextUnlabeled(current.id, next);
    } catch (err) {
      setMessage(`Save failed: ${err.message}`);
    }
  };

  const removeSaved = async () => {
    if (!current || !saved) return;
    if (demo) {
      const next = { ...annotations };
      delete next[current.id];
      setAnnotations(next);
      setBoxes([]);
      setHistory([]);
      setMessage("Demo: label cleared in this tab only.");
      return;
    }
    await fetch("/api/label/delete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id: current.id }),
    });
    const next = { ...annotations };
    delete next[current.id];
    setAnnotations(next);
    setBoxes([]);
    setHistory([]);
    setMessage("Saved label removed.");
  };

  const resetDemo = () => {
    const snap = JSON.parse(JSON.stringify(baselineRef.current || {}));
    setAnnotations(snap);
    setHistory([]);
    setMessage("Demo reset to the published snapshot.");
  };

  const exportAllCrops = async () => {
    if (demo) {
      setMessage("Crop export only runs locally with npm run dev.");
      return;
    }
    setMessage("Exporting all crops…");
    try {
      const res = await fetch("/api/label/export-crops", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: "{}",
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
      setMessage(`Exported ${data.count} crop(s) to ${data.dir}/`);
    } catch (err) {
      setMessage(`Export failed: ${err.message}`);
    }
  };

  useEffect(() => {
    const onKeyDown = (e) => {
      if (e.target instanceof HTMLSelectElement || e.target instanceof HTMLInputElement) return;
      if (e.key === "Enter" && e.target instanceof HTMLButtonElement) return;
      const mod = e.ctrlKey || e.metaKey;
      const key = e.key.toLowerCase();

      if (keyToId[key] && !mod) {
        e.preventDefault();
        if (keyToId[key] === "no_fish") save("no_animal");
        else setLabel(keyToId[key]);
        return;
      }
      if (mod && key === "z") {
        e.preventDefault();
        undo();
      } else if (key === "c" && !mod) {
        e.preventDefault();
        copyFromPrev();
      } else if (e.key === "[" || e.key === "]") {
        e.preventDefault();
        cycleSelected(e.key === "]" ? 1 : -1);
      } else if (e.key === "+" || e.key === "=") {
        e.preventDefault();
        zoomBy(1.2);
      } else if (e.key === "-" || e.key === "_") {
        e.preventDefault();
        zoomBy(1 / 1.2);
      } else if (key === "0" && !keyToId["0"]) {
        e.preventDefault();
        resetView();
      } else if (e.key === "Delete" || e.key === "Backspace") {
        e.preventDefault();
        deleteSelected();
      } else if (e.key === "Enter") {
        e.preventDefault();
        save("labeled");
      } else if (e.key === "ArrowRight") {
        step(1);
      } else if (e.key === "ArrowLeft") {
        step(-1);
      } else if (e.key === "Escape") {
        setSelected(-1);
        if (viewRef.current.scale !== 1) resetView();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  });

  if (loadError) {
    return (
      <main className="page">
        <div className="wrap">
          <h2>Could not load images.</h2>
          <div className="notice">{loadError}</div>
        </div>
      </main>
    );
  }

  const activeLabel = selected >= 0 ? boxes[selected]?.label : defaultLabel;

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">
          {canPersist ? "dev tool · saves locally" : "showcase · interactive demo"}
        </div>
        <h2>Draw a box and tag the animal.</h2>
        <p>
          {demo ? (
            <>
              Public snapshot of your labeled frames plus Adelina’s. Try the full labeling controls — applies stay in
              this browser tab only. Use <strong>Reset demo</strong> to restore the published boxes. Lasting edits need{" "}
              <code>npm run dev</code>.
            </>
          ) : (
            <>
              Click and drag on the image to draw a box. The gallery shows every
              frame with boxes overlaid. Click a tile, use the panel arrows, or
              press ← or →. Press <code>[</code> or <code>]</code> to cycle
              boxes, <code>c</code> to copy from the previous frame, and Enter
              to save.
            </>
          )}
        </p>

        <div className="label-toolbar">
          <div className="label-progress">
            <div className="label-progress-bar" style={{ width: `${total ? (100 * doneCount) / total : 0}%` }} />
          </div>
          <span className="tiny">
            {doneCount}/{total} labeled
            {current ? ` · ${position + 1}/${visible.length} shown` : ""}
            {dirty ? (demo ? " · demo changes" : " · unsaved") : ""}
            {view.scale !== 1 ? ` · ${view.scale.toFixed(1)}×` : ""}
          </span>
          <select className="chip" value={sourceFilter} onChange={(e) => changeSourceFilter(e.target.value)}>
            <option value="mine">Laura</option>
            <option value="adelina">Adelina</option>
          </select>
          <select className="chip" value={classFilter} onChange={(e) => changeClassFilter(e.target.value)}>
            <option value="all">All classes</option>
            {animalClasses.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
          {canPersist ? (
            <label className="chip quiet" style={{ display: "inline-flex", gap: "0.4rem", alignItems: "center" }}>
              <input
                type="checkbox"
                checked={unreviewedOnly}
                onChange={(e) => changeUnreviewedOnly(e.target.checked)}
              />
              Unreviewed only
            </label>
          ) : null}
          <div className="label-mode-toggle" role="group" aria-label="View mode">
            <button
              type="button"
              className={`chip quiet${uiMode === "split" ? " active" : ""}`}
              onClick={() => {
                if (!currentId && visible[0]) setCurrentId(visible[0].id);
                setUiMode("split");
              }}
            >
              Editor
            </button>
            <button
              type="button"
              className={`chip quiet${uiMode === "gallery" ? " active" : ""}`}
              onClick={() => {
                setUiMode("gallery");
                setCurrentId(null);
              }}
            >
              Gallery
            </button>
          </div>
        </div>

        <div className="label-classes">
          {animalClasses.map((c) => (
            <button
              key={c.id}
              type="button"
              className={`chip ${activeLabel === c.id ? "active" : ""}`}
              onClick={() => setLabel(c.id)}
              title={`Key ${c.key}`}
            >
              <kbd>{c.key}</kbd> {c.name}
              {c.classifierId && c.classifierId !== c.id ? (
                <span className="tiny muted"> → {c.classifierId}</span>
              ) : null}
            </button>
          ))}
        </div>

        {!current && !visible.length ? (
          <p className="muted">No images match this filter.</p>
        ) : (
          <>
            {uiMode === "split" && current ? (
              <div className="label-layout">
                <section className="card label-stage-card" ref={stageCardRef}>
                  <div className="label-zoom-bar">
                    <button className="chip quiet" type="button" onClick={() => zoomBy(1 / 1.25)} title="Zoom out (-)">
                      −
                    </button>
                    <button className="chip quiet" type="button" onClick={resetView} title="Reset zoom (Esc)">
                      {view.scale.toFixed(1)}×
                    </button>
                    <button className="chip quiet" type="button" onClick={() => zoomBy(1.25)} title="Zoom in (+)">
                      +
                    </button>
                    <span className="tiny muted">← → photo · middle-drag / pan pad when zoomed</span>
                  </div>
                  <div className="label-stage-nav">
                    <button
                      type="button"
                      className="label-nav-btn"
                      onClick={(e) => {
                        e.preventDefault();
                        step(-1);
                      }}
                      disabled={position <= 0}
                      aria-label="Previous image"
                    >
                      ‹
                    </button>
                    <div className="label-stage-frame">
                      <div className="label-viewport" ref={viewportRef}>
                        <div
                          className="label-stage"
                          ref={stageRef}
                          style={{
                            transform: `translate(${view.x}px, ${view.y}px) scale(${view.scale})`,
                            transformOrigin: "center center",
                          }}
                          onPointerDown={onPointerDown}
                          onPointerMove={onPointerMove}
                          onPointerUp={onPointerUp}
                          onPointerCancel={onPointerUp}
                          onContextMenu={(e) => e.preventDefault()}
                        >
                          <img
                            ref={imgRef}
                            src={imageUrl(current.id)}
                            alt={current.filename}
                            draggable={false}
                            onLoad={fitImageToPanel}
                            style={
                              fitSize
                                ? { width: `${fitSize.w}px`, height: `${fitSize.h}px` }
                                : { maxWidth: "100%", maxHeight: "70vh", opacity: 0 }
                            }
                          />
                          {boxes.map((b, i) => (
                            <div
                              key={i}
                              className={`label-box ${i === selected ? "sel" : ""}`}
                              data-index={i}
                              style={{
                                left: `${b.x * 100}%`,
                                top: `${b.y * 100}%`,
                                width: `${b.w * 100}%`,
                                height: `${b.h * 100}%`,
                              }}
                            >
                              <span className={`label-tag ${b.y < 0.08 ? "below" : "above"}`}>
                                {className[b.label] || b.label}
                              </span>
                              {i === selected &&
                                HANDLES.map((h) => (
                                  <i key={h} className={`label-handle ${h}`} data-index={i} data-handle={h} />
                                ))}
                            </div>
                          ))}
                        </div>
                      </div>
                      {view.scale > 1 ? (
                        <div className="label-pan-pad" role="group" aria-label="Pan zoomed image">
                          <button type="button" className="label-pan-btn" onClick={() => panBy(0, PAN_STEP)} title="Pan up">
                            ↑
                          </button>
                          <button type="button" className="label-pan-btn" onClick={() => panBy(PAN_STEP, 0)} title="Pan left">
                            ←
                          </button>
                          <button type="button" className="label-pan-btn" onClick={() => panBy(-PAN_STEP, 0)} title="Pan right">
                            →
                          </button>
                          <button type="button" className="label-pan-btn" onClick={() => panBy(0, -PAN_STEP)} title="Pan down">
                            ↓
                          </button>
                        </div>
                      ) : null}
                    </div>
                    <button
                      type="button"
                      className="label-nav-btn"
                      onClick={(e) => {
                        e.preventDefault();
                        step(1);
                      }}
                      disabled={position < 0 || position >= visible.length - 1}
                      aria-label="Next image"
                    >
                      ›
                    </button>
                  </div>
                  <p className="caption">
                    {current.source}/{current.filename}
                    {current.label ? ` · ${className[current.label] || current.label}` : ""}
                    {saved?.seeded ? " · seeded from Adelina" : ""}
                  </p>
                </section>

                <aside className="card label-side">
                  <div className="kicker">boxes on this image</div>
                  {boxes.length === 0 ? (
                    <p className="tiny muted">Drag on the photo to draw a box.</p>
                  ) : (
                    <ul className="label-box-list">
                      {boxes.map((b, i) => (
                        <li key={i}>
                          <button
                            type="button"
                            className={`det-item ${i === selected ? "active" : ""}`}
                            onClick={() => setSelected(i)}
                          >
                            <b>
                              {i + 1}. {className[b.label] || b.label}
                            </b>
                          </button>
                        </li>
                      ))}
                    </ul>
                  )}

                  <div className="label-actions">
                    <button className="btn" type="button" onClick={() => save("labeled")}>
                      {demo ? "Apply & next (demo)" : "Save & next"}
                    </button>
                    <button className="btn ghost" type="button" onClick={() => save("no_animal")}>
                      No animal (x)
                    </button>
                    <button
                      className="btn ghost"
                      type="button"
                      onClick={copyFromPrev}
                      disabled={!prevBoxes?.length}
                      title="Copy boxes from previous image (c)"
                    >
                      Copy from prev (c)
                    </button>
                    <button className="btn ghost" type="button" onClick={undo} disabled={!history.length}>
                      Undo
                    </button>
                    <button className="btn ghost" type="button" onClick={deleteSelected} disabled={selected < 0}>
                      Delete box
                    </button>
                    <button className="btn ghost" type="button" onClick={clearAll} disabled={!boxes.length}>
                      Clear all
                    </button>
                    <button className="btn ghost" type="button" onClick={resetToSaved} disabled={!dirty}>
                      Reset to saved
                    </button>
                    <button className="btn ghost" type="button" onClick={removeSaved} disabled={!saved}>
                      Remove saved
                    </button>
                    {demo ? (
                      <button className="btn ghost" type="button" onClick={resetDemo}>
                        Reset demo
                      </button>
                    ) : (
                      <button className="btn ghost" type="button" onClick={exportAllCrops}>
                        Re-export all crops
                      </button>
                    )}
                  </div>
                  {message && <p className="tiny muted">{message}</p>}
                </aside>
              </div>
            ) : null}

            <section className={`card label-gallery-card${uiMode === "gallery" ? " label-gallery-card--solo" : ""}`}>
              <div className="label-gallery-head">
                <div className="kicker">gallery · boxes overlaid</div>
                <span className="tiny muted">
                  {visible.length} frames
                  {uiMode === "gallery"
                    ? " · click a tile to open · click Gallery again or the active tile to deselect"
                    : " · click a tile to open in editor"}
                </span>
              </div>
              <div className="label-gallery" ref={galleryRef}>
                {visible.map((img) => {
                  const a = annotations[img.id];
                  return (
                    <GalleryTile
                      key={img.id}
                      img={img}
                      boxes={a?.boxes}
                      active={img.id === currentId}
                      done={!!(a && !a.seeded)}
                      seeded={!!a?.seeded}
                      classLabels={className}
                      onSelect={(id) => {
                        if (uiMode === "gallery" && id === currentId) {
                          setCurrentId(null);
                          return;
                        }
                        requestNavigate(id);
                        setUiMode("split");
                      }}
                    />
                  );
                })}
              </div>
            </section>
          </>
        )}
      </div>
    </main>
  );
}
