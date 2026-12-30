from uuid import UUID

from pydantic import BaseModel


class RecommendationResponse(BaseModel):
    id: UUID
    anomaly_id: UUID
    recommendation: str
    priority: str
    rationale: str