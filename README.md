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

**Правила v2** (після прогону `rules-v1` на TRI; початкова оцінка збережена окремо в `reports/lr4/metrics-rules-v1.json`):

| Помилка v1 | Яке правило дало хибний результат | Зміна у v2 |
|---|---|---|
| TRI-06 medium замість high | «альтернативи немає» не входило в маркери «немає обхідного шляху» | додано «альтернативи немає» |
| TRI-11 medium замість high | «Усі користувачі» не входило в маркери «всім» | додано «усі користувачі» |
| TRI-19 medium замість high | «без обхідного шляху» не входило в маркери | додано «без обхідного шляху» |
| TRI-15 high замість low | «порушен…» + «доступ…» спрацювало на «доступ і робота **не порушені**» | порушення доступу — лише фраза «порушен… [слово] доступ…» без «не» перед нею |
| TRI-10 medium замість low | «робота не порушена» не вважалося ознакою low | додано low-маркер «не порушен» |
| TRI-16 medium замість low | дрібна помилка в тексті (§2) не розпізнавалась | low: «помилк… в назві/тексті» |
| TRI-20 medium замість low | побажання «Хотілося б…» не розпізнавалось | low-маркер «хотілося б» |
| TRI-14 other замість account | «дозволу» не було серед ключових слів C-ACCOUNT | ключове слово «дозвол» |

Прогін `rules-v2`: 20/20. Але v2 налаштовано за помилками на тих самих 20 заявках, тож це вже не незалежна оцінка: чесна оцінка якості — `rules-v1`.

**Оцінювання:** `.venv\Scripts\python.exe scripts\evaluate_triage.py --run-id rules-v2` → `reports/lr4/run-*.jsonl`, `metrics-*.json`.

**Команди ЛР4 (без мережі):**
```powershell
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe scripts\evaluate_triage.py --run-id rules-v2
.venv\Scripts\python.exe scripts\lr4_experiments.py
.venv\Scripts\python.exe scripts\demo_triage.py basic
.venv\Scripts\python.exe scripts\demo_triage.py agent
```
- `pytest`: T1 із ЛР3 разом із тестами ЛР4 (`tests/test_lr4_*.py`) — 98 тестів.
- `evaluate_triage.py`: правила й пошук карток на 20 контрольних заявках.
- `lr4_experiments.py`: A1–A4, п'ять підсумків, базовий режим проти агента (MockLLM).
- `demo_triage.py`: демонстрація для захисту. Агентний режим вмикається перемикачем `agent` у скрипті, а в застосунку — змінною `TRIAGE_ALGORITHM=agent`.

**Обмеження пошуку:** ключові слова — початки слів без морфології: «вхід» не збігається з «входу». Реальну LLM не підключали.
