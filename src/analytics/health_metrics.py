from __future__ import annotations

import pandas as pd

from src.extraction.schemas import ReportRecord


def tests_to_dataframe(record: ReportRecord) -> pd.DataFrame:
    rows = [test.to_dict() for test in record.tests]
    if not rows:
        return pd.DataFrame(columns=["test", "value", "unit", "range", "status", "explanation"])
    return pd.DataFrame(rows)


def normal_abnormal_counts(record: ReportRecord) -> dict[str, int]:
    counts = {"normal": 0, "low": 0, "high": 0, "unknown": 0}
    for test in record.tests:
        counts[test.status] = counts.get(test.status, 0) + 1
    counts["abnormal"] = counts.get("low", 0) + counts.get("high", 0)
    return counts


def health_score(record: ReportRecord) -> int:
    counts = normal_abnormal_counts(record)
    total_known = counts["normal"] + counts["abnormal"]
    if total_known == 0:
        return 50
    score = int(round((counts["normal"] / total_known) * 100))
    return max(0, min(100, score))


def compare_reports(records: list[ReportRecord]) -> pd.DataFrame:
    rows = []
    for record in records:
        for test in record.tests:
            rows.append(
                {
                    "report_id": record.report_id,
                    "test": test.test,
                    "value": _to_float(test.value),
                    "unit": test.unit,
                    "status": test.status,
                }
            )
    return pd.DataFrame(rows)


def indicator_summary(record: ReportRecord) -> list[str]:
    messages = []
    for test in record.tests:
        if test.status == "high":
            messages.append(f"{test.test} is above the listed reference range.")
        elif test.status == "low":
            messages.append(f"{test.test} is below the listed reference range.")
    return messages or ["No extracted values were clearly outside their listed reference ranges."]


def _to_float(value: str) -> float | None:
    try:
        return float(value.replace("<", "").replace(">", ""))
    except Exception:
        return None

