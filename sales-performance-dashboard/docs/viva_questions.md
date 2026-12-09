# Viva & Interview Questions (25 Q&A)

1. **Why did you use synthetic data instead of a public dataset?**  
   To model realistic business scenarios—like Q4 seasonality, regional discount pressure, and specific data-quality issues—with a reproducible seed (`42`) and zero licensing restrictions.
2. **How do you ensure reproducibility?**  
   `RANDOM_SEED = 42` is defined in `config.py` and passed to `numpy.random.default_rng(seed)`.
3. **What data-quality issues does `src/clean.py` handle?**  
   Exact duplicates, unparseable dates, missing `discount`/`city`/`customer_name`, out-of-range discounts, and extreme quantity outliers (capped at the 99.9th percentile).
4. **Why cap outliers instead of deleting them?**  
   Deleting valid large orders loses real revenue; capping at the 99.9th percentile preserves the order while preventing extreme distortion of averages.
5. **How is Revenue calculated?**  
   `quantity * unit_price * (1 - discount)`.
6. **How is Profit Margin % calculated?**  
   `(profit / revenue) * 100`, guarded against division by zero.
7. **Why use SQLite alongside pandas?**  
   SQLite provides persistent, indexed storage (`sales.db`) and lets us run standard SQL aggregations (`sql/queries.sql`) without needing an external database server.
8. **Why Streamlit instead of Power BI or Excel?**  
   Streamlit is 100% Python, version-controllable in Git, free to deploy on Streamlit Community Cloud, and integrates directly with `statsmodels` and `scikit-learn` for forecasting.
9. **How do you keep the dashboard fast?**  
   `@st.cache_data` in `src/app_helpers.py` caches the cleaned dataset in memory so switching pages or filters doesn't re-run the cleaning pipeline.
10. **What happens if a user selects filters that match zero rows?**  
    `check_empty()` displays a friendly `st.info` message and calls `st.stop()` so charts never crash.
11. **Why did you choose the Okabe-Ito colour palette?**  
    It is scientifically designed to be distinguishable by people with colour-vision deficiency.
12. **What is Pareto (80/20) analysis?**  
    It ranks products by revenue and plots cumulative percentage to show which few SKUs drive ~80% of total sales.
13. **How does RFM segmentation work?**  
    Customers are scored 1–4 on Recency (days since last order), Frequency (unique orders), and Monetary (total spend), then grouped into Champions, Loyal, Potential, or At Risk.
14. **Which forecasting model did you use and why?**  
    Holt-Winters Exponential Smoothing (`statsmodels`), because it captures both trend and 12-month seasonality with low computational overhead.
15. **What if the user filters down to fewer than 24 months?**  
    `src/forecast.py` automatically falls back to trend-only Holt smoothing (6–23 months) or a moving average (<6 months).
16. **How do you measure forecast accuracy?**  
    Using Mean Absolute Percentage Error (MAPE) via `scikit-learn`.
17. **How are the Insights on Page 8 generated?**  
    Dynamically in `src/insights.py` from the filtered DataFrame—zero hardcoded numbers.
18. **How is the code structured for maintainability?**  
    Separation of concerns: `config.py` for constants, `src/` for business logic, `pages/` for UI, `sql/` for queries, and `tests/` for `pytest`.
19. **How did you test the project?**  
    Unit tests in `tests/` using `pytest` covering cleaning, KPI math, Pareto, RFM, and forecast bounds, plus manual browser verification.
20. **What is the biggest business finding in the data?**  
    Orders with >=20% discount suffer a steep drop in profit margin, especially in the South region.
21. **What is Target Attainment %?**  
    `(Total Revenue / Total Target) * 100`.
22. **How do you handle logging?**  
    `setup_logging()` in `config.py` writes timestamped logs to `app.log` and the console.
23. **How is the app deployed?**  
    Push to GitHub and connect `app.py` to Streamlit Community Cloud with `requirements.txt`.
24. **What are the limitations of the current project?**  
    Data is synthetic and static; forecasting uses univariate monthly revenue without external macro features.
25. **What is the future scope?**  
    Connect to a live PostgreSQL/ERP feed, add user authentication, and incorporate Prophet or XGBoost with promotional calendars.
