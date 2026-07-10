"""pages/2_Export.py — export filtered KRI data as CSV, Excel, or PDF."""

from __future__ import annotations

import streamlit as st

from components.filters import render_sidebar_filters
from components.tables import render_data_table
from config import APP_ICON, APP_LAYOUT, get_logger
from utils.data_loader import latest_snapshot, load_data
from utils.export_utils import to_csv_bytes, to_excel_bytes, to_pdf_bytes
from utils.theme import inject_theme_css, theme_toggle_control

logger = get_logger(__name__)

st.set_page_config(page_title="Export", page_icon=APP_ICON, layout=APP_LAYOUT)
theme_toggle_control()
inject_theme_css()

st.title("📁 Export")
st.caption("Export the current filtered view (latest snapshot per KRI) to CSV, Excel, or PDF.")

df = load_data()
filtered_df = render_sidebar_filters(df)
latest_df = latest_snapshot(filtered_df)

if latest_df.empty:
    st.warning("No data for the selected filters.")
    st.stop()

st.subheader("Preview")
render_data_table(latest_df)

st.divider()
st.subheader("Download")
col1, col2, col3 = st.columns(3)

with col1:
    st.download_button(
        "⬇️ Download CSV",
        data=to_csv_bytes(latest_df),
        file_name="kri_export.csv",
        mime="text/csv",
        use_container_width=True,
    )

with col2:
    try:
        excel_bytes = to_excel_bytes(latest_df)
        st.download_button(
            "⬇️ Download Excel",
            data=excel_bytes,
            file_name="kri_export.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("Excel export failed")
        st.error(f"Excel export failed: {exc}")

with col3:
    try:
        pdf_bytes = to_pdf_bytes(latest_df, title="KRI Report")
        st.download_button(
            "⬇️ Download PDF",
            data=pdf_bytes,
            file_name="kri_export.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("PDF export failed")
        st.error(f"PDF export failed: {exc}")
