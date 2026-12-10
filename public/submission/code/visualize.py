"""Step 9: figures for the report (PNG files in ml/figures/).

Reads only JSON written by earlier steps, so it can be rerun without touching any model
or the test split again. CNN figures appear automatically once the CNN results exist.
"""

from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from cnn_common import CNN_DIR  # noqa: E402
from common import CLASS_LABELS, CLASSES, FIGURES_DIR, IMAGES_DIR, RESULTS_DIR, load_image  # noqa: E402

NAMES = [CLASS_LABELS[c] for c in CLASSES]


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def confusion_figure(matrix, n_images: int, title: str, filename: str) -> None:
    m = np.asarray(matrix, dtype=float)
    fig, ax = plt.subplots(figsize=(5, 4.2))
    im = ax.imshow(m, cmap="copper_r")
    # copper_r makes the largest count nearly black — pick text color from cell luminance
    cmap = im.cmap
    norm = im.norm
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            rgba = cmap(norm(m[i, j]))
            luminance = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
            color = "white" if luminance < 0.55 else "black"
            ax.text(j, i, str(int(m[i, j])), ha="center", va="center", fontsize=14, color=color)
    ax.set_xticks(range(len(NAMES)), NAMES, rotation=15, ha="right")
    ax.set_yticks(range(len(NAMES)), NAMES)
    ax.set_xlabel("predicted")
    ax.set_ylabel("true")
    ax.set_title(f"{title}, test (n={n_images})")
    fig.tight_layout()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES_DIR / filename, dpi=150)
    plt.close(fig)


def hog_tuning_figure(summary: dict) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    curve = summary["learning_curve"]
    n = [c["n_train"] for c in curve]
    axes[0].errorbar(n, [c["val_macro_f1_mean"] for c in curve], yerr=[c["val_macro_f1_std"] for c in curve],
                     marker="o", label="validation macro F1")
    axes[0].plot(n, [c["train_accuracy_mean"] for c in curve], marker="s", label="training accuracy")
    axes[0].set(xlabel="training images", ylabel="score", title="Learning curve (HOG + SVM)", ylim=(0, 1.05))
    axes[0].legend(loc="lower right")

    cells = summary["cell_size_sensitivity"]
    axes[1].plot([c["pixels_per_cell"] for c in cells], [c["macro_f1"] for c in cells], marker="o")
    axes[1].set(xlabel="HOG pixels per cell", ylabel="validation macro F1", title="Cell size sensitivity", ylim=(0, 1.05))

    orients = summary["orientation_sensitivity"]
    axes[2].plot([o["orientations"] for o in orients], [o["macro_f1"] for o in orients], marker="o")
    axes[2].set(xlabel="HOG orientation bins", ylabel="validation macro F1", title="Orientation sensitivity", ylim=(0, 1.05))
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "tuning_hog_svm.png", dpi=150)
    plt.close(fig)


def cnn_curves_figure(experiments: dict) -> None:
    hist = read(CNN_DIR / f"{experiments['full']}_history.json")["history"]
    epochs = [h["epoch"] for h in hist]
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    axes[0].plot(epochs, [h["train_loss"] for h in hist], marker="o", label="train")
    axes[0].plot(epochs, [h["val_loss"] for h in hist], marker="o", label="validation")
    axes[0].set(xlabel="epoch", ylabel="loss", title="ResNet-18 loss")
    axes[0].legend()
    axes[1].plot(epochs, [h["train_accuracy"] for h in hist], marker="o", label="train")
    axes[1].plot(epochs, [h["val_accuracy"] for h in hist], marker="o", label="validation")
    axes[1].set(xlabel="epoch", ylabel="accuracy", title="ResNet-18 accuracy", ylim=(0, 1.05))
    axes[1].legend(loc="lower right")
    lrs = experiments["learning_rates"]
    axes[2].plot([r["config"]["lr"] for r in lrs], [r["best_val_macro_f1"] for r in lrs], marker="o")
    axes[2].set_xscale("log")
    axes[2].set(xlabel="learning rate", ylabel="best validation macro F1", title="Learning-rate sensitivity", ylim=(0, 1.05))
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "cnn_curves.png", dpi=150)
    plt.close(fig)


