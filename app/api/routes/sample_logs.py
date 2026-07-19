from fastapi import APIRouter, HTTPException

from app.models.sample_log import SampleLogResponse, SampleLogSummary
from app.services.sample_logs import get_sample_log, list_sample_logs

router = APIRouter(prefix="/test-logs", tags=["Test Logs"])


def _to_response(log) -> SampleLogResponse:
    return SampleLogResponse(
        id=log.id,
        title=log.title,
        category=log.category,
        service=log.service,
        filename=log.filename,
        content=log.content,
        line_count=len([line for line in log.content.splitlines() if line.strip()]),
    )


@router.get("", response_model=list[SampleLogSummary])
def list_logs() -> list[SampleLogSummary]:
    return [
        SampleLogSummary(
            id=log.id,
            title=log.title,
            category=log.category,
            service=log.service,
            filename=log.filename,
        )
        for log in list_sample_logs()
    ]


@router.get("/{log_id}", response_model=SampleLogResponse)
def get_log(log_id: str) -> SampleLogResponse:
    try:
        return _to_response(get_sample_log(log_id))
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
