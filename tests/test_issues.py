"""Issues API. Scenario IDs T-xx refer to the LR2 minimal scenario set; AC-xx-yy to docs/requirements.md."""
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


def create(client, **body):
    body.setdefault("title", "Login fails")
    return client.post("/issues", json=body)


# ---------------------------------------------------------------- slice A
def test_create_minimal_defaults(client):  # T01, AC-01-01
    r = client.post("/issues", json={"title": "Login fails"})
    assert r.status_code == 201
    issue = r.json()
    assert issue["id"] > 0
    assert issue["status"] == "OPEN"
    assert issue["priority"] == "medium"
    assert issue["description"] == ""
    assert issue["assignee_id"] is None
    assert issue["created_at"].endswith("Z")


@pytest.mark.parametrize(
    ("length", "expected"),
    [(2, 422), (3, 201), (120, 201), (121, 422)],
)
def test_title_length_boundaries(client, length, expected):  # T02, AC-01-02
    title = "  " + "x" * length + "  "  # surrounding spaces are trimmed before the length check
    r = client.post("/issues", json={"title": title})
    assert r.status_code == expected
    if expected == 201:
        assert r.json()["title"] == "x" * length
    assert len(client.get("/issues").json()) == (1 if expected == 201 else 0)


def test_list_and_detail_unknown_404(client):  # T03, AC-02-01..03
    first = create(client, title="First issue").json()
    second = create(client, title="Second issue", priority="high").json()
    assert client.get("/issues").json() == [first, second]
    assert client.get(f"/issues/{second['id']}").json() == second
    r = client.get("/issues/999")
    assert r.status_code == 404
    assert "detail" in r.json()


def test_data_persists_after_restart(db_path):  # T13, AC-01-04
    with TestClient(create_app(db_path)) as c:
        created = c.post("/issues", json={"title": "Survives restart"}).json()
    with TestClient(create_app(db_path)) as c:
        assert c.get(f"/issues/{created['id']}").json() == created


@pytest.mark.parametrize(
    "extra",
    [{"status": "CLOSED"}, {"id": 5}, {"created_at": "2020-01-01T00:00:00Z"}, {"assignee_id": 1}, {"foo": 1}],
)
def test_create_rejects_system_and_unknown_fields(client, extra):  # T14 (create part), AC-01-03
    assert create(client, **extra).status_code == 422
    assert client.get("/issues").json() == []
