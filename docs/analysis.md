# Analysis

All numbers come from `results/*.json` and can be regenerated with the scripts in `scripts/`.
Single seed (42). Test macro-F1 is computed on the full test split (35,236 URLs) and, as a post-hoc
analysis, on bare-host URLs only (26,379 URLs; 95% intervals from 1,000 paired bootstrap resamples of the test URLs).

## Results table

| Model | Hidden layers | Parameters | Training time | Epochs | Test macro-F1 | Bare-host macro-F1 |
|---|---|---|---|---|---|---|
| Baseline: char 1-4-gram TF-IDF + logistic regression | 0 (linear) | 200,001 | 22 s | n/a | 0.9027 | 0.7931 |
| Proposed: Embedding, Conv1D, BiLSTM, Dense | 3 | 88,769 | 518 s | 10 | 0.8997 | 0.7888 |
| Variation 1: BiLSTM replaced by a second Conv1D | 3 | 39,169 | 96 s | 8 | 0.8988 | 0.7908 |
| Variation 2: BiLSTM replaced by a one-directional LSTM | 3 | 51,649 | 199 s | 5 | 0.8918 | 0.7774 |
| Variation 3: Conv1D removed (BiLSTM, Dense) | 2 | 62,081 | 864 s | 10 | 0.8942 | 0.7717 |

Training time was measured on a 12-core CPU (TensorFlow has no GPU support on native Windows).
Variation 3 has two hidden layers and is an ablation, not a candidate for the three-layer requirement.

## Which layer matters most

Evidence is limited to the two layers that were removed or replaced. The embedding and the dense layer were not ablated.

| Change from the proposed model | Test macro-F1 | Bare-host macro-F1 |
|---|---|---|
| Remove Conv1D | -0.0055 | -0.0171 |
| BiLSTM to one-directional LSTM | -0.0079 | -0.0114 |
| BiLSTM to a second Conv1D | -0.0009 | +0.0020 |

On bare-host URLs the intervals for the difference to the baseline are: Conv1D removed -0.027 to -0.017, LSTM -0.020 to -0.011,
second Conv1D -0.007 to +0.002 and proposed model -0.009 to +0.0001. The first two lie entirely below zero.

Removing the convolution costs 0.0055 on the full test split and 0.0171 on bare-host URLs; making the LSTM one-directional costs 0.0079 and 0.0114.
The order of these two changes differs between the two views, so the data do not rank them against each other.
Both cost more than replacing the BiLSTM with a second Conv1D (less than 0.002 on either view), so the recurrent layer is the one the model needs least,
and the convolution contributes more than the recurrent layer.
A caveat applies: the BiLSTM-only model had not converged after 10 epochs (validation loss still falling), so part of its gap may come from slower convergence and not from a limit of the architecture.

## Overfitting and underfitting (figures/loss_curves.png)

| Model | Final train loss | Best validation loss | Reading |
|---|---|---|---|
| CNN-BiLSTM | 0.234 | 0.252 (epoch 7, flat after) | Small gap (0.018). Validation stops improving while training keeps falling, so mild overfitting starts around epoch 7. Capacity is not the limit. |
| CNN-CNN | 0.228 | 0.257 (epoch 4-7, flat) | Validation loss is flat from epoch 4 and rises slightly at epoch 8 while training keeps falling: mild overfitting, stopped by early stopping. |
| CNN-LSTM | 0.255 | 0.279 (epoch 3) | Validation loss rises from epoch 3 to 0.290 while training falls: clear overfitting. The best weights are restored. |
| BiLSTM only | 0.261 | 0.268 (epoch 10) | Both curves still falling at the epoch cap: underfitting, training stopped too early. |

Early stopping used patience 2 on validation loss with the best weights restored. The test split was not used for these decisions.

## Wrong predictions (CNN-BiLSTM, test split)

3,363 of 35,236 predictions are wrong: 2,833 phishing URLs scored as legitimate (false negatives) and 530 legitimate URLs scored as phishing (false positives).

Pattern 1, the dominant one: every false negative is a bare host. The model flags all 8,857 phishing URLs that have a slash after the host
(a trailing slash alone for 4,705 of them, a path or query for 4,152), so the slash is a shortcut that survives removing the scheme and `www.`. Recall on the 6,037 bare-host phishing URLs is 0.531.
Of the false negatives, 95.7% originally started with `www.`, against 41.7% of all phishing URLs, so these are phishing URLs written in the same form as every legitimate URL in the dataset.

