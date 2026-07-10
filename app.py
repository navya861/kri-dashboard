"""
app.py
Entry point for the KRI Dashboard. Renders the Overview page and hosts the
sidebar navigation for the multipage app (see pages/).
"""

from __future__ import annotations

import streamlit as st

from components.charts import render_category_bar, render_status_pie
from components.filters import render_sidebar_filters
from components.kpi_cards import render_kpi_cards
from components.tables import render_data_table
from config import APP_ICON, APP_LAYOUT, APP_TITLE, get_logger
from utils.data_loader import latest_snapshot, load_data
from utils.kpi_calculator import category_breakdown, compute_kpis
from utils.theme import inject_theme_css, theme_toggle_control

logger = get_logger(__name__)


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout=APP_LAYOUT)

    theme_toggle_control()
    inject_theme_css()

    st.title(f"{APP_ICON} {APP_TITLE}")
    st.caption("Overview of enterprise Key Risk Indicators. Use the sidebar to filter, "
               "and the page menu for drill-down and export views.")

    try:
        df = load_data()
    except Exception as exc:  # noqa: BLE001 — surface any load failure to the user
        logger.exception("Failed to load KRI data")
        st.error(f"Could not load KRI data: {exc}")
        st.stop()

    filtered_df = render_sidebar_filters(df)
    if st.sidebar.button("🔄 Regenerate sample data"):
        load_data.clear()
        st.rerun()

    latest_df = latest_snapshot(filtered_df)

    if latest_df.empty:
        st.warning("No data for the selected filters. Adjust filters in the sidebar.")
        return

    summary = compute_kpis(latest_df)
    render_kpi_cards(summary)

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(render_status_pie(latest_df), use_container_width=True)
    with col2:
        cat_df = category_breakdown(latest_df)
        st.plotly_chart(render_category_bar(cat_df), use_container_width=True)

    st.divider()
    st.subheader("KRI Detail Table")
    render_data_table(latest_df)


if __name__ == "__main__":
    main()
