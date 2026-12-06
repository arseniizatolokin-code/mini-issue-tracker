"""Comments API (slice C). T-xx: LR2 scenarios; AC-07-xx: docs/requirements.md."""
import pytest


@pytest.fixture
def issue(client):
    return client.post("/issues", json={"title": "Login fails"}).json()


def test_comment_valid_and_empty(client, issue):  # T11, AC-07-01, AC-07-02
    r = client.post(f"/issues/{issue['id']}/comments", json={"author_id": 1, "text": "Reproduced on v2"})
    assert r.status_code == 201
    comment = r.json()
    assert comment["issue_id"] == issue["id"]
    assert comment["author_id"] == 1
    assert comment["created_at"].endswith("Z")
    assert client.get(f"/issues/{issue['id']}/comments").json() == [comment]

    for bad in ({"author_id": 1, "text": ""}, {"author_id": 1, "text": "   "},
                {"author_id": 1, "text": "x" * 1001}, {"author_id": 3, "text": "Hi"},
                {"author_id": "1", "text": "Hi"}, {"author_id": True, "text": "Hi"},
                {"author_id": 1.0, "text": "Hi"}):
        assert client.post(f"/issues/{issue['id']}/comments", json=bad).status_code == 422
    assert len(client.get(f"/issues/{issue['id']}/comments").json()) == 1


def test_comment_unknown_issue_and_closed(client, issue):  # T12, AC-07-03, AC-07-04
    assert client.post("/issues/999/comments", json={"author_id": 1, "text": "Hi"}).status_code == 404
    assert client.get("/issues/999/comments").status_code == 404

    client.patch(f"/issues/{issue['id']}/status", json={"status": "CLOSED"})
    r = client.post(f"/issues/{issue['id']}/comments", json={"author_id": 2, "text": "Closed but commentable"})
    assert r.status_code == 201


def test_comments_in_creation_order(client, issue):  # AC-07-01, requirements.md section 9
    texts = ["first", "second", "third"]
    for t in texts:
        client.post(f"/issues/{issue['id']}/comments", json={"author_id": 2, "text": t})
    assert [c["text"] for c in client.get(f"/issues/{issue['id']}/comments").json()] == texts
