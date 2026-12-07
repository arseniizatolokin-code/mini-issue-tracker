# Зрізи Mini Issue Tracker

Розділи вказано посиланнями; правила не копіюються — єдине джерело — docs/.
Маршрути розміщено в app/routes.py; фабрика застосунку — app/main.py.

## A. Створення й читання
- Код (app/): schemas.py, services.py, routes.py, database.py, main.py
- Тести (tests/): conftest.py, test_issues.py
- Читати: docs/api-contract.md — розд. 1, 2, 3.3 POST /issues, 3.4 GET /issues (без фільтрів), 3.5 GET /issues/{id};
  docs/requirements.md — розд. 5.1–5.2 (контракт User, Issue), 8 (каталог результатів), 9 (порядок)
- Критерії: docs/requirements.md — US-01 (AC-01-01…AC-01-04), US-02 (AC-02-01…AC-02-03)
- Сценарії: T01, T02, T03, T13

## B. Зміни й стани
- Код (app/): schemas.py, services.py, routes.py
- Тести (tests/): test_issues.py
- Читати: docs/requirements.md — розд. 6 (матриця статусів), 7 (правила PATCH), 8;
  docs/api-contract.md — 3.6 PATCH /issues/{id}, 3.7 PATCH /issues/{id}/status
- Критерії: docs/requirements.md — US-04 (AC-04-01…AC-04-04), US-05 (AC-05-01…AC-05-04), US-06 (AC-06-01…AC-06-03)
- Сценарії: T07, T08, T09, T10, T14

## C. Коментарі
- Код (app/): schemas.py, services.py, routes.py
- Тести (tests/): test_comments.py
- Читати: docs/requirements.md — розд. 5.3 (контракт Comment), 6 (операції над CLOSED);
  docs/api-contract.md — 3.8 POST і 3.9 GET /issues/{id}/comments
- Критерії: docs/requirements.md — US-07 (AC-07-01…AC-07-04)
- Сценарії: T11, T12

## D. Фільтри
- Код (app/): services.py, routes.py
- Тести (tests/): test_issues.py
- Читати: docs/api-contract.md — 3.4 GET /issues, параметри status і priority; docs/requirements.md — розд. 2.2 (Q-03)
- Критерії: docs/requirements.md — US-03 (AC-03-01…AC-03-03)
- Сценарії: T04, T05, T06

## E. Рекомендація FR-08 (ЛР4)
- Код (app/): triage.py, routes.py (маршрут triage), main.py (налаштування провайдера)
- Тести (tests/): test_lr4_triage.py, test_lr4_agent.py; новий тест — окремим файлом tests/test_lr4_*.py
- Читати: docs/api-contract.md — 3.10 POST /issues/{id}/triage, 3.6 PATCH /issues/{id};
  docs/requirements.md — US-08 (AC-08-01…AC-08-08)
- Критерії: docs/requirements.md — US-08 (AC-08-01…AC-08-08)
- Обмеження: провайдер у тестах — лише MockLLM з app/triage.py; без мережі; маршрут triage не змінює заявку
