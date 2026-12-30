from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd



@dataclass
class Detection:
    period: str
    actual: float
    expected: float
    deviation: float
    deviation_percent: float
    score: float
    method: str
    direction: str


def _period_to_string(value) -> str:
    if hasattr(value, "isoformat"):
        return value.isoformat()

    return str(value)


def _safe_percentage(
    actual: float,
    expected: float,
) -> float:
    if expected == 0:
        if actual == 0:
            return 0.0

        return 100.0 if actual > 0 else -100.0

    return (
        (actual - expected)
        / abs(expected)
    ) * 100.0


def modified_z_score(
    timeseries: pd.DataFrame,
    threshold: float = 3.5,
) -> list[Detection]:
    """
    Detect outliers using the modified Z-score.

    Modified Z-score:
        0.6745 * (x - median) / MAD
    """

    if len(timeseries) < 5:
        return []

    values = timeseries["value"].astype(float)
    median = float(values.median())

    mad = float(
        np.median(
            np.abs(values - median)
        )
    )

    if mad == 0:
        return []

    scores = (
        0.6745
        * (values - median)
        / mad
    )

    detections = []

    for index, score in scores.items():

        if abs(float(score)) < threshold:
            continue

        actual = float(values.loc[index])

        expected = median

        deviation = actual - expected

        detections.append(
            Detection(
                period=_period_to_string(
                    timeseries.loc[index, "period"]
                ),
                actual=actual,
                expected=expected,
                deviation=deviation,
                deviation_percent=_safe_percentage(
                    actual,
                    expected,
                ),
                score=abs(float(score)),
                method="modified_z_score",
                direction=(
                    "up"
                    if deviation > 0
                    else "down"
                ),
            )
        )

    return detections


def iqr_detection(
    timeseries: pd.DataFrame,
    multiplier: float = 1.5,
) -> list[Detection]:

    if len(timeseries) < 5:
        return []

    values = timeseries["value"].astype(float)

    q1 = float(values.quantile(0.25))
    q3 = float(values.quantile(0.75))

    iqr = q3 - q1

    if iqr == 0:
        return []

    lower = q1 - multiplier * iqr
    upper = q3 + multiplier * iqr

    median = float(values.median())

    detections = []

    for index, actual_value in values.items():

        actual = float(actual_value)

        if lower <= actual <= upper:
            continue

        expected = median
        deviation = actual - expected

        distance = (
            (actual - upper)
            if actual > upper
            else (lower - actual)
        )

        score = abs(distance) / iqr

        detections.append(
            Detection(
                period=_period_to_string(
                    timeseries.loc[index, "period"]
                ),
                actual=actual,
                expected=expected,
                deviation=deviation,
                deviation_percent=_safe_percentage(
                    actual,
                    expected,
                ),
                score=float(score),
                method="iqr",
                direction=(
                    "up"
                    if deviation > 0
                    else "down"
                ),
            )
        )

    return detections


def rolling_deviation_detection(
    timeseries: pd.DataFrame,
    window: int = 3,
    sigma: float = 2.0,
) -> list[Detection]:

    if len(timeseries) < window + 2:
        return []

    values = timeseries["value"].astype(float)

    rolling_mean = (
        values
        .shift(1)
        .rolling(
            window=window,
            min_periods=window,
        )
        .mean()
    )

    rolling_std = (
        values
        .shift(1)
        .rolling(
            window=window,
            min_periods=window,
        )
        .std()
    )

    detections = []

    for index in values.index:

        expected = rolling_mean.loc[index]
        standard_deviation = rolling_std.loc[index]

        if (
            pd.isna(expected)
            or pd.isna(standard_deviation)
        ):
            continue

        actual = float(values.loc[index])
        expected = float(expected)
        standard_deviation = float(
            standard_deviation
        )

        if standard_deviation == 0:
            continue

        deviation = actual - expected
        z = deviation / standard_deviation

        if abs(z) < sigma:
            continue

        detections.append(
            Detection(
                period=_period_to_string(
                    timeseries.loc[index, "period"]
                ),
                actual=actual,
                expected=expected,
                deviation=deviation,
                deviation_percent=_safe_percentage(
                    actual,
                    expected,
                ),
                score=abs(float(z)),
                method="rolling_deviation",
                direction=(
                    "up"
                    if deviation > 0
                    else "down"
                ),
            )
        )

    return detections


