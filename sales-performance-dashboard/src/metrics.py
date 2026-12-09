"""KPI calculations, period-over-period deltas, RFM segmentation, and Pareto analysis."""

from typing import Dict, Optional

import numpy as np
import pandas as pd


def compute_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """Compute core executive KPIs from a filtered sales DataFrame."""
    if df.empty:
        return {
            "revenue": 0.0,
            "profit": 0.0,
            "orders": 0,
            "units": 0,
            "aov": 0.0,
            "margin_pct": 0.0,
            "target": 0.0,
            "target_attainment_pct": 0.0,
        }

    revenue = float(df["revenue"].sum())
    profit = float(df["profit"].sum())
    orders = int(df["order_id"].nunique())
    units = int(df["quantity"].sum())
    target = float(df["target"].sum())

    aov = revenue / orders if orders > 0 else 0.0
    margin_pct = (profit / revenue) * 100.0 if revenue > 0 else 0.0
    target_attainment_pct = (revenue / target) * 100.0 if target > 0 else 0.0

    return {
        "revenue": round(revenue, 2),
        "profit": round(profit, 2),
        "orders": orders,
        "units": units,
        "aov": round(aov, 2),
        "margin_pct": round(margin_pct, 2),
        "target": round(target, 2),
        "target_attainment_pct": round(target_attainment_pct, 2),
    }


def compute_period_deltas(df: pd.DataFrame) -> Dict[str, Optional[float]]:
    """Compute MoM (latest vs previous month) and YoY (latest year vs prior year) revenue deltas."""
    if df.empty:
        return {"mom_rev_pct": None, "mom_profit_pct": None, "yoy_rev_pct": None, "yoy_profit_pct": None}

    monthly = (
        df.groupby("month", as_index=False)[["revenue", "profit"]]
        .sum()
        .sort_values("month")
    )

    mom_rev_pct = None
    mom_profit_pct = None
    if len(monthly) >= 2:
        prev_r, curr_r = monthly.iloc[-2]["revenue"], monthly.iloc[-1]["revenue"]
        prev_p, curr_p = monthly.iloc[-2]["profit"], monthly.iloc[-1]["profit"]
        if prev_r > 0:
            mom_rev_pct = round(((curr_r - prev_r) / prev_r) * 100.0, 2)
        if prev_p != 0:
            mom_profit_pct = round(((curr_p - prev_p) / abs(prev_p)) * 100.0, 2)

    yearly = (
        df.groupby("year", as_index=False)[["revenue", "profit"]]
        .sum()
        .sort_values("year")
    )
    yoy_rev_pct = None
    yoy_profit_pct = None
    if len(yearly) >= 2:
        prev_r, curr_r = yearly.iloc[-2]["revenue"], yearly.iloc[-1]["revenue"]
        prev_p, curr_p = yearly.iloc[-2]["profit"], yearly.iloc[-1]["profit"]
        if prev_r > 0:
            yoy_rev_pct = round(((curr_r - prev_r) / prev_r) * 100.0, 2)
        if prev_p != 0:
            yoy_profit_pct = round(((curr_p - prev_p) / abs(prev_p)) * 100.0, 2)

    return {
        "mom_rev_pct": mom_rev_pct,
        "mom_profit_pct": mom_profit_pct,
        "yoy_rev_pct": yoy_rev_pct,
        "yoy_profit_pct": yoy_profit_pct,
    }


def compute_pareto(df: pd.DataFrame, group_col: str = "product_name") -> pd.DataFrame:
    """Return sorted revenue contribution and cumulative percentage for Pareto (80/20) analysis."""
    if df.empty:
        return pd.DataFrame(columns=[group_col, "revenue", "cum_pct"])

    agg = (
        df.groupby(group_col, as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    total = agg["revenue"].sum()
    agg["cum_pct"] = (agg["revenue"].cumsum() / total * 100.0).round(2) if total > 0 else 0.0
    return agg


def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Recency, Frequency, Monetary (RFM) scores and customer segments."""
    if df.empty:
        return pd.DataFrame(columns=["customer_id", "customer_name", "recency", "frequency", "monetary", "rfm_segment"])

    ref_date = df["order_date"].max() + pd.Timedelta(days=1)
    rfm = (
        df.groupby(["customer_id", "customer_name"], as_index=False)
        .agg(
            recency=("order_date", lambda x: (ref_date - x.max()).days),
            frequency=("order_id", "nunique"),
            monetary=("revenue", "sum"),
        )
    )
    rfm["monetary"] = rfm["monetary"].round(2)

    # Quantile-based scoring with fallback for small filtered subsets
    if len(rfm) >= 4:
        rfm["r_score"] = pd.qcut(rfm["recency"].rank(method="first"), 4, labels=[4, 3, 2, 1]).astype(int)
        rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
        rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
        rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

        def _label(score: int) -> str:
            if score >= 10:
                return "Champions"
            if score >= 8:
                return "Loyal"
            if score >= 6:
                return "Potential"
            return "At Risk"

        rfm["rfm_segment"] = rfm["rfm_score"].apply(_label)
    else:
        rfm["rfm_segment"] = "Potential"

    return rfm
