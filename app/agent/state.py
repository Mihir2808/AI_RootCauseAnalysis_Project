from typing import Any, TypedDict

from app.models.analysis_result import AnalysisResult


class AgentState(TypedDict, total=False):
    logs: str
    service_name: str | None
    environment: str | None
    transaction_id: str | None
    incident_context: str | None

    normalized_logs: str
    parsed_lines: list[dict[str, Any]]
    log_stats: dict[str, Any]
    extracted_transaction_ids: list[str]
    heuristic_category: str
    correlated_patterns: list[str]
    runbooks: list[tuple[str, str]]
    llm_prompt: str
    llm_response: str
    llm_provider: str
    llm_model: str
    tokens_used: dict[str, Any] | None
    agent_steps: list[str]
    incident_id: str
    final_result: AnalysisResult
