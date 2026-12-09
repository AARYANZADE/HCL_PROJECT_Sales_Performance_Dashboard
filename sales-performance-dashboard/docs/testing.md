# Testing & Bug Log

## 1. Automated Test Cases (`pytest`)

| Test ID | Module | Input | Expected Outcome | Actual Outcome | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | `src/clean.py` | Raw DataFrame with 1 duplicate & 3 missing values | Duplicates removed = 1; 0 nulls in `discount`, `city`, `customer_name` | Matches expected | Pass |
| TC-02 | `src/clean.py` | 2 units @ \$500, 10% discount, \$300 cost | `revenue=900.0`, `profit=300.0`, `margin_pct=33.33` | Matches expected | Pass |
| TC-03 | `src/metrics.py` | 3 sample orders across 2024–2025 | Exact sum for revenue, profit, orders, units, margin, attainment | Matches expected | Pass |
| TC-04 | `src/metrics.py` | Empty DataFrame | Returns zeros without raising `ZeroDivisionError` | Matches expected | Pass |
| TC-05 | `src/metrics.py` | 3 orders across 2024–2025 | MoM = 100%, YoY = 20%, Pareto cum_pct = 100%, RFM = 2 rows | Matches expected | Pass |
| TC-06 | `src/forecast.py` | 24 monthly revenue points | 6-month forecast, non-negative values, `lower <= forecast <= upper` | Matches expected | Pass |

## 2. Bug Log (Issues Found & Fixed During Development)
1. **Empty Filter `ZeroDivisionError`:** When sidebar filters returned 0 rows, `compute_kpis()` and `compute_rfm()` initially divided by zero or failed on `pd.qcut`. Fixed by adding empty-DataFrame guards and `check_empty()` on every page.
2. **Forecasting Short Filtered Slices:** Filtering to <24 months caused seasonal Holt-Winters (`seasonal_periods=12`) to fail. Fixed by adding an automatic fallback to trend-only Holt smoothing (6–23 months) and moving average (<6 months).
3. **Quantity Outliers Skewing Averages:** Two extreme quantity outliers (85 and 110 units) skewed order averages. Fixed by capping quantities at the 99.9th percentile in `src/clean.py`.
