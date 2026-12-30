from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from app.analytics.statistical_anomalies import (
    Detection,
    _period_to_string,
    _safe_percentage,
)


def isolation_forest_detection(
    timeseries: pd.DataFrame,
    contamination: float | str = "auto",
) -> list[Detection]:

    if len(timeseries) < 12:
        return []

    values = (
        timeseries["value"]
        .astype(float)
        .to_numpy()
    )

    if np.allclose(
        values,
        values[0],
    ):
        return []

    features = values.reshape(-1, 1)

    model = IsolationForest(
        n_estimators=200,
        contamination=contamination,
        random_state=42,
    )

    labels = model.fit_predict(
        features
    )

    scores = -model.score_samples(
        features
    )

    expected = float(
        np.median(values)
    )

    detections = []

    for index, label in enumerate(labels):

        if label != -1:
            continue

        actual = float(values[index])

        deviation = (
            actual - expected
        )

        detections.append(
            Detection(
                period=_period_to_string(
                    timeseries.iloc[
                        index
                    ]["period"]
                ),
                actual=actual,
                expected=expected,
                deviation=deviation,
                deviation_percent=_safe_percentage(
                    actual,
                    expected,
                ),
                score=float(scores[index]),
                method="isolation_forest",
                direction=(
                    "up"
                    if deviation > 0
                    else "down"
                ),
            )
        )

    return detections


def detect_ml_anomalies(
    df: pd.DataFrame,
    metrics: list[dict],
) -> list[dict]:
    """Wrapper to run Isolation Forest per metric when appropriate."""
    results: list[dict] = []

    # detect date column if any
    date_cols = [
        c for c in df.columns
        if pd.api.types.is_datetime64_any_dtype(df[c])
    ]

    date_column = date_cols[0] if date_cols else None

    for metric in metrics:
        col = metric.get("column")
        name = metric.get("name") or col

        if col not in df:
            continue

        if date_column and metric.get("supports_time_series", False):
            working = df[[date_column, col]].dropna()
            working = working.copy()
            working[date_column] = pd.to_datetime(working[date_column], errors="coerce")
            working = working.dropna(subset=[date_column])
            if working.empty:
                continue
            working["period"] = working[date_column].dt.to_period("M").dt.to_timestamp()
            series = (
                working.groupby("period")[col]
                .sum()
                .reset_index()
                .rename(columns={col: "value"})
            )
        else:
            series = df[[col]].dropna().reset_index()
            series = series.rename(columns={col: "value", "index": "period"})

        try:
            dets = isolation_forest_detection(series)
            for d in dets:
                results.append({
                    "metric": name,
                    "period": d.period,
                    "actual": d.actual,
                    "expected": d.expected,
                    "deviation": d.deviation,
                    "deviation_percent": d.deviation_percent,
                    "score": d.score,
                    "method": d.method,
                    "direction": d.direction,
                })
        except Exception:
            continue

    return results