def seasonal_deviation_detection(
    timeseries: pd.DataFrame,
    threshold: float = 2.0,
) -> list[Detection]:

    if len(timeseries) < 12:
        return []

    values = timeseries["value"].astype(float)

    index = pd.to_datetime(
        timeseries["period"],
        errors="coerce",
    )

    if index.isna().all():
        return []

    working = pd.DataFrame(
        {
            "period": index,
            "value": values.to_numpy(),
        }
    )

    working["season"] = (
        working["period"]
        .dt.month
    )

    seasonal_stats = (
        working
        .groupby("season")["value"]
        .agg(
            ["mean", "std", "count"]
        )
    )

    detections = []

    for row_index, row in working.iterrows():

        season = int(row["season"])

        if season not in seasonal_stats.index:
            continue

        expected = float(
            seasonal_stats.loc[
                season,
                "mean",
            ]
        )

        std = float(
            seasonal_stats.loc[
                season,
                "std",
            ]
        )

        count = int(
            seasonal_stats.loc[
                season,
                "count",
            ]
        )

        if count < 2 or std == 0:
            continue

        actual = float(row["value"])

        z = (
            actual - expected
        ) / std

        if abs(z) < threshold:
            continue

        deviation = actual - expected

        detections.append(
            Detection(
                period=_period_to_string(
                    row["period"]
                ),
                actual=actual,
                expected=expected,
                deviation=deviation,
                deviation_percent=_safe_percentage(
                    actual,
                    expected,
                ),
                score=abs(float(z)),
                method="seasonal_deviation",
                direction=(
                    "up"
                    if deviation > 0
                    else "down"
                ),
            )
        )

    return detections


def change_point_detection(
    timeseries: pd.DataFrame,
    threshold: float = 2.5,
) -> list[Detection]:
    """
    Lightweight change-point detector.

    Compares rolling means on both sides of each point.
    """

    if len(timeseries) < 8:
        return []

    values = timeseries["value"].astype(float)

    window = max(
        3,
        min(
            6,
            len(values) // 4,
        ),
    )

    detections = []

    for position in range(
        window,
        len(values) - window,
    ):

        before = values.iloc[
            position - window : position
        ]

        after = values.iloc[
            position : position + window
        ]

        before_mean = float(
            before.mean()
        )

        after_mean = float(
            after.mean()
        )

        pooled_std = float(
            pd.concat(
                [before, after]
            ).std()
        )

        if pooled_std == 0:
            continue

        shift = (
            after_mean - before_mean
        )

        score = abs(shift) / pooled_std

        if score < threshold:
            continue

        actual = float(
            values.iloc[position]
        )

        expected = before_mean

        detections.append(
            Detection(
                period=_period_to_string(
                    timeseries.iloc[
                        position
                    ]["period"]
                ),
                actual=actual,
                expected=expected,
                deviation=actual - expected,
                deviation_percent=_safe_percentage(
                    actual,
                    expected,
                ),
                score=float(score),
                method="change_point",
                direction=(
                    "up"
                    if shift > 0
                    else "down"
                ),
            )
        )

    return detections


def detect_statistical_anomalies(
    timeseries: pd.DataFrame,
) -> list[Detection]:

    detections = []

    detections.extend(
        modified_z_score(timeseries)
    )

    detections.extend(
        iqr_detection(timeseries)
    )

    detections.extend(
        rolling_deviation_detection(
            timeseries
        )
    )

    detections.extend(
        seasonal_deviation_detection(
            timeseries
        )
    )

    detections.extend(
        change_point_detection(
            timeseries
        )
    )

    return detections


def _detection_to_dict(metric_name: str, det: Detection) -> dict:
    return {
        "metric": metric_name,
        "period": det.period,
        "actual": det.actual,
        "expected": det.expected,
        "deviation": det.deviation,
        "deviation_percent": det.deviation_percent,
        "score": det.score,
        "method": det.method,
        "direction": det.direction,
    }


def detect_statistical_anomalies(
    df: pd.DataFrame,
    metrics: list[dict],
) -> list[dict]:
    """
    High-level wrapper: run statistical detectors for each metric.
    """
    results: list[dict] = []

    # Try to find a datetime column
    date_cols = [
        c for c in df.columns
        if pd.api.types.is_datetime64_any_dtype(df[c])
    ]

    if not date_cols:
        # attempt to parse candidates
        candidates = [
            c for c in df.columns
            if "date" in str(c).lower()
        ]
        for c in candidates:
            try:
                parsed = pd.to_datetime(df[c], errors="coerce")
                if parsed.notna().any():
                    df[c] = parsed
                    date_cols = [c]
                    break
            except Exception:
                continue

    date_column = date_cols[0] if date_cols else None

    for metric in metrics:
        col = metric.get("column")
        name = metric.get("name") or col

        if col not in df:
            continue

        # Build a timeseries-like frame
        if date_column and metric.get("supports_time_series", False):
            working = df[[date_column, col]].dropna()
            working = working.copy()
            working[date_column] = pd.to_datetime(working[date_column], errors="coerce")
            working = working.dropna(subset=[date_column])
            if working.empty:
                continue
            # aggregate by period (month)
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
            dets = []
            dets.extend(modified_z_score(series))
            dets.extend(iqr_detection(series))
            dets.extend(rolling_deviation_detection(series))
            dets.extend(seasonal_deviation_detection(series))
            dets.extend(change_point_detection(series))

            for d in dets:
                results.append(_detection_to_dict(name, d))

        except Exception:
            continue

    return results