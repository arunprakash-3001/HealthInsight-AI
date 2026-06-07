from __future__ import annotations

from pathlib import Path

from src.extraction.schemas import ReportRecord
from src.utils.config import settings
from src.utils.constants import DISCLAIMER


def write_summary_report(record: ReportRecord, summary: str) -> Path:
    path = settings.resolve(settings.report_dir) / f"{record.report_id}_summary.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        f"# HealthInsight AI Summary - {record.report_id}",
        "",
        f"Patient: {record.patient_name}",
        f"Age: {record.patient_age}",
        "",
        "## AI Health Summary",
        summary,
        "",
        "## Extracted Tests",
    ]
    for test in record.tests:
        rows.append(f"- {test.test}: {test.value} {test.unit} | Range: {test.range or 'N/A'} | Status: {test.status}")
    rows.extend(["", f"**{DISCLAIMER}**"])
    path.write_text("\n".join(rows), encoding="utf-8")
    return path

