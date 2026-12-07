# Mini Issue Tracker — API-контракт (ЛР1)

Базова адреса: `http://127.0.0.1:8000`. Формат — JSON, UTF-8. Інтерактивна документація: `/docs`.
Поля, їх типи, межі й нормалізація — **`docs/requirements.md`, розділ 5**. Матриця статусів — **розділ 6**.
Правила PATCH — **розділ 7**. Тут вони не дублюються, а лише посилаються.

## 1. Коди відповідей

Кожна категорія результату з `requirements.md`, розділ 8, має рівно один HTTP-код.

| Категорія | HTTP | Тіло |
|---|---|---|
| `УСПІХ (створено)` | **201** | створений об’єкт |
| `УСПІХ` | **200** | об’єкт або список (можливо порожній) |
| `НЕКОРЕКТНИЙ_ВХІД` | **422** | `{"detail": [...]}` або `{"detail": "..."}` |
| `НЕ_ЗНАЙДЕНО` | **404** | `{"detail": "Issue 999 not found"}` |
| `КОНФЛІКТ_СТАНУ` | **409** | `{"detail": "..."}` |

Порядок перевірок: 422 → 404 → 409 (`requirements.md`, A-04). Відповіді ніколи не містять traceback, SQL чи шляхів (NFR-02).
Неціле значення `{id}` у шляху (напр. `/issues/abc`) — 422.

## 2. Об’єкти відповіді

**Issue**
```json
{"id": 1, "title": "Login fails", "description": "", "status": "OPEN",
 "priority": "medium", "assignee_id": null, "created_at": "2026-12-06T10:15:30Z"}
```
**Comment**
```json
{"id": 1, "issue_id": 1, "author_id": 2, "text": "Reproduced on v2", "created_at": "2026-12-06T10:20:00Z"}
```
**User**
```json
{"id": 1, "name": "Agent A"}
```

## 3. Маршрути

| # | Метод і шлях | Призначення | Успіх | Помилки |
|---|---|---|---|---|
| 1 | `GET /health` | Технічна перевірка запуску | 200 `{"status": "ok"}` | — |
| 2 | `GET /users` | Два тестові користувачі | 200 `[User, User]` | — |
| 3 | `POST /issues` | Створити заявку (FR-01) | 201 `Issue` | 422 |
| 4 | `GET /issues` | Список із фільтрами (FR-02) | 200 `[Issue]` | 422 |
| 5 | `GET /issues/{id}` | Одна заявка (FR-02) | 200 `Issue` | 404, 422 |
| 6 | `PATCH /issues/{id}` | Часткове редагування (FR-03, FR-05) | 200 `Issue` | 422, 404, 409 |
| 7 | `PATCH /issues/{id}/status` | Зміна статусу (FR-04) | 200 `Issue` | 422, 404, 409 |
| 8 | `POST /issues/{id}/comments` | Додати коментар (FR-06) | 201 `Comment` | 422, 404 |
| 9 | `GET /issues/{id}/comments` | Коментарі заявки (FR-06) | 200 `[Comment]` | 404, 422 |

### 3.3. `POST /issues`

- **Body:** `title` (обов’язкове), `description` (необов’язкове), `priority` (необов’язкове). Будь-які інші поля, включно з `id`, `status`, `created_at`, `assignee_id`, → 422.
- **Успіх:** 201, заявка з `status=OPEN`, типовими значеннями й `created_at` сервера.

Приклад успіху:
```http
POST /issues
{"title": "  Login fails  ", "priority": "high"}

201 Created
{"id": 1, "title": "Login fails", "description": "", "status": "OPEN",
 "priority": "high", "assignee_id": null, "created_at": "2026-12-06T10:15:30Z"}
```
Приклад помилки:
```http
POST /issues
{"title": "ab", "status": "CLOSED"}

422 Unprocessable Content
{"detail": [{"loc": ["body", "title"], "msg": "..."}, {"loc": ["body", "status"], "msg": "Extra inputs are not permitted"}]}
```

### 3.4. `GET /issues`

- **Query:** `status` (необов’язковий; `OPEN|IN_PROGRESS|CLOSED`), `priority` (необов’язковий; `low|medium|high`). Обидва разом — логічне AND.
- **Успіх:** 200, масив у порядку створення; немає збігів — `[]`. Невідоме значення фільтра або інший регістр — 422.

