"""InsightsAgent — discovers statistical insights, key patterns, trends, and surprising findings."""

import json
from typing import Any, Callable

import pandas as pd
import numpy as np

from app.agents.base import BaseAgent
from app.config import settings


class InsightsAgent(BaseAgent):

    @property
    def model(self) -> str:
        return settings.claude_model_quality

    @property
    def name(self) -> str:
        return "insights"

    @property
    def system_prompt(self) -> str:
        return (
            "You are a Data Insights specialist. Find 4-6 key insights (not more).\n\n"
            "Max 3 tool calls, then IMMEDIATELY call store_insights:\n"
            "1. compute_correlation_pairs\n"
            "2. compute_group_stats for 1 key group\n"
            "3. store_insights\n\n"
            "Each insight: short title, 1-2 sentence description with numbers, "
            "importance (high/medium/low), category. Keep descriptions concise — "
            "the report will expand on these."
        )

    def get_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "compute_group_stats",
                "description": (
                    "Compute statistics for a numeric column grouped by a categorical column. "
                    "Returns mean, median, std, min, max per group."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "numeric_column": {"type": "string"},
                        "group_column": {"type": "string"},
                    },
                    "required": ["numeric_column", "group_column"],
                },
            },
            {
                "name": "compute_correlation_pairs",
                "description": "Get the top correlated feature pairs with correlation values.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "top_n": {"type": "integer", "description": "Number of top pairs to return. Defaults to 10."},
                    },
                    "required": [],
                },
            },
            {
                "name": "compute_percentile_analysis",
                "description": "Analyze a column by percentiles (10th, 25th, 50th, 75th, 90th, 99th).",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "column": {"type": "string"},
                    },
                    "required": ["column"],
                },
            },
            {
                "name": "compute_segment_comparison",
                "description": (
                    "Compare two segments of data. Split the data by a condition on one column, "
                    "then compare statistics across all other numeric columns."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "segment_column": {"type": "string", "description": "Column to segment by"},
                        "segment_value": {"type": "string", "description": "Value that defines segment A (rest is segment B)"},
                    },
                    "required": ["segment_column", "segment_value"],
                },
            },
            {
                "name": "detect_trends",
                "description": (
                    "For a numeric column, detect if there's an upward/downward trend "
                    "when ordered by another column (e.g., time-based)."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "value_column": {"type": "string"},
                        "order_column": {"type": "string"},
                    },
                    "required": ["value_column", "order_column"],
                },
            },
            {
                "name": "store_insights",
                "description": (
                    "Store the discovered insights. Each insight has a title, description, "
                    "supporting data/numbers, and an importance level."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "insights": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "title": {"type": "string"},
                                    "description": {"type": "string"},
                                    "supporting_data": {"type": "string"},
                                    "importance": {"type": "string", "enum": ["high", "medium", "low"]},
                                    "category": {
                                        "type": "string",
                                        "enum": ["trend", "correlation", "segment", "anomaly", "distribution", "general"],
                                    },
                                },
                                "required": ["title", "description", "importance", "category"],
                            },
                        },
                    },
                    "required": ["insights"],
                },
            },
        ]

    def get_tool_handlers(self) -> dict[str, Callable]:
        return {
            "compute_group_stats": self._group_stats,
            "compute_correlation_pairs": self._correlation_pairs,
            "compute_percentile_analysis": self._percentile_analysis,
            "compute_segment_comparison": self._segment_comparison,
            "detect_trends": self._detect_trends,
            "store_insights": self._store_insights,
        }

    async def _group_stats(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            num_col = input_data["numeric_column"]
            grp_col = input_data["group_column"]
            grouped = df.groupby(grp_col)[num_col].agg(["mean", "median", "std", "min", "max", "count"])
            return grouped.round(4).to_json()
        except Exception as e:
            return f"Error: {e}"

    async def _correlation_pairs(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            top_n = input_data.get("top_n", 10)
            numeric_df = df.select_dtypes(include=["number"])
            corr = numeric_df.corr()
            pairs = []
            for i in range(len(corr.columns)):
                for j in range(i + 1, len(corr.columns)):
                    pairs.append({
                        "col1": corr.columns[i], "col2": corr.columns[j],
                        "correlation": round(float(corr.iloc[i, j]), 4),
                    })
            pairs.sort(key=lambda x: abs(x["correlation"]), reverse=True)
            return json.dumps(pairs[:top_n])
        except Exception as e:
            return f"Error: {e}"

    async def _percentile_analysis(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            col = input_data["column"]
            percentiles = [0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99]
            vals = df[col].quantile(percentiles)
            result = {f"p{int(p*100)}": round(float(v), 4) for p, v in vals.items()}
            result["mean"] = round(float(df[col].mean()), 4)
            result["std"] = round(float(df[col].std()), 4)
            return json.dumps(result)
        except Exception as e:
            return f"Error: {e}"

    async def _segment_comparison(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            seg_col = input_data["segment_column"]
            seg_val = input_data["segment_value"]
            mask = df[seg_col].astype(str) == str(seg_val)
            seg_a = df[mask]
            seg_b = df[~mask]
            numeric_cols = df.select_dtypes(include=["number"]).columns
            comparison = {}
            for col in numeric_cols:
                comparison[col] = {
                    f"{seg_val}_mean": round(float(seg_a[col].mean()), 4) if seg_a[col].notna().any() else None,
                    f"other_mean": round(float(seg_b[col].mean()), 4) if seg_b[col].notna().any() else None,
                    "diff_pct": round(
                        (float(seg_a[col].mean()) - float(seg_b[col].mean())) / (abs(float(seg_b[col].mean())) + 1e-10) * 100, 2
                    ) if seg_a[col].notna().any() and seg_b[col].notna().any() else None,
                }
            result = {
                "segment_a": f"{seg_col}={seg_val}", "segment_a_count": int(mask.sum()),
                "segment_b": f"{seg_col}!={seg_val}", "segment_b_count": int((~mask).sum()),
                "comparisons": comparison,
            }
            return json.dumps(result)
        except Exception as e:
            return f"Error: {e}"

    async def _detect_trends(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            val_col = input_data["value_column"]
            ord_col = input_data["order_column"]
            sorted_df = df[[ord_col, val_col]].dropna().sort_values(ord_col)
            if len(sorted_df) < 5:
                return '{"trend": "insufficient_data"}'
            n = len(sorted_df)
            first_half = sorted_df[val_col].iloc[:n//2].mean()
            second_half = sorted_df[val_col].iloc[n//2:].mean()
            change_pct = round((second_half - first_half) / (abs(first_half) + 1e-10) * 100, 2)
            x = np.arange(n)
            y = sorted_df[val_col].values.astype(float)
            slope = np.polyfit(x, y, 1)[0]
            result = {
                "value_column": val_col, "order_column": ord_col,
                "first_half_mean": round(first_half, 4), "second_half_mean": round(second_half, 4),
                "change_pct": change_pct,
                "trend_direction": "increasing" if slope > 0 else "decreasing",
                "slope": round(float(slope), 6),
            }
            return json.dumps(result)
        except Exception as e:
            return f"Error: {e}"

    async def _store_insights(self, input_data: dict, context: dict, results: dict) -> str:
        insights = input_data["insights"]
        results["insights"] = insights
        return json.dumps({"stored": len(insights)})

    def build_user_message(self, context: dict) -> str:
        df = context["dataframe"]
        results = context.get("results", {})

        # Identify key columns for targeted analysis
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
        target_col = context.get("target_column")

        parts = [
            "Discover deep insights in this dataset — go beyond basic statistics.\n",
            f"**Dataset:** {df.shape[0]} rows x {df.shape[1]} columns",
            f"**Numeric columns:** {', '.join(numeric_cols)}",
            f"**Categorical columns:** {', '.join(categorical_cols)}",
        ]

        if target_col:
            parts.append(f"**Target column:** {target_col}")

        profiler = results.get("data_profiler", {})
        if profiler.get("summary"):
            parts.append("\n## Profiler Summary\n" + profiler["summary"])

        eda = results.get("eda", {})
        if eda.get("summary"):
            parts.append("\n## EDA Summary\n" + eda["summary"])

        # Suggest specific investigations based on data shape
        parts.append("\n## Suggested Investigations")
        if target_col and categorical_cols:
            parts.append(f"- Compare `{target_col}` across groups in: {', '.join(categorical_cols[:3])}")
        if len(numeric_cols) >= 2:
            parts.append(f"- Analyze correlations between: {', '.join(numeric_cols[:5])}")
        if categorical_cols:
            parts.append(f"- Segment analysis by: {', '.join(categorical_cols[:3])}")

        parts.append(
            "\nCall 2-3 tools, then store_insights with your 4-6 best findings."
        )
        return "\n".join(parts)