def ablation_figure(ev: dict) -> None:
    rows = [("full model", ev["full"]["val"]["macro_f1"], ev["full"]["test"]["macro_f1"])]
    rows += [(a["variant"].replace("_", " "), a["val_macro_f1"], a["test_macro_f1"]) for a in ev["ablations"]]
    labels = [r[0] for r in rows]
    y = np.arange(len(rows))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(y - 0.2, [r[1] for r in rows], height=0.38, label="validation macro F1")
    ax.barh(y + 0.2, [r[2] for r in rows], height=0.38, label="test macro F1")
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set(xlim=(0, 1.05), xlabel="macro F1", title="ResNet-18 ablation (one seed per row)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "cnn_ablation.png", dpi=150)
    plt.close(fig)


def outcome_grid(hog_test: dict, cnn_full: dict | None) -> None:
    """Test photos grouped by which model got them wrong (all sources; for the report, not the site)."""
    hog = {p["filename"]: p for p in hog_test["predictions"]}
    cnn = {p["filename"]: p for p in cnn_full["test"]["predictions"]} if cnn_full else {}
    rows = []
    for name, h in hog.items():
        c = cnn.get(name)
        cnn_ok = c["correct"] if c else None
        if not h["correct"] and cnn_ok is False:
            cat = "both wrong"
        elif not h["correct"] and cnn_ok:
            cat = "HOG wrong, CNN right"
        elif h["correct"] and cnn_ok is False:
            cat = "CNN wrong, HOG right"
        elif not h["correct"]:
            cat = "HOG wrong"
        else:
            continue
        rows.append((cat, name, h, c))
    order = ["both wrong", "HOG wrong, CNN right", "CNN wrong, HOG right", "HOG wrong"]
    rows.sort(key=lambda r: (order.index(r[0]), r[1]))
    rows = rows[:12]
    if not rows:
        return
    cols = 4
    nrows = (len(rows) + cols - 1) // cols
    fig, axes = plt.subplots(nrows, cols, figsize=(cols * 3, nrows * 3.4))
    flat = np.atleast_1d(axes).flat
    for ax in flat:
        ax.axis("off")
    for ax, (cat, name, h, c) in zip(np.atleast_1d(axes).flat, rows):
        img = load_image(IMAGES_DIR / name)
        img.thumbnail((400, 400))
        ax.imshow(img)
        cnn_txt = f" | CNN {c['pred']}" if c else ""
        ax.set_title(f"{cat}\ntrue {h['true']} | HOG {h['pred']}{cnn_txt}\n{name}", fontsize=7)
    fig.suptitle("Test photos where a model failed")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "failures_comparison.png", dpi=150)
    plt.close(fig)


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    hog_test = read(RESULTS_DIR / "test_metrics.json")
    summary = read(RESULTS_DIR / "train_summary.json")
    confusion_figure(hog_test["confusion_matrix"]["matrix"], hog_test["n_images"], "HOG + SVM", "confusion_hog_svm_test.png")
    hog_tuning_figure(summary)

    experiments = read(CNN_DIR / "experiments.json")
    ev = read(CNN_DIR / "cnn_eval.json")
    if experiments and ev:
        full = ev["full"]
        confusion_figure(full["test"]["confusion_matrix"]["matrix"], full["test"]["n_images"], "ResNet-18", "confusion_cnn_test.png")
        cnn_curves_figure(experiments)
        ablation_figure(ev)
    outcome_grid(hog_test, ev["full"] if ev else None)
    print(f"Figures written to {FIGURES_DIR}")


if __name__ == "__main__":
    main()
