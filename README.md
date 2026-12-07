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

## ЛР4: рекомендація FR-08 (`POST /issues/{id}/triage`)

Маршрут лише повертає пораду (`needs_review=true`); заявку й коментарі не змінює. Пріоритет людина змінює звичайним `PATCH /issues/{id}`.

**Налаштування** (змінні середовища або аргументи `create_app`):
- `TRIAGE_PROVIDER=disabled` (за замовчуванням): пораду дає класифікатор за правилами, `source=rule_based`, `error_code=disabled`, 0 викликів провайдера;
- `mock`: тестовий двійник `MockLLM` із заданими відповідями. Його передають у `create_app(provider=...)` у тестах і в `scripts/demo_triage.py`;
- `llm`: реальну модель не підключали. Адаптер з методом `generate(prompt)` можна передати так само, як двійник;
- `TRIAGE_ALGORITHM=basic` (за замовчуванням) або `agent`.

**Правила класифікатора (`app/triage.py`, v1: налаштовано лише на D01–D04 і таблиці §2 методички):**
- *Категорія:* за картками `data/category_cards.json`. Для кожної картки рахуються слова назви й опису, що починаються з її ключових слів. Береться картка з найбільшим балом; за рівних балів діє порядок account → backend → frontend → other; якщо збігів немає, береться C-OTHER. Ті самі бали дають до двох карток для запиту до моделі.
- *Пріоритет:* перевірки йдуть у порядку **high → low → medium**.
  - **high:** «втрату даних»; або «порушен…» разом із «доступ…»; або («всіх користувачів» / «всім користувачам») разом із («обхідного шляху немає» / «немає обхідного шляху»).
  - **low:** «працюють», «збоїв немає», «просимо додати», «косметич…», «побажан…».
  - **medium:** усе інше (часткова проблема, є обхідний шлях, бракує відомостей).
- *Підсумок:* опис без зайвих пробілів (до 160 символів; довший обрізається до першого речення).
