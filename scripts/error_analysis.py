"""Summarise where the proposed CNN-BiLSTM fails on the test split.

Reads results/errors_cnn_bilstm.csv (written by evaluate_test.py) and data/processed/test.csv.
Writes results/error_analysis.json and prints the numbers used in the article.

Usage: python scripts/error_analysis.py
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def traits(df: pd.DataFrame) -> pd.DataFrame:
    u = df.url_norm
    return pd.DataFrame({
        "length": u.str.len(),
        "has_path": u.str.contains("/"),
        "scheme_https": df.url_raw.str.startswith("https://"),
        "had_www": df.url_raw.str.contains(r"^[a-z]+://www\.", flags=re.I),
        "digit_share": u.map(lambda s: sum(c.isdigit() for c in s) / max(len(s), 1)),
        "hyphens": u.str.count("-"),
        "dots_in_host": u.str.split("/").str[0].str.count(r"\."),
        "tld": u.str.split("/").str[0].str.rsplit(".", n=1).str[-1],
    })


def main():
    test = pd.read_csv(ROOT / "data" / "processed" / "test.csv")
    err = pd.read_csv(ROOT / "results" / "errors_cnn_bilstm.csv")
    fn = err[err.y == 1]   # phishing predicted legitimate
    fp = err[err.y == 0]   # legitimate predicted phishing
    out = {"n_test": len(test), "n_errors": len(err), "false_negatives": len(fn), "false_positives": len(fp)}

    t_all = traits(test)
    pool = {"all_phishing": t_all[test.y == 1], "all_legit": t_all[test.y == 0],
            "false_negatives": traits(fn), "false_positives": traits(fp)}
    out["traits"] = {k: {"n": len(v), "median_length": float(v.length.median()),
                         "share_has_path": float(v.has_path.mean()),
                         "share_https": float(v.scheme_https.mean()),
                         "share_had_www": float(v.had_www.mean()),
                         "mean_digit_share": float(v.digit_share.mean()),
                         "mean_hyphens": float(v.hyphens.mean()),
                         "top_tld": v.tld.value_counts(normalize=True).head(5).round(3).to_dict()}
                     for k, v in pool.items()}

    # The path is a cue that survives normalisation: every legitimate URL is a bare host.
    phish_bare = int(((test.y == 1) & ~t_all.has_path).sum())
    out["phishing_bare_host"] = {"n": phish_bare, "missed": len(fn),
                                 "recall": round(1 - len(fn) / phish_bare, 4)}
    out["phishing_with_path"] = {"n": int(((test.y == 1) & t_all.has_path).sum()),
                                 "missed": int(traits(fn).has_path.sum())}

    out["probability_of_false_negatives"] = fn.prob_phishing.describe().round(3).to_dict()
    # confident errors: furthest from the 0.5 threshold, a sample the article can quote
    out["fn_most_confident"] = fn.nsmallest(8, "prob_phishing")[["url_norm", "prob_phishing"]].to_dict("records")
    out["fp_most_confident"] = fp.nlargest(8, "prob_phishing")[["url_norm", "prob_phishing"]].to_dict("records")
    out["fn_random_sample"] = fn.sample(12, random_state=42)[["url_norm", "prob_phishing"]].to_dict("records")
    out["fp_random_sample"] = fp.sample(8, random_state=42)[["url_norm", "prob_phishing"]].to_dict("records")

    (ROOT / "results" / "error_analysis.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