```http
GET /issues?status=OPEN&priority=high
200 OK
[{"id": 1, "title": "Login fails", "status": "OPEN", "priority": "high", ...}]
```

### 3.5. `GET /issues/{id}`

- **Path:** `id` — ціле. **Успіх:** 200 `Issue`. Немає заявки — 404.

### 3.6. `PATCH /issues/{id}`

- **Body:** будь-яка непорожня підмножина `title`, `description`, `priority`, `assignee_id`. Семантика — `requirements.md`, розділ 7.
- **Успіх:** 200, оновлена заявка. Помилки: 422 (форма тіла), 404 (немає заявки), 409 (заявка `CLOSED`).

```http
PATCH /issues/1
{"assignee_id": 2, "priority": "low"}

200 OK
{"id": 1, "title": "Login fails", "description": "", "status": "OPEN",
 "priority": "low", "assignee_id": 2, "created_at": "2026-12-06T10:15:30Z"}
```

### 3.7. `PATCH /issues/{id}/status`

- **Body:** `{"status": "<OPEN|IN_PROGRESS|CLOSED>"}` — лише це поле. Семантика переходів — `requirements.md`, розділ 6.
- **Успіх:** 200, заявка з актуальним статусом (для повтору поточного — без змін). Помилки: 422, 404, 409.

```http
PATCH /issues/1/status
{"status": "CLOSED"}
200 OK
{"id": 1, ..., "status": "CLOSED", ...}
```
Приклад помилки:
```http
PATCH /issues/1/status
{"status": "OPEN"}

409 Conflict
{"detail": "Transition CLOSED -> OPEN is not allowed"}
```

### 3.8. `POST /issues/{id}/comments`

- **Body:** `author_id` (обов’язкове, `1|2`), `text` (обов’язкове). Інші поля → 422.
- **Успіх:** 201 `Comment`. Дозволено й для `CLOSED`. Помилки: 422, 404.

```http
POST /issues/1/comments
{"author_id": 1, "text": "Reproduced on v2"}

201 Created
{"id": 1, "issue_id": 1, "author_id": 1, "text": "Reproduced on v2", "created_at": "2026-12-06T10:20:00Z"}
```
Приклад помилки:
```http
POST /issues/999/comments
{"author_id": 1, "text": "Hello"}

404 Not Found
{"detail": "Issue 999 not found"}
```

### 3.9. `GET /issues/{id}/comments`

- **Успіх:** 200, масив коментарів у порядку створення; без коментарів — `[]`. Немає заявки — 404.

### 3.10. `POST /issues/{id}/triage` (ЛР4, FR-08)

Тіло запиту не потрібне. Маршрут лише читає заявку; її поля й коментарі не змінюються.

- **Немає заявки:** 404 `{"detail": "Issue 999 not found"}`, провайдера не викликано.
- **Наявна заявка:** завжди 200 (і при збої провайдера — тоді порада за правилами).

```json
{
  "issue_id": 1,
  "suggestion": {"category": "frontend", "priority": "low", "summary": "Колір рамки кнопки відрізняється від макета. Кнопка та всі інші функції працюють."},
  "source": "rule_based",
  "fallback_used": true,
  "error_code": "disabled",
  "needs_review": true,
  "retrieved_card_ids": [],
  "latency_ms": 0.21
}
```

| Поле | Значення |
|---|---|
| `source` | `llm`, `mock` або `rule_based` — джерело фінальної поради |
| `fallback_used`, `error_code` | `false`/`null` при успіху провайдера; інакше `true` і `timeout` / `invalid_output` / `unavailable` / `disabled` |
| `needs_review` | завжди `true` |
| `retrieved_card_ids` | картки, тексти яких справді передано провайдеру (`[]`, якщо жодного) |
| `latency_ms` | виміряний час обробки, ≥ 0 |

Перевірка відповіді провайдера: розмір ≤ 4096 байтів UTF-8 (до розбору JSON), потім `Suggestion` (Pydantic, `strict`, `extra="forbid"`): `category` ∈ {frontend, backend, account, other}, `priority` ∈ {low, medium, high}, `summary` 1–160 символів після обрізання пробілів.
