"""Auto-generated plain-English insights and actionable recommendations."""

from typing import List

import pandas as pd


def generate_insights(df: pd.DataFrame) -> List[str]:
    """Compute data-driven plain-English insights from the filtered DataFrame."""
    if df.empty:
        return ["No records match the current filter selection."]

    insights: List[str] = []

    # 1. Overall margin & discount impact
    total_rev = df["revenue"].sum()
    total_profit = df["profit"].sum()
    margin = (total_profit / total_rev * 100.0) if total_rev > 0 else 0.0
    insights.append(
        f"Overall revenue is ₹{total_rev:,.0f} with a {margin:.1f}% profit margin (₹{total_profit:,.0f} total profit)."
    )

    # 2. Top & bottom region
    reg_df = df.groupby("region", as_index=False)[["revenue", "profit"]].sum()
    reg_df["margin_pct"] = reg_df["profit"] / reg_df["revenue"].replace(0, pd.NA) * 100.0
    if len(reg_df) >= 2:
        top_reg = reg_df.sort_values("revenue", ascending=False).iloc[0]
        low_reg = reg_df.sort_values("revenue", ascending=True).iloc[0]
        insights.append(
            f"{top_reg['region']} leads all regions with ₹{top_reg['revenue']:,.0f} in revenue "
            f"({top_reg['margin_pct']:.1f}% margin), while {low_reg['region']} trails at ₹{low_reg['revenue']:,.0f} "
            f"({low_reg['margin_pct']:.1f}% margin)."
        )

    # 3. High-discount vs low-discount margin comparison
    high_disc = df[df["discount"] >= 0.20]
    low_disc = df[df["discount"] < 0.20]
    if not high_disc.empty and not low_disc.empty:
        hd_margin = high_disc["profit"].sum() / high_disc["revenue"].sum() * 100.0
        ld_margin = low_disc["profit"].sum() / low_disc["revenue"].sum() * 100.0
        diff = ld_margin - hd_margin
        insights.append(
            f"Orders with >=20% discount average a {hd_margin:.1f}% margin compared to {ld_margin:.1f}% on lower-discount "
            f"orders — a {diff:.1f} percentage-point margin drop."
        )

    # 4. Star product & category
    prod_df = df.groupby("product_name", as_index=False)[["revenue", "profit"]].sum().sort_values("revenue", ascending=False)
    if not prod_df.empty:
        star = prod_df.iloc[0]
        share = (star["revenue"] / total_rev * 100.0) if total_rev > 0 else 0.0
        insights.append(
            f"Top product '{star['product_name']}' generated ₹{star['revenue']:,.0f} ({share:.1f}% of filtered revenue)."
        )

    # 5. Seasonality peak month
    month_df = df.groupby("month_name", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    if not month_df.empty:
        peak_m = month_df.iloc[0]
        insights.append(
            f"Peak sales month in the selected range is {peak_m['month_name']} (₹{peak_m['revenue']:,.0f})."
        )

    return insights
