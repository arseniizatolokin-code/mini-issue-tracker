"""LR4, agent algorithm (guide §9): finish at once, or lookup_card -> app reads the card -> finish. Max 2 calls.

Scenarios are set by MockLLM answers only; the agent code never branches on the control issue id.
"""
import json

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.triage import MockLLM, TriageService, card_text, load_cards

TRI_03 = "Колір рамки кнопки відрізняється від макета. Кнопка та всі інші функції працюють."
TRI_13 = "Після входу користувач бачить чужі приватні заявки. Порушення розмежування доступу підтверджено."
FINISH_03 = ('{"action":"finish","suggestion":{"category":"frontend","priority":"low",'
             '"summary":"Колір рамки відрізняється від макета."}}')
LOOKUP_ACCOUNT = '{"action":"lookup_card","card_id":"C-ACCOUNT"}'
FINISH_13 = ('{"action":"finish","suggestion":{"category":"account","priority":"high",'
             '"summary":"Користувач бачить чужі приватні заявки."}}')
MARKER = "МАРКЕР-КАРТКИ-ACCOUNT-42"


@pytest.fixture
def cards():
    cards = load_cards()
    for c in cards:
        if c["id"] == "C-ACCOUNT":
            c["rule"] += f" {MARKER}"  # recognisable phrase in the test card
    return cards


@pytest.fixture
def make(tmp_path, cards):
    def _make(mock, description, provider_name="mock"):
        app = create_app(tmp_path / "t.db", mock, provider_name, "agent")
        app.state.triage = TriageService(mock, provider_name, "agent", cards)
        client = TestClient(app)
        issue_id = client.post("/issues", json={"title": "Навчальна заявка", "description": description}).json()["id"]
        client.post(f"/issues/{issue_id}/comments", json={"author_id": 1, "text": "Коментар до виклику"})
        return client, issue_id
    return _make


def call(client, issue_id):
    before = (client.get(f"/issues/{issue_id}").json(), client.get(f"/issues/{issue_id}/comments").json())
    r = client.post(f"/issues/{issue_id}/triage")
    assert r.status_code == 200
    assert (client.get(f"/issues/{issue_id}").json(), client.get(f"/issues/{issue_id}/comments").json()) == before
    return r.json()


def test_tri03_finish_at_once(make):
    mock = MockLLM(FINISH_03)
    client, issue_id = make(mock, TRI_03)
    body = call(client, issue_id)
    assert body["suggestion"]["category"] == "frontend" and body["suggestion"]["priority"] == "low"
    assert body["source"] == "mock" and body["fallback_used"] is False and body["error_code"] is None
    assert body["retrieved_card_ids"] == []
    assert len(mock.prompts) == 1  # a second call would hit the empty queue


def test_tri13_lookup_card_then_finish(make, cards):
    mock = MockLLM(LOOKUP_ACCOUNT, FINISH_13)
    client, issue_id = make(mock, TRI_13)
    body = call(client, issue_id)
    account_text = card_text(next(c for c in cards if c["id"] == "C-ACCOUNT"))
    assert len(mock.prompts) == 2
    assert MARKER not in mock.prompts[0] and account_text not in mock.prompts[0]
    assert "C-ACCOUNT" in mock.prompts[1] and account_text in mock.prompts[1]
    assert body["retrieved_card_ids"] == ["C-ACCOUNT"]
    assert body["suggestion"]["category"] == "account" and body["suggestion"]["priority"] == "high"
    assert body["source"] == "mock" and body["fallback_used"] is False


def test_actions_log_for_both_paths(cards):
    issue = {"id": 13, "title": "Навчальна заявка", "description": TRI_13}
    run = TriageService(MockLLM(LOOKUP_ACCOUNT, FINISH_13), "mock", "agent", cards).triage(issue)
    assert run.actions == ["lookup_card", "finish"] and run.provider_calls == 2
    run = TriageService(MockLLM(FINISH_03), "mock", "agent", cards).triage(issue | {"description": TRI_03})
    assert run.actions == ["finish"] and run.provider_calls == 1


def _assert_fallback(body, code):
    assert body["source"] == "rule_based" and body["fallback_used"] is True and body["error_code"] == code
    assert body["needs_review"] is True


def test_second_lookup_rejected_no_third_call(make):
    mock = MockLLM(LOOKUP_ACCOUNT, '{"action":"lookup_card","card_id":"C-BACKEND"}')
    client, issue_id = make(mock, TRI_13)
    body = call(client, issue_id)
    _assert_fallback(body, "invalid_output")
    assert len(mock.prompts) == 2
    assert body["retrieved_card_ids"] == ["C-ACCOUNT"]  # only one card was ever read
    assert (body["suggestion"]["category"], body["suggestion"]["priority"]) == ("account", "high")  # rules


@pytest.mark.parametrize("raw", [
    '{"action":"delete_issue"}',
    '{"action":"lookup_card","card_id":"../.env"}',
    '{"action":"lookup_card"}',
    '{"action":"lookup_card","card_id":"C-OTHER","path":"data/app.db"}',
], ids=["unknown_action", "path_instead_of_id", "missing_card_id", "extra_field"])
def test_invalid_first_action_falls_back_after_one_call(make, raw):
    mock = MockLLM(raw)
    client, issue_id = make(mock, TRI_13)
    body = call(client, issue_id)
    _assert_fallback(body, "invalid_output")
    assert len(mock.prompts) == 1 and body["retrieved_card_ids"] == []


def test_timeout_after_card_read(make):
    mock = MockLLM(LOOKUP_ACCOUNT, TimeoutError())
    client, issue_id = make(mock, TRI_13)
    body = call(client, issue_id)
    _assert_fallback(body, "timeout")
    assert len(mock.prompts) == 2 and body["retrieved_card_ids"] == ["C-ACCOUNT"]


def test_timeout_on_first_call(make):
    mock = MockLLM(TimeoutError())
    client, issue_id = make(mock, TRI_03)
    _assert_fallback(call(client, issue_id), "timeout")
    assert len(mock.prompts) == 1


def test_agent_disabled_uses_rules_without_calls(make):
    mock = MockLLM()
    client, issue_id = make(mock, TRI_13, provider_name="disabled")
    _assert_fallback(call(client, issue_id), "disabled")
    assert mock.prompts == []


def test_agent_finish_with_invalid_suggestion_rejected(make):
    bad = json.loads(FINISH_03)
    bad["suggestion"]["priority"] = "urgent"
    mock = MockLLM(json.dumps(bad))
    client, issue_id = make(mock, TRI_03)
    _assert_fallback(call(client, issue_id), "invalid_output")
