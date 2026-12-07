"""LR4, FR-08: the user accepts the recommended priority explicitly via PATCH (AC-08-07)."""
import json

from fastapi.testclient import TestClient

from app.main import create_app
from app.triage import MockLLM

VALID = json.dumps({"category": "frontend", "priority": "low", "summary": "Колір рамки відрізняється від макета."},
                   ensure_ascii=False)


def test_accepted_priority_applied_only_by_patch(tmp_path):
    client = TestClient(create_app(tmp_path / "t.db", MockLLM(VALID), "mock", "basic"))
    issue_id = client.post("/issues", json={
        "title": "Навчальна заявка",
        "description": "Колір рамки кнопки відрізняється від макета. Кнопка та всі інші функції працюють.",
    }).json()["id"]

    r = client.post(f"/issues/{issue_id}/triage")
    assert r.status_code == 200
    body = r.json()
    assert body["source"] == "mock" and body["fallback_used"] is False and body["needs_review"] is True
    recommended = body["suggestion"]["priority"]
    assert recommended == "low"

    # Before PATCH: the recommendation has not changed the issue.
    assert client.get(f"/issues/{issue_id}").json()["priority"] == "medium"

    # The user agrees and sends the recommended priority explicitly.
    r = client.patch(f"/issues/{issue_id}", json={"priority": recommended})
    assert r.status_code == 200 and r.json()["priority"] == "low"
    assert client.get(f"/issues/{issue_id}").json()["priority"] == "low"
