import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from views import ui
from wq.guidelines import LIMITS

WHY = {
    "ph": (
        "Acidity or alkalinity.",
        "Low pH corrodes pipes and leaches metals; high pH tastes bitter and weakens chlorine disinfection.",
    ),
    "Hardness": (
        "Dissolved calcium and magnesium.",
        "Mainly causes scaling and taste issues; very hard water clogs pipes and heaters.",
    ),
    "Solids": (
        "Total dissolved solids (TDS): dissolved minerals and salts.",
        "High TDS affects palatability and can signal salt intrusion or industrial runoff.",
    ),
    "Chloramines": (
        "Disinfectant formed from chlorine and ammonia.",
        "Controls microbes in distribution pipes; excess irritates eyes/skin and alters taste.",
    ),
    "Sulfate": (
        "Naturally occurring sulfate salts.",
        "Elevated levels impart a bitter taste and can cause laxative effects.",
    ),
    "Conductivity": (
        "Electrical conductivity (proxy for dissolved ions).",
        "No direct legal cap; useful for spotting sudden changes in mineral load.",
    ),
    "Organic_carbon": (
        "Total organic carbon (TOC) from decaying organic matter.",
        "No direct legal cap; feeds microbial regrowth and reacts with chlorine to form THMs.",
    ),
    "Trihalomethanes": (
        "Disinfection by-products from chlorinating organic matter.",
        "Long-term exposure above limits carries health risks, so the US EPA caps total THMs.",
    ),
    "Turbidity": (
        "Cloudiness from suspended particles.",
        "Particles shield microbes from disinfection; clear water is an essential basic safety check.",
    ),
}

ui.header(
    "Reference",
    "Water standards",
    "Plain-language guide to the 9 parameters used by our screening rules: India’s BIS IS 10500:2012 standard "
    "and US EPA drinking-water limits for trihalomethanes.",
)

st.subheader("How the rule check scores each parameter")
ui.cards([
    ("✅ Within acceptable", "Status <b>ok</b>. Counts cleanly toward a safe pass."),
    ("⚠️ Above acceptable", "Status <b>above acceptable</b>. Below permissible ceiling, so overall verdict becomes <b>HOLD</b>."),
    ("🚨 Exceeds permissible", "Status <b>fail</b>. Triggers an immediate <b>NO — Not potable</b>, overriding AI."),
    ("⬜ Missing / info only", "Missing values force <b>HOLD</b>; conductivity &amp; TOC are shown for reference only."),
], cols=4)
st.write("")

rows = []
for lim in LIMITS:
    what, why = WHY[lim.feature]
    limit = (
        "6.5 – 8.5"
        if lim.feature == "ph"
        else "—"
        if lim.acceptable is None
        else f"{lim.acceptable:g}"
        if lim.acceptable == lim.permissible
        else f"{lim.acceptable:g} / {lim.permissible:g}"
    )
    rows.append({
        "Parameter": lim.feature,
        "Unit": lim.unit,
        "Acceptable / permissible": limit,
        "What it is": what,
        "Why it matters": why,
        "Source": lim.source,
    })

st.subheader("Parameter reference table")
st.dataframe(
    pd.DataFrame(rows),
    hide_index=True,
    **ui.W,
    height=380,
    column_config={
        "What it is": st.column_config.TextColumn(width="medium"),
        "Why it matters": st.column_config.TextColumn(width="large"),
    },
)

st.subheader("Why dataset labels differ from real standards")
df = ui.dataset()
plot = [(lim, df[lim.feature].median()) for lim in LIMITS if lim.permissible and lim.feature != "ph"]
fig = go.Figure(
    go.Bar(
        x=[m / lim.permissible for lim, m in plot],
        y=[lim.feature for lim, _ in plot],
        orientation="h",
        marker_color=[ui.ORANGE if m > lim.permissible else ui.MID for lim, m in plot],
        text=[f"median {m:,.1f} {lim.unit}" for lim, m in plot],
        textposition="outside",
    )
)
fig.add_vline(x=1, line_dash="dash", line_color=ui.ORANGE, annotation_text="permissible limit")
fig.update_layout(
    title="Dataset median as a share of the permissible limit",
    xaxis_tickformat=".0%",
    xaxis_type="log",
)
st.plotly_chart(ui.style(fig, 360, legend=False), **ui.W)
ui.human_summary(
    "<b>10× TDS gap:</b> The median dataset sample sits at ~10× the BIS IS 10500 permissible dissolved-solids limit "
    "(20,928 vs 2,000 mg/L), proving why ML predictions alone cannot certify real-world drinking safety."
)

st.markdown(
    "**Official Sources:** "
    "[BIS IS 10500:2012](https://consumerhelpline.gov.in/public/assets/docs/bis/IS10500-2012.pdf) · "
    "[US EPA Drinking Water Regulations](https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations) · "
    "[WHO Drinking-water Guidelines](https://www.who.int/publications/i/item/9789240045064)"
)
ui.disclaimer()
ui.footer()
