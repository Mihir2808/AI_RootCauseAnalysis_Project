from __future__ import annotations

import json
from dataclasses import dataclass

from app.config import PROJECT_ROOT


TEST_LOGS_DIR = PROJECT_ROOT / "tests" / "logs"


@dataclass
class SampleLog:
    id: str
    title: str
    category: str
    service: str
    filename: str
    content: str


def _load_index() -> list[dict]:
    index_path = TEST_LOGS_DIR / "index.json"
    if not index_path.exists():
        return []
    return json.loads(index_path.read_text(encoding="utf-8"))


def list_sample_logs() -> list[SampleLog]:
    logs: list[SampleLog] = []
    for entry in _load_index():
        log_id = entry["id"]
        file_path = TEST_LOGS_DIR / f"{log_id}.log"
        if not file_path.exists():
            continue
        logs.append(
            SampleLog(
                id=log_id,
                title=entry.get("title", log_id),
                category=entry.get("category", "UNKNOWN"),
                service=entry.get("service", "unknown-service"),
                filename=file_path.name,
                content=file_path.read_text(encoding="utf-8"),
            )
        )
    return logs


def get_sample_log(log_id: str) -> SampleLog:
    for log in list_sample_logs():
        if log.id == log_id or log.filename == log_id:
            return log
    raise FileNotFoundError(f"Test log not found: {log_id}")
