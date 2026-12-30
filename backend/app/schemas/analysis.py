from datetime import datetime

from pydantic import BaseModel


class AnalysisStartResponse(BaseModel):
    analysis_id: str
    status: str


class AnalysisStatusResponse(BaseModel):
    analysis_id: str
    status: str
    message: str | None = None
    completed_at: datetime | None = None


class MetricSummary(BaseModel):
    current: float
    previous: float | None
    change_percent: float | None


class PerformanceMetric(BaseModel):
    summary: MetricSummary
    points: list[dict]


class PerformanceResponse(BaseModel):
    metrics: dict[str, PerformanceMetric]


class QualityOperation(BaseModel):
    name: str
    description: str
    affected_rows: int


class DataQualityResponse(BaseModel):
    quality_score: float
    row_count: int
    column_count: int
    missing_values: int
    duplicate_rows: int
    invalid_dates: int
    type_issues: int
    cleaning_operations: list[
        QualityOperation
    ]