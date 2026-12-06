"""LR3: тести для прогалин у наборі T0.

AC-xx-yy посилаються на docs/requirements.md. Розділи 5.2, 6 і 7 — це контракт даних,
життєвий цикл і PATCH. Коди відповідей узято з docs/api-contract.md, розділ 1.
Фікстури client і db_path надходять із tests/conftest.py.
Допоміжні функції скопійовано з tests/test_issues.py, бо імпортувати їх звідти небажано.

Згенеровано AI (reports/lr3/t-ai-draft.txt). Рецензія студента: test_patch_assignee_on_closed_conflict
відхилено як дублікат test_patch_closed_issue_409; номери AC уточнено; решта — без змістовних правок.
Бюджет AI: 7 тестових випадків, ліміт — 8.
  1  test_status_matrix_all_9_pairs        (усі 9 пар в одному випадку)
  2  test_create_title_exact_roundtrip[2]  (O'Brien, Save button)
  2  test_description_boundary[2]          (2000, 2001)
  1  test_comment_on_closed_issue_allowed
"""
import pytest

# ---------- допоміжні функції (копія з tests/test_issues.py) ----------

def create(client, **body):
    body.setdefault("title", "Login fails")
    return client.post("/issues", json=body)


def patch(client, issue_id, body):
    return client.patch(f"/issues/{issue_id}", json=body)


def set_status(client, issue_id, status):
    return client.patch(f"/issues/{issue_id}/status", json={"status": status})


def read(client, issue_id):
    return client.get(f"/issues/{issue_id}").json()


def issue_in_status(client, status):
    """Створює нову заявку й доводить її до потрібного статусу дозволеним шляхом."""
    r = create(client)
    assert r.status_code == 201, f"setup: create -> {r.status_code} {r.text}"
    issue_id = r.json()["id"]
    if status in ("IN_PROGRESS", "CLOSED"):
        r = set_status(client, issue_id, status)  # OPEN->IN_PROGRESS / OPEN->CLOSED дозволено
        assert r.status_code == 200, f"setup: OPEN->{status} -> {r.status_code} {r.text}"
    assert read(client, issue_id)["status"] == status, "setup: статус не встановлено"
    return issue_id


# ---------- 1. Матриця переходів статусу (розділ 6) ----------

# (поточний, запитаний, очікуваний HTTP, очікуваний статус після GET)
TRANSITIONS = [
    ("OPEN",        "OPEN",        200, "OPEN"),         # Без змін
    ("OPEN",        "IN_PROGRESS", 200, "IN_PROGRESS"),  # Дозволено
    ("OPEN",        "CLOSED",      200, "CLOSED"),       # Дозволено
    ("IN_PROGRESS", "OPEN",        409, "IN_PROGRESS"),  # Заборонено
    ("IN_PROGRESS", "IN_PROGRESS", 200, "IN_PROGRESS"),  # Без змін
    ("IN_PROGRESS", "CLOSED",      200, "CLOSED"),       # Дозволено
    ("CLOSED",      "OPEN",        409, "CLOSED"),       # Заборонено
    ("CLOSED",      "IN_PROGRESS", 409, "CLOSED"),       # Заборонено
    ("CLOSED",      "CLOSED",      200, "CLOSED"),       # Без змін [Q-04]
]


def test_status_matrix_all_9_pairs(client):
    # AC-05-01, AC-05-02, AC-05-03; requirements.md, розділ 6 (матриця 3 x 3).
    # Після GET: статус дорівнює 4-му елементу кортежу, решта полів (title, description,
    # priority, assignee_id, created_at) збігається зі станом до запиту.
    # Для «Без змін» і «Заборонено» весь об'єкт після GET має дорівнювати об'єкту до запиту.
    # Помилки збираються в список, тому одна невдала пара не приховує решту.
    failures = []
    for current, requested, exp_code, exp_status in TRANSITIONS:
        pair = f"{current}->{requested}"
        issue_id = issue_in_status(client, current)
        before = read(client, issue_id)

        r = set_status(client, issue_id, requested)
        after = read(client, issue_id)

        if r.status_code != exp_code:
            failures.append(f"{pair}: HTTP {r.status_code}, очікувався {exp_code}; body={r.text}")
        elif exp_code == 200 and r.json().get("status") != exp_status:
            failures.append(f"{pair}: у тілі відповіді status={r.json().get('status')}, очікувався {exp_status}")
        elif exp_code == 409 and "detail" not in r.json():
            failures.append(f"{pair}: 409 без поля detail")

        expected_after = dict(before, status=exp_status)
        if after != expected_after:
            failures.append(f"{pair}: після GET {after}, очікувалося {expected_after}")

    assert not failures, "Розбіжності з матрицею розділу 6:\n" + "\n".join(failures)


