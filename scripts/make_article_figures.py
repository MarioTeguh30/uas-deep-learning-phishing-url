"""Single-column figures for the article (8.5 cm wide): architecture, loss curves, bare-host F1.

Usage: python scripts/make_article_figures.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
RESULTS, FIG = ROOT / "results", ROOT / "article" / "figures"
BLUE, ORANGE, GRAY, INK = "#2a78d6", "#eb6834", "#d9dde3", "#1f2933"
CM = 1 / 2.54
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 8})


def architecture():
    layers = [("Input: URL characters", "(128,)", False), ("Embedding, 32", "(128, 32)", False),
              ("Conv1D, 64, k = 5, ReLU", "(128, 64)", True), ("MaxPooling1D, 2", "(64, 64)", False),
              ("BiLSTM, 64 per direction", "(128,)", True), ("Dense, 64, ReLU", "(64,)", True),
              ("Dropout, 0.3", "(64,)", False), ("Dense, 1, sigmoid", "(1,)", False)]
    fig, ax = plt.subplots(figsize=(8.5 * CM, 7.0 * CM))
    n, h, gap = len(layers), 0.62, 0.30
    for i, (name, shape, hidden) in enumerate(layers):
        y = (n - 1 - i) * (h + gap)
        ax.add_patch(FancyBboxPatch((0, y), 3.9, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=BLUE if hidden else GRAY, ec="none"))
        ax.text(1.95, y + h / 2, name, ha="center", va="center", fontsize=7.5,
                color="white" if hidden else INK, weight="bold" if hidden else "normal")
        ax.text(4.1, y + h / 2, shape, va="center", fontsize=7.5, color=INK)
        if i < n - 1:
            ax.annotate("", xy=(1.95, y - gap + 0.02), xytext=(1.95, y),
                        arrowprops=dict(arrowstyle="-|>", color="#9aa5b1", lw=0.8))
    ax.set_xlim(-0.1, 5.6)
    ax.set_ylim(-0.1, n * (h + gap))
    ax.axis("off")
    fig.savefig(FIG / "architecture.png", dpi=300, bbox_inches="tight")


def loss_curves():
    names = ["cnn_bilstm", "cnn_cnn", "cnn_lstm", "bilstm_only"]
    titles = ["CNN-BiLSTM", "CNN-CNN", "CNN-LSTM", "BiLSTM only"]
    fig, axes = plt.subplots(2, 2, figsize=(8.5 * CM, 6.6 * CM), sharey=True)
    for ax, name, title in zip(axes.ravel(), names, titles):
        h = json.loads((RESULTS / f"history_{name}.json").read_text())["history"]
        ep = range(1, len(h["loss"]) + 1)
        ax.plot(ep, h["loss"], color=BLUE, lw=1.4, label="train")
        ax.plot(ep, h["val_loss"], color=ORANGE, lw=1.4, ls="--", label="validation")
        ax.set_title(title, fontsize=8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=7)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    for ax in axes[1]:
        ax.set_xlabel("epoch", fontsize=7.5)
    for ax in axes[:, 0]:
        ax.set_ylabel("loss", fontsize=7.5)
    axes[0, 0].legend(frameon=False, fontsize=7)
    fig.tight_layout(pad=0.4)
    fig.savefig(FIG / "loss_curves.png", dpi=300)


def bare_host():
    d = json.loads((RESULTS / "bare_host_results.json").read_text())["models"]
    order = ["baseline_tfidf_lr", "cnn_cnn", "cnn_bilstm", "cnn_lstm", "bilstm_only"]
    labels = ["Baseline (TF-IDF + LR)", "CNN-CNN", "CNN-BiLSTM", "CNN-LSTM", "BiLSTM only"]
    fig, ax = plt.subplots(figsize=(8.5 * CM, 4.0 * CM))
    for i, k in enumerate(order):
        f1, (lo, hi) = d[k]["macro_f1"], d[k]["macro_f1_ci95"]
        ax.plot([lo, hi], [i, i], color=BLUE, lw=1.6)
        ax.plot(f1, i, "o", color=BLUE, ms=4.5)
        ax.text(hi + 0.002, i, f"{f1:.3f}", va="center", fontsize=7)
    ax.set_yticks(range(len(order)), labels, fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlim(0.755, 0.82)
    ax.set_xlabel("macro-F1 (bare-host test URLs)", fontsize=7.5)
    ax.tick_params(axis="x", labelsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(pad=0.4)
    fig.savefig(FIG / "bare_host_f1.png", dpi=300)


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    architecture()
    loss_curves()
    bare_host()
