"""Shared UI helpers: theme CSS, cached artefact loaders, cards and chart styling."""
from __future__ import annotations

import html
import inspect

import plotly.graph_objects as go
import streamlit as st

from wq import artifacts

INK, BLUE, MID, SKY, MUTED = "#14233A", "#1C6FA8", "#2E8FC4", "#5FB7DD", "#4A5B6E"
ORANGE, AMBER, GREEN, TINT, LINE = "#B4541A", "#9A6B00", "#2F7D3A", "#F2F8FB", "#D5E3EA"
CLASS_COLORS = {"Not potable": "#1C5A8A", "Potable": "#5FB7DD"}
STATUS_COLORS = {"ok": GREEN, "above acceptable": AMBER, "fail": ORANGE, "info": MUTED, "missing": MUTED}
# Full-width layout kwarg: Streamlit >= 1.4x takes width="stretch"; the older Streamlit bundled with
# stlite (browser build) only understands use_container_width=True.
_W = inspect.signature(st.button).parameters.get("width")
W = {"width": "stretch"} if _W is not None and isinstance(_W.default, str) else {"use_container_width": True}

VERDICT_STYLE = {
    "not_potable": ("#FDF1E9", ORANGE, "✕"),
    "likely_potable": ("#EAF5EC", GREEN, "✓"),
    "uncertain": ("#FFF6DB", AMBER, "?"),
}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, .stButton button {{ font-family: 'Fira Sans', sans-serif; }}
h1, h2, h3 {{ font-family: 'Fira Sans', sans-serif; font-weight: 800; letter-spacing: -0.01em; color: {INK}; }}
.block-container {{ padding-top: 3.6rem; max-width: 1240px; }}
.kicker {{ font-size: 0.78rem; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase;
  color: {BLUE}; margin-bottom: 0.2rem; }}
.lede {{ font-size: 1.12rem; color: {MUTED}; line-height: 1.55; max-width: 60rem; }}
.kpi {{ background: {TINT}; border-radius: 14px; padding: 16px 18px; height: 100%; }}
.kpi .v {{ font-size: 1.9rem; font-weight: 800; color: {BLUE}; line-height: 1.05; }}
.kpi .l {{ font-size: 0.86rem; color: {MUTED}; margin-top: 4px; }}
.card {{ background: {TINT}; border-radius: 14px; padding: 18px 20px; height: 100%; }}
.card h4 {{ margin: 0 0 6px 0; font-size: 1.05rem; color: {INK}; }}
.card p {{ margin: 0; color: {MUTED}; font-size: 0.95rem; line-height: 1.5; }}
.verdict {{ border-radius: 16px; padding: 22px 24px; display: flex; gap: 18px; align-items: center; }}
.verdict .icon {{ flex: none; width: 56px; height: 56px; border-radius: 50%; color: #fff; font-size: 1.8rem;
  font-weight: 800; display: flex; align-items: center; justify-content: center; }}
.verdict .t {{ font-size: 1.45rem; font-weight: 800; line-height: 1.2; }}
.verdict .r {{ color: {INK}; margin-top: 4px; font-size: 0.98rem; }}
.note {{ border-radius: 12px; padding: 12px 16px; background: #FDF1E9; color: #5A2A0C; font-size: 0.93rem; }}
.pill {{ display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 0.8rem; font-weight: 700; }}
.step {{ display: flex; gap: 12px; align-items: flex-start; }}
.step .n {{ flex: none; width: 30px; height: 30px; border-radius: 0 50% 50% 50%; transform: rotate(45deg);
  background: {BLUE}; display: flex; align-items: center; justify-content: center; }}
.step .n span {{ transform: rotate(-45deg); color: #fff; font-weight: 800; font-size: 0.85rem; }}
.step b {{ color: {INK}; }} .step div {{ color: {MUTED}; font-size: 0.92rem; }}
[data-testid="stSidebar"] {{ background: {TINT}; }}
.footer {{ color: {MUTED}; font-size: 0.8rem; margin-top: 2.5rem; border-top: 1px solid {LINE}; padding-top: 10px; }}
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


def kpis(items: list[tuple[str, str]]) -> None:
    for col, (value, label) in zip(st.columns(len(items)), items, strict=True):
        col.markdown(f'<div class="kpi"><div class="v">{html.escape(value)}</div>'
                     f'<div class="l">{html.escape(label)}</div></div>', unsafe_allow_html=True)


def cards(items: list[tuple[str, str]], cols: int | None = None) -> None:
    for col, (title, body) in zip(st.columns(cols or len(items)), items, strict=False):
        col.markdown(f'<div class="card"><h4>{title}</h4><p>{body}</p></div>', unsafe_allow_html=True)


def steps(items: list[tuple[str, str]]) -> None:
    for col, (i, (title, body)) in zip(st.columns(len(items)), enumerate(items, 1), strict=True):
        col.markdown(f'<div class="step"><div class="n"><span>{i}</span></div>'
                     f'<div><b>{title}</b><div>{body}</div></div></div>', unsafe_allow_html=True)


def verdict_card(verdict: str, label: str, reason: str) -> None:
    bg, color, icon = VERDICT_STYLE[verdict]
    st.markdown(f'<div class="verdict" style="background:{bg}"><div class="icon" style="background:{color}">{icon}</div>'
                f'<div><div class="t" style="color:{color}">{html.escape(label)}</div>'
                f'<div class="r">{html.escape(reason)}</div></div></div>', unsafe_allow_html=True)


def pill(text: str, color: str) -> str:
    return f'<span class="pill" style="background:{color}1F;color:{color}">{html.escape(text)}</span>'


def disclaimer() -> None:
    st.markdown('<div class="note"><b>Screening aid, not a safety certificate.</b> No prediction here proves water is '
                'safe to drink. Drinking water must be tested by an accredited laboratory against BIS IS 10500:2012.'
                '</div>', unsafe_allow_html=True)


def style(fig: go.Figure, height: int = 360, legend: bool = True) -> go.Figure:
    has_title = bool(fig.layout.title and fig.layout.title.text)
    fig.update_layout(template="plotly_white", height=height, margin=dict(l=10, r=10, t=48 if has_title else 16, b=10),
                      font=dict(family="Fira Sans, sans-serif", color=INK, size=13), showlegend=legend,
                      legend=dict(orientation="h", yanchor="top", y=-0.18, x=0))
    if has_title:  # setting title_font without a title prints "undefined" in older Plotly.js (stlite)
        fig.update_layout(title_font=dict(size=15), title_x=0)
    fig.update_xaxes(gridcolor="#EEF3F6", zeroline=False)
    fig.update_yaxes(gridcolor="#EEF3F6", zeroline=False)
    return fig


def footer() -> None:
    st.markdown('<div class="footer">VOIS for Tech × AICTE Major Project · Water Potability Prediction &amp; Screening · '
                'Disha Pandey · Data: Kaggle water potability dataset · Standards: BIS IS 10500:2012, US EPA, WHO'
                '</div>', unsafe_allow_html=True)
