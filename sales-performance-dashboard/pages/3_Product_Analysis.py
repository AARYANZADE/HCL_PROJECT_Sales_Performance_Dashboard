"""Page 3: Product Analysis."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config import CHART_COLORS, PALETTE
from src.app_helpers import check_empty, get_sales_data, render_sidebar_filters
from src.charts import bar_chart
from src.metrics import compute_pareto

st.set_page_config(page_title="Product Analysis", layout="wide")
st.title("Product & Category Analysis")

df, _ = get_sales_data()
filtered_df = render_sidebar_filters(df)
if check_empty(filtered_df):
    st.stop()

prod_agg = (
    filtered_df.groupby(["product_name", "category", "sub_category"], as_index=False)[["revenue", "profit", "quantity"]]
    .sum()
    .sort_values("revenue", ascending=False)
)

col1, col2 = st.columns(2)
with col1:
    top10 = prod_agg.head(10).sort_values("revenue", ascending=True)
    st.plotly_chart(bar_chart(top10, "product_name", "revenue", "Top 10 Products by Revenue", horizontal=True), use_container_width=True)

with col2:
    bot10 = prod_agg.tail(10).sort_values("revenue", ascending=True)
    st.plotly_chart(bar_chart(bot10, "product_name", "revenue", "Bottom 10 Products by Revenue", horizontal=True), use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    fig_tree = px.treemap(
        prod_agg, path=["category", "sub_category", "product_name"], values="revenue",
        color="profit", color_continuous_scale="RdBu", title="Category & Sub-Category Treemap",
    )
    fig_tree.update_layout(height=420)
    st.plotly_chart(fig_tree, use_container_width=True)

with col4:
    pareto = compute_pareto(filtered_df, "product_name")
    fig_pareto = go.Figure()
    fig_pareto.add_trace(go.Bar(x=pareto["product_name"], y=pareto["revenue"], name="Revenue", marker_color=PALETTE["blue"]))
    fig_pareto.add_trace(go.Scatter(
        x=pareto["product_name"], y=pareto["cum_pct"], name="Cumulative %",
        yaxis="y2", mode="lines+markers", line=dict(color=PALETTE["orange"], width=2.5),
    ))
    fig_pareto.update_layout(
        title="Pareto (80/20) Product Revenue Concentration",
        template="plotly_white",
        height=420,
        yaxis=dict(title="Revenue (₹)"),
        yaxis2=dict(title="Cumulative %", overlaying="y", side="right", range=[0, 105]),
        xaxis=dict(tickangle=-45),
    )
    st.plotly_chart(fig_pareto, use_container_width=True)

sample_df = filtered_df.sample(min(2000, len(filtered_df)), random_state=42)
fig_scat = px.scatter(
    sample_df, x="discount", y="profit", color="category",
    title="Discount vs Profit Impact (Sampled Order Lines)",
    color_discrete_sequence=CHART_COLORS, opacity=0.65,
)
fig_scat.add_hline(y=0, line_dash="dash", line_color=PALETTE["vermillion"])
fig_scat.update_layout(template="plotly_white", height=380)
st.plotly_chart(fig_scat, use_container_width=True)
