from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.analysis import AnalysisRun
from app.models.anomaly import Anomaly, AnomalyContributor
from app.models.dataset import Dataset
from app.services.analysis_service import AnalysisService
from app.models.auth import User
from app.services.auth_service import get_optional_user, get_owned_dataset
from app.config import settings

router = APIRouter()


@router.post("/datasets/{dataset_id}/analyze")
def analyze(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    dataset = get_owned_dataset(db, dataset_id, user)
    service = AnalysisService(db)
    analysis = service.create_analysis(dataset)
    if settings.ASYNC_ANALYSIS:
        try:
            from app.worker import run_analysis

            run_analysis.delay(analysis.id)
        except Exception as exc:
            analysis.status = dataset.status = "failed"
            analysis.error_message = "Analysis could not be queued. Please retry."
            db.commit()
            raise HTTPException(
                status_code=503,
                detail="Analysis queue is unavailable.",
            ) from exc
        return {"analysis_id": analysis.id, "status": analysis.status}
    try:
        service.run_analysis(dataset, analysis)
    except Exception as exc:
        raise HTTPException(422, f"Analysis could not be completed: {exc}")
    return {"analysis_id": analysis.id, "status": analysis.status}


@router.get("/datasets/{dataset_id}/status")
def status(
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
    if not analysis:
        return {"status": "not_started", "message": "No analysis has been started."}
    return {
        "analysis_id": analysis.id,
        "status": analysis.status,
        "message": "Analysis completed." if analysis.status == "completed" else "Analysis in progress.",
        "completed_at": analysis.completed_at,
        "error": analysis.error_message,
    }


@router.get("/datasets/{dataset_id}/overview")
def overview(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    dataset = get_owned_dataset(db, dataset_id, user)
    analysis = db.scalar(
        select(AnalysisRun)
        .where(AnalysisRun.dataset_id == dataset_id, AnalysisRun.status == "completed")
        .order_by(AnalysisRun.completed_at.desc())
    )
    if not analysis:
        return {"status": "not_analyzed", "message": "Run an analysis before opening the business overview."}

    count = db.scalar(select(func.count(Anomaly.id)).where(Anomaly.analysis_id == analysis.id)) or 0
    critical = db.scalar(select(func.count(Anomaly.id)).where(Anomaly.analysis_id == analysis.id, Anomaly.severity == "critical")) or 0
    severity_counts = {
        severity: db.scalar(select(func.count(Anomaly.id)).where(Anomaly.analysis_id == analysis.id, Anomaly.severity == severity)) or 0
        for severity in ("critical", "high", "medium", "low")
    }

    stored_performance = (analysis.performance_json or {}).get("metrics", {})
    performance_metrics = {}
    kpis = []
    for metric, item in stored_performance.items():
        points = item.get("points", [])
        values = [point.get("value", 0) for point in points]
        summary = item.get("summary", {})
        normalized_summary = {
            "current": summary.get("current", 0),
            "previous": summary.get("previous"),
            "change_percent": summary.get("change_percent"),
            "minimum": min(values) if values else 0,
            "maximum": max(values) if values else 0,
            "mean": sum(values) / len(values) if values else 0,
        }
        performance_metrics[metric] = {"summary": normalized_summary, "timeseries": points}
        kpis.append({"metric": metric, **{key: normalized_summary[key] for key in ("current", "previous", "change_percent")}})

    health_score = max(0, 100 - critical * 18 - severity_counts["high"] * 10 - severity_counts["medium"] * 3)
    health_label = "Healthy" if health_score >= 75 else "Watch" if health_score >= 50 else "At risk"
    analysis_context = analysis.metrics_json or {}

    return {
        "dataset": {"id": dataset.id, "name": dataset.filename, "filename": dataset.filename, "rows": dataset.row_count, "columns": dataset.column_count},
        "analysis": {"id": analysis.id, "completed_at": analysis.completed_at},
        "health": {"score": health_score, "label": health_label, "anomaly_count": count, "critical_count": critical},
        "kpis": kpis[:8],
        "kpi_summaries": analysis_context.get("kpi_summaries", {}),
        "performance": {"date_column": next(iter((analysis_context.get("profile") or {}).get("datetime_columns", [])), None), "available": bool(performance_metrics), "metrics": performance_metrics},
        "anomalies": {"total": count, **severity_counts},
        "up_down_matrix": analysis_context.get("up_down_matrix", []),
        "quality": analysis_context.get("quality", {}),
        "insights": analysis_context.get("insights", []),
        "agent_activity_log": analysis_context.get("agent_activity_log", []),
        "summary": analysis.summary,
        "recommendations": analysis_context.get("recommendations", []),
    }


@router.get("/datasets/{dataset_id}/data-quality")
def data_quality(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    dataset = get_owned_dataset(db, dataset_id, user)
    analysis = db.scalar(
        select(AnalysisRun)
        .where(AnalysisRun.dataset_id == dataset_id, AnalysisRun.status == "completed")
        .order_by(AnalysisRun.completed_at.desc())
    )

    quality = (analysis.metrics_json or {}).get("quality", {}) if analysis else (dataset.quality_json or {})
    usable_pct = quality.get("usable_percent", 100)
    score = min(100, max(0, int(usable_pct - quality.get("missing_values_after", 0) * 0.5 - quality.get("duplicates_removed", 0))))

    return {
        "row_count": quality.get("final_rows", dataset.row_count or 0),
        "column_count": dataset.column_count or 0,
        "quality_score": score,
        "missing_values": quality.get("missing_values_after", 0),
        "duplicate_rows": quality.get("duplicates_removed", 0),
        "invalid_dates": quality.get("invalid_dates", 0),
        "type_issues": 0,
        "cleaning_operations": quality.get("cleaning_log", []),
        "cleaning_log": quality.get("cleaning_log", []),
    }


@router.get("/datasets/{dataset_id}/root-causes")
def root_causes(
    dataset_id: str,
    anomaly_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    get_owned_dataset(db, dataset_id, user)
    anomaly = db.scalar(select(Anomaly).where(Anomaly.id == anomaly_id, Anomaly.dataset_id == dataset_id))
    if not anomaly:
        raise HTTPException(404, "Anomaly not found.")
    rows = db.scalars(
        select(AnomalyContributor)
        .where(AnomalyContributor.anomaly_id == anomaly.id)
        .order_by(AnomalyContributor.contribution.desc())
    ).all()

    contributors = [
        {
            "dimension": x.dimension,
            "dimension_value": x.dimension_value,
            "contribution": x.contribution,
            "current_value": x.current_value,
            "baseline_value": x.baseline_value,
        }
        for x in rows
    ]

    dimension_groups = {}
    for contributor in contributors:
        dimension_groups.setdefault(contributor["dimension"], []).append(contributor)

    dimensions = [
        {"dimension": name, "description": f"Measured contribution by {name}.", "values": values}
        for name, values in dimension_groups.items()
    ]

    return {
        "metric": anomaly.metric,
        "period": anomaly.period,
        "deviation_percent": anomaly.deviation_percent,
        "contributors": contributors,
        "dimensions": dimensions,
        "evidence": [
            {"label": f"{x.dimension}: {x.dimension_value}", "description": f"Contributed {x.contribution * 100:.1f}% of the calculated deviation."}
            for x in rows[:5]
        ],
    }
