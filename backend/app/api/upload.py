from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    UploadFile,
)
from starlette.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.dataset import Dataset
from app.schemas.dataset import UploadResponse
from app.services.excel_service import (
    ExcelService,
)
from app.models.auth import User
from app.services.auth_service import get_current_user


router = APIRouter()

excel_service = ExcelService()


@router.post(
    "/upload",
    response_model=UploadResponse,
)
async def upload_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):

    try:
        _, path = (
            await excel_service.save_upload(
                file
            )
        )

        df = await run_in_threadpool(
            excel_service.read_dataframe,
            path,
        )

    except ValueError as exc:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except Exception as exc:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=422,
            detail=(
                "The workbook could not be read. "
                f"Reason: {exc}"
            ),
        )

    dataset = Dataset(
        id=str(uuid4()),
        filename=file.filename or "upload.xlsx",
        stored_path=str(path),
        row_count=len(df),
        column_count=len(df.columns),
        owner_id=user.id,
    )

    db.add(dataset)
    db.commit()
    db.refresh(dataset)

    return {
        "dataset": dataset,
        "message": (
            "Workbook uploaded and "
            "validated successfully."
        ),
    }