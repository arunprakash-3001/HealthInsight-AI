from src.analytics.health_metrics import health_score, normal_abnormal_counts
from src.extraction.schemas import MedicalTest, ReportRecord


def test_health_score_and_counts():
    record = ReportRecord(
        report_id="report_test",
        tests=[
            MedicalTest(test="Hemoglobin", value="13.5", range="12-16", status="normal"),
            MedicalTest(test="Glucose", value="108", range="70-99", status="high"),
            MedicalTest(test="Vitamin D", value="30", status="unknown"),
        ],
    )

    counts = normal_abnormal_counts(record)

    assert counts["normal"] == 1
    assert counts["high"] == 1
    assert counts["abnormal"] == 1
    assert counts["unknown"] == 1
    assert health_score(record) == 50