Pattern 2: false positives (all legitimate by construction) contain more digits (3.8% of characters against 0.4% for legitimate test URLs overall) and use `.info`, `.net` and other less common top-level domains more often (`.com` is 39.6% of false positives against 51.4% of legitimate URLs). Subdomain depth does not separate them: false positives average 1.21 dots in the host against 1.16 for all legitimate URLs.

| URL (normalised) | True | Probability of phishing | Pattern and suspected cause |
|---|---|---|---|
| `daticho.ac.ug` | phishing | 0.007 | Academic top-level domain, looks like an institution. Suspected cause: in the training split, `.ac.` appears in 0.74% of legitimate hosts and 0.04% of phishing hosts. |
| `amurt.org.uk` | phishing | 0.009 | Same pattern: `.org.` appears in 1.73% of legitimate and 0.13% of phishing training hosts. |
| `characterthelight.jp` | phishing | 0.009 | Plain dictionary words, no surface cue. A character model has nothing to separate it from a legitimate name. |
| `bendigo-verification.com` | phishing | 0.371 | Brand name plus the word "verification"; the model is uncertain but the bare-host form pulls the score down. |
| `5858-7979.xyz` | legitimate | 0.99999 | Digits, hyphen and a `.xyz` top-level domain, a combination frequent among phishing URLs in training. |
| `doulmousi.asfalisinet.my-pro-office.gr` | legitimate | 0.9998 | Long host with a deep subdomain chain and hyphens, unlike the short bare hosts that dominate legitimate training URLs. |
| `wl500g.info` | legitimate | 0.9988 | Letters mixed with digits and a `.info` top-level domain. |

The suspected causes are interpretations from the URL strings and the training statistics. They were not tested by a controlled experiment, and the labels are those of the dataset.

## Are extra layers worth the cost?

| Comparison | Extra parameters | Extra training time | Gain in test macro-F1 |
|---|---|---|---|
| CNN-BiLSTM over CNN-CNN | +49,600 (2.3 times) | +422 s (5.4 times) | +0.0009 (bare host: -0.0020) |
| CNN-BiLSTM over the baseline | -111,232 | +496 s | -0.0030 |

No. Adding the BiLSTM over the convolutional pair buys less than 0.001 macro-F1 on the full test split and loses 0.002 on bare-host URLs,
for 2.3 times the parameters and 5.4 times the training time. The baseline is the best model on both views, although its advantage over
CNN-BiLSTM and CNN-CNN is within the bootstrap interval on bare-host URLs. The simplest adequate model here is the baseline,
and the cheapest neural model is CNN-CNN.

## Limitations

- One seed. The intervals reflect test-sample variation, not training variation.
- The dataset is easy to separate by form (see README); scores on other phishing data may differ.
- The bare-host subset was chosen after inspecting test errors.
- Two models reached the 10-epoch cap, so their results are for a fixed budget and may not be converged.
- The dense layer and embedding were not ablated.

## Second run with the same seed

A clean clone of the repository was run again on the same machine with seed 42 (`results/rerun/`). The baseline reproduced exactly; the neural models did not, most likely because floating-point order on the CPU is not fixed. The numbers above are from the first run, which also produced the released weights.

| Model | Test macro-F1 (run 1 / 2) | Bare-host macro-F1 (run 1 / 2) | Run 2, difference to baseline (95% CI) |
|---|---|---|---|
| Baseline | 0.9027 / 0.9027 | 0.793 / 0.793 | n/a |
| CNN-BiLSTM | 0.8997 / 0.9000 | 0.789 / 0.784 | -0.013 to -0.004 |
| CNN-CNN | 0.8988 / 0.9000 | 0.791 / 0.786 | -0.011 to -0.003 |
| CNN-LSTM | 0.8918 / 0.8961 | 0.777 / 0.785 | -0.013 to -0.004 |
| BiLSTM only | 0.8942 / 0.8946 | 0.772 / 0.765 | -0.033 to -0.023 |

Holds in both runs: the baseline is not beaten; a second Conv1D in place of the BiLSTM changes macro-F1 by less than 0.002; removing Conv1D costs at least 0.005.

Does not hold in both runs: that CNN-BiLSTM and CNN-CNN cannot be told apart from the baseline on bare hosts (in run 2 the baseline is ahead); the size of the cost of a one-directional LSTM; the early overfitting of CNN-LSTM (it ran 10 epochs in run 2).
