# Sales Performance Dashboard

A portfolio-ready, multi-page **Sales Performance Dashboard** built with Python, Streamlit, Plotly, SQLite, and `statsmodels`. It transforms ~20,000 raw order lines into interactive KPIs, seasonality heatmaps, Pareto product concentration, RFM customer segmentation, a 3–6 month sales forecast, and auto-generated plain-English insights.

## Problem Statement
Sales managers and regional heads often rely on scattered spreadsheets that hide margin erosion from excessive discounting, mask regional underperformance, and lack forward-looking revenue projections. This project unifies cleaning, SQLite storage, analytics, and forecasting into one interactive web application.

## Target Users
- **Sales Managers:** Track overall revenue, profit margin, target attainment, and team leaderboards.
- **Regional Heads:** Compare region/state performance and category mix.
- **Sales Reps:** Monitor individual quota attainment and top accounts.

## Key Features
- **9 Interactive Pages:** Executive Overview, Sales Trends, Product Analysis, Regional Analysis, Customer Analysis, Sales Team, Forecast, Insights, and Data Explorer.
- **Global Sidebar Filters:** Slice all pages by Date Range, Region, Category, Customer Segment, and Sales Rep, with graceful empty-state handling.
- **Automated Data Cleaning:** Removes duplicates, imputes missing values, caps extreme quantity outliers, and computes `revenue`, `profit`, `margin_pct`, and calendar fields.
- **SQLite Persistence:** Stores cleaned data in `data/processed/sales.db` with indexed columns and analytical SQL queries in `sql/queries.sql`.
- **Sales Forecasting:** Holt-Winters Exponential Smoothing with a 95% confidence band and in-sample MAPE.

## Tech Stack
- **Language:** Python 3.11+
- **Data & ML:** `pandas`, `numpy`, `statsmodels`
- **Database:** `sqlite3`
- **UI & Charts:** `streamlit`, `plotly`
- **Testing:** `pytest`
- **Docs & Slides:** `python-docx`, `python-pptx`, `matplotlib`, `qrcode`

## Dataset Note
Because no external CSV was provided in `data/raw/`, this project includes a deterministic synthetic data generator (`src/data.py`, `RANDOM_SEED = 42`) that creates ~20,000 order lines across 2024–2025 with realistic Q4 seasonality, regional discount pressure, missing values, duplicates, and outliers.

## Setup & How to Run
```bash
git clone <your-repo-url>
cd sales-performance-dashboard
pip install -r requirements.txt
streamlit run app.py
```

Run unit tests:
```bash
pytest -v
```

## Deploy on Streamlit Community Cloud
1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Select your repository, branch, and set **Main file path** to `app.py`.
4. Click **Deploy**.

## Key Findings & Recommendations
- **Discounting erodes margin:** Orders with >=20% discount show a sharp drop in profit margin compared to lower-discount orders. **Action:** Cap discretionary discounts at 15%.
- **Regional disparity:** West leads in revenue while South trails with higher discounting. **Action:** Replicate West's pricing discipline in South.
- **Q4 Seasonality:** November and December drive peak volume. **Action:** Pre-stock star Technology and Chair SKUs by October.

## Limitations & Future Scope
- **Limitations:** Uses synthetic static data and univariate monthly forecasting.
- **Future Scope:** Connect to a live PostgreSQL/ERP feed, add role-based authentication, and incorporate promotional calendars into forecasting.

## Author
- **Name:** Aaryan Zade
- **Roll No.:** 2500320310004

## License
MIT License — see [LICENSE](LICENSE).
