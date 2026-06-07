from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.analytics.health_metrics import compare_reports, normal_abnormal_counts
from src.extraction.schemas import ReportRecord


def status_bar(record: ReportRecord) -> go.Figure:
    counts = normal_abnormal_counts(record)
    data = pd.DataFrame(
        {
            "status": ["Normal", "Low", "High", "Unknown"],
            "count": [counts["normal"], counts["low"], counts["high"], counts["unknown"]],
        }
    )
    fig = px.bar(data, x="status", y="count", color="status", color_discrete_sequence=["#1f9d55", "#f59e0b", "#dc2626", "#64748b"])
    fig.update_layout(height=320, margin=dict(l=10, r=10, t=30, b=10), showlegend=False)
    return fig


def health_score_gauge(score: int) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "/100"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#0f766e"},
                "steps": [
                    {"range": [0, 50], "color": "#fee2e2"},
                    {"range": [50, 75], "color": "#fef3c7"},
                    {"range": [75, 100], "color": "#dcfce7"},
                ],
            },
            title={"text": "Health Score"},
        )
    )
    fig.update_layout(height=280, margin=dict(l=10, r=10, t=40, b=10))
    return fig


def trend_chart(records: list[ReportRecord], selected_test: str | None = None) -> go.Figure:
    df = compare_reports(records)
    if df.empty:
        return go.Figure()
    if selected_test:
        df = df[df["test"].str.lower() == selected_test.lower()]
    fig = px.line(df, x="report_id", y="value", color="test", markers=True, title="Historical Trends")
    fig.update_layout(height=360, margin=dict(l=10, r=10, t=50, b=10))
    return fig

