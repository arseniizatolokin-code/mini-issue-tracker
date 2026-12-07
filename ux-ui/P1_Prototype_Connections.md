# P1 — зв'язки клікабельного прототипу

**Figma:** https://www.figma.com/design/jZQf5UgmQFTVMQZqhzspsx/Mini-Issue-Tracker-%E2%80%94-UX-v1
**Flow:** один — `Flow 1`, старт на S-02-A All. Усі переходи: On click → Navigate to, Instant.

| # | Frame | Елемент | Куди |
|---|---|---|---|
| 1 | S-02-A All | вкладка Important | S-02-B Important |
| 2 | S-02-B Important | вкладка All issues | S-02-A All |
| 3 | S-02-A All | Create issue | M-01 Default |
| 4 | M-01 Default | Cancel | S-02-A All |
| 5 | M-01 Filled | Cancel | S-02-A All |
| 6 | M-01 Filled | Create | S-03 #9 New |
| 7 | S-02-A All | рядок #1 | S-03 OPEN |
| 8 | S-02-A All | рядок #3 | S-03 CLOSED |
| 9 | S-02-B Important | рядок #1 | S-03 OPEN |
| 10 | S-03 OPEN | ← Back to issues | **Back** (попередній екран; до DEF-P1-01 — S-02-A All) |
| 11 | S-03 CLOSED | ← Back to issues | **Back** (попередній екран; до DEF-P1-01 — S-02-A All) |
| 12 | S-03 #9 New | ← Back to issues | S-02-A All |
| 13 | S-03-NF Not found | Back to issues | S-02-A All |
| 14 | M-01 Default | поле Title* | M-01 Filled (умовність: імітує введення даних) |

**Умовності прототипу:** Back у S-03 #9 New і S-03-NF веде на S-02-A (у #9 «назад» означав би повернення в модалку); введення тексту імітується переходом на M-01 Filled; фільтри, Save changes, кнопки статусу й Add comment не інтерактивні; S-02-C/D/E, M-01 Title error, S-03-NF — статичні стани без вхідних переходів.

**Хто виконав:** зв'язок №1 студент створив вручну в Figma; помилкову зв'язку S-02-C → S-02-D і зайвий Flow 2 видалив, а зв'язки №2–14 створив AI-асистент (Claude Code через Figma Plugin API у браузері, на прохання студента). Він же після рецензії замінив дії №10–11 на Back (DEF-P1-01). Перелік вище — фактичний стан файла, зчитаний з Figma після змін.
