from functools import lru_cache

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.models import AnalysisResponse
from app.orchestrator import DocumentOrchestrator

settings = get_settings()


@lru_cache
def get_orchestrator() -> DocumentOrchestrator:
    return DocumentOrchestrator(settings=settings)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Smart Document Router with two-turn classify and extract pipeline.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/")
    def root() -> dict:
        return {
            "app": settings.app_name,
            "version": settings.app_version,
            "status": "running",
        }

    @app.get("/api/v1/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.post("/api/v1/classify", response_model=AnalysisResponse)
    async def classify_document(
        file: UploadFile = File(...),
        orchestrator: DocumentOrchestrator = Depends(get_orchestrator),
    ) -> AnalysisResponse:
        file_bytes = await file.read()
        if not file_bytes:
            raise HTTPException(status_code=400, detail="Empty file uploaded.")

        return orchestrator.process(
            filename=file.filename or "document",
            file_bytes=file_bytes,
            content_type=file.content_type,
        )

    return app


app = create_app()