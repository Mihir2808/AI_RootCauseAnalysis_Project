from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

import requests
import urllib3

from app.config import Settings


@dataclass
class LLMResponse:
    content: str
    provider: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost: float | None = None


class BaseLLMClient(ABC):
    @abstractmethod
    def invoke(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        raise NotImplementedError


class MockLLMClient(BaseLLMClient):
    """Deterministic offline responses for demos, tests, and resume walkthroughs."""

    def invoke(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        text = user_prompt.lower()
        if "kafka" in text or "edr" in text:
            root = (
                "Kafka producer buffer saturation caused EDR publish failures after "
                "schema registry latency spikes."
            )
            category_hint = "KAFKA"
        elif "jdbc" in text or "database" in text or "voltdb" in text:
            root = (
                "Database connectivity degradation due to connection pool exhaustion "
                "and downstream VoltDB node unavailability."
            )
            category_hint = "DATABASE"
        elif "timeout" in text or "connection refused" in text:
            root = (
                "Upstream dependency timeout propagated through Camel route causing "
                "cascading service failures."
            )
            category_hint = "NETWORK"
        else:
            root = (
                "Application exception in orchestration flow due to unhandled downstream "
                "dependency failure."
            )
            category_hint = "APPLICATION"

        content = f"""SEVERITY: MAJOR
CATEGORY: {category_hint}
CONFIDENCE: 87

EXECUTIVE_SUMMARY:
Production incident detected in telecom orchestration flow with repeated ERROR signals and service degradation patterns.

ERROR_SUMMARY:
Multiple correlated ERROR entries indicate dependency failure followed by retry exhaustion and request failures.

ROOT_CAUSE:
{root}

IMPACT:
Customer-facing provisioning/charging operations may experience elevated latency, partial failures, and EDR loss until dependency recovers.

EVIDENCE:
- Repeated ERROR log lines with matching timestamps
- Retry attempts followed by terminal failure messages
- Error burst concentrated in short time window

CHECK_LOCATIONS:
- Downstream dependency health dashboards and service mesh endpoints
- Connection pool / broker metrics for the failing component
- Recent deployment and config change audit in the last 60 minutes

RECOMMENDED_ACTIONS:
1|Check downstream dependency health and network connectivity|Highest probability root cause|true
2|Validate connection pool / Kafka producer configuration|Prevent recurrence|true
3|Review recent deployment or config change in last 60 minutes|Common trigger for sudden spikes|false
4|Scale affected pods if CPU/memory saturation observed|Mitigate throughput impact|true
5|Enable enhanced debug logging for failing route only|Accelerate confirmation|false
"""
        return LLMResponse(content=content, provider="mock", model="mock-rca-v1")


class GatewayLLMClient(BaseLLMClient):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        if not settings.gateway_verify_ssl:
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    def invoke(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        headers = {
            "Content-Type": "application/json",
            "accept": "application/json",
            "User-Agent": "Enterprise-LLM-Client/1.0",
            "API-Key": self.settings.gateway_api_key,
            "X-Effective-Caller": self.settings.gateway_caller_email,
        }
        payload = {
            "llm_model": self.settings.llm_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": self.settings.llm_max_tokens,
            "temperature": self.settings.llm_temperature,
        }
        response = requests.post(
            self.settings.gateway_ai_url,
            json=payload,
            headers=headers,
            timeout=self.settings.llm_timeout_seconds,
            verify=self.settings.gateway_verify_ssl,
        )
        response.raise_for_status()
        data = response.json()
        return LLMResponse(
            content=data.get("message", ""),
            provider="gateway",
            model=self.settings.llm_model,
            input_tokens=data.get("input_tokens"),
            output_tokens=data.get("output_tokens"),
            cost=data.get("cost"),
        )


class OpenAIClient(BaseLLMClient):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def invoke(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        try:
            from langchain_core.messages import HumanMessage, SystemMessage
            from langchain_openai import ChatOpenAI
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError(
                "OpenAI provider requires requirements-agent.txt to be installed"
            ) from exc

        client = ChatOpenAI(
            model=self.settings.llm_model,
            temperature=self.settings.llm_temperature,
            max_tokens=self.settings.llm_max_tokens,
            api_key=self.settings.openai_api_key,
            base_url=self.settings.openai_base_url,
            timeout=self.settings.llm_timeout_seconds,
        )
        result = client.invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
        )
        usage = getattr(result, "usage_metadata", None) or {}
        return LLMResponse(
            content=str(result.content),
            provider="openai",
            model=self.settings.llm_model,
            input_tokens=usage.get("input_tokens"),
            output_tokens=usage.get("output_tokens"),
        )


def build_llm_client(settings: Settings) -> BaseLLMClient:
    provider = settings.llm_provider.lower().strip()
    if provider in {"gateway", "enterprise"}:
        return GatewayLLMClient(settings)
    if provider == "openai":
        return OpenAIClient(settings)
    return MockLLMClient()
