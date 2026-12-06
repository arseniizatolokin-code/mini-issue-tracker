# Матриця виявлення T0/T1 × M1–M3

R0 = `lab02-implemented` = 5e48368. T0 = тести з `lab02-implemented`. T1 = тести з коміту 2e16bf4 (зафіксовано до першого прогону на мутаціях).
M1 = `lr3-m1` ad4d97d, M2 = `lr3-m2` 298cbce, M3 = `lr3-m3` 07063a6 (усі від R0; патчі — `m1.patch`…`m3.patch`).
Кожен прогін: `app/` з коміту коду + `tests/` із коміту набору, кожен тест — окрема БД у `tmp_path`. Скрипт — `matrix.py`, логи — `t0-*.log`, `t1-*.log`.

| Версія | R0 | Виявив T0? | Виявив T1? | Доказ у протоколі |
|---|---|---|---|---|
| M1. Повторне відкриття | T0 46/46, T1 53/53 | **так** — `test_closed_cannot_reopen` (T10) | **так** — T10 + `test_status_matrix_all_9_pairs` | `assert 200 == 409` (test_issues.py:212); матриця: `CLOSED->OPEN: HTTP 200, очікувався 409`, GET показав `OPEN` |
| M2. Частковий PATCH | | **так** — `test_patch_atomic_on_invalid_assignee` (T07) | **так** — той самий тест | PATCH `{"priority":"high","assignee_id":999}` → 422; GET: priority `high` замість `medium`, assignee 1 (test_issues.py:146) |
| M3. Збереження назви | | **ні** | **так** — `test_create_title_exact_roundtrip[O'Brien]` (AI) | `sqlite3.OperationalError: near "Brien": syntax error` при створенні (services.py:31); `Save button` створюється нормально |
| **MS** | | **2/3 = 66,7 %** | **3/3 = 100 %** | |

Чому T0 пропустив M3: у T0 немає жодної назви з апострофом — усі назви латиницею без лапок, тож склеювання SQL-рядка не проявлялося.
