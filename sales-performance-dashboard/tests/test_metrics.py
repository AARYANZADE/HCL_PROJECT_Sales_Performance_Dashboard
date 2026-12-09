"""Unit tests for KPI, delta, Pareto, and RFM calculations."""

import pandas as pd
from src.metrics import compute_kpis, compute_pareto, compute_period_deltas, compute_rfm


def _sample_clean_df() -> pd.DataFrame:
    return pd.DataFrame([
        {
            "order_id": "O1", "order_date": pd.Timestamp("2024-01-15"), "year": 2024, "month": "2024-01",
            "customer_id": "C1", "customer_name": "Alice", "product_name": "Prod A",
            "quantity": 2, "revenue": 1000.0, "profit": 250.0, "target": 900.0,
        },
        {
            "order_id": "O2", "order_date": pd.Timestamp("2024-02-15"), "year": 2024, "month": "2024-02",
            "customer_id": "C2", "customer_name": "Bob", "product_name": "Prod B",
            "quantity": 3, "revenue": 1500.0, "profit": 450.0, "target": 1500.0,
        },
        {
            "order_id": "O3", "order_date": pd.Timestamp("2025-02-15"), "year": 2025, "month": "2025-02",
            "customer_id": "C1", "customer_name": "Alice", "product_name": "Prod A",
            "quantity": 5, "revenue": 3000.0, "profit": 900.0, "target": 2600.0,
        },
    ])


def test_compute_kpis():
    kpis = compute_kpis(_sample_clean_df())
    assert kpis["revenue"] == 5500.0
    assert kpis["profit"] == 1600.0
    assert kpis["orders"] == 3
    assert kpis["units"] == 10
    assert round(kpis["margin_pct"], 2) == round(1600.0 / 5500.0 * 100, 2)
    assert round(kpis["target_attainment_pct"], 2) == 110.0


def test_compute_kpis_empty():
    kpis = compute_kpis(pd.DataFrame(columns=["revenue", "profit", "order_id", "quantity", "target"]))
    assert kpis["revenue"] == 0.0
    assert kpis["orders"] == 0


def test_period_deltas_and_pareto_and_rfm():
    df = _sample_clean_df()
    deltas = compute_period_deltas(df)
    assert deltas["mom_rev_pct"] == 100.0  # 1500 -> 3000
    assert deltas["yoy_rev_pct"] == 20.0   # 2500 -> 3000

    pareto = compute_pareto(df)
    assert pareto.iloc[0]["product_name"] == "Prod A"
    assert pareto.iloc[-1]["cum_pct"] == 100.0

    rfm = compute_rfm(df)
    assert len(rfm) == 2
