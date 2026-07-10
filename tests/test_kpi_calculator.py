"""Unit tests for utils/kpi_calculator.py"""

from __future__ import annotations

import pandas as pd
import pytest

from utils.kpi_calculator import category_breakdown, compute_kpis, trend_for_kri


@pytest.fixture
def sample_latest_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "kri_id": ["KRI-001", "KRI-002", "KRI-003", "KRI-004"],
            "kri_name": ["A", "B", "C", "D"],
            "category": ["Operational", "Credit", "Operational", "Market"],
            "owner": ["X", "Y", "X", "Z"],
            "date": pd.to_datetime(["2026-07-01"] * 4),
            "risk_score": [30.0, 65.0, 85.0, 50.0],
            "threshold_limit": [90, 90, 90, 90],
            "status": ["Green", "Amber", "Red", "Green"],
        }
    )


def test_compute_kpis_counts(sample_latest_df):
    summary = compute_kpis(sample_latest_df)
    assert summary.total_kris == 4
    assert summary.green_count == 2
    assert summary.amber_count == 1
    assert summary.red_count == 1
    assert summary.avg_risk_score == pytest.approx(57.5, rel=1e-2)


def test_compute_kpis_empty():
    summary = compute_kpis(pd.DataFrame())
    assert summary.total_kris == 0
    assert summary.avg_risk_score == 0.0


def test_category_breakdown(sample_latest_df):
    result = category_breakdown(sample_latest_df)
    assert set(result["category"]) == {"Operational", "Credit", "Market"}
    operational_row = result[result["category"] == "Operational"].iloc[0]
    assert operational_row["kri_count"] == 2
    assert operational_row["avg_risk_score"] == pytest.approx(57.5, rel=1e-2)


def test_trend_for_kri_filters_and_sorts():
    df = pd.DataFrame(
        {
            "kri_id": ["KRI-001", "KRI-001", "KRI-002"],
            "date": pd.to_datetime(["2026-07-02", "2026-07-01", "2026-07-01"]),
            "risk_score": [40, 30, 90],
        }
    )
    result = trend_for_kri(df, "KRI-001")
    assert len(result) == 2
    assert result.iloc[0]["date"] < result.iloc[1]["date"]
