<div align="center">

<!-- Animated SVG Hero Banner -->
<img src="assets/hero-banner.svg" width="100%" alt="Water Potability Prediction & Screening Banner" />

<br/><br/>

<!-- Tech Stack & Verification Badges -->
<a href="https://disha-water-potability.streamlit.app/"><img src="https://img.shields.io/badge/🚀_Live_App-Launch_Screener-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Streamlit App"/></a>
<a href="https://github.com/disha-p21/water-potability-prediction/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/disha-p21/water-potability-prediction/tests.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI%20%2B%20Ruff&color=10B981" alt="CI Tests"/></a>
<img src="https://img.shields.io/badge/Python-3.13-0EA5E9?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.13"/>
<img src="https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="scikit-learn 1.9.1"/>
<img src="https://img.shields.io/badge/Streamlit-1.68.0-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit 1.68.0"/>
<img src="https://img.shields.io/badge/Plotly-7.2.0-3F4F75?style=for-the-badge&logo=plotly&logoColor=white" alt="Plotly 7.2.0"/>
<img src="https://img.shields.io/badge/Pytest-47%20Passing-22C55E?style=for-the-badge&logo=pytest&logoColor=white" alt="47 Tests Passing"/>
<img src="https://img.shields.io/badge/Docker-Spaces%20Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker Ready"/>
<a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-6366F1?style=for-the-badge" alt="MIT License"/></a>

<br/><br/>

**Is this water safe to drink?**
*An 8-page interactive Plotly + Streamlit screening platform pairing a leak-free ML pipeline with hard **BIS IS 10500:2012** & **US EPA** drinking-water limits.*

<br/>

