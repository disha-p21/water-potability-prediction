import html
import json
import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from views import ui
from wq.config import FEATURES, INPUT_RANGES
from wq.guidelines import LIMIT_BY_FEATURE
from wq.predict import predict

LABELS = {
    "ph": "pH",
    "Hardness": "Hardness (mg/L)",
    "Solids": "Total dissolved solids (mg/L)",
    "Chloramines": "Chloramines (mg/L)",
    "Sulfate": "Sulfate (mg/L)",
    "Conductivity": "Conductivity (µS/cm)",
    "Organic_carbon": "Organic carbon (mg/L)",
    "Trihalomethanes": "Trihalomethanes (µg/L)",
    "Turbidity": "Turbidity (NTU)",
}
STEP = {
    "ph": 0.1, "Hardness": 1.0, "Solids": 10.0, "Chloramines": 0.1,
    "Sulfate": 1.0, "Conductivity": 1.0, "Organic_carbon": 0.1,
    "Trihalomethanes": 1.0, "Turbidity": 0.1,
}
PRESETS = {
    "Clean tap-water example": {
        "ph": 7.2, "Hardness": 150.0, "Solids": 400.0, "Chloramines": 2.0, "Sulfate": 150.0,
        "Conductivity": 350.0, "Organic_carbon": 2.0, "Trihalomethanes": 40.0, "Turbidity": 0.8,
    },
    "Typical row from the dataset": {
        "ph": 7.08, "Hardness": 196.4, "Solids": 22014.1, "Chloramines": 7.12, "Sulfate": 333.8,
        "Conductivity": 426.2, "Organic_carbon": 14.3, "Trihalomethanes": 66.4, "Turbidity": 3.97,
    },
    "Acidic, cloudy borewell sample": {
        "ph": 5.9, "Hardness": 320.0, "Solids": 1500.0, "Chloramines": 1.0, "Sulfate": 260.0,
        "Conductivity": 700.0, "Organic_carbon": 6.0, "Trihalomethanes": 20.0, "Turbidity": 6.5,
    },
}

STATUS_BADGES = {
    "ok": "OK — Within acceptable",
    "above acceptable": "CAUTION — Above acceptable",
    "fail": "FAIL — Exceeds limit",
    "info": "INFO — Reference only",
    "missing": "UNMEASURED",
}


def _load(name: str) -> None:
    for f, v in PRESETS[name].items():
        st.session_state[f"v_{f}"] = v
        st.session_state[f"m_{f}"] = True


def _human_explain(result: dict) -> str:
    """Turn raw rule checks and ML probability into warm, plain-English guidance."""
    checks = result["guideline_checks"]
    failed = [c for c in checks if c["status"] == "fail"]
    caution = [c for c in checks if c["status"] == "above acceptable"]
    missing = [c for c in checks if c["status"] == "missing"]
    p_pct = f"{result['probability_potable']:.0%}"
    thr_pct = f"{result['thresholds']['safety']:.0%}"

    parts = []
    if failed:
        details = []
        for c in failed:
            name = html.escape(LABELS[c["feature"]])
            val = c["value"]
            if c["feature"] == "ph":
                details.append(f"<b>{name}</b> measured <b>{val:.2f}</b> (safe range is <b>6.5–8.5</b>)")
            else:
                ratio = val / c["permissible"]
                details.append(
                    f"<b>{name}</b> measured <b>{val:,.2f}</b> ({ratio:.1f}× the {c['permissible']:g} limit)"
                )
        parts.append("<b>Do not drink untreated:</b> " + "; ".join(details) + ".")
    elif result["verdict"] == "likely_potable":
        parts.append(
            f"<b>Why it passed:</b> Every regulated parameter is safely within acceptable limits, and the model "
            f"scored <b>{p_pct}</b> potability (clearing the <b>{thr_pct}</b> safety gate). Confirm with a certified lab."
        )
    else:
        parts.append(
            f"<b>Why it is on hold:</b> No legal limit was exceeded, but certainty is not high enough for a safe "
            f"<b>YES</b> (model score <b>{p_pct}</b> vs <b>{thr_pct}</b> safety gate). Treat as unverified until lab-tested."
        )

    if caution:
        c_names = ", ".join(html.escape(LABELS[c["feature"]]) for c in caution)
        parts.append(f"<b>Borderline readings:</b> {c_names} sit between acceptable and permissible limits.")
    if missing:
        m_names = ", ".join(html.escape(LABELS[c["feature"]]) for c in missing)
        parts.append(f"<b>Unmeasured fields:</b> {m_names} were filled with training medians for scoring only.")
    return "<br/>".join(parts)


def _style_status(val: str) -> str:
    if val.startswith("FAIL"):
        return "background-color: #FFE4E6; color: #BE123C; font-weight: 700;"
    if val.startswith("CAUTION"):
        return "background-color: #FEF3C7; color: #B45309; font-weight: 700;"
    if val.startswith("OK"):
        return "background-color: #D1FAE5; color: #15803D; font-weight: 700;"
    if val.startswith("INFO"):
        return "background-color: #E0F2FE; color: #0369A1;"
    return "background-color: #F1F5F9; color: #475569;"


if "v_ph" not in st.session_state:
    _load("Clean tap-water example")

