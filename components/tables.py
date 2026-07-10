"""components/tables.py — data table rendering with styled status column."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from config import STATUS_COLOR_MAP


def _style_status(val: str) -> str:
    color = STATUS_COLOR_MAP.get(val, "#8895A7")
    return f"background-color: {color}; color: #111; font-weight: 600;"


def render_data_table(df: pd.DataFrame, columns: list[str] | None = None) -> None:
    if df.empty:
        st.info("No KRIs match the current filters.")
        return

    display_cols = columns or [
        "kri_id",
        "kri_name",
        "category",
        "owner",
        "date",
        "risk_score",
        "threshold_limit",
        "status",
    ]
    display_cols = [c for c in display_cols if c in df.columns]

    styled = (
        df[display_cols]
        .sort_values("date", ascending=False)
        .style.map(_style_status, subset=["status"])
        .format({"date": lambda d: pd.Timestamp(d).strftime("%Y-%m-%d")})
    )
    st.dataframe(styled, use_container_width=True, height=420)
