"""
utils/kpi_calculator.py
Pure functions that turn a KRI dataframe into headline metrics. Kept
side-effect free and Streamlit-agnostic so they're easy to unit test.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from config import RISK_STATUS


@dataclass(frozen=True)
class KPISummary:
    total_kris: int
    green_count: int
    amber_count: int
    red_count: int
    avg_risk_score: float
    breach_rate_pct: float


def compute_kpis(latest_df: pd.DataFrame) -> KPISummary:
    """Compute headline KPI summary from a 'latest snapshot' dataframe (one row per KRI)."""
    if latest_df.empty:
        return KPISummary(0, 0, 0, 0, 0.0, 0.0)

    total = len(latest_df)
    status_counts = latest_df["status"].value_counts()
    green = int(status_counts.get(RISK_STATUS.GREEN, 0))
    amber = int(status_counts.get(RISK_STATUS.AMBER, 0))
    red = int(status_counts.get(RISK_STATUS.RED, 0))
    avg_score = float(latest_df["risk_score"].mean())
    breach_rate = round((red / total) * 100, 1) if total else 0.0

    return KPISummary(
        total_kris=total,
        green_count=green,
        amber_count=amber,
        red_count=red,
        avg_risk_score=round(avg_score, 1),
        breach_rate_pct=breach_rate,
    )


def category_breakdown(latest_df: pd.DataFrame) -> pd.DataFrame:
    """Average risk score and status counts grouped by category."""
    if latest_df.empty:
        return pd.DataFrame(columns=["category", "avg_risk_score", "kri_count"])
    grouped = (
        latest_df.groupby("category")
        .agg(avg_risk_score=("risk_score", "mean"), kri_count=("kri_id", "nunique"))
        .reset_index()
        .sort_values("avg_risk_score", ascending=False)
    )
    grouped["avg_risk_score"] = grouped["avg_risk_score"].round(1)
    return grouped


def trend_for_kri(df: pd.DataFrame, kri_id: str) -> pd.DataFrame:
    """Full time series for a single KRI, sorted by date."""
    subset = df[df["kri_id"] == kri_id].sort_values("date")
    return subset
