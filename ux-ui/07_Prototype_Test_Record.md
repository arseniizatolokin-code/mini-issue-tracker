# 07 — Prototype Test Record (P1)

**Тестувальник:** Арсеній Затолокін. **Дата:** 2026-12-07. **Режим:** Figma Present, Flow 1 (старт S-02-A All), браузер.
**Прототип:** https://www.figma.com/design/jZQf5UgmQFTVMQZqhzspsx/Mini-Issue-Tracker-%E2%80%94-UX-v1 (зв'язки — `P1_Prototype_Connections.md`).
Час виконання кожного кроку не заміряли, тому в таблиці лише результат.

| # | Сценарій | Очікування (UT / AC) | Результат студента | Висновок |
|---|---|---|---|---|
| 1 | All → вкладка Important | лише #1, #2, #6 у порядку ID (UT Important, D-07) | «да» | PASS |
| 2 | Important → All issues | повний список #1–#8 | «да» | PASS |
| 3 | Create issue → поле Title → Create; Cancel | M-01 лише з Title/Description/Priority; Create → S-03 #9 (OPEN, medium, —); Cancel → список без нової заявки | «да» | PASS |
| 4 | Відкрити #1 (OPEN) → Back | кнопки Start progress і Close issue; Back повертає до списку | «когда жму моргает Back to issues» | PASS з зауваженням: при кліку на неінтерактивні кнопки статусу Figma підсвічує єдину активну зону — Back. Кнопки статусу в прототипі не працюють (OBS-01) |
| 5 | Відкрити #3 (CLOSED) → Back | форма Edit неактивна з приміткою, коментарі доступні, «Closed — no further status changes» | «вроде да» | PASS (невпевнено) — підтверджено також рецензією PNG (`08_Review_Report.md`) |

**Після тесту** у рецензії знайдено DEF-P1-01 (Back з S-03 завжди вів на All, а REF-01 вимагає повернення до попереднього стану). Виправлено на дію Back. Повторну перевірку «Important → #1 → Back → Important» студент ще не виконав.

**Межі:** це статичний прототип. Він не перевіряє збереження, валідацію, переходи статусів чи API. Їх перевіряють тести pytest ЛР2–ЛР3 (T07–T12).
