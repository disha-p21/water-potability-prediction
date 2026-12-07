<div align="center">

<!-- Animated SVG Hero Banner -->
<img src="assets/hero-banner.svg" width="100%" alt="Water Potability Prediction & Screening Banner" />

<br/><br/>

<!-- Tech Stack & Verification Badges -->
<a href="https://github.com/disha-p21/water-potability-prediction/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/disha-p21/water-potability-prediction/tests.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI%20Tests&color=10B981" alt="CI Tests"/></a>
<img src="https://img.shields.io/badge/Python-3.13-0EA5E9?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.13"/>
<img src="https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="scikit-learn 1.9.1"/>
<img src="https://img.shields.io/badge/Streamlit-1.68.0-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit 1.68.0"/>
<img src="https://img.shields.io/badge/Pytest-10%20Passing-22C55E?style=for-the-badge&logo=pytest&logoColor=white" alt="10 Tests Passing"/>
<a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-6366F1?style=for-the-badge" alt="MIT License"/></a>

<br/><br/>

**Is this water safe to drink?**
*A leak-free machine-learning screen that pairs 5-fold cross-validated models with hard **BIS IS 10500:2012** & **US EPA** drinking-water limits.*

<br/>

[Overview](#-overview) •
[Headline KPIs](#-headline-kpis) •
[Model Benchmarks](#-model-benchmarks) •
[Visual Gallery](#-visual-gallery) •
[Architecture](#-architecture--methodology) •
[Screening App](#-streamlit-screening-app) •
[Quick Start](#-quick-start) •
[Limitations](#-limitations--future-scope)

</div>

<br/>

> [!CAUTION]
> **Screening aid, not a safety certificate.** No ML prediction proves water is safe to drink. Drinking water must always be tested by an accredited laboratory against **BIS IS 10500:2012**.

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 🌊 Overview

Determining whether water is potable requires evaluating multiple chemical and physical parameters together without falling into common ML evaluation traps. This project delivers an **honest, reproducible, zero-leakage pipeline**:

- **Audits & Cleans** **3,276** water samples across **9** physicochemical measurements (handling missingness, invalid pH bounds, and `61% / 39%` class imbalance).
- **Exposes Label Reality** by comparing dataset labels directly against **BIS IS 10500** and **US EPA** regulatory limits.
- **Benchmarks 6 Models** (Majority Baseline, Logistic Regression, Decision Tree, Random Forest, SVM RBF, and Gradient Boosting) inside strict fold-isolated scikit-learn pipelines.
- **Tunes Safety Thresholds** on out-of-fold predictions (`0.60` safety-first cutoff) so dangerous false positives are minimized.
- **Ships an Interactive App** in Streamlit supporting single-sample screening, percentile out-of-range warnings, batch CSV uploads, and full model diagnostics.

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 📊 Headline KPIs

<p align="center">
  <img src="assets/kpi-cards.svg" width="100%" alt="Animated Project KPIs Dashboard" />
</p>

### Key Scientific Takeaways
- **~64% accuracy is the honest ceiling** on this dataset — every individual feature correlates with `Potability` at `|r| < 0.04`. Published `90%+` scores on this dataset typically leak test information via pre-split oversampling (SMOTE) or pre-split imputation.
- **Dataset labels contradict real safety standards:** **99.7%** of rows labelled potable exceed the IS 10500 permissible limit for dissolved solids (`2,000 mg/L`), and **97.2%** exceed the chloramine limit (`4 mg/L`).
- **Sulfate and pH carry the strongest signal** under permutation importance, followed by `Solids`, `Chloramines`, and `Hardness`.

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 🏆 Model Benchmarks

Evaluated on the untouched **656-sample** stratified test set (`threshold = 0.50`). Model selection is driven exclusively by **5-fold cross-validated F1** on the `2,620`-sample training split.

| Model | CV F1 | Accuracy | Precision | Recall | Test F1 | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline (always "not potable") | `0.000` | `0.610` | `0.000` | `0.000` | `0.000` | `0.500` |
| Logistic Regression | `0.418` | `0.530` | `0.422` | `0.547` | `0.476` | `0.549` |
| Decision Tree | `0.511` | `0.543` | `0.433` | **0.559** | `0.488` | `0.599` |
| Random Forest | `0.559` | `0.642` | `0.545` | `0.492` | `0.517` | `0.660` |
| **SVM (RBF) — Selected** | **0.574** | **0.645** | **0.572** | `0.355` | `0.439` | `0.644` |
| Gradient Boosting | `0.525` | **0.645** | `0.551` | `0.488` | **0.518** | **0.662** |

### 🎯 SVM (RBF) Operating Thresholds (Out-of-Fold Tuned)

| Operating Mode | Cut-off | Test Precision | Test Recall | False "Potable" Calls |
| :--- | :---: | :---: | :---: | :---: |
| Default Probability | `0.50` | `57.2%` | `35.5%` | `68` |
| F1-Optimal (OOF) | `0.32` | `44.4%` | **68.0%** | `218` |
| **🛡️ Safety-First (App Default)** | **0.60** | **65.9%** | `21.1%` | **28** |

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 🎨 Visual Gallery

<table>
  <tr>
    <td width="50%" align="center">
      <img src="reports/figures/06_model_comparison.png" width="100%" alt="Model Comparison"/>
      <br/><sub><b>Model Performance Comparison</b> — CV F1 vs Test Metrics</sub>
    </td>
    <td width="50%" align="center">
      <img src="reports/figures/08_roc.png" width="100%" alt="ROC Curves"/>
      <br/><sub><b>ROC Curves</b> — Discrimination ceiling (~0.66 AUC)</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="reports/figures/09_feature_importance.png" width="100%" alt="Feature Importance"/>
      <br/><sub><b>Feature Importance</b> — Sulfate &amp; pH lead permutation signal</sub>
    </td>
    <td width="50%" align="center">
      <img src="reports/figures/05_label_vs_standards.png" width="100%" alt="Labels vs Standards"/>
      <br/><sub><b>Dataset Labels vs BIS IS 10500</b> — 99.7% TDS &amp; 97.2% Chloramine clash</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="reports/figures/07_confusion_matrices.png" width="96%" alt="Confusion Matrices"/>
      <br/><sub><b>Confusion Matrices</b> — Error trade-offs across all 5 trained models</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="reports/figures/10_threshold.png" width="85%" alt="Threshold Curve"/>
      <br/><sub><b>Threshold Analysis</b> — Precision vs Recall trade-off justifying the 0.60 safety cutoff</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>🔍 Expand Exploratory Data Analysis Gallery (4 Additional Charts)</b></summary>
<br/>
<table>
  <tr>
    <td width="50%" align="center">
      <img src="reports/figures/01_class_balance.png" width="100%" alt="Class Balance"/>
      <br/><sub><b>Class Balance</b> — 1,998 Not Potable (61%) vs 1,278 Potable (39%)</sub>
    </td>
    <td width="50%" align="center">
      <img src="reports/figures/03_correlation.png" width="100%" alt="Correlation Matrix"/>
      <br/><sub><b>Feature Correlation Heatmap</b> — Weak linear correlation (|r| &lt; 0.04)</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="reports/figures/02_distributions.png" width="100%" alt="Feature Distributions"/>
      <br/><sub><b>Feature Distributions</b> — Histograms &amp; missingness profile</sub>
    </td>
    <td width="50%" align="center">
      <img src="reports/figures/04_boxplots.png" width="100%" alt="Feature Boxplots"/>
      <br/><sub><b>Class-Conditional Boxplots</b> — Overlapping medians across potable classes</sub>
    </td>
  </tr>
</table>
</details>

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## ⚙️ Architecture & Methodology

<p align="center">
  <img src="assets/pipeline-flow.svg" width="100%" alt="Animated Leak-Free ML Pipeline Flow" />
</p>

- **Zero Leakage Guarantee:** Splitting occurs *before* any preprocessing. `SimpleImputer(strategy="median")` and `StandardScaler` fit exclusively inside each training fold (`tests/test_pipeline.py` asserts this).
- **Imbalance Without Synthetic Contamination:** Uses `class_weight="balanced"` instead of SMOTE so no synthetic interpolations bleed across validation folds.
- **Safety-First Calibration:** Selects the lowest out-of-fold probability threshold achieving `≥ 70%` precision (`0.5954` → `0.60`).

### 🧭 Hybrid Screening Decision Logic

```mermaid
flowchart LR
    A["Water Sample (9 Features)"] --> B{"Any BIS IS 10500 / US EPA<br/>Limit Exceeded?"}
    B -- Yes --> C["🔴 NOT POTABLE<br/>Hard regulatory override"]
    B -- No --> D["SVM (RBF) Probability p"]
    D --> E{"p ≥ 0.60<br/>Safety Threshold?"}
    E -- Yes --> F["🟢 LIKELY POTABLE<br/>All limits pass + high confidence"]
    E -- No --> G["🟡 UNCERTAIN<br/>Lab test required"]

    style C fill:#3b0d16,stroke:#fb7185,color:#fecdd3
    style F fill:#072e24,stroke:#34d399,color:#d1fae5
    style G fill:#332408,stroke:#fbbf24,color:#fef3c7
```

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 🧪 Dataset & Regulatory Standards

Source: `data/water_potability.csv` (**3,276** rows × **9** features + `Potability` label · `0` duplicate rows).

| Feature | Unit | Missing Values | Dataset Median | IS 10500 Acceptable / Permissible |
| :--- | :---: | :---: | :---: | :---: |
| `ph` | — | `491` (`15.0%`) | `7.04` | `6.5 – 8.5` |
| `Hardness` | `mg/L` | `0` | `197` | `200 / 600` |
| `Solids` (TDS) | `ppm` | `0` | `20,928` | `500 / 2,000` |
| `Chloramines` | `ppm` | `0` | `7.13` | `4.0` |
| `Sulfate` | `mg/L` | `781` (`23.8%`) | `333` | `200 / 400` |
| `Conductivity` | `μS/cm` | `0` | `422` | *Not specified* |
| `Organic_carbon` | `ppm` | `0` | `14.2` | *Not specified* |
| `Trihalomethanes` | `μg/L` | `162` (`4.9%`) | `66.6` | `80` *(US EPA)* |
| `Turbidity` | `NTU` | `0` | `3.96` | `1 / 5` |

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 🖥️ Streamlit Screening App

Launch the interactive dashboard locally:

```bash
streamlit run app.py
```

<table>
  <tr>
    <td width="50%" align="center">
      <img src="reports/screenshots/app_input_form.png" width="100%" alt="Streamlit Input Form"/>
      <br/><sub><b>Single Sample Input</b> — Auto-fills blanks with training medians &amp; flags 1st–99th percentile outliers</sub>
    </td>
    <td width="50%" align="center">
      <img src="reports/screenshots/app_model_report.png" width="100%" alt="Streamlit Model Report Tab"/>
      <br/><sub><b>Model Report Tab</b> — Live comparison table, metrics &amp; diagnostics</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="reports/screenshots/app_result_not_potable.png" width="90%" alt="Screening Result Not Potable"/>
      <br/><sub><b>Hybrid Screening Output</b> — Per-parameter IS 10500 / US EPA compliance table alongside ML verdict</sub>
    </td>
  </tr>
</table>

### ⚡ Command-Line Inference

```bash
cd src
# Single JSON sample
python -m wq.predict '{"ph":7.2,"Hardness":150,"Solids":400,"Chloramines":2,"Sulfate":150,"Conductivity":350,"Organic_carbon":2,"Trihalomethanes":40,"Turbidity":0.8}'

# Or screen a JSON file / batch CSV
python -m wq.predict --csv ../data/water_potability.csv --out ../screening_results.csv
```

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 🚀 Quick Start

```bash
git clone https://github.com/disha-p21/water-potability-prediction.git
cd water-potability-prediction

python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m pytest -q tests            # Run all 10 integrity & pipeline tests
streamlit run app.py                  # Launch interactive screening web app
```

<details>
<summary><b>📓 Notebook, Retraining &amp; Repository Layout</b></summary>

```bash
# Open the full documented analysis notebook
jupyter notebook notebooks/Water_Quality_Prediction.ipynb

# Optional: retrain all models (~1–2 min) and regenerate models/ artefacts
cd src && python -m wq.train
```

```text
water-potability-prediction/
├── .streamlit/config.toml              # Dark-ocean Streamlit UI theme
├── assets/                             # Animated SVG banners, KPIs & architecture graphics
├── data/water_potability.csv           # Dataset (3,276 × 10)
├── notebooks/
│   └── Water_Quality_Prediction.ipynb  # Documented, executed analysis notebook
├── src/wq/
│   ├── __init__.py                     # Clean package API exports
│   ├── config.py                       # Paths, feature list, input bounds
│   ├── modeling.py                     # Leak-free pipelines & hyperparameter grids
│   ├── train.py                        # CV tuning, selection, thresholds, importance
│   ├── guidelines.py                   # BIS IS 10500 / US EPA limit checks & compliance summary
│   └── predict.py                      # Single/batch validated inference & CLI
├── app.py                              # Streamlit app: presets, limit chart, batch CSV, report
├── models/                             # 5 tuned pipelines, best_model.joblib, metrics.json
├── reports/
│   ├── figures/                        # 10 analytical charts
│   ├── screenshots/                    # Streamlit app UI screenshots
│   └── model_comparison.csv
├── tests/test_pipeline.py              # 10 tests: split, leakage, guidelines, batch, CLI, app
├── .github/workflows/tests.yml         # Automated CI test workflow on push & PR
├── pyproject.toml                      # Package metadata, pytest config & wq-predict entrypoint
├── requirements.txt
└── LICENSE
```

</details>

<details>
<summary><b>💡 Answers to Guiding Project Questions</b></summary>
<br/>

| Question | Answer |
| :--- | :--- |
| **Which columns have missing values, and how are they handled without leakage?** | `Sulfate` (`23.8%`), `ph` (`15.0%`), and `Trihalomethanes` (`4.9%`). Imputed with `SimpleImputer(strategy="median")` inside each CV/training pipeline so test statistics never leak. |
| **Are classes balanced, and how does that affect metrics?** | No (`61%` not potable / `39%` potable). A trivial majority classifier scores `61%` accuracy, so evaluation focuses on **F1, precision, recall, and ROC-AUC**. |
| **Which model achieves the best F1 or precision/recall balance?** | On the test set at `0.50`, **Gradient Boosting** (`0.518`) and **Random Forest** (`0.517`) lead F1. By 5-fold CV F1, **SVM (RBF)** leads (`0.574`) and reaches `0.537` test F1 at its OOF-optimal threshold (`0.32`). |
| **Which features matter most?** | **Sulfate** and **pH** carry the largest permutation importance, followed by **Solids**, **Chloramines**, and **Hardness**. Signal across all features is weak and non-linear. |

</details>

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## ⚠️ Limitations & Future Scope

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🧱 Current Limitations</h3>
      <ol>
        <li><b>Synthetic/Ambiguous Labels:</b> Most "potable" rows violate BIS IS 10500 limits, so the classifier models dataset labels rather than true potability.</li>
        <li><b>Weak Predictive Signal:</b> Maximum test ROC-AUC is ~<code>0.66</code>.</li>
        <li><b>Missing Critical Hazards:</b> Lacks microbial (<i>E. coli</i>, coliform), heavy metal (arsenic, lead), nitrate, and fluoride measurements.</li>
        <li><b>No Provenance:</b> No sampling location, water source, or timestamp; units like <code>ppm</code> vs <code>mg/L</code> are ambiguous.</li>
      </ol>
    </td>
    <td width="50%" valign="top">
      <h3>🚀 Future Roadmap</h3>
      <ul>
        <li>Train on verified Indian field datasets (<b>CPCB</b>, <b>Jal Jeevan Mission</b>) with microbial &amp; heavy-metal readings.</li>
        <li>Add probability calibration &amp; per-sample <b>SHAP</b> explanations.</li>
        <li>Stream live <b>pH, TDS &amp; turbidity</b> from low-cost IoT sensors with instant alerts.</li>
        <li>Build Hindi / regional-language UI &amp; offline mobile PWA for field workers.</li>
        <li>Add data-drift monitoring and periodic lab-verified retraining.</li>
      </ul>
    </td>
  </tr>
</table>

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 🙏 Acknowledgements

- **VOIS for Tech × AICTE** Internship Programme · Major Project · Batch 2 (2026–27)
- **Kaggle** Water Potability Dataset (`3,276` samples)
- **Regulatory Benchmarks:** BIS IS 10500:2012, US EPA National Drinking Water Regulations, WHO Guidelines for Drinking-water Quality

<br/>

<p align="center">
  <img src="assets/footer-wave.svg" width="100%" alt="Footer Wave Banner" />
</p>
