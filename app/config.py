from functools import lru_cache
from pathlib import Path
import os


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _load_env_file() -> None:
    env_path = PROJECT_ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_env_file()


class Settings:
    app_name: str = os.getenv("APP_NAME", "Intelligent RCA Agent")
    app_env: str = os.getenv("APP_ENV", "development")
    app_host: str = os.getenv("APP_HOST", "0.0.0.0")
    app_port: int = int(os.getenv("APP_PORT", "8080"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    llm_provider: str = os.getenv("LLM_PROVIDER", "mock")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-5.4")
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.2"))
    llm_max_tokens: int = int(os.getenv("LLM_MAX_TOKENS", "4000"))
    llm_timeout_seconds: int = int(os.getenv("LLM_TIMEOUT_SECONDS", "300"))

    gateway_ai_url: str = os.getenv(
        "GATEWAY_AI_URL", "https://your-llm-gateway.example.com/api/v1/call_llm"
    )
    gateway_api_key: str = os.getenv("GATEWAY_API_KEY", "")
    gateway_caller_email: str = os.getenv("GATEWAY_CALLER_EMAIL", "")
    gateway_verify_ssl: bool = os.getenv("GATEWAY_VERIFY_SSL", "false").lower() == "true"

    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

    max_log_lines: int = int(os.getenv("MAX_LOG_LINES", "500"))
    max_log_chars: int = int(os.getenv("MAX_LOG_CHARS", "50000"))
    runbooks_dir: Path = Path(os.getenv("RUNBOOKS_DIR", str(PROJECT_ROOT / "data" / "runbooks")))
    enable_runbook_rag: str = os.getenv("ENABLE_RUNBOOK_RAG", "true").lower() == "true"

    api_key: str = os.getenv("API_KEY", "")

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
