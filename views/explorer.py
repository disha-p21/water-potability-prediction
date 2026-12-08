import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from views import ui
from wq.config import FEATURES, TARGET
from wq.guidelines import LIMIT_BY_FEATURE

df = ui.dataset().copy()
df["Class"] = df[TARGET].map({0: "Not potable", 1: "Potable"})

ui.header(
    "Insights",
    "Data explorer",
    "Inspect the 3,276 samples behind the model. Every chart is interactive — pinch/zoom or tap legend items on mobile.",
)
miss = df[FEATURES].isna().sum()
ui.kpis([
    (f"{len(df):,}", "samples"),
    ("9 + 1", "features + label"),
    (f"{int(miss.sum()):,}", "missing cells"),
    (f"{df[TARGET].mean():.0%}", "labelled potable"),
    (f"{df[FEATURES].corrwith(df[TARGET]).abs().max():.3f}", "max |correlation| with label"),
])
st.write("")

t1, t2, t3, t4, t5 = st.tabs(["Distributions", "Relationships", "Correlation", "Missing values", "Labels vs standards"])

with t1:
    f = st.selectbox("Choose a water parameter", FEATURES, index=4)
    c1, c2 = st.columns([3, 2])
    fig = px.histogram(
        df,
        x=f,
        color="Class",
        barmode="overlay",
        nbins=45,
        opacity=0.65,
        color_discrete_map=ui.CLASS_COLORS,
        title=f"Distribution of {f} by class",
    )
    lim = LIMIT_BY_FEATURE[f]
    if lim.permissible is not None:
        fig.add_vline(x=lim.permissible, line_dash="dash", line_color=ui.ORANGE, annotation_text="permissible limit")
    c1.plotly_chart(ui.style(fig, 360), **ui.W)
    fig = px.box(
        df,
        x="Class",
        y=f,
        color="Class",
        color_discrete_map=ui.CLASS_COLORS,
        points=False,
        title="Spread by class",
    )
    c2.plotly_chart(ui.style(fig, 360, legend=False), **ui.W)
    ui.human_summary(
        "<b>What this shows:</b> Both classes sit right on top of each other with nearly identical medians, "
        "explaining why simple single-feature thresholds cannot separate potable from non-potable rows here."
    )
    st.dataframe(df.groupby("Class")[FEATURES].median().T.round(2), **ui.W)

with t2:
    c1, c2 = st.columns(2)
    x = c1.selectbox("X axis", FEATURES, index=0)
    y = c2.selectbox("Y axis", FEATURES, index=4)
    fig = px.scatter(
        df.sample(1500, random_state=1),
        x=x,
        y=y,
        color="Class",
        opacity=0.6,
        color_discrete_map=ui.CLASS_COLORS,
        title=f"{y} vs {x} (1,500-sample view)",
    )
    st.plotly_chart(ui.style(fig, 440), **ui.W)
    ui.human_summary(
        "<b>What this shows:</b> No clean linear boundary separates the two classes in any 2D slice, "
        "which is why non-linear kernel/tree models outperform Logistic Regression."
    )

with t3:
    corr = df[FEATURES + [TARGET]].corr()
    fig = go.Figure(
        go.Heatmap(
            z=corr.values,
            x=corr.columns,
            y=corr.columns,
            colorscale="RdBu",
            zmid=0,
            text=corr.round(2).values,
            texttemplate="%{text}",
            textfont={"size": 10},
        )
    )
    st.plotly_chart(ui.style(fig, 520, legend=False), **ui.W)
    ui.human_summary(
        "<b>What this shows:</b> Pairwise linear correlations are near zero across all 9 features and `Potability` (|r| < 0.04)."
    )

with t4:
    m = (miss[miss > 0] / len(df)).sort_values(ascending=True).reset_index()
    m.columns = ["feature", "share"]
    fig = px.bar(
        m,
        x="share",
        y="feature",
        orientation="h",
        text=m["share"].map("{:.1%}".format),
        color_discrete_sequence=[ui.MID],
        title="Share of missing values",
    )
    fig.update_xaxes(tickformat=".0%")
    st.plotly_chart(ui.style(fig, 300, legend=False), **ui.W)
    ui.human_summary(
        "<b>Leak-free handling:</b> Sulfate (23.8%), pH (15.0%), and Trihalomethanes (4.9%) are imputed with "
        "<b>training-fold medians inside each pipeline</b>, never before the 80/20 split."
    )

with t5:
    rows = []
    for f in FEATURES:
        lim = LIMIT_BY_FEATURE[f]
        if lim.permissible is None:
            continue
        for cls, part in df.groupby("Class"):
            col = part[f].dropna()
            bad = ((col < lim.low) | (col > lim.acceptable)) if f == "ph" else (col > lim.permissible)
            rows.append({"parameter": f, "Class": cls, "share": bad.mean()})
    data = pd.DataFrame(rows)
    fig = px.bar(
        data,
        x="share",
        y="parameter",
        color="Class",
        barmode="group",
        orientation="h",
        color_discrete_map=ui.CLASS_COLORS,
        title="Share of samples breaking the permissible limit",
        text=data["share"].map("{:.0%}".format),
    )
    fig.update_xaxes(tickformat=".0%", range=[0, 1.12])
    st.plotly_chart(ui.style(fig, 400), **ui.W)
    st.error(
        "Samples labelled potable break real limits almost as often as non-potable ones: 99.7% exceed the "
        "IS 10500 permissible TDS limit. That is why this app enforces an independent safety-rule override."
    )

ui.footer()
