"""Generate a professional Excel report from all pipeline results."""

import io
import base64
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


# BMS-inspired styling
PURPLE = "BE2BBB"
DARK_GRAY = "3C3C3C"
MID_GRAY = "5E6167"
LIGHT_GRAY = "F0EFED"
WHITE = "FFFFFF"
GREEN = "3BB89E"
RED = "8B4049"
AMBER = "C49A6C"

HEADER_FONT = Font(name="Trebuchet MS", size=11, bold=True, color=WHITE)
HEADER_FILL = PatternFill(start_color=PURPLE, end_color=PURPLE, fill_type="solid")
SUBHEADER_FONT = Font(name="Trebuchet MS", size=10, bold=True, color=DARK_GRAY)
SUBHEADER_FILL = PatternFill(start_color=LIGHT_GRAY, end_color=LIGHT_GRAY, fill_type="solid")
BODY_FONT = Font(name="Trebuchet MS", size=10, color=MID_GRAY)
TITLE_FONT = Font(name="Trebuchet MS", size=14, bold=True, color=PURPLE)
THIN_BORDER = Border(
    left=Side(style="thin", color=LIGHT_GRAY),
    right=Side(style="thin", color=LIGHT_GRAY),
    top=Side(style="thin", color=LIGHT_GRAY),
    bottom=Side(style="thin", color=LIGHT_GRAY),
)


def _style_header_row(ws, row, num_cols):
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER


def _style_body_row(ws, row, num_cols, alt=False):
    fill = PatternFill(start_color=LIGHT_GRAY, end_color=LIGHT_GRAY, fill_type="solid") if alt else None
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = BODY_FONT
        cell.alignment = Alignment(vertical="top", wrap_text=True)
        cell.border = THIN_BORDER
        if fill:
            cell.fill = fill


def _auto_width(ws, min_width=12, max_width=50):
    for col_cells in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col_cells[0].column)
        for cell in col_cells:
            if cell.value:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = min(max(max_len + 2, min_width), max_width)


