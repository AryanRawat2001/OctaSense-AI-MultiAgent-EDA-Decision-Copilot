"""Data Profiler Agent — first agent in the pipeline.

Analyzes dataset schema, types, missing values, statistics,
and identifies potential target columns.
"""

from typing import Any, Callable

from app.agents.base import BaseAgent
from app.tools.data_tools import (
    get_shape,
    get_dtypes,
    get_missing_values,
    get_basic_stats,
    get_value_counts,
    get_sample_rows,
    detect_target_candidates,
)


class DataProfilerAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "data_profiler"

    @property
    def system_prompt(self) -> str:
        return (
            "You are a Data Profiling specialist. Be CONCISE — give a quick overview, not a deep dive.\n\n"
            "Call these tools (max 5 calls total):\n"
            "1. get_shape + get_dtypes + get_missing_values + get_basic_stats\n"
            "2. detect_target_candidates\n\n"
            "Then write a SHORT summary (under 300 words):\n"
            "- **Overview**: rows, columns, types\n"
            "- **Quality**: missing values, issues\n"
            "- **Target**: recommended target column and problem type\n\n"
            "Keep it brief — the full report will have details."
        )

    def get_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "get_shape",
                "description": "Get the dataset shape — returns the number of rows and columns.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": [],
                },
            },
            {
                "name": "get_dtypes",
                "description": "Get the data type of each column in the dataset (e.g. int64, float64, object).",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": [],
                },
            },
            {
                "name": "get_missing_values",
                "description": "Get missing value counts and percentages for every column. Helps identify data quality issues.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": [],
                },
            },
            {
                "name": "get_basic_stats",
                "description": "Get descriptive statistics (count, mean, std, min, 25%, 50%, 75%, max) for all numeric columns.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": [],
                },
            },
            {
                "name": "get_value_counts",
                "description": (
                    "Get the value counts (frequency distribution) for a specific column. "
                    "Use this for categorical columns or low-cardinality numeric columns to "
                    "understand the distribution of values."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "column": {
                            "type": "string",
                            "description": "The column name to get value counts for.",
                        },
                        "top_n": {
                            "type": "integer",
                            "description": "Number of top values to return. Defaults to 10.",
                        },
                    },
                    "required": ["column"],
                },
            },
            {
                "name": "get_sample_rows",
                "description": (
                    "Get sample rows from the dataset to see actual data examples. "
                    "Useful for understanding data format, spotting anomalies, and verifying column types."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "n": {
                            "type": "integer",
                            "description": "Number of sample rows to return. Defaults to 5.",
                        },
                    },
                    "required": [],
                },
            },
            {
                "name": "detect_target_candidates",
                "description": (
                    "Automatically detect potential target columns for machine learning. "
                    "Uses heuristics like column name, cardinality, data type, and position "
                    "to rank candidate target variables."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": [],
                },
            },
        ]

    def get_tool_handlers(self) -> dict[str, Callable]:
        return {
            "get_shape": get_shape,
            "get_dtypes": get_dtypes,
            "get_missing_values": get_missing_values,
            "get_basic_stats": get_basic_stats,
            "get_value_counts": get_value_counts,
            "get_sample_rows": get_sample_rows,
            "detect_target_candidates": detect_target_candidates,
        }

    def build_user_message(self, context: dict) -> str:
        df = context["dataframe"]
        rows, cols = df.shape
        columns = ", ".join(df.columns.tolist())
        filename = context.get("filename", "uploaded dataset")

        dataset_context = context.get("dataset_context", "")
        target = context.get("target_column")

        parts = [
            f"Analyze this dataset: {filename}. ",
            f"It has {rows} rows and {cols} columns. ",
            f"Column names: {columns}.",
        ]
        if dataset_context:
            parts.append(f"\n\n**Known context:** {dataset_context}")
        if target:
            parts.append(f"\n**Target column:** {target}")
        parts.append("\nSummarize the profile concisely.")
        return " ".join(parts)
