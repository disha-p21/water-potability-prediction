import streamlit as st

from views import ui

m = ui.metrics()
best = m["models"][m["best_model"]]["test"]
safe = m["best_model_test_at_safe_threshold"]

ui.header("VOIS × AICTE Major Project · Machine Learning · Public health",
          "Is this water safe to drink?",
          "Screen a water sample from nine lab measurements. A tuned machine-learning model gives a probability, "
          "a rule check compares every reading against the <b>BIS IS 10500:2012</b> drinking-water standard, and the "
          "safer of the two answers always wins.")

c1, c2, _ = st.columns([1, 1, 3])
c1.page_link("views/screen.py", label="Screen a sample", icon=":material/water_drop:")
c2.page_link("views/batch.py", label="Upload a CSV", icon=":material/upload_file:")
st.write("")
ui.kpis([
    (f"{m['n_rows']:,}", "water samples analysed"),
    ("9", "physico-chemical measurements"),
    (f"{len(m['models']) - 1} + 1", "models + baseline, leak-free"),
    (f"{best['roc_auc']:.3f}", f"held-out ROC-AUC ({m['best_model']})"),
    (f"{safe['precision']:.0%}", "precision on “potable” at the safety threshold"),
])

st.write("")
st.subheader("How a sample is screened")
ui.steps([
    ("Enter readings", "Nine values: pH, hardness, TDS, chloramines, sulfate, conductivity, organic carbon, THMs, turbidity."),
    ("Validate", "Impossible values are rejected; blanks are filled with training medians and flagged."),
    ("Model score", f"The {m['best_model']} estimates P(potable) from patterns in 3,276 samples."),
    ("Limit check", "Each reading is compared with IS 10500 acceptable / permissible limits (EPA for THMs)."),
    ("Verdict", "Any limit failure → Not potable. Only a full pass plus a high score → Likely potable."),
])

st.write("")
st.subheader("What you can do here")
ui.cards([
    ("Screen a sample", "Enter or load a reading and get a verdict, a probability gauge and a per-limit breakdown."),
    ("Batch screening", "Upload up to 5,000 rows, get a verdict for every sample and download the results."),
    ("Data explorer", "Interactive distributions, correlations, missing values and how labels compare with standards."),
    ("Model performance", "Compare six models, inspect ROC curves and move the decision threshold yourself."),
], cols=4)
st.write("")
ui.cards([
    ("Benchmark lab", "Every model variant we tried, how it was measured and why it was kept or rejected."),
    ("Water standards", "What each parameter means, why it matters for health and the legal limits in India."),
    ("About & method", "The pipeline, the honest limits of this dataset and the roadmap to a real field tool."),
    ("Honest by design", "~64% accuracy is the ceiling on this data. We show it, rather than hide it behind leakage."),
], cols=4)

st.write("")
ui.disclaimer()
ui.footer()
