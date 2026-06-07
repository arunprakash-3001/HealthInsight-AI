from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from src.ingestion.validators import validate_upload
from src.utils.config import settings
from src.utils.storage import slugify_filename


@dataclass
class IngestedDocument:
    file_path: Path
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


def save_uploaded_file(uploaded_file: Any) -> Path:
    name = slugify_filename(uploaded_file.name)
    target = settings.resolve(settings.upload_dir) / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(uploaded_file.getbuffer())
    return target


def ingest_file(path: Path) -> IngestedDocument:
    size = path.stat().st_size if path.exists() else 0
    validation = validate_upload(path.name, size)
    if not validation.valid:
        raise ValueError(validation.message)

    extension = validation.extension
    warnings: list[str] = []
    metadata = {"filename": path.name, "extension": extension, "size_bytes": size}

    try:
        if extension == ".pdf":
            text, pdf_meta, pdf_warnings = _extract_pdf(path)
            metadata.update(pdf_meta)
            warnings.extend(pdf_warnings)
        else:
            text, image_meta = _ocr_image(path)
            metadata.update(image_meta)
    except Exception as exc:
        raise ValueError(f"Could not process file: {exc}") from exc

    text = " ".join(text.split())
    if not text:
        raise ValueError("No readable text was found. Try a clearer scan or install/configure Tesseract OCR.")

    return IngestedDocument(file_path=path, text=text, metadata=metadata, warnings=warnings)


def _extract_pdf(path: Path) -> tuple[str, dict[str, Any], list[str]]:
    warnings: list[str] = []
    text_parts: list[str] = []
    metadata: dict[str, Any] = {}

    try:
        import fitz  # PyMuPDF

        with fitz.open(path) as doc:
            metadata["page_count"] = doc.page_count
            metadata["pdf_metadata"] = dict(doc.metadata or {})
            for page in doc:
                text_parts.append(page.get_text("text"))
    except Exception as exc:
        warnings.append(f"PyMuPDF extraction failed: {exc}")

    if not " ".join(text_parts).strip():
        try:
            import pdfplumber

            with pdfplumber.open(path) as pdf:
                metadata["page_count"] = len(pdf.pages)
                for page in pdf.pages:
                    text_parts.append(page.extract_text() or "")
        except Exception as exc:
            warnings.append(f"pdfplumber extraction failed: {exc}")

    if not " ".join(text_parts).strip():
        ocr_text, ocr_meta = _ocr_pdf_pages(path)
        metadata.update(ocr_meta)
        text_parts.append(ocr_text)

    return "\n".join(text_parts), metadata, warnings


def _ocr_pdf_pages(path: Path) -> tuple[str, dict[str, Any]]:
    import fitz
    import pytesseract
    from PIL import Image

    if settings.tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd

    text_parts: list[str] = []
    with fitz.open(path) as doc:
        for page in doc:
            pix = page.get_pixmap(dpi=200)
            image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            text_parts.append(pytesseract.image_to_string(image))
    return "\n".join(text_parts), {"ocr_used": True}


def _ocr_image(path: Path) -> tuple[str, dict[str, Any]]:
    import pytesseract
    from PIL import Image

    if settings.tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd

    with Image.open(path) as image:
        text = pytesseract.image_to_string(image)
        metadata = {"image_size": image.size, "image_mode": image.mode, "ocr_used": True}
    return text, metadata

