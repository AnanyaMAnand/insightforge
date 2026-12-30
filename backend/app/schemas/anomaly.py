from pydantic import BaseModel


class ContributorResponse(BaseModel):
    dimension: str
    dimension_value: str
    contribution: float
    current_value: float | None = None
    baseline_value: float | None = None
    change_percent: float | None = None
    rank: int | None = None


class AnomalyResponse(BaseModel):

    id: str
    metric: str
    period: str | None
    actual: float
    expected: float
    deviation_percent: float
    score: float
    confidence: float
    severity: str
    status: str
    impact: float
    actual_value: float
    expected_value: float
    deviation: float
    business_impact: float
    detection_methods: list[str] = []
    memory_status: str = "new"
    fingerprint: dict = {}
    contributors: list[
        ContributorResponse
    ] = []


class AnomalyListResponse(BaseModel):

    total: int
    critical: int
    high: int
    medium: int
    low: int

    anomalies: list[
        AnomalyResponse
    ]


class EvidenceResponse(BaseModel):
    label: str
    description: str


class RootCauseDimension(BaseModel):
    dimension: str
    description: str
    values: list[
        ContributorResponse
    ]


class RootCauseResponse(BaseModel):

    metric: str
    period: str | None
    deviation_percent: float
    contributors: list[
        ContributorResponse
    ]
    dimensions: list[
        RootCauseDimension
    ]
    evidence: list[
        EvidenceResponse
    ]
