"""Streamlit screening app.  Run:  streamlit run app.py"""
import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from wq.config import FEATURES, INPUT_RANGES, MODEL_DIR  # noqa: E402
from wq.predict import load_bundle, predict  # noqa: E402

st.set_page_config(page_title="Water Potability Screener", layout="wide")

LABELS = {
    "ph": "pH", "Hardness": "Hardness (mg/L)", "Solids": "Total dissolved solids (mg/L)",
    "Chloramines": "Chloramines (mg/L)", "Sulfate": "Sulfate (mg/L)",
    "Conductivity": "Conductivity (µS/cm)", "Organic_carbon": "Organic carbon (mg/L)",
    "Trihalomethanes": "Trihalomethanes (µg/L)", "Turbidity": "Turbidity (NTU)",
}
DEFAULTS = {"ph": 7.2, "Hardness": 150.0, "Solids": 400.0, "Chloramines": 2.0, "Sulfate": 150.0,
            "Conductivity": 350.0, "Organic_carbon": 2.0, "Trihalomethanes": 40.0, "Turbidity": 0.8}


@st.cache_resource
def bundle():
    return load_bundle()


@st.cache_data
def metrics():
    return json.loads((MODEL_DIR / "metrics.json").read_text())


m = metrics()
st.title("Water Potability Screener")
st.caption("Screening aid only. A prediction is not proof that water is safe to drink — "
           "always confirm with a certified laboratory (IS 10500:2012 testing).")

tab_one, tab_batch, tab_model = st.tabs(["Single sample", "Batch CSV", "Model report"])

with tab_one:
    cols = st.columns(3)
    sample = {}
    for i, f in enumerate(FEATURES):
        lo, hi = INPUT_RANGES[f]
        with cols[i % 3]:
            known = st.checkbox(f"{LABELS[f]} measured", value=True, key=f"k_{f}")
            sample[f] = st.number_input(LABELS[f], min_value=lo, max_value=hi,
                                        value=DEFAULTS[f], key=f, disabled=not known) if known else None
    if st.button("Screen sample", type="primary"):
        try:
            r = predict(sample, bundle())
        except ValueError as e:
            st.error(str(e))
        else:
            color = {"Not": "error", "Lik": "success", "Unc": "warning"}[r["overall"][:3]]
            getattr(st, color)(r["overall"])
            c1, c2, c3 = st.columns(3)
            c1.metric("ML probability potable", f"{r['probability_potable']:.0%}")
            c2.metric("Guideline screen", r["guideline_verdict"].upper())
            c3.metric("Model", r["model"])
            if r["out_of_distribution"]:
                st.warning("Outside the 1st–99th percentile of the training data, so the ML "
                           "probability is unreliable for: " + ", ".join(r["out_of_distribution"]))
            if r["imputed"]:
                st.info("Imputed with training medians: " + ", ".join(r["imputed"]))
            df = pd.DataFrame(r["guideline_checks"])[["feature", "value", "unit", "acceptable",
                                                      "permissible", "status", "source"]]
            st.dataframe(df, hide_index=True, width="stretch")

with tab_batch:
    st.write("Upload a CSV with columns: " + ", ".join(FEATURES) + ". Blank cells are imputed.")
    up = st.file_uploader("CSV file", type="csv")
    if up is not None:
        data = pd.read_csv(up)
        missing = [c for c in FEATURES if c not in data.columns]
        if missing:
            st.error(f"Missing columns: {missing}")
        else:
            out = []
            for i, row in data[FEATURES].head(5000).iterrows():
                rec = {k: (None if pd.isna(v) else v) for k, v in row.items()}
                try:
                    r = predict(rec, bundle())
                    out.append({"row": i, "probability_potable": r["probability_potable"],
                                "guideline_verdict": r["guideline_verdict"], "overall": r["overall"]})
                except ValueError as e:
                    out.append({"row": i, "overall": f"Invalid: {e}"})
            res = pd.concat([data.head(5000).reset_index(drop=True), pd.DataFrame(out).drop(columns="row")], axis=1)
            st.dataframe(res, width="stretch")
            st.download_button("Download results", res.to_csv(index=False), "screening_results.csv")

with tab_model:
    st.subheader(f"Selected model: {m['best_model']} (chosen by 5-fold CV F1, not by test score)")
    rows = [{"Model": k, "CV F1": v["cv_f1"], **v["test"]} for k, v in m["models"].items()]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    thr = pd.DataFrame([
        {"Threshold": f"F1-optimal ({m['threshold']:.2f})", **m["best_model_test_at_threshold"]},
        {"Threshold": f"Safety-first ({m['safe_threshold']:.2f}) — used by app",
         **{k: v for k, v in m["best_model_test_at_safe_threshold"].items() if k != "confusion_matrix"}},
    ])
    st.write("Decision thresholds (chosen on out-of-fold training predictions; test-set scores):")
    st.dataframe(thr, hide_index=True, width="stretch")
    st.markdown(
        "**Limitations.** Feature–label correlations in this dataset are all below 0.04, and "
        "almost every 'potable' row breaks IS 10500 limits (TDS > 2000 mg/L in 99.7%, chloramines "
        "> 4 mg/L in 97%). ROC-AUC is about 0.65, so the model separates the classes only weakly. "
        "That's why the app pairs it with a rule-based guideline check and calls a result "
        "'likely potable' only when both agree.")
