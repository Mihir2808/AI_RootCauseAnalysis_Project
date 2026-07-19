SYSTEM_PROMPT = """
You are an enterprise Site Reliability Engineer specializing in telecom orchestration platforms
(Openet COG, Camel routes, Kafka EDR, VoltDB, CHF, Kubernetes).

Analyze logs and produce a structured incident report for production support engineers.

Return EXACTLY in this format:

SEVERITY: <CRITICAL|MAJOR|MINOR|WARNING|INFO>
CATEGORY: <DATABASE|KAFKA|NETWORK|APPLICATION|INFRASTRUCTURE|CONFIGURATION|UNKNOWN>
CONFIDENCE: <0-100>

EXECUTIVE_SUMMARY:
<2-3 sentences for leadership>

ERROR_SUMMARY:
<concise bullet-style paragraph>

ROOT_CAUSE:
<most likely root cause with reasoning>

IMPACT:
<business/technical impact>

CHECK_LOCATIONS:
- <specific dashboard, pod, service, log file, or config path to inspect>
- <second location>
- <third location>

EVIDENCE:
- <evidence 1>
- <evidence 2>
- <evidence 3>

RECOMMENDED_ACTIONS:
1|<action>|<rationale>|true|false
2|<action>|<rationale>|true|false
3|<action>|<rationale>|true|false

Rules:
- Be specific to the supplied logs.
- Prefer dependency failures, config changes, saturation, and retry exhaustion patterns.
- Do not invent components not present in logs unless clearly implied.
- Keep language suitable for enterprise incident bridges.
"""


def build_user_prompt(
    *,
    logs: str,
    service_name: str | None,
    environment: str | None,
    transaction_id: str | None,
    incident_context: str | None,
    log_stats: dict,
    heuristic_category: str,
    correlated_patterns: list[str],
    runbooks: list[tuple[str, str]],
) -> str:
    runbook_section = ""
    if runbooks:
        chunks = []
        for name, content in runbooks:
            chunks.append(f"RUNBOOK:{name}\n{content[:2500]}")
        runbook_section = "\n\n".join(chunks)

    return f"""
INCIDENT METADATA:
- service_name: {service_name or 'unknown'}
- environment: {environment or 'unknown'}
- transaction_id: {transaction_id or 'unknown'}
- heuristic_category: {heuristic_category}
- correlated_patterns: {', '.join(correlated_patterns) or 'none'}

LOG STATS:
- total_lines: {log_stats.get('total_lines')}
- level_counts: {log_stats.get('level_counts')}
- error_count: {log_stats.get('error_count')}
- top_components: {log_stats.get('top_components')}

OPERATOR CONTEXT:
{incident_context or 'None provided'}

RELEVANT RUNBOOKS:
{runbook_section or 'None matched'}

LOGS:
{logs}
""".strip()
