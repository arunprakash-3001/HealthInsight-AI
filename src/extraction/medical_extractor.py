from __future__ import annotations

import re
from typing import Iterable

from src.extraction.schemas import MedicalTest, ReportRecord
from src.utils.storage import timestamp_id


PATIENT_PATTERNS = {
    "patient_name": [r"(?:patient\s*name|name)\s*[:\-]\s*([A-Za-z .]+)"],
    "patient_age": [r"(?:age)\s*[:\-]\s*(\d{1,3})"],
    "doctor_remarks": [r"(?:remarks|doctor\s*remarks|impression)\s*[:\-]\s*(.+)"],
}

KNOWN_TESTS = [
    "Hemoglobin",
    "HbA1c",
    "Glucose",
    "Fasting Blood Sugar",
    "Total Cholesterol",
    "HDL",
    "LDL",
    "Triglycerides",
    "Creatinine",
    "Urea",
    "TSH",
    "Vitamin D",
    "Platelet Count",
    "WBC",
    "RBC",
]


def extract_medical_record(text: str, metadata: dict | None = None) -> ReportRecord:
    clean_text = text.replace("\r", "\n")
    record = ReportRecord(
        report_id=timestamp_id(),
        patient_name=_first_match(clean_text, PATIENT_PATTERNS["patient_name"]) or "Unknown",
        patient_age=_first_match(clean_text, PATIENT_PATTERNS["patient_age"]) or "Unknown",
        doctor_remarks=_first_match(clean_text, PATIENT_PATTERNS["doctor_remarks"]) or "",
        metadata=metadata or {},
        raw_text=text,
    )
    record.tests = list(_extract_tests(clean_text))
    return record


def _first_match(text: str, patterns: list[str]) -> str | None:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return None


def _extract_tests(text: str) -> Iterable[MedicalTest]:
    seen: set[str] = set()
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    generic = re.compile(
        r"^(?P<test>[A-Za-z][A-Za-z0-9 /()%.-]{2,40})\s+"
        r"(?P<value>[<>]?\d+(?:\.\d+)?)\s*"
        r"(?P<unit>[A-Za-z/%µμ.\d]+)?\s*"
        r"(?P<range>\d+(?:\.\d+)?\s*[-–]\s*\d+(?:\.\d+)?)?",
        re.IGNORECASE,
    )

    for line in lines:
        normalized_line = re.sub(r"\s+", " ", line)
        known_result = _extract_known_test(normalized_line, seen)
        if known_result:
            yield known_result
            continue

        match = generic.search(normalized_line)
        if match:
            test = _clean_test_name(match.group("test"))
            if _looks_like_test(test):
                key = test.lower()
                if key not in seen:
                    seen.add(key)
                    value = match.group("value") or ""
                    unit = match.group("unit") or ""
                    ref_range = match.group("range") or ""
                    yield MedicalTest(test=test, value=value, unit=unit, range=ref_range, status=classify_status(value, ref_range))


def _extract_known_test(line: str, seen: set[str]) -> MedicalTest | None:
    for known in KNOWN_TESTS:
        pattern = rf"{re.escape(known)}\s*[:\-]?\s*(?P<value>[<>]?\d+(?:\.\d+)?)\s*(?P<unit>[A-Za-z/%µμ.\d]+)?(?:\s*(?P<range>\d+(?:\.\d+)?\s*[-–]\s*\d+(?:\.\d+)?))?"
        known_match = re.search(pattern, line, flags=re.IGNORECASE)
        if known_match and known.lower() not in seen:
            seen.add(known.lower())
            value = known_match.group("value") or ""
            ref_range = known_match.group("range") or ""
            return MedicalTest(
                test=known,
                value=value,
                unit=known_match.group("unit") or "",
                range=ref_range,
                status=classify_status(value, ref_range),
            )
    return None


def _clean_test_name(name: str) -> str:
    return re.sub(r"\s+", " ", name).strip(" :-")


def _looks_like_test(name: str) -> bool:
    lower = name.lower()
    blocked = {"patient", "age", "name", "date", "report", "lab"}
    return lower not in blocked and not lower.startswith(("patient", "doctor", "sample", "date"))


def classify_status(value: str, ref_range: str) -> str:
    if not value or not ref_range:
        return "unknown"
    number_match = re.search(r"[<>]?(\d+(?:\.\d+)?)", value)
    range_match = re.search(r"(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)", ref_range)
    if not number_match or not range_match:
        return "unknown"
    number = float(number_match.group(1))
    low = float(range_match.group(1))
    high = float(range_match.group(2))
    if number < low:
        return "low"
    if number > high:
        return "high"
    return "normal"