ui.header(
    "Screen water",
    "Screen a sample",
    "Enter nine readings from a lab report or field kit to get an immediate <b>YES</b>, <b>NO</b>, or <b>HOLD</b> verdict. "
    "Untick any unmeasured parameter — it is filled with the training median and blocks a “Likely potable” pass.",
)

with st.expander("How your YES / NO verdict is decided (before you run)", expanded=False):
    ui.decision_guide()

pc1, pc2 = st.columns([3, 2])
preset = pc1.selectbox("Start from an example sample", list(PRESETS), index=0, key="preset")
pc2.write("")
pc2.button("Load example", on_click=_load, args=(preset,), **ui.W)

with st.container(border=True):
    cols = st.columns(3)
    sample: dict[str, float | None] = {}
    for i, f in enumerate(FEATURES):
        lo, hi = INPUT_RANGES[f]
        lim = LIMIT_BY_FEATURE[f]
        help_txt = (
            f"IS 10500 / EPA: acceptable ≤ {lim.acceptable}, permissible ≤ {lim.permissible}"
            if lim.acceptable is not None and f != "ph"
            else "IS 10500: 6.5 – 8.5"
            if f == "ph"
            else "No limit in IS 10500 or EPA primary rules"
        )
        with cols[i % 3]:
            measured = st.checkbox(f"{LABELS[f]}", key=f"m_{f}")
            val = st.number_input(
                LABELS[f],
                min_value=lo,
                max_value=hi,
                step=STEP[f],
                key=f"v_{f}",
                disabled=not measured,
                help=help_txt,
                label_visibility="collapsed",
            )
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
    ui.human_summary(_human_explain(r))

    ok_count = sum(1 for c in r["guideline_checks"] if c["status"] == "ok")
    reg_total = sum(1 for c in r["guideline_checks"] if c["acceptable"] is not None)
    fail_count = sum(1 for c in r["guideline_checks"] if c["status"] == "fail")
    ui.kpis([
        (f"{r['probability_potable']:.0%}", "ML probability potable"),
        (f"{r['thresholds']['safety']:.0%}", "safety gate threshold"),
        (f"{ok_count} / {reg_total}", "regulated limits passed"),
        (str(fail_count), "limit violations"),
    ])
    st.write("")

    if r["out_of_distribution"]:
        st.warning(
            "Outside the 1st–99th percentile of the training data, so the model score is less reliable for: "
            + ", ".join(r["out_of_distribution"])
        )
    if r["imputed"]:
        st.info("Not measured, filled with training medians: " + ", ".join(r["imputed"]))

    g1, g2 = st.columns([2, 3])
    with g1:
        p, thr = r["probability_potable"], r["thresholds"]
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=p * 100,
                number={"suffix": "%", "font": {"size": 44}},
                title={"text": "Model probability of “potable”"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": ui.BLUE},
                    "steps": [
                        {"range": [0, thr["safety"] * 100], "color": "#EEF3F6"},
                        {"range": [thr["safety"] * 100, 100], "color": "#D1FAE5"},
                    ],
                    "threshold": {"line": {"color": ui.GREEN, "width": 4}, "value": thr["safety"] * 100},
                },
            )
        )
        st.plotly_chart(ui.style(fig, 300, legend=False), **ui.W)
        st.caption(
            f"Green zone starts at the safety gate ({thr['safety']:.2f}), chosen so that ≥70% of "
            f"“potable” calls were correct in cross-validation. Model: {r['model']}."
        )
    with g2:
        rows = [
            c
            for c in r["guideline_checks"]
            if c["permissible"] and c["value"] == c["value"] and c["feature"] != "ph"
        ]
        ratio = [c["value"] / c["permissible"] for c in rows]
        colors = [ui.STATUS_COLORS[c["status"]] for c in rows]
        fig = go.Figure(
            go.Bar(
                x=ratio,
                y=[LABELS[c["feature"]] for c in rows],
                orientation="h",
                marker_color=colors,
                text=[f"{x:.0%}" for x in ratio],
                textposition="outside",
                hovertemplate="%{y}: %{x:.0%} of the permissible limit<extra></extra>",
            )
        )
        fig.add_vline(x=1, line_dash="dash", line_color=ui.ORANGE)
        fig.update_traces(cliponaxis=False)
        fig.update_layout(
            title="Each reading as a share of its permissible limit (log scale; dashed = limit)",
            xaxis=dict(type="log", tickformat=".0%", range=[-1.3, max(1.2, math.log10(max(ratio)) + 0.45)]),
        )
        st.plotly_chart(ui.style(fig, 300, legend=False), **ui.W)

    table = pd.DataFrame(r["guideline_checks"])[
        ["feature", "value", "unit", "acceptable", "permissible", "status", "source"]
    ]
    table["feature"] = table["feature"].map(LABELS)
    table["status"] = table["status"].map(lambda s: STATUS_BADGES.get(s, s))
    styled = table.style.map(_style_status, subset=["status"])
    st.dataframe(
        styled,
        hide_index=True,
        **ui.W,
        column_config={"value": st.column_config.NumberColumn(format="%.2f")},
    )
    st.download_button(
        "Download this report (JSON)",
        json.dumps(r, indent=2, default=str),
        "screening_report.json",
        "application/json",
    )

st.write("")
ui.disclaimer()
ui.footer()
