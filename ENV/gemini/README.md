# Gemini / Google AI Studio в проекте MXn

GCP-проект: `projects/287735049052` (AI Studio). Секрет `GEMINI_API_KEY` лежит в Actions secrets, в репо ключей нет.

## Как это устроено
Песочница Claude до Google **не достаёт** (generativelanguage.googleapis.com закрыт, проверено 2026-12-13). Поэтому Gemini вызывается из **GitHub Actions** (`.github/workflows/gemini.yml`), ключ берётся из секрета `GEMINI_API_KEY`. Ответ коммитится в `Inbox/replies/gemini/<задача>.md` с пометкой UNVERIFIED; расход — в `ENV/gemini/usage.jsonl`.

## Один раз (делает владелец, 2 минуты)
1. Ключ создан в AI Studio (имя «Gemini API Key for MXn», 2026-12-13); секрет `GEMINI_API_KEY` в репо установлен. Перевыпуск: aistudio.google.com/apikey, затем обновить секрет.
2. GitHub → repo MXn → Settings → Secrets and variables → Actions → New repository secret: имя `GEMINI_API_KEY`, значение — ключ. (В чат ключ не вставлять.)
3. https://aistudio.google.com/rate-limit → переписать реальные RPM/RPD нужных моделей в `limits.json` (ниже дефолты — осторожные догадки, не факты).

## Запуск из сессии Claude
`POST /repos/czts-spec/MXn/actions/workflows/gemini.yml/dispatches` с `{"ref":"main","inputs":{"task":"SEND/tasks/gemini","dry_run":"false"}}`. По умолчанию `dry_run=true` (ничего не отправляет). Параллельные запуски сериализуются (`concurrency`), т.к. квота общая на проект, а не на ключ.

## Лимиты и экономия
- Квоты считаются **на проект**; новые ключи в том же проекте квоту не увеличивают. RPD сбрасывается в полночь по Pacific.
- Скрипт держит паузу 60/RPM между вызовами, на 429 ждёт `retryDelay`, при дневной квоте останавливается (не жжёт ретраи), прекращает на 90% RPD (`daily_safety`).
- Пакеты задач: `task` = папка → все `*.md` подряд; PDF-вложения `attach` (≤18 МБ).
- Search grounding на Gemini 3+ в бесплатном уровне недоступен.

## Приватность (важно)
Бесплатный уровень: Google использует промпты/ответы для улучшения продуктов, их могут читать люди. Скрипт **блокирует** всё из `Inbox/LD` (неопубликованные работы) для задач и вложений; обход только `--allow-private` и только на платном проекте. Репозиторий публичен: в `SEND/`, `Inbox/replies/` попадает всё, что закоммичено.

## Статус проверки (2026-12-13)
Ключ работает: список моделей получен (HTTP 200: gemini-4-hydrogen, 3.8-flash, 4-carbon/neon, deep-research-*, и др.; полный список в `preflight.txt`). Боевой вызов G3 на `gemini-4-hydrogen`: 413 токенов на входе, 580 на выходе, finish=STOP, ответ в `Inbox/replies/gemini/G3_switzer.md`.
Ограничение: без `search` (grounding) модель веба не видит и честно отвечает «не найдено»/«из памяти». Для задач по источникам — прикладывать PDF (`attach`) или платный grounding. Чисто веб-поиск остаётся за Perplexity/Claude.
