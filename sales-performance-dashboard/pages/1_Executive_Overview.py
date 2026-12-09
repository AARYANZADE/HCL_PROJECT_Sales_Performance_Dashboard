"""Page 1: Executive Overview."""

import streamlit as st

from src.app_helpers import check_empty, get_sales_data, render_sidebar_filters
from src.charts import revenue_profit_trend, target_gauge
from src.metrics import compute_kpis, compute_period_deltas

st.set_page_config(page_title="Executive Overview", layout="wide")
st.title("Executive Overview")

df, _ = get_sales_data()
filtered_df = render_sidebar_filters(df)
if check_empty(filtered_df):
    st.stop()

kpis = compute_kpis(filtered_df)
deltas = compute_period_deltas(filtered_df)

mom_rev = f"{deltas['mom_rev_pct']:+.1f}% MoM" if deltas["mom_rev_pct"] is not None else "N/A MoM"
yoy_rev = f"{deltas['yoy_rev_pct']:+.1f}% YoY" if deltas["yoy_rev_pct"] is not None else "N/A YoY"
mom_prof = f"{deltas['mom_profit_pct']:+.1f}% MoM" if deltas["mom_profit_pct"] is not None else "N/A MoM"

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"₹{kpis['revenue']:,.0f}", f"{mom_rev} | {yoy_rev}")
c2.metric("Total Profit", f"₹{kpis['profit']:,.0f}", mom_prof)
c3.metric("Total Orders", f"{kpis['orders']:,}")
c4.metric("Units Sold", f"{kpis['units']:,}")

c5, c6, c7, c8 = st.columns(4)
c5.metric("Avg Order Value (AOV)", f"₹{kpis['aov']:,.2f}")
c6.metric("Profit Margin", f"{kpis['margin_pct']:.1f}%")
c7.metric("Sales Target", f"₹{kpis['target']:,.0f}")
c8.metric("Target Attainment", f"{kpis['target_attainment_pct']:.1f}%")

st.divider()

col_left, col_right = st.columns([2, 1])
with col_left:
    st.plotly_chart(revenue_profit_trend(filtered_df), use_container_width=True)
with col_right:
    st.plotly_chart(target_gauge(kpis["target_attainment_pct"]), use_container_width=True)
