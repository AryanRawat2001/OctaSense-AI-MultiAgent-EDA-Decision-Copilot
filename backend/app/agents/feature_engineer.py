"""FeatureEngineerAgent — suggests transformations with Python code snippets (does NOT apply them)."""

import json
from typing import Any, Callable

import pandas as pd
import numpy as np

from app.agents.base import BaseAgent


class FeatureEngineerAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "feature_engineer"

    @property
    def system_prompt(self) -> str:
        return (
            "You are a Feature Engineering specialist. SUGGEST transformations with Python code.\n\n"
            "Max 2 tool calls (inspect_columns + inspect_missing), then call suggest_transformations "
            "with 4-6 suggestions. Keep descriptions short (1 sentence). "
            "Python code should be concise — the report will have full code."
        )

    def get_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "inspect_columns",
                "description": (
                    "Get detailed info about each column: dtype, unique count, "
                    "missing count, sample values, and basic stats."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {},
                },
            },
            {
                "name": "inspect_missing",
                "description": "Get detailed missing value analysis for all columns.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                },
            },
            {
                "name": "inspect_skewness",
                "description": "Get skewness and kurtosis for all numeric columns.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                },
            },
            {
                "name": "inspect_correlations",
                "description": "Get top correlated feature pairs.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                },
            },
            {
                "name": "suggest_transformations",
                "description": (
                    "Store a list of suggested transformations with code snippets. "
                    "Each suggestion should have: description, reason, python_code, and priority (high/medium/low)."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "suggestions": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "title": {"type": "string", "description": "Short title for the transformation"},
                                    "description": {"type": "string", "description": "What this does and why"},
                                    "python_code": {"type": "string", "description": "Ready-to-use Python code"},
                                    "priority": {"type": "string", "enum": ["high", "medium", "low"]},
                                    "category": {
                                        "type": "string",
                                        "enum": [
                                            "missing_values", "encoding", "scaling",
                                            "transformation", "feature_creation", "feature_selection"
                                        ],
                                    },
                                },
                                "required": ["title", "description", "python_code", "priority", "category"],
                            },
                        },
                    },
                    "required": ["suggestions"],
                },
            },
        ]

    def get_tool_handlers(self) -> dict[str, Callable]:
        return {
            "inspect_columns": self._inspect_columns,
            "inspect_missing": self._inspect_missing,
            "inspect_skewness": self._inspect_skewness,
            "inspect_correlations": self._inspect_correlations,
            "suggest_transformations": self._suggest_transformations,
        }

    # ------------------------------------------------------------------
    # Tool handlers
    # ------------------------------------------------------------------

    async def _inspect_columns(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            info = {}
            for col in df.columns:
                col_info = {
                    "dtype": str(df[col].dtype),
                    "unique": int(df[col].nunique()),
                    "missing": int(df[col].isnull().sum()),
                    "missing_pct": round(df[col].isnull().mean() * 100, 1),
                }
                if df[col].dtype in ("object", "category"):
                    col_info["top_values"] = df[col].value_counts().head(5).to_dict()
                    col_info["top_values"] = {str(k): int(v) for k, v in col_info["top_values"].items()}
                else:
                    col_info["mean"] = round(float(df[col].mean()), 4) if df[col].notna().any() else None
                    col_info["std"] = round(float(df[col].std()), 4) if df[col].notna().any() else None
                    col_info["min"] = round(float(df[col].min()), 4) if df[col].notna().any() else None
                    col_info["max"] = round(float(df[col].max()), 4) if df[col].notna().any() else None
                info[col] = col_info
            return json.dumps(info)
        except Exception as e:
            return f"Error inspecting columns: {e}"

    async def _inspect_missing(self, input_data: dict, context: dict, results: dict) -> str:
        df = context["dataframe"]
        missing = {}
        for col in df.columns:
            n_miss = int(df[col].isnull().sum())
            if n_miss > 0:
                missing[col] = {
                    "count": n_miss,
                    "percentage": round(n_miss / len(df) * 100, 2),
                    "dtype": str(df[col].dtype),
                }
        return json.dumps(missing) if missing else '{"message": "No missing values found"}'

    async def _inspect_skewness(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            numeric_cols = df.select_dtypes(include=["number"]).columns
            skew_data = {}
            for col in numeric_cols:
                skew_data[col] = {
                    "skewness": round(float(df[col].skew()), 4),
                    "kurtosis": round(float(df[col].kurtosis()), 4),
                }
            return json.dumps(skew_data)
        except Exception as e:
            return f"Error computing skewness: {e}"

    async def _inspect_correlations(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            numeric_df = df.select_dtypes(include=["number"])
            if numeric_df.shape[1] < 2:
                return '{"message": "Not enough numeric columns for correlation"}'
            corr = numeric_df.corr()
            pairs = []
            for i in range(len(corr.columns)):
                for j in range(i + 1, len(corr.columns)):
                    pairs.append({
                        "col1": corr.columns[i],
                        "col2": corr.columns[j],
                        "correlation": round(float(corr.iloc[i, j]), 4),
                    })
            pairs.sort(key=lambda x: abs(x["correlation"]), reverse=True)
            return json.dumps(pairs[:15])
        except Exception as e:
            return f"Error computing correlations: {e}"

    async def _suggest_transformations(self, input_data: dict, context: dict, results: dict) -> str:
        suggestions = input_data["suggestions"]
        results["suggestions"] = suggestions
        results["code_snippets"] = [s["python_code"] for s in suggestions]
        return json.dumps({"stored": len(suggestions), "suggestions": [s["title"] for s in suggestions]})

    # ------------------------------------------------------------------
    # User message
    # ------------------------------------------------------------------

    def build_user_message(self, context: dict) -> str:
        df = context["dataframe"]
        results = context.get("results", {})

        parts = [
            "Analyze this dataset and suggest feature engineering transformations with Python code.\n",
            f"**Dataset:** {df.shape[0]} rows x {df.shape[1]} columns",
            f"**Columns:** {', '.join(df.columns.tolist())}\n",
        ]

        profiler = results.get("data_profiler", {})
        if profiler.get("summary"):
            parts.append("## Profiler Summary")
            parts.append(profiler["summary"])

        eda = results.get("eda", {})
        if eda.get("summary"):
            parts.append("\n## EDA Summary")
            parts.append(eda["summary"])

        parts.append(
            "\nUse the inspection tools to analyze the data, then call suggest_transformations "
            "with your complete list of suggestions. Each suggestion must include ready-to-use "
            "Python code that the user can copy into their notebook."
        )

        return "\n".join(parts)
