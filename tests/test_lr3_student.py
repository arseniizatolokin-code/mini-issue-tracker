"""LR3: власний сценарій (обрано студентом); код написав AI — docs/lab-03.md, розділ 8.

Сценарій: якщо надіслати коментар рівно з 1000 символів, він приймається (201) і зберігається без змін.
AC-07-01 (коментар створено), контракт даних 5.3 (text 1..1000). Випадок 1001 уже є в T11.
"""


def test_comment_exactly_1000_chars_accepted(client):
    issue_id = client.post("/issues", json={"title": "Long comment"}).json()["id"]
    text = "c" * 1000

    r = client.post(f"/issues/{issue_id}/comments", json={"author_id": 2, "text": text})

    assert r.status_code == 201
    comments = client.get(f"/issues/{issue_id}/comments").json()
    assert len(comments) == 1
    assert comments[0]["text"] == text
    assert len(comments[0]["text"]) == 1000
