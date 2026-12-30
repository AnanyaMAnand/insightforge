
from __future__ import annotations

import pandas as pd


def find_primary_date_column(
    df: pd.DataFrame,
) -> str | None:
    datetime_columns = [
        c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])
    ]
    if datetime_columns:
        return datetime_columns[0]
    candidates = [c for c in df.columns if 'date' in str(c).lower()]
    for column in candidates:
        parsed = pd.to_datetime(df[column], errors='coerce')
        if parsed.notna().any():
            return column
    return None


def build_metric_timeseries(
    df: pd.DataFrame,
    metric_column: str,
    date_column: str | None = None,
) -> pd.DataFrame:
    if date_column is None:
        date_column = find_primary_date_column(df)
    if date_column is None or metric_column not in df.columns:
        return pd.DataFrame(columns=['period', 'value'])
    working = df[[date_column, metric_column]].copy()
    working[date_column] = pd.to_datetime(working[date_column], errors='coerce')
    working = working.dropna(subset=[date_column, metric_column])
    if working.empty:
        return pd.DataFrame(columns=['period', 'value'])
    working['period'] = working[date_column].dt.to_period('M').dt.to_timestamp()
    series = (
        working.groupby('period')[metric_column]
        .sum()
        .reset_index()
        .rename(columns={metric_column: 'value'})
    )
    return series


def summarize_timeseries(
    timeseries: pd.DataFrame,
) -> dict:
    if timeseries.empty:
        return {
            'periods': 0,
            'total': 0.0,
            'mean': 0.0,
            'std': 0.0,
        }
    return {
        'periods': int(len(timeseries)),
        'total': float(timeseries['value'].sum()),
        'mean': float(timeseries['value'].mean()),
        'std': float(timeseries['value'].std()),
    }
