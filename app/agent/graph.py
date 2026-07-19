from __future__ import annotations

from app.agent.nodes import analyze_node, classify_node, preprocess_node, report_node, runbook_node
from app.agent.state import AgentState


def _run_sequential(initial_state: AgentState) -> AgentState:
    state = initial_state
    for step in (preprocess_node, classify_node, runbook_node, analyze_node, report_node):
        state = step(state)
    return state


try:
    from langgraph.graph import END, START, StateGraph

    def build_rca_graph():
        graph = StateGraph(AgentState)
        graph.add_node("preprocess_logs", preprocess_node)
        graph.add_node("classify_incident", classify_node)
        graph.add_node("retrieve_runbooks", runbook_node)
        graph.add_node("llm_analysis", analyze_node)
        graph.add_node("generate_report", report_node)

        graph.add_edge(START, "preprocess_logs")
        graph.add_edge("preprocess_logs", "classify_incident")
        graph.add_edge("classify_incident", "retrieve_runbooks")
        graph.add_edge("retrieve_runbooks", "llm_analysis")
        graph.add_edge("llm_analysis", "generate_report")
        graph.add_edge("generate_report", END)
        return graph.compile()

    rca_graph = build_rca_graph()
    ENGINE = "langgraph"

except Exception:  # pragma: no cover - fallback when LangGraph isn't available or misconfigured

    class SequentialGraph:
        def invoke(self, state: AgentState) -> AgentState:
            return _run_sequential(state)

    rca_graph = SequentialGraph()
    ENGINE = "sequential"
