"""Post-hoc evaluation on bare-host URLs only (no "/" in the normalised URL).

Every legitimate URL in PhiUSIIL is a bare host, so a URL with a path is trivially phishing.
This script keeps all test URLs that have no path and re-scores the already trained models
and the baseline on them. No model is retrained. The subset was chosen after the error
analysis, so it is a post-hoc analysis and is reported as such.

Also reports a paired bootstrap (1000 resamples) of the macro-F1 difference to the baseline.

Usage: python scripts/eval_bare_host.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from tensorflow import keras

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate_test import metrics
from train_models import ARCHITECTURES, DATA, MODELS, RESULTS, SEED, encode

N_BOOT = 1000


def macro_f1(y, pred):
    f = []
    for c in (0, 1):
        tp = np.sum((pred == c) & (y == c))
        fp = np.sum((pred == c) & (y != c))
        fn = np.sum((pred != c) & (y == c))
        f.append(2 * tp / max(2 * tp + fp + fn, 1))
    return float(np.mean(f))


def main():
    train = pd.read_csv(DATA / "train.csv")
    test = pd.read_csv(DATA / "test.csv")
    test = test[~test.url_norm.str.contains("/")].reset_index(drop=True)
    y = test.y.values

    vec = TfidfVectorizer(analyzer="char", ngram_range=(1, 4), max_features=200_000,
                          sublinear_tf=True, lowercase=False)
    clf = LogisticRegression(max_iter=1000, solver="liblinear", random_state=SEED)
    clf.fit(vec.fit_transform(train.url_norm), train.y)
    preds = {"baseline_tfidf_lr": clf.predict(vec.transform(test.url_norm))}

    xte = encode(test.url_norm)
    for name in ARCHITECTURES:
        model = keras.models.load_model(MODELS / f"{name}.keras")
        preds[name] = (model.predict(xte, batch_size=512, verbose=0).ravel() >= 0.5).astype(int)

    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(y), size=(N_BOOT, len(y)))
    boot = {k: np.array([macro_f1(y[i], p[i]) for i in idx]) for k, p in preds.items()}

    out = {"seed": SEED, "subset": "test, bare host only",
           "n": len(y), "n_phishing": int(y.sum()), "n_legit": int((y == 0).sum()), "models": {}}
    for k, p in preds.items():
        entry = {**metrics(y, p), "macro_f1_ci95": np.percentile(boot[k], [2.5, 97.5]).round(4).tolist()}
        if k != "baseline_tfidf_lr":
            d = boot[k] - boot["baseline_tfidf_lr"]
            entry["diff_to_baseline_ci95"] = np.percentile(d, [2.5, 97.5]).round(4).tolist()
        tn, fp, fn_, tp = np.array(entry["confusion_matrix [[TN, FP], [FN, TP]]"]).ravel()
        entry["phishing_recall"] = round(tp / (tp + fn_), 4)
        entry["phishing_precision"] = round(tp / max(tp + fp, 1), 4)
        out["models"][k] = entry

    (RESULTS / "bare_host_results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for k, e in out["models"].items():
        print(f"{k:20s} macroF1 {e['macro_f1']:.4f} CI {e['macro_f1_ci95']}  "
              f"phish P {e['phishing_precision']:.3f} R {e['phishing_recall']:.3f}  "
              f"diff {e.get('diff_to_baseline_ci95', '-')}")


if __name__ == "__main__":
    main()
