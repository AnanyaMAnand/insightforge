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
            final_names.append(
                f"{name}_{seen[name]}"
            )

    result.columns = final_names

    mapping = dict(
        zip(
            original_names,
            final_names,
        )
    )

    return result, mapping


def detect_date_columns(
    df: pd.DataFrame,
) -> list[str]:
    """Find columns that can reasonably be interpreted as dates."""

    date_columns = []

    for column in df.columns:

        if pd.api.types.is_datetime64_any_dtype(
            df[column]
        ):
            date_columns.append(column)
            continue

        if pd.api.types.is_numeric_dtype(df[column]):
            continue

        sample = df[column].dropna().head(100)

        if sample.empty:
            continue

        parsed = pd.to_datetime(
            sample,
            errors="coerce",
            format="mixed",
        )

        valid_ratio = parsed.notna().mean()

        if valid_ratio >= 0.85:
            date_columns.append(column)

    return date_columns


def convert_date_columns(
    df: pd.DataFrame,
    date_columns: list[str],
) -> tuple[pd.DataFrame, dict]:
    """Convert identified date columns to pandas datetime."""

    result = df.copy()

    conversions = {}

    for column in date_columns:
        before = str(result[column].dtype)

        result[column] = pd.to_datetime(
            result[column],
            errors="coerce",
            format="mixed",
        )

        conversions[column] = {
            "before": before,
            "after": str(result[column].dtype),
            "invalid_count": int(
                result[column].isna().sum()
            ),
        }

    return result, conversions


def normalize_categorical_values(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, int]:
    """Standardize whitespace and obvious textual inconsistencies."""

    result = df.copy()
    operations = 0

    for column in result.columns:

        if not (
            pd.api.types.is_object_dtype(
                result[column]
            )
            or pd.api.types.is_string_dtype(
                result[column]
            )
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

        changed = (
            before.astype("string")
            != result[column]
        ).sum()

        operations += int(changed)

    return result, operations


def clean_dataframe(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, dict]:
    """
    Execute safe, deterministic cleaning operations.
    Returns cleaned dataframe and a data quality report including a detailed cleaning audit log.
    """

    original_rows = len(df)
    cleaning_log = []

    result, column_mapping = normalize_column_names(df)
    modified_cols = [orig for orig, new in column_mapping.items() if orig != new]
    if modified_cols:
        cleaning_log.append({
            "step": "Column Name Standardization",
            "action": f"Cleaned and standardized {len(modified_cols)} column headers",
            "details": f"Trimmed whitespace and formatted headers: {', '.join(modified_cols[:5])}...",
            "impact": "Prevents syntax errors during queries"
        })

    duplicate_count = int(result.duplicated().sum())
    if duplicate_count:
        result = result.drop_duplicates(keep="first").reset_index(drop=True)
        cleaning_log.append({
            "step": "Duplicate Record Removal",
            "action": f"Removed {duplicate_count} exact duplicate rows",
            "details": "Retained first unique instance of matching records",
            "impact": f"Reduced dataset size from {original_rows} to {len(result)} rows"
        })

    date_columns = detect_date_columns(result)
    result, date_operations = convert_date_columns(
        result,
        date_columns,
    )
    if date_columns:
        cleaning_log.append({
            "step": "Date Format Parsing",
            "action": f"Converted {len(date_columns)} columns to ISO Datetime",
            "details": f"Identified date dimensions: {', '.join(date_columns)}",
            "impact": "Enables time-series trend analysis and period comparisons"
        })

    result, categorical_operations = normalize_categorical_values(result)
    if categorical_operations > 0:
        cleaning_log.append({
            "step": "Text & Whitespace Normalization",
            "action": f"Standardized {categorical_operations} text cells",
            "details": "Stripped leading/trailing spaces and unified NULL representations",
            "impact": "Ensures accurate grouping across categories"
        })

    missing_before = int(df.isna().sum().sum())
    missing_after = int(result.isna().sum().sum())
    if missing_after > 0:
        cleaning_log.append({
            "step": "Missing Value Assessment",
            "action": f"Flagged {missing_after} missing values across dataset",
            "details": "Preserved NULL values to prevent artificial statistical distortion",
            "impact": "Maintains raw metric integrity during calculation"
        })

    if not cleaning_log:
        cleaning_log.append({
            "step": "Validation Pass",
            "action": "Dataset verified clean",
            "details": "No duplicate rows or formatting irregularities detected",
            "impact": "Ready for instant analytical execution"
        })

    quality = {
        "original_rows": original_rows,
        "final_rows": len(result),
        "rows_removed": original_rows - len(result),
        "duplicates_removed": duplicate_count,
        "missing_values_before": missing_before,
        "missing_values_after": missing_after,
        "invalid_dates": int(
            sum(
                item["invalid_count"]
                for item in date_operations.values()
            )
        ),
        "categorical_values_normalized": categorical_operations,
        "column_mapping": column_mapping,
        "date_columns": date_columns,
        "cleaning_log": cleaning_log,
        "usable_percent": round(
            (len(result) / max(original_rows, 1)) * 100,
            2,
        ),
    }

    return result, quality