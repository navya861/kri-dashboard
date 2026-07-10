"""components/filters.py — sidebar filter controls, returns a filtered dataframe."""

from __future__ import annotations

import pandas as pd
import streamlit as st


def render_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filters")

    categories = sorted(df["category"].unique())
    owners = sorted(df["owner"].unique())
    statuses = sorted(df["status"].unique())

    selected_categories = st.sidebar.multiselect("Category", categories, default=categories)
    selected_owners = st.sidebar.multiselect("Owner", owners, default=owners)
    selected_statuses = st.sidebar.multiselect("Status", statuses, default=statuses)

    min_date, max_date = df["date"].min(), df["date"].max()
    date_range = st.sidebar.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = min_date, max_date

    search_term = st.sidebar.text_input("Search KRI name / ID", "")

    filtered = df[
        df["category"].isin(selected_categories)
        & df["owner"].isin(selected_owners)
        & df["status"].isin(selected_statuses)
        & (df["date"] >= pd.Timestamp(start_date))
        & (df["date"] <= pd.Timestamp(end_date))
    ]

    if search_term:
        term = search_term.lower()
        filtered = filtered[
            filtered["kri_name"].str.lower().str.contains(term)
            | filtered["kri_id"].str.lower().str.contains(term)
        ]

    st.sidebar.caption(f"{filtered['kri_id'].nunique()} KRIs match current filters.")
    return filtered
