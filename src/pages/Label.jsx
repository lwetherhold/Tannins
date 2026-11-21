import { useEffect, useMemo, useRef, useState } from "react";

const CLASS_NAME = { adf: "African dwarf frog", neo: "Neocaridina shrimp" };
const MIN_SIZE = 0.01;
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
            This page saves boxes to <code>ml/labels/boxes.json</code> through the local dev server.
            Run <code>npm run dev</code> on your computer and open <code>/label</code> there.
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
  const [loadError, setLoadError] = useState("");
  const [classFilter, setClassFilter] = useState("all");
  const [currentName, setCurrentName] = useState(null);
  const [boxes, setBoxes] = useState([]);
  const [selected, setSelected] = useState(-1);
  const [history, setHistory] = useState([]);
  const [message, setMessage] = useState("");

  const stageRef = useRef(null);
  const dragRef = useRef(null);
  const boxesRef = useRef([]);
  boxesRef.current = boxes;

  useEffect(() => {
    fetch("/api/label/images")
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((data) => {
        setImages(data.images);
        setAnnotations(data.annotations);
        const first = data.images.find((i) => !data.annotations[i.filename]) ?? data.images[0];
        setCurrentName(first ? first.filename : null);
      })
      .catch((e) => setLoadError(String(e.message || e)));
  }, []);

  const visible = useMemo(
    () => images.filter((i) => classFilter === "all" || i.label === classFilter),
    [images, classFilter]
  );
  const current = images.find((i) => i.filename === currentName) || null;
  const saved = current ? annotations[current.filename] : undefined;
  const position = visible.findIndex((i) => i.filename === currentName);
  const dirty = !same(boxes, saved?.boxes ?? []);

  const total = images.length;
  const doneCount = images.filter((i) => annotations[i.filename]).length;

  // Load saved boxes whenever the image changes.
  useEffect(() => {
    setBoxes(saved?.boxes ?? []);
    setSelected(-1);
    setHistory([]);
    setMessage("");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentName]);

  // Remember the boxes as they are right now, so Undo can restore them.
  const pushHistory = () => {
    const snapshot = boxes;
    setHistory((h) => [...h.slice(-49), snapshot]);
  };

  const toFrac = (e) => {
    const r = stageRef.current.getBoundingClientRect();
    return { x: clamp((e.clientX - r.left) / r.width, 0, 1), y: clamp((e.clientY - r.top) / r.height, 0, 1) };
  };

  const onPointerDown = (e) => {
    if (e.button !== 0 || !current) return;
    const p = toFrac(e);
    const { handle, index } = e.target.dataset;
    try {
      stageRef.current.setPointerCapture(e.pointerId);
    } catch {
      // Capture is a nicety (keeps the drag alive outside the stage); drawing still works without it.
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
    const p = toFrac(e);
    if (d.mode === "draw") {
      const w = Math.abs(p.x - d.start.x);
      const h = Math.abs(p.y - d.start.y);
      if (d.i === -1 && w < 0.005 && h < 0.005) return;
      if (d.i === -1) d.i = d.before.length;
      const box = { x: Math.min(d.start.x, p.x), y: Math.min(d.start.y, p.y), w, h };
      setBoxes([...d.before, box]);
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
      setBoxes(d.before.map((b, i) => (i === d.i ? { x: x1, y: y1, w: x2 - x1, h: y2 - y1 } : b)));
    }
  };

  const onPointerUp = () => {
    const d = dragRef.current;
    dragRef.current = null;
    if (d && !same(boxesRef.current, d.before)) setHistory((h) => [...h.slice(-49), d.before]);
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

  const step = (delta) => {
    if (!visible.length) return;
    const i = position === -1 ? 0 : clamp(position + delta, 0, visible.length - 1);
    setCurrentName(visible[i].filename);
  };

  const goNextUnlabeled = (fromName, ann) => {
    const start = visible.findIndex((i) => i.filename === fromName);
    for (let k = 1; k <= visible.length; k++) {
      const cand = visible[(start + k) % visible.length];
      if (!ann[cand.filename]) {
        setCurrentName(cand.filename);
        return;
      }
    }
    setMessage("Every image in this filter has a saved label.");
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
        body: JSON.stringify({ filename: current.filename, status, boxes }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
      const next = { ...annotations, [current.filename]: data.annotation };
      setAnnotations(next);
      goNextUnlabeled(current.filename, next);
    } catch (err) {
      setMessage(`Save failed: ${err.message}`);
    }
  };

  const removeSaved = async () => {
    if (!current || !saved) return;
    await fetch("/api/label/delete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ filename: current.filename }),
    });
    const next = { ...annotations };
    delete next[current.filename];
    setAnnotations(next);
    setBoxes([]);
    setHistory([]);
    setMessage("Saved label removed.");
  };

  // Keyboard shortcuts.
  useEffect(() => {
    const onKey = (e) => {
      if (e.target instanceof HTMLSelectElement) return;
      if (e.key === "Enter" && e.target instanceof HTMLButtonElement) return; // the button handles its own click
      const mod = e.ctrlKey || e.metaKey;
      if (mod && e.key.toLowerCase() === "z") {
        e.preventDefault();
        undo();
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
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  if (loadError) {
    return (
      <main className="page">
        <div className="wrap">
          <h2>Could not load images.</h2>
          <div className="notice">
            {loadError}. Make sure the dev server is running from this repo and that <code>data/images/</code> exists
            (run <code>python ml/make_data.py</code>).
          </div>
        </div>
      </main>
    );
  }

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">dev tool · local only</div>
        <h2>Draw a box around each animal.</h2>
        <p>
          Boxes save to <code>ml/labels/boxes.json</code> (fractions of the image, so they survive resizing). Not used
          by the classifiers yet. They are for the crop experiment and a possible detection extension.
        </p>

        <div className="card label-top">
          <div className="label-progress">
            <div className="bar">
              <span style={{ width: `${total ? (doneCount / total) * 100 : 0}%` }} />
            </div>
            <span className="tiny muted">
              {doneCount} of {total} images have a saved label
            </span>
          </div>
          <div className="row left">
            <label className="tiny muted" htmlFor="class-filter">
              Show
            </label>
            <select
              id="class-filter"
              className="chip"
              value={classFilter}
              onChange={(e) => {
                const f = e.target.value;
                setClassFilter(f);
                const list = images.filter((i) => f === "all" || i.label === f);
                if (list.length && !list.some((i) => i.filename === currentName)) {
                  setCurrentName((list.find((i) => !annotations[i.filename]) ?? list[0]).filename);
                }
              }}
            >
              <option value="all">all images</option>
              <option value="adf">frogs only</option>
              <option value="neo">shrimp only</option>
            </select>
            <button className="chip" onClick={() => step(-1)} disabled={position <= 0}>
              ← Prev
            </button>
            <button className="chip" onClick={() => step(1)} disabled={position === -1 || position >= visible.length - 1}>
              Next →
            </button>
            <span className="tiny muted">
              {position + 1} / {visible.length}
            </span>
          </div>
        </div>

        {current && (
          <div className="label-layout section">
            <div className="label-stage-wrap">
              <div
                className="label-stage"
                ref={stageRef}
                onPointerDown={onPointerDown}
                onPointerMove={onPointerMove}
                onPointerUp={onPointerUp}
                onPointerCancel={onPointerUp}
              >
                <img src={`/api/label/image/${encodeURIComponent(current.filename)}`} alt={current.filename} draggable={false} />
                {boxes.map((b, i) => (
                  <div
                    key={i}
                    data-index={i}
                    className={`label-box ${i === selected ? "sel" : ""}`}
                    style={{ left: `${b.x * 100}%`, top: `${b.y * 100}%`, width: `${b.w * 100}%`, height: `${b.h * 100}%` }}
                  >
                    <span className="label-tag">{i + 1}</span>
                    {i === selected &&
                      HANDLES.map((h) => <span key={h} data-handle={h} data-index={i} className={`label-handle ${h}`} />)}
                  </div>
                ))}
              </div>
            </div>

            <aside className="card label-side">
              <div className="kicker">{CLASS_NAME[current.label]}</div>
              <h3 className="label-file">{current.filename}</h3>
              <p className="tiny muted">
                {saved
                  ? saved.status === "no_animal"
                    ? "Saved: no animal visible."
                    : `Saved with ${saved.boxes.length} box${saved.boxes.length === 1 ? "" : "es"}.`
                  : "Not labeled yet."}
                {dirty && <b className="tag-partial"> Unsaved changes.</b>}
              </p>
              <p className="tiny">
                {boxes.length} box{boxes.length === 1 ? "" : "es"} on screen
              </p>

              <div className="label-actions">
                <button className="btn" onClick={() => save("labeled")}>
                  Save &amp; next unlabeled
                </button>
                <button className="btn ghost" onClick={() => save("no_animal")}>
                  No animal visible
                </button>
                <div className="row left">
                  <button className="chip" onClick={undo} disabled={!history.length}>
                    Undo
                  </button>
                  <button className="chip" onClick={deleteSelected} disabled={selected < 0}>
                    Delete selected
                  </button>
                  <button className="chip" onClick={clearAll} disabled={!boxes.length}>
                    Clear all
                  </button>
                  <button className="chip" onClick={resetToSaved} disabled={!dirty}>
                    Reset to saved
                  </button>
                </div>
                {saved && (
                  <button className="chip quiet" onClick={removeSaved}>
                    Remove saved label
                  </button>
                )}
              </div>

              {message && <div className="notice label-message">{message}</div>}

              <p className="tiny muted label-help">
                Drag on the photo to draw. Click a box to select it, drag to move, drag a handle to resize. Draw one box
                per animal. Shortcuts: Enter save, Ctrl+Z undo, Delete remove box, ← → browse.
              </p>
            </aside>
          </div>
        )}
      </div>
    </main>
  );
}
