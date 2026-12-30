
from __future__ import annotations

import re

import pandas as pd


CURRENCY_HINTS = {
    "revenue",
    "sales",
    "income",
    "profit",
    "cost",
    "price",
    "amount",
    "value",
    "expense",
    "margin",
}

COUNT_HINTS = {
    "quantity",
    "units",
    "orders",
    "customers",
    "transactions",
    "count",
    "volume",
}


def _normalized_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()


def infer_metric_type(
    column: str,
) -> tuple[str, float]:
    normalized = _normalized_name(column)
    tokens = set(normalized.split())
    currency_score = len(tokens & CURRENCY_HINTS)
    count_score = len(tokens & COUNT_HINTS)
    if currency_score:
        return "currency", min(0.55 + currency_score * 0.15, 0.98)
    if count_score:
        return "count", min(0.55 + count_score * 0.15, 0.98)
    return "numeric", 0.45


def discover_metrics(
    df: pd.DataFrame,
    profile: dict,
) -> list[dict]:
    metrics = []
    identifier_columns = set(profile.get("identifier_columns", []))
    for column in profile.get("numeric_columns", []):
        if column in identifier_columns:
            continue
        metric_type, confidence = infer_metric_type(column)
        metrics.append(
            {
                "name": str(column),
                "column": str(column),
                "type": metric_type,
                "aggregation": "sum",
                "confidence": round(confidence, 3),
                "supports_time_series": True if len(df) >= 3 else False,
            }
        )
    return metrics


def discover_dimensions(
    profile: dict,
) -> list[dict]:
    dimensions = []
    for column in profile.get("categorical_columns", []):
        dimensions.append(
            {
                "name": column,
                "column": column,
                "type": "categorical",
                "unique_count": next(
                    (
                        item["unique_count"]
                        for item in profile["columns"]
                        if item["name"] == column
                    ),
                    0,
                ),
            }
        )
    return dimensions
