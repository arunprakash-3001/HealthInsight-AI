from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    project_root: Path = Path(__file__).resolve().parents[2]

    # Ollama Models
    ollama_model: str = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
    ollama_embed_model: str = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")

    # Directories
    chroma_dir: Path = Path(os.getenv("CHROMA_DIR", "vectorstore"))
    upload_dir: Path = Path("uploads")
    data_dir: Path = Path("data")
    report_dir: Path = Path("reports")

    # Tesseract OCR Path
    tesseract_cmd: str = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    def resolve(self, path: Path) -> Path:
        return path if path.is_absolute() else self.project_root / path


settings = Settings()


def ensure_directories() -> None:
    for path in (
        settings.upload_dir,
        settings.data_dir,
        settings.report_dir,
        settings.chroma_dir,
    ):
        settings.resolve(path).mkdir(parents=True, exist_ok=True)