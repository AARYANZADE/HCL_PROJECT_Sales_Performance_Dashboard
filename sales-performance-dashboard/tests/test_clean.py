"""Unit tests for the data cleaning pipeline."""

import pandas as pd
from src.clean import clean_sales_data


def _sample_raw_df() -> pd.DataFrame:
    return pd.DataFrame([
        {
            "order_id": "ORD-1", "order_date": "2024-05-10", "customer_id": "C1",
            "customer_name": "Alex Smith", "segment": "Consumer", "region": "West",
            "state": "California", "city": "Los Angeles", "product_id": "P1",
            "product_name": "Phone", "category": "Technology", "sub_category": "Phones",
            "quantity": 2, "unit_price": 500.0, "discount": 0.10, "cost": 300.0,
            "sales_rep": "Maya Lin", "target": 950.0,
        },
        {
            "order_id": "ORD-1", "order_date": "2024-05-10", "customer_id": "C1",
            "customer_name": "Alex Smith", "segment": "Consumer", "region": "West",
            "state": "California", "city": "Los Angeles", "product_id": "P1",
            "product_name": "Phone", "category": "Technology", "sub_category": "Phones",
            "quantity": 2, "unit_price": 500.0, "discount": 0.10, "cost": 300.0,
            "sales_rep": "Maya Lin", "target": 950.0,
        },
        {
            "order_id": "ORD-2", "order_date": "2024-06-15", "customer_id": "C2",
            "customer_name": None, "segment": "Corporate", "region": "East",
            "state": "New York", "city": None, "product_id": "P2",
            "product_name": "Chair", "category": "Furniture", "sub_category": "Chairs",
            "quantity": 1, "unit_price": 200.0, "discount": None, "cost": 100.0,
            "sales_rep": "Liam O'Connor", "target": 200.0,
        },
    ])


def test_clean_removes_duplicates_and_fills_missing():
    raw = _sample_raw_df()
    cleaned, report = clean_sales_data(raw)
    assert report.duplicates_removed == 1
    assert len(cleaned) == 2
    assert cleaned["discount"].isna().sum() == 0
    assert cleaned["city"].isna().sum() == 0
    assert cleaned["customer_name"].isna().sum() == 0


def test_clean_derived_columns():
    raw = _sample_raw_df().iloc[[0]]
    cleaned, _ = clean_sales_data(raw)
    # 2 * 500 * (1 - 0.10) = 900.0; cost = 2 * 300 = 600.0; profit = 300.0
    assert cleaned.loc[0, "revenue"] == 900.0
    assert cleaned.loc[0, "profit"] == 300.0
    assert round(cleaned.loc[0, "margin_pct"], 2) == 33.33
