"""Page 4: Regional Analysis."""

import plotly.express as px
import streamlit as st

from src.app_helpers import check_empty, get_sales_data, render_sidebar_filters
from src.charts import bar_chart

st.set_page_config(page_title="Regional Analysis", layout="wide")
st.title("Regional & State Performance")

df, _ = get_sales_data()
filtered_df = render_sidebar_filters(df)
if check_empty(filtered_df):
    st.stop()

reg_agg = filtered_df.groupby("region", as_index=False)[["revenue", "profit", "target"]].sum().sort_values("revenue", ascending=False)
state_agg = filtered_df.groupby("state", as_index=False)[["revenue", "profit"]].sum().sort_values("revenue", ascending=False)

col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(bar_chart(reg_agg, "region", "revenue", "Revenue by Region"), use_container_width=True)
with col2:
    st.plotly_chart(bar_chart(state_agg.head(12).sort_values("revenue", ascending=True), "state", "revenue", "Top States by Revenue", horizontal=True), use_container_width=True)

reg_cat = filtered_df.pivot_table(index="region", columns="category", values="revenue", aggfunc="sum", fill_value=0)
fig_heat = px.imshow(reg_cat, text_auto=".0f", aspect="auto", color_continuous_scale="Blues", title="Region x Category Revenue Heatmap")
fig_heat.update_layout(height=380)
st.plotly_chart(fig_heat, use_container_width=True)
