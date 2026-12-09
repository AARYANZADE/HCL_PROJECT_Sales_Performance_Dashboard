"""Page 5: Customer Analysis."""

import plotly.express as px
import streamlit as st

from config import CHART_COLORS
from src.app_helpers import check_empty, get_sales_data, render_sidebar_filters
from src.charts import bar_chart
from src.metrics import compute_rfm

st.set_page_config(page_title="Customer Analysis", layout="wide")
st.title("Customer & RFM Segmentation")

df, _ = get_sales_data()
filtered_df = render_sidebar_filters(df)
if check_empty(filtered_df):
    st.stop()

cust_orders = filtered_df.groupby("customer_id", as_index=False)["order_id"].nunique()
cust_orders["type"] = cust_orders["order_id"].apply(lambda x: "Repeat" if x > 1 else "New")
type_counts = cust_orders["type"].value_counts().reset_index()
type_counts.columns = ["Customer Type", "Count"]

seg_agg = filtered_df.groupby("segment", as_index=False)[["revenue", "profit"]].sum()

col1, col2 = st.columns(2)
with col1:
    fig_pie = px.pie(type_counts, names="Customer Type", values="Count", title="New vs Repeat Customers", color_discrete_sequence=CHART_COLORS)
    fig_pie.update_layout(height=360)
    st.plotly_chart(fig_pie, use_container_width=True)

with col2:
    st.plotly_chart(bar_chart(seg_agg, "segment", "revenue", "Revenue by Customer Segment"), use_container_width=True)

rfm = compute_rfm(filtered_df)
rfm_counts = rfm["rfm_segment"].value_counts().reset_index()
rfm_counts.columns = ["RFM Segment", "Customers"]

col3, col4 = st.columns(2)
with col3:
    st.plotly_chart(bar_chart(rfm_counts, "RFM Segment", "Customers", "RFM Customer Segments"), use_container_width=True)
with col4:
    top_cust = rfm.sort_values("monetary", ascending=False).head(10)[["customer_name", "frequency", "monetary", "rfm_segment"]]
    st.subheader("Top 10 Customers by Revenue")
    st.dataframe(top_cust, use_container_width=True, hide_index=True)
