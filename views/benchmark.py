import plotly.graph_objects as go
import streamlit as st

from views import ui
from wq import artifacts

ui.header("Insights", "Benchmark lab",
          "How the production model was chosen: a bounded loop of nine variants, each testing one idea, all measured "
          "the same way on training data only.")
ui.cards([
    ("Primary metric", "Mean ROC-AUC over 5-fold cross-validation repeated 3 times (15 folds) on the training split."),
    ("Safety constraint", "Precision on “potable” at ≥20% recall may not drop more than 0.02 below the baseline."),
    ("Speed constraint", "Single-sample prediction must stay under 50 ms."),
    ("Promotion rule", "Mean AUC gain larger than 2 standard errors of the paired per-fold difference."),
], cols=4)
st.write("")

ledger = artifacts.load_benchmark()
if ledger is None:
    st.info("No benchmark ledger found. Run `cd src && python -m wq.benchmark`.")
    st.stop()
latest = ledger.tail(9).reset_index(drop=True)
color = latest["decision"].map(lambda d: ui.GREEN if d.startswith("candidate") else ui.BLUE if d == "baseline"
                               else ui.ORANGE if "constraint" in d else "#9AAAB8")
fig = go.Figure(go.Bar(x=latest["variant"], y=latest["auc_mean"], marker_color=color,
                       error_y=dict(type="data", array=latest["auc_sd"], color="#6B7A89"),
                       text=latest["auc_mean"].map("{:.4f}".format), textposition="outside"))
fig.add_hline(y=float(latest.loc[0, "auc_mean"]), line_dash="dash", annotation_text="baseline")
fig.update_layout(title="Cross-validated ROC-AUC per variant (error bar = fold standard deviation)",
                  yaxis_range=[0.6, 0.75])
st.plotly_chart(ui.style(fig, 430, legend=False), **ui.W)
st.caption("Green = promoted · blue = baseline · orange = failed a hard constraint · grey = rejected (noise or worse).")

show = latest[["variant", "hypothesis", "auc_mean", "auc_sd", "delta_vs_base", "delta_se", "prec_at_r20",
               "brier", "latency_ms", "decision"]]
st.dataframe(show, hide_index=True, **ui.W)

st.subheader("Result")
st.markdown(
    "- **Promoted: V4, a finer SVM kernel search (C = 3.21, γ = 0.087).** Mean AUC +0.0042 against a noise "
    "threshold of 0.0029; repeated on new folds (+0.0026 vs 0.0023).\n"
    "- **On the held-out test set** ROC-AUC moved 0.6440 → 0.6448, precision on “potable” at the safety threshold "
    "66% → 71%, and false “potable” calls 28 → 23.\n"
    "- **Rejected:** smarter imputation (KNN, iterative) and calibration were within noise; missing-value flags and "
    "tuned gradient boosting were worse; tuned Random Forest and the soft-vote ensemble broke the 50 ms limit.\n"
    "- **Honest reading:** the gain is real but small. The data, not the algorithm, is the ceiling.")
st.caption("Full ledger: reports/benchmarks/ledger.csv · Reproduce: cd src && python -m wq.benchmark")
ui.footer()
