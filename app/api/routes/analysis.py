from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.security import APIKeyHeader

from app.agent.graph import ENGINE
from app.config import get_settings
from app.models.analysis_result import AnalysisRequest, AnalysisResult, HealthResponse
from app.services.analysis_service import AnalysisService

router = APIRouter()
analysis_service = AnalysisService()
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(api_key: str | None = Depends(api_key_header)) -> None:
    settings = get_settings()
    if settings.api_key and api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )


@router.get("/health", response_model=HealthResponse, tags=["Health"])
def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version="1.0.0",
        llm_provider=settings.llm_provider,
        llm_model=settings.llm_model,
        agent_engine=ENGINE,
    )


@router.post(
    "/analyze",
    response_model=AnalysisResult,
    tags=["Analysis"],
    dependencies=[Depends(verify_api_key)],
)
def analyze_logs(request: AnalysisRequest) -> AnalysisResult:
    try:
        return analysis_service.analyze(request)
    except Exception as exc:  # noqa: BLE001 - surfaced to API consumer
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post(
    "/analyze/upload",
    response_model=AnalysisResult,
    tags=["Analysis"],
    dependencies=[Depends(verify_api_key)],
)
async def analyze_log_file(
    file: UploadFile = File(...),
    service_name: str | None = Form(default=None),
    environment: str | None = Form(default=None),
    transaction_id: str | None = Form(default=None),
    incident_context: str | None = Form(default=None),
) -> AnalysisResult:
    content = await file.read()
    try:
        logs = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="Log file must be UTF-8 encoded") from exc

    request = AnalysisRequest(
        logs=logs,
        service_name=service_name,
        environment=environment,
        transaction_id=transaction_id,
        incident_context=incident_context,
    )
    return analysis_service.analyze(request)
