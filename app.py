"""Multi-page Streamlit app.  Run:  streamlit run app.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for p in (ROOT, ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import streamlit as st  # noqa: E402

from views import ui  # noqa: E402

st.set_page_config(page_title="Water Potability Screener", page_icon="💧", layout="wide",
                   initial_sidebar_state="expanded")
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
    st.markdown("### 💧 Water Potability Screener")
    st.caption("ML + IS 10500 rule screen · VOIS × AICTE major project by Disha Pandey")
    st.markdown(f"Model: **{ui.metrics()['best_model']}**  \nSafety threshold: **{ui.metrics()['safe_threshold']:.2f}**")
    st.caption("A screening aid only. Confirm with a certified lab test.")
nav.run()
