# Code Walkthrough

This guide explains each module in plain language so you can explain and defend every design choice.

- **`config.py`**: Centralizes all file paths (`BASE_DIR`, `RAW_CSV_PATH`, `DB_PATH`), the fixed random seed (`42`), the Okabe-Ito colour-blind friendly palette, and `setup_logging()` which writes logs to `app.log`.
- **`src/data.py`**: Checks if `data/raw/sales_raw.csv` exists. If not, `generate_synthetic_sales()` creates ~20,000 realistic order lines with November–December seasonality, regional differences, and intentional data-quality issues (missing values, 35 duplicates, 2 extreme outliers). Also handles saving/loading from SQLite (`sales.db`).
- **`src/clean.py`**: Runs `clean_sales_data(df)` and returns both the cleaned DataFrame and a `CleaningReport` dataclass. It removes exact duplicates, parses dates, fills missing values, clips discounts to `[0, 0.80]`, caps extreme quantity outliers at the 99.9th percentile, and computes `revenue`, `total_cost`, `profit`, `margin_pct`, and calendar columns.
- **`src/metrics.py`**: Pure functions for `compute_kpis()`, `compute_period_deltas()` (MoM and YoY), `compute_pareto()`, and `compute_rfm()` (quantile-based Recency, Frequency, Monetary scoring).
- **`src/forecast.py`**: Uses `statsmodels` Holt-Winters `ExponentialSmoothing` when at least 24 months of data are present (falling back to trend-only or moving average for smaller filtered slices). Returns historical series, 3–6 month forecast, 95% confidence bounds, and in-sample MAPE.
- **`src/insights.py`**: Computes plain-English bullet points directly from the filtered DataFrame (no hardcoded numbers).
- **`src/charts.py`**: Shared Plotly chart builders (`revenue_profit_trend`, `target_gauge`, `bar_chart`) using the consistent palette.
- **`src/app_helpers.py`**: Caches data loading with `@st.cache_data`, renders the global sidebar filters, and provides `check_empty()` for graceful empty-filter handling.
- **`app.py` & `pages/*.py`**: Multi-page Streamlit UI. Each page calls `get_sales_data()` and `render_sidebar_filters(df)` so filters stay consistent.
