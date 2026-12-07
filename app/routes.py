"""HTTP layer: maps service results to HTTP responses."""
import sqlite3
from collections.abc import Iterator

from fastapi import APIRouter, Depends, Request

from app import services
from app.database import connect
from app.schemas import CommentCreate, IssueCreate, IssueUpdate, Priority, Status, StatusChange

router = APIRouter()


def get_conn(request: Request) -> Iterator[sqlite3.Connection]:
    conn = connect(request.app.state.db_path)
    try:
        yield conn
    finally:
        conn.close()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/users")
def list_users(conn: sqlite3.Connection = Depends(get_conn)) -> list[dict]:
    rows = conn.execute("SELECT id, name FROM users ORDER BY id").fetchall()
    return [dict(r) for r in rows]


@router.post("/issues", status_code=201)
def create_issue(body: IssueCreate, conn: sqlite3.Connection = Depends(get_conn)) -> dict:
    return services.create_issue(conn, body)


@router.get("/issues")
def list_issues(
    status: Status | None = None,
    priority: Priority | None = None,
    conn: sqlite3.Connection = Depends(get_conn),
) -> list[dict]:
    # Literal query types: unknown value or other case (e.g. "open", "High") -> 422.
    return services.list_issues(conn, status, priority)


@router.get("/issues/{issue_id}")
def get_issue(issue_id: int, conn: sqlite3.Connection = Depends(get_conn)) -> dict:
    return services.get_issue(conn, issue_id)


@router.patch("/issues/{issue_id}")
def update_issue(issue_id: int, body: IssueUpdate, conn: sqlite3.Connection = Depends(get_conn)) -> dict:
    return services.update_issue(conn, issue_id, body)


@router.patch("/issues/{issue_id}/status")
def change_status(issue_id: int, body: StatusChange, conn: sqlite3.Connection = Depends(get_conn)) -> dict:
    return services.change_status(conn, issue_id, body)


@router.post("/issues/{issue_id}/comments", status_code=201)
def add_comment(issue_id: int, body: CommentCreate, conn: sqlite3.Connection = Depends(get_conn)) -> dict:
    return services.add_comment(conn, issue_id, body)


@router.get("/issues/{issue_id}/comments")
def list_comments(issue_id: int, conn: sqlite3.Connection = Depends(get_conn)) -> list[dict]:
    return services.list_comments(conn, issue_id)


@router.post("/issues/{issue_id}/triage")
def triage_issue(issue_id: int, request: Request, conn: sqlite3.Connection = Depends(get_conn)) -> dict:
    """FR-08: advice only (needs_review=true); the issue and its comments are not changed."""
    issue = services.get_issue(conn, issue_id)  # 404 before any provider call
    return request.app.state.triage.triage(issue).public()
