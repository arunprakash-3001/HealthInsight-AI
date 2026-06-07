from src.extraction.medical_extractor import classify_status, extract_medical_record


def test_extract_medical_record_from_sample_text():
    text = """
    Patient Name: Priya Sharma
    Age: 34
    Hemoglobin 13.5 g/dL 12-16
    Glucose 108 mg/dL 70-99
    Doctor Remarks: Review with physician.
    """
    record = extract_medical_record(text)

    assert record.patient_name == "Priya Sharma"
    assert record.patient_age == "34"
    assert len(record.tests) >= 2
    assert any(test.test == "Hemoglobin" and test.status == "normal" for test in record.tests)
    assert any(test.test == "Glucose" and test.status == "high" for test in record.tests)


def test_classify_status_handles_ranges():
    assert classify_status("13.5", "12-16") == "normal"
    assert classify_status("5", "12-16") == "low"
    assert classify_status("20", "12-16") == "high"
    assert classify_status("20", "") == "unknown"