# ---------- 2. Назва з апострофом і контрольна назва ----------

@pytest.mark.parametrize("title", ["O'Brien", "Save button"])
def test_create_title_exact_roundtrip(client, title):
    # AC-01-01, контракт даних 5.2 (title: 3–120 символів після обрізання; прямий апостроф U+0027 допустимий).
    # Після GET /issues/{id} за поверненим id: 200, title == title байт у байт,
    # status == "OPEN", priority == "medium", description == "", assignee_id is None.
    r = create(client, title=title)
    assert r.status_code == 201, r.text
    created = r.json()
    assert created["title"] == title

    g = client.get(f"/issues/{created['id']}")
    assert g.status_code == 200
    got = g.json()
    assert got["title"] == title
    assert got["status"] == "OPEN"
    assert got["priority"] == "medium"
    assert got["description"] == ""
    assert got["assignee_id"] is None


# ---------- 3. Межа description 2000/2001 ----------

@pytest.mark.parametrize(
    "length, exp_code",
    [(2000, 201), (2001, 422)],
    ids=["desc-2000-ok", "desc-2001-rejected"],
)
def test_description_boundary(client, length, exp_code):
    # Контракт даних 5.2: description 0–2000, зберігається як передано; розділ 8: НЕКОРЕКТНИЙ_ВХІД -> 422.
    # Контракт даних 5.2 (description 0..2000); окремого AC немає, суміжний — AC-01-02 (межі title).
    # Після GET:
    #   2000 -> GET /issues/{id}: description == "d"*2000 (довжина 2000), GET /issues: рівно 1 заявка;
    #   2001 -> тіло 422 має detail, GET /issues == [] (нічого не створено).
    description = "d" * length
    r = create(client, title="Boundary check", description=description)
    assert r.status_code == exp_code, r.text

    listed = client.get("/issues")
    assert listed.status_code == 200
    if exp_code == 201:
        got = read(client, r.json()["id"])
        assert got["description"] == description
        assert len(got["description"]) == 2000
        assert len(listed.json()) == 1
    else:
        assert "detail" in r.json()
        assert listed.json() == []


# ---------- 5. Коментар до CLOSED заявки ----------

def test_comment_on_closed_issue_allowed(client):
    # AC-07-04; розділ 6, «Додавання коментаря» для CLOSED дозволено -> 201.
    # Після GET: /issues/{id}/comments містить рівно 1 коментар з author_id == 1,
    # text == "Still reproducible" (крайні пробіли обрізано, A-02), issue_id == id;
    # GET /issues/{id}: status == "CLOSED", заявка не змінилась.
    issue_id = create(client).json()["id"]
    assert set_status(client, issue_id, "CLOSED").status_code == 200
    before = read(client, issue_id)

    r = client.post(
        f"/issues/{issue_id}/comments",
        json={"author_id": 1, "text": "  Still reproducible  "},
    )
    assert r.status_code == 201, r.text
    assert r.json()["text"] == "Still reproducible"

    comments = client.get(f"/issues/{issue_id}/comments")
    assert comments.status_code == 200
    body = comments.json()
    assert len(body) == 1
    assert body[0]["author_id"] == 1
    assert body[0]["text"] == "Still reproducible"
    assert body[0]["issue_id"] == issue_id
    assert read(client, issue_id) == before
