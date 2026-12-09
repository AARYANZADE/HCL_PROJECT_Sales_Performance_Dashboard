"""Reusable Plotly chart builders with a consistent colour-blind friendly palette."""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from config import CHART_COLORS, PALETTE


def _apply_layout(fig: go.Figure, title: str, height: int = 400) -> go.Figure:
    fig.update_layout(
        title=title,
        height=height,
        template="plotly_white",
        margin=dict(l=30, r=20, t=50, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def revenue_profit_trend(df: pd.DataFrame) -> go.Figure:
    monthly = df.groupby("month", as_index=False)[["revenue", "profit"]].sum().sort_values("month")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly["month"], y=monthly["revenue"], name="Revenue",
        mode="lines+markers", line=dict(color=PALETTE["blue"], width=2.5),
    ))
    fig.add_trace(go.Scatter(
        x=monthly["month"], y=monthly["profit"], name="Profit",
        mode="lines+markers", line=dict(color=PALETTE["green"], width=2.5),
    ))
    return _apply_layout(fig, "Monthly Revenue & Profit Trend")


def target_gauge(attainment_pct: float) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=attainment_pct,
        delta={"reference": 100, "suffix": "%"},
        number={"suffix": "%"},
        title={"text": "Target Attainment"},
        gauge={
            "axis": {"range": [0, max(130, attainment_pct + 10)]},
            "bar": {"color": PALETTE["blue"]},
            "steps": [
                {"range": [0, 80], "color": "#FEE2E2"},
                {"range": [80, 100], "color": "#FEF3C7"},
                {"range": [100, 150], "color": "#D1FAE5"},
            ],
            "threshold": {"line": {"color": PALETTE["vermillion"], "width": 3}, "thickness": 0.8, "value": 100},
        },
    ))
    fig.update_layout(height=340, margin=dict(l=20, r=20, t=50, b=20))
    return fig


def bar_chart(df: pd.DataFrame, x: str, y: str, title: str, color: str = None, horizontal: bool = False) -> go.Figure:
    fig = px.bar(
        df,
        x=y if horizontal else x,
        y=x if horizontal else y,
        color=color,
        orientation="h" if horizontal else "v",
        color_discrete_sequence=CHART_COLORS,
    )
    return _apply_layout(fig, title)
