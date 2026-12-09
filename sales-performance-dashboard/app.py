"""Main entry point for the Sales Performance Dashboard."""

import streamlit as st

from src.app_helpers import get_sales_data, render_sidebar_filters

st.set_page_config(
    page_title="Sales Performance Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

df, _ = get_sales_data()
render_sidebar_filters(df)

st.title("Sales Performance Dashboard")
st.markdown(
    "Use the **Global Filters** in the left sidebar to slice all **9 analytical pages** "
    "by **Order Date Range**, **Region**, **Category**, **Customer Segment**, and **Sales Rep**."
)

st.divider()
st.subheader("Dashboard Modules")

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(
        """
        **1. Executive Overview**  
        Core KPIs in ₹ with MoM & YoY deltas, revenue/profit trend, and target attainment gauge.

        **2. Sales Trends**  
        Daily, weekly, and monthly granularity with moving averages and seasonality heatmap.

        **3. Product Analysis**  
        Top/bottom 10 products, category treemap, Pareto (80/20) chart, and discount vs. profit.
        """
    )

with c2:
    st.markdown(
        """
        **4. Regional Analysis**  
        Region and state revenue performance plus a Region × Category heatmap.

        **5. Customer Analysis**  
        New vs. repeat split, segment revenue, top customers, and RFM segmentation.

        **6. Sales Team**  
        Sales rep leaderboard, actual vs. target bars, and attainment progress bars.
        """
    )

with c3:
    st.markdown(
        """
        **7. Forecast**  
        3–6 month Holt-Winters revenue forecast with 95% confidence band and MAPE.

        **8. Insights**  
        Auto-generated plain-English findings and concrete business recommendations.

        **9. Data Explorer**  
        Data-quality summary, filterable table preview, and one-click CSV export.
        """
    )
