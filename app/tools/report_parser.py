from __future__ import annotations

import re

from app.models.analysis_result import (
    AnalysisResult,
    EvidenceItem,
    IncidentCategory,
    RecommendedAction,
    Severity,
)


def _extract_block(text: str, label: str) -> str:
    pattern = rf"{label}:\s*(.*?)(?=\n[A-Z_ ]+:|$)"
    match = re.search(pattern, text, flags=re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else ""


def parse_llm_report(raw: str) -> dict:
    severity_raw = _extract_block(raw, "SEVERITY") or "MAJOR"
    category_raw = _extract_block(raw, "CATEGORY") or "UNKNOWN"
    confidence_raw = _extract_block(raw, "CONFIDENCE") or "75"

    try:
        confidence = float(re.findall(r"[\d.]+", confidence_raw)[0])
    except (IndexError, ValueError):
        confidence = 75.0

    actions: list[RecommendedAction] = []
    actions_block = _extract_block(raw, "RECOMMENDED_ACTIONS")
    for line in actions_block.splitlines():
        parts = [part.strip() for part in line.split("|")]
        if len(parts) >= 3 and parts[0].isdigit():
            actions.append(
                RecommendedAction(
                    priority=int(parts[0]),
                    action=parts[1],
                    rationale=parts[2],
                    automation_possible=parts[3].lower() == "true" if len(parts) > 3 else False,
                )
            )

    evidence_lines = [
        line.strip("- ").strip()
        for line in _extract_block(raw, "EVIDENCE").splitlines()
        if line.strip()
    ]
    check_locations = [
        line.strip("- ").strip()
        for line in _extract_block(raw, "CHECK_LOCATIONS").splitlines()
        if line.strip()
    ]

    return {
        "severity": severity_raw.split()[0].upper(),
        "category": category_raw.split()[0].upper(),
        "confidence": min(max(confidence, 0.0), 100.0),
        "executive_summary": _extract_block(raw, "EXECUTIVE_SUMMARY"),
        "error_summary": _extract_block(raw, "ERROR_SUMMARY"),
        "root_cause": _extract_block(raw, "ROOT_CAUSE"),
        "impact_assessment": _extract_block(raw, "IMPACT"),
        "evidence_lines": evidence_lines,
        "check_locations": check_locations,
        "recommended_actions": actions,
    }


def build_analysis_result(
    *,
    incident_id: str,
    service_name: str | None,
    environment: str | None,
    transaction_id: str | None,
    llm_raw: str,
    llm_provider: str,
    llm_model: str,
    tokens_used: dict | None,
    parsed_evidence: list[EvidenceItem],
    correlated_patterns: list[str],
    runbooks_used: list[str],
    agent_steps: list[str],
    raw_log_stats: dict,
    fallback_category: str,
) -> AnalysisResult:
    parsed = parse_llm_report(llm_raw)

    severity_map = {
        "CRITICAL": Severity.CRITICAL,
        "FATAL": Severity.CRITICAL,
        "MAJOR": Severity.MAJOR,
        "ERROR": Severity.MAJOR,
        "WARNING": Severity.WARNING,
        "WARN": Severity.WARNING,
        "MINOR": Severity.MINOR,
        "INFO": Severity.INFO,
    }
    category_map = {item.value: item for item in IncidentCategory}

    severity = severity_map.get(parsed["severity"], Severity.MAJOR)
    category = category_map.get(parsed["category"], category_map.get(fallback_category, IncidentCategory.UNKNOWN))

    evidence = parsed_evidence
    if parsed["evidence_lines"]:
        evidence = evidence + [
            EvidenceItem(message=line) for line in parsed["evidence_lines"][:5]
        ]

    return AnalysisResult(
        incident_id=incident_id,
        service_name=service_name,
        environment=environment,
        transaction_id=transaction_id,
        severity=severity,
        category=category,
        confidence_score=parsed["confidence"],
        executive_summary=parsed["executive_summary"] or "Incident analyzed successfully.",
        error_summary=parsed["error_summary"] or "Error patterns extracted from supplied logs.",
        root_cause=parsed["root_cause"] or "Root cause requires further investigation.",
        impact_assessment=parsed["impact_assessment"] or "Potential service degradation until remediation.",
        evidence=evidence[:10],
        correlated_patterns=correlated_patterns,
        recommended_actions=parsed["recommended_actions"] or [
            RecommendedAction(
                priority=1,
                action="Inspect downstream dependency health and recent deployment changes",
                rationale="Most incidents in orchestration stacks originate from dependency failures",
            )
        ],
        check_locations=parsed["check_locations"],
        runbooks_used=runbooks_used,
        agent_steps=agent_steps,
        llm_provider=llm_provider,
        llm_model=llm_model,
        tokens_used=tokens_used,
        raw_log_stats=raw_log_stats,
    )
