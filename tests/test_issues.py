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


# ---------------------------------------------------------------- slice D
def test_filter_status_empty_result(client):  # T04, AC-03-02
    create(client, title="Open issue")
    r = client.get("/issues", params={"status": "CLOSED"})
    assert r.status_code == 200
    assert r.json() == []


@pytest.mark.parametrize(
    "params",
    [{"priority": "High"}, {"priority": "urgent"}, {"priority": ""},
     {"status": "open"}, {"status": "DONE"}, {"status": "OPEN", "priority": "HIGH"}],
)
def test_filter_priority_invalid_422(client, params):  # T05, AC-03-03
    create(client)
    r = client.get("/issues", params=params)
    assert r.status_code == 422
    assert "detail" in r.json()


def test_filters_and_intersection(client):  # T06, AC-03-01
    ids = {}
    for status in ("OPEN", "IN_PROGRESS"):
        for priority in ("low", "high"):
            issue = create(client, title=f"{status} {priority}", priority=priority).json()
            if status != "OPEN":
                client.patch(f"/issues/{issue['id']}/status", json={"status": status})
            ids[(status, priority)] = issue["id"]

    r = client.get("/issues", params={"status": "OPEN", "priority": "high"})
    assert r.status_code == 200
    assert [i["id"] for i in r.json()] == [ids[("OPEN", "high")]]

    # Each filter alone: intersection is narrower than either; order is creation order.
    by_priority = client.get("/issues", params={"priority": "high"}).json()
    assert [i["id"] for i in by_priority] == [ids[("OPEN", "high")], ids[("IN_PROGRESS", "high")]]
    by_status = client.get("/issues", params={"status": "IN_PROGRESS"}).json()
    assert [i["id"] for i in by_status] == [ids[("IN_PROGRESS", "low")], ids[("IN_PROGRESS", "high")]]
    assert len(client.get("/issues").json()) == 4


# ---------------------------------------------------------------- slice B
def patch(client, issue_id, body):
    return client.patch(f"/issues/{issue_id}", json=body)


def set_status(client, issue_id, status):
    return client.patch(f"/issues/{issue_id}/status", json={"status": status})


def read(client, issue_id):
    return client.get(f"/issues/{issue_id}").json()


def test_patch_partial_and_null_rules(client):  # T07, AC-04-01, AC-04-03 (null part)
    issue = create(client, title="A1 title", description="steps").json()
    r = patch(client, issue["id"], {"priority": "high"})
    assert r.status_code == 200
    assert r.json() == {**issue, "priority": "high"}
    assert read(client, issue["id"]) == {**issue, "priority": "high"}

    # Same value as current: success, nothing changes.
    r = patch(client, issue["id"], {"priority": "high"})
    assert r.status_code == 200
    assert r.json() == {**issue, "priority": "high"}

    before = read(client, issue["id"])
    for body in ({"title": None}, {"priority": None}, {"description": None}, {"title": "  x "}):
        assert patch(client, issue["id"], body).status_code == 422, body
        assert read(client, issue["id"]) == before


def test_patch_atomic_on_invalid_assignee(client):  # T07, AC-04-02
    issue = create(client).json()
    assert patch(client, issue["id"], {"assignee_id": 1}).status_code == 200
    before = read(client, issue["id"])
    assert before["priority"] == "medium" and before["assignee_id"] == 1

    r = patch(client, issue["id"], {"priority": "high", "assignee_id": 999})
    assert r.status_code == 422
    assert "detail" in r.json()
    assert read(client, issue["id"]) == before


def test_assign_unassign_unknown(client):  # T08, AC-06-01..03
    issue = create(client).json()
    assert issue["assignee_id"] is None

    r = patch(client, issue["id"], {"assignee_id": 2})
    assert r.status_code == 200
    assert r.json()["assignee_id"] == 2

    for bad in (999, 0, -1, "1", True, 1.0):
        assert patch(client, issue["id"], {"assignee_id": bad}).status_code == 422, bad
        assert read(client, issue["id"])["assignee_id"] == 2

    r = patch(client, issue["id"], {"assignee_id": None})
    assert r.status_code == 200
    assert r.json()["assignee_id"] is None
    assert read(client, issue["id"]) == issue