> **🌐 Live Deployment:** [**disha-water-potability.streamlit.app**](https://disha-water-potability.streamlit.app/) — *Try single-sample screening, batch CSV upload, interactive threshold tuning & the Benchmark Lab directly in your browser.*

<br/>

[Live Demo](https://disha-water-potability.streamlit.app/) •
[Overview](#-overview) •
[Headline KPIs](#-headline-kpis) •
[Benchmarks](#-model-benchmarks) •
[Live App](#-8-page-streamlit-app) •
[Visual Gallery](#-visual-gallery) •
[Architecture](#-architecture--methodology) •
[Quick Start](#-quick-start) •
[Limitations](#-limitations--future-scope)

</div>

<br/>

> [!CAUTION]
> **Screening aid, not a safety certificate.** No ML prediction proves water is safe to drink. Drinking water must always be tested by an accredited laboratory against **BIS IS 10500:2012**.

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 🌊 Overview

Determining whether water is potable requires evaluating multiple chemical and physical parameters together without falling into common ML evaluation traps. This project delivers an **honest, reproducible, end-to-end screening system**:

- **Audits & Cleans** **3,276** water samples across **9** physicochemical measurements (handling missingness, invalid pH bounds, and `61% / 39%` class imbalance).
- **Exposes Label Reality** by comparing dataset labels directly against **BIS IS 10500:2012** and **US EPA** regulatory limits.
- **Benchmarks 6 Models & 9 Variants** inside strict fold-isolated scikit-learn pipelines and a frozen **Benchmark Lab** (`5×3` repeated stratified CV + safety/latency constraints).
- **Tunes Safety Thresholds** on out-of-fold predictions (`0.60` safety cutoff → **70.5% precision**, only **23** false "potable" calls on 656 test samples).
- **Ships an 8-Page Multi-View Streamlit + Plotly App** supporting single-sample gauge & limit screening, up to **5,000-row** batch CSV screening, interactive EDA, threshold exploration, and Docker deployment.

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 📊 Headline KPIs

<p align="center">
  <img src="assets/kpi-cards.svg" width="100%" alt="Animated Project KPIs Dashboard" />
</p>

### Key Scientific Takeaways
- **~65% accuracy is the honest ceiling** on this dataset — every individual feature correlates with `Potability` at `|r| < 0.04`. Published `90%+` scores on this dataset typically leak test information via pre-split oversampling (SMOTE) or pre-split imputation.
- **Dataset labels contradict real safety standards:** **99.7%** of rows labelled potable exceed the IS 10500 permissible limit for dissolved solids (`2,000 mg/L`), and **97.2%** exceed the chloramine limit (`4 mg/L`).
- **Sulfate and pH carry the strongest signal** under permutation importance (`0.0716` and `0.0611` F1 drop), followed by `Solids`, `Chloramines`, and `Hardness`.

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 🏆 Model Benchmarks

Evaluated once on the untouched **656-sample** stratified test set (`threshold = 0.50`). Model selection is driven exclusively by **5-fold cross-validated F1** on the `2,620`-sample training split.

| Model | CV F1 | Accuracy | Precision | Recall | Test F1 | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline (always "not potable") | `0.000` | `0.610` | `0.000` | `0.000` | `0.000` | `0.500` |
| Logistic Regression | `0.418` | `0.530` | `0.422` | `0.547` | `0.476` | `0.549` |
| Decision Tree | `0.511` | `0.543` | `0.433` | **0.559** | `0.488` | `0.599` |
| Random Forest | `0.559` | `0.642` | `0.545` | `0.492` | `0.517` | `0.660` |
| **SVM (RBF, V4) — Selected** | **0.570** | **0.657** | **0.603** | `0.355` | `0.447` | `0.645` |
| Gradient Boosting | `0.525` | `0.645` | `0.551` | `0.488` | **0.518** | **0.662** |

### 🎯 SVM (RBF) Operating Thresholds (Out-of-Fold Tuned)

| Operating Mode | Cut-off | Test Accuracy | Test Precision | Test Recall | Test F1 | False "Potable" Calls |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Default Probability | `0.50` | `65.7%` | `60.3%` | `35.5%` | `0.447` | `60` |
| F1-Optimal (OOF) | `0.34` | `56.1%` | `45.7%` | **66.0%** | **0.540** | — |
| **🛡️ Safety-First (App Default)** | **0.60** | **65.9%** | **70.5%** | `21.5%` | `0.329` | **23** |

<details>
<summary><b>🔬 Benchmark Lab: 9-Variant Ablation Ledger (Training Split · 5×3 Repeated CV)</b></summary>
<br/>

Each variant in `wq.benchmark` tests one controlled hypothesis against `V0` (`SVM C=1, gamma=scale`) on `RepeatedStratifiedKFold(5×3)` using training data only, subject to `< 50 ms` latency and a strict potable-precision floor (`P@R20` within `0.02` of baseline):

| Variant | Hypothesis Tested | CV ROC-AUC | Δ vs Base | Latency | Outcome |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `V0` baseline SVM | Median impute, `C=1`, `gamma=scale` | `0.6998` | `0.0000` | `1.41 ms` | Baseline |
| `V1` SVM + KNN impute | Neighbour-based imputation | `0.6986` | `-0.0012` | `1.28 ms` | Rejected (within noise) |
| `V2` SVM + iterative impute | Model-based imputation | `0.7010` | `+0.0013` | `1.46 ms` | Rejected (within noise) |
| `V3` SVM + missing flags | Missingness indicator features | `0.6838` | `-0.0159` | `1.53 ms` | Rejected (worse) |
| **`V4` SVM tuned C/gamma** | **Finer kernel search (`C=3.21, γ=0.087`)** | **`0.7040`** | **`+0.0042`** | **`1.64 ms`** | **✅ Promoted (`> 2 SE`)** |
| `V5` HistGB tuned | Regularised boosting | `0.6702` | `-0.0296` | `2.09 ms` | Rejected (worse) |
| `V6` RF tuned | More decorrelated trees | `0.6928` | `-0.0069` | `114.04 ms` | Rejected (`> 50 ms` limit) |
| `V7` soft vote SVM+RF+HGB | Diverse model ensemble | `0.6964` | `-0.0033` | `85.65 ms` | Rejected (`> 50 ms` limit) |
| `V8` SVM isotonic-calibrated | Isotonic probability calibration | `0.6970` | `-0.0028` | `12.48 ms` | Rejected (worse) |

</details>

<img src="assets/wave-divider.svg" width="100%" alt="Wave divider" />

## 🖥️ 8-Page Streamlit App

🌐 **Try it live now:** [**https://disha-water-potability.streamlit.app/**](https://disha-water-potability.streamlit.app/)

Or launch the multi-page interactive web application locally:

```bash
streamlit run app.py
```

<table>
  <tr>
    <td width="50%" align="center">
      <img src="reports/screenshots/live_01_home.png" width="100%" alt="Home Overview Page"/>
      <br/><sub><b>Home</b> — Executive KPIs, 5-step screening flow &amp; navigation</sub>
    </td>
    <td width="50%" align="center">
      <img src="reports/screenshots/live_02_screen.png" width="100%" alt="Single Sample Screening Page"/>
      <br/><sub><b>Screen a Sample</b> — Presets, probability gauge &amp; log-scale permissible-limit bars</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="reports/screenshots/live_03_batch.png" width="100%" alt="Batch CSV Screening Page"/>
      <br/><sub><b>Batch Screening</b> — Up to 5,000 rows, verdict distribution, failure counts &amp; CSV export</sub>
    </td>
    <td width="50%" align="center">
      <img src="reports/screenshots/live_05b_threshold_explorer.png" width="100%" alt="Interactive Threshold Explorer"/>
      <br/><sub><b>Model Performance &amp; Threshold Explorer</b> — Live confusion matrix &amp; precision/recall trade-off</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>📸 View All Remaining Live App Pages (Data Explorer, Benchmark Lab, Standards &amp; About)</b></summary>
<br/>
<table>
  <tr>
    <td width="50%" align="center">
      <img src="reports/screenshots/live_04_explorer.png" width="100%" alt="Data Explorer"/>
      <br/><sub><b>Data Explorer</b> — Interactive feature histograms &amp; class spreads</sub>
    </td>
    <td width="50%" align="center">
      <img src="reports/screenshots/live_04b_labels_vs_standards.png" width="100%" alt="Labels vs Standards Explorer"/>
      <br/><sub><b>Labels vs Standards</b> — Dataset label audit against BIS IS 10500</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="reports/screenshots/live_05_performance.png" width="100%" alt="Model Performance Comparison"/>
      <br/><sub><b>Model Comparison</b> — Interactive benchmark scores &amp; ROC curves</sub>
    </td>
    <td width="50%" align="center">
      <img src="reports/screenshots/live_06_benchmark.png" width="100%" alt="Benchmark Lab"/>
      <br/><sub><b>Benchmark Lab</b> — 9-variant hypothesis ledger &amp; promotion rules</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="reports/screenshots/live_07_standards.png" width="100%" alt="Water Standards Reference"/>
      <br/><sub><b>Water Standards</b> — Parameter meanings, health impact &amp; legal limits</sub>
    </td>
    <td width="50%" align="center">
      <img src="reports/screenshots/live_08_about.png" width="100%" alt="About and Method"/>
      <br/><sub><b>About &amp; Method</b> — Pipeline design, guiding questions &amp; field roadmap</sub>
    </td>
  </tr>
</table>
</details>

### ⚡ Command-Line Inference

```bash
cd src
python -m wq.predict '{"ph":7.2,"Hardness":150,"Solids":400,"Chloramines":2,"Sulfate":150,"Conductivity":350,"Organic_carbon":2,"Trihalomethanes":40,"Turbidity":0.8}'
```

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
- **Single Source of Truth (`wq.verdict`):** Single-sample CLI, Streamlit single-sample view, and vectorised batch CSV screening all share `wq.verdict.decide()`.
- **Safety-First Calibration:** Selects the lowest out-of-fold probability threshold achieving `≥ 70%` precision (`0.5989` → `0.60`), yielding **70.5% test precision** and only **23** false positives.
- **Reproducible Builds:** `Dockerfile` fetches the SHA-256-pinned dataset, retrains from scratch, and enforces `scripts/verify_build.py` against `models/reference_metrics.json`.

### 🧭 Hybrid Screening Decision Logic

```mermaid
flowchart LR
    A["Water Sample (9 Features)"] --> B{"Any BIS IS 10500 / US EPA<br/>Limit Exceeded?"}
    B -- Yes --> C["🔴 NOT POTABLE<br/>Hard regulatory override"]
    B -- No --> D{"Any Caution or<br/>Missing Reading?"}
    D -- Yes --> G["🟡 UNCERTAIN<br/>Lab test required"]
    D -- No --> E{"SVM (RBF) p ≥ 0.60<br/>Safety Threshold?"}
    E -- Yes --> F["🟢 LIKELY POTABLE<br/>All limits pass + high confidence"]
    E -- No --> G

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

## 🚀 Quick Start

```bash
git clone https://github.com/disha-p21/water-potability-prediction.git
cd water-potability-prediction

python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

ruff check .                        # Lint codebase
python -m pytest -q tests           # Run all 47 tests (unit, batch, verdict, 8-page AppTest)
streamlit run app.py                # Launch 8-page interactive screening app
```

<details>
<summary><b>🐳 Docker, Build Verification, Retraining &amp; Project Structure</b></summary>

```bash
# Docker build (fetches SHA-256 pinned data, retrains & verifies metrics)
docker build -t water-potability-screener .
docker run -p 7860:7860 water-potability-screener

# Optional local retrain + verification + benchmark loop
cd src && python -m wq.train
cd .. && python scripts/verify_build.py
cd src && python -m wq.benchmark
```

```text
water-potability-prediction/
├── .github/workflows/tests.yml         # CI: ruff check + pytest on push & PR
├── .streamlit/config.toml              # Light ocean UI theme & server config
├── assets/                             # Animated SVG banners, KPIs & architecture graphics
├── data/water_potability.csv           # Dataset (3,276 × 10)
├── models/                             # Tuned pipelines, best_model.joblib, curves.json, reference_metrics.json
├── notebooks/
│   └── Water_Quality_Prediction.ipynb  # Documented, executed analysis notebook
├── reports/
│   ├── benchmarks/                     # 9-variant benchmark ledger (CSV + latest.json)
│   ├── figures/                        # 10 analytical charts
│   ├── screenshots/                    # Live 8-page app & legacy screenshots
│   └── model_comparison.csv
├── scripts/
│   ├── fetch_data.py                   # SHA-256 verified dataset fetcher
│   └── verify_build.py                 # Guards against metric drift on rebuilds
├── src/wq/
│   ├── artifacts.py                    # Cached model/metric/curve loaders (supports stlite/Pyodide)
│   ├── batch.py                        # Vectorised CSV validation & batch screening
│   ├── benchmark.py                    # Bounded 9-variant RSKF5×3 ablation runner
│   ├── config.py                       # Paths, feature list, input bounds
│   ├── guidelines.py                   # BIS IS 10500 / US EPA limit checks
│   ├── modeling.py                     # Leak-free pipelines & promoted V4 SVM params
│   ├── predict.py                      # Validated single-sample inference & CLI
│   ├── train.py                        # CV tuning, selection, thresholds, importance, curves
│   └── verdict.py                      # Single source of truth for final safety verdicts
├── views/                              # 8 Streamlit pages + shared UI kit
│   ├── home.py, screen.py, batch.py, explorer.py
│   ├── performance.py, benchmark.py, standards.py, about.py, ui.py
├── tests/
│   ├── test_app.py                     # AppTest smoke & flow checks across all 8 pages
│   ├── test_batch.py                   # Batch validation, BOM headers & parity checks
│   ├── test_pipeline.py                # Split, leakage, guidelines, validation, metrics
│   └── test_verdict.py                 # Decision precedence & limit boundary table tests
├── app.py                              # Multi-page Streamlit navigation entrypoint
├── Dockerfile                          # Hugging Face Spaces reproducible container build
├── pyproject.toml                      # Package metadata & pytest config
├── requirements.txt / requirements-dev.txt
├── ruff.toml
└── LICENSE
```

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
