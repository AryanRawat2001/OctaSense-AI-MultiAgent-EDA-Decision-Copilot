"""BusinessInterpreterAgent — translates technical findings into business language and actionable recommendations."""

import json
from typing import Any, Callable

import pandas as pd

from app.agents.base import BaseAgent
from app.config import settings


class BusinessInterpreterAgent(BaseAgent):

    @property
    def model(self) -> str:
        return settings.claude_model_quality

    @property
    def max_tokens(self) -> int:
        return 3000

    @property
    def name(self) -> str:
        return "business_interpreter"

    @property
    def system_prompt(self) -> str:
        return (
            "You are a Business Intelligence interpreter. Translate findings into executive language.\n\n"
            "2 tool calls only: generate_business_summary → store_interpretation.\n\n"
            "Keep it tight:\n"
            "- executive_summary: 1 short paragraph\n"
            "- key_findings: 3-5 items (short finding + impact + action)\n"
            "- risks_and_concerns: 2-3 items\n"
            "- suggested_kpis: 2-3 items\n"
            "- next_steps: 3-5 items\n\n"
            "The report will expand on all of this."
        )

    def get_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "generate_business_summary",
                "description": (
                    "Gather and summarize all previous agent results into a structured format "
                    "for business interpretation."
                ),
                "input_schema": {"type": "object", "properties": {}},
            },
            {
                "name": "store_interpretation",
                "description": "Store the complete business interpretation.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "executive_summary": {
                            "type": "string",
                            "description": "2-3 paragraph executive summary in plain business language",
                        },
                        "key_findings": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "finding": {"type": "string"},
                                    "business_impact": {"type": "string"},
                                    "recommended_action": {"type": "string"},
                                    "priority": {"type": "string", "enum": ["high", "medium", "low"]},
                                },
                                "required": ["finding", "business_impact", "recommended_action", "priority"],
                            },
                        },
                        "risks_and_concerns": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "risk": {"type": "string"},
                                    "severity": {"type": "string", "enum": ["high", "medium", "low"]},
                                    "mitigation": {"type": "string"},
                                },
                                "required": ["risk", "severity", "mitigation"],
                            },
                        },
                        "suggested_kpis": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "kpi_name": {"type": "string"},
                                    "description": {"type": "string"},
                                    "current_value": {"type": "string"},
                                    "target": {"type": "string"},
                                },
                                "required": ["kpi_name", "description"],
                            },
                        },
                        "next_steps": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Ordered list of recommended next steps",
                        },
                    },
                    "required": ["executive_summary", "key_findings", "next_steps"],
                },
            },
        ]

    def get_tool_handlers(self) -> dict[str, Callable]:
        return {
            "generate_business_summary": self._generate_summary,
            "store_interpretation": self._store_interpretation,
        }

    async def _generate_summary(self, input_data: dict, context: dict, results: dict) -> str:
        all_results = context.get("results", {})
        summary = {}

        profiler = all_results.get("data_profiler", {})
        if profiler.get("summary"):
            summary["data_overview"] = profiler["summary"][:2000]

        eda = all_results.get("eda", {})
        if eda.get("summary"):
            summary["eda_findings"] = eda["summary"][:2000]
        if eda.get("visualizations"):
            summary["charts_generated"] = len(eda["visualizations"])

        insights = all_results.get("insights", {})
        if insights.get("insights"):
            summary["key_insights"] = insights["insights"]
        if insights.get("summary"):
            summary["insights_summary"] = insights["summary"][:2000]

        anomalies = all_results.get("anomaly_detection", {})
        if anomalies.get("anomalies"):
            summary["anomalies_found"] = anomalies["anomalies"]
        if anomalies.get("summary"):
            summary["anomaly_summary"] = anomalies["summary"][:2000]

        feat = all_results.get("feature_engineer", {})
        if feat.get("suggestions"):
            summary["feature_suggestions"] = feat["suggestions"][:10]

        model_rec = all_results.get("model_recommender", {})
        if model_rec.get("recommendations"):
            summary["model_recommendations"] = [
                {"name": r.get("model_name"), "reasoning": r.get("reasoning", "")[:200]}
                for r in model_rec["recommendations"][:5]
            ]
        if model_rec.get("problem_type"):
            summary["problem_type"] = model_rec["problem_type"]

        return json.dumps(summary, default=str)

    async def _store_interpretation(self, input_data: dict, context: dict, results: dict) -> str:
        results["executive_summary"] = input_data["executive_summary"]
        results["key_findings"] = input_data["key_findings"]
        results["risks_and_concerns"] = input_data.get("risks_and_concerns", [])
        results["suggested_kpis"] = input_data.get("suggested_kpis", [])
        results["next_steps"] = input_data["next_steps"]
        return json.dumps({"stored": True})

    def build_user_message(self, context: dict) -> str:
        df = context["dataframe"]
        results = context.get("results", {})
        filename = context.get("filename", "the dataset")
        target = context.get("target_column")

        parts = [
            f"Translate all technical findings from analyzing **{filename}** into business language.\n",
            f"**Dataset:** {df.shape[0]:,} rows x {df.shape[1]} columns",
        ]

        if target:
            parts.append(f"**Prediction target:** {target}")

        # Give a preview of what's available
        available = []
        if results.get("data_profiler", {}).get("summary"):
            available.append("Data Profile")
        if results.get("eda", {}).get("summary"):
            available.append(f"EDA ({len(results.get('eda', {}).get('visualizations', []))} charts)")
        if results.get("insights", {}).get("insights"):
            available.append(f"Insights ({len(results['insights']['insights'])} findings)")
        if results.get("anomaly_detection", {}).get("anomalies"):
            available.append(f"Anomalies ({len(results['anomaly_detection']['anomalies'])} found)")
        if results.get("feature_engineer", {}).get("suggestions"):
            available.append(f"Feature Engineering ({len(results['feature_engineer']['suggestions'])} suggestions)")
        if results.get("model_recommender", {}).get("recommendations"):
            available.append(f"Model Recommendations ({len(results['model_recommender']['recommendations'])} models)")

        if available:
            parts.append(f"\n**Available results:** {', '.join(available)}")

        parts.append(
            "\nCall `generate_business_summary` to gather all previous results, then "
            "call `store_interpretation` with your complete business interpretation.\n\n"
            "Focus on:\n"
            "- What matters to a business stakeholder (revenue, cost, risk, opportunity)\n"
            "- Actionable recommendations (not just observations)\n"
            "- Risks from data quality issues\n"
            "- KPIs to track going forward with baseline values from the data\n"
            "- Prioritized next steps (quick wins first)"
        )

        return "\n".join(parts)
