# Testing Documentation

Run tests from the project root:

```bash
pytest
```

## Coverage Areas

- File validation for supported and unsupported formats
- Medical data extraction from representative report text
- Normal/abnormal classification and health score logic
- RAG fallback behavior when Ollama or Chroma dependencies are unavailable
- Summary report generation from structured data

## Sample Inputs

`data/sample_report.txt` contains a synthetic medical report for local testing. It does not contain real patient data.

