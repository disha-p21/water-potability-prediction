import os

import streamlit as st

from views import ui

m = ui.metrics()
ui.header(
    "Reference",
    "About & method",
    "A VOIS for Tech × AICTE major project (Batch 2, 2026–27) by <b>Disha Pandey</b>: an honest, leak-free "
    "machine-learning and regulatory screening tool for drinking-water potability.",
)

st.subheader("End-to-end leak-free pipeline")
ui.steps([
    ("Clean", "Drop duplicates; pH outside 0–14 becomes missing."),
    ("Split first", "Stratified 80/20 split before any imputation (seed 42)."),
    ("Fold pipeline", "Median imputation → scaling → model, fit strictly inside each fold."),
    ("Tune & select", "5-fold CV on F1; best model chosen by CV, never test score."),
    ("Benchmark lab", "Nine variants evaluated on 5×3 repeated CV under safety & speed caps."),
    ("Safety gate", "OOF precision-calibrated 0.60 cut-off paired with BIS IS 10500 rules."),
])
st.write("")

st.subheader("Key answers & honest boundaries")
ui.cards([
    (
        "Missing data without leakage",
        "Sulfate (23.8%), pH (15.0%), and THMs (4.9%) are imputed with training-fold medians inside each pipeline.",
    ),
    (
        "Imbalanced classes (61 / 39)",
        "A trivial majority guess scores 61% accuracy, so we track F1, precision, recall, and ROC-AUC with balanced weights.",
    ),
    (
        "Why dataset labels aren't safety",
        "99.7% of 'potable' rows break BIS TDS limits and missing microbial/heavy-metal fields remain untested.",
    ),
    (
        "Weak signal (ROC-AUC ~0.65)",
        "Every feature correlates at |r| < 0.04; Sulfate and pH lead permutation importance, followed by TDS & Chloramines.",
    ),
], cols=2)
st.write("")

st.subheader("Roadmap to a real field tool")
ui.cards([
    ("Better field data", "Indian CPCB & Jal Jeevan Mission datasets with microbial (E. coli) and heavy-metal assays."),
    ("IoT sensor stream", "Live pH, TDS, and turbidity ingestion from low-cost field sensors with real-time alerts."),
    ("Local accessibility", "Hindi & regional-language interface plus an offline mobile build for community health workers."),
    ("Production ops", "Data-drift monitoring and scheduled retraining on laboratory-verified water samples."),
], cols=4)
st.write("")

st.subheader("Built with")
st.markdown(
    "Python 3.13 · pandas · scikit-learn 1.9 · Plotly · Streamlit · joblib · pytest · ruff · Docker · "
    "Hugging Face Spaces"
)
st.markdown(
    "**Live App:** [disha-water-potability.streamlit.app](https://disha-water-potability.streamlit.app/) · "
    "**Source:** [github.com/disha-p21/water-potability-prediction](https://github.com/disha-p21/water-potability-prediction)"
)
repo = os.environ.get("REPO_URL")
if repo:
    st.markdown(f"**Mirror repo:** [{repo}]({repo})")
st.caption(f"Model trained {m['trained_at']} · {m['n_train']} training / {m['n_test']} test samples.")
ui.disclaimer()
ui.footer()
