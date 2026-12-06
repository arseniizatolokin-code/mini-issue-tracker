"""Business rules. Knows nothing about HTTP; raises NotFoundError / ConflictError."""
import sqlite3
from datetime import datetime, timezone

from app.schemas import CommentCreate, IssueCreate, IssueUpdate, StatusChange

# requirements.md, section 6: transitions that actually change the status.
# Repeating the current status is "no change" (success); every other pair is a conflict.
ALLOWED_TRANSITIONS = {
    ("OPEN", "IN_PROGRESS"),
    ("OPEN", "CLOSED"),
    ("IN_PROGRESS", "CLOSED"),
}
UPDATABLE_COLUMNS = ("title", "description", "priority", "assignee_id")


class InvalidInputError(Exception):
    pass


class NotFoundError(Exception):
    """Requested issue does not exist (-> 404)."""


class ConflictError(Exception):
    """Operation contradicts the current issue state (-> 409)."""


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def create_issue(conn: sqlite3.Connection, data: IssueCreate) -> dict:
    with conn:
        cur = conn.execute(
            "INSERT INTO issues (title, description, priority, created_at) VALUES (?, ?, ?, ?)",
            (data.title, data.description, data.priority, _now()),
        )
    return get_issue(conn, cur.lastrowid)


def get_issue(conn: sqlite3.Connection, issue_id: int) -> dict:
    row = conn.execute("SELECT * FROM issues WHERE id = ?", (issue_id,)).fetchone()
    if row is None:
        raise NotFoundError(f"Issue {issue_id} not found")
    return dict(row)


def matches_status(issue: dict, value: str | None) -> bool:
    if value is None:
        return True
    return issue["status"] == value


def matches_priority(issue: dict, value: str | None) -> bool:
    if value is None:
        return True
    return issue["priority"] == value


def list_issues(conn: sqlite3.Connection, status: str | None = None, priority: str | None = None) -> list[dict]:
    """Filters combine with AND; values are already validated by the HTTP layer."""
    rows = conn.execute("SELECT * FROM issues ORDER BY id").fetchall()
    issues = [dict(r) for r in rows]
    return [i for i in issues if matches_status(i, status) and matches_priority(i, priority)]


def update_issue(conn: sqlite3.Connection, issue_id: int, data: IssueUpdate) -> dict:
    """Body is already fully validated; write all sent fields with one UPDATE in one transaction."""
    issue = get_issue(conn, issue_id)
    if issue["status"] == "CLOSED":
        raise ConflictError(f"Issue {issue_id} is CLOSED and cannot be edited")
    # Merge sent fields into the current row and write all columns with one fixed, parameterized UPDATE.
    # M2: one UPDATE + commit per field; a later failing field leaves earlier ones saved.
    for column, value in data.model_dump(exclude_unset=True).items():
        try:
            with conn:
                conn.execute(f"UPDATE issues SET {column} = ? WHERE id = ?", (value, issue_id))
        except sqlite3.IntegrityError as exc:
            raise InvalidInputError(f"{column}: {exc}") from exc
    return get_issue(conn, issue_id)


def change_status(conn: sqlite3.Connection, issue_id: int, data: StatusChange) -> dict:
    issue = get_issue(conn, issue_id)
    current, requested = issue["status"], data.status
    if current == requested:
        return issue
    if (current, requested) not in ALLOWED_TRANSITIONS:
        raise ConflictError(f"Transition {current} -> {requested} is not allowed")
    with conn:
        conn.execute("UPDATE issues SET status = ? WHERE id = ?", (requested, issue_id))
    return get_issue(conn, issue_id)


def add_comment(conn: sqlite3.Connection, issue_id: int, data: CommentCreate) -> dict:
    get_issue(conn, issue_id)  # 404 if missing; CLOSED issues accept comments
    with conn:
        cur = conn.execute(
            "INSERT INTO comments (issue_id, author_id, text, created_at) VALUES (?, ?, ?, ?)",
            (issue_id, data.author_id, data.text, _now()),
        )
    row = conn.execute("SELECT * FROM comments WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def list_comments(conn: sqlite3.Connection, issue_id: int) -> list[dict]:
    get_issue(conn, issue_id)
    rows = conn.execute("SELECT * FROM comments WHERE issue_id = ? ORDER BY id", (issue_id,)).fetchall()
    return [dict(r) for r in rows]
