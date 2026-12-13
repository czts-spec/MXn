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

## Лимиты (free tier, проект «Default Gemini Project», снято с aistudio.google.com/rate-limit 2026-12-13)
| Модель | RPM | TPM | RPD | Для чего |
|---|---|---|---|---|
| gemini-4-hydrogen | 5 | 250K | 20 | сильная модель: трудные разборы, мало вызовов |
| gemini-3.8 / 3.6 / 3-flash(-preview) | 5 | 250K | 20 | запас по качеству, у каждой своя квота |
| gemini-2.5-flash-lite | 10 | 250K | 20 | |
| gemini-3.5-flash-lite, 3.1-flash-lite | 15 | 250K | **500** | массовая выжимка, триаж, структурирование |
| gemma-4-31b / 26b | 30 | **16K** | 14 400 | только короткие промпты (TPM 16K) |
| gemini-4-neon/carbon/argon, 3.1-pro | 0 | 0 | 0 | платный уровень |
Search grounding на Gemini 3+ в free: 0. Квоты на проект, не на ключ; RPD сбрасывается в полночь Pacific.

**Ёмкость в сутки** с флагом `--chain` (по умолчанию в workflow): ~990 вызовов, из них ~900 на двух flash-lite; сильных (hydrogen + flash) около 90. Скрипт сам уходит на следующую модель цепочки, когда у текущей кончился бюджет (запас 10%) или пришёл 429; в ответе всегда указана модель. TPM-оценка защищает от промптов, которые не влезут (оценка грубая: символы/3, PDF байты/8).
Пауза между вызовами 60/RPM на каждую модель, на 429 ждём `retryDelay`, при дневной квоте не ретраим.
Пакеты: `task` = папка → все `*.md`; PDF-вложения `attach` (≤18 МБ; большой PDF съедает TPM минуты).

## Приватность (важно)
Бесплатный уровень: Google использует промпты/ответы для улучшения продуктов, их могут читать люди. Скрипт **блокирует** всё из `Inbox/LD` (неопубликованные работы) для задач и вложений; обход только `--allow-private` и только на платном проекте. Репозиторий публичен: в `SEND/`, `Inbox/replies/` попадает всё, что закоммичено.

## Статус проверки (2026-12-13)
Ключ работает: список моделей получен (HTTP 200: gemini-4-hydrogen, 3.8-flash, 4-carbon/neon, deep-research-*, и др.; полный список в `preflight.txt`). Боевой вызов G3 на `gemini-4-hydrogen`: 413 токенов на входе, 580 на выходе, finish=STOP, ответ в `Inbox/replies/gemini/G3_switzer.md`.
Ограничение: без `search` (grounding) модель веба не видит и честно отвечает «не найдено»/«из памяти». Для задач по источникам — прикладывать PDF (`attach`) или платный grounding. Чисто веб-поиск остаётся за Perplexity/Claude.

## Журнал (2026-12-13)
- G1 (Wang SI, 56 стр.) и G2 (Wang arXiv vs Yue) выполнены на gemini-4-hydrogen с PDF-вложениями (`SEND/tasks/gemini_attached/`); ответы в `Inbox/replies/gemini/*_attached.md`. Проверка по тексту PDF: G1 37/37 цитат на указанных страницах; G2 16/18 автоматически, 2 расхождения чисто технические (перенос слова «single-phase» в PDF; «640ºC» стоит на схеме Fig. 2A, текстом не извлекается). Всё равно метка UNVERIFIED до переноса в KB.
- Сбой G2 (первый запуск): шаг коммита упал, т.к. checkout привязан к SHA на момент dispatch, а main уже ушёл вперёд (G1). Ответ потерян, вызов израсходован (квота hydrogen: потрачено 4 из 20, в usage.jsonl 3). Исправлено: коммит-шаг сбрасывается на свежий origin/main и накладывает только свои файлы.
- Правило: PDF-вложения считать по страницам (~1000 токенов/стр); Wang SI = ~48K токенов на входе.
