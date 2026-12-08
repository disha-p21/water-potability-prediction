"""Shared UI helpers: mobile-first animated CSS, inline SVG accents, responsive grids, and chart styling."""
from __future__ import annotations

import html
import inspect

import plotly.graph_objects as go
import streamlit as st

from wq import artifacts

INK, BLUE, MID, SKY, MUTED = "#14233A", "#1C6FA8", "#2E8FC4", "#5FB7DD", "#4A5B6E"
ORANGE, AMBER, GREEN, TINT, LINE = "#C2410C", "#B45309", "#15803D", "#F0F8FC", "#D5E3EA"
CLASS_COLORS = {"Not potable": "#1C5A8A", "Potable": "#5FB7DD"}
STATUS_COLORS = {"ok": GREEN, "above acceptable": AMBER, "fail": ORANGE, "info": MUTED, "missing": MUTED}
# Full-width layout kwarg: Streamlit >= 1.4x takes width="stretch"; the older Streamlit bundled with
# stlite (browser build) only understands use_container_width=True.
_W = inspect.signature(st.button).parameters.get("width")
W = {"width": "stretch"} if _W is not None and isinstance(_W.default, str) else {"use_container_width": True}

VERDICT_STYLE = {
    "not_potable": ("linear-gradient(135deg, #FFF1F2 0%, #FFE4E6 100%)", "#BE123C", "✕", "NO — DO NOT DRINK"),
    "likely_potable": ("linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%)", "#15803D", "✓", "YES — LIKELY POTABLE"),
    "uncertain": ("linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%)", "#B45309", "?", "HOLD — LAB TEST NEEDED"),
}

DROPLET_SVG = (
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
    '<path d="M12 2.5C12 2.5 5.5 10.2 5.5 14.8A6.5 6.5 0 1 0 18.5 14.8C18.5 10.2 12 2.5 12 2.5Z" '
    'fill="url(#dropGrad)" stroke="#7DD3FC" stroke-width="1.2"/>'
    '<defs><linearGradient id="dropGrad" x1="6" y1="3" x2="18" y2="21" gradientUnits="userSpaceOnUse">'
    '<stop stop-color="#67E8F9"/><stop offset="1" stop-color="#0284C7"/>'
    "</linearGradient></defs></svg>"
)

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, .stButton button {{
  font-family: 'Fira Sans', sans-serif;
}}
h1, h2, h3 {{
  font-family: 'Fira Sans', sans-serif;
  font-weight: 800;
  letter-spacing: -0.015em;
  color: {INK};
}}
.block-container {{
  padding-top: 2.8rem;
  padding-bottom: 2.5rem;
  max-width: 1240px;
}}

.stButton button, .stDownloadButton button {{
  min-height: 44px;
  border-radius: 10px;
  font-weight: 600;
  transition: transform 0.16s ease, box-shadow 0.16s ease;
}}
.stButton button:hover, .stDownloadButton button:hover {{
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(28, 111, 168, 0.14);
}}
[data-baseweb="tab-list"] {{
  overflow-x: auto;
  scrollbar-width: none;
  gap: 6px;
}}
[data-baseweb="tab-list"]::-webkit-scrollbar {{ display: none; }}
[data-baseweb="tab"] {{ white-space: nowrap; }}

