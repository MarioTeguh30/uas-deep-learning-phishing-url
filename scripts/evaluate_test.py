"""Final evaluation on the test split. Run once, after all models are trained.

Writes results/test_results.json, results/architecture_tables.md, results/errors_<model>.csv
and figures/loss_curves.png.

Usage: python scripts/evaluate_test.py
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from tensorflow import keras

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baseline
from train_models import ARCHITECTURES, DATA, MODELS, RESULTS, ROOT, encode

FIGURES = ROOT / "figures"
TRAIN_COLOR, VAL_COLOR = "#2a78d6", "#eb6834"


def metrics(y, pred):
    return {"macro_f1": f1_score(y, pred, average="macro"),
            "precision_macro": precision_score(y, pred, average="macro"),
            "recall_macro": recall_score(y, pred, average="macro"),
            "confusion_matrix [[TN, FP], [FN, TP]]": confusion_matrix(y, pred).tolist()}


def architecture_table(model) -> str:
    rows = ["| Layer | Type | Output shape | Activation | Parameters |", "|---|---|---|---|---|"]
    for layer in model.layers:
        act = getattr(getattr(layer, "activation", None), "__name__", "-")
        shape = tuple(layer.output.shape[1:]) if hasattr(layer, "output") else "-"
        rows.append(f"| {layer.name} | {type(layer).__name__} | {shape} | {act} | {layer.count_params()} |")
    rows.append(f"| **Total** | | | | **{model.count_params()}** |")
    return "\n".join(rows)


def plot_curves(names):
    fig, axes = plt.subplots(1, len(names), figsize=(4 * len(names), 3.4), sharey=True)
    for ax, name in zip(np.atleast_1d(axes), names):
        h = json.loads((RESULTS / f"history_{name}.json").read_text())["history"]
        epochs = range(1, len(h["loss"]) + 1)
        ax.plot(epochs, h["loss"], color=TRAIN_COLOR, lw=2, label="train")
        ax.plot(epochs, h["val_loss"], color=VAL_COLOR, lw=2, ls="--", label="validation")
        ax.set_title(name)
        ax.set_xlabel("epoch")
        ax.spines[["top", "right"]].set_visible(False)
    np.atleast_1d(axes)[0].set_ylabel("binary cross-entropy")
    np.atleast_1d(axes)[0].legend(frameon=False)
    FIGURES.mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIGURES / "loss_curves.png", dpi=200)


def main():
    train = pd.read_csv(DATA / "train.csv")
    test = pd.read_csv(DATA / "test.csv")
    xte = encode(test.url_norm)
    out, tables = {"seed": baseline.SEED, "split": "test", "models": {}}, []

    out["models"]["baseline_tfidf_lr"] = baseline.run("url_norm", train, test)
    for name in ARCHITECTURES:
        model = keras.models.load_model(MODELS / f"{name}.keras")
        prob = model.predict(xte, batch_size=512, verbose=0).ravel()
        pred = (prob >= 0.5).astype(int)
        hist = json.loads((RESULTS / f"history_{name}.json").read_text())
        out["models"][name] = {**metrics(test.y, pred), "parameters": hist["parameters"],
                               "train_seconds": hist["seconds"], "epochs_run": hist["epochs_run"]}
        tables.append(f"### {name}\n\n{architecture_table(model)}\n")
        wrong = test.assign(prob_phishing=prob, pred=pred)[pred != test.y.values]
        wrong.to_csv(RESULTS / f"errors_{name}.csv", index=False)

    (RESULTS / "test_results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    (RESULTS / "architecture_tables.md").write_text("\n".join(tables), encoding="utf-8")
    plot_curves(list(ARCHITECTURES))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
