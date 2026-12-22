"""Assemble the files to upload to Zenodo in zenodo_package/.

Contents: article PDF, code snapshot (git archive of HEAD), model weights (the best neural
model and the linear baseline), the original PhiUSIIL archive (CC BY 4.0) and SHA256SUMS.txt.

The script refuses to run on a dirty working tree, so the code snapshot always equals a commit.
Run it again after the DOI has been added to the article and the repository.

Usage: python scripts/make_zenodo_package.py
"""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "zenodo_package"
TAG = "v1.0-uas"
SEED = 42


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def save_baseline(dest: Path):
    train = pd.read_csv(ROOT / "data" / "processed" / "train.csv")
    val = pd.read_csv(ROOT / "data" / "processed" / "val.csv")
    vec = TfidfVectorizer(analyzer="char", ngram_range=(1, 4), max_features=200_000,
                          sublinear_tf=True, lowercase=False)
    clf = LogisticRegression(max_iter=1000, solver="liblinear", random_state=SEED)
    clf.fit(vec.fit_transform(train.url_norm), train.y)
    score = f1_score(val.y, clf.predict(vec.transform(val.url_norm)), average="macro")
    ref = json.loads((ROOT / "results" / "baseline_val.json").read_text())["results"][1]["macro_f1"]
    assert abs(score - ref) < 1e-9, f"baseline differs from the recorded run: {score} vs {ref}"
    joblib.dump({"vectorizer": vec, "classifier": clf}, dest, compress=3)


def main():
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
    if dirty.strip():
        raise SystemExit("Working tree is not clean; commit first so the snapshot matches a commit.\n" + dirty)
    PKG.mkdir(exist_ok=True)

    prefix = f"uas-deep-learning-phishing-url-{TAG}"
    subprocess.run(["git", "archive", "--format=zip", f"--prefix={prefix}/",
                    "-o", str(PKG / f"{prefix}-code.zip"), "HEAD"], cwd=ROOT, check=True)
    shutil.copy2(ROOT / "article" / "Article_Phishing_URL_CNN_BiLSTM.pdf", PKG / "Article_Phishing_URL_CNN_BiLSTM.pdf")
    shutil.copy2(ROOT / "models" / "cnn_bilstm.keras", PKG / "model_cnn_bilstm.keras")
    save_baseline(PKG / "model_baseline_tfidf_lr.joblib")
    shutil.copy2(ROOT / "data" / "raw" / "phiusiil.zip", PKG / "PhiUSIIL_Phishing_URL_Dataset_CC-BY-4.0.zip")

    files = sorted(p for p in PKG.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt")
    (PKG / "SHA256SUMS.txt").write_text("".join(f"{sha256(p)}  {p.name}\n" for p in files), encoding="utf-8")
    for p in sorted(PKG.iterdir()):
        print(f"{p.stat().st_size / 1e6:8.1f} MB  {p.name}")


if __name__ == "__main__":
    main()
