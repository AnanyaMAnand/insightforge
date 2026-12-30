from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.anomaly import (
    Anomaly,
    AnomalyContributor,
)

from app.schemas.anomaly import (
    AnomalyListResponse,
    AnomalyResponse,
    ContributorResponse,
)
from app.models.auth import User
from app.services.auth_service import get_optional_user, get_owned_dataset


router = APIRouter()


def serialize_anomaly(
    anomaly: Anomaly,
    db: Session,
):

    contributors = db.scalars(
        select(
            AnomalyContributor
        ).where(
            AnomalyContributor.anomaly_id
            == anomaly.id
        )
        .order_by(
            AnomalyContributor.contribution.desc()
        )
    ).all()

    return AnomalyResponse(
        id=anomaly.id,
        metric=anomaly.metric,
        period=anomaly.period,
        actual=anomaly.actual,
        expected=anomaly.expected,
        deviation_percent=(
            anomaly.deviation_percent
        ),
        score=anomaly.score,
        confidence=anomaly.confidence,
        severity=anomaly.severity,
        status=anomaly.status,
        impact=anomaly.impact,
        actual_value=anomaly.actual,
        expected_value=anomaly.expected,
        deviation=anomaly.actual - anomaly.expected,
        business_impact=anomaly.impact,
        detection_methods=["statistical", "isolation_forest"] if anomaly.score else ["statistical"],
        memory_status=anomaly.memory_status,
        fingerprint=anomaly.fingerprint or {
            "metric": anomaly.metric,
            "period": anomaly.period,
            "direction": "down" if anomaly.actual < anomaly.expected else "up",
            "severity": anomaly.severity,
            "dimensions": [],
        },
        contributors=[
            ContributorResponse(
                dimension=item.dimension,
                dimension_value=(
                    item.dimension_value
                ),
                contribution=(
                    item.contribution
                ),
                current_value=(
                    item.current_value
                ),
                baseline_value=(
                    item.baseline_value
                ),
                change_percent=item.change_percent,
                rank=item.rank,
            )
            for item in contributors
        ],
    )


@router.get(
    "/datasets/{dataset_id}/anomalies",
    response_model=AnomalyListResponse,
)
def list_anomalies(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    get_owned_dataset(db, dataset_id, user)

    anomalies = db.scalars(
        select(Anomaly)
        .where(
            Anomaly.dataset_id
            == dataset_id
        )
        .order_by(
            Anomaly.created_at.desc()
        )
    ).all()

    serialized = [
        serialize_anomaly(
            item,
            db,
        )
        for item in anomalies
    ]

    return {
        "total": len(serialized),
        "critical": sum(
            item.severity == "critical"
            for item in serialized
        ),
        "high": sum(
            item.severity == "high"
            for item in serialized
        ),
        "medium": sum(
            item.severity == "medium"
            for item in serialized
        ),
        "low": sum(
            item.severity == "low"
            for item in serialized
        ),
        "anomalies": serialized,
    }


@router.get(
    "/datasets/{dataset_id}/anomalies/{anomaly_id}",
    response_model=AnomalyResponse,
)
def get_anomaly(
    dataset_id: str,
    anomaly_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    get_owned_dataset(db, dataset_id, user)

    anomaly = db.scalar(
        select(Anomaly).where(
            Anomaly.id == anomaly_id,
            Anomaly.dataset_id == dataset_id,
        )
    )

    if anomaly is None:
        raise HTTPException(
            status_code=404,
            detail="Anomaly not found.",
        )

    return serialize_anomaly(
        anomaly,
        db,
    )
