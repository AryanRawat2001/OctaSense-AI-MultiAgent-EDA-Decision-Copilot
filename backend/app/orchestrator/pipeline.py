"""Pipeline orchestrator – runs 8 agents with parallelism where possible.

Stage 1 — Profiler (sequential, must be first)
Stage 2 — EDA + Insights + Anomaly (PARALLEL)
Stage 3 — Feature Engineering + Model Recommender (PARALLEL)
Stage 4 — Business Interpreter (needs all above)
Stage 5 — Report Generator (compiles incrementally-built report)

Report sections are built progressively as each agent completes.
"""

from __future__ import annotations

import asyncio
import logging
import os
import traceback
from datetime import datetime
from typing import Any

from anthropic import AnthropicBedrock

from app.config import settings
from app.agents.profiler import DataProfilerAgent
from app.agents.eda import EDAAgent
from app.agents.insights import InsightsAgent
from app.agents.anomaly_detector import AnomalyDetectionAgent
from app.agents.feature_engineer import FeatureEngineerAgent
from app.agents.model_recommender import ModelRecommenderAgent
from app.agents.business_interpreter import BusinessInterpreterAgent
from app.agents.reporter import ReportAgent
from app.models.session import PipelineSession
from app.orchestrator.event_bus import event_bus

logger = logging.getLogger(__name__)

_LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "agent_errors.log")


def _build_section_from_results(step_name: str, result: dict) -> str | None:
    """Auto-generate a report section from an agent's results — no Claude call needed."""
    summary = result.get("summary", "")
    if not summary:
        return None

    if step_name == "data_profiler":
        return f"## Data Overview\n\n{summary}"

    elif step_name == "eda":
        viz_count = len(result.get("visualizations", []))
        section = f"## Exploratory Data Analysis\n\n{summary}"
        if viz_count > 0:
            section += f"\n\n*{viz_count} interactive visualizations were generated.*"
        return section

    elif step_name == "insights":
        insights = result.get("insights", [])
        section = f"## Key Insights\n\n{summary}"
        if insights:
            section += "\n\n### Findings\n"
            for ins in insights:
                importance = ins.get("importance", "medium").upper()
                section += f"\n- **[{importance}] {ins.get('title', '')}**: {ins.get('description', '')}"
        return section

    elif step_name == "anomaly_detection":
        anomalies = result.get("anomalies", [])
        section = f"## Anomaly Detection\n\n{summary}"
        if anomalies:
            section += "\n\n### Detected Anomalies\n"
            for a in anomalies:
                section += f"\n- **[{a.get('severity', 'info')}] {a.get('title', '')}**: {a.get('description', '')}"
        return section

    elif step_name == "feature_engineer":
        suggestions = result.get("suggestions", [])
        section = f"## Feature Engineering\n\n{summary}"
        if suggestions:
            section += "\n\n### Recommended Transformations\n"
            for s in suggestions[:5]:
                section += f"\n#### {s.get('title', '')} [{s.get('priority', 'medium')}]\n"
                section += f"{s.get('description', '')}\n"
                if s.get("python_code"):
                    section += f"\n```python\n{s['python_code']}\n```\n"
        return section

    elif step_name == "model_recommender":
        recs = result.get("recommendations", [])
        section = f"## Model Recommendations\n\n{summary}"
        if recs:
            section += "\n\n### Ranked Models\n"
            for r in recs:
                section += f"\n#### #{r.get('rank', '?')} {r.get('model_name', '')}\n"
                section += f"{r.get('reasoning', '')}\n"
                if r.get("python_code"):
                    section += f"\n```python\n{r['python_code']}\n```\n"
        return section

    elif step_name == "business_interpreter":
        exec_summary = result.get("executive_summary", "")
        findings = result.get("key_findings", [])
        next_steps = result.get("next_steps", [])
        section = "## Business Interpretation\n\n"
        if exec_summary:
            section += f"### Executive Summary\n\n{exec_summary}\n"
        if findings:
            section += "\n### Key Business Findings\n"
            for f in findings:
                section += f"\n- **{f.get('finding', '')}** — {f.get('business_impact', '')}"
        if next_steps:
            section += "\n\n### Recommended Next Steps\n"
            for i, step in enumerate(next_steps, 1):
                section += f"\n{i}. {step}"
        return section

    return None