@keyframes fadeSlideUp {{
  from {{ opacity: 0; transform: translateY(12px); }}
  to {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes flowShift {{
  0% {{ background-position: 0% 50%; }}
  50% {{ background-position: 100% 50%; }}
  100% {{ background-position: 0% 50%; }}
}}
@keyframes pulseHalo {{
  0% {{ box-shadow: 0 0 0 0 rgba(28, 111, 168, 0.35); }}
  70% {{ box-shadow: 0 0 0 15px rgba(28, 111, 168, 0); }}
  100% {{ box-shadow: 0 0 0 0 rgba(28, 111, 168, 0); }}
}}
@keyframes livePulse {{
  0%, 100% {{ opacity: 1; transform: scale(1); }}
  50% {{ opacity: 0.45; transform: scale(0.85); }}
}}
@keyframes floatDrop {{
  0%, 100% {{ transform: translateY(0px); }}
  50% {{ transform: translateY(-4px); }}
}}
@keyframes waveSlide {{
  from {{ transform: translateX(0); }}
  to {{ transform: translateX(-160px); }}
}}

.kicker {{
  font-size: 0.76rem;
  font-weight: 700;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: {BLUE};
  margin-bottom: 0.2rem;
  animation: fadeSlideUp 0.35s ease-out;
}}
.lede {{
  font-size: 1.06rem;
  color: {MUTED};
  line-height: 1.55;
  max-width: 60rem;
  animation: fadeSlideUp 0.42s ease-out;
}}

/* Animated ocean showcase ribbon */
.motion-ribbon {{
  background: linear-gradient(125deg, #06213E 0%, #0D3D6B 48%, #0E5E8A 100%);
  background-size: 200% 200%;
  animation: flowShift 12s ease infinite, fadeSlideUp 0.45s ease-out;
  border-radius: 16px;
  padding: 15px 20px;
  margin: 0.5rem 0 1rem 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  border: 1px solid rgba(95, 183, 221, 0.35);
  box-shadow: 0 10px 26px rgba(6, 33, 62, 0.12);
}}
.motion-ribbon .left {{
  display: flex;
  align-items: center;
  gap: 12px;
  color: #F8FAFC;
  font-size: 0.94rem;
  line-height: 1.4;
}}
.motion-ribbon .drop-wrap {{
  flex: none;
  width: 38px;
  height: 38px;
  border-radius: 11px;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(125, 211, 252, 0.35);
  display: flex;
  align-items: center;
  justify-content: center;
  animation: floatDrop 3.2s ease-in-out infinite;
}}
.motion-ribbon .status-pill {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.45);
  border: 1px solid rgba(110, 231, 183, 0.4);
  color: #D1FAE5;
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.04em;
}}
.live-dot {{
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #34D399;
  display: inline-block;
  animation: livePulse 1.8s ease-in-out infinite;
}}

.wave-sep {{
  width: 100%;
  height: 18px;
  overflow: hidden;
  margin: 0.8rem 0 0.6rem 0;
  opacity: 0.85;
}}
.wave-sep svg {{
  width: 140%;
  height: 18px;
  animation: waveSlide 7s linear infinite;
}}

/* Responsive CSS Grids with staggered entrance animations */
.grid-kpis {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
  gap: 12px;
  margin: 0.4rem 0 0.8rem 0;
}}
.grid-cards {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(225px, 1fr));
  gap: 14px;
  margin: 0.35rem 0 0.65rem 0;
}}
.grid-rules {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 14px;
  margin: 0.4rem 0 0.8rem 0;
}}
.grid-steps {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
  gap: 12px;
  margin: 0.4rem 0 0.8rem 0;
}}

.kpi, .card, .rule-card, .step {{ animation: fadeSlideUp 0.5s ease-out both; }}
.grid-kpis > :nth-child(2), .grid-cards > :nth-child(2), .grid-rules > :nth-child(2),
.grid-steps > :nth-child(2) {{ animation-delay: 0.05s; }}
.grid-kpis > :nth-child(3), .grid-cards > :nth-child(3), .grid-rules > :nth-child(3),
.grid-steps > :nth-child(3) {{ animation-delay: 0.10s; }}
.grid-kpis > :nth-child(4), .grid-cards > :nth-child(4),
.grid-steps > :nth-child(4) {{ animation-delay: 0.15s; }}
.grid-kpis > :nth-child(5), .grid-steps > :nth-child(5) {{ animation-delay: 0.20s; }}

