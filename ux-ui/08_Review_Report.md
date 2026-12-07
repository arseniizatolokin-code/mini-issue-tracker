# 08 — Review Report (G6)

**Об'єкт:** Figma-макет (`exports/*.png`, 14 frames) і прототип P1 проти `05_Figma_Brief_v1.0.md` і `03_Screen_Map_and_Contracts_v1.0.md`.
**Рецензент:** AI-асистент (Claude Code), перегляд PNG у повному розмірі та зчитування зв'язків з Figma; результати тесту P1 — від студента (`07`).

## Чек-лист brief
| Вимога | Frame | Результат |
|---|---|---|
| Screen ID у назві кожного frame | усі 14 | OK |
| S-02: таблиця ID/Title/Status/Priority/Assignee, порядок за ID, 8 зразкових заявок | S-02-A | OK, дані збігаються з D-sample |
| Important = high AND ≠ CLOSED → #1, #2, #6 | S-02-B | OK |
| На Important фільтри вимкнені й зберігають значення | S-02-B | Вимкнені, але показують OPEN/medium, тоді як на S-02-A стоїть All/All → DEF-R-04 |
| Порожні стани S-02-C/D/E з текстами brief | S-02-C, D, E | OK |
| M-01: тільки Title*, Description (optional), Priority = medium; Cancel/Create | M-01 ×3 | OK; полів статусу/ID/виконавця немає |
| Помилка «Title must be 3–120 characters» під Title | M-01 Title error | Текст є, але оформлений як звичайна підказка → DEF-R-03 |
| S-03: Back, #ID Title, бейдж, Priority, Assignee, Created at, Description | S-03 OPEN/CLOSED/#9 | OK; у #9 «Just now (UTC)» замість дати → DEF-R-01 |
| Save changes неактивна, доки немає змін | S-03 OPEN, #9 | OK |
| Кнопки статусу лише дозволені: OPEN → Start progress, Close issue; CLOSED → текст | S-03 OPEN, #9, CLOSED | OK |
| CLOSED: Edit неактивний з «Closed issues cannot be edited», коментарі доступні | S-03 CLOSED | OK; немає «No comments yet» при порожньому списку → DEF-R-02 |
| Коментарі: author · time · text, від старих до нових; Author за замовчуванням Agent A | S-03 OPEN | OK (2 коментарі) |
| S-03-NF «Issue 999 not found» + Back | S-03-NF | OK |
| REF-01: матриця статусів, приклади Status block, правило Important, дані, навігація, приклади помилок | REF-01 | OK |
| Виключення (без логіну, ролей, іконок, чекбоксів, bulk, пошуку, сортування) | усі | OK, не виявлено |
| Ціль переходу Create → #9 | — | Не було після F1 → DEF-F1-01, закрито F2 |
| Навігація Back відновлює попередній стан S-02 | прототип | Порушено → DEF-P1-01, виправлено |

## Висновок
Макет відповідає brief за всіма обов'язковими правилами: Important, матриця статусів, склад полів M-01, стан CLOSED. Два дефекти, що блокували сценарії прототипу (DEF-F1-01, DEF-P1-01), закрито. Чотири дрібні візуальні дефекти (DEF-R-01…04) свідомо відкладено, бо на перевірку правил не впливають. Деталі — `09_Defect_Change_Log.md`.
**Стан:** READY для low-fidelity здачі, з відкритими minor-дефектами.
