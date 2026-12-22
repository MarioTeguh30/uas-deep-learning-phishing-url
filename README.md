# Phishing URL Detection with CNN-BiLSTM without Reliance on the https/www Prefix

Individual research project for the Deep Learning final exam (UAS), UIN Sultan Maulana Hasanuddin Banten, 7th semester, lecturer Ahmad Tabrani.

Author: Rizky Teguh Nurhilmanny

Status: work in progress. Results, figures and the release `v1.0-uas` are added as the work finishes.

## Research question (draft)

Does a CNN-BiLSTM still detect phishing URLs better than a character n-gram logistic regression baseline once the cues that make the dataset easy (the `https://` scheme and the leading `www.`) are removed?

## Dataset

PhiUSIIL Phishing URL Dataset, UCI Machine Learning Repository #967, licensed CC BY 4.0.
Prasad and Chandra, Computers & Security, 2024, DOI 10.1016/j.cose.2023.103545.
The dataset has 235,795 rows (134,850 legitimate with label 1, 100,945 phishing with label 0). After removing 425 duplicate URLs, 235,370 rows remain.

Observation that motivates the question: every legitimate URL in the dataset starts with `www.` and has no path or query, while only 41.5% of phishing URLs start with `www.` and 28.2% have a path or query. A quick character n-gram logistic regression on a 60,000 row sample scored accuracy 0.9954 on the raw URL and 0.9007 after the scheme and `www.` were removed.

Download and verify the data (the file is not stored in this repository):

```powershell
python scripts/download_data.py
```

## Environment

See `requirements.txt` (Python 3.12.3). Install with `pip install -r requirements.txt`.

## Repository layout

```
scripts/download_data.py   download and checksum the dataset
data/raw/                  ignored by git
```

## License

Code: MIT (see `LICENSE`). Dataset: CC BY 4.0, credit to the original authors.
