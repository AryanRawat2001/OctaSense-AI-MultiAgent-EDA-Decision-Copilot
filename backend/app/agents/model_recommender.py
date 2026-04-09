"""ModelRecommenderAgent — recommends models with reasoning and starter code (no training)."""

import json
from typing import Any, Callable

import pandas as pd
import numpy as np

from app.agents.base import BaseAgent
from app.config import settings


class ModelRecommenderAgent(BaseAgent):

    @property
    def model(self) -> str:
        return settings.claude_model_quality

    @property
    def name(self) -> str:
        return "model_recommender"

    @property
    def system_prompt(self) -> str:
        return (
            "You are a Model Selection specialist. Recommend 3 models (not more).\n\n"
            "Max 3 tool calls (analyze_target + assess_dataset_size + check_feature_types), "
            "then call recommend_models.\n\n"
            "Each model: short reasoning (1-2 sentences), concise Python code. "
            "The report will have comprehensive code — keep it brief here."
        )

    def get_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "analyze_target",
                "description": "Analyze the target column — type, distribution, unique values, problem type.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "target_column": {"type": "string", "description": "Name of the target column."},
                    },
                    "required": ["target_column"],
                },
            },
            {
                "name": "check_class_balance",
                "description": "Check class distribution and imbalance ratio for classification targets.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "target_column": {"type": "string", "description": "Name of the target column."},
                    },
                    "required": ["target_column"],
                },
            },
            {
                "name": "assess_dataset_size",
                "description": "Get dataset dimensions, rows-to-features ratio, memory usage.",
                "input_schema": {"type": "object", "properties": {}},
            },
            {
                "name": "check_feature_types",
                "description": "Count numeric, categorical, boolean, and missing columns.",
                "input_schema": {"type": "object", "properties": {}},
            },
            {
                "name": "recommend_models",
                "description": (
                    "Store final model recommendations with reasoning and code. "
                    "Each recommendation should include: model_name, model_id, reasoning, "
                    "python_code (complete sklearn snippet), and expected_performance."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "problem_type": {
                            "type": "string",
                            "enum": ["classification", "regression"],
                        },
                        "target_column": {"type": "string"},
                        "recommendations": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "rank": {"type": "integer"},
                                    "model_name": {"type": "string", "description": "Display name like 'Random Forest'"},
                                    "model_id": {"type": "string", "description": "sklearn class like 'RandomForestClassifier'"},
                                    "reasoning": {"type": "string", "description": "Why this model fits this dataset"},
                                    "python_code": {"type": "string", "description": "Complete Python code to train and evaluate"},
                                    "expected_performance": {"type": "string", "description": "Expected accuracy/R2 range"},
                                    "caveats": {"type": "string", "description": "When this model might underperform"},
                                },
                                "required": ["rank", "model_name", "model_id", "reasoning", "python_code"],
                            },
                        },
                        "evaluation_code": {
                            "type": "string",
                            "description": "Python code to compare all recommended models side-by-side",
                        },
                    },
                    "required": ["problem_type", "target_column", "recommendations"],
                },
            },
        ]

    def get_tool_handlers(self) -> dict[str, Callable]:
        return {
            "analyze_target": self._analyze_target,
            "check_class_balance": self._check_class_balance,
            "assess_dataset_size": self._assess_dataset_size,
            "check_feature_types": self._check_feature_types,
            "recommend_models": self._recommend_models,
        }

    # ------------------------------------------------------------------
    # Inline tool handlers
    # ------------------------------------------------------------------

    async def _analyze_target(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            target = input_data["target_column"]
            df = context["dataframe"]
            if target not in df.columns:
                return f"Error: column '{target}' not found."

            col = df[target]
            dtype = str(col.dtype)
            n_unique = int(col.nunique())

            if dtype in ("object", "category", "bool") or n_unique <= 20:
                problem_hint = "classification"
                distribution = {str(k): int(v) for k, v in col.value_counts().head(20).to_dict().items()}
            else:
                problem_hint = "regression"
                distribution = {
                    "mean": round(float(col.mean()), 4),
                    "median": round(float(col.median()), 4),
                    "std": round(float(col.std()), 4),
                    "min": round(float(col.min()), 4),
                    "max": round(float(col.max()), 4),
                    "skew": round(float(col.skew()), 4),
                }

            context["target_column"] = target
            summary = {
                "target_column": target, "dtype": dtype, "unique_values": n_unique,
                "missing_values": int(col.isnull().sum()), "total_rows": len(col),
                "problem_type_hint": problem_hint, "distribution": distribution,
            }
            results["target_analysis"] = summary
            return json.dumps(summary)
        except Exception as e:
            return f"Error: {e}"

    async def _check_class_balance(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            target = input_data["target_column"]
            df = context["dataframe"]
            counts = df[target].value_counts()
            total = len(df)
            balance = {str(k): {"count": int(v), "pct": round(v / total * 100, 2)} for k, v in counts.items()}
            imbalance_ratio = round(counts.iloc[0] / counts.iloc[-1], 2) if counts.iloc[-1] > 0 else float("inf")
            summary = {"class_distribution": balance, "n_classes": len(counts), "imbalance_ratio": imbalance_ratio}
            results["class_balance"] = summary
            return json.dumps(summary)
        except Exception as e:
            return f"Error: {e}"

    async def _assess_dataset_size(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            n_rows, n_cols = df.shape
            summary = {
                "rows": n_rows, "columns": n_cols,
                "rows_to_features_ratio": round(n_rows / max(n_cols, 1), 1),
                "memory_mb": round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2),
                "size_category": "small" if n_rows < 1000 else "medium" if n_rows < 50000 else "large",
            }
            results["dataset_size"] = summary
            return json.dumps(summary)
        except Exception as e:
            return f"Error assessing dataset size: {e}"

    async def _check_feature_types(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            summary = {
                "numeric": df.select_dtypes(include=["number"]).columns.tolist(),
                "categorical": df.select_dtypes(include=["object", "category"]).columns.tolist(),
                "boolean": df.select_dtypes(include=["bool"]).columns.tolist(),
                "total": len(df.columns),
                "with_missing": [c for c in df.columns if df[c].isnull().any()],
            }
            results["feature_types"] = summary
            return json.dumps(summary)
        except Exception as e:
            return f"Error checking feature types: {e}"

    async def _recommend_models(self, input_data: dict, context: dict, results: dict) -> str:
        results["problem_type"] = input_data["problem_type"]
        results["target_column"] = input_data["target_column"]
        results["recommendations"] = input_data["recommendations"]
        results["evaluation_code"] = input_data.get("evaluation_code", "")
        return json.dumps({"stored": len(input_data["recommendations"]), "problem_type": input_data["problem_type"]})

    # ------------------------------------------------------------------
    # User message
    # ------------------------------------------------------------------

    def build_user_message(self, context: dict) -> str:
        df = context["dataframe"]
        results = context.get("results", {})

        parts = [
            "Analyze this dataset and recommend ML models with reasoning and Python code.\n",
            f"**Dataset:** {df.shape[0]} rows x {df.shape[1]} columns",
            f"**Columns:** {', '.join(df.columns.tolist())}\n",
        ]

        target = context.get("target_column")
        if target:
            parts.append(f"**User-specified target column:** {target}\n")
        else:
            parts.append(
                "No target column specified. Identify the most likely target from the profiler results.\n"
            )

        profiler = results.get("data_profiler", {})
        if profiler.get("summary"):
            parts.append("## Profiler Summary\n" + profiler["summary"])

        eda = results.get("eda", {})
        if eda.get("summary"):
            parts.append("\n## EDA Summary\n" + eda["summary"])

        feat = results.get("feature_engineer", {})
        if feat.get("summary"):
            parts.append("\n## Feature Engineering Suggestions\n" + feat["summary"])

        parts.append(
            "\nAnalyze the target, assess data, then call recommend_models "
            "with your top 3 ranked recommendations."
        )

        return "\n".join(parts)
