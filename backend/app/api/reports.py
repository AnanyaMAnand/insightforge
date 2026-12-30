from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.dataset import Dataset
from app.schemas.report import ReportRequest
from app.services.report_service import ReportService
from app.models.auth import User
from app.models.report_artifact import ReportArtifact
from app.services.auth_service import get_current_user, get_owned_dataset
router = APIRouter()

@router.post("/datasets/{dataset_id}/reports")
def create_report(
    dataset_id: str,
    request: ReportRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    dataset = get_owned_dataset(db, dataset_id, user)
    try:
        report_id, path = ReportService(db).generate(
            dataset, request.type, request.format, user.id
        )
    except ValueError as exc: raise HTTPException(422, str(exc))
    return {"report_id": report_id, "filename": Path(path).name, "download_url": f"/api/v1/reports/{report_id}/download?format={request.format}"}

@router.get("/reports/{report_id}/download")
def download_report(
    report_id: str,
    format: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    artifact = db.get(ReportArtifact, report_id)
    if artifact is None or artifact.owner_id != user.id or artifact.format != format:
        raise HTTPException(404, "Report not found.")
    path = Path(artifact.stored_path)
    if not path.exists(): raise HTTPException(404, "Report not found.")
    return FileResponse(path, filename=path.name)
