"""Page 8: Auto-Generated Insights & Recommendations."""

import streamlit as st

from src.app_helpers import check_empty, get_sales_data, render_sidebar_filters
from src.insights import generate_insights

st.set_page_config(page_title="Insights", layout="wide")
st.title("Automated Insights & Recommendations")

df, _ = get_sales_data()
filtered_df = render_sidebar_filters(df)
if check_empty(filtered_df):
    st.stop()

st.subheader("Key Findings (Computed from Filtered Data)")
for item in generate_insights(filtered_df):
    st.markdown(f"- {item}")

st.divider()
st.subheader("Actionable Recommendations")
st.markdown(
    """
    1. **Cap discretionary discounts at 15%**: High-discount orders (>=20%) erode profit margins substantially without proportional volume gains.
    2. **Replicate West region playbook in South**: Review pricing and product mix in the South region where discounting is highest and revenue trails.
    3. **Prioritize Q4 inventory for star products**: November–December demand spikes sharply; pre-stock top Technology and Chair SKUs by October.
    4. **Target 'At Risk' RFM customers**: Launch a win-back campaign for high-monetary customers whose recency has slipped.
    """
)
