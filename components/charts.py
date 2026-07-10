"""components/charts.py — Plotly chart builders for the dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from config import STATUS_COLOR_MAP


def render_status_pie(latest_df: pd.DataFrame) -> go.Figure:
    counts = latest_df["status"].value_counts().reset_index()
    counts.columns = ["status", "count"]
    fig = px.pie(
        counts,
        names="status",
        values="count",
        color="status",
        color_discrete_map=STATUS_COLOR_MAP,
        hole=0.55,
        title="Risk Status Distribution",
    )
    fig.update_layout(margin=dict(t=50, b=10, l=10, r=10), legend_title_text="")
    return fig


def render_category_bar(category_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        category_df,
        x="category",
        y="avg_risk_score",
        color="avg_risk_score",
        color_continuous_scale=["#2ECC71", "#F1C40F", "#E74C3C"],
        title="Average Risk Score by Category",
        text="avg_risk_score",
    )
    fig.update_layout(margin=dict(t=50, b=10, l=10, r=10), coloraxis_showscale=False)
    fig.update_traces(textposition="outside")
    return fig


def render_trend_chart(trend_df: pd.DataFrame, kri_name: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=trend_df["date"],
            y=trend_df["risk_score"],
            mode="lines+markers",
            name="Risk Score",
            line=dict(width=2),
        )
    )
    if "threshold_limit" in trend_df.columns and not trend_df["threshold_limit"].empty:
        fig.add_hline(
            y=trend_df["threshold_limit"].iloc[0],
            line_dash="dash",
            line_color="#E74C3C",
            annotation_text="Threshold",
        )
    fig.update_layout(
        title=f"Trend — {kri_name}",
        margin=dict(t=50, b=10, l=10, r=10),
        xaxis_title=None,
        yaxis_title="Risk Score",
    )
    return fig


def render_heatmap(df: pd.DataFrame) -> go.Figure:
    """Category x Date average-risk heatmap over the filtered date range."""
    pivot = (
        df.assign(date=pd.to_datetime(df["date"]).dt.date)
        .groupby(["category", "date"])["risk_score"]
        .mean()
        .reset_index()
        .pivot(index="category", columns="date", values="risk_score")
    )
    fig = px.imshow(
        pivot,
        color_continuous_scale=["#2ECC71", "#F1C40F", "#E74C3C"],
        aspect="auto",
        title="Risk Heatmap (Category × Date)",
    )
    fig.update_layout(margin=dict(t=50, b=10, l=10, r=10))
    return fig
