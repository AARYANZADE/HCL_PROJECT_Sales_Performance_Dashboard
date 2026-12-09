"""Page 2: Sales Trends."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config import CHART_COLORS, PALETTE
from src.app_helpers import check_empty, get_sales_data, render_sidebar_filters

st.set_page_config(page_title="Sales Trends", layout="wide")
st.title("Sales Trends & Seasonality")

df, _ = get_sales_data()
filtered_df = render_sidebar_filters(df)
if check_empty(filtered_df):
    st.stop()

granularity = st.radio("Granularity", ["Daily", "Weekly", "Monthly"], index=2, horizontal=True)
freq_map = {"Daily": "D", "Weekly": "W-MON", "Monthly": "MS"}

ts = (
    filtered_df.set_index("order_date")["revenue"]
    .resample(freq_map[granularity])
    .sum()
    .reset_index()
)
window = 7 if granularity == "Daily" else (4 if granularity == "Weekly" else 3)
ts["moving_avg"] = ts["revenue"].rolling(window=window, min_periods=1).mean()

fig_ts = go.Figure()
fig_ts.add_trace(go.Scatter(
    x=ts["order_date"], y=ts["revenue"], name="Revenue",
    mode="lines", line=dict(color=PALETTE["sky"], width=1.8),
))
fig_ts.add_trace(go.Scatter(
    x=ts["order_date"], y=ts["moving_avg"], name=f"{window}-Period Moving Avg",
    mode="lines", line=dict(color=PALETTE["blue"], width=2.8),
))
fig_ts.update_layout(title=f"{granularity} Revenue with Moving Average", template="plotly_white", height=400)
st.plotly_chart(fig_ts, use_container_width=True)

col1, col2 = st.columns(2)
with col1:
    yoy = filtered_df.groupby(["year", "month_num", "month_name"], as_index=False)["revenue"].sum().sort_values("month_num")
    yoy["year"] = yoy["year"].astype(str)
    fig_yoy = px.line(
        yoy, x="month_name", y="revenue", color="year", markers=True,
        title="Year-over-Year Monthly Comparison", color_discrete_sequence=CHART_COLORS,
    )
    fig_yoy.update_layout(template="plotly_white", height=380)
    st.plotly_chart(fig_yoy, use_container_width=True)

with col2:
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    heat = filtered_df.pivot_table(index="weekday", columns="month_name", values="revenue", aggfunc="sum", fill_value=0)
    heat = heat.reindex(index=[w for w in weekday_order if w in heat.index], columns=[m for m in month_order if m in heat.columns])
    fig_heat = px.imshow(
        heat, aspect="auto", color_continuous_scale="Blues",
        title="Seasonality Heatmap (Weekday x Month)",
    )
    fig_heat.update_layout(height=380)
    st.plotly_chart(fig_heat, use_container_width=True)
