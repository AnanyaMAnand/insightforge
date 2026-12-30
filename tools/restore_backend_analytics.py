from pathlib import Path
import textwrap

base = Path('backend/app/analytics')
files = {
    'anomaly_fingerprint.py': textwrap.dedent('''
        from __future__ import annotations

        def build_fingerprint(
            anomaly: dict,
            contributors: list[dict],
        ) -> dict:
            return {
                "metric": anomaly.get("metric"),
                "period": anomaly.get("period"),
                "deviation_percent": anomaly.get("deviation_percent"),
                "severity": anomaly.get("severity"),
                "confidence": anomaly.get("confidence"),
                "contributors": [
                    {
                        "dimension": item.get("dimension"),
                        "dimension_value": item.get("dimension_value"),
                        "contribution": item.get("contribution"),
                    }
                    for item in contributors[:10]
                ],
            }
    '''),
    'cleaning.py': textwrap.dedent('''
        from __future__ import annotations

        import pandas as pd


        def normalize_column_names(
            df: pd.DataFrame,
        ) -> tuple[pd.DataFrame, dict]:
            """
            Normalize column names without losing their original meaning.
            """

            result = df.copy()
            original_names = list(result.columns)
            normalized = []

            for column in result.columns:
                name = str(column).strip()
                name = " ".join(name.split())
                normalized.append(name)

            seen: dict[str, int] = {}
            final_names = []

            for name in normalized:
                if name not in seen:
                    seen[name] = 0
                    final_names.append(name)
                else:
                    seen[name] += 1
                    final_names.append(f"{name}_{seen[name]}")

            result.columns = final_names
            mapping = dict(zip(original_names, final_names))
            return result, mapping


        def detect_date_columns(
            df: pd.DataFrame,
        ) -> list[str]:
            date_columns = []
            for column in df.columns:
                if pd.api.types.is_datetime64_any_dtype(df[column]):
                    date_columns.append(column)
                    continue
                if pd.api.types.is_numeric_dtype(df[column]):
                    continue
                sample = df[column].dropna().head(100)
                if sample.empty:
                    continue
                parsed = pd.to_datetime(sample, errors="coerce", format="mixed")
                valid_ratio = parsed.notna().mean()
                if valid_ratio >= 0.85:
                    date_columns.append(column)
            return date_columns


        def convert_date_columns(
            df: pd.DataFrame,
            date_columns: list[str],
        ) -> tuple[pd.DataFrame, dict]:
            result = df.copy()
            conversions = {}
            for column in date_columns:
                before = str(result[column].dtype)
                result[column] = pd.to_datetime(result[column], errors="coerce", format="mixed")
                conversions[column] = {
                    "before": before,
                    "after": str(result[column].dtype),
                    "invalid_count": int(result[column].isna().sum()),
                }
            return result, conversions


        def normalize_categorical_values(
            df: pd.DataFrame,
        ) -> tuple[pd.DataFrame, int]:
            result = df.copy()
            operations = 0
            for column in result.columns:
                if not (
                    pd.api.types.is_object_dtype(result[column])
                    or pd.api.types.is_string_dtype(result[column])
                ):
                    continue
                before = result[column].copy()
                result[column] = (
                    result[column]
                    .astype("string")
                    .str.strip()
                    .replace(
                        {
                            "": pd.NA,
                            "nan": pd.NA,
                            "None": pd.NA,
                            "NULL": pd.NA,
                            "null": pd.NA,
                        }
                    )
                )
                changed = (before.astype("string") != result[column]).sum()
                operations += int(changed)
            return result, operations


        def clean_dataframe(
            df: pd.DataFrame,
        ) -> tuple[pd.DataFrame, dict]:
            original_rows = len(df)
            result, column_mapping = normalize_column_names(df)
            duplicate_count = int(result.duplicated().sum())
            if duplicate_count:
                result = result.drop_duplicates(keep="first").reset_index(drop=True)
            date_columns = detect_date_columns(result)
            result, date_operations = convert_date_columns(result, date_columns)
            result, categorical_operations = normalize_categorical_values(result)
            missing_before = int(df.isna().sum().sum())
            missing_after = int(result.isna().sum().sum())
            quality = {
                "original_rows": original_rows,
                "final_rows": len(result),
                "rows_removed": original_rows - len(result),
                "duplicates_removed": duplicate_count,
                "missing_values_before": missing_before,
                "missing_values_after": missing_after,
                "invalid_dates": int(sum(item["invalid_count"] for item in date_operations.values())),
                "categorical_values_normalized": categorical_operations,
                "column_mapping": column_mapping,
                "date_columns": date_columns,
                "usable_percent": round((len(result) / max(original_rows, 1)) * 100, 2),
            }
            return result, quality
    '''),
    'impact_engine.py': textwrap.dedent('''
        from __future__ import annotations


        def calculate_business_impact(
            actual: float,
            expected: float,
        ) -> dict:
            deviation = actual - expected
            absolute_impact = abs(deviation)
            if deviation < 0:
                direction = "loss"
            elif deviation > 0:
                direction = "gain"
            else:
                direction = "neutral"
            return {
                "absolute_impact": float(absolute_impact),
                "signed_impact": float(deviation),
                "direction": direction,
                "actual": float(actual),
                "expected": float(expected),
            }
    '''),
    'metric_discovery.py': textwrap.dedent('''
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
    '''),
    'profiling.py': textwrap.dedent('''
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
    '''),
    'time_series.py': textwrap.dedent('''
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
    '''),
    'up_down_matrix.py': textwrap.dedent('''
        from __future__ import annotations

        import pandas as pd


        def build_up_down_matrix(
            dataframe: pd.DataFrame,
            dimensions: list[dict],
            metrics: list[dict],
            date_column: str | None,
        ) -> list[dict]:
            if not date_column or len(dataframe) < 2:
                return []
            working = dataframe.copy()
            working[date_column] = pd.to_datetime(working[date_column], errors='coerce')
            working = working.dropna(subset=[date_column])
            if working.empty:
                return []
            latest_month = working[date_column].max().to_period('M')
            previous_month = latest_month - 1
            current_data = working[working[date_column].dt.to_period('M') == latest_month]
            previous_data = working[working[date_column].dt.to_period('M') == previous_month]
            if current_data.empty or previous_data.empty:
                return []
            results = []
            for dimension in dimensions[:8]:
                dimension_column = dimension['column']
                if dimension_column not in current_data:
                    continue
                groups = current_data[dimension_column].dropna().astype(str).unique()
                for dimension_value in groups[:50]:
                    current_subset = current_data[current_data[dimension_column].astype(str) == dimension_value]
                    previous_subset = previous_data[previous_data[dimension_column].astype(str) == dimension_value]
                    for metric in metrics[:8]:
                        metric_column = metric['column']
                        if metric_column not in current_subset:
                            continue
                        current_value = float(pd.to_numeric(current_subset[metric_column], errors='coerce').sum())
                        previous_value = float(pd.to_numeric(previous_subset[metric_column], errors='coerce').sum())
                        if previous_value == 0:
                            change = None if current_value == 0 else 100.0
                        else:
                            change = ((current_value - previous_value) / abs(previous_value)) * 100
                        if change is None:
                            status = 'flat'
                            arrow = '→'
                        elif change > 0.5:
                            status = 'up'
                            arrow = '↑'
                        elif change < -0.5:
                            status = 'down'
                            arrow = '↓'
                        else:
                            status = 'flat'
                            arrow = '→'
                        results.append(
                            {
                                'dimension': dimension_column,
                                'value': dimension_value,
                                'metric': metric_column,
                                'current': current_value,
                                'previous': previous_value,
                                'change_percent': round(change, 2) if change is not None else None,
                                'status': status,
                                'arrow': arrow,
                            }
                        )
            results.sort(key=lambda item: abs(item['change_percent'] or 0), reverse=True)
            return results[:100]
    '''),
    '__init__.py': textwrap.dedent('''
        from app.analytics.anomaly_fingerprint import (
            build_anomaly_fingerprint,
        )
        from app.analytics.cleaning import clean_dataframe
        from app.analytics.impact_engine import (
            calculate_business_impact,
        )
        from app.analytics.metric_discovery import (
            discover_dimensions,
            discover_metrics,
        )
        from app.analytics.profiling import profile_dataframe
        from app.analytics.root_cause_engine import (
            rank_root_causes,
        )
        from app.analytics.statistical_anomalies import (
            detect_statistical_anomalies,
        )
        from app.analytics.time_series import (
            build_metric_timeseries,
            find_primary_date_column,
            summarize_timeseries,
        )
        from app.analytics.up_down_matrix import (
            build_up_down_matrix,
        )

        __all__ = [
            "clean_dataframe",
            "profile_dataframe",
            "discover_metrics",
            "discover_dimensions",
            "build_metric_timeseries",
            "find_primary_date_column",
            "summarize_timeseries",
            "detect_statistical_anomalies",
            "calculate_business_impact",
            "rank_root_causes",
            "build_anomaly_fingerprint",
            "build_up_down_matrix",
        ]
    '''),
}
base.mkdir(parents=True, exist_ok=True)
for name, content in files.items():
    path = base / name
    path.write_text(content, encoding='utf-8')
    print(f'Wrote {path} ({path.stat().st_size} bytes)')
