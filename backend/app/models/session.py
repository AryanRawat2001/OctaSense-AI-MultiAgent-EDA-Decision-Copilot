import asyncio
from dataclasses import dataclass, field
from typing import Any

import pandas as pd


PIPELINE_STEPS = [
    # --- EDA Layer: "What is happening?" ---
    "data_profiler",
    "eda",
    "insights",
    "anomaly_detection",
    # --- Decision Copilot Layer: "What should we do?" ---
    "feature_engineer",
    "model_recommender",
    "business_interpreter",
    # --- Report ---
    "reporter",
]

STEP_LABELS = {
    "data_profiler": "Data Profiler",
    "eda": "Exploratory Data Analysis",
    "insights": "Key Insights",
    "anomaly_detection": "Anomaly Detection",
    "feature_engineer": "Feature Engineering",
    "model_recommender": "Model Recommendations",
    "business_interpreter": "Decision Copilot",
    "reporter": "Final Report",
}

INTERVENTION_STEPS: set[str] = set()  # All agents auto-run


@dataclass
class PipelineSession:
    session_id: str
    filename: str
    dataframe: pd.DataFrame
    current_step: str | None = None
    step_status: dict[str, str] = field(default_factory=lambda: {
        step: "pending" for step in PIPELINE_STEPS
    })
    step_results: dict[str, dict[str, Any]] = field(default_factory=dict)
    user_choices: dict[str, dict[str, Any]] = field(default_factory=dict)
    target_column: str | None = None
    dataset_context: str = ""  # Pre-loaded domain context for sample datasets
    cached_profile: str = ""  # Pre-computed profiler output for sample datasets
    approval_events: dict[str, asyncio.Event] = field(default_factory=dict)
