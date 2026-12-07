"""Streamlit screening app.  Run:  streamlit run app.py"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from wq.config import FEATURES, FIG_DIR, INPUT_RANGES, MODEL_DIR  # noqa: E402
from wq.guidelines import LIMIT_BY_FEATURE  # noqa: E402
from wq.predict import load_bundle, predict, predict_batch  # noqa: E402

st.set_page_config(
    page_title="Water Potability Screener",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded",
)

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

PRESETS: dict[str, dict[str, float | None]] = {
    "Clean Reference Water": {
        "ph": 7.2, "Hardness": 150.0, "Solids": 400.0, "Chloramines": 2.0,
        "Sulfate": 150.0, "Conductivity": 350.0, "Organic_carbon": 2.0,
        "Trihalomethanes": 40.0, "Turbidity": 0.8,
    },
    "Dataset Median Sample": {
        "ph": 7.04, "Hardness": 197.0, "Solids": 20928.0, "Chloramines": 7.13,
        "Sulfate": 333.0, "Conductivity": 422.0, "Organic_carbon": 14.2,
        "Trihalomethanes": 66.6, "Turbidity": 3.96,
    },
    "High TDS & Chloramine Fail": {
        "ph": 8.9, "Hardness": 420.0, "Solids": 3400.0, "Chloramines": 6.5,
        "Sulfate": 450.0, "Conductivity": 680.0, "Organic_carbon": 18.0,
        "Trihalomethanes": 95.0, "Turbidity": 6.2,
    },
    "Partial Reading (Missing pH & Sulfate)": {
        "ph": None, "Hardness": 180.0, "Solids": 450.0, "Chloramines": 2.5,
        "Sulfate": None, "Conductivity": 380.0, "Organic_carbon": 3.2,
        "Trihalomethanes": 45.0, "Turbidity": 0.9,
    },
}

DEFAULTS = PRESETS["Clean Reference Water"]

CUSTOM_CSS = """
<style>
.hero-card {
    background: linear-gradient(135deg, #061A33 0%, #0B2D4F 55%, #0C3B5E 100%);
    border: 1px solid rgba(56, 189, 248, 0.35);
    border-radius: 14px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
}
.hero-title {
    font-size: 1.85rem;
    font-weight: 800;
    color: #F8FAFC;
    margin: 0 0 0.25rem 0;
}
.hero-sub {
    color: #94A3B8;
    font-size: 0.95rem;
    margin: 0;
}
.verdict-box {
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin: 0.5rem 0 1rem 0;
    font-weight: 600;
}
.verdict-fail {
    background: rgba(225, 29, 72, 0.14);
    border: 1px solid rgba(251, 113, 133, 0.55);
    color: #FECDD3;
}
.verdict-pass {
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(52, 211, 153, 0.55);
    color: #D1FAE5;
}
.verdict-warn {
    background: rgba(245, 158, 11, 0.14);
    border: 1px solid rgba(251, 191, 36, 0.55);
    color: #FEF3C7;
}
</style>
"""


@st.cache_resource
def bundle():
    return load_bundle()


@st.cache_data
def metrics() -> dict:
    return json.loads((MODEL_DIR / "metrics.json").read_text(encoding="utf-8"))


def _apply_preset(preset_name: str) -> None:
    values = PRESETS[preset_name]
    for feat in FEATURES:
        val = values[feat]
        st.session_state[f"k_{feat}"] = val is not None
        if val is not None:
            st.session_state[feat] = float(val)


def _init_session_state() -> None:
    for feat in FEATURES:
        if f"k_{feat}" not in st.session_state:
            st.session_state[f"k_{feat}"] = DEFAULTS[feat] is not None
        if feat not in st.session_state:
            st.session_state[feat] = float(DEFAULTS[feat] or 0.0)


def _plot_limit_ratios(checks: list[dict]) -> plt.Figure:
    """Plot measured values as a percentage of each parameter's permissible limit."""
    rows = []
    for row in checks:
        perm = row["permissible"]
        val = row["value"]
        if perm is None or val is None or val != val or row["feature"] == "ph":
            continue
        pct = (float(val) / float(perm)) * 100.0
        rows.append((row["feature"], pct, row["status"]))

    fig, ax = plt.subplots(figsize=(7.5, 3.2), facecolor="#040D1A")
    ax.set_facecolor("#071526")
    if not rows:
        ax.text(0.5, 0.5, "No measurable upper-bound limits available", ha="center", va="center", color="#94A3B8")
        ax.axis("off")
        return fig

    names = [r[0] for r in rows][::-1]
    pcts = [r[1] for r in rows][::-1]
    colors = [
        "#FB7185" if r[2] == "fail" else ("#FBBF24" if r[2] == "above acceptable" else "#34D399")
        for r in rows
    ][::-1]

    bars = ax.barh(names, pcts, color=colors, height=0.58, edgecolor="none")
    ax.axvline(100.0, color="#F87171", linestyle="--", linewidth=1.3, label="Permissible limit (100%)")
    ax.set_xlabel("% of Permissible Limit (BIS IS 10500 / US EPA)", color="#CBD5E1", fontsize=9)
    ax.tick_params(colors="#CBD5E1", labelsize=9)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("bottom", "left"):
        ax.spines[spine].set_color("#1E3A5F")
    for bar, pct in zip(bars, pcts):
        ax.text(
            pct + max(pcts) * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"{pct:.0f}%",
            va="center",
            color="#E2E8F0",
            fontsize=8.5,
        )
    ax.set_xlim(0, max(120.0, max(pcts) * 1.18))
    ax.legend(loc="lower right", frameon=False, labelcolor="#FDA4AF", fontsize=8.5)
    fig.tight_layout()
    return fig


def _style_status(val: str) -> str:
    palette = {
        "ok": "background-color: rgba(16, 185, 129, 0.22); color: #6EE7B7;",
        "above acceptable": "background-color: rgba(245, 158, 11, 0.22); color: #FDE68A;",
        "fail": "background-color: rgba(225, 29, 72, 0.24); color: #FDA4AF;",
        "info": "background-color: rgba(56, 189, 248, 0.18); color: #7DD3FC;",
        "missing": "background-color: rgba(148, 163, 184, 0.2); color: #CBD5E1;",
    }
    return palette.get(val, "")


_init_session_state()
m = metrics()
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

st.markdown(
    """
    <div class="hero-card">
      <div class="hero-title">💧 Water Potability Screener</div>
      <p class="hero-sub">
        Leak-free ML screening paired with <b>BIS IS 10500:2012</b> &amp; <b>US EPA</b> drinking-water limits.
        Screening aid only — always verify drinking water in an accredited laboratory.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("⚡ Quick Presets")
    selected_preset = st.selectbox("Load sample profile", list(PRESETS.keys()))
    if st.button("Apply preset", width="stretch"):
        _apply_preset(selected_preset)
        st.rerun()

    st.divider()
    st.header("🤖 Active Model")
    best_name = m["best_model"]
    best_cv = m["models"][best_name]["cv_f1"]
    best_auc = m["models"][best_name]["test"]["roc_auc"]
    st.metric("Selected Model", best_name)
    col_a, col_b = st.columns(2)
    col_a.metric("5-Fold CV F1", f"{best_cv:.3f}")
    col_b.metric("Safety Cutoff", f"{m['safe_threshold']:.2f}")
    st.caption(f"Test ROC-AUC: **{best_auc:.3f}** · Training samples: **{m['n_train']}**")

    st.divider()
    st.caption(
        "Verdict is **Likely potable** only when every regulated parameter passes "
        "BIS IS 10500 / US EPA limits *and* ML probability ≥ safety cutoff."
    )

tab_one, tab_batch, tab_model = st.tabs(["🧪 Single Sample", "📂 Batch CSV", "📊 Model & Visual Report"])

with tab_one:
    cols = st.columns(3)
    sample = {}
    medians = m.get("train_medians", {})
    for i, f in enumerate(FEATURES):
        lo, hi = INPUT_RANGES[f]
        lim = LIMIT_BY_FEATURE[f]
        help_txt = f"{lim.source} | Train median: {medians.get(f, 'n/a')}"
        with cols[i % 3]:
            known = st.checkbox(f"{LABELS[f]} measured", key=f"k_{f}")
            sample[f] = (
                st.number_input(
                    LABELS[f],
                    min_value=lo,
                    max_value=hi,
                    key=f,
                    disabled=not known,
                    help=help_txt,
                )
                if known
                else None
            )

    if st.button("Screen sample", type="primary"):
        try:
            r = predict(sample, bundle())
        except ValueError as exc:
            st.error(str(exc))
        else:
            css_cls = {"Not": "verdict-fail", "Lik": "verdict-pass", "Unc": "verdict-warn"}[r["overall"][:3]]
            icon = {"Not": "🔴", "Lik": "🟢", "Unc": "🟡"}[r["overall"][:3]]
            st.markdown(
                f'<div class="verdict-box {css_cls}">{icon} {r["overall"]}</div>',
                unsafe_allow_html=True,
            )

            csum = r["compliance_summary"]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("ML Probability Potable", f"{r['probability_potable']:.1%}")
            c2.metric("Safety Threshold", f"{r['thresholds']['safety']:.0%}")
            c3.metric("Guideline Screen", r["guideline_verdict"].upper())
            c4.metric("Limits Passed", f"{csum['passed_count']} / {csum['regulated_total']}")

            if r["out_of_distribution"]:
                st.warning(
                    "Outside the 1st–99th percentile of the training data (ML probability may be extrapolated): "
                    + ", ".join(r["out_of_distribution"])
                )
            if r["imputed"]:
                st.info("Imputed with training medians: " + ", ".join(r["imputed"]))

            col_tbl, col_viz = st.columns([1.25, 1.0])
            with col_tbl:
                df_checks = pd.DataFrame(r["guideline_checks"])[
                    ["feature", "value", "unit", "acceptable", "permissible", "status", "source"]
                ]
                styled = df_checks.style.map(_style_status, subset=["status"])
                st.dataframe(styled, hide_index=True, width="stretch")
            with col_viz:
                fig = _plot_limit_ratios(r["guideline_checks"])
                st.pyplot(fig, width="stretch")
                plt.close(fig)

            st.download_button(
                "Download screening report (JSON)",
                data=json.dumps(r, indent=2, default=str),
                file_name="water_screening_report.json",
                mime="application/json",
            )

with tab_batch:
    st.write("Upload a CSV containing the 9 parameter columns (`" + "`, `".join(FEATURES) + "`). Blank cells are imputed automatically.")
    template_df = pd.DataFrame(
        [
            PRESETS["Clean Reference Water"],
            PRESETS["Dataset Median Sample"],
            PRESETS["High TDS & Chloramine Fail"],
        ]
    )
    st.download_button(
        "Download sample CSV template",
        data=template_df.to_csv(index=False),
        file_name="water_samples_template.csv",
        mime="text/csv",
    )

    up = st.file_uploader("Upload CSV file", type="csv")
    if up is not None:
        data = pd.read_csv(up)
        try:
            res = predict_batch(data, bundle(), max_rows=5000)
        except ValueError as exc:
            st.error(str(exc))
        else:
            counts = res["overall"].str.split(" —").str[0].value_counts()
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Rows Screened", len(res))
            k2.metric("Not Potable", int(counts.get("Not potable", 0)))
            k3.metric("Likely Potable", int(counts.get("Likely potable", 0)))
            k4.metric("Uncertain", int(counts.get("Uncertain", 0)))

            verdict_filter = st.multiselect(
                "Filter by guideline verdict",
                options=sorted(res["guideline_verdict"].dropna().unique().tolist()),
                default=sorted(res["guideline_verdict"].dropna().unique().tolist()),
            )
            filtered = res[res["guideline_verdict"].isin(verdict_filter)]
            st.dataframe(filtered, width="stretch")
            st.download_button(
                "Download screening results (CSV)",
                data=res.to_csv(index=False),
                file_name="screening_results.csv",
                mime="text/csv",
            )

with tab_model:
    st.subheader(f"Selected Model: {m['best_model']} (chosen by 5-fold CV F1, never test score)")
    rows = [{"Model": k, "CV F1": v["cv_f1"], **v["test"]} for k, v in m["models"].items()]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

    thr = pd.DataFrame(
        [
            {"Threshold": f"F1-optimal ({m['threshold']:.2f})", **m["best_model_test_at_threshold"]},
            {
                "Threshold": f"Safety-first ({m['safe_threshold']:.2f}) — used by app",
                **{k: v for k, v in m["best_model_test_at_safe_threshold"].items() if k != "confusion_matrix"},
            },
        ]
    )
    st.write("Decision thresholds (tuned on out-of-fold training predictions; evaluated once on test set):")
    st.dataframe(thr, hide_index=True, width="stretch")

    fig_files = sorted(FIG_DIR.glob("*.png"))
    if fig_files:
        st.subheader("Diagnostic Figures")
        selected_fig = st.selectbox("Select chart", fig_files, format_func=lambda p: p.name)
        st.image(str(selected_fig), width="stretch")

    st.info(
        "**Limitations.** Feature–label correlations in this dataset are all below 0.04, and "
        "almost every 'potable' row breaks IS 10500 limits (TDS > 2,000 mg/L in 99.7%, chloramines "
        "> 4 mg/L in 97.2%). ROC-AUC is ~0.66 max, so the app pairs the model with hard regulatory rules "
        "and reports 'Likely potable' only when both agree."
    )
