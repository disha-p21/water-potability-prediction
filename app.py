"""Multi-page Streamlit app.  Run:  streamlit run app.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for p in (ROOT, ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import streamlit as st  # noqa: E402

from views import ui  # noqa: E402

st.set_page_config(page_title="Water Potability Screener", page_icon=":material/water_drop:", layout="wide",
                   initial_sidebar_state="auto")
ui.inject_css()

pages = {
    "Overview": [st.Page("views/home.py", title="Home", icon=":material/home:", default=True)],
    "Screen water": [
        st.Page("views/screen.py", title="Screen a sample", icon=":material/water_drop:"),
        st.Page("views/batch.py", title="Batch screening", icon=":material/upload_file:"),
    ],
    "Insights": [
        st.Page("views/explorer.py", title="Data explorer", icon=":material/insights:"),
        st.Page("views/performance.py", title="Model performance", icon=":material/monitoring:"),
        st.Page("views/benchmark.py", title="Benchmark lab", icon=":material/science:"),
    ],
    "Reference": [
        st.Page("views/standards.py", title="Water standards", icon=":material/rule:"),
        st.Page("views/about.py", title="About & method", icon=":material/info:"),
    ],
}
nav = st.navigation(pages)
with st.sidebar:
    m_meta = ui.metrics()
    st.markdown(
        f'<div class="sidebar-badge">'
        f'<div class="brand-row"><span class="drop">{ui.DROPLET_SVG}</span><span>Water Potability Screener</span></div>'
        f'<div style="font-size:0.8rem;color:#BAE6FD;margin-top:4px;">ML + BIS IS 10500 · Disha Pandey</div>'
        f'<div style="font-size:0.78rem;color:#E0F2FE;margin-top:8px;">'
        f'<span class="live-dot" style="margin-right:6px;"></span>Active: <b>{m_meta["best_model"]}</b><br/>'
        f'Safety gate: <b>{m_meta["safe_threshold"]:.2f}</b> (70.5% precision)'
        f"</div></div>",
        unsafe_allow_html=True,
    )
    st.caption("Screening aid only — always confirm drinking water with a certified lab.")
nav.run()
