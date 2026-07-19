from __future__ import annotations

from app.agent.graph import rca_graph
from app.agent.state import AgentState
from app.models.analysis_result import AnalysisRequest, AnalysisResult


class AnalysisService:
    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        initial_state: AgentState = {
            "logs": request.logs,
            "service_name": request.service_name,
            "environment": request.environment,
            "transaction_id": request.transaction_id,
            "incident_context": request.incident_context,
            "agent_steps": [],
        }
        final_state = rca_graph.invoke(initial_state)
        result = final_state.get("final_result")
        if result is None:
            raise RuntimeError("RCA agent did not produce a final result")
        return result
