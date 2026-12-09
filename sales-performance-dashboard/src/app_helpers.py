"""Shared Streamlit helpers: cached data loading, global sidebar filters, and empty-state UI."""

from typing import Tuple

import pandas as pd
import streamlit as st

from config import ASSETS_DIR, CLEAN_CSV_PATH, DB_PATH, PROCESSED_DATA_DIR
from src.clean import CleaningReport, clean_sales_data
from src.data import load_raw_data, save_to_sqlite


@st.cache_data(show_spinner="Loading and preparing sales data...")
def get_sales_data() -> Tuple[pd.DataFrame, CleaningReport]:
    """Load raw data, run cleaning pipeline, persist to SQLite, and cache the result."""
    raw_df = load_raw_data()
    clean_df, report = clean_sales_data(raw_df)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(CLEAN_CSV_PATH, index=False)
    save_to_sqlite(clean_df, db_path=DB_PATH)
    return clean_df, report


def render_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Render global sidebar filters and return the filtered DataFrame."""
    css_path = ASSETS_DIR / "style.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

    st.sidebar.header("Global Filters")

    min_date = df["order_date"].min().date()
    max_date = df["order_date"].max().date()
    date_range = st.sidebar.date_input(
        "Order Date Range (Start – End)",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        format="DD-MM-YYYY",
    )
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        st.sidebar.caption(f"Selected: **{date_range[0].strftime('%d %b %Y')}** → **{date_range[1].strftime('%d %b %Y')}**")

    regions = sorted(df["region"].dropna().unique().tolist())
    sel_regions = st.sidebar.multiselect("Region", options=regions, default=regions)

    categories = sorted(df["category"].dropna().unique().tolist())
    sel_categories = st.sidebar.multiselect("Category", options=categories, default=categories)

    segments = sorted(df["segment"].dropna().unique().tolist())
    sel_segments = st.sidebar.multiselect("Customer Segment", options=segments, default=segments)

    reps = sorted(df["sales_rep"].dropna().unique().tolist())
    sel_reps = st.sidebar.multiselect("Sales Rep", options=reps, default=reps)

    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_d, end_d = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    else:
        start_d, end_d = pd.Timestamp(min_date), pd.Timestamp(max_date)

    mask = (
        (df["order_date"] >= start_d)
        & (df["order_date"] <= end_d)
        & (df["region"].isin(sel_regions))
        & (df["category"].isin(sel_categories))
        & (df["segment"].isin(sel_segments))
        & (df["sales_rep"].isin(sel_reps))
    )
    filtered = df.loc[mask].copy()
    st.sidebar.caption(f"Showing **{len(filtered):,}** of **{len(df):,}** order lines")
    return filtered


def check_empty(df: pd.DataFrame) -> bool:
    """Show a friendly message when filters return zero rows. Returns True if empty."""
    if df.empty:
        st.info("No data matches the selected filters. Try widening the date range or selecting more regions/categories.")
        return True
    return False
