"""Train the proposed CNN-BiLSTM and its layer-arrangement variations.

All models read the normalised URL (no scheme, no leading "www.") as a sequence of
characters, share the same seed, optimiser, batch size and early-stopping rule, and are
evaluated on the validation split only. The test split is used once, by evaluate_test.py.

Usage: python scripts/train_models.py [model_name ...]   (default: all)
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

SEED = 42
MAX_LEN = 128      # covers more than 99% of normalised training URLs
VOCAB = 128        # ASCII code points; anything else maps to index 1
BATCH = 256
MAX_EPOCHS = 10
PATIENCE = 2

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"
RESULTS = ROOT / "results"


def encode(urls: pd.Series) -> np.ndarray:
    x = np.zeros((len(urls), MAX_LEN), dtype="int32")
    for i, u in enumerate(urls):
        codes = [c if 2 <= c < VOCAB else 1 for c in map(ord, u[:MAX_LEN])]
        x[i, : len(codes)] = codes
    return x


def conv_block():
    return [layers.Conv1D(64, 5, activation="relu", padding="same", name="conv1"),
            layers.MaxPooling1D(2, name="pool1")]


def head():
    return [layers.Dense(64, activation="relu", name="dense1"),
            layers.Dropout(0.3, name="dropout"),
            layers.Dense(1, activation="sigmoid", name="output")]


# Each entry lists the hidden layers between the embedding and the head.
ARCHITECTURES = {
    # proposed: Conv1D -> BiLSTM -> Dense
    "cnn_bilstm": lambda: conv_block() + [layers.Bidirectional(layers.LSTM(64), name="bilstm")] + head(),
    # variation 1: BiLSTM replaced by a second Conv1D (no recurrence)
    "cnn_cnn": lambda: conv_block() + [layers.Conv1D(64, 5, activation="relu", padding="same", name="conv2"),
                                       layers.GlobalMaxPooling1D(name="gmp")] + head(),
    # variation 2: BiLSTM replaced by a one-directional LSTM
    "cnn_lstm": lambda: conv_block() + [layers.LSTM(64, name="lstm")] + head(),
    # variation 3: Conv1D removed, BiLSTM reads the embeddings directly
    "bilstm_only": lambda: [layers.Bidirectional(layers.LSTM(64), name="bilstm")] + head(),
}


def build(name: str) -> keras.Model:
    keras.utils.set_random_seed(SEED)
    model = keras.Sequential(
        [keras.Input(shape=(MAX_LEN,), dtype="int32"),
         layers.Embedding(VOCAB, 32, name="embedding")] + ARCHITECTURES[name](), name=name)
    model.compile(optimizer=keras.optimizers.Adam(1e-3), loss="binary_crossentropy",
                  metrics=["accuracy"])
    return model


def main(names):
    train = pd.read_csv(DATA / "train.csv")
    val = pd.read_csv(DATA / "val.csv")
    xtr, ytr = encode(train.url_norm), train.y.values.astype("float32")
    xva, yva = encode(val.url_norm), val.y.values.astype("float32")
    MODELS.mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)
    for name in names:
        model = build(name)
        stop = keras.callbacks.EarlyStopping(monitor="val_loss", patience=PATIENCE,
                                             restore_best_weights=True)
        t0 = time.time()
        hist = model.fit(xtr, ytr, validation_data=(xva, yva), batch_size=BATCH,
                         epochs=MAX_EPOCHS, callbacks=[stop], verbose=2)
        info = {"model": name, "seed": SEED, "seconds": round(time.time() - t0, 1),
                "parameters": int(model.count_params()),
                "epochs_run": len(hist.history["loss"]),
                "history": {k: [float(v) for v in vs] for k, vs in hist.history.items()}}
        (RESULTS / f"history_{name}.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
        model.save(MODELS / f"{name}.keras")
        print(f"== {name}: {info['seconds']} s, {info['parameters']} params, "
              f"{info['epochs_run']} epochs, best val_loss {min(hist.history['val_loss']):.4f}",
              flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or list(ARCHITECTURES))
