import json
import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from views import ui
from wq.config import FEATURES, INPUT_RANGES
from wq.guidelines import LIMIT_BY_FEATURE
from wq.predict import predict

LABELS = {"ph": "pH", "Hardness": "Hardness (mg/L)", "Solids": "Total dissolved solids (mg/L)",
          "Chloramines": "Chloramines (mg/L)", "Sulfate": "Sulfate (mg/L)", "Conductivity": "Conductivity (µS/cm)",
          "Organic_carbon": "Organic carbon (mg/L)", "Trihalomethanes": "Trihalomethanes (µg/L)",
          "Turbidity": "Turbidity (NTU)"}
STEP = {"ph": 0.1, "Hardness": 1.0, "Solids": 10.0, "Chloramines": 0.1, "Sulfate": 1.0, "Conductivity": 1.0,
        "Organic_carbon": 0.1, "Trihalomethanes": 1.0, "Turbidity": 0.1}
PRESETS = {
    "Clean tap-water example": {"ph": 7.2, "Hardness": 150.0, "Solids": 400.0, "Chloramines": 2.0, "Sulfate": 150.0,
                                "Conductivity": 350.0, "Organic_carbon": 2.0, "Trihalomethanes": 40.0, "Turbidity": 0.8},
    "Typical row from the dataset": {"ph": 7.08, "Hardness": 196.4, "Solids": 22014.1, "Chloramines": 7.12,
                                     "Sulfate": 333.8, "Conductivity": 426.2, "Organic_carbon": 14.3,
                                     "Trihalomethanes": 66.4, "Turbidity": 3.97},
    "Acidic, cloudy borewell sample": {"ph": 5.9, "Hardness": 320.0, "Solids": 1500.0, "Chloramines": 1.0,
                                       "Sulfate": 260.0, "Conductivity": 700.0, "Organic_carbon": 6.0,
                                       "Trihalomethanes": 20.0, "Turbidity": 6.5},
}


def _load(name: str) -> None:
    for f, v in PRESETS[name].items():
        st.session_state[f"v_{f}"] = v
        st.session_state[f"m_{f}"] = True


if "v_ph" not in st.session_state:
    _load("Clean tap-water example")

ui.header("Screen water", "Screen a sample",
          "Enter the nine readings from a lab report or a field kit. Untick a parameter you did not measure: it is "
          "filled with the training median and the verdict can no longer be “Likely potable”.")

pc1, pc2 = st.columns([3, 2])
preset = pc1.selectbox("Start from an example", list(PRESETS), index=0, key="preset")
pc2.write("")
pc2.button("Load example", on_click=_load, args=(preset,), **ui.W)

with st.container(border=True):
    cols = st.columns(3)
    sample: dict[str, float | None] = {}
    for i, f in enumerate(FEATURES):
        lo, hi = INPUT_RANGES[f]
        lim = LIMIT_BY_FEATURE[f]
        help_txt = (f"IS 10500 / EPA: acceptable ≤ {lim.acceptable}, permissible ≤ {lim.permissible}"
                    if lim.acceptable is not None and f != "ph" else
                    "IS 10500: 6.5 – 8.5" if f == "ph" else "No limit in IS 10500 or EPA primary rules")
        with cols[i % 3]:
            measured = st.checkbox(f"{LABELS[f]}", key=f"m_{f}")
            val = st.number_input(LABELS[f], min_value=lo, max_value=hi, step=STEP[f], key=f"v_{f}",
                                  disabled=not measured, help=help_txt, label_visibility="collapsed")
            sample[f] = val if measured else None
    go_clicked = st.button("Screen this sample", type="primary", **ui.W)

if go_clicked or st.session_state.get("last_result"):
    if go_clicked:
        try:
            st.session_state["last_result"] = predict(sample, ui.bundle())
        except ValueError as exc:
            st.error(str(exc))
            st.stop()
    r = st.session_state["last_result"]
    st.write("")
    ui.verdict_card(r["verdict"], r["overall"], r["reason"])
    if r["out_of_distribution"]:
        st.warning("Outside the 1st–99th percentile of the training data, so the model score is less reliable for: "
                   + ", ".join(r["out_of_distribution"]))
    if r["imputed"]:
        st.info("Not measured, filled with training medians: " + ", ".join(r["imputed"]))

    g1, g2 = st.columns([2, 3])
    with g1:
        p, thr = r["probability_potable"], r["thresholds"]
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=p * 100, number={"suffix": "%", "font": {"size": 44}},
            title={"text": "Model probability of “potable”"},
            gauge={"axis": {"range": [0, 100]}, "bar": {"color": ui.BLUE},
                   "steps": [{"range": [0, thr["safety"] * 100], "color": "#EEF3F6"},
                             {"range": [thr["safety"] * 100, 100], "color": "#DDF0E0"}],
                   "threshold": {"line": {"color": ui.GREEN, "width": 4}, "value": thr["safety"] * 100}}))
        st.plotly_chart(ui.style(fig, 300, legend=False), **ui.W)
        st.caption(f"Green zone starts at the safety threshold ({thr['safety']:.2f}), chosen so that ≥70% of "
                   f"“potable” calls were correct in cross-validation. Model: {r['model']}.")
    with g2:
        rows = [c for c in r["guideline_checks"] if c["permissible"] and c["value"] == c["value"] and c["feature"] != "ph"]
        ratio = [c["value"] / c["permissible"] for c in rows]
        colors = [ui.STATUS_COLORS[c["status"]] for c in rows]
        fig = go.Figure(go.Bar(x=ratio, y=[LABELS[c["feature"]] for c in rows], orientation="h", marker_color=colors,
                               text=[f"{x:.0%}" for x in ratio], textposition="outside",
                               hovertemplate="%{y}: %{x:.0%} of the permissible limit<extra></extra>"))
        fig.add_vline(x=1, line_dash="dash", line_color=ui.ORANGE)
        fig.update_traces(cliponaxis=False)
        fig.update_layout(title="Each reading as a share of its permissible limit (log scale; dashed = limit)",
                          xaxis=dict(type="log", tickformat=".0%", range=[-1.3, max(1.2, math.log10(max(ratio)) + 0.45)]))
        st.plotly_chart(ui.style(fig, 300, legend=False), **ui.W)

    table = pd.DataFrame(r["guideline_checks"])[["feature", "value", "unit", "acceptable", "permissible", "status", "source"]]
    table["feature"] = table["feature"].map(LABELS)
    st.dataframe(table, hide_index=True, **ui.W,
                 column_config={"value": st.column_config.NumberColumn(format="%.2f"),
                                "status": st.column_config.TextColumn("status", help="ok · above acceptable · fail · info")})
    st.download_button("Download this report (JSON)", json.dumps(r, indent=2, default=str),
                       "screening_report.json", "application/json")

st.write("")
ui.disclaimer()
ui.footer()
