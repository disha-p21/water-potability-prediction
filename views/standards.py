import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from views import ui
from wq.guidelines import LIMITS

WHY = {
    "ph": ("Acidity or alkalinity.", "Low pH corrodes pipes and can leach metals; high pH gives a bitter taste and "
           "weakens chlorine disinfection."),
    "Hardness": ("Dissolved calcium and magnesium.", "Mainly a scaling and taste issue; very hard water clogs "
                 "pipes and heaters."),
    "Solids": ("Total dissolved solids (TDS): all dissolved minerals and salts.", "High TDS affects taste and can "
               "signal contamination by salts or industrial discharge."),
    "Chloramines": ("A disinfectant formed from chlorine and ammonia.", "Protects against microbes in pipes; too "
                    "much irritates eyes and skin and changes taste."),
    "Sulfate": ("Naturally occurring sulfate salts.", "High levels give a bitter taste and can have a laxative "
                "effect."),
    "Conductivity": ("How well water conducts electricity, a proxy for dissolved ions.", "No direct limit; useful "
                     "for spotting changes in mineral content."),
    "Organic_carbon": ("Total organic carbon (TOC) from decaying matter and pollutants.", "No direct limit; high "
                       "TOC feeds microbial growth and forms by-products during chlorination."),
    "Trihalomethanes": ("By-products of chlorinating water that contains organic matter.", "Long-term exposure "
                        "above the limit is linked to health risks, so the US EPA caps total THMs."),
    "Turbidity": ("Cloudiness caused by suspended particles.", "Particles can shield microbes from "
                  "disinfection; clear water is a basic safety signal."),
}

ui.header("Reference", "Water standards",
          "The limits the screening rule uses. BIS IS 10500:2012 is India's drinking-water standard; the US EPA "
          "limit is used for trihalomethanes, which IS 10500 lists per compound.")

rows = []
for lim in LIMITS:
    what, why = WHY[lim.feature]
    limit = ("6.5 – 8.5" if lim.feature == "ph" else "—" if lim.acceptable is None
             else f"{lim.acceptable:g}" if lim.acceptable == lim.permissible
             else f"{lim.acceptable:g} / {lim.permissible:g}")
    rows.append({"Parameter": lim.feature, "Unit": lim.unit, "Acceptable / permissible": limit,
                 "What it is": what, "Why it matters": why, "Source": lim.source})
st.dataframe(pd.DataFrame(rows), hide_index=True, **ui.W, height=380,
             column_config={"What it is": st.column_config.TextColumn(width="medium"),
                            "Why it matters": st.column_config.TextColumn(width="large")})

st.subheader("How the rule check reads a value")
ui.cards([("Within the acceptable limit", "Status <b>ok</b>. Counts towards a pass."),
          ("Between acceptable and permissible", "Status <b>above acceptable</b>. The verdict can be at best "
           "“Uncertain”."),
          ("Above the permissible limit", "Status <b>fail</b>. The verdict is “Not potable”, whatever the model says."),
          ("Missing or no limit", "Missing values make the verdict “Uncertain”; conductivity and organic carbon are "
           "reported for information only.")], cols=4)
st.write("")

st.subheader("The dataset against the standard")
df = ui.dataset()
plot = [(lim, df[lim.feature].median()) for lim in LIMITS if lim.permissible and lim.feature != "ph"]
fig = go.Figure(go.Bar(x=[m / lim.permissible for lim, m in plot], y=[lim.feature for lim, _ in plot],
                       orientation="h", marker_color=[ui.ORANGE if m > lim.permissible else ui.MID for lim, m in plot],
                       text=[f"median {m:,.1f} {lim.unit}" for lim, m in plot], textposition="outside"))
fig.add_vline(x=1, line_dash="dash", line_color=ui.ORANGE, annotation_text="permissible limit")
fig.update_layout(title="Dataset median as a share of the permissible limit", xaxis_tickformat=".0%",
                  xaxis_type="log")
st.plotly_chart(ui.style(fig, 360, legend=False), **ui.W)
st.caption("The median sample has dissolved solids at about 10× the permissible limit, so the dataset's "
           "“potable” label cannot mean safe under IS 10500.")

st.markdown("**Sources:** "
            "[BIS IS 10500:2012](https://consumerhelpline.gov.in/public/assets/docs/bis/IS10500-2012.pdf) · "
            "[US EPA National Primary Drinking Water Regulations](https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations) · "
            "[WHO Guidelines for Drinking-water Quality](https://www.who.int/publications/i/item/9789240045064)")
ui.disclaimer()
ui.footer()
