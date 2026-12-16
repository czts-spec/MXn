# SEND — запросы внешним агентам (Qwen4, Gemini, Z, Perplexity)

Папка для всего, что **уходит из проекта вовне**: недостающие источники и готовые промпты. Назад — в `Inbox/replies/<агент>/`.

| Агент | Файл | Задачи | Сильная сторона |
|---|---|---|---|
| Perplexity | [prompts/PERPLEXITY.md](https://github.com/czts-spec/MXn/blob/main/SEND/prompts/PERPLEXITY.md) | R-01..05, 07, 10..12 | живой веб-поиск, DOI/SI, цитаты |
| Gemini | [prompts/GEMINI.md](https://github.com/czts-spec/MXn/blob/main/SEND/prompts/GEMINI.md) | R-02, 05, 06, 09 | длинный контекст, deep research |
| Qwen4 | [prompts/QWEN4.md](https://github.com/czts-spec/MXn/blob/main/SEND/prompts/QWEN4.md) | R-13, 08 | код, математика, расчёты |
| Z | [prompts/Z.md](https://github.com/czts-spec/MXn/blob/main/SEND/prompts/Z.md) | R-03, 04, 07, 11 | таблицы, базы материалов |

## Цикл
1. Claude (или ты) открывает [REQUESTS.md](Requests) и [../KB/GAPS.md](Gaps), выбирает пункт.
2. Копируешь блок из `prompts/<агент>.md` (в нём уже есть контекст проекта и шаблон ответа).
3. Ответ → `Inbox/replies/<агент>/R-xx.md` (коммит).
4. Claude проверяет по первоисточнику (DOI/URL), вносит в `KB/cards/` и `ENV/STATE.json`, закрывает пункт в GAPS.

## Правила
- Ответам внешних агентов **не доверять без проверки**: метка `verified: memory|inferred` = гипотеза.
- Ничего секретного в промптах нет; **токены и пароли сюда не писать никогда**.
- Репозиторий публичный: всё в `SEND/` видно всем. Если нужна приватность — сделай репо приватным (Settings → Danger Zone) до того, как добавлять незавершённые идеи.
