"""Preparation control: one request sequence per mutant card, on a temporary DB (run from a code copy)."""
import sys, tempfile, os, json
sys.path.insert(0, os.getcwd())
from fastapi.testclient import TestClient
from app.main import create_app
db = os.path.join(tempfile.mkdtemp(), "control.db")
c = TestClient(create_app(db), raise_server_exceptions=False)
card = sys.argv[1]
if card == "M1":
    i = c.post("/issues", json={"title": "Reopen check"}).json()["id"]
    c.patch(f"/issues/{i}/status", json={"status": "CLOSED"})
    r = c.patch(f"/issues/{i}/status", json={"status": "OPEN"})
    print("PATCH CLOSED->OPEN:", r.status_code, "| GET status:", c.get(f"/issues/{i}").json()["status"])
elif card == "M2":
    i = c.post("/issues", json={"title": "Atomic check"}).json()["id"]
    c.patch(f"/issues/{i}", json={"assignee_id": 1})
    b = c.get(f"/issues/{i}").json()
    r = c.patch(f"/issues/{i}", json={"priority": "high", "assignee_id": 999})
    a = c.get(f"/issues/{i}").json()
    print("before:", b["priority"], b["assignee_id"], "| PATCH:", r.status_code, "| after GET:", a["priority"], a["assignee_id"])
elif card == "M3":
    for t in ("Save button", "O'Brien"):
        r = c.post("/issues", json={"title": t})
        got = c.get(f"/issues/{r.json()['id']}").json()["title"] if r.status_code == 201 else None
        print(f"POST {t!r}:", r.status_code, "| GET title:", repr(got))
