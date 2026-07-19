from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Severity(str, Enum):
    CRITICAL = "CRITICAL"
    MAJOR = "MAJOR"
    MINOR = "MINOR"
    WARNING = "WARNING"
    INFO = "INFO"


class IncidentCategory(str, Enum):
    DATABASE = "DATABASE"
    KAFKA = "KAFKA"
    NETWORK = "NETWORK"
    APPLICATION = "APPLICATION"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    CONFIGURATION = "CONFIGURATION"
    UNKNOWN = "UNKNOWN"


class EvidenceItem(BaseModel):
    line_number: int | None = None
    timestamp: str | None = None
    level: str | None = None
    message: str
    component: str | None = None


class RecommendedAction(BaseModel):
    priority: int = Field(ge=1, le=5)
    action: str
    rationale: str
    automation_possible: bool = False


class AnalysisResult(BaseModel):
    incident_id: str
    analyzed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    service_name: str | None = None
    environment: str | None = None
    transaction_id: str | None = None

    severity: Severity
    category: IncidentCategory
    confidence_score: float = Field(ge=0.0, le=100.0)

    executive_summary: str
    error_summary: str
    root_cause: str
    impact_assessment: str

    evidence: list[EvidenceItem] = Field(default_factory=list)
    correlated_patterns: list[str] = Field(default_factory=list)
    recommended_actions: list[RecommendedAction] = Field(default_factory=list)
    check_locations: list[str] = Field(default_factory=list)
    runbooks_used: list[str] = Field(default_factory=list)

    agent_steps: list[str] = Field(default_factory=list)
    llm_provider: str
    llm_model: str
    tokens_used: dict[str, Any] | None = None

    raw_log_stats: dict[str, Any] = Field(default_factory=dict)


class AnalysisRequest(BaseModel):
    logs: str = Field(min_length=10, description="Raw log text to analyze")
    service_name: str | None = Field(default=None, examples=["cog-provisioning-gateway"])
    environment: str | None = Field(default=None, examples=["production"])
    transaction_id: str | None = Field(default=None, examples=["TXN-884422"])
    incident_context: str | None = Field(
        default=None,
        description="Optional alarm text, ticket summary, or operator notes",
    )


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    llm_provider: str
    llm_model: str
    agent_engine: str = "sequential"
