"""Report generation tools for compiling analysis results into markdown."""

import json
from datetime import datetime


async def generate_section(input_data: dict, context: dict, results: dict) -> str:
    """Store a markdown section in the report."""
    try:
        section_name = input_data.get("section_name")
        content = input_data.get("content")

        if not section_name:
            return "Error: 'section_name' parameter is required."
        if not content:
            return "Error: 'content' parameter is required."

        if "report_sections" not in results:
            results["report_sections"] = []

        section = {
            "section_name": section_name,
            "content": content,
        }
        results["report_sections"].append(section)

        return f"Section '{section_name}' added to report ({len(content)} characters)."
    except Exception as e:
        return f"Error generating section: {str(e)}"


async def compile_full_report(input_data: dict, context: dict, results: dict) -> str:
    """Compile all report sections into a full markdown report."""
    try:
        sections = results.get("report_sections", [])

        if not sections:
            return "Error: no report sections found. Use generate_section first."

        # Build report header
        report_parts = []
        report_parts.append("# Data Science Analysis Report")
        report_parts.append(f"\n*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")

        # Table of contents
        report_parts.append("## Table of Contents\n")
        for i, section in enumerate(sections, 1):
            anchor = section["section_name"].lower().replace(" ", "-").replace(".", "")
            report_parts.append(f"{i}. [{section['section_name']}](#{anchor})")
        report_parts.append("")

        # Add a horizontal rule
        report_parts.append("---\n")

        # Add each section
        for section in sections:
            report_parts.append(f"## {section['section_name']}\n")
            report_parts.append(section["content"])
            report_parts.append("\n---\n")

        # Add summary footer with dataset info
        df = context.get("dataframe")
        if df is not None:
            report_parts.append("## Dataset Summary\n")
            report_parts.append(f"- **Rows**: {len(df)}")
            report_parts.append(f"- **Columns**: {len(df.columns)}")
            report_parts.append(f"- **Column Names**: {', '.join(df.columns.tolist())}")

            num_cols = df.select_dtypes(include=["number"]).columns.tolist()
            cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
            report_parts.append(f"- **Numeric Columns**: {len(num_cols)}")
            report_parts.append(f"- **Categorical Columns**: {len(cat_cols)}")
            report_parts.append("")

        # Add info about trained models if available
        trained_models = results.get("trained_models", {})
        if trained_models:
            report_parts.append("## Trained Models\n")
            for model_name in trained_models:
                if model_name.startswith(("X_", "y_")):
                    continue
                report_parts.append(f"- {model_name}")
            report_parts.append("")

        # Add visualizations summary
        visualizations = results.get("visualizations", [])
        if visualizations:
            report_parts.append(f"## Visualizations\n")
            report_parts.append(f"Total visualizations generated: {len(visualizations)}\n")
            for i, viz in enumerate(visualizations, 1):
                report_parts.append(f"{i}. **{viz.get('chart_type', 'chart')}**: {viz.get('description', '')}")
            report_parts.append("")

        full_report = "\n".join(report_parts)
        results["full_report"] = full_report

        return full_report
    except Exception as e:
        return f"Error compiling report: {str(e)}"
