"""Baseline: character n-gram TF-IDF + logistic regression. Evaluated on validation only.

The test split is deliberately not touched here; it is used once, in the final evaluation.

Usage: python scripts/baseline.py
"""
import json
import time
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score

SEED = 42
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "results"


def run(view: str, train: pd.DataFrame, val: pd.DataFrame) -> dict:
    t0 = time.time()
    vec = TfidfVectorizer(analyzer="char", ngram_range=(1, 4), max_features=200_000,
                          sublinear_tf=True, lowercase=False)
    xtr = vec.fit_transform(train[view])
    xva = vec.transform(val[view])
    clf = LogisticRegression(max_iter=1000, solver="liblinear", random_state=SEED)
    clf.fit(xtr, train.y)
    pred = clf.predict(xva)
    return {
        "view": view,
        "macro_f1": f1_score(val.y, pred, average="macro"),
        "precision_macro": precision_score(val.y, pred, average="macro"),
        "recall_macro": recall_score(val.y, pred, average="macro"),
        "confusion_matrix [[TN, FP], [FN, TP]]": confusion_matrix(val.y, pred).tolist(),
        "parameters": int(clf.coef_.size + 1),
        "seconds": round(time.time() - t0, 1),
    }


def main():
    train = pd.read_csv(DATA / "train.csv")
    val = pd.read_csv(DATA / "val.csv")
    results = [run(v, train, val) for v in ("url_raw", "url_norm")]
    RESULTS.mkdir(exist_ok=True)
    out = {"seed": SEED, "split": "validation", "results": results}
    (RESULTS / "baseline_val.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
