from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from .config import settings


def slugify_filename(name: str) -> str:
    safe = "".join(ch if ch.isalnum() or ch in ("-", "_", ".") else "_" for ch in name)
    return safe.strip("._") or "report"


def timestamp_id(prefix: str = "report") -> str:
    return f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


def save_json(payload: dict[str, Any], directory: Path, filename: str) -> Path:
    target_dir = settings.resolve(directory)
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / filename
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def list_json_reports() -> list[Path]:
    directory = settings.resolve(settings.data_dir)
    return sorted(directory.glob("report_*.json"), reverse=True)

