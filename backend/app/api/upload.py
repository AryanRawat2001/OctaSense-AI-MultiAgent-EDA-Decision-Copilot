import uuid
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.config import settings
from app.models.schemas import UploadResponse
from app.models.session import PipelineSession
from app.storage.session_store import save_session

router = APIRouter()


def _read_file(file_path: Path) -> pd.DataFrame:
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(file_path)
    elif suffix in (".xlsx", ".xls"):
        return pd.read_excel(file_path)
    else:
        raise HTTPException(400, f"Unsupported file type: {suffix}")


@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, "No filename provided")

    session_id = str(uuid.uuid4())
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_path = upload_dir / f"{session_id}_{file.filename}"
    content = await file.read()

    if len(content) > settings.max_upload_size_mb * 1024 * 1024:
        raise HTTPException(413, f"File too large. Max {settings.max_upload_size_mb}MB")

    file_path.write_bytes(content)

    try:
        df = _read_file(file_path)
    except Exception as e:
        file_path.unlink(missing_ok=True)
        raise HTTPException(400, f"Could not read file: {e}")

    session = PipelineSession(
        session_id=session_id,
        filename=file.filename,
        dataframe=df,
    )
    save_session(session)

    preview = df.head(10).fillna("").to_dict(orient="records")

    return UploadResponse(
        session_id=session_id,
        filename=file.filename,
        rows=len(df),
        columns=len(df.columns),
        column_names=list(df.columns),
        preview=preview,
    )
