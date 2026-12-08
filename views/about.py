import os

import streamlit as st

from views import ui

m = ui.metrics()
ui.header("Reference", "About & method",
          "A VOIS for Tech × AICTE major project (Batch 2, 2026–27) by <b>Disha Pandey</b>: an honest, end-to-end "
          "machine-learning screen for drinking-water potability.")

st.subheader("Pipeline")
ui.steps([
    ("Clean", "Drop duplicates; pH outside 0–14 becomes missing."),
    ("Split first", "Stratified 80/20 split before any imputation, seed 42."),
    ("Pipeline", "Median imputation → scaling → model, fitted inside each fold."),
    ("Tune & select", "5-fold CV on F1; model chosen by CV, not test score."),
    ("Benchmark", "Nine variants, repeated CV, safety and speed constraints."),
    ("Thresholds", "F1-optimal and safety-first cut-offs from out-of-fold predictions."),
])
st.write("")

c1, c2 = st.columns(2)
with c1:
    st.subheader("Answers to the guiding questions")
    st.markdown(
        "- **Missing values:** sulfate 24%, pH 15%, trihalomethanes 5%. Filled with training medians inside the "
        "pipeline, so no test information leaks.\n"
        "- **Class balance:** 61/39. Always guessing “not potable” scores 61% accuracy, so we report F1, precision, "
        "recall and ROC-AUC and use balanced class weights.\n"
        f"- **Best model:** {m['best_model']} by cross-validated F1 ({m['models'][m['best_model']]['cv_f1']:.3f}); "
        "Gradient Boosting and Random Forest have the highest test F1 at threshold 0.5.\n"
        "- **Top features:** sulfate and pH, then dissolved solids, chloramines and hardness.\n"
        "- **Limitations:** see the right-hand column.")
with c2:
    st.subheader("Limitations")
    st.markdown(
        "- **Labels are not safety.** Most “potable” rows break IS 10500 limits.\n"
        "- **Weak signal.** Every feature correlates with the label at |r| < 0.04; ROC-AUC ≈ 0.64–0.66.\n"
        "- **Missing hazards.** No microbial, arsenic, lead, nitrate or fluoride readings.\n"
        "- **No context.** No source, place or date per sample; units partly ambiguous (ppm vs mg/L).")

st.subheader("Roadmap")
ui.cards([("Better data", "Indian field data (CPCB, Jal Jeevan Mission) with microbial and chemical contaminants."),
          ("Into the field", "Low-cost IoT sensors for pH, TDS and turbidity with real-time alerts."),
          ("For people", "Hindi and regional-language interface; an offline mobile build for field workers."),
          ("At scale", "Drift monitoring and retraining on lab-verified samples.")], cols=4)
st.write("")

st.subheader("Built with")
st.markdown("Python 3.13 · pandas · scikit-learn 1.9 · Plotly · Streamlit · joblib · pytest · Docker · "
            "stlite (in-browser deployment) · Hugging Face Spaces")
st.markdown(
    "**Live App:** [disha-water-potability.streamlit.app](https://disha-water-potability.streamlit.app/) · "
    "**Source:** [github.com/disha-p21/water-potability-prediction](https://github.com/disha-p21/water-potability-prediction)"
)
repo = os.environ.get("REPO_URL")
if repo:
    st.markdown(f"**Source code:** [{repo}]({repo})")
st.caption(f"Model trained {m['trained_at']} · {m['n_train']} training / {m['n_test']} test samples.")
ui.disclaimer()
ui.footer()
