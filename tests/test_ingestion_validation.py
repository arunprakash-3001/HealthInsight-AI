from src.ingestion.validators import validate_upload


def test_validate_upload_accepts_supported_pdf():
    result = validate_upload("report.pdf", 1024)

    assert result.valid is True
    assert result.extension == ".pdf"


def test_validate_upload_rejects_empty_and_unsupported_files():
    assert validate_upload("report.exe", 1024).valid is False
    assert validate_upload("report.pdf", 0).valid is False

