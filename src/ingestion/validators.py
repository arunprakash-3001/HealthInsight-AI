from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.utils.constants import MAX_UPLOAD_MB, SUPPORTED_EXTENSIONS


@dataclass
class ValidationResult:
    valid: bool
    message: str
    extension: str = ""


def validate_upload(filename: str, size_bytes: int) -> ValidationResult:
    if not filename:
        return ValidationResult(False, "Missing filename.")
    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        return ValidationResult(False, f"Unsupported file type: {extension or 'unknown'}.", extension)
    if size_bytes <= 0:
        return ValidationResult(False, "The uploaded file is empty.", extension)
    max_bytes = MAX_UPLOAD_MB * 1024 * 1024
    if size_bytes > max_bytes:
        return ValidationResult(False, f"File is larger than {MAX_UPLOAD_MB} MB.", extension)
    return ValidationResult(True, "File validation passed.", extension)

