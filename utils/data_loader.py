"""
utils/data_loader.py
Generates and loads KRI (Key Risk Indicator) data. Falls back to synthetic
sample data if no CSV exists yet, and always persists that sample data so
repeated runs are reproducible.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from config import RISK_STATUS, SAMPLE_CONFIG, SAMPLE_DATA_FILE, THRESHOLD_AMBER, THRESHOLD_RED, get_logger

logger = get_logger(__name__)


def _status_from_score(score: float) -> str:
    """Map a 0-100 risk score to a Green/Amber/Red status label."""
    if score >= THRESHOLD_RED:
        return RISK_STATUS.RED
    if score >= THRESHOLD_AMBER:
        return RISK_STATUS.AMBER
    return RISK_STATUS.GREEN


def generate_sample_data() -> pd.DataFrame:
    """Create a synthetic KRI dataset: N indicators x N days of history."""
    rng = np.random.default_rng(SAMPLE_CONFIG.seed)
    cfg = SAMPLE_CONFIG

    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=cfg.n_days, freq="D")
    kri_names = [f"KRI-{i + 1:03d}" for i in range(cfg.n_kris)]

    rows = []
    for idx, kri in enumerate(kri_names):
        category = cfg.categories[idx % len(cfg.categories)]
        owner = cfg.owners[idx % len(cfg.owners)]
        threshold_limit = rng.uniform(70, 100)
        base = rng.uniform(20, 70)
        drift = rng.uniform(-0.15, 0.25)
        noise_scale = rng.uniform(3, 9)

        values = base + drift * np.arange(cfg.n_days) + rng.normal(0, noise_scale, cfg.n_days)
        values = np.clip(values, 0, 100)

        for d, v in zip(dates, values):
            rows.append(
                {
                    "kri_id": kri,
                    "kri_name": f"{category} Exposure {idx + 1}",
                    "category": category,
                    "owner": owner,
                    "date": d,
                    "risk_score": round(float(v), 2),
                    "threshold_limit": round(float(threshold_limit), 2),
                }
            )

    df = pd.DataFrame(rows)
    df["status"] = df["risk_score"].apply(_status_from_score)
    logger.info("Generated sample dataset: %d rows, %d KRIs", len(df), cfg.n_kris)
    return df


@st.cache_data(show_spinner=False)
def load_data(force_regenerate: bool = False) -> pd.DataFrame:
    """
    Load KRI data. Uses a persisted CSV as a cache; regenerates if the file
    is missing, empty, or force_regenerate is requested.
    """
    if not force_regenerate and SAMPLE_DATA_FILE.exists():
        try:
            df = pd.read_csv(SAMPLE_DATA_FILE, parse_dates=["date"])
            if not df.empty:
                logger.info("Loaded existing sample data from %s", SAMPLE_DATA_FILE)
                return df
        except (pd.errors.EmptyDataError, ValueError) as exc:
            logger.warning("Failed to read cached data (%s); regenerating.", exc)

    df = generate_sample_data()
    try:
        SAMPLE_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(SAMPLE_DATA_FILE, index=False)
    except OSError as exc:
        logger.warning("Could not persist sample data to disk: %s", exc)
    return df


def latest_snapshot(df: pd.DataFrame) -> pd.DataFrame:
    """Return only the most recent row per KRI (current state)."""
    if df.empty:
        return df
    return df.sort_values("date").groupby("kri_id", as_index=False).tail(1)
