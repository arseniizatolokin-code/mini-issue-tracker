# 03 — Screen Map, Screen Contracts, Traceability (G2–G3) v1.0

Основа: `01_Input_Pack_v1.0.md`, `02_Decision_Log.md`. Нових продуктових вимог не додано.

## 1. Screen Inventory

| ID | Тип | Назва | Призначення | Source / D |
|---|---|---|---|---|
| S-02 | screen | Issues List | список, фільтри, вхід у деталі та створення | US-02, US-03, D-01 |
| S-02-A | state S-02 | All Issues | усі заявки в порядку створення, фільтри Status/Priority | AC-02-01, AC-03-01 |
| S-02-B | state S-02 | Important | priority = high AND status ≠ CLOSED | Q-03, D-09 |
| S-02-C | state S-02 | Empty — no issues | у базі 0 заявок | §8 «УСПІХ (порожній список)» |
| S-02-D | state S-02 | No results | фільтр не знайшов заявок (успіх, `[]`) | AC-03-02 |
| S-02-E | state S-02 | Important — empty | важливих відкритих немає | §8, D-09 |
| M-01 | modal | Create Issue | title, description, priority; Create / Cancel | US-01, D-01, D-04 |
| S-03 | screen | Issue Details | поля, редагування, статус, коментарі | US-02, US-04–US-07 |
| S-03-NF | state S-03 | Issue not found | відкрито неіснуючу заявку | AC-02-03, AC-07-03, D-10 |
| REF-01 | annotation | State reference | матриця статусів, приклади станів; **поза** продуктовими frames | §6, D-05 |

Немає окремих сторінок для редагування, статусу, виконавця, коментарів чи Important. Мінімум продуктових поверхонь — S-02, M-01, S-03. Figma frames: S-02-A, S-02-B, S-02-C, S-02-D, M-01 (3 стани), S-03 (OPEN), S-03 (CLOSED), S-03-NF, REF-01.

## 2. Переходи

