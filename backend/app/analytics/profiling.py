
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def _json_safe(value: Any) -> Any:
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if pd.isna(value):
        return None
    return value


def detect_column_type(series: pd.Series) -> str:
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    unique_ratio = series.nunique(dropna=True) / max(len(series), 1)
    if unique_ratio > 0.95:
        return "identifier"
    return "categorical"


def profile_dataframe(df: pd.DataFrame) -> dict:
    columns = []
    for column in df.columns:
        series = df[column]
        column_type = detect_column_type(series)
        non_null = int(series.notna().sum())
        missing = int(series.isna().sum())
        profile = {
            "name": str(column),
            "type": column_type,
            "dtype": str(series.dtype),
            "row_count": len(series),
            "non_null_count": non_null,
            "missing_count": missing,
            "missing_percent": round((missing / max(len(series), 1)) * 100, 4),
            "unique_count": int(series.nunique(dropna=True)),
        }
        if column_type == "numeric":
            numeric = pd.to_numeric(series, errors="coerce")
            profile.update(
                {
                    "min": _json_safe(numeric.min()),
                    "max": _json_safe(numeric.max()),
                    "mean": _json_safe(numeric.mean()),
                    "median": _json_safe(numeric.median()),
                    "std": _json_safe(numeric.std()),
                    "zero_count": int((numeric == 0).sum()),
                    "negative_count": int((numeric < 0).sum()),
                }
            )
        elif column_type == "categorical":
            top_values = series.astype("string").value_counts(dropna=True).head(10)
            profile["top_values"] = [
                {"value": str(index), "count": int(count)}
                for index, count in top_values.items()
            ]
        elif column_type == "datetime":
            parsed = pd.to_datetime(series, errors="coerce")
            profile.update(
                {
                    "min": parsed.min().isoformat() if parsed.notna().any() else None,
                    "max": parsed.max().isoformat() if parsed.notna().any() else None,
                }
            )
        columns.append(profile)
    duplicate_rows = int(df.duplicated().sum())
    datetime_columns = [item["name"] for item in columns if item["type"] == "datetime"]
    numeric_columns = [item["name"] for item in columns if item["type"] == "numeric"]
    categorical_columns = [item["name"] for item in columns if item["type"] == "categorical"]
    identifier_columns = [item["name"] for item in columns if item["type"] == "identifier"]
    return {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "duplicate_rows": duplicate_rows,
        "columns": columns,
        "datetime_columns": datetime_columns,
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "identifier_columns": identifier_columns,
    }
