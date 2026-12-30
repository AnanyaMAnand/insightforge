from typing import Literal

from pydantic import BaseModel


ReportType = Literal[
    "executive",
    "anomaly",
    "data_quality",
    "full",
]

ReportFormat = Literal[
    "pdf",
    "xlsx",
    "csv",
]


class ReportRequest(BaseModel):

    type: ReportType
    format: ReportFormat


class ReportResponse(BaseModel):

    report_id: str
    filename: str
    download_url: str