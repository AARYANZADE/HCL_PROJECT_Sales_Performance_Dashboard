# Changelog

All notable changes to this project are documented in this file.

## [1.0.0] - 2026-12-09
### Added
- Project scaffolding, `config.py` with Okabe-Ito palette and file logging.
- Synthetic sales data generator (`src/data.py`) creating ~20,000 order lines across 2024–2025.
- Data cleaning pipeline (`src/clean.py`) with duplicate removal, missing-value imputation, outlier capping, and derived metrics.
- SQLite persistence (`data/processed/sales.db`) and analytical queries (`sql/schema.sql`, `sql/queries.sql`).
- Core analytics (`src/metrics.py`), Holt-Winters forecasting (`src/forecast.py`), and auto-generated insights (`src/insights.py`).
- 9-page Streamlit dashboard (`app.py`, `pages/1..9`) with global sidebar filters and caching.
- `pytest` unit test suite (`tests/`).
- Architecture, DFD, ER, flowchart, and Gantt diagrams (`docs/diagrams/`).
- Full project report (`docs/Project_Report.docx` and `.pdf`) and presentation (`presentation/Sales_Dashboard.pptx`).
