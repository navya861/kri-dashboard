"""
config.py
Central configuration for the KRI Dashboard.
All tunable values (thresholds, colors, paths, app metadata) live here so the
rest of the codebase never hardcodes magic numbers or strings.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path


# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"
SAMPLE_DATA_FILE = DATA_DIR / "sample_kri_data.csv"
LOG_FILE = BASE_DIR / "app.log"


# --------------------------------------------------------------------------- #
# App metadata
# --------------------------------------------------------------------------- #
APP_TITLE = "KRI Dashboard"
APP_ICON = "📊"
APP_LAYOUT = "wide"


# --------------------------------------------------------------------------- #
# Risk status thresholds & colors
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class RiskStatus:
    GREEN: str = "Green"
    AMBER: str = "Amber"
    RED: str = "Red"


@dataclass(frozen=True)
class ThemeColors:
    green: str = "#2ECC71"
    amber: str = "#F1C40F"
    red: str = "#E74C3C"
    primary: str = "#4C6EF5"
    neutral: str = "#8895A7"


RISK_STATUS = RiskStatus()
COLORS = ThemeColors()

STATUS_COLOR_MAP = {
    RISK_STATUS.GREEN: COLORS.green,
    RISK_STATUS.AMBER: COLORS.amber,
    RISK_STATUS.RED: COLORS.red,
}

# A KRI value is scored against these normalized thresholds (0-100 risk score)
THRESHOLD_AMBER = 60
THRESHOLD_RED = 80


# --------------------------------------------------------------------------- #
# Sample data generation settings
# --------------------------------------------------------------------------- #
@dataclass
class SampleDataConfig:
    n_kris: int = 24
    n_days: int = 90
    seed: int = 42
    categories: list[str] = field(
        default_factory=lambda: [
            "Operational",
            "Credit",
            "Market",
            "Liquidity",
            "Compliance",
            "Cyber Security",
        ]
    )
    owners: list[str] = field(
        default_factory=lambda: [
            "R. Sharma",
            "A. Mehta",
            "S. Iyer",
            "N. Kapoor",
            "V. Rao",
            "P. Singh",
        ]
    )


SAMPLE_CONFIG = SampleDataConfig()


# --------------------------------------------------------------------------- #
# Logging
# --------------------------------------------------------------------------- #
def get_logger(name: str) -> logging.Logger:
    """Return a configured module-level logger (console + file)."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        console = logging.StreamHandler()
        console.setFormatter(formatter)
        logger.addHandler(console)

        try:
            file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except OSError:
            # File system may be read-only in some deployment targets (e.g. Streamlit Cloud)
            pass

    return logger
