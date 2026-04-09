from pydantic import BaseModel
from typing import Any


class UploadResponse(BaseModel):
    session_id: str
    filename: str
    rows: int
    columns: int
    column_names: list[str]
    preview: list[dict[str, Any]]


class DatasetInfo(BaseModel):
    name: str
    filename: str
    description: str
    type: str
    rows: int
    columns: int


class PipelineStartRequest(BaseModel):
    session_id: str
    target_column: str | None = None


class PipelineStatusResponse(BaseModel):
    session_id: str
    current_step: str | None
    steps: dict[str, str]


class StepApprovalRequest(BaseModel):
    choices: dict[str, Any]


class StepResultResponse(BaseModel):
    step: str
    status: str
    results: dict[str, Any]
