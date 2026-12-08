import plotly.graph_objects as go
import streamlit as st

from views import ui
from wq import artifacts

ui.header(
    "Insights",
    "Benchmark lab",
    "How the production SVM was selected: nine controlled experiments tested identically on training data only, "
    "subject to strict safety precision and < 50 ms inference speed constraints.",
)
ui.cards([
    ("Primary metric", "Mean ROC-AUC over 5-fold cross-validation repeated 3 times (15 folds) on the training split."),
    ("Safety constraint", "Precision on “potable” at ≥20% recall may not drop more than 0.02 below the baseline."),
    ("Speed constraint", "Single-sample prediction latency must stay under 50 ms."),
    ("Promotion rule", "Mean AUC gain larger than 2 standard errors of the paired per-fold difference."),
], cols=4)
st.write("")

ledger = artifacts.load_benchmark()
if ledger is None:
    st.info("No benchmark ledger found. Run `cd src && python -m wq.benchmark`.")
    st.stop()

latest = ledger.tail(9).reset_index(drop=True)
ui.human_summary(
    "<b>Winner promoted — V4 (Tuned SVM, C = 3.21, γ = 0.087):</b> Raised 15-fold CV ROC-AUC by "
    "<b>+0.0042</b> (exceeding the 2-SE noise bar), lifted test safety precision from <b>66% → 70.5%</b>, "
    "cut false “potable” calls from <b>28 → 23</b>, and predicts in just <b>1.64 ms</b>."
)

color = latest["decision"].map(
    lambda d: (
        ui.GREEN
        if d.startswith("candidate")
        else ui.BLUE
        if d == "baseline"
        else ui.ORANGE
        if "constraint" in d
        else "#9AAAB8"
    )
)
fig = go.Figure(
    go.Bar(
        x=latest["variant"],
        y=latest["auc_mean"],
        marker_color=color,
        error_y=dict(type="data", array=latest["auc_sd"], color="#6B7A89"),
        text=latest["auc_mean"].map("{:.4f}".format),
        textposition="outside",
    )
)
fig.add_hline(y=float(latest.loc[0, "auc_mean"]), line_dash="dash", annotation_text="baseline")
fig.update_layout(
    title="Cross-validated ROC-AUC per variant (error bar = fold SD)",
    yaxis_range=[0.6, 0.75],
)
st.plotly_chart(ui.style(fig, 410, legend=False), **ui.W)
st.caption("Green = promoted · blue = baseline · orange = failed speed/safety constraint · grey = noise or worse.")

show = latest[[
    "variant", "hypothesis", "auc_mean", "auc_sd", "delta_vs_base",
    "delta_se", "prec_at_r20", "brier", "latency_ms", "decision",
]]
st.dataframe(show, hide_index=True, **ui.W)

ui.cards([
    ("Why KNN & Iterative failed", "Imputation tweaks fell within 2-SE cross-validation noise (+0.0013 / -0.0012 AUC)."),
    ("Why RF & Ensemble failed", "Tuned Random Forest (114 ms) and soft-vote ensemble (86 ms) broke the 50 ms budget."),
    ("Honest takeaway", "Gains are real but modest — the dataset itself, not the model family, is the ceiling."),
], cols=3)
st.caption("Full ledger: reports/benchmarks/ledger.csv · Reproduce: cd src && python -m wq.benchmark")
ui.footer()
