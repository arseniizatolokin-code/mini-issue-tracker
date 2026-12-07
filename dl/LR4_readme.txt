ЛР4. AI-компонент для первинного опрацювання заявок (FR-08) — Mini Issue Tracker
Виконавець: Арсеній Затолокін (індивідуально)

Репозиторій: https://github.com/arseniizatolokin-code/mini-issue-tracker
Версія для перевірки: тег lab04-triage — https://github.com/arseniizatolokin-code/mini-issue-tracker/tree/lab04-triage
Початковий коміт: d7f9b2a (код lab03-verified); правила v1 до оцінювання: 185e1f6

Режим: без мережі — правила (provider=disabled) і тестовий двійник MockLLM; базова частина + агент; реальну LLM не підключали.
Результати: T1 + тести ЛР4 — 98 passed (покриття 97 %), ruff і Bandit чисті.
Правила на 20 контрольних заявках: rules-v1 — категорія 19/20, пріоритет 13/20, обидві 12/20, Hit@2 19/20; rules-v2 (після розбору помилок) — 20/20.

Що дивитися:
- docs/lab-04.md — звіт; розділ 8 — що зробив AI замість мене
- app/triage.py, POST /issues/{id}/triage; data/category_cards.json, data/triage-*.jsonl
- tests/test_lr4_triage.py, tests/test_lr4_agent.py, tests/test_lr4_skill.py
- scripts/evaluate_triage.py, scripts/lr4_experiments.py, scripts/demo_triage.py
- reports/lr4/ — прогони, метрики, A1–A4, порівняння агента, лог Skill
- docs/ai-log.md (AI-26…AI-31), docs/requirements.md (US-08, AC-08-01…08), docs/api-contract.md §3.10
- docs/ЛР4_захист_Затолокін.docx — письмове пояснення зі скриншотами (замість відео)
