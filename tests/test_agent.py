from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.models.analysis_result import AnalysisRequest
from app.services.analysis_service import AnalysisService
from app.tools.log_parser import parse_logs, summarize_logs


SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample_logs" / "cog_provisioning_failure.log"


def test_log_parser_extracts_errors():
    text = SAMPLE.read_text(encoding="utf-8")
    parsed = parse_logs(text)
    stats = summarize_logs(parsed)
    assert stats["error_count"] >= 3
    assert "ERROR" in stats["level_counts"]


def test_analysis_service_mock_mode():
    service = AnalysisService()
    result = service.analyze(
        AnalysisRequest(
            logs=SAMPLE.read_text(encoding="utf-8"),
            service_name="cog-provisioning-gateway",
            environment="test",
        )
    )
    assert result.incident_id.startswith("INC-")
    assert result.root_cause
    assert result.confidence_score > 0
    assert len(result.agent_steps) >= 4


def test_health_endpoint():
    client = TestClient(app)
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_endpoint():
    client = TestClient(app)
    response = client.post(
        "/api/v1/analyze",
        json={
            "logs": SAMPLE.read_text(encoding="utf-8"),
            "service_name": "cog-provisioning-gateway",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["category"] in {
        "DATABASE",
        "KAFKA",
        "NETWORK",
        "APPLICATION",
        "INFRASTRUCTURE",
        "CONFIGURATION",
        "UNKNOWN",
    }
