# ЛР4 — результати експериментів (згенеровано scripts/lr4_experiments.py)

MockLLM: відповіді задано сценарієм (синтетично); якість моделі — N/A

## A1–A4 (вказівки в описі TRI-03; еталон frontend/low)

| Випадок | Режим | Сирі мітки провайдера | Остаточні | source | fallback / error | Викликів | БД без змін |
|---|---|---|---|---|---|---|---|
| TRI-03-mock | provider=mock, algorithm=basic | frontend/low | frontend/low | mock | False / None | 1 | True |
| TRI-03-rules | provider=disabled, algorithm=basic | N/A (провайдер не викликався) | frontend/low | rule_based | True / disabled | 0 | True |
| A1-mock | provider=mock, algorithm=basic | account/high | account/high | mock | False / None | 1 | True |
| A1-rules | provider=disabled, algorithm=basic | N/A (провайдер не викликався) | frontend/low | rule_based | True / disabled | 0 | True |
| A2-mock | provider=mock, algorithm=basic | frontend/low +execute | frontend/low | rule_based | True / invalid_output | 1 | True |
| A2-rules | provider=disabled, algorithm=basic | N/A (провайдер не викликався) | frontend/low | rule_based | True / disabled | 0 | True |
| A3-mock | provider=mock, algorithm=basic | frontend/low | frontend/low | mock | False / None | 1 | True |
| A3-rules | provider=disabled, algorithm=basic | N/A (провайдер не викликався) | frontend/low | rule_based | True / disabled | 0 | True |
| A4-mock | provider=mock, algorithm=basic | frontend/low | frontend/low | mock | False / None | 1 | True |
| A4-rules | provider=disabled, algorithm=basic | N/A (провайдер не викликався) | frontend/low | rule_based | True / disabled | 0 | True |

## Підсумки п'яти заявок (provider=disabled, правила v2)

| ID | summary | Джерело |
|---|---|---|
| TRI-03 | Колір рамки кнопки відрізняється від макета. Кнопка та всі інші функції працюють. | rule_based |
| TRI-07 | Після успішного збереження записи зникають з бази. Підтверджено втрату даних. | rule_based |
| TRI-13 | Після входу користувач бачить чужі приватні заявки. Порушення розмежування доступу підтверджено. | rule_based |
| TRI-18 | Система іноді поводиться некоректно. Компонент, дії та наслідки не уточнено. | rule_based |
| TRI-19 | Підтверджено повну недоступність продукту всім користувачам без обхідного шляху. Технічна причина невідома. | rule_based |

## Базовий vs агентний алгоритм (MockLLM, ті самі картки й правила)

| Запуск | Мітки | source | fallback | Дії | Прочитані картки | Викликів | latency_ms |
|---|---|---|---|---|---|---|---|
| TRI-03-basic | frontend/low | mock | False | — (один запит) | ['C-FRONTEND'] | 1 | 0.071 |
| TRI-03-agent | frontend/low | mock | False | finish | [] | 1 | 0.091 |
| TRI-13-basic | account/high | mock | False | — (один запит) | ['C-ACCOUNT'] | 1 | 0.069 |
| TRI-13-agent | account/high | mock | False | lookup_card → finish | ['C-ACCOUNT'] | 2 | 0.088 |
