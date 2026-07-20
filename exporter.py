"""
Excel exporter — writes all verified jobs to a formatted, sortable workbook.

Columns (in order):
  Match %, Job Title, Company, Location, Salary, Date Posted, Source,
  Apply Link, Link Status, Match Summary, Strengths, Gaps,
  Interview Questions, Application Tips, Full Job Description
"""

import os
from datetime import datetime

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


_HEADERS = [
    "Match %",
    "Job Title",
    "Company",
    "Location",
    "Salary",
    "Date Posted",
    "Source",
    "Apply Link",
    "Link Status",
    "Link Verification Detail",
    "Match Summary",
    "Strengths",
    "Gaps",
    "Interview Questions",
    "Application Tips",
    "Full Job Description",
]

# (header bg, header font, row fill for green/amber/red)
_HEADER_BG = "1F4E79"
_GREEN     = "C6EFCE"
_AMBER     = "FFEB9C"
_RED       = "FFC7CE"

# Column widths in characters
_COL_WIDTHS = [
    10, 35, 28, 22, 22, 14, 22, 50, 16, 45,
    45, 40, 35, 60, 45, 80,
]


def export_to_excel(jobs: list[dict], output_dir: str) -> str:
    os.makedirs(output_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    filepath = os.path.join(output_dir, f"jobs_{stamp}.xlsx")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Job Matches"

    # --- Header row ---
    header_fill = PatternFill(start_color=_HEADER_BG, end_color=_HEADER_BG, fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=11)

    for col, h in enumerate(_HEADERS, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    ws.row_dimensions[1].height = 32
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    # --- Sort by match % descending ---
    sorted_jobs = sorted(jobs, key=lambda j: j.get("match_percentage", 0), reverse=True)

    for row_idx, job in enumerate(sorted_jobs, 2):
        pct = job.get("match_percentage", 0)
        color = _GREEN if pct >= 75 else (_AMBER if pct >= 50 else _RED)
        row_fill = PatternFill(start_color=color, end_color=color, fill_type="solid")

        url = job.get("url", "")
        link_ok = job.get("link_verified", False)
        link_status = "✓ Verified" if link_ok else "✗ Not Verified"

        row_values = [
            f"{pct}%",
            job.get("title", ""),
            job.get("company", ""),
            job.get("location", ""),
            job.get("salary", "Not specified"),
            job.get("date_posted", ""),
            job.get("source", ""),
            url,
            link_status,
            job.get("link_verify_reason", ""),
            job.get("match_summary", ""),
            "\n".join(f"• {s}" for s in job.get("strengths", [])),
            "\n".join(f"• {g}" for g in job.get("gaps", [])),
            "\n".join(
                f"{i + 1}. {q}"
                for i, q in enumerate(job.get("interview_questions", []))
            ),
            job.get("application_tips", ""),
            job.get("description", ""),
        ]

        for col_idx, value in enumerate(row_values, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.fill = row_fill
            cell.alignment = Alignment(wrap_text=True, vertical="top")

        # Make apply link clickable
        if url:
            link_cell = ws.cell(row=row_idx, column=8)
            link_cell.hyperlink = url
            link_cell.font = Font(color="0563C1", underline="single")

        ws.row_dimensions[row_idx].height = 120

    # Column widths
    for col_idx, width in enumerate(_COL_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    wb.save(filepath)
    return filepath