def generate_excel_report(context: dict, results: dict) -> str:
    """Generate Excel report and return as base64-encoded string."""
    wb = Workbook()

    df = context.get("dataframe")
    filename = context.get("filename", "dataset")
    target = context.get("target_column")

    # ── Sheet 1: Executive Summary ──
    ws = wb.active
    ws.title = "Executive Summary"
    ws.cell(row=1, column=1, value="DataPilot Analysis Report").font = TITLE_FONT
    ws.cell(row=2, column=1, value=f"Dataset: {filename}").font = SUBHEADER_FONT
    ws.cell(row=3, column=1, value=f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}").font = BODY_FONT
    ws.cell(row=4, column=1, value=f"Rows: {df.shape[0]:,} | Columns: {df.shape[1]}").font = BODY_FONT
    if target:
        ws.cell(row=5, column=1, value=f"Target: {target}").font = BODY_FONT

    # Executive summary text
    biz = results.get("business_interpreter", {})
    row = 7
    if biz.get("executive_summary"):
        ws.cell(row=row, column=1, value="Executive Summary").font = SUBHEADER_FONT
        row += 1
        for line in biz["executive_summary"].split("\n"):
            if line.strip():
                ws.cell(row=row, column=1, value=line.strip()).font = BODY_FONT
                row += 1

    # Key findings
    findings = biz.get("key_findings", [])
    if findings:
        row += 1
        ws.cell(row=row, column=1, value="Key Findings").font = SUBHEADER_FONT
        row += 1
        headers = ["Finding", "Business Impact", "Action", "Priority"]
        for c, h in enumerate(headers, 1):
            ws.cell(row=row, column=c, value=h)
        _style_header_row(ws, row, 4)
        row += 1
        for i, f in enumerate(findings):
            ws.cell(row=row, column=1, value=f.get("finding", ""))
            ws.cell(row=row, column=2, value=f.get("business_impact", ""))
            ws.cell(row=row, column=3, value=f.get("recommended_action", ""))
            ws.cell(row=row, column=4, value=f.get("priority", ""))
            _style_body_row(ws, row, 4, alt=i % 2 == 1)
            row += 1

    # KPIs
    kpis = biz.get("suggested_kpis", [])
    if kpis:
        row += 1
        ws.cell(row=row, column=1, value="Suggested KPIs").font = SUBHEADER_FONT
        row += 1
        headers = ["KPI", "Description", "Current", "Target"]
        for c, h in enumerate(headers, 1):
            ws.cell(row=row, column=c, value=h)
        _style_header_row(ws, row, 4)
        row += 1
        for i, k in enumerate(kpis):
            ws.cell(row=row, column=1, value=k.get("kpi_name", ""))
            ws.cell(row=row, column=2, value=k.get("description", ""))
            ws.cell(row=row, column=3, value=k.get("current_value", ""))
            ws.cell(row=row, column=4, value=k.get("target", ""))
            _style_body_row(ws, row, 4, alt=i % 2 == 1)
            row += 1

    _auto_width(ws)

    # ── Sheet 2: Data Profile ──
    ws2 = wb.create_sheet("Data Profile")
    ws2.cell(row=1, column=1, value="Data Profile").font = TITLE_FONT
    headers = ["Column", "Type", "Unique Values", "Missing", "Missing %", "Mean", "Std", "Min", "Max"]
    row = 3
    for c, h in enumerate(headers, 1):
        ws2.cell(row=row, column=c, value=h)
    _style_header_row(ws2, row, len(headers))
    row += 1
    for i, col in enumerate(df.columns):
        ws2.cell(row=row, column=1, value=col)
        ws2.cell(row=row, column=2, value=str(df[col].dtype))
        ws2.cell(row=row, column=3, value=int(df[col].nunique()))
        miss = int(df[col].isnull().sum())
        ws2.cell(row=row, column=4, value=miss)
        ws2.cell(row=row, column=5, value=f"{miss/len(df)*100:.1f}%")
        if df[col].dtype in ("float64", "int64"):
            ws2.cell(row=row, column=6, value=round(float(df[col].mean()), 2) if df[col].notna().any() else "")
            ws2.cell(row=row, column=7, value=round(float(df[col].std()), 2) if df[col].notna().any() else "")
            ws2.cell(row=row, column=8, value=round(float(df[col].min()), 2) if df[col].notna().any() else "")
            ws2.cell(row=row, column=9, value=round(float(df[col].max()), 2) if df[col].notna().any() else "")
        _style_body_row(ws2, row, len(headers), alt=i % 2 == 1)
        row += 1
    _auto_width(ws2)

    # ── Sheet 3: Insights ──
    insights_data = results.get("insights", {}).get("insights", [])
    if insights_data:
        ws3 = wb.create_sheet("Insights")
        ws3.cell(row=1, column=1, value="Key Insights").font = TITLE_FONT
        headers = ["#", "Title", "Description", "Importance", "Category", "Supporting Data"]
        row = 3
        for c, h in enumerate(headers, 1):
            ws3.cell(row=row, column=c, value=h)
        _style_header_row(ws3, row, len(headers))
        row += 1
        for i, ins in enumerate(insights_data, 1):
            ws3.cell(row=row, column=1, value=i)
            ws3.cell(row=row, column=2, value=ins.get("title", ""))
            ws3.cell(row=row, column=3, value=ins.get("description", ""))
            ws3.cell(row=row, column=4, value=ins.get("importance", ""))
            ws3.cell(row=row, column=5, value=ins.get("category", ""))
            ws3.cell(row=row, column=6, value=ins.get("supporting_data", ""))
            _style_body_row(ws3, row, len(headers), alt=i % 2 == 0)
            row += 1
        _auto_width(ws3)

    # ── Sheet 4: Anomalies ──
    anomalies = results.get("anomaly_detection", {}).get("anomalies", [])
    if anomalies:
        ws4 = wb.create_sheet("Anomalies")
        ws4.cell(row=1, column=1, value="Detected Anomalies").font = TITLE_FONT
        headers = ["Title", "Description", "Severity", "Column", "Affected Rows", "Recommendation"]
        row = 3
        for c, h in enumerate(headers, 1):
            ws4.cell(row=row, column=c, value=h)
        _style_header_row(ws4, row, len(headers))
        row += 1
        for i, a in enumerate(anomalies):
            ws4.cell(row=row, column=1, value=a.get("title", ""))
            ws4.cell(row=row, column=2, value=a.get("description", ""))
            ws4.cell(row=row, column=3, value=a.get("severity", ""))
            ws4.cell(row=row, column=4, value=a.get("affected_column", ""))
            ws4.cell(row=row, column=5, value=a.get("affected_rows", ""))
            ws4.cell(row=row, column=6, value=a.get("recommendation", ""))
            _style_body_row(ws4, row, len(headers), alt=i % 2 == 1)
            row += 1
        _auto_width(ws4)

    # ── Sheet 5: Feature Engineering ──
    suggestions = results.get("feature_engineer", {}).get("suggestions", [])
    if suggestions:
        ws5 = wb.create_sheet("Feature Engineering")
        ws5.cell(row=1, column=1, value="Feature Engineering Suggestions").font = TITLE_FONT
        headers = ["Title", "Description", "Priority", "Category", "Python Code"]
        row = 3
        for c, h in enumerate(headers, 1):
            ws5.cell(row=row, column=c, value=h)
        _style_header_row(ws5, row, len(headers))
        row += 1
        for i, s in enumerate(suggestions):
            ws5.cell(row=row, column=1, value=s.get("title", ""))
            ws5.cell(row=row, column=2, value=s.get("description", ""))
            ws5.cell(row=row, column=3, value=s.get("priority", ""))
            ws5.cell(row=row, column=4, value=s.get("category", ""))
            ws5.cell(row=row, column=5, value=s.get("python_code", ""))
            _style_body_row(ws5, row, len(headers), alt=i % 2 == 1)
            row += 1
        _auto_width(ws5)

    # ── Sheet 6: Model Recommendations ──
    recs = results.get("model_recommender", {}).get("recommendations", [])
    if recs:
        ws6 = wb.create_sheet("Model Recommendations")
        ws6.cell(row=1, column=1, value="Model Recommendations").font = TITLE_FONT
        headers = ["Rank", "Model", "Reasoning", "Expected Performance", "Caveats", "Python Code"]
        row = 3
        for c, h in enumerate(headers, 1):
            ws6.cell(row=row, column=c, value=h)
        _style_header_row(ws6, row, len(headers))
        row += 1
        for i, r in enumerate(recs):
            ws6.cell(row=row, column=1, value=r.get("rank", ""))
            ws6.cell(row=row, column=2, value=r.get("model_name", ""))
            ws6.cell(row=row, column=3, value=r.get("reasoning", ""))
            ws6.cell(row=row, column=4, value=r.get("expected_performance", ""))
            ws6.cell(row=row, column=5, value=r.get("caveats", ""))
            ws6.cell(row=row, column=6, value=r.get("python_code", ""))
            _style_body_row(ws6, row, len(headers), alt=i % 2 == 1)
            row += 1
        _auto_width(ws6)

    # ── Sheet 7: Data Preview ──
    ws7 = wb.create_sheet("Data Preview")
    ws7.cell(row=1, column=1, value="Data Preview (First 50 Rows)").font = TITLE_FONT
    preview = df.head(50)
    row = 3
    for c, col_name in enumerate(preview.columns, 1):
        ws7.cell(row=row, column=c, value=col_name)
    _style_header_row(ws7, row, len(preview.columns))
    row += 1
    for i, (_, data_row) in enumerate(preview.iterrows()):
        for c, val in enumerate(data_row, 1):
            cell_val = val if not (isinstance(val, float) and val != val) else ""
            ws7.cell(row=row, column=c, value=cell_val)
        _style_body_row(ws7, row, len(preview.columns), alt=i % 2 == 1)
        row += 1
    _auto_width(ws7, min_width=10, max_width=25)

    # Save to bytes and encode as base64
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("utf-8")
