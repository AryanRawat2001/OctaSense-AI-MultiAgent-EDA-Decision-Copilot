"""EDA Agent — second agent in the pipeline (graph-heavy).

Generates 10-20 insightful Plotly visualizations covering
histograms, boxplots, scatter plots, heatmaps, violin plots,
pair plots, and more.
"""

import json
from typing import Any, Callable

import numpy as np
import pandas as pd

from app.agents.base import BaseAgent
from app.tools.viz_tools import (
    create_histogram,
    create_boxplot,
    create_scatter,
    create_correlation_heatmap,
    create_bar_chart,
    create_pair_plot,
    create_target_distribution,
)
from app.tools.stats_tools import compute_correlations


class EDAAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "eda"

    @property
    def system_prompt(self) -> str:
        return (
            "You are an EDA specialist. Generate EXACTLY 6-8 charts (no more!).\n\n"
            "Pick the most insightful charts:\n"
            "1. Target distribution (if target exists)\n"
            "2. Correlation heatmap\n"
            "3. 2-3 scatter plots for top correlated pairs\n"
            "4. 1-2 bar charts for key categorical columns\n"
            "5. 1 boxplot showing group differences\n\n"
            "Do NOT create histograms for every column — the profiler already covered distributions. "
            "Focus on RELATIONSHIPS and COMPARISONS, not basic distributions.\n\n"
            "After creating charts, write a brief summary (under 200 words) of key visual findings."
        )

    def get_tools(self) -> list[dict[str, Any]]:
        """8 core chart tools — trimmed from 14 to reduce token usage."""
        return [
            {
                "name": "create_correlation_heatmap",
                "description": "Heatmap of all numeric column correlations.",
                "input_schema": {"type": "object", "properties": {}, "required": []},
            },
            {
                "name": "create_scatter",
                "description": "Scatter plot for two numeric columns. Optional color by category.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "x": {"type": "string"}, "y": {"type": "string"},
                        "color": {"type": "string", "description": "Optional categorical column for coloring."},
                    },
                    "required": ["x", "y"],
                },
            },
            {
                "name": "create_bar_chart",
                "description": "Bar chart of value counts for a categorical column.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "column": {"type": "string"},
                        "top_n": {"type": "integer", "description": "Top N categories. Default 15."},
                    },
                    "required": ["column"],
                },
            },
            {
                "name": "create_boxplot",
                "description": "Boxplot for a numeric column, optionally grouped by category.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "column": {"type": "string"},
                        "group_by": {"type": "string", "description": "Optional grouping column."},
                    },
                    "required": ["column"],
                },
            },
            {
                "name": "create_histogram",
                "description": "Histogram for a numeric column distribution.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "column": {"type": "string"},
                        "bins": {"type": "integer", "description": "Number of bins. Default 30."},
                    },
                    "required": ["column"],
                },
            },
            {
                "name": "create_target_distribution",
                "description": "Distribution chart for the target column (auto histogram or bar).",
                "input_schema": {
                    "type": "object",
                    "properties": {"target_column": {"type": "string"}},
                    "required": ["target_column"],
                },
            },
            {
                "name": "create_pair_plot",
                "description": "Pair plot for top numeric columns. Optional color coding.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "columns": {"type": "array", "items": {"type": "string"}, "description": "Max 5 columns."},
                        "color": {"type": "string"},
                    },
                    "required": [],
                },
            },
            {
                "name": "compute_correlations",
                "description": "Get correlation matrix to find top correlated pairs.",
                "input_schema": {"type": "object", "properties": {}, "required": []},
            },
        ]

    def get_tool_handlers(self) -> dict[str, Callable]:
        return {
            "create_correlation_heatmap": create_correlation_heatmap,
            "create_scatter": create_scatter,
            "create_bar_chart": create_bar_chart,
            "create_boxplot": create_boxplot,
            "create_histogram": create_histogram,
            "create_target_distribution": create_target_distribution,
            "create_pair_plot": create_pair_plot,
            "compute_correlations": compute_correlations,
        }

    def build_user_message(self, context: dict) -> str:
        df = context["dataframe"]
        profiler_results = context.get("results", {}).get("data_profiler", {})

        # Identify numeric and categorical columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

        # Build profiler summary for the EDA agent
        profiler_summary = ""
        if profiler_results:
            profiler_summary = json.dumps(profiler_results, indent=2, default=str)
        else:
            profiler_summary = "No profiler results available."

        # Check for target column
        target_col = context.get("target_column")
        target_info = ""
        if target_col:
            target_info = f"\n\nThe identified target column is: '{target_col}'."

        # Check for missing values
        missing_info = ""
        missing_count = df.isnull().sum()
        cols_with_missing = missing_count[missing_count > 0]
        if len(cols_with_missing) > 0:
            missing_info = (
                f"\n\nColumns with missing values: "
                f"{', '.join(f'{col} ({count})' for col, count in cols_with_missing.items())}."
            )

        dataset_context = context.get("dataset_context", "")
        context_info = f"\n\n**Known context:** {dataset_context}" if dataset_context else ""

        return (
            f"Perform EDA on this dataset. "
            f"Numeric columns: {numeric_cols}\n"
            f"Categorical columns: {categorical_cols}\n"
            f"Rows: {len(df)}, Columns: {len(df.columns)}"
            f"{target_info}"
            f"{missing_info}"
            f"{context_info}\n\n"
            "Generate 6-8 charts. Focus on relationships and comparisons, not basic distributions."
        )
