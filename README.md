# CNN-BiLSTM versus Character N-gram Logistic Regression for Phishing URL Detection on Bare-Host URLs

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25520645.svg)](https://doi.org/10.5281/zenodo.25520645)

Indonesian title: Perbandingan CNN-BiLSTM dan Regresi Logistik N-gram Karakter untuk Deteksi URL Phishing Host Polos.

Individual research project for the Deep Learning final exam (UAS), UIN Sultan Maulana Hasanuddin Banten, 7th semester, lecturer Ahmad Tabrani.
Author: Rizky Teguh Nurhilmanny.

Status: experiments, analysis, article draft and release `v1.0-uas` finished. Archive with article, code snapshot, model weights and dataset copy: https://doi.org/10.5281/zenodo.25520645.

## Research question

Once the cues that make the dataset easy (the `https://` scheme and the leading `www.`) are removed, does a CNN-BiLSTM still detect phishing URLs better than a character n-gram logistic regression baseline?

Answer in this study: no evidence that it does. See [docs/analysis.md](docs/analysis.md). The article draft is in `article/`.

## Dataset

PhiUSIIL Phishing URL Dataset, UCI Machine Learning Repository #967, licensed CC BY 4.0.
Prasad and Chandra, Computers & Security, 2024, DOI 10.1016/j.cose.2023.103545.
235,795 rows (134,850 legitimate, 100,945 phishing); 235,370 after removing 425 duplicate URLs.

Known property that shapes the study: every legitimate URL starts with `www.` and has no path or query, while 41.5% of phishing URLs start with `www.`, 59.7% have a slash after the host (31.3% only a trailing slash, 28.4% a path or query) and no legitimate URL has one. Removing the scheme and `www.` lowers a character n-gram logistic regression from 0.9954 to 0.9007 accuracy on a 60,000 row sample, but a slash after the host remains a perfect cue for phishing, which is why a bare-host evaluation is added.

Labels in this project: 1 = phishing, 0 = legitimate (the original file uses the opposite).

## Method

- Split: 70/15/15 grouped by domain (no domain appears in two splits), seed 42. Test is used once, in `scripts/evaluate_test.py`; the bare-host evaluation was added afterwards and is post-hoc.
- Input: normalised URL (scheme and leading `www.` removed), first 128 characters as ASCII codes.
- Baseline: character 1-4-gram TF-IDF (200,000 features) and logistic regression.
- Proposed: Embedding(32), Conv1D(64, k=5), MaxPooling(2), BiLSTM(64), Dense(64), Dropout(0.3), Dense(1, sigmoid). Figure: `figures/architecture_cnn_bilstm.png`; layer tables: `results/architecture_tables.md`.
- Variations (everything else fixed): second Conv1D instead of BiLSTM; one-directional LSTM instead of BiLSTM; Conv1D removed.
- Training: Adam 1e-3, batch 256, up to 10 epochs, early stopping on validation loss (patience 2, best weights restored), seed 42, CPU.

## Results (test split, seed 42)

| Model | Parameters | Test macro-F1 | Test precision (macro) | Test recall (macro) | Bare-host macro-F1 |
|---|---|---|---|---|---|
| Baseline TF-IDF + logistic regression | 200,001 | **0.9027** | 0.9218 | 0.8941 | **0.7931** |
| CNN-BiLSTM (proposed) | 88,769 | 0.8997 | 0.9164 | 0.8919 | 0.7888 |
| CNN-CNN | 39,169 | 0.8988 | 0.9124 | 0.8919 | 0.7908 |
| CNN-LSTM | 51,649 | 0.8918 | 0.9044 | 0.8853 | 0.7774 |
| BiLSTM only | 62,081 | 0.8942 | 0.9151 | 0.8854 | 0.7717 |

Confusion matrices, loss curves (`figures/loss_curves.png`), error analysis, cost-benefit discussion and limitations are in [docs/analysis.md](docs/analysis.md); raw numbers are in `results/`.

## Reproduce

Python 3.12.3; library versions are pinned in `requirements.txt`. TensorFlow has no GPU support on native Windows, so training ran on CPU (about 30 minutes for all four neural models on a 12-core laptop).

```powershell
pip install -r requirements.txt
python scripts/download_data.py
python scripts/preprocess.py
python scripts/baseline.py
python scripts/train_models.py
python scripts/evaluate_test.py
python scripts/error_analysis.py
python scripts/eval_bare_host.py
python scripts/make_architecture_figure.py
```

Neural results differ between runs, even on the same machine, because oneDNN floating-point order is not fixed. A second run from a clean clone reproduced the baseline exactly and moved neural test macro-F1 by up to 0.004; on bare-host URLs it put the baseline ahead of every neural model. Both runs are compared in [docs/analysis.md](docs/analysis.md), and the raw files are in `results/rerun/`.

## Repository layout

```
scripts/    download, preprocess, baseline, training, evaluation, analysis, figures
results/    metrics, training histories, error lists, architecture tables
figures/    architecture and loss curves
docs/       analysis
logs/       training log
data/raw/   ignored by git
```

## What worked, what failed, limitations

Worked: the domain-grouped split with a recorded seed, the paired bootstrap that stopped a 0.003 gap from being read as a win, and the bare-host evaluation that exposed the path shortcut.
Failed: the original expectation that a recurrent layer would help. The BiLSTM costs 2.3 times the parameters and 5.4 times the training time of the CNN-CNN variant for no measurable gain.
Limitations: one seed; an easy-by-form dataset; a post-hoc subset; two models stopped at the epoch cap; dense layer and embedding not ablated; model comparison on one dataset only.

## Ideas for a thesis

1. Build a phishing set where legitimate URLs also have paths and queries, then repeat the comparison without a format shortcut.
2. Add host-level features such as certificate age or page content, because bare-host URL strings alone reached only 0.53 recall on phishing.
3. Test whether pretrained character or subword encoders beat the baseline on bare-host URLs, with several seeds and confidence intervals.

## How to cite

See `CITATION.cff`. Archive DOI: 10.5281/zenodo.25520645. The article is a course assignment draft and has not been peer reviewed.

## License

Code: MIT (see `LICENSE`). Dataset: CC BY 4.0, credit to the original authors.
