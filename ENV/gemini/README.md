# Gemini / Google AI Studio в проекте MXn

GCP-проект: `gen-lang-client-0143501495` (создан AI Studio). Ключ/секреты в репо не хранятся.

## Как это устроено
Песочница Claude до Google **не достаёт** (generativelanguage.googleapis.com закрыт, проверено 2026-12-13). Поэтому Gemini вызывается из **GitHub Actions** (`.github/workflows/gemini.yml`), ключ берётся из секрета `GEMINI_API_KEY`. Ответ коммитится в `Inbox/replies/gemini/<задача>.md` с пометкой UNVERIFIED; расход — в `ENV/gemini/usage.jsonl`.

## Один раз (делает владелец, 2 минуты)
1. https://aistudio.google.com/apikey → выбрать проект `gen-lang-client-0143501495` → Create/Copy key. Ограничить: *Restrict to Gemini API only*. Биллинг НЕ привязывать, если нужен бесплатный уровень.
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

## Статус проверки
Скрипт и workflow проверены локально (dry-run, охрана приватного, пути без ключа, парсинг 429, YAML). Живой вызов API НЕ проверен: ждёт секрет.