| T-ID | From | Trigger | Preconditions | To | Видимий результат | Source |
|---|---|---|---|---|---|---|
| T-01 | S-02-A | вкладка Important | — | S-02-B | лише #1, #2, #6 | D-09 |
| T-02 | S-02-B | вкладка All | — | S-02-A | збережені фільтри (без фільтрів — усі 8) | D-01, D-07 |
| T-03 | S-02 | Create issue | — | M-01 | модальне вікно поверх списку | US-01 |
| T-04 | M-01 | Cancel | — | S-02 (той самий стан) | нічого не створено | D-01 |
| T-05 | M-01 | Create | title 3–120 | S-03 нової заявки (#9) | OPEN, medium, Unassigned | AC-01-01 |
| T-06 | M-01 | Create | title < 3 або > 120 після обрізання | M-01 (error) | «Title must be 3–120 characters», заявки немає | AC-01-02 |
| T-07 | S-02 | клік по Title рядка | — | S-03 цієї заявки | ті самі дані за ID | AC-02-02 |
| T-08 | S-03 | Back to issues | — | попередній стан S-02 | вкладка й фільтри збережено | D-07 |
| T-09 | S-03 (OPEN) | Start progress | статус OPEN | S-03 | status IN_PROGRESS | AC-05-01 |
| T-10 | S-03 (OPEN/IN_PROGRESS) | Close issue | статус ≠ CLOSED | S-03 (CLOSED) | редагування disabled, коментарі доступні | AC-05-01, R-04 |
| T-11 | S-03 | Save changes | статус ≠ CLOSED, дані валідні | S-03 | змінені лише надіслані поля | AC-04-01, AC-06-01/02 |
| T-12 | S-03 | Add comment | текст 1–1000 після обрізання | S-03 | коментар з автором і часом унизу списку | AC-07-01, AC-07-04 |
| T-13 | S-03 | Add comment | текст порожній / пробіли / > 1000 | S-03 (error) | «Comment text is required», коментар не додано | AC-07-02 |
| T-14 | S-02 | фільтр Status=CLOSED, Priority=medium | таких немає | S-02-D | «No issues match the filters» | AC-03-02 |
| T-15 | deep link `/issues/999` | відкрити #999 | заявки немає | S-03-NF | «Issue 999 not found» + Back → S-02-A | AC-02-03 |

Недопустимі дії **не створюють переходу**: недозволені статуси не мають кнопки; Save на CLOSED — disabled.

## 3. Screen Contracts

### S-02 Issues List
- **Visible data (рядок):** ID, Title (клікабельний, довгий — обрізається з «…», повний — у S-03), Status (badge), Priority (badge), Assignee (`—`, якщо немає). Порядок — за id.
- **Controls:**
  | C-ID | Label | Type | Enabled | Trigger → результат | Source |
  |---|---|---|---|---|---|
  | C-02-01 | All issues / Important | tabs | завжди | T-01 / T-02 | D-01, D-09 |
  | C-02-02 | Status: All, OPEN, IN_PROGRESS, CLOSED | select | на вкладці All | фільтр AND | AC-03-01 |
  | C-02-03 | Priority: All, low, medium, high | select | на вкладці All | фільтр AND | AC-03-01 |
  | C-02-04 | Create issue | button | завжди | T-03 | US-01 |
  | C-02-05 | Reset filters | link | у S-02-D і коли фільтр задано | фільтри → All | D-07 |
- На вкладці Important фільтри disabled, а їхні значення зберігаються до повернення на All.
- **Empty/no-results:** S-02-C «No issues yet. Create the first one.»; S-02-D «No issues match the filters» + «Reset filters».
- **Чому select, а не текстове поле:** значення фільтрів лише з канонічного переліку, тож AC-03-03 (неправильний регістр) у UI не виникає; перевірка 422 — рівень API.

### M-01 Create Issue
- **Inputs:** Title* (text, 3–120), Description (multiline, необов’язково, maxlength 2000), Priority (select low/medium/high, default **medium**).
- **Автоматично (не поля):** ID, Status OPEN, Assignee none, Created at.
- **Controls:** C-M-01 Create, C-M-02 Cancel.
- **States:** default; error «Title must be 3–120 characters» (title = "ab"); filled.

### S-03 Issue Details
- **Visible data:** `#ID Title`, Status badge, Priority, Assignee, Created at (UTC), Description.
- **Edit form (C-03-01…05):** Title, Description, Priority (low/medium/high), Assignee (Unassigned / Agent A / Agent B), **Save changes** (disabled, доки змін немає; надсилає лише змінені поля). Enabled, якщо status ≠ CLOSED; для CLOSED — уся форма disabled + примітка «Closed issues cannot be edited» (D-05, AC-04-04).
- **Status block (C-03-06…07):** поточний статус як текст; кнопки лише дозволених переходів: OPEN → [Start progress] [Close issue]; IN_PROGRESS → [Close issue]; CLOSED → кнопок немає, текст «Closed — no further status changes».
- **Comments (C-03-08…10):** список (author, created_at, text) у порядку створення; Author select (Agent A/Agent B, типово Agent A); Text (multiline); **Add comment**. Доступно і для CLOSED (AC-07-04).
- **Errors (тексти — placeholder; у реалізації `detail` API):** 422 під полем (напр. «Title must be 3–120 characters»); 409 банер (якщо стан змінився між переглядом і дією); success — оновлені значення на тому ж екрані.
- **Back to issues** (T-08); список перечитується при поверненні, тож заявка може увійти в Important або вийти з нього (UX-02).

### REF-01 State reference (поза продуктом)
Матриця статусів (§6 S1), приклади Status block для OPEN / IN_PROGRESS / CLOSED, приклад форми CLOSED (disabled), предикат Important і таблиця тестових даних. Ролей у S1 немає, тож **матриця прав за ролями не потрібна** — єдине обмеження прав залежить від статусу.

| Поточний \ Запитаний | OPEN | IN_PROGRESS | CLOSED |
|---|---|---|---|
| OPEN | поточний (без змін) | дозволено | дозволено |
| IN_PROGRESS | заборонено | поточний | дозволено |
| CLOSED | заборонено | заборонено | поточний |

## 4. Traceability і UI-тести

Рівні: **M** — видно в макеті; **P** — прототип; **API** — перевіряється лише реалізацією (тести pytest ЛР2–ЛР3).

| Source | Screen/State | C-ID / annotation | Test | Рівень |
|---|---|---|---|---|
| AC-01-01 | M-01 → S-03 #9 | C-M-01; defaults | UT-01 | M + P |
| AC-01-02 | M-01 error | Title error | UT-02 | M (стан); межі 3/120 — API |
| AC-01-03 | M-01 | немає полів status/id/assignee | UT-01 | M; 422 на зайві поля — API |
| AC-01-04 | — | — | — | API (test_data_persists_after_restart) |
| AC-02-01 | S-02-A | порядок за ID | UT-08 | M |
| AC-02-02 | S-03 | поля | UT-07 | M + P |
| AC-02-03 | S-03-NF | — | UT-09 | M |
| AC-03-01 | S-02-A з фільтрами | C-02-02/03 | UT-11 | M |
| AC-03-02 | S-02-D | — | UT-08 | M |
| AC-03-03 | — | select замість тексту | — | API (test_filter_priority_invalid_422) |
| AC-04-01 | S-03 | C-03-01…05 | UT-03 | M + P (симуляція) |
| AC-04-02 | S-03 | атомарність | — | API (test_patch_atomic_on_invalid_assignee) |
| AC-04-03 | — | — | — | API |
| AC-04-04 | S-03 CLOSED | форма disabled | UT-05 | M (запобігання) + API (409) |
| AC-05-01 | S-03 | C-03-06/07 | UT-04 | M + P |
| AC-05-02 | S-03 CLOSED, REF-01 | немає кнопок | UT-05 | M (запобігання) + API (409) |
| AC-05-03 | REF-01 | поточний статус не пропонується як дія | UT-04 | M (запобігання) + API |
| AC-05-04 | — | лише кнопки канонічних статусів | — | API |
| AC-06-01 / 06-02 | S-03 | Assignee select | UT-03 (кроки 2–3) | M |
| AC-06-03 | — | select лише з 2 користувачів | — | API |
| AC-07-01 | S-03 | C-03-08…10 | UT-06 | M + P |
| AC-07-02 | S-03 error | «Comment text is required» | UT-06 | M; 1001/автор 3 — API |
| AC-07-03 | S-03-NF | коментар до неіснуючої заявки з UI неможливий | UT-09 | M (запобігання) + API |
| AC-07-04 | S-03 CLOSED | коментарі enabled | UT-05 | M |
| Q-03 / D-09 | S-02-B | вкладка Important | UT-08 | M + P |

Покрито 25/25 AC: 15 мають прямий видимий доказ у макеті/прототипі; 4 (AC-04-04, AC-05-02, AC-05-03, AC-07-03) — UI лише запобігає дії, результат видно в API; 6 (AC-01-04, AC-03-03, AC-04-02, AC-04-03, AC-05-04, AC-06-03) — лише API. Усі API-рівні покриті тестами pytest ЛР2–ЛР3 (назви тестів звірено з `tests/`).

| UT | Контекст / передумова | Дія | Очікуваний видимий результат | Чого не доводить |
|---|---|---|---|---|
| UT-01 Create | S-02-A | Create issue → title «Search is broken» → Create | S-03 #9: OPEN, medium, Unassigned, Created at | збереження в БД |
| UT-02 Validation | M-01 | Title «ab» → Create | помилка біля Title, M-01 відкрите | серверну перевірку меж |
| UT-03 Edit/assign | S-03 #4 OPEN | 1) лише Priority → high → Save; 2) Assignee → Agent B → Save; 3) на #2 Assignee → Unassigned → Save | 1) змінено лише priority; 2) виконавець Agent B; 3) виконавця знято. Save disabled до змін | атомарність |
| UT-04 Status | S-03 #1 OPEN | Start progress, потім Close issue | IN_PROGRESS, потім CLOSED; кнопки змінюються за матрицею | серверну заборону |
| UT-05 Closed | S-03 #3 CLOSED | огляд | форма disabled, кнопок статусу немає, коментар доступний | 409 від API |
| UT-06 Comments | S-03 #1 | порожній текст → Add; потім текст → Add | помилка; потім коментар з Agent A і часом | persistence |
| UT-07 Navigation | S-02-A | клік #2 → Back | S-03 #2 → S-02-A з тими самими фільтрами | — |
| UT-08 Important | S-02-A | огляд порядку; вкладка Important | All: #1…#8 за зростанням; Important: #1, #2, #6 у цьому порядку; #3 (CLOSED high) відсутня | — |
| UT-09 Not found | — | відкрити #999 | S-03-NF «Issue 999 not found» | — |
| UT-11 Filters | S-02-A | Status=OPEN, Priority=high | лише #1, #6; #2 (IN_PROGRESS high) і #4 (OPEN medium) відсутні | — |
| UT-10 Scope | усі frames | огляд | немає delete, attachments, login, search, pagination, AI, history, bulk | — |
