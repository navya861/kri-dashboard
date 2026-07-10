"""components/kpi_cards.py — renders the top-row KPI summary cards."""

from __future__ import annotations

import streamlit as st

from config import COLORS
from utils.kpi_calculator import KPISummary


def render_kpi_cards(summary: KPISummary) -> None:
    cols = st.columns(5)
    cards = [
        ("Total KRIs", summary.total_kris, COLORS.primary),
        ("Green", summary.green_count, COLORS.green),
        ("Amber", summary.amber_count, COLORS.amber),
        ("Red (Breach)", summary.red_count, COLORS.red),
        ("Avg Risk Score", summary.avg_risk_score, COLORS.neutral),
    ]
    for col, (label, value, color) in zip(cols, cards):
        with col:
            st.markdown(
                f"""
                <div class="kpi-card" style="border-top: 3px solid {color};">
                    <div class="kpi-label">{label}</div>
                    <div class="kpi-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.caption(f"Breach rate: **{summary.breach_rate_pct}%** of active KRIs are currently Red.")
