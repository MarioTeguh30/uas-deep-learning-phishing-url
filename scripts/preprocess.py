"""Clean PhiUSIIL and split it into train/val/test, grouped by domain.

Label convention used in this project: y = 1 means phishing, y = 0 means legitimate
(the original dataset uses the opposite: label 1 = legitimate).

Two URL views are written:
  url_raw   the URL as given
  url_norm  the URL without the scheme (http://, https://) and without a leading "www."

Usage: python scripts/preprocess.py
"""
import re
from pathlib import Path

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

SEED = 42
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "raw" / "extracted" / "PhiUSIIL_Phishing_URL_Dataset.csv"
OUT = ROOT / "data" / "processed"


def normalise(url: str) -> str:
    url = re.sub(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", "", url.strip())
    return re.sub(r"^www\.", "", url, flags=re.I)


def main():
    df = pd.read_csv(SRC, usecols=["URL", "Domain", "label"])
    df = df.drop_duplicates(subset="URL").reset_index(drop=True)
    df["y"] = 1 - df["label"]
    df["domain"] = df["Domain"].str.lower().str.removeprefix("www.")
    df["url_raw"] = df["URL"].str.strip()
    df["url_norm"] = df["url_raw"].map(normalise)
    df = df[["url_raw", "url_norm", "domain", "y"]]

    # 70/15/15 split; every domain lands in exactly one split
    gss = GroupShuffleSplit(n_splits=1, train_size=0.70, random_state=SEED)
    train_idx, rest_idx = next(gss.split(df, groups=df["domain"]))
    rest = df.iloc[rest_idx]
    gss2 = GroupShuffleSplit(n_splits=1, train_size=0.50, random_state=SEED)
    val_idx, test_idx = next(gss2.split(rest, groups=rest["domain"]))
    parts = {"train": df.iloc[train_idx], "val": rest.iloc[val_idx], "test": rest.iloc[test_idx]}

    OUT.mkdir(parents=True, exist_ok=True)
    for name, part in parts.items():
        part.to_csv(OUT / f"{name}.csv", index=False)
        print(f"{name}: {len(part):>6} rows, phishing share {part.y.mean():.3f}, "
              f"{part.domain.nunique()} domains")

    shared = [(a, b) for a in parts for b in parts
              if a < b and set(parts[a].domain) & set(parts[b].domain)]
    assert not shared, f"domain overlap between splits: {shared}"
    print("No domain is shared between splits.")


if __name__ == "__main__":
    main()
