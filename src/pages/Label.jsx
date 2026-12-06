import { useEffect, useMemo, useRef, useState } from "react";

const MIN_SIZE = 0.01;
const MIN_ZOOM = 1;
const MAX_ZOOM = 6;
const HANDLES = ["nw", "n", "ne", "e", "se", "s", "sw", "w"];

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

export default function Label() {
  if (!import.meta.env.DEV) {
    return (
      <main className="page">
        <div className="wrap">
          <div className="kicker">dev tool</div>
          <h2>Labeling runs locally only.</h2>
          <p>
            Run <code>npm run dev</code> and open <code>/label</code>. Boxes save to{" "}
            <code>ml/labels/boxes.json</code>.
          </p>
        </div>
      </main>
    );
  }
  return <LabelTool />;
}

function LabelTool() {
  const [images, setImages] = useState([]);
  const [annotations, setAnnotations] = useState({});
  const [classes, setClasses] = useState([]);
  const [loadError, setLoadError] = useState("");
  const [classFilter, setClassFilter] = useState("all");
  const [sourceFilter, setSourceFilter] = useState("all");
  const [unreviewedOnly, setUnreviewedOnly] = useState(false);
  const [currentId, setCurrentId] = useState(null);
  const [boxes, setBoxes] = useState([]);
  const [selected, setSelected] = useState(-1);
  const [defaultLabel, setDefaultLabel] = useState("african_dwarf_frog");
  const [history, setHistory] = useState([]);
  const [message, setMessage] = useState("");
  const [view, setView] = useState({ scale: 1, x: 0, y: 0 });

  const stageRef = useRef(null);
  const viewportRef = useRef(null);
  const thumbsRef = useRef(null);
  const dragRef = useRef(null);
  const boxesRef = useRef([]);
  const dirtyRef = useRef(false);
  const spaceRef = useRef(false);
  const viewRef = useRef(view);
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
    fetch("/api/label/images")
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((data) => {
        setImages(data.images);
        setAnnotations(data.annotations);
        setClasses(data.classes?.classes || []);
        const first =
          data.images.find((i) => !data.annotations[i.id] || data.annotations[i.id]?.seeded) ??
          data.images.find((i) => !data.annotations[i.id]) ??
          data.images[0];
        setCurrentId(first ? first.id : null);
        if (first?.label) setDefaultLabel(first.label);
      })
      .catch((e) => setLoadError(String(e.message || e)));
  }, []);

  const visible = useMemo(() => {
    return images.filter((i) => {
      if (sourceFilter !== "all" && i.source !== sourceFilter) return false;
      if (classFilter !== "all" && i.label !== classFilter) return false;
      if (unreviewedOnly) {
        const ann = annotations[i.id];
        if (ann && !ann.seeded) return false;
      }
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

  const total = images.length;
  const doneCount = images.filter((i) => {
    const a = annotations[i.id];
    return a && !a.seeded;
  }).length;

  useEffect(() => {
    if (!visible.length || currentId) return;
    setCurrentId(visible[0].id);
  }, [visible, currentId]);

  useEffect(() => {
    const loaded = (saved?.boxes ?? []).map((b) => ({
      ...b,
      label: b.label || current?.label || defaultLabel,
    }));
    setBoxes(loaded);
    setSelected(loaded.length ? 0 : -1);
    setHistory([]);
    setView({ scale: 1, x: 0, y: 0 });
    setMessage(saved?.seeded ? "Loaded Adelina’s boxes — save to confirm." : "");
    if (current?.label) setDefaultLabel(current.label);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentId]);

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
    const el = thumbsRef.current?.querySelector(".label-thumb.active");
    el?.scrollIntoView({ inline: "center", block: "nearest", behavior: "smooth" });
  }, [currentId, visible]);

  const requestNavigate = (nextId) => {
    if (nextId === currentId) return;
    if (dirtyRef.current && !window.confirm("You have unsaved boxes. Leave without saving?")) return;
    setCurrentId(nextId);
  };

  const pushHistory = () => {
    setHistory((h) => [...h.slice(-49), boxes]);
  };

  const resetView = () => setView({ scale: 1, x: 0, y: 0 });

  const zoomBy = (factor, cx, cy) => {
    const vp = viewportRef.current;
    if (!vp) return;
    const rect = vp.getBoundingClientRect();
    const px = cx == null ? rect.width / 2 : cx - rect.left;
    const py = cy == null ? rect.height / 2 : cy - rect.top;
    setView((v) => {
      const next = clamp(+(v.scale * factor).toFixed(3), MIN_ZOOM, MAX_ZOOM);
      if (next === v.scale) return v;
      const ratio = next / v.scale;
      return {
        scale: next,
        x: px - (px - v.x) * ratio,
        y: py - (py - v.y) * ratio,
      };
    });
  };

  const toFrac = (e) => {
    const r = stageRef.current.getBoundingClientRect();
    return { x: clamp((e.clientX - r.left) / r.width, 0, 1), y: clamp((e.clientY - r.top) / r.height, 0, 1) };
  };

  const onViewportWheel = (e) => {
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.12 : 1 / 1.12;
    zoomBy(factor, e.clientX, e.clientY);
  };

  const onPointerDown = (e) => {
    if (!current) return;
    const panMode = e.button === 1 || (e.button === 0 && (spaceRef.current || e.altKey));
    if (panMode) {
      e.preventDefault();
      try {
        viewportRef.current.setPointerCapture(e.pointerId);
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
      const a = ann[cand.id];
      if (!a || a.seeded) {
        setCurrentId(cand.id);
        return;
      }
    }
    setMessage("Every image in this filter has a confirmed save.");
  };

  const save = async (status) => {
    if (!current) return;
    if (status === "labeled" && boxes.length === 0) {
      setMessage("Draw at least one box, or use “No animal visible”.");
      return;
    }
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
      const n = data.export?.count;
      setMessage(
        status === "labeled"
          ? `Saved.${n != null ? ` Exported ${n} crop(s).` : data.export?.error ? ` Crop export: ${data.export.error}` : ""}`
          : "Marked no animal."
      );
      goNextUnlabeled(current.id, next);
    } catch (err) {
      setMessage(`Save failed: ${err.message}`);
    }
  };

  const removeSaved = async () => {
    if (!current || !saved) return;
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

  const exportAllCrops = async () => {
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
      if (
        e.code === "Space" &&
        !(e.target instanceof HTMLInputElement) &&
        !(e.target instanceof HTMLSelectElement) &&
        !(e.target instanceof HTMLTextAreaElement) &&
        !(e.target instanceof HTMLButtonElement)
      ) {
        e.preventDefault();
        spaceRef.current = true;
        if (viewportRef.current) viewportRef.current.dataset.pan = "1";
      }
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
    const onKeyUp = (e) => {
      if (e.code === "Space") {
        spaceRef.current = false;
        if (viewportRef.current) delete viewportRef.current.dataset.pan;
      }
    };
    window.addEventListener("keydown", onKeyDown);
    window.addEventListener("keyup", onKeyUp);
    return () => {
      window.removeEventListener("keydown", onKeyDown);
      window.removeEventListener("keyup", onKeyUp);
    };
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
  const panning = view.scale > 1 || spaceRef.current;

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">dev tool · local only · multi-class</div>
        <h2>Draw a box and tag the animal.</h2>
        <p>
          Includes <code>data/images/</code> and partner raw frames in <code>data/partner_raw/</code>. Wheel zoom ·
          Space/Alt-drag pan · <code>[</code>/<code>]</code> cycle boxes · <code>c</code> copy from prev · Enter save.
        </p>

        <div className="label-toolbar">
          <div className="label-progress">
            <div className="label-progress-bar" style={{ width: `${total ? (100 * doneCount) / total : 0}%` }} />
          </div>
          <span className="tiny">
            {doneCount}/{total} confirmed
            {current ? ` · ${position + 1}/${visible.length} shown` : ""}
            {dirty ? " · unsaved" : ""}
            {view.scale !== 1 ? ` · ${view.scale.toFixed(1)}×` : ""}
          </span>
          <select className="chip" value={sourceFilter} onChange={(e) => setSourceFilter(e.target.value)}>
            <option value="all">All sources</option>
            <option value="images">data/images</option>
            <option value="partner_raw">partner raw</option>
          </select>
          <select className="chip" value={classFilter} onChange={(e) => setClassFilter(e.target.value)}>
            <option value="all">All classes</option>
            {animalClasses.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
          <label className="chip quiet" style={{ display: "inline-flex", gap: "0.4rem", alignItems: "center" }}>
            <input
              type="checkbox"
              checked={unreviewedOnly}
              onChange={(e) => setUnreviewedOnly(e.target.checked)}
            />
            Unreviewed only
          </label>
          <select
            className="chip"
            value={currentId || ""}
            onChange={(e) => requestNavigate(e.target.value)}
            title="Jump to file"
            style={{ maxWidth: "16rem" }}
          >
            {visible.map((img) => {
              const a = annotations[img.id];
              const mark = a && !a.seeded ? "✓ " : a?.seeded ? "· " : "";
              return (
                <option key={img.id} value={img.id}>
                  {mark}
                  {img.source === "partner_raw" ? "raw/" : ""}
                  {img.filename}
                </option>
              );
            })}
          </select>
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

        {!current ? (
          <p className="muted">No images match this filter.</p>
        ) : (
          <div className="label-layout">
            <section className="card label-stage-card">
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
                <span className="tiny muted">Wheel zoom · Space/Alt-drag pan</span>
              </div>
              <div
                className={`label-viewport${panning ? " pan" : ""}`}
                ref={viewportRef}
                onWheel={onViewportWheel}
                onPointerDown={onPointerDown}
                onPointerMove={onPointerMove}
                onPointerUp={onPointerUp}
                onPointerCancel={onPointerUp}
                onContextMenu={(e) => e.preventDefault()}
              >
                <div
                  className="label-stage"
                  ref={stageRef}
                  style={{
                    transform: `translate(${view.x}px, ${view.y}px) scale(${view.scale})`,
                    transformOrigin: "0 0",
                  }}
                >
                  <img
                    src={`/api/label/image/${encodeURIComponent(current.id)}`}
                    alt={current.filename}
                    draggable={false}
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
                      <span className="label-tag">{className[b.label] || b.label}</span>
                      {i === selected &&
                        HANDLES.map((h) => (
                          <i key={h} className={`label-handle ${h}`} data-index={i} data-handle={h} />
                        ))}
                    </div>
                  ))}
                </div>
              </div>
              <div className="label-thumbs" ref={thumbsRef}>
                {visible.map((img) => {
                  const a = annotations[img.id];
                  const done = a && !a.seeded;
                  const seeded = !!a?.seeded;
                  return (
                    <button
                      key={img.id}
                      type="button"
                      className={`label-thumb${img.id === currentId ? " active" : ""}${done ? " done" : ""}${seeded ? " seeded" : ""}`}
                      onClick={() => requestNavigate(img.id)}
                      title={img.filename}
                    >
                      <img
                        src={`/api/label/image/${encodeURIComponent(img.id)}`}
                        alt=""
                        loading="lazy"
                        draggable={false}
                      />
                    </button>
                  );
                })}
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
                  Save & next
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
                <div className="row left">
                  <button className="btn ghost" type="button" onClick={() => step(-1)}>
                    Prev
                  </button>
                  <button className="btn ghost" type="button" onClick={() => step(1)}>
                    Next
                  </button>
                </div>
                <button className="btn ghost" type="button" onClick={exportAllCrops}>
                  Re-export all crops
                </button>
              </div>
              {message && <p className="tiny muted">{message}</p>}
            </aside>
          </div>
        )}
      </div>
    </main>
  );
}
