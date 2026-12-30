from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DatasetResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: str
    filename: str
    row_count: int
    column_count: int
    created_at: datetime
    file_available: bool = True


class DatasetListResponse(BaseModel):

    datasets: list[DatasetResponse]


class UploadResponse(BaseModel):

    dataset: DatasetResponse
    message: str