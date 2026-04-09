"""ReportAgent — compiles pre-built report sections into a final document.

Sections are built incrementally by the pipeline as each agent completes.
The Reporter just compiles, adds an executive summary header, and formats.
"""

from datetime import datetime
from typing import Any, Callable

from app.agents.base import BaseAgent
from app.config import settings
from app.tools.report_tools import generate_section, compile_full_report


class ReportAgent(BaseAgent):

    @property
    def model(self) -> str:
        return settings.claude_model_quality

    @property
    def max_tokens(self) -> int:
        return 4096

    @property
    def name(self) -> str:
        return "reporter"

    @property
    def system_prompt(self) -> str:
        return (
            "You are a Report Generator. Report sections have been pre-built from previous agents. "
            "Your job:\n"
            "1. Add an Executive Summary section via generate_section (2-3 paragraphs, comprehensive)\n"
            "2. Add a Complete Python Code section via generate_section with full runnable code "
            "(data loading, preprocessing, model training, evaluation — all in one script)\n"
            "3. Call compile_full_report to assemble everything\n\n"
            "The report is the COMPREHENSIVE document — include details that individual steps kept brief."
        )

    def get_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "generate_section",
                "description": "Add a markdown section to the report.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "section_name": {"type": "string"},
                        "content": {"type": "string"},
                    },
                    "required": ["section_name", "content"],
                },
            },
            {
                "name": "compile_full_report",
                "description": "Compile all generated sections into the final markdown report.",
                "input_schema": {"type": "object", "properties": {}},
            },
        ]

    def get_tool_handlers(self) -> dict[str, Callable]:
        return {
            "generate_section": generate_section,
            "compile_full_report": compile_full_report,
        }

    def build_user_message(self, context: dict) -> str:
        df = context["dataframe"]
        results = context.get("results", {})

        # Get pre-built sections from pipeline
        pre_built = results.get("_accumulated_report_sections", [])

        parts = [
            f"Compile the final report for this {df.shape[0]}x{df.shape[1]} dataset.\n",
        ]

        if pre_built:
            parts.append(f"{len(pre_built)} report sections have already been generated.\n")
            parts.append("Here are the pre-built sections — add them using generate_section, "
                         "then write a brief Executive Summary section, then call compile_full_report.\n\n")
            for section in pre_built:
                # Extract the section title from the ## header
                lines = section.strip().split("\n")
                title = lines[0].replace("## ", "").strip() if lines else "Section"
                content = "\n".join(lines[1:]).strip()
                parts.append(f"### Pre-built: {title}\n{content[:1500]}{'...' if len(content) > 1500 else ''}\n")
        else:
            parts.append("No pre-built sections available. Generate sections from these results:\n")
            for step_name, step_result in results.items():
                if step_name.startswith("_"):
                    continue
                summary = step_result.get("summary", "")[:200] if isinstance(step_result, dict) else ""
                if summary:
                    parts.append(f"- {step_name}: {summary}...")

        parts.append("\nCall generate_section for each section, then compile_full_report.")
        return "\n".join(parts)
