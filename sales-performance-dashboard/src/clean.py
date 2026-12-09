"""Data cleaning and feature engineering pipeline."""

from dataclasses import dataclass, field
from typing import Dict, Tuple

import numpy as np
import pandas as pd

from config import setup_logging

logger = setup_logging()


@dataclass
class CleaningReport:
    """Tracks data-quality fixes applied during cleaning."""

    raw_rows: int = 0
    duplicates_removed: int = 0
    missing_filled: Dict[str, int] = field(default_factory=dict)
    outliers_capped: int = 0
    final_rows: int = 0


def clean_sales_data(df: pd.DataFrame) -> Tuple[pd.DataFrame, CleaningReport]:
    """Clean raw sales data, fix types, and compute derived business columns."""
    report = CleaningReport(raw_rows=len(df))
    cleaned = df.copy()

    # 1. Remove exact duplicate rows
    before_dups = len(cleaned)
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    report.duplicates_removed = before_dups - len(cleaned)

    # 2. Parse dates and drop rows with unparseable dates
    cleaned["order_date"] = pd.to_datetime(cleaned["order_date"], errors="coerce")
    cleaned = cleaned.dropna(subset=["order_date"]).reset_index(drop=True)

    # 3. Fill missing values with sensible defaults and record counts
    for col, fill_val in [("discount", 0.0), ("city", "Unknown"), ("customer_name", "Unknown Customer")]:
        if col in cleaned.columns:
            missing_count = int(cleaned[col].isna().sum())
            if missing_count > 0:
                cleaned[col] = cleaned[col].fillna(fill_val)
                report.missing_filled[col] = missing_count

    # 4. Enforce numeric types
    numeric_cols = ["quantity", "unit_price", "discount", "cost", "target"]
    for col in numeric_cols:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce").fillna(0.0)

    cleaned["discount"] = cleaned["discount"].clip(lower=0.0, upper=0.80)
    cleaned["quantity"] = cleaned["quantity"].astype(int).clip(lower=1)

    # 5. Cap extreme quantity outliers (99.9th percentile) to avoid distorting averages
    qty_cap = int(np.percentile(cleaned["quantity"], 99.9))
    outlier_mask = cleaned["quantity"] > max(qty_cap, 20)
    report.outliers_capped = int(outlier_mask.sum())
    if report.outliers_capped > 0:
        cleaned.loc[outlier_mask, "quantity"] = max(qty_cap, 20)

    # 6. Derived financial and calendar columns
    cleaned["revenue"] = (cleaned["quantity"] * cleaned["unit_price"] * (1.0 - cleaned["discount"])).round(2)
    cleaned["total_cost"] = (cleaned["quantity"] * cleaned["cost"]).round(2)
    cleaned["profit"] = (cleaned["revenue"] - cleaned["total_cost"]).round(2)
    cleaned["margin_pct"] = np.where(
        cleaned["revenue"] > 0,
        (cleaned["profit"] / cleaned["revenue"]) * 100.0,
        0.0,
    ).round(2)

    cleaned["year"] = cleaned["order_date"].dt.year
    cleaned["quarter"] = cleaned["order_date"].dt.to_period("Q").astype(str)
    cleaned["month"] = cleaned["order_date"].dt.to_period("M").astype(str)
    cleaned["month_num"] = cleaned["order_date"].dt.month
    cleaned["month_name"] = cleaned["order_date"].dt.strftime("%b")
    cleaned["weekday"] = cleaned["order_date"].dt.day_name()

    report.final_rows = len(cleaned)
    logger.info(
        "Cleaning complete: %d -> %d rows | duplicates=%d | missing=%s | outliers_capped=%d",
        report.raw_rows,
        report.final_rows,
        report.duplicates_removed,
        report.missing_filled,
        report.outliers_capped,
    )
    return cleaned, report
