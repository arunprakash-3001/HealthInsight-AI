from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class MedicalTest:
    test: str
    value: str
    unit: str = ""
    range: str = ""
    status: str = "unknown"
    explanation: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ReportRecord:
    report_id: str
    patient_name: str = "Unknown"
    patient_age: str = "Unknown"
    doctor_remarks: str = ""
    tests: list[MedicalTest] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    raw_text: str = ""

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["tests"] = [test.to_dict() for test in self.tests]
        return data

