from pathlib import Path
from uuid import uuid4
import pandas as pd
import json
from fastapi import UploadFile
from starlette.concurrency import run_in_threadpool

from app.config import settings

ALLOWED_EXTENSIONS = {
    ".xlsx",
    ".xls",
    ".csv",
    ".tsv",
    ".json",
}


class ExcelService:

    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    def validate(
        self,
        filename: str | None,
    ):
        if not filename:
            raise ValueError("A filename is required.")

        extension = Path(filename).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file extension '{extension}'. "
                "Supported formats are .csv, .xlsx, .xls, .json, and .tsv."
            )

    async def save_upload(
        self,
        file: UploadFile,
    ) -> tuple[str, Path]:

        self.validate(file.filename)

        content = await file.read(
            settings.MAX_UPLOAD_SIZE + 1
        )

        if len(content) > settings.MAX_UPLOAD_SIZE:
            await file.close()
            raise ValueError(
                "The uploaded file exceeds the configured size limit."
            )

        extension = Path(file.filename or "").suffix.lower()
        safe_name = f"{uuid4().hex}{extension}"
        destination = self.upload_dir / safe_name
        await run_in_threadpool(destination.write_bytes, content)
        await file.close()

        return (
            safe_name,
            destination,
        )

    def read_dataframe(
        self,
        path: Path,
    ) -> pd.DataFrame:
        ext = path.suffix.lower()
        if ext in (".xlsx", ".xls"):
            return pd.read_excel(path, engine="openpyxl")
        elif ext == ".csv":
            try:
                return pd.read_csv(path, encoding="utf-8")
            except UnicodeDecodeError:
                return pd.read_csv(path, encoding="latin1")
        elif ext == ".tsv":
            return pd.read_csv(path, sep="\t")
        elif ext == ".json":
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return pd.DataFrame(data)
            elif isinstance(data, dict):
                # Check for standard records key or convert directly
                if "data" in data and isinstance(data["data"], list):
                    return pd.DataFrame(data["data"])
                elif "records" in data and isinstance(data["records"], list):
                    return pd.DataFrame(data["records"])
                else:
                    return pd.DataFrame([data])
            else:
                return pd.DataFrame()
        else:
            raise ValueError(f"Unsupported dataset format: {ext}")

    def profile(
        self,
        df: pd.DataFrame,
    ) -> dict:

        return {
            "row_count": int(len(df)),
            "column_count": int(len(df.columns)),
            "columns": [
                {
                    "name": str(column),
                    "dtype": str(df[column].dtype),
                    "missing": int(df[column].isna().sum()),
                }
                for column in df.columns
            ],
        }