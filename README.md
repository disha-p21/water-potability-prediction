<div align="center">

# 💧 Water Potability Prediction & Screening

**Is this water safe to drink? A leak-free machine-learning screen that checks every answer against the BIS IS 10500 drinking-water standard.**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9-F7931E?logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?logo=streamlit&logoColor=white)
![Tests](https://img.shields.io/badge/tests-6%20passing-2F7D3A)
![License](https://img.shields.io/badge/license-MIT-blue)

VOIS for Tech × AICTE · Major Project · Batch 2 (2026–27) · **Disha Pandey**

</div>

---

> **Screening aid, not a safety certificate.** No prediction from this project proves water is safe to drink. Drinking water must be tested by an accredited laboratory against IS 10500:2012.

## Table of contents
1. [Overview](#overview)
2. [Key results](#key-results)
3. [Dataset](#dataset)
4. [Method](#method)
5. [Screening app](#screening-app)
6. [Quick start](#quick-start)
7. [Project structure](#project-structure)
8. [Answers to the guiding questions](#answers-to-the-guiding-questions)
9. [Limitations](#limitations)
10. [Future scope](#future-scope)
11. [Acknowledgements](#acknowledgements)

## Overview

Whether water is potable depends on several chemical and physical measurements acting together. This project:

- **Explores and cleans** 3,276 water samples with 9 measurements each, handling missing values, duplicates and class imbalance.
- **Visualises** class balance, distributions, correlations and how the labels compare with real standards.
- **Trains and tunes** a majority baseline, Logistic Regression, Decision Tree, Random Forest, SVM and Gradient Boosting on one leak-free pipeline.
- **Evaluates** them on accuracy, precision, recall, F1, ROC-AUC, confusion matrices and feature importance.
- **Ships a Streamlit app** that pairs the model with a rule-based IS 10500 / US EPA limit check.

## Key results

Held-out test set: 656 samples, threshold 0.5. The model was selected by **5-fold cross-validated F1** on the training data, never by test score.

| Model | CV F1 | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|---|
| Baseline (always "not potable") | 0.000 | 0.610 | 0.000 | 0.000 | 0.000 | 0.500 |
| Logistic Regression | 0.418 | 0.530 | 0.422 | 0.547 | 0.476 | 0.549 |
| Decision Tree | 0.511 | 0.543 | 0.433 | 0.559 | 0.488 | 0.599 |
| Random Forest | 0.559 | 0.642 | 0.545 | 0.492 | 0.517 | 0.660 |
| **SVM (RBF), selected** | **0.574** | 0.645 | 0.572 | 0.355 | 0.439 | 0.644 |
| Gradient Boosting | 0.525 | 0.645 | 0.551 | 0.488 | 0.518 | 0.662 |

Decision thresholds for the selected SVM, chosen on out-of-fold training predictions:

| Threshold | Cut-off | Precision | Recall | False "potable" calls |
|---|---|---|---|---|
| Default | 0.50 | 57% | 36% | 68 |
| F1-optimal | 0.32 | 44% | 68% | 218 |
| **Safety-first (used by the app)** | **0.60** | **66%** | 21% | **28** |

Headline findings:
- About **64% accuracy is the honest ceiling** here. Every feature correlates with the label at |r| < 0.04. Published 90%+ results on this dataset usually leak test data through oversampling or imputation done before the split.
- **The labels contradict real standards.** 99.7% of rows labelled potable exceed the IS 10500 permissible limit for dissolved solids (2,000 mg/L), and 97.2% exceed the chloramine limit (4 mg/L).
- **Sulfate and pH carry the most signal** (permutation importance), followed by dissolved solids, chloramines and hardness.

<p align="center">
  <img src="reports/figures/06_model_comparison.png" width="80%" alt="Test-set metrics for each model">
</p>
<p align="center">
  <img src="reports/figures/07_confusion_matrices.png" width="100%" alt="Confusion matrices for five models">
</p>

## Dataset

`data/water_potability.csv`: 3,276 rows, 9 numeric features plus the `Potability` label (0 = not potable, 1 = potable).

| Feature | Unit | Missing | Dataset median | IS 10500 acceptable / permissible |
|---|---|---|---|---|
| ph | — | 491 (15.0%) | 7.04 | 6.5 – 8.5 |
| Hardness | mg/L | 0 | 197 | 200 / 600 |
| Solids (TDS) | ppm | 0 | 20,928 | 500 / 2,000 |
| Chloramines | ppm | 0 | 7.13 | 4.0 |
| Sulfate | mg/L | 781 (23.8%) | 333 | 200 / 400 |
| Conductivity | μS/cm | 0 | 422 | not specified |
| Organic_carbon | ppm | 0 | 14.2 | not specified |
| Trihalomethanes | μg/L | 162 (4.9%) | 66.6 | 80 (US EPA) |
| Turbidity | NTU | 0 | 3.96 | 1 / 5 |

Class balance: 1,998 not potable (61%) and 1,278 potable (39%). No duplicate rows.

## Method

```
raw CSV ─► drop duplicates, pH outside 0–14 → missing
        ─► stratified 80/20 split (random_state=42)          ← split BEFORE any imputation
        ─► Pipeline: SimpleImputer(median) → StandardScaler* → model
        ─► GridSearchCV, 5-fold StratifiedKFold, scoring = F1   (*scaling for LR and SVM)
        ─► select by CV F1 → thresholds from out-of-fold predictions
        ─► test once: metrics, confusion matrices, permutation importance
        ─► save models/*.joblib + models/metrics.json
```

- **No leakage:** imputation medians and scaling statistics are learned inside each training fold only. A test asserts this.
- **Imbalance:** `class_weight="balanced"` rather than SMOTE, so no synthetic samples cross into validation folds.
- **Safety-first threshold:** wrongly calling unsafe water potable is the dangerous error, so the app uses the lowest threshold that reaches ≥70% precision on out-of-fold training predictions.

## Screening app

```bash
streamlit run app.py
```

| Single sample | Model report |
|---|---|
| <img src="reports/screenshots/app_input_form.png" alt="Input form"> | <img src="reports/screenshots/app_model_report.png" alt="Model report tab"> |

<img src="reports/screenshots/app_result_not_potable.png" alt="Result: not potable, with per-limit table">

How the verdict is decided:

| Verdict | Rule |
|---|---|
| 🔴 **Not potable** | any IS 10500 / EPA limit is exceeded |
| 🟢 **Likely potable** | every limit passes **and** model probability ≥ safety threshold (0.60) |
| 🟡 **Uncertain, lab test required** | anything else |

The app also validates inputs, fills blank readings with training medians, warns when a reading falls outside the training data's 1st–99th percentile, and accepts batch CSV uploads.

Predict from the command line:

```bash
cd src
python -m wq.predict '{"ph":7.2,"Hardness":150,"Solids":400,"Chloramines":2,"Sulfate":150,"Conductivity":350,"Organic_carbon":2,"Trihalomethanes":40,"Turbidity":0.8}'
```

## Quick start

```bash
git clone https://github.com/<your-username>/water-potability-prediction.git
cd water-potability-prediction
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m pytest -q tests                  # 6 tests
streamlit run app.py                       # open the app
jupyter notebook notebooks/Water_Quality_Prediction.ipynb
cd src && python -m wq.train               # optional: retrain (~1–2 min), rewrites models/
```

## Project structure

```
water-potability-prediction/
├── data/water_potability.csv           # dataset (3,276 × 10)
├── notebooks/
│   └── Water_Quality_Prediction.ipynb  # documented, executed analysis (main deliverable)
├── src/wq/
│   ├── config.py                       # paths, feature list, input ranges
│   ├── modeling.py                     # leak-free pipelines + hyperparameter grids
│   ├── train.py                        # tuning, selection, thresholds, importance, artefacts
│   ├── guidelines.py                   # IS 10500 / US EPA limit checks
│   └── predict.py                      # validated inference + combined verdict (CLI)
├── app.py                              # Streamlit app: single sample, batch CSV, model report
├── models/                             # 5 tuned pipelines, best_model.joblib, metrics.json
├── reports/
│   ├── figures/                        # 10 charts used in the notebook and slides
│   ├── screenshots/                    # app screenshots
│   └── model_comparison.csv
├── tests/test_pipeline.py              # 6 tests: split, leakage, guidelines, validation, API, metrics
├── .github/workflows/tests.yml         # runs the tests on every push
├── requirements.txt
└── LICENSE
```

## Answers to the guiding questions

| Question | Answer |
|---|---|
| Which columns have missing values, and how are they handled without leaking test data? | Sulfate (23.8%), pH (15.0%) and Trihalomethanes (4.9%). They are filled with the median inside each pipeline, so medians come from training folds only. |
| Are the classes balanced, and how does that affect the metrics? | No: 61% / 39%. A model that always says "not potable" scores 61% accuracy, so we focus on F1, precision, recall and ROC-AUC. |
| Which model has the best F1 or precision/recall balance? | On the test set, Gradient Boosting (0.518) and Random Forest (0.517). By cross-validation the SVM is best (0.574), and with an F1-optimal threshold it reaches 0.537. |
| Which features matter most in the tree models? | pH and Sulfate, then Hardness, Chloramines and Solids. The signal is weak and non-linear. |
| What are the main limitations? | See below. |

## Limitations

1. **The labels are not real-world safety.** Most "potable" rows break IS 10500 limits, so the model learns this dataset's labels, not drinking-water safety.
2. **Weak signal.** ROC-AUC is at most about 0.66.
3. **Missing parameters.** There are no microbial (E. coli, coliform), heavy-metal (arsenic, lead), nitrate or fluoride readings, which are the main real-world hazards.
4. **No context.** There is no source, location or time for any sample, and the units are partly ambiguous (ppm vs mg/L).

## Future scope

- Train on Indian field data (CPCB, Jal Jeevan Mission) that includes microbial and chemical contaminants.
- Calibrate probabilities and add per-sample SHAP explanations.
- Stream pH, TDS and turbidity from low-cost IoT sensors, with real-time alerts.
- Build a Hindi and regional-language UI and an offline mobile build for field workers.
- Add drift monitoring and retraining on lab-verified samples.

## Acknowledgements

- VOIS for Tech × AICTE internship programme, Batch 2 (2026–27)
- Water potability dataset (Kaggle)
- Standards: BIS IS 10500:2012, US EPA National Drinking Water Regulations, WHO Guidelines for Drinking-water Quality

## License

[MIT](LICENSE) © 2026 Disha Pandey