class PipelineOrchestrator:
    """Execute agents with parallelism and incremental report building."""

    async def run(self, session: PipelineSession) -> None:
        client = AnthropicBedrock(aws_region=settings.aws_region)

        context: dict[str, Any] = {
            "dataframe": session.dataframe,
            "results": {},
            "user_choices": session.user_choices,
            "target_column": session.target_column,
            "filename": session.filename,
            "dataset_context": session.dataset_context,
        }

        # Accumulate report sections as agents complete
        report_sections: list[str] = []

        emitter = self._make_emitter(session)

        # Stage 1 — Profiler (must be first)
        await self._run_agent("data_profiler", DataProfilerAgent, client, emitter, session, context, report_sections)

        # Ensure profiler has a usable summary (emit update if using fallback)
        profiler_result = context["results"].get("data_profiler", {})
        summary = profiler_result.get("summary", "")
        if not summary or len(summary) < 100 or summary.startswith("I'll") or summary.startswith("I will"):
            # Use cached profile if available, otherwise auto-generate
            if session.cached_profile:
                profiler_result["summary"] = session.cached_profile
            else:
                profiler_result["summary"] = self._generate_profiler_summary(session, context)
            context["results"]["data_profiler"] = profiler_result
            session.step_results["data_profiler"] = profiler_result
            await event_bus.emit(session.session_id, "step_complete", {"step": "data_profiler"})

        await asyncio.sleep(2)

        # Stage 2 — EDA + Insights + Anomaly (PARALLEL)
        await asyncio.gather(
            self._run_agent("eda", EDAAgent, client, emitter, session, context, report_sections),
            self._run_agent("insights", InsightsAgent, client, emitter, session, context, report_sections),
            self._run_agent("anomaly_detection", AnomalyDetectionAgent, client, emitter, session, context, report_sections),
        )
        await asyncio.sleep(2)

        # Stage 3 — Feature Engineering + Model Recommender (PARALLEL)
        await asyncio.gather(
            self._run_agent("feature_engineer", FeatureEngineerAgent, client, emitter, session, context, report_sections),
            self._run_agent("model_recommender", ModelRecommenderAgent, client, emitter, session, context, report_sections),
        )
        await asyncio.sleep(2)

        # Stage 4 — Business Interpreter
        await self._run_agent("business_interpreter", BusinessInterpreterAgent, client, emitter, session, context, report_sections)
        await asyncio.sleep(2)

        # Stage 5 — Reporter: compile the pre-built sections (fast, minimal Claude work)
        # Pre-load the accumulated sections into context so reporter can use them
        context["results"]["_accumulated_report_sections"] = report_sections
        await self._run_agent("reporter", ReportAgent, client, emitter, session, context, report_sections)

        await event_bus.emit(session.session_id, "pipeline_complete", {
            "session_id": session.session_id,
        })

    async def _run_agent(
        self,
        step_name: str,
        agent_cls: type,
        client,
        emitter,
        session: PipelineSession,
        context: dict[str, Any],
        report_sections: list[str],
    ) -> None:
        try:
            session.current_step = step_name
            session.step_status[step_name] = "running"
            await event_bus.emit(session.session_id, "step_started", {
                "step": step_name,
            })

            agent = agent_cls(client=client, on_event=emitter)
            result = await agent.run(context)

            context["results"][step_name] = result
            session.step_results[step_name] = result

            # Build report section incrementally
            section = _build_section_from_results(step_name, result)
            if section:
                report_sections.append(section)

            session.step_status[step_name] = "completed"
            await event_bus.emit(session.session_id, "step_complete", {
                "step": step_name,
            })

        except Exception:
            err_msg = traceback.format_exc()
            logger.exception("Agent '%s' failed for session %s", step_name, session.session_id)
            with open(_LOG_PATH, "a") as f:
                f.write(f"\n{'='*60}\nAGENT ERROR [{step_name}]:\n{err_msg}\n")
            session.step_status[step_name] = "error"
            await event_bus.emit(session.session_id, "step_error", {
                "step": step_name,
                "error": err_msg,
            })

    def _generate_profiler_summary(self, session: PipelineSession, context: dict) -> str:
        """Auto-generate a data profile from the DataFrame — guaranteed to work."""
        import numpy as np
        df = context["dataframe"]
        rows, cols = df.shape
        numeric = df.select_dtypes(include=["number"])
        categorical = df.select_dtypes(include=["object", "category"])
        missing = df.isnull().sum()
        missing_cols = missing[missing > 0]
        target = context.get("target_column")
        dataset_ctx = context.get("dataset_context", "")

        parts = [f"### Dataset Overview",
                 f"- **Dimensions:** {rows:,} rows x {cols} columns",
                 f"- **Numeric columns ({len(numeric.columns)}):** {', '.join(numeric.columns.tolist())}",
                 f"- **Categorical columns ({len(categorical.columns)}):** {', '.join(categorical.columns.tolist())}",
                 f"- **Memory:** ~{df.memory_usage(deep=True).sum() / 1024 / 1024:.1f} MB"]

        parts.append("\n### Column Details")
        for col in df.columns:
            dtype = str(df[col].dtype)
            nunique = df[col].nunique()
            miss = int(missing.get(col, 0))
            miss_pct = f"{miss/rows*100:.1f}%" if miss > 0 else "0%"
            parts.append(f"- **{col}** ({dtype}) — {nunique} unique, {miss_pct} missing")

        parts.append("\n### Data Quality")
        if len(missing_cols) == 0:
            parts.append("- No missing values detected. **Quality: Good**")
        else:
            for col, count in missing_cols.items():
                pct = count / rows * 100
                severity = "minor" if pct < 5 else "moderate" if pct < 20 else "severe"
                parts.append(f"- **{col}**: {count} missing ({pct:.1f}%) — {severity}")
        dups = df.duplicated().sum()
        if dups > 0:
            parts.append(f"- **Duplicates:** {dups} exact duplicate rows ({dups/rows*100:.1f}%)")

        if len(numeric.columns) > 0:
            parts.append("\n### Key Statistics")
            stats = numeric.describe().round(2)
            for col in list(numeric.columns)[:6]:
                parts.append(f"- **{col}**: mean={stats[col]['mean']}, std={stats[col]['std']}, "
                           f"min={stats[col]['min']}, max={stats[col]['max']}")

        if target:
            parts.append(f"\n### Target Column: `{target}`")
            if df[target].nunique() <= 20:
                dist = df[target].value_counts()
                parts.append(f"- **Type:** Classification ({df[target].nunique()} classes)")
                for val, count in dist.head(10).items():
                    parts.append(f"  - {val}: {count} ({count/rows*100:.1f}%)")
            else:
                parts.append(f"- **Type:** Regression")
                parts.append(f"- mean={df[target].mean():.2f}, median={df[target].median():.2f}, std={df[target].std():.2f}")

        if dataset_ctx:
            parts.append(f"\n### Domain Context\n{dataset_ctx[:500]}")

        return "\n".join(parts)

    def _make_emitter(self, session: PipelineSession):
        async def emit(event_type: str, data: dict):
            await event_bus.emit(session.session_id, event_type, data)
        return emit
