"""Central configuration, paths, and constants for the Sales Performance Dashboard."""

import logging
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
SQL_DIR = BASE_DIR / "sql"
DOCS_DIR = BASE_DIR / "docs"
ASSETS_DIR = BASE_DIR / "assets"
SCREENSHOTS_DIR = ASSETS_DIR / "screenshots"
LOG_FILE = BASE_DIR / "app.log"

# Data files
RAW_CSV_PATH = RAW_DATA_DIR / "sales_raw.csv"
CLEAN_CSV_PATH = PROCESSED_DATA_DIR / "sales_clean.csv"
DB_PATH = PROCESSED_DATA_DIR / "sales.db"

# Reproducibility
RANDOM_SEED = 42
TARGET_ROW_COUNT = 20000

# Okabe-Ito colour-blind friendly palette
PALETTE = {
    "blue": "#0072B2",
    "orange": "#E69F00",
    "green": "#009E73",
    "vermillion": "#D55E00",
    "purple": "#CC79A7",
    "sky": "#56B4E9",
    "yellow": "#F0E442",
    "grey": "#6B7280",
    "dark": "#1F2937",
}

CHART_COLORS = [
    PALETTE["blue"],
    PALETTE["orange"],
    PALETTE["green"],
    PALETTE["vermillion"],
    PALETTE["purple"],
    PALETTE["sky"],
]


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure file and console logging for the application."""
    logger = logging.getLogger("sales_dashboard")
    if not logger.handlers:
        logger.setLevel(level)
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)
    return logger
