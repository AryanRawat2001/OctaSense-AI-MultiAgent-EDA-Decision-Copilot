"""AnomalyDetectionAgent — detects outliers, anomalous patterns, and data quality red flags."""

import json
from typing import Any, Callable

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from app.agents.base import BaseAgent


class AnomalyDetectionAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "anomaly_detection"

    @property
    def system_prompt(self) -> str:
        return (
            "You are an Anomaly Detection specialist. Find outliers and data quality issues.\n\n"
            "IMPORTANT: Use at most 4 tool calls total, then call store_anomalies.\n\n"
            "Steps:\n"
            "1. detect_outliers_iqr (all columns at once)\n"
            "2. check_value_ranges\n"
            "3. detect_duplicate_rows\n"
            "4. CALL store_anomalies NOW with all findings\n\n"
            "Skip charts to save time. Each anomaly: title, description with counts, "
            "severity (critical/warning/info), recommendation (investigate/remove/correct/monitor)."
        )

    def get_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "detect_outliers_iqr",
                "description": "Detect outliers using IQR method for a column or all numeric columns.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "column": {"type": "string", "description": "Column name (optional — all numeric if omitted)"},
                    },
                },
            },
            {
                "name": "detect_outliers_zscore",
                "description": "Detect outliers using Z-score method (|z| > 3) for a column.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "column": {"type": "string"},
                        "threshold": {"type": "number", "default": 3.0},
                    },
                    "required": ["column"],
                },
            },
            {
                "name": "check_value_ranges",
                "description": "Check for impossible or suspicious values (negatives where shouldn't be, values > 100 for percentages, etc.)",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                },
            },
            {
                "name": "detect_duplicate_rows",
                "description": "Find duplicate and near-duplicate rows.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                },
            },
            {
                "name": "create_anomaly_chart",
                "description": "Create a visualization highlighting anomalies in a column.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "column": {"type": "string"},
                        "chart_type": {"type": "string", "enum": ["boxplot", "scatter", "histogram"]},
                        "title": {"type": "string"},
                    },
                    "required": ["column", "chart_type"],
                },
            },
            {
                "name": "store_anomalies",
                "description": "Store all detected anomalies and recommendations.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "anomalies": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "title": {"type": "string"},
                                    "description": {"type": "string"},
                                    "severity": {"type": "string", "enum": ["critical", "warning", "info"]},
                                    "affected_rows": {"type": "integer"},
                                    "affected_column": {"type": "string"},
                                    "recommendation": {"type": "string", "enum": ["investigate", "remove", "correct", "monitor"]},
                                    "details": {"type": "string"},
                                },
                                "required": ["title", "description", "severity", "recommendation"],
                            },
                        },
                    },
                    "required": ["anomalies"],
                },
            },
        ]

    def get_tool_handlers(self) -> dict[str, Callable]:
        return {
            "detect_outliers_iqr": self._detect_iqr,
            "detect_outliers_zscore": self._detect_zscore,
            "check_value_ranges": self._check_ranges,
            "detect_duplicate_rows": self._detect_duplicates,
            "create_anomaly_chart": self._create_chart,
            "store_anomalies": self._store_anomalies,
        }

    async def _detect_iqr(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            col = input_data.get("column")
            columns = [col] if col else df.select_dtypes(include=["number"]).columns.tolist()
            outlier_summary = {}
            for c in columns:
                q1 = df[c].quantile(0.25)
                q3 = df[c].quantile(0.75)
                iqr = q3 - q1
                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr
                outliers = df[(df[c] < lower) | (df[c] > upper)]
                if len(outliers) > 0:
                    outlier_summary[c] = {
                        "count": len(outliers), "pct": round(len(outliers) / len(df) * 100, 2),
                        "lower_bound": round(float(lower), 4), "upper_bound": round(float(upper), 4),
                        "min_outlier": round(float(outliers[c].min()), 4),
                        "max_outlier": round(float(outliers[c].max()), 4),
                    }
            return json.dumps(outlier_summary) if outlier_summary else '{"message": "No outliers detected via IQR"}'
        except Exception as e:
            return f"Error: {e}"

    async def _detect_zscore(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            col = input_data["column"]
            threshold = input_data.get("threshold", 3.0)
            z_scores = np.abs((df[col] - df[col].mean()) / (df[col].std() + 1e-10))
            outliers = df[z_scores > threshold]
            return json.dumps({
                "column": col, "threshold": threshold,
                "outlier_count": len(outliers), "outlier_pct": round(len(outliers) / len(df) * 100, 2),
                "max_zscore": round(float(z_scores.max()), 2),
                "outlier_values_sample": outliers[col].head(10).tolist(),
            })
        except Exception as e:
            return f"Error: {e}"

    async def _check_ranges(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            issues = []
            for col in df.select_dtypes(include=["number"]).columns:
                col_lower = col.lower()
                if any(kw in col_lower for kw in ["pct", "percent", "rate", "share", "ratio"]):
                    above_100 = (df[col] > 100).sum()
                    below_0 = (df[col] < 0).sum()
                    if above_100 > 0:
                        issues.append({"column": col, "issue": f"{above_100} values > 100 (percentage column)"})
                    if below_0 > 0:
                        issues.append({"column": col, "issue": f"{below_0} negative values (percentage column)"})
                if any(kw in col_lower for kw in ["age", "year", "price", "cost", "revenue", "charge"]):
                    below_0 = (df[col] < 0).sum()
                    if below_0 > 0:
                        issues.append({"column": col, "issue": f"{below_0} negative values (should be positive)"})
            return json.dumps(issues) if issues else '{"message": "No suspicious value ranges detected"}'
        except Exception as e:
            return f"Error: {e}"

    async def _detect_duplicates(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            dups = df.duplicated()
            return json.dumps({
                "exact_duplicates": int(dups.sum()),
                "pct": round(dups.sum() / len(df) * 100, 2),
                "total_rows": len(df),
            })
        except Exception as e:
            return f"Error: {e}"

    async def _create_chart(self, input_data: dict, context: dict, results: dict) -> str:
        try:
            df = context["dataframe"]
            col = input_data["column"]
            chart_type = input_data["chart_type"]
            title = input_data.get("title", f"Anomaly Analysis — {col}")

            if chart_type == "boxplot":
                fig = px.box(df, y=col, title=title, template="plotly_dark")
            elif chart_type == "histogram":
                fig = px.histogram(df, x=col, title=title, template="plotly_dark", nbins=50)
            elif chart_type == "scatter":
                fig = px.scatter(df, y=col, title=title, template="plotly_dark", opacity=0.5)
            else:
                return f"Unknown chart type: {chart_type}"

            fig_json = json.loads(fig.to_json())
            results.setdefault("visualizations", []).append({
                "type": f"anomaly_{chart_type}", "title": title, "plotly_json": fig_json,
            })
            return f"Created {chart_type} chart for {col}"
        except Exception as e:
            return f"Error: {e}"

    async def _store_anomalies(self, input_data: dict, context: dict, results: dict) -> str:
        anomalies = input_data["anomalies"]
        results["anomalies"] = anomalies
        return json.dumps({"stored": len(anomalies)})

    def build_user_message(self, context: dict) -> str:
        df = context["dataframe"]
        results = context.get("results", {})
        parts = [
            "Detect anomalies, outliers, and data quality issues in this dataset.\n",
            f"**Dataset:** {df.shape[0]} rows x {df.shape[1]} columns",
            f"**Columns:** {', '.join(df.columns.tolist())}\n",
        ]
        profiler = results.get("data_profiler", {})
        if profiler.get("summary"):
            parts.append("## Profiler Summary\n" + profiler["summary"])
        eda = results.get("eda", {})
        if eda.get("summary"):
            parts.append("\n## EDA Summary\n" + eda["summary"])
        parts.append(
            "\nRun outlier detection (IQR for all columns), check value ranges, "
            "detect duplicates, then call store_anomalies. Skip charts to save time."
        )
        return "\n".join(parts)
