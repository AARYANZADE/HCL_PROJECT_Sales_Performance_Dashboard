"""Monthly sales forecasting using Holt-Winters Exponential Smoothing."""

from dataclasses import dataclass
from typing import Tuple

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing


@dataclass
class ForecastResult:
    """Holds historical series, future forecast with confidence bounds, and MAPE."""

    history: pd.DataFrame
    forecast: pd.DataFrame
    mape: float
    method_note: str


def forecast_monthly_revenue(df: pd.DataFrame, horizon_months: int = 6) -> ForecastResult:
    """Forecast monthly revenue for `horizon_months` ahead with a 95% confidence band."""
    if df.empty:
        empty = pd.DataFrame(columns=["date", "revenue", "lower", "upper"])
        return ForecastResult(history=empty, forecast=empty, mape=0.0, method_note="No data available.")

    monthly = (
        df.set_index("order_date")["revenue"]
        .resample("MS")
        .sum()
        .asfreq("MS", fill_value=0.0)
    )

    hist_df = pd.DataFrame({"date": monthly.index, "revenue": monthly.values})

    # Need at least 6 months for a stable trend/seasonal fit; otherwise fall back to simple moving average
    if len(monthly) < 6:
        avg_val = float(monthly.mean())
        std_val = float(monthly.std()) if len(monthly) > 1 else avg_val * 0.1
        future_dates = pd.date_range(monthly.index[-1] + pd.offsets.MonthBegin(1), periods=horizon_months, freq="MS")
        fc_df = pd.DataFrame({
            "date": future_dates,
            "revenue": [round(avg_val, 2)] * horizon_months,
            "lower": [round(max(0.0, avg_val - 1.96 * std_val), 2)] * horizon_months,
            "upper": [round(avg_val + 1.96 * std_val, 2)] * horizon_months,
        })
        return ForecastResult(
            history=hist_df,
            forecast=fc_df,
            mape=0.0,
            method_note="Moving-average fallback (fewer than 6 months of history in current filter).",
        )

    # Use seasonal Holt-Winters when >= 24 months are available, else trend-only
    use_seasonal = len(monthly) >= 24
    model = ExponentialSmoothing(
        monthly,
        trend="add",
        seasonal="add" if use_seasonal else None,
        seasonal_periods=12 if use_seasonal else None,
    ).fit(optimized=True)

    fitted = model.fittedvalues
    resid_std = float(np.std(monthly.values - fitted.values))
    non_zero_mask = monthly.values > 0
    mape = (
        float(np.mean(np.abs((monthly.values[non_zero_mask] - fitted.values[non_zero_mask]) / monthly.values[non_zero_mask])) * 100.0)
        if non_zero_mask.any()
        else 0.0
    )

    preds = model.forecast(horizon_months)
    # Confidence band widens slightly with horizon sqrt(h)
    steps = np.arange(1, horizon_months + 1)
    margin = 1.96 * resid_std * np.sqrt(steps)

    fc_df = pd.DataFrame({
        "date": preds.index,
        "revenue": np.maximum(0.0, preds.values).round(2),
        "lower": np.maximum(0.0, preds.values - margin).round(2),
        "upper": np.maximum(0.0, preds.values + margin).round(2),
    })

    method_note = (
        "Holt-Winters Exponential Smoothing (additive trend + 12-month seasonality)"
        if use_seasonal
        else "Holt Exponential Smoothing (additive trend, no seasonality due to <24 months)"
    )
    return ForecastResult(
        history=hist_df,
        forecast=fc_df,
        mape=round(mape, 2),
        method_note=method_note,
    )
