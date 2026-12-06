"""Application factory. Run: python -m uvicorn app.main:create_app --factory --host 127.0.0.1"""
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.database import init_db
from app.routes import router
from app.services import ConflictError, InvalidInputError, NotFoundError

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "app.db"


async def _not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


async def _invalid(request, exc):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


async def _conflict(request: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


def create_app(db_path: str | Path = DEFAULT_DB) -> FastAPI:
    init_db(str(db_path))
    app = FastAPI(title="Mini Issue Tracker", version="0.2.0")
    app.state.db_path = str(db_path)
    app.include_router(router)
    app.add_exception_handler(NotFoundError, _not_found)
    app.add_exception_handler(ConflictError, _conflict)
    app.add_exception_handler(InvalidInputError, _invalid)
    return app
