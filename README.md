# Mini Issue Tracker

Навчальний проєкт курсу «Штучний інтелект у програмній інженерії».
Локальний REST-сервіс обліку заявок (Python, FastAPI, SQLite, pytest).

| Робота | Артефакти | Git-тег |
|---|---|---|
| ЛР1 — вимоги та проєктування | `docs/requirements.md`, `docs/architecture.md`, `docs/api-contract.md`, `docs/traceability.csv`, `docs/lab-01.md` | `lab01-spec` |
| ЛР2 — реалізація з AI-асистентом | `app/`, `tests/`, `.agents/skills/tracker-slice/`, `docs/lab-02.md` | `lab02-implemented` |
| ЛР3 — тестування та виправлення дефектів | `tests/`, `reports/lr3/`, `docs/lab-03.md` | `lab03-verified` |
| Практика — UX/UI | `ux-ui/` | — |

Журнал взаємодій з AI: `docs/ai-log.md`.

Виконавець: Арсеній Затолокін (індивідуально).

## Запуск (ЛР2)

Перевірено на Windows 11, **Python 3.14.7**. Точні версії залежностей — `requirements-lock.txt`.

```powershell
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

Сервіс слухає лише `127.0.0.1`; база — `data/app.db` (створюється під час першого запуску, у Git не потрапляє).
Документація API: http://127.0.0.1:8000/docs.

Приклад:

```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:8000/issues -ContentType application/json -Body '{"title":"Не працює вхід","priority":"high"}'
Invoke-RestMethod "http://127.0.0.1:8000/issues?status=OPEN&priority=high"
```

Перевірки (кожен тест — на тимчасовій базі `tmp_path`):

```powershell
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m ruff check app tests --select E4,E7,E9,F,I
```

Agent Skill: `.agents/skills/tracker-slice/` (основна копія); `.claude/skills/tracker-slice/` — та сама копія, бо Claude Code шукає Skills саме там.

**Обмеження:** немає автентифікації (два фіксовані користувачі), фільтр `status` приймає одне значення, FR-08 (AI-класифікатор) не реалізовано.
