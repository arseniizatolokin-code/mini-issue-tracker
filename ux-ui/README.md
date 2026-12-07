# Практичне заняття — від специфікації до перевіреного UX/UI-макета

**Виконавець:** Арсеній Затолокін (індивідуально).
**Джерело S1:** специфікація ЛР1 цього репозиторію (`docs/requirements.md`, `docs/api-contract.md`, тег `lab01-spec`).
`SD_Spec.docx` викладача студенту недоступний, тому, як дозволяє методичка («для іншого проєкту — актуальна погоджена версія»), використано власну специфікацію. Через це ID вимог, кількість US/AC (7 US, 25 AC) і правила (3 статуси, без ролей) відрізняються від прикладів методички.
**AI-інструменти:** замість ChatGPT Free для кроків G1–G6 використано Claude Code (claude-opus-5-5); Figma Agent — для F1. Журнал — `docs/ai-log.md`, розділ «Практика UX/UI».

| Крок | Артефакт | Стан |
|---|---|---|
| G1 Input Pack + контроль A | [`01_Input_Pack_v1.0.md`](01_Input_Pack_v1.0.md) | 25/25 AC, Source Check |
| G2 Decision Log | [`02_Decision_Log.md`](02_Decision_Log.md) | D-01…D-10 |
| G2–G3 Screen Map, Contracts, Traceability, UI-тести | [`03_Screen_Map_and_Contracts_v1.0.md`](03_Screen_Map_and_Contracts_v1.0.md) | UT-01…UT-11 |
| G4 Plan Review + контроль B | [`04_Plan_Review.md`](04_Plan_Review.md) | AI: NOT READY → 15 DEF виправлено; контроль B — погоджено студентом 2026-12-07 |
| G5 Figma brief + контроль C | [`05_Figma_Brief_v1.0.md`](05_Figma_Brief_v1.0.md), [`05_Figma_Launcher.txt`](05_Figma_Launcher.txt) | |
| F1 / P1 Figma-макет і прототип | посилання на Figma, `exports/*.png`, `07_Prototype_Test_Record.md` | |
| G6 Review + Defect Log | `08_Review_Report.md`, `09_Defect_Change_Log.md` | |

**Межі:** це low-fidelity макет і клікабельний прототип з підготовленими результатами; він не доводить збереження даних, роботу API чи серверні перевірки — їх доводять тести pytest ЛР2–ЛР3.

## Що виконав AI-асистент замість студента
- Усі текстові артефакти G1–G5 (Input Pack, Decision Log, Screen Contracts, Figma brief) склав AI; рішення D-01…D-10 запропонував AI.
- Виправлення 15 дефектів за AI-рецензією внесено AI-асистентом.
- Запис контролю B (`04_Plan_Review.md`) заповнив AI-асистент після того, як студент написав «одобряю»; граничні сценарії перевіряла AI-рецензія, а не студент вручну.
