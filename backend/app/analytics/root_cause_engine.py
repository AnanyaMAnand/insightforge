from __future__ import annotations

import pandas as pd


def _safe_change(
    current: float,
    baseline: float,
) -> float:

    if baseline == 0:
        if current == 0:
            return 0.0

        return 100.0

    return (
        (current - baseline)
        / abs(baseline)
    ) * 100.0


def rank_root_causes(
    dataframe: pd.DataFrame,
    metric_column: str,
    date_column: str,
    anomaly_period: str,
    dimensions: list[dict],
    actual_value: float,
    expected_value: float,
    max_values_per_dimension: int = 10,
) -> list[dict]:

    if date_column not in dataframe or metric_column not in dataframe:
        return []

    date_values = dataframe[date_column]
    if not pd.api.types.is_datetime64_any_dtype(date_values):
        date_values = pd.to_datetime(date_values, errors="coerce")

    metric_values = dataframe[metric_column]
    if not pd.api.types.is_numeric_dtype(metric_values):
        metric_values = pd.to_numeric(metric_values, errors="coerce")

    valid_rows = date_values.notna() & metric_values.notna()
    if not valid_rows.any():
        return []

    dimension_columns = [
        dimension["column"]
        for dimension in dimensions
        if dimension.get("column") in dataframe.columns
    ]
    working = dataframe.loc[
        valid_rows,
        [date_column, metric_column, *dimension_columns],
    ].copy()
    working[date_column] = date_values.loc[valid_rows]
    working[metric_column] = metric_values.loc[valid_rows]
    working["_month"] = working[date_column].dt.to_period("M")

    anomaly_timestamp = pd.to_datetime(
        anomaly_period,
        errors="coerce",
    )

    if pd.isna(anomaly_timestamp):
        return []

    current_month = anomaly_timestamp.to_period(
        "M"
    )

    current_data = working.loc[working["_month"] == current_month]
    previous_data = working.loc[working["_month"] < current_month]

    if current_data.empty or previous_data.empty:
        return []

    # Use historical observations before anomaly.
    baseline_periods = (
        previous_data["_month"]
        .drop_duplicates()
        .sort_values()
        .tail(3)
    )

    baseline_data = previous_data.loc[previous_data["_month"].isin(baseline_periods)]

    results = []

    for dimension in dimensions:

        dimension_column = dimension.get("column")

        if dimension_column not in current_data.columns:
            continue

        current_dimension_data = current_data.loc[
            current_data[dimension_column].notna(),
            [dimension_column, metric_column],
        ].copy()
        current_dimension_data["_label"] = current_dimension_data[dimension_column].astype(str)
        values = current_dimension_data["_label"].value_counts().head(max_values_per_dimension).index
        current_totals = current_dimension_data.groupby("_label")[metric_column].sum()

        baseline_dimension_data = baseline_data.loc[
            baseline_data[dimension_column].notna(),
            [dimension_column, metric_column],
        ].copy()
        baseline_dimension_data["_label"] = baseline_dimension_data[dimension_column].astype(str)
        baseline_means = baseline_dimension_data.groupby("_label")[metric_column].mean()

        for value in values:
            current_metric = float(current_totals[value])
            baseline_metric = float(baseline_means.get(value, 0.0))

            delta = (
                current_metric
                - baseline_metric
            )

            if baseline_metric == 0:
                change_percent = (
                    100.0
                    if current_metric > 0
                    else 0.0
                )
            else:
                change_percent = _safe_change(
                    current_metric,
                    baseline_metric,
                )

            results.append(
                {
                    "dimension": (
                        dimension_column
                    ),
                    "dimension_value": value,
                    "current_value": current_metric,
                    "baseline_value": baseline_metric,
                    "delta": delta,
                    "change_percent": (
                        change_percent
                    ),
                }
            )

    if not results:
        return []

    # For a downward anomaly, negative contributors
    # are most relevant. For an upward anomaly,
    # positive contributors are most relevant.
    anomaly_direction = (
        "down"
        if actual_value < expected_value
        else "up"
    )

    if anomaly_direction == "down":
        relevant = [
            item
            for item in results
            if item["delta"] < 0
        ]
    else:
        relevant = [
            item
            for item in results
            if item["delta"] > 0
        ]

    if not relevant:
        relevant = results

    relevant.sort(
        key=lambda item: abs(
            item["delta"]
        ),
        reverse=True,
    )

    total_contribution = sum(
        abs(item["delta"])
        for item in relevant
    )

    if total_contribution == 0:
        total_contribution = 1.0

    ranked = []

    for rank, item in enumerate(
        relevant,
        start=1,
    ):

        contribution = (
            abs(item["delta"])
            / total_contribution
        )

        ranked.append(
            {
                **item,
                "contribution": float(
                    contribution
                ),
                "rank": rank,
            }
        )

    return ranked[:30]


def analyze_root_causes(
    dataframe: pd.DataFrame,
    anomaly: dict,
    metrics: list[dict],
) -> list[dict]:
    """Adapter that maps an anomaly dict to rank_root_causes inputs.

    anomaly is expected to contain keys: metric, period, actual, expected
    """
    metric_name = anomaly.get("metric")
    period = anomaly.get("period")
    actual = anomaly.get("actual", 0.0)
    expected = anomaly.get("expected", 0.0)

    # find metric column
    metric_entry = next(
        (m for m in metrics if m.get("name") == metric_name or m.get("column") == metric_name),
        None,
    )

    if metric_entry is None:
        # try by column name
        metric_entry = next(
            (m for m in metrics if m.get("column") in dataframe.columns),
            None,
        )

    if metric_entry is None:
        return []

    metric_column = metric_entry.get("column")

    # detect a date column
    date_cols = [
        c for c in dataframe.columns
        if pd.api.types.is_datetime64_any_dtype(dataframe[c])
    ]

    if not date_cols:
        candidates = [c for c in dataframe.columns if "date" in str(c).lower()]
        for c in candidates:
            try:
                parsed = pd.to_datetime(dataframe[c], errors="coerce")
                if parsed.notna().any():
                    dataframe[c] = parsed
                    date_cols = [c]
                    break
            except Exception:
                continue

    date_column = date_cols[0] if date_cols else None

    # choose dimensions: categorical or small-cardinality columns
    dimensions = []
    for col in dataframe.columns:
        if col in (metric_column, date_column):
            continue
        if pd.api.types.is_numeric_dtype(
            dataframe[col]
        ):
            continue
        if dataframe[col].nunique(dropna=True) <= 200:
            dimensions.append({"column": col})

    try:
        ranked = rank_root_causes(
            dataframe,
            metric_column=metric_column,
            date_column=date_column or "",
            anomaly_period=period,
            dimensions=dimensions,
            actual_value=actual,
            expected_value=expected,
        )
        return ranked
    except Exception:
        return []
