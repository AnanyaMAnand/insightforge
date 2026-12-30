import pandas as pd
from app.analytics.metric_discovery import discover_metrics


def test_metric_discovery_excludes_identifier_columns():
    frame = pd.DataFrame({"Revenue": [1.0, 2.0], "Order ID": [1001, 1002]})
    profile = {"numeric_columns": ["Revenue", "Order ID"], "identifier_columns": ["Order ID"]}
    metrics = discover_metrics(frame, profile)
    assert [metric["column"] for metric in metrics] == ["Revenue"]
    assert metrics[0]["type"] == "currency"
