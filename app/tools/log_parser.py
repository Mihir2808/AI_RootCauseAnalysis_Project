from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass


LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:\.\d+)?)\s+"
    r"(?P<level>TRACE|DEBUG|INFO|WARN|WARNING|ERROR|FATAL|CRITICAL)\s+"
    r"(?:\[(?P<component>[^\]]+)\]\s+)?(?P<message>.*)$",
    re.IGNORECASE,
)


@dataclass
class ParsedLogLine:
    line_number: int
    raw: str
    timestamp: str | None
    level: str | None
    component: str | None
    message: str


def truncate_logs(log_text: str, max_lines: int, max_chars: int) -> tuple[str, bool]:
    lines = log_text.splitlines()
    truncated = False
    if len(lines) > max_lines:
        lines = lines[-max_lines:]
        truncated = True
    text = "\n".join(lines)
    if len(text) > max_chars:
        text = text[-max_chars:]
        truncated = True
    return text, truncated


def parse_logs(log_text: str) -> list[ParsedLogLine]:
    parsed: list[ParsedLogLine] = []
    for idx, raw in enumerate(log_text.splitlines(), start=1):
        raw = raw.strip()
        if not raw:
            continue
        match = LOG_PATTERN.match(raw)
        if match:
            parsed.append(
                ParsedLogLine(
                    line_number=idx,
                    raw=raw,
                    timestamp=match.group("timestamp"),
                    level=match.group("level").upper(),
                    component=match.group("component"),
                    message=match.group("message"),
                )
            )
        else:
            parsed.append(
                ParsedLogLine(
                    line_number=idx,
                    raw=raw,
                    timestamp=None,
                    level=None,
                    component=None,
                    message=raw,
                )
            )
    return parsed


def summarize_logs(parsed: list[ParsedLogLine]) -> dict:
    levels = Counter()
    components = Counter()
    errors: list[ParsedLogLine] = []

    for line in parsed:
        if line.level:
            levels[line.level] += 1
            if line.level in {"ERROR", "FATAL", "CRITICAL"}:
                errors.append(line)
        if line.component:
            components[line.component] += 1

    return {
        "total_lines": len(parsed),
        "level_counts": dict(levels),
        "top_components": [name for name, _ in components.most_common(5)],
        "error_lines": errors[:25],
        "error_count": len(errors),
    }


def extract_transaction_ids(log_text: str) -> list[str]:
    patterns = [
        r"transaction[_-]?id[=:\s]+([A-Za-z0-9\-_]+)",
        r"TRANSACTION_ID[,=:\s]+([A-Za-z0-9\-_]+)",
        r"txnId[=:\s]+([A-Za-z0-9\-_]+)",
    ]
    found: list[str] = []
    for pattern in patterns:
        found.extend(re.findall(pattern, log_text, flags=re.IGNORECASE))
    return list(dict.fromkeys(found))[:5]