@pytest.mark.parametrize(
    "path",
    [["IN_PROGRESS"], ["CLOSED"], ["IN_PROGRESS", "CLOSED"]],
)
def test_status_allowed_and_repeat(client, path):  # T09, AC-05-01, AC-05-03
    issue = create(client).json()
    for status in path:
        r = set_status(client, issue["id"], status)
        assert r.status_code == 200
        assert r.json() == {**issue, "status": status}
    # Repeating the current status: success, issue unchanged.
    current = read(client, issue["id"])
    r = set_status(client, issue["id"], path[-1])
    assert r.status_code == 200
    assert r.json() == current
    assert read(client, issue["id"]) == current


def test_status_repeat_open_and_in_progress_cannot_reopen(client):  # T09, matrix section 6
    issue = create(client).json()
    assert set_status(client, issue["id"], "OPEN").status_code == 200
    assert read(client, issue["id"]) == issue
    set_status(client, issue["id"], "IN_PROGRESS")
    r = set_status(client, issue["id"], "OPEN")
    assert r.status_code == 409
    assert r.json() == {"detail": "Transition IN_PROGRESS -> OPEN is not allowed"}
    assert read(client, issue["id"])["status"] == "IN_PROGRESS"


@pytest.mark.parametrize(
    "body",
    [{"status": "closed"}, {"status": "DONE"}, {"status": None}, {}, {"status": "CLOSED", "priority": "high"}],
)
def test_status_invalid_value_422(client, body):  # T09, AC-05-04
    issue = create(client).json()
    r = client.patch(f"/issues/{issue['id']}/status", json=body)
    assert r.status_code == 422
    assert read(client, issue["id"]) == issue


def test_closed_cannot_reopen(client):  # T10, AC-05-02
    issue = create(client).json()
    assert set_status(client, issue["id"], "CLOSED").status_code == 200
    for status in ("OPEN", "IN_PROGRESS"):
        r = set_status(client, issue["id"], status)
        assert r.status_code == 409
        assert r.json() == {"detail": f"Transition CLOSED -> {status} is not allowed"}
        assert read(client, issue["id"])["status"] == "CLOSED"
    # Repeating CLOSED is "no change" [Q-04].
    assert set_status(client, issue["id"], "CLOSED").status_code == 200


def test_patch_closed_issue_409(client):  # T10, AC-04-04
    issue = create(client).json()
    set_status(client, issue["id"], "CLOSED")
    before = read(client, issue["id"])
    for body in ({"priority": "high"}, {"title": "New title"}, {"assignee_id": 1}, {"assignee_id": None}):
        r = patch(client, issue["id"], body)
        assert r.status_code == 409, body
        assert "detail" in r.json()
        assert read(client, issue["id"]) == before
    # Check order (section 8): shape first, then existence, then state.
    assert patch(client, issue["id"], {"priority": "urgent"}).status_code == 422


def test_patch_and_status_unknown_issue_404(client):  # section 8: existence check after shape
    assert patch(client, 999, {"priority": "high"}).status_code == 404
    assert set_status(client, 999, "CLOSED").status_code == 404
    assert patch(client, 999, {}).status_code == 422


@pytest.mark.parametrize(
    "body",
    [{}, {"status": "CLOSED"}, {"id": 5}, {"created_at": "2020-01-01T00:00:00Z"}, {"foo": 1},
     {"priority": "high", "status": "CLOSED"}],
)
def test_patch_empty_unknown_status_422(client, body):  # T14 (PATCH part), AC-04-03
    issue = create(client).json()
    r = patch(client, issue["id"], body)
    assert r.status_code == 422
    assert "detail" in r.json()
    assert read(client, issue["id"]) == issue
