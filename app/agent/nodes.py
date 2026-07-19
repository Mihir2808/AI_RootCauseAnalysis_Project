from __future__ import annotations

from types import SimpleNamespace
from uuid import uuid4

from app.agent.prompts import SYSTEM_PROMPT, build_user_prompt
from app.agent.state import AgentState
from app.config import get_settings
from app.llm.client import build_llm_client
from app.models.analysis_result import EvidenceItem
from app.tools.log_parser import extract_transaction_ids, parse_logs, summarize_logs, truncate_logs
from app.tools.pattern_matcher import classify_by_patterns, retrieve_runbooks
from app.tools.report_parser import build_analysis_result


def preprocess_node(state: AgentState) -> AgentState:
    settings = get_settings()
    normalized, truncated = truncate_logs(
        state["logs"], settings.max_log_lines, settings.max_log_chars
    )
    parsed = parse_logs(normalized)
    stats = summarize_logs(parsed)
    txn_ids = extract_transaction_ids(normalized)
    transaction_id = state.get("transaction_id") or (txn_ids[0] if txn_ids else None)

    steps = state.get("agent_steps", [])
    steps.append("preprocess_logs")

    return {
        **state,
        "normalized_logs": normalized,
        "parsed_lines": [line.__dict__ for line in parsed],
        "log_stats": {**stats, "truncated": truncated},
        "extracted_transaction_ids": txn_ids,
        "transaction_id": transaction_id,
        "incident_id": state.get("incident_id") or f"INC-{uuid4().hex[:12].upper()}",
        "agent_steps": steps,
    }


def classify_node(state: AgentState) -> AgentState:
    error_lines = [
        SimpleNamespace(**line)
        for line in state.get("parsed_lines", [])
        if line.get("level") in {"ERROR", "FATAL", "CRITICAL"}
    ]
    category, patterns = classify_by_patterns(state["normalized_logs"], error_lines)
    steps = state.get("agent_steps", [])
    steps.append("classify_incident")
    return {
        **state,
        "heuristic_category": category,
        "correlated_patterns": patterns,
        "agent_steps": steps,
    }


def runbook_node(state: AgentState) -> AgentState:
    settings = get_settings()
    runbooks: list[tuple[str, str]] = []
    if settings.enable_runbook_rag:
        runbooks = retrieve_runbooks(
            state.get("heuristic_category", "UNKNOWN"),
            state["normalized_logs"],
            settings.runbooks_dir,
        )
    steps = state.get("agent_steps", [])
    steps.append("retrieve_runbooks")
    return {**state, "runbooks": runbooks, "agent_steps": steps}


def analyze_node(state: AgentState) -> AgentState:
    settings = get_settings()
    llm = build_llm_client(settings)
    prompt = build_user_prompt(
        logs=state["normalized_logs"],
        service_name=state.get("service_name"),
        environment=state.get("environment"),
        transaction_id=state.get("transaction_id"),
        incident_context=state.get("incident_context"),
        log_stats=state.get("log_stats", {}),
        heuristic_category=state.get("heuristic_category", "UNKNOWN"),
        correlated_patterns=state.get("correlated_patterns", []),
        runbooks=state.get("runbooks", []),
    )
    response = llm.invoke(SYSTEM_PROMPT, prompt)
    steps = state.get("agent_steps", [])
    steps.append("llm_root_cause_analysis")
    return {
        **state,
        "llm_prompt": prompt,
        "llm_response": response.content,
        "llm_provider": response.provider,
        "llm_model": response.model,
        "tokens_used": {
            "input_tokens": response.input_tokens,
            "output_tokens": response.output_tokens,
            "cost": response.cost,
        },
        "agent_steps": steps,
    }


def report_node(state: AgentState) -> AgentState:
    evidence = []
    for line in state.get("parsed_lines", []):
        if line.get("level") in {"ERROR", "FATAL", "CRITICAL"}:
            evidence.append(
                EvidenceItem(
                    line_number=line.get("line_number"),
                    timestamp=line.get("timestamp"),
                    level=line.get("level"),
                    message=line.get("message", ""),
                    component=line.get("component"),
                )
            )

    result = build_analysis_result(
        incident_id=state["incident_id"],
        service_name=state.get("service_name"),
        environment=state.get("environment"),
        transaction_id=state.get("transaction_id"),
        llm_raw=state.get("llm_response", ""),
        llm_provider=state.get("llm_provider", "unknown"),
        llm_model=state.get("llm_model", "unknown"),
        tokens_used=state.get("tokens_used"),
        parsed_evidence=evidence[:5],
        correlated_patterns=state.get("correlated_patterns", []),
        runbooks_used=[name for name, _ in state.get("runbooks", [])],
        agent_steps=state.get("agent_steps", []) + ["generate_structured_report"],
        raw_log_stats=state.get("log_stats", {}),
        fallback_category=state.get("heuristic_category", "UNKNOWN"),
    )
    return {**state, "final_result": result}
