import uuid
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException

from app.config import settings
from app.models.schemas import DatasetInfo, UploadResponse
from app.models.session import PipelineSession
from app.storage.session_store import save_session

router = APIRouter()

DATASET_META = {
    "titanic.csv": {
        "name": "Titanic",
        "description": "Passenger survival prediction — binary classification with mixed feature types and missing values",
        "type": "Binary Classification",
        "target": "Survived",
        "context": (
            "891 rows, mixed types. Target: Survived (0=627, 1=264, 30% survival).\n"
            "Missing: Age(20%), Cabin(83%). Drop Cabin. Women survived 74% vs men 19%.\n"
            "1st class 63% survived vs 3rd class 24%. Pclass vs Fare r=-0.78."
        ),
    },
    "customer_churn.csv": {
        "name": "Customer Churn",
        "description": "Predict customer churn — binary classification with imbalanced classes",
        "type": "Binary Classification",
        "target": "churn",
        "context": (
            "5,000 rows, mixed types, no missing. Target: churn (No=73%, Yes=27%).\n"
            "Month-to-month contracts churn 42% vs annual 11%. Tenure vs total_charges r=0.79.\n"
            "Key features: tenure, contract_type, monthly_charges. Use class_weight='balanced'."
        ),
    },
    "pharma_drug_performance.csv": {
        "name": "Pharma Drug Performance",
        "description": "Drug revenue, prescriptions, market share across 12 drugs (Opdivo, Keytruda, Eliquis, etc.) — rich EDA with therapy areas, regions, and time series",
        "type": "EDA / Time Series",
        "target": None,
        "context": (
            "500 rows x 16 cols. 12 drugs, 5 regions, 4 therapy areas, quarterly data 2020-2025.\n"
            "No single target — EDA/insights dataset.\n"
            "Key correlations: total_Rx vs new_Rx (r=0.92), revenue vs total_Rx (r=0.79).\n"
            "Keytruda/Opdivo dominate Oncology. US ~60% of revenue. Newer drugs grow faster.\n"
            "Missing: adverse_event_rate (2%), patient_adherence_pct (16%)."
        ),
    },
    "pharma_patient_outcomes.csv": {
        "name": "Pharma Patient Outcomes",
        "description": "Patient adherence, adverse events, physician NPS, and cost across 8 drugs — outcomes-focused pharma analysis",
        "type": "EDA / Outcomes",
        "target": None,
        "context": (
            "500 rows x 15 cols. 8 drugs (Eliquis, Opdivo, Revlimid, Keytruda, Humira, Stelara, Ozempic, Dupixent) "
            "from 6 companies across 5 therapy areas and 5 regions. 2021-2024 quarterly data.\n"
            "Focus: patient outcomes — adherence_pct, adverse_event_rate, physician_nps, cost_per_patient.\n"
            "Missing: adverse_event_rate (2.4%), physician_nps (8%). BMS drugs = largest portfolio."
        ),
    },
}


@router.get("/datasets", response_model=list[DatasetInfo])
async def list_datasets():
    datasets_dir = Path(settings.datasets_dir)
    result = []
    for filename, meta in DATASET_META.items():
        filepath = datasets_dir / filename
        if filepath.exists():
            df = pd.read_csv(filepath)
            result.append(DatasetInfo(
                name=meta["name"],
                filename=filename,
                description=meta["description"],
                type=meta["type"],
                rows=len(df),
                columns=len(df.columns),
            ))
    return result


@router.post("/datasets/{filename}/load", response_model=UploadResponse)
async def load_dataset(filename: str):
    datasets_dir = Path(settings.datasets_dir)
    filepath = datasets_dir / filename

    if not filepath.exists():
        raise HTTPException(404, f"Dataset '{filename}' not found")

    df = pd.read_csv(filepath)
    session_id = str(uuid.uuid4())

    meta = DATASET_META.get(filename, {})

    # Load cached profile if available
    cached_profile = ""
    cache_path = datasets_dir / "cache" / filename.replace(".csv", "_profile.md")
    if cache_path.exists():
        cached_profile = cache_path.read_text(encoding="utf-8")

    session = PipelineSession(
        session_id=session_id,
        filename=filename,
        dataframe=df,
        target_column=meta.get("target"),
        dataset_context=meta.get("context", ""),
        cached_profile=cached_profile,
    )
    save_session(session)

    preview = df.head(10).fillna("").to_dict(orient="records")

    return UploadResponse(
        session_id=session_id,
        filename=filename,
        rows=len(df),
        columns=len(df.columns),
        column_names=list(df.columns),
        preview=preview,
    )
