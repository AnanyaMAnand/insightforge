from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.dataset import Dataset
from app.models.analysis import AnalysisRun
from app.models.anomaly import Anomaly, AnomalyContributor
from app.schemas.dataset import DatasetListResponse, DatasetResponse
from app.services.excel_service import ExcelService
from app.analytics.cleaning import clean_dataframe
from app.models.auth import User
from app.services.auth_service import get_optional_user, get_owned_dataset
from app.models.document import Document
from app.models.report_artifact import ReportArtifact

router = APIRouter()


def serialize_dataset(dataset: Dataset) -> dict:
    return {
        "id": dataset.id,
        "filename": dataset.filename,
        "row_count": dataset.row_count,
        "column_count": dataset.column_count,
        "created_at": dataset.created_at,
        "file_available": Path(dataset.stored_path).is_file(),
    }


@router.get("/datasets", response_model=DatasetListResponse)
def list_datasets(
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication required.")
    query = select(Dataset).where(Dataset.owner_id == user.id)
    datasets = db.scalars(query.order_by(Dataset.created_at.desc())).all()
    return {"datasets": [serialize_dataset(dataset) for dataset in datasets]}


@router.get("/datasets/{dataset_id}", response_model=DatasetResponse)
def get_dataset(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    dataset = get_owned_dataset(db, dataset_id, user)
    return serialize_dataset(dataset)


@router.delete("/datasets/{dataset_id}")
def delete_dataset(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    dataset = get_owned_dataset(db, dataset_id, user)

    analysis_ids = [
        run.id
        for run in db.scalars(
            select(AnalysisRun).where(AnalysisRun.dataset_id == dataset_id)
        ).all()
    ]
    anomaly_ids = [
        anomaly.id
        for anomaly in db.scalars(
            select(Anomaly).where(Anomaly.dataset_id == dataset_id)
        ).all()
    ]
    if anomaly_ids:
        db.query(AnomalyContributor).filter(
            AnomalyContributor.anomaly_id.in_(anomaly_ids)
        ).delete(synchronize_session=False)
        db.query(Anomaly).filter(Anomaly.id.in_(anomaly_ids)).delete(
            synchronize_session=False
        )
    if analysis_ids:
        db.query(AnalysisRun).filter(AnalysisRun.id.in_(analysis_ids)).delete(
            synchronize_session=False
        )

    stored_path = Path(dataset.stored_path)
    document_paths = [
        Path(document.stored_path)
        for document in db.scalars(
            select(Document).where(Document.dataset_id == dataset_id)
        ).all()
    ]
    report_paths = [
        Path(report.stored_path)
        for report in db.scalars(
            select(ReportArtifact).where(ReportArtifact.dataset_id == dataset_id)
        ).all()
    ]
    db.delete(dataset)
    db.commit()
    for path in [stored_path, *document_paths, *report_paths]:
        if path.is_file():
            path.unlink()

    return {"status": "deleted", "dataset_id": dataset_id}


@router.get("/datasets/{dataset_id}/history")
def get_history(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    get_owned_dataset(db, dataset_id, user)
    runs = db.scalars(
        select(AnalysisRun)
        .where(AnalysisRun.dataset_id == dataset_id, AnalysisRun.status == "completed")
        .order_by(AnalysisRun.completed_at.desc())
    ).all()
    return {
        "dataset_id": dataset_id,
        "history": [
            {
                "analysis_id": run.id,
                "completed_at": run.completed_at,
                "anomaly_count": run.anomaly_count,
                "anomalies": [
                    {
                        "id": a.id,
                        "metric": a.metric,
                        "period": a.period,
                        "severity": a.severity,
                        "memory_status": a.memory_status,
                        "deviation_percent": a.deviation_percent,
                        "business_impact": a.impact,
                    }
                    for a in db.scalars(select(Anomaly).where(Anomaly.analysis_id == run.id)).all()
                ],
            }
            for run in runs
        ],
    }


@router.get("/datasets/{dataset_id}/status")
def dataset_status(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    get_owned_dataset(db, dataset_id, user)

    analysis = db.scalar(
        select(AnalysisRun)
        .where(AnalysisRun.dataset_id == dataset_id)
        .order_by(AnalysisRun.started_at.desc())
    )

    if analysis is None:
        return {"status": "not_started", "message": "No analysis has been started."}

    messages = {
        "pending": "Preparing analysis...",
        "running": "Scanning the dataset for business signals...",
        "completed": "Analysis completed.",
        "failed": "Analysis could not be completed.",
    }

    return {
        "analysis_id": analysis.id,
        "status": analysis.status,
        "message": messages.get(analysis.status, "Analysis in progress."),
        "completed_at": analysis.completed_at,
        "error": analysis.error_message,
    }


@router.get("/datasets/{dataset_id}/data")
def get_dataset_explorer_data(
    dataset_id: str,
    mode: str = "cleaned",
    page: int = 1,
    limit: int = 50,
    search: str = "",
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    dataset = get_owned_dataset(db, dataset_id, user)

    excel_service = ExcelService()
    path = Path(dataset.stored_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Dataset file missing from server storage.")

    df = excel_service.read_dataframe(path)

    if mode == "cleaned":
        df, _ = clean_dataframe(df)

    if search:
        search_lower = search.lower()
        mask = df.astype(str).apply(lambda row: row.str.lower().str.contains(search_lower, na=False)).any(axis=1)
        df = df[mask]

    total_rows = len(df)
    total_pages = max(1, (total_rows + limit - 1) // limit)

    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    sliced_df = df.iloc[start_idx:end_idx].copy()

    rows = sliced_df.fillna("").to_dict(orient="records")

    columns = [
        {
            "name": str(col),
            "dtype": str(df[col].dtype),
            "missing_count": int(df[col].isna().sum()),
            "distinct_count": int(df[col].nunique()),
        }
        for col in df.columns
    ]

    return {
        "dataset_id": dataset_id,
        "mode": mode,
        "page": page,
        "limit": limit,
        "total_rows": total_rows,
        "total_pages": total_pages,
        "columns": columns,
        "rows": rows,
    }
