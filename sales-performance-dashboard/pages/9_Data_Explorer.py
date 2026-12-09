"""Page 9: Data Explorer & Quality Summary."""

import streamlit as st

from src.app_helpers import check_empty, get_sales_data, render_sidebar_filters

st.set_page_config(page_title="Data Explorer", layout="wide")
st.title("Data Explorer & Quality Summary")

df, report = get_sales_data()
filtered_df = render_sidebar_filters(df)

with st.expander("Data Quality & Cleaning Summary", expanded=True):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Raw Rows", f"{report.raw_rows:,}")
    c2.metric("Duplicates Removed", f"{report.duplicates_removed:,}")
    c3.metric("Missing Values Filled", f"{sum(report.missing_filled.values()):,}")
    c4.metric("Outliers Capped", f"{report.outliers_capped:,}")

if check_empty(filtered_df):
    st.stop()

csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Filtered Data (CSV)",
    data=csv_bytes,
    file_name="sales_filtered.csv",
    mime="text/csv",
)

st.dataframe(filtered_df.head(500), use_container_width=True, hide_index=True)
st.caption("Showing up to 500 rows in preview; use the download button for the full filtered export.")
