# 02 — Decision Log

UX-рішення — це **не** нові вимоги S1, а спосіб їх показати. AI (Claude) лише пропонує; статус APPROVED ставить студент.
Погоджує: **Арсеній Затолокін** (розробник і рецензент, індивідуальна робота); до погодження статус — PROPOSED. Версії артефактів, яких стосується рішення, — v1.0.

| ID / статус | Рішення | Source / обґрунтування |
|---|---|---|
| D-01 / PROPOSED | Desktop, grayscale, low-fidelity. Один екран списку S-02 з вкладками **All / Important** і фільтрами Status + Priority; створення — модальне вікно M-01. | Формат навчального дизайну; US-02, US-03 |
| D-02 / PROPOSED | Автентифікації немає (S1 §1). Екрана входу немає. Автор коментаря обирається у полі «Author» (Agent A / Agent B, типово **Agent A**) — так само, як `author_id` в API. Замість S-01 — анотація «No authentication: test directory of 2 users». | S1 §1 «Межа ідентифікації»; AC-07-01; UQ-02 |
| D-03 / PROPOSED | Пріоритет завжди має значення: low / medium / high; типове — medium. Варіанта «Not set» і «скинути» немає. | R-01, AC-01-01; UQ-04 |
| D-04 / PROPOSED | Під час створення виконавця немає (поле не показується в M-01). Призначення — у формі редагування S-03: Unassigned / Agent A / Agent B. | A-03, US-06 |
| D-05 / PROPOSED | Редагування закритої заявки показується **disabled** з поясненням (форма лишається видимою). Для статусу показуються кнопки **лише дозволених** переходів; для CLOSED кнопок немає, замість них текст «Closed — no further status changes». Недозволені переходи не мають елементів керування. | R-03, R-04; UQ-03 |
| D-06 / PROPOSED | Редагування title/description/priority/assignee — одна форма з кнопкою **Save changes** (один PATCH, атомарно). Save надсилає **лише змінені поля** і disabled, доки змін немає, тож порожнє тіло `{}` з UI не надсилається. Статус — окремий блок: кнопки лише дозволених наступних статусів (**Start progress**, **Close issue**). Успіх лишає користувача на S-03. | FR-03 «статус — окремою операцією», R-05 |
| D-07 / PROPOSED | Повернення з S-03 відновлює попередню вкладку й фільтри списку. | Навігаційний контекст |
| D-08 / PROPOSED | Макет — фіктивні дані (вибірка нижче); прототип — заздалегідь підготовлені результати, без справжнього API. | Межі симуляції |
| D-09 / PROPOSED | Вкладка **Important** = представлення того самого списку: priority = high AND status ≠ CLOSED. Технічно — два запити FR-02 (`OPEN&high`, `IN_PROGRESS&high`) з об’єднанням на клієнті та **сортуванням за id** (порядок створення); якщо будь-який із двох запитів невдалий — стан помилки без часткового списку. Нового ендпойнта чи поля немає. | Q-03, R-06; UQ-01 |
| D-10 / PROPOSED | Помилки: 422 — текст біля поля; 409 — банер у блоці дії («Issue is CLOSED and cannot be edited»); 404 — стан S-03-NF «Issue 999 not found» з кнопкою повернення. Тексти в макеті — placeholder-и; у реалізації показується `detail` API дослівно. | R-09, NFR-02, api-contract §1; UQ-05 |

## Тестові дані (однакові в усіх frames)

| ID | Title | Status | Priority | Assignee | Important? |
|---|---|---|---|---|---|
| #1 | Login fails on Safari | OPEN | high | Agent A | так |
| #2 | Export to CSV is slow | IN_PROGRESS | high | Agent B | так |
| #3 | Typo on settings page | CLOSED | high | Agent A | **ні** (CLOSED) |
| #4 | Add dark theme | OPEN | medium | — | ні |
| #5 | Update footer links | IN_PROGRESS | low | Agent A | ні |
| #6 | Crash on empty comment | OPEN | high | — | так |
| #7 | Old logo in emails | CLOSED | low | Agent B | ні |
| #8 | Improve error text | OPEN | low | — | ні |

All показує 8 заявок; Important — лише #1, #2, #6. Ключові перевірки: #3 (high, але CLOSED → не входить), #6 (high без виконавця → входить).
