"""pages/1_Drill_Down.py — per-KRI trend analysis and category heatmap."""

from __future__ import annotations

import streamlit as st

from components.charts import render_heatmap, render_trend_chart
from components.filters import render_sidebar_filters
from config import APP_ICON, APP_LAYOUT, get_logger
from utils.data_loader import load_data
from utils.kpi_calculator import trend_for_kri
from utils.theme import inject_theme_css, theme_toggle_control

logger = get_logger(__name__)

st.set_page_config(page_title="Drill Down", page_icon=APP_ICON, layout=APP_LAYOUT)
theme_toggle_control()
inject_theme_css()

st.title("🔍 Drill Down")
st.caption("Investigate a single KRI's history, or view risk concentration over time.")

df = load_data()
filtered_df = render_sidebar_filters(df)

if filtered_df.empty:
    st.warning("No data for the selected filters.")
    st.stop()

kri_options = (
    filtered_df[["kri_id", "kri_name"]]
    .drop_duplicates()
    .sort_values("kri_id")
)
label_map = {row.kri_id: f"{row.kri_id} — {row.kri_name}" for row in kri_options.itertuples()}
selected_id = st.selectbox(
    "Select a KRI to inspect",
    options=list(label_map.keys()),
    format_func=lambda k: label_map[k],
)

trend_df = trend_for_kri(filtered_df, selected_id)
if trend_df.empty:
    st.info("No history for this KRI in the current filter range.")
else:
    st.plotly_chart(
        render_trend_chart(trend_df, label_map[selected_id]), use_container_width=True
    )
    latest_row = trend_df.iloc[-1]
    c1, c2, c3 = st.columns(3)
    c1.metric("Latest Score", latest_row["risk_score"])
    c2.metric("Threshold", latest_row["threshold_limit"])
    c3.metric("Status", latest_row["status"])

st.divider()
st.subheader("Category Risk Heatmap")
st.plotly_chart(render_heatmap(filtered_df), use_container_width=True)
