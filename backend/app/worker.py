from celery import Celery

from app.config import settings
from app.database import SessionLocal
from app.models.analysis import AnalysisRun
from app.models.dataset import Dataset
from app.services.analysis_service import AnalysisService

celery_app = Celery(
    "insightforge",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_reject_on_worker_lost=True,
    broker_connection_retry_on_startup=True,
    result_expires=3600,
    task_soft_time_limit=1500,
    task_time_limit=1560,
)


@celery_app.task(name="insightforge.run_analysis")
def run_analysis(analysis_id: str) -> dict[str, str]:
    db = SessionLocal()
    try:
        analysis = db.get(AnalysisRun, analysis_id)
        if analysis is None:
            raise ValueError(f"Analysis run {analysis_id} does not exist.")
        if analysis.status == "completed":
            return {"analysis_id": analysis_id, "status": "completed"}
        dataset = db.get(Dataset, analysis.dataset_id)
        if dataset is None:
            analysis.status = "failed"
            analysis.error_message = "The source dataset no longer exists."
            db.commit()
            return {"analysis_id": analysis_id, "status": "failed"}
        AnalysisService(db).run_analysis(dataset, analysis)
        return {"analysis_id": analysis_id, "status": analysis.status}
    finally:
        db.close()
