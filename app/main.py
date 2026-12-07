"""Application factory. Run: python -m uvicorn app.main:create_app --factory --host 127.0.0.1

LR4 settings (env): TRIAGE_PROVIDER=disabled (default) and TRIAGE_ALGORITHM=basic|agent.
provider=mock/llm needs a provider object passed to create_app (tests, scripts/demo_triage.py).
"""
import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.database import init_db
from app.routes import router
from app.services import ConflictError, NotFoundError
from app.triage import TextProvider, TriageService

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "app.db"


async def _not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


async def _conflict(request: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


def create_app(
    db_path: str | Path = DEFAULT_DB,
    provider: TextProvider | None = None,
    provider_name: str | None = None,
    algorithm: str | None = None,
) -> FastAPI:
    init_db(str(db_path))
    app = FastAPI(title="Mini Issue Tracker", version="0.2.0")
    app.state.db_path = str(db_path)
    app.state.triage = TriageService(
        provider,
        provider_name or os.environ.get("TRIAGE_PROVIDER", "disabled"),
        algorithm or os.environ.get("TRIAGE_ALGORITHM", "basic"),
    )
    app.include_router(router)
    app.add_exception_handler(NotFoundError, _not_found)
    app.add_exception_handler(ConflictError, _conflict)
    return app
