"""Page 6: Sales Team."""

import plotly.graph_objects as go
import streamlit as st

from config import PALETTE
from src.app_helpers import check_empty, get_sales_data, render_sidebar_filters

st.set_page_config(page_title="Sales Team", layout="wide")
st.title("Sales Team Leaderboard")

df, _ = get_sales_data()
filtered_df = render_sidebar_filters(df)
if check_empty(filtered_df):
    st.stop()

rep_df = (
    filtered_df.groupby(["sales_rep", "region"], as_index=False)[["revenue", "profit", "target"]]
    .sum()
    .sort_values("revenue", ascending=False)
)
rep_df["attainment_pct"] = (rep_df["revenue"] / rep_df["target"].replace(0, 1) * 100.0).round(1)

fig = go.Figure()
fig.add_trace(go.Bar(x=rep_df["sales_rep"], y=rep_df["revenue"], name="Actual Revenue", marker_color=PALETTE["blue"]))
fig.add_trace(go.Bar(x=rep_df["sales_rep"], y=rep_df["target"], name="Target", marker_color=PALETTE["orange"]))
fig.update_layout(title="Sales Rep: Actual Revenue vs Target", barmode="group", template="plotly_white", height=400)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Rep Ranking & Target Attainment")
st.dataframe(
    rep_df,
    column_config={
        "revenue": st.column_config.NumberColumn("Revenue", format="₹%.0f"),
        "profit": st.column_config.NumberColumn("Profit", format="₹%.0f"),
        "target": st.column_config.NumberColumn("Target", format="₹%.0f"),
        "attainment_pct": st.column_config.ProgressColumn("Attainment %", min_value=0, max_value=130, format="%.1f%%"),
    },
    use_container_width=True,
    hide_index=True,
)
