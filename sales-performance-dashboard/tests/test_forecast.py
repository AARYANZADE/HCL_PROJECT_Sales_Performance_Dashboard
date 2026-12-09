"""Unit tests for the sales forecasting module."""

import pandas as pd
from src.forecast import forecast_monthly_revenue


def test_forecast_produces_valid_horizon_and_bounds():
    dates = pd.date_range("2024-01-01", "2025-12-01", freq="MS")
    df = pd.DataFrame({
        "order_date": dates,
        "revenue": [10000 + i * 250 for i in range(len(dates))],
    })
    res = forecast_monthly_revenue(df, horizon_months=6)
    assert len(res.forecast) == 6
    assert (res.forecast["revenue"] >= 0).all()
    assert (res.forecast["upper"] >= res.forecast["revenue"]).all()
    assert (res.forecast["revenue"] >= res.forecast["lower"]).all()
    assert res.mape >= 0.0
