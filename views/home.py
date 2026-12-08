import streamlit as st

from views import ui

m = ui.metrics()
best = m["models"][m["best_model"]]["test"]
safe = m["best_model_test_at_safe_threshold"]

ui.header(
    "VOIS × AICTE Major Project · Machine Learning · Public health",
    "Is this water safe to drink?",
    "Enter nine simple water readings and get an immediate, human-readable <b>YES</b>, <b>NO</b>, or <b>HOLD</b> "
    "decision — combining a leak-free ML model with hard <b>BIS IS 10500:2012</b> &amp; <b>US EPA</b> safety limits.",
)
ui.motion_ribbon(
    "Two-Stage Safety Screening Engine",
    "Hard drinking-water rules always override AI predictions so unsafe water is never called safe.",
    f"{m['best_model']} · Safety Gate {m['safe_threshold']:.2f}",
)

c1, c2, _ = st.columns([1, 1, 3])
c1.page_link("views/screen.py", label="Screen a sample now", icon=":material/water_drop:")
c2.page_link("views/batch.py", label="Upload a CSV batch", icon=":material/upload_file:")
st.write("")

ui.kpis([
    (f"{m['n_rows']:,}", "water samples analysed"),
    ("9", "physico-chemical measurements"),
    (f"{len(m['models']) - 1} + 1", "models + baseline, leak-free"),
    (f"{best['roc_auc']:.3f}", f"held-out ROC-AUC ({m['best_model']})"),
    (f"{safe['precision']:.0%}", "precision on “potable” at safety gate"),
])

ui.wave_divider()
st.subheader("Before you screen: How your YES or NO is decided")
ui.decision_guide()

ui.wave_divider()
st.subheader("Step-by-step workflow")
ui.steps([
    ("Enter readings", "Nine lab/kit values: pH, hardness, TDS, chloramines, sulfate, conductivity, carbon, THMs, turbidity."),
    ("Validate & fill", "Impossible readings are blocked; unmeasured fields use training medians and trigger caution."),
    ("AI probability", f"{m['best_model']} estimates P(potable) trained strictly without test-set leakage."),
    ("Safety rules", "Every regulated parameter is checked against BIS IS 10500 & US EPA limits."),
    ("Clear verdict", "Safer answer always wins: any limit fail = NO; all pass + score ≥ 0.60 = YES; else HOLD."),
])

ui.wave_divider()
st.subheader("Explore the platform")
ui.cards([
    ("Screen a sample", "Clean parameter inputs, animated verdict card, probability gauge, and plain-English breakdown."),
    ("Batch screening", "Upload up to 5,000 rows, inspect verdict distribution charts, and export CSV results."),
    ("Data explorer", "Interactive distributions, correlations, missingness, and why dataset labels clash with limits."),
    ("Model performance", "Compare all 6 models, inspect ROC curves, and slide the decision threshold live."),
])
st.write("")
ui.cards([
    ("Benchmark lab", "All 9 controlled experiments, why V4 won, and why slower or noisier variants were rejected."),
    ("Water standards", "Plain-language explanation of what each parameter means for health and taste."),
    ("About & method", "Leak-free pipeline architecture, guiding questions, and field deployment roadmap."),
    ("Honest by design", "~65% accuracy is the true data ceiling. We show it openly instead of hiding behind leakage."),
])

st.write("")
ui.disclaimer()
ui.footer()
