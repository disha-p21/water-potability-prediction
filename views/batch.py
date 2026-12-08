import pandas as pd
import plotly.express as px
import streamlit as st

from views import ui
from wq.batch import MAX_ROWS, BatchError, screen_frame, template, validate_frame
from wq.config import FEATURES

VERDICT_NAMES = {
    "not_potable": "Not potable",
    "likely_potable": "Likely potable",
    "uncertain": "Uncertain",
    "invalid": "Invalid",
}
VERDICT_COLORS = {
    "Not potable": ui.ORANGE,
    "Likely potable": ui.GREEN,
    "Uncertain": ui.AMBER,
    "Invalid": ui.MUTED,
}

ui.header(
    "Screen water",
    "Batch screening",
    f"Upload a CSV of up to {MAX_ROWS:,} samples with the nine columns below. Every row goes through the exact "
    "same YES / NO / HOLD safety screen as the single-sample page.",
)
with st.expander("Required CSV columns & how batch screening works", expanded=False):
    st.code(", ".join(FEATURES), language=None)
    st.caption(
        "Blank cells are filled with training medians (resulting in HOLD rather than YES). "
        "Any reading outside plausible physical ranges is marked Invalid instead of crashing the upload."
    )

c1, c2, c3 = st.columns([2, 1, 1])
upload = c1.file_uploader("CSV file", type=["csv"], label_visibility="collapsed")
c2.download_button(
    "Download template",
    template().to_csv(index=False),
    "water_samples_template.csv",
    **ui.W,
)
demo = c3.button("Try 300 dataset rows", **ui.W)

if demo:
    st.session_state["batch_df"] = ui.dataset()[FEATURES].sample(300, random_state=7).reset_index(drop=True)
    st.session_state["batch_name"] = "300 random rows from the dataset"
if upload is not None:
    try:
        st.session_state["batch_df"] = pd.read_csv(upload, encoding="utf-8-sig")
        st.session_state["batch_name"] = upload.name
    except (pd.errors.ParserError, UnicodeDecodeError, pd.errors.EmptyDataError) as exc:
        st.error(f"Could not read the file as CSV: {exc}")
        st.stop()

df = st.session_state.get("batch_df")
if df is None:
    st.info("Upload a CSV file above, or tap “Try 300 dataset rows” to explore a live batch run.")
    ui.footer()
    st.stop()

try:
    v = validate_frame(df)
except BatchError as exc:
    st.error(str(exc))
    st.stop()

res = pd.concat([v.frame, screen_frame(v, ui.bundle())], axis=1)
res["Verdict"] = res["verdict"].map(VERDICT_NAMES)
st.success(f"Screened {len(res):,} rows from {st.session_state['batch_name']}.")

issues = []
if v.ignored_columns:
    issues.append(f"Ignored extra columns: {', '.join(map(str, v.ignored_columns))}")
if v.non_numeric_cells:
    issues.append(f"{v.non_numeric_cells} non-numeric cells were treated as missing")
if v.out_of_range_rows:
    issues.append(f"{len(v.out_of_range_rows)} rows have impossible values and were marked Invalid")
for msg in issues:
    st.warning(msg)

counts = res["Verdict"].value_counts()
ui.kpis([(f"{counts.get(k, 0):,}", k) for k in ["Not potable", "Uncertain", "Likely potable", "Invalid"]])

n_fail = int(counts.get("Not potable", 0))
n_yes = int(counts.get("Likely potable", 0))
ui.human_summary(
    f"<b>Batch takeaway:</b> Out of <b>{len(res):,}</b> samples, <b>{n_fail:,}</b> failed a BIS IS 10500 / US EPA "
    f"limit and <b>{n_yes:,}</b> cleared both the safety rules and the 0.60 AI gate. "
    "Dataset rows almost always exceed the dissolved-solids limit, whereas the downloadable template includes a clean sample."
)

g1, g2, g3 = st.columns(3)
with g1:
    fig = px.pie(
        counts.reset_index(),
        names="Verdict",
        values="count",
        hole=0.55,
        color="Verdict",
        color_discrete_map=VERDICT_COLORS,
        title="Verdict split",
    )
    st.plotly_chart(ui.style(fig, 310), **ui.W)
with g2:
    fig = px.histogram(
        res.dropna(subset=["probability_potable"]),
        x="probability_potable",
        nbins=25,
        color_discrete_sequence=[ui.MID],
        title="AI probability of “potable”",
    )
    fig.add_vline(
        x=ui.bundle()["safe_threshold"],
        line_dash="dash",
        line_color=ui.GREEN,
        annotation_text="safety gate",
    )
    st.plotly_chart(ui.style(fig, 310, legend=False), **ui.W)
with g3:
    failed = res["failed_parameters"].str.split(", ").explode()
    failed = failed[failed.astype(bool)].value_counts().reset_index()
    fig = px.bar(
        failed,
        x="count",
        y="failed_parameters",
        orientation="h",
        title="Top limit violations",
        color_discrete_sequence=[ui.ORANGE],
    )
    fig.update_yaxes(title=None, autorange="reversed")
    st.plotly_chart(ui.style(fig, 310, legend=False), **ui.W)

pick = st.multiselect("Filter displayed rows by verdict", list(VERDICT_NAMES.values()), default=list(VERDICT_NAMES.values()))
show = res[res["Verdict"].isin(pick)].drop(columns=["verdict"])
st.dataframe(
    show,
    **ui.W,
    height=380,
    column_config={
        "probability_potable": st.column_config.ProgressColumn(
            "P(potable)", min_value=0.0, max_value=1.0, format="%.2f"
        )
    },
)
st.download_button(
    "Download all results (CSV)",
    res.drop(columns=["verdict"]).to_csv(index=False),
    "screening_results.csv",
    type="primary",
    **ui.W,
)
ui.disclaimer()
ui.footer()
