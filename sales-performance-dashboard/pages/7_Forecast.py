"""Page 7: Sales Forecast."""

import plotly.graph_objects as go
import streamlit as st

from config import PALETTE
from src.app_helpers import check_empty, get_sales_data, render_sidebar_filters
from src.forecast import forecast_monthly_revenue

st.set_page_config(page_title="Sales Forecast", layout="wide")
st.title("Sales Forecast")

df, _ = get_sales_data()
filtered_df = render_sidebar_filters(df)
if check_empty(filtered_df):
    st.stop()

horizon = st.slider("Forecast Horizon (Months)", min_value=3, max_value=6, value=6)
res = forecast_monthly_revenue(filtered_df, horizon_months=horizon)

c1, c2 = st.columns(2)
c1.metric("Model In-Sample MAPE", f"{res.mape:.2f}%")
c2.metric("Next-Period Projected Revenue", f"₹{res.forecast['revenue'].iloc[0]:,.0f}" if not res.forecast.empty else "₹0")

fig = go.Figure()
fig.add_trace(go.Scatter(
    x=res.history["date"], y=res.history["revenue"], name="Historical Revenue",
    mode="lines+markers", line=dict(color=PALETTE["blue"], width=2.5),
))
fig.add_trace(go.Scatter(
    x=res.forecast["date"], y=res.forecast["revenue"], name="Forecast",
    mode="lines+markers", line=dict(color=PALETTE["orange"], width=2.5, dash="dash"),
))
fig.add_trace(go.Scatter(
    x=list(res.forecast["date"]) + list(res.forecast["date"][::-1]),
    y=list(res.forecast["upper"]) + list(res.forecast["lower"][::-1]),
    fill="toself", fillcolor="rgba(230, 159, 0, 0.18)",
    line=dict(color="rgba(255,255,255,0)"), name="95% Confidence Band",
))
fig.update_layout(title=f"Monthly Revenue Forecast ({horizon} Months)", template="plotly_white", height=430)
st.plotly_chart(fig, use_container_width=True)

st.caption(f"**Method:** {res.method_note}")
st.dataframe(res.forecast, use_container_width=True, hide_index=True)