.kpi {{
  background: linear-gradient(180deg, #F6FBFE 0%, #EAF4FA 100%);
  border: 1px solid {LINE};
  border-radius: 16px;
  padding: 15px 17px;
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}}
.kpi:hover {{
  transform: translateY(-3px);
  border-color: {SKY};
  box-shadow: 0 8px 20px rgba(28, 111, 168, 0.10);
}}
.kpi .v {{ font-size: 1.8rem; font-weight: 800; color: {BLUE}; line-height: 1.08; }}
.kpi .l {{ font-size: 0.85rem; color: {MUTED}; margin-top: 5px; line-height: 1.35; }}

.card {{
  background: #FFFFFF;
  border: 1px solid {LINE};
  border-radius: 16px;
  padding: 17px 19px;
  box-shadow: 0 4px 14px rgba(20, 35, 58, 0.04);
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}}
.card:hover {{
  transform: translateY(-3px);
  border-color: {MID};
  box-shadow: 0 10px 24px rgba(28, 111, 168, 0.12);
}}
.card h4 {{ margin: 0 0 6px 0; font-size: 1.02rem; color: {INK}; }}
.card p {{ margin: 0; color: {MUTED}; font-size: 0.93rem; line-height: 1.5; }}

.rule-card {{
  border-radius: 16px;
  padding: 16px 18px;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}}
.rule-card:hover {{
  transform: translateY(-2px);
  box-shadow: 0 8px 18px rgba(20, 35, 58, 0.06);
}}
.rule-card .tag {{
  display: inline-block;
  font-size: 0.72rem;
  font-weight: 800;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  padding: 3px 10px;
  border-radius: 999px;
  margin-bottom: 8px;
}}
.rule-card h4 {{ margin: 0 0 5px 0; font-size: 1.02rem; }}
.rule-card p {{ margin: 0; font-size: 0.91rem; line-height: 1.48; }}

.verdict {{
  border-radius: 18px;
  padding: 20px 24px;
  display: flex;
  gap: 18px;
  align-items: center;
  border: 2px solid transparent;
  box-shadow: 0 10px 28px rgba(20, 35, 58, 0.08);
  animation: fadeSlideUp 0.4s ease-out;
}}
.verdict .icon {{
  flex: none;
  width: 58px;
  height: 58px;
  border-radius: 50%;
  color: #fff;
  font-size: 1.8rem;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: pulseHalo 2.2s infinite;
}}
.verdict .badge {{
  display: inline-block;
  font-size: 0.74rem;
  font-weight: 800;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: #fff;
  padding: 3px 10px;
  border-radius: 999px;
  margin-bottom: 6px;
}}
.verdict .t {{ font-size: 1.38rem; font-weight: 800; line-height: 1.22; }}
.verdict .r {{ color: {INK}; margin-top: 5px; font-size: 0.96rem; line-height: 1.45; }}

.human-box {{
  background: #F8FBFD;
  border-left: 4px solid {BLUE};
  border-radius: 0 12px 12px 0;
  padding: 13px 16px;
  margin: 0.75rem 0 1rem 0;
  color: {INK};
  font-size: 0.94rem;
  line-height: 1.55;
  animation: fadeSlideUp 0.45s ease-out;
}}

.note {{
  border-radius: 12px;
  padding: 13px 16px;
  background: #FFF7ED;
  border: 1px solid #FDBA74;
  color: #7C2D12;
  font-size: 0.92rem;
  line-height: 1.48;
}}
.pill {{
  display: inline-block;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 700;
}}
.step {{
  display: flex;
  gap: 12px;
  align-items: flex-start;
  background: #F8FBFD;
  border: 1px solid {LINE};
  border-radius: 14px;
  padding: 14px;
}}
.step .n {{
  flex: none;
  width: 30px;
  height: 30px;
  border-radius: 0 50% 50% 50%;
  transform: rotate(45deg);
  background: {BLUE};
  display: flex;
  align-items: center;
  justify-content: center;
}}
.step .n span {{ transform: rotate(-45deg); color: #fff; font-weight: 800; font-size: 0.85rem; }}
.step b {{ color: {INK}; }}
.step div {{ color: {MUTED}; font-size: 0.9rem; line-height: 1.42; }}

.sidebar-badge {{
  background: linear-gradient(135deg, #072442 0%, #0E4A7B 100%);
  background-size: 180% 180%;
  animation: flowShift 10s ease infinite;
  color: #F8FAFC;
  border-radius: 14px;
  padding: 14px 16px;
  margin-bottom: 0.75rem;
  border: 1px solid rgba(95, 183, 221, 0.35);
}}
.sidebar-badge .brand-row {{
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 1.02rem;
  font-weight: 800;
}}
.sidebar-badge .drop {{
  display: inline-flex;
  animation: floatDrop 3s ease-in-out infinite;
}}
[data-testid="stSidebar"] {{ background: #F2F8FB; border-right: 1px solid {LINE}; }}
.footer {{ color: {MUTED}; font-size: 0.8rem; margin-top: 2.2rem; border-top: 1px solid {LINE}; padding-top: 10px; }}

@media (max-width: 768px) {{
  .block-container {{
    padding-top: 2.2rem;
    padding-left: 0.85rem;
    padding-right: 0.85rem;
  }}
  h1 {{ font-size: 1.65rem !important; }}
  h2 {{ font-size: 1.3rem !important; }}
  .lede {{ font-size: 0.96rem; }}
  .grid-kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }}
  .grid-cards, .grid-rules, .grid-steps {{ grid-template-columns: 1fr; gap: 10px; }}
  .kpi .v {{ font-size: 1.45rem; }}
  .verdict {{
    flex-direction: column;
    align-items: flex-start;
    padding: 16px 18px;
    gap: 12px;
  }}
  .verdict .icon {{ width: 46px; height: 46px; font-size: 1.45rem; }}
  .verdict .t {{ font-size: 1.15rem; }}
}}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


@st.cache_resource(show_spinner="Loading model…")
def bundle() -> dict:
    return artifacts.load_bundle()


@st.cache_data(show_spinner=False)
def metrics() -> dict:
    return artifacts.load_metrics()


@st.cache_data(show_spinner=False)
def curves() -> dict:
    return artifacts.load_curves()


@st.cache_data(show_spinner=False)
def dataset():
    return artifacts.load_dataset()


def header(kicker: str, title: str, lede: str | None = None) -> None:
    st.markdown(f'<div class="kicker">{html.escape(kicker)}</div>', unsafe_allow_html=True)
    st.title(title)
    if lede:
        st.markdown(f'<p class="lede">{lede}</p>', unsafe_allow_html=True)


def motion_ribbon(headline: str, sub: str, badge: str) -> None:
    """Animated gradient strip with floating droplet SVG and live status indicator."""
    st.markdown(
        f'<div class="motion-ribbon">'
        f'<div class="left">'
        f'<div class="drop-wrap">{DROPLET_SVG}</div>'
        f"<div><b>{html.escape(headline)}</b><br/>"
        f'<span style="color:#CBD5E1;font-size:0.86rem;">{html.escape(sub)}</span></div>'
        f"</div>"
        f'<div class="status-pill"><span class="live-dot"></span>{html.escape(badge)}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )


def wave_divider() -> None:
    """Subtle animated SVG wave rule separating major sections."""
    st.markdown(
        '<div class="wave-sep"><svg viewBox="0 0 640 18" preserveAspectRatio="none">'
        '<path d="M0 9 Q40 2 80 9 T160 9 T240 9 T320 9 T400 9 T480 9 T560 9 T640 9" '
        'fill="none" stroke="#5FB7DD" stroke-width="2" stroke-opacity="0.55"/>'
        "</svg></div>",
        unsafe_allow_html=True,
    )


def kpis(items: list[tuple[str, str]]) -> None:
    tiles = "".join(
        f'<div class="kpi"><div class="v">{html.escape(value)}</div>'
        f'<div class="l">{html.escape(label)}</div></div>'
        for value, label in items
    )
    st.markdown(f'<div class="grid-kpis">{tiles}</div>', unsafe_allow_html=True)


def cards(items: list[tuple[str, str]], cols: int | None = None) -> None:
    del cols
    boxes = "".join(f'<div class="card"><h4>{title}</h4><p>{body}</p></div>' for title, body in items)
    st.markdown(f'<div class="grid-cards">{boxes}</div>', unsafe_allow_html=True)


def decision_guide() -> None:
    """Render the plain-language Yes / No / Hold decision guide before screening."""
    specs = [
        (
            "NO — Not Potable",
            "Rule override",
            "Any reading breaks BIS IS 10500 or US EPA limits.",
            "Even if the AI score looks high, unsafe mineral or chemical levels trigger an immediate stop.",
            "#FFF1F2",
            "#BE123C",
            "#FECDD3",
        ),
        (
            "YES — Likely Potable",
            "Both checks agree",
            "All 7 regulated limits pass AND AI score ≥ 0.60.",
            "High-precision safety gate (70.5% precision). Always confirm drinking water with a certified lab.",
            "#ECFDF5",
            "#15803D",
            "#A7F3D0",
        ),
        (
            "HOLD — Uncertain",
            "Lab check needed",
            "Borderline reading, missing test, or AI score < 0.60.",
            "We never guess 'safe' when measurements are incomplete or confidence sits below the safety bar.",
            "#FFFBEB",
            "#B45309",
            "#FDE68A",
        ),
    ]
    blocks = "".join(
        f'<div class="rule-card" style="background:{bg};border:1px solid {border};color:{INK};">'
        f'<span class="tag" style="background:{fg};color:#fff;">{html.escape(badge)} · {html.escape(tag)}</span>'
        f'<h4 style="color:{fg};">{html.escape(title)}</h4>'
        f"<p>{html.escape(desc)}</p>"
        f"</div>"
        for badge, tag, title, desc, bg, fg, border in specs
    )
    st.markdown(f'<div class="grid-rules">{blocks}</div>', unsafe_allow_html=True)


def steps(items: list[tuple[str, str]]) -> None:
    blocks = "".join(
        f'<div class="step"><div class="n"><span>{i}</span></div>'
        f"<div><b>{title}</b><div>{body}</div></div></div>"
        for i, (title, body) in enumerate(items, 1)
    )
    st.markdown(f'<div class="grid-steps">{blocks}</div>', unsafe_allow_html=True)


def verdict_card(verdict: str, label: str, reason: str) -> None:
    bg, color, icon, badge = VERDICT_STYLE[verdict]
    st.markdown(
        f'<div class="verdict" style="background:{bg};border-color:{color}55">'
        f'<div class="icon" style="background:{color}">{icon}</div>'
        f"<div>"
        f'<span class="badge" style="background:{color}">{html.escape(badge)}</span>'
        f'<div class="t" style="color:{color}">{html.escape(label)}</div>'
        f'<div class="r">{html.escape(reason)}</div>'
        f"</div></div>",
        unsafe_allow_html=True,
    )


def human_summary(text: str) -> None:
    st.markdown(f'<div class="human-box">{text}</div>', unsafe_allow_html=True)


def pill(text: str, color: str) -> str:
    return f'<span class="pill" style="background:{color}1F;color:{color}">{html.escape(text)}</span>'


def disclaimer() -> None:
    st.markdown(
        '<div class="note"><b>Screening aid, not a safety certificate.</b> No prediction here proves water is '
        "safe to drink. Drinking water must be tested by an accredited laboratory against BIS IS 10500:2012."
        "</div>",
        unsafe_allow_html=True,
    )


def style(fig: go.Figure, height: int = 360, legend: bool = True) -> go.Figure:
    has_title = bool(fig.layout.title and fig.layout.title.text)
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=8, r=8, t=48 if has_title else 14, b=10),
        font=dict(family="Fira Sans, sans-serif", color=INK, size=12.5),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="top", y=-0.18, x=0),
    )
    if has_title:  # setting title_font without a title prints "undefined" in older Plotly.js (stlite)
        fig.update_layout(title_font=dict(size=14.5), title_x=0)
    fig.update_xaxes(gridcolor="#EEF3F6", zeroline=False, automargin=True)
    fig.update_yaxes(gridcolor="#EEF3F6", zeroline=False, automargin=True)
    return fig


def footer() -> None:
    st.markdown(
        '<div class="footer">VOIS for Tech × AICTE Major Project · Water Potability Prediction &amp; Screening · '
        "Disha Pandey · Data: Kaggle water potability dataset · Standards: BIS IS 10500:2012, US EPA, WHO"
        "</div>",
        unsafe_allow_html=True,
    )
