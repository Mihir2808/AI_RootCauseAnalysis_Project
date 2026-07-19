from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.analysis import router as analysis_router
from app.api.routes.sample_logs import router as sample_logs_router
from app.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        description=(
            "Enterprise GenAI agent for telecom log root cause analysis, "
            "error summarization, and remediation guidance."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(analysis_router, prefix="/api/v1")
    app.include_router(sample_logs_router, prefix="/api/v1")

    @app.get("/", tags=["Health"])
    def root() -> dict:
        return {
            "message": settings.app_name,
            "docs": "/docs",
            "health": "/api/v1/health",
            "analyze": "/api/v1/analyze",
        }

    return app


app = create_app()
