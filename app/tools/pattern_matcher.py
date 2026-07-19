from __future__ import annotations

import re
from pathlib import Path

from app.tools.log_parser import ParsedLogLine


PATTERN_RULES: list[tuple[str, str, list[str]]] = [
    (
        "KAFKA",
        "Kafka/EDR publishing failure",
        [r"kafka", r"edr", r"schema registry", r"producer", r"record writer"],
    ),
    (
        "DATABASE",
        "Database connectivity or query failure",
        [r"jdbc", r"sql", r"voltdb", r"connection pool", r"database"],
    ),
    (
        "NETWORK",
        "Network timeout or connectivity issue",
        [r"timeout", r"connection refused", r"socket", r"unreachable", r"503", r"504"],
    ),
    (
        "APPLICATION",
        "Application/business logic exception",
        [r"nullpointer", r"illegalstate", r"camel", r"route", r"processor", r"exception"],
    ),
    (
        "INFRASTRUCTURE",
        "Infrastructure or pod/runtime issue",
        [r"outofmemory", r"oom", r"pod", r"kubernetes", r"heap", r"gc overhead"],
    ),
    (
        "CONFIGURATION",
        "Configuration or property mismatch",
        [r"config", r"property", r"missing bean", r"failed to bind", r"yaml"],
    ),
]


def classify_by_patterns(log_text: str, error_lines: list[ParsedLogLine]) -> tuple[str, list[str]]:
    haystack = log_text.lower()
    for line in error_lines:
        haystack += "\n" + line.message.lower()

    matched: list[str] = []
    best_category = "UNKNOWN"
    best_score = 0

    for category, label, patterns in PATTERN_RULES:
        score = 0
        hits: list[str] = []
        for pattern in patterns:
            if re.search(pattern, haystack, flags=re.IGNORECASE):
                score += 1
                hits.append(label)
        if score > best_score:
            best_score = score
            best_category = category
            matched = hits

    return best_category, matched


def load_runbooks(runbooks_dir: Path) -> list[tuple[str, str]]:
    docs: list[tuple[str, str]] = []
    if not runbooks_dir.exists():
        return docs
    for path in sorted(runbooks_dir.glob("*.md")):
        docs.append((path.stem, path.read_text(encoding="utf-8")))
    return docs


def retrieve_runbooks(category: str, log_text: str, runbooks_dir: Path, limit: int = 2) -> list[tuple[str, str]]:
    docs = load_runbooks(runbooks_dir)
    if not docs:
        return []

    keywords = {
        "KAFKA": ["kafka", "edr", "producer", "topic"],
        "DATABASE": ["jdbc", "database", "voltdb", "pool"],
        "NETWORK": ["timeout", "connection", "network"],
        "APPLICATION": ["camel", "route", "exception", "processor"],
        "INFRASTRUCTURE": ["memory", "pod", "heap", "kubernetes"],
        "CONFIGURATION": ["config", "property", "yaml"],
    }.get(category, [])

    haystack = (log_text + " " + category).lower()
    scored: list[tuple[int, str, str]] = []
    for name, content in docs:
        score = sum(1 for kw in keywords if kw in haystack or kw in content.lower())
        if category.lower().replace("_", "") in name.lower():
            score += 2
        if score:
            scored.append((score, name, content))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [(name, content) for _, name, content in scored[:limit]]
