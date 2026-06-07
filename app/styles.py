CUSTOM_CSS = """
<style>
    .main .block-container {
        padding-top: 1.6rem;
        max-width: 1180px;
    }
    div[data-testid="stMetric"] {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 12px;
    }
    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #0f172a !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-size: 1.75rem !important;
        line-height: 1.15 !important;
    }
    .hi-disclaimer {
        border-left: 4px solid #0f766e;
        background: #ecfeff;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        color: #164e63;
    }
    .status-normal { color: #15803d; font-weight: 700; }
    .status-high, .status-low { color: #b91c1c; font-weight: 700; }
    .status-unknown { color: #475569; font-weight: 700; }
</style>
"""
