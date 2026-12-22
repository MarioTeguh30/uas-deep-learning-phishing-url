"""Draw the architecture of the proposed CNN-BiLSTM (figures/architecture_cnn_bilstm.png).

Usage: python scripts/make_architecture_figure.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent.parent / "figures" / "architecture_cnn_bilstm.png"

# (name, output shape, parameters, role in the model, trained hidden layer?)
LAYERS = [
    ("Input", "(128,)", 0, "URL without scheme and www, as character codes", False),
    ("Embedding", "(128, 32)", 4096, "each character becomes a learned 32-d vector", False),
    ("Conv1D, 64 filters, k=5, ReLU", "(128, 64)", 10304, "detects local character patterns such as '-verify' or '.xyz'", True),
    ("MaxPooling1D, 2", "(64, 64)", 0, "halves the sequence, keeps the strongest responses", False),
    ("BiLSTM, 64 units per direction", "(128,)", 66048, "reads the pattern sequence forwards and backwards", True),
    ("Dense, 64, ReLU", "(64,)", 8256, "combines the sequence summary into a decision feature", True),
    ("Dropout, 0.3", "(64,)", 0, "regularisation against overfitting", False),
    ("Dense, 1, sigmoid", "(1,)", 65, "probability that the URL is phishing", False),
]
TRAINED, OTHER, INK = "#2a78d6", "#d9dde3", "#1f2933"


def main():
    fig, ax = plt.subplots(figsize=(13, 7.4))
    n, h, gap = len(LAYERS), 0.62, 0.38
    for i, (name, shape, params, why, hidden) in enumerate(LAYERS):
        y = (n - 1 - i) * (h + gap)
        ax.add_patch(FancyBboxPatch((0, y), 5.2, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=TRAINED if hidden else OTHER, ec="none"))
        ax.text(2.6, y + h / 2, name, ha="center", va="center", fontsize=10.5,
                color="white" if hidden else INK, weight="bold" if hidden else "normal")
        ax.text(5.5, y + h / 2, f"{shape}   {params:,} params", va="center", fontsize=9, color=INK)
        ax.text(9.0, y + h / 2, why, va="center", fontsize=9, color="#52606d")
        if i < n - 1:
            ax.annotate("", xy=(2.6, y - gap + 0.02), xytext=(2.6, y), arrowprops=dict(arrowstyle="-|>", color="#9aa5b1"))
    ax.set_xlim(-0.1, 16.5)
    ax.set_ylim(-0.3, n * (h + gap))
    ax.axis("off")
    ax.text(0, -0.25, "Blue: trained hidden layers (convolution, recurrent, dense). "
            "The embedding layer is also trained.  Total parameters: 88,769.",
            fontsize=8.5, color="#52606d")
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=200, bbox_inches="tight")


if __name__ == "__main__":
    main()
