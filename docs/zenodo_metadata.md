# Zenodo deposit: what to enter

Upload the files from `zenodo_package/` (built by `scripts/make_zenodo_package.py`) and fill the form with the values below.

## Files

| File | Content | Licence |
|---|---|---|
| `Article_Phishing_URL_CNN_BiLSTM.pdf` | Article draft (English, with Indonesian abstract on the last page) | CC BY 4.0 |
| `uas-deep-learning-phishing-url-v1.0-uas-code.zip` | Code, results, figures, documentation (git archive of release `v1.0-uas`) | MIT |
| `model_cnn_bilstm.keras` | Trained proposed model (Keras, seed 42) | MIT |
| `model_baseline_tfidf_lr.joblib` | Linear baseline: TF-IDF vectorizer and logistic regression | MIT |
| `PhiUSIIL_Phishing_URL_Dataset_CC-BY-4.0.zip` | Unmodified copy of the dataset archive from the UCI repository | CC BY 4.0 (Prasad and Chandra) |
| `SHA256SUMS.txt` | Checksums of the files above | n/a |

## Form fields

- Resource type: Software
- Title: Phishing URL Detection with CNN-BiLSTM versus Character N-gram Logistic Regression on Bare-Host URLs: Article Draft, Code and Models
- Authors: Nurhilmanny, Rizky Teguh; affiliation: Universitas Islam Negeri Sultan Maulana Hasanuddin Banten
- Version: v1.0-uas
- Language: English
- Licences: MIT (code and models) and CC BY 4.0 (article and dataset copy). Add both if the form allows several.
- Keywords: phishing detection, URL classification, character-level model, CNN-BiLSTM, shortcut learning, dataset artifact, PhiUSIIL
- Related works:
  - is supplement to (URL): https://github.com/MarioTeguh30/uas-deep-learning-phishing-url
  - references (DOI): 10.1016/j.cose.2023.103545 (the dataset paper)
- Access: open. Funding: none.

## Description (paste into the form)

Research artefacts for an individual project in the Deep Learning course (Universitas Islam Negeri Sultan Maulana Hasanuddin Banten). The project asks whether a character-level CNN-BiLSTM detects phishing URLs better than a character n-gram logistic regression once the URL scheme and the leading "www." are removed from the input, using the PhiUSIIL Phishing URL Dataset (UCI repository, CC BY 4.0). Data are split by domain (70/15/15) with seed 42.

Main results on the test split (35,236 URLs): the baseline reaches a macro-F1 of 0.9027 and the proposed CNN-BiLSTM 0.8997. All models detect every phishing URL that has a slash after the host, because no legitimate URL in the dataset has one. On bare-host URLs the macro-F1 is about 0.79 and phishing recall about 0.53 for both models. A paired bootstrap gives no evidence that the BiLSTM improves on the baseline.

Contents: the article draft, a snapshot of the code and results (release v1.0-uas, also on GitHub), the trained CNN-BiLSTM, the trained linear baseline, and an unmodified copy of the dataset archive with credit to its authors. The scripts in the code archive reproduce every table of the article.

Status: course assignment draft, not peer reviewed. Claude Code (model Claude Sonnet 5.5, Anthropic) assisted with code, analysis scripts, drafting and reference lookup; the use is disclosed in the article.

Safety note: the .keras and .joblib files are serialised objects. Load them only from a source you trust, such as this record, after checking SHA256SUMS.txt.

## Order of work

1. Create a new upload on Zenodo, upload the files, fill the form, click "Reserve DOI" and copy the DOI. Do not publish yet.
2. Give the DOI to the assistant. It rebuilds the article with the DOI, adds it to the README and CITATION.cff, commits, tags `v1.0-uas`, and rebuilds the package.
3. Replace the article PDF and code zip in the draft with the rebuilt files, check the preview, then publish.
