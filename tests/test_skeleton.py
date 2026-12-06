from fastapi.testclient import TestClient

from app.main import create_app


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_users_seeded_once(db_path):
    create_app(db_path)
    with TestClient(create_app(db_path)) as c:  # second init must not duplicate users
        assert c.get("/users").json() == [{"id": 1, "name": "Agent A"}, {"id": 2, "name": "Agent B"}]
