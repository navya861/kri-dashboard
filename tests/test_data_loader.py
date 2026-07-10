"""Unit tests for utils/data_loader.py"""

from __future__ import annotations

from utils.data_loader import _status_from_score, generate_sample_data, latest_snapshot
from config import SAMPLE_CONFIG


def test_status_from_score_boundaries():
    assert _status_from_score(10) == "Green"
    assert _status_from_score(65) == "Amber"
    assert _status_from_score(90) == "Red"


def test_generate_sample_data_shape():
    df = generate_sample_data()
    assert len(df) == SAMPLE_CONFIG.n_kris * SAMPLE_CONFIG.n_days
    assert df["kri_id"].nunique() == SAMPLE_CONFIG.n_kris
    assert set(["kri_id", "category", "owner", "date", "risk_score", "status"]).issubset(df.columns)
    assert df["risk_score"].between(0, 100).all()


def test_latest_snapshot_one_row_per_kri():
    df = generate_sample_data()
    snapshot = latest_snapshot(df)
    assert snapshot["kri_id"].nunique() == df["kri_id"].nunique()
    assert len(snapshot) == df["kri_id"].nunique()
    # confirm it picked the most recent date per kri
    max_dates = df.groupby("kri_id")["date"].max()
    for _, row in snapshot.iterrows():
        assert row["date"] == max_dates[row["kri_id"]]
