import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from views import ui

m, cv = ui.metrics(), ui.curves()
best_name = m["best_model"]
y = np.array(cv["test"]["y"])
probs = np.array(cv["test"]["models"][best_name]["prob"])

ui.header(
    "Insights",
    "Model performance",
    f"Six models trained on one leak-free pipeline and scored once on {m['n_test']} held-out samples. "
    f"{best_name} was chosen by 5-fold CV F1 on training data — never by peeking at test scores.",
)
t = m["models"][best_name]["test"]
s = m["best_model_test_at_safe_threshold"]
ui.kpis([
    (best_name, "selected model"),
    (f"{m['models'][best_name]['cv_f1']:.3f}", "5-fold CV F1"),
    (f"{t['roc_auc']:.3f}", "test ROC-AUC"),
    (f"{s['precision']:.0%}", "potable precision @ 0.60"),
    (f"{s['confusion_matrix'][0][1]}", "false “potable” calls"),
])
st.write("")

tab1, tab2, tab3, tab4 = st.tabs(["Comparison", "ROC curves", "Threshold explorer", "Feature importance"])

with tab1:
    rows = [
        {
            "Model": k,
            "CV F1": v["cv_f1"],
            **{kk.replace("_", "-").upper() if kk == "roc_auc" else kk.title(): vv for kk, vv in v["test"].items()},
        }
        for k, v in m["models"].items()
    ]
    table = pd.DataFrame(rows)
    st.dataframe(
        table.style.format(precision=3).highlight_max(subset=table.columns[1:], color="#DDEFF8"),
        hide_index=True,
        **ui.W,
    )
    long = table.melt(id_vars="Model", value_vars=["Accuracy", "Precision", "Recall", "F1", "ROC-AUC"],
                      var_name="Metric", value_name="Score")
    fig = px.bar(
        long[long["Model"] != "Baseline (majority)"],
        x="Model",
        y="Score",
        color="Metric",
        barmode="group",
        color_discrete_sequence=["#1C5A8A", ui.MID, ui.SKY, "#A9D3E1", ui.GREEN],
        title="Test-set metrics at default 0.50 threshold",
    )
    fig.add_hline(
        y=m["models"]["Baseline (majority)"]["test"]["accuracy"],
        line_dash="dot",
        annotation_text="majority baseline accuracy",
    )
    st.plotly_chart(ui.style(fig, 390), **ui.W)
    ui.human_summary(
        "<b>Key insight:</b> Always predicting 'not potable' achieves 61% accuracy. "
        "SVM (RBF) leads CV F1 (0.570), while Gradient Boosting and Random Forest lead test ROC-AUC (~0.66)."
    )

with tab2:
    fig = go.Figure()
    palette = ["#1C5A8A", ui.MID, ui.SKY, ui.GREEN, ui.ORANGE]
    for color, (name, c) in zip(palette, cv["test"]["models"].items(), strict=False):
        fig.add_trace(
            go.Scatter(
                x=c["fpr"],
                y=c["tpr"],
                mode="lines",
                name=f"{name} (AUC {c['auc']:.3f})",
                line=dict(width=3 if name == best_name else 1.6, color=color),
            )
        )
    fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="chance", line=dict(dash="dash", color="#999")))
    fig.update_layout(
        xaxis_title="False positive rate",
        yaxis_title="True positive rate",
        title="ROC curves on the held-out test set",
    )
    st.plotly_chart(ui.style(fig, 440), **ui.W)
    ui.human_summary(
        "<b>Why ~0.66 AUC is the honest ceiling:</b> Published 90%+ results on this dataset almost always leak "
        "test statistics through pre-split SMOTE or imputation."
    )

with tab3:
    st.markdown(
        f"Slide the threshold to see how **{best_name}** trades false alarms against missed potable water "
        "on the test set (interactive preview only; screening pages remain pinned to the safe 0.60 gate)."
    )
    thr = st.slider("Decision threshold", 0.05, 0.95, float(round(m["safe_threshold"], 2)), 0.01)
    pred = probs >= thr
    tp, fp = int((pred & (y == 1)).sum()), int((pred & (y == 0)).sum())
    fn, tn = int((~pred & (y == 1)).sum()), int((~pred & (y == 0)).sum())
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    ui.kpis([
        (f"{prec:.0%}", "precision (potable)"),
        (f"{rec:.0%}", "recall (potable)"),
        (f"{(tp + tn) / len(y):.0%}", "accuracy"),
        (str(fp), "unsafe called potable"),
    ])
    c1, c2 = st.columns([2, 3])
    cm = go.Figure(
        go.Heatmap(
            z=[[tn, fp], [fn, tp]],
            x=["Pred: not potable", "Pred: potable"],
            y=["True: not potable", "True: potable"],
            colorscale="Blues",
            showscale=False,
            text=[[tn, fp], [fn, tp]],
            texttemplate="%{text}",
            textfont={"size": 22},
        )
    )
    cm.update_yaxes(autorange="reversed")
    c1.plotly_chart(ui.style(cm, 320, legend=False), **ui.W)
    grid = np.linspace(0.05, 0.95, 91)
    pr = [((probs >= g) & (y == 1)).sum() / max((probs >= g).sum(), 1) for g in grid]
    rc = [((probs >= g) & (y == 1)).sum() / (y == 1).sum() for g in grid]
    fig = go.Figure([
        go.Scatter(x=grid, y=pr, name="Precision", line=dict(color=ui.BLUE, width=3)),
        go.Scatter(x=grid, y=rc, name="Recall", line=dict(color=ui.SKY, width=3)),
    ])
    fig.add_vline(x=thr, line_color=ui.INK, annotation_text="selected")
    fig.add_vline(
        x=m["safe_threshold"],
        line_dash="dash",
        line_color=ui.GREEN,
        annotation_text="app safety gate",
        annotation_position="bottom right",
    )
    fig.update_layout(title="Precision and recall vs threshold", xaxis_title="threshold")
    c2.plotly_chart(ui.style(fig, 320), **ui.W)

with tab4:
    imp = pd.DataFrame({
        "feature": list(m["permutation_importance_best"]),
        "Permutation (test F1 drop)": list(m["permutation_importance_best"].values()),
    })
    rf = pd.Series(m["rf_impurity_importance"])
    imp["Random Forest impurity"] = imp["feature"].map(rf)
    c1, c2 = st.columns(2)
    for col, metric, color in [(c1, "Permutation (test F1 drop)", ui.BLUE), (c2, "Random Forest impurity", ui.MID)]:
        d = imp.sort_values(metric)
        fig = px.bar(d, x=metric, y="feature", orientation="h", color_discrete_sequence=[color], title=metric)
        col.plotly_chart(ui.style(fig, 360, legend=False), **ui.W)
    ui.human_summary(
        "<b>Top drivers:</b> Sulfate and pH carry the most signal, followed by TDS, Chloramines, and Hardness."
    )

ui.footer()
