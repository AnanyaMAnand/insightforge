from pathlib import Path
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.dataset import Dataset
from app.models.analysis import AnalysisRun
from app.services.excel_service import ExcelService
from app.analytics.cleaning import clean_dataframe
from app.models.auth import User
from app.services.auth_service import get_optional_user, get_owned_dataset

router = APIRouter()
excel_service = ExcelService()


@router.get("/datasets/{dataset_id}/performance")
def performance(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    dataset = get_owned_dataset(db, dataset_id, user)

    path = Path(dataset.stored_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Dataset file missing.")

    # Ingest dataset using multi-format ExcelService
    raw_df = excel_service.read_dataframe(path)
    df, _ = clean_dataframe(raw_df)

    date_columns = [
        column for column in df.columns
        if pd.api.types.is_datetime64_any_dtype(df[column])
        or "date" in str(column).lower()
        or "time" in str(column).lower()
        or "month" in str(column).lower()
        or "quarter" in str(column).lower()
    ]

    numeric_columns = df.select_dtypes(include="number").columns.tolist()

    result = {}

    if not date_columns:
        # Generate row-index sequence if no date column exists
        for column in numeric_columns[:8]:
            values = df[column].dropna().tolist()
            points = [{"period": f"Record {i+1}", "value": float(v)} for i, v in enumerate(values[:30])]
            current = points[-1]["value"] if points else 0.0
            prev = points[-2]["value"] if len(points) > 1 else None
            change = (((current - prev) / abs(prev)) * 100.0) if prev not in (None, 0) else 0.0
            result[str(column)] = {
                "summary": {"current": current, "previous": prev, "change_percent": change},
                "points": points,
            }
        return {"date_column": None, "available": True, "metrics": result}

    date_column = date_columns[0]
    df[date_column] = pd.to_datetime(df[date_column], errors="coerce")
    df = df.dropna(subset=[date_column])

    for column in numeric_columns[:8]:
        grouped = df.groupby(df[date_column].dt.to_period("M"))[column].sum().reset_index()
        grouped[date_column] = grouped[date_column].astype(str)

        points = [
            {"period": str(row[date_column]), "value": float(row[column])}
            for _, row in grouped.iterrows()
        ]

        current = points[-1]["value"] if points else 0.0
        previous = points[-2]["value"] if len(points) > 1 else None
        change = (((current - previous) / abs(previous)) * 100.0) if previous not in (None, 0) else None

        result[str(column)] = {
            "summary": {"current": current, "previous": previous, "change_percent": change},
            "points": points,
        }

    return {"date_column": date_column, "available": True, "metrics": result}