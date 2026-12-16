# KB — база знаний для Claude (проект MXn)

> Для Claude: читать **после** `ENV/README.md` и `ENV/STATE.json`. Источники — `Inbox/refDoc/` (список — в INDEX.md). Здесь — карточки, темы, пробелы. Полный текст PDF в репо **не** дублируется (авторские права): при необходимости `python3 KB/tools/kb.py build` строит локальный кэш по страницам.

## Быстрый старт (30 секунд)
0. **Вики:** те же материалы в удобном виде — https://github.com/czts-spec/MXn/wiki (генерируется workflow `wiki.yml` из этого репо).
1. [GAPS.md](GAPS.md) — чего не хватает проекту (12 пунктов, с приоритетами) → оттуда запросы в [`SEND/`](../SEND/README.md).
2. [INDEX.md](INDEX.md) — все источники по релевантности (★5…★0).
3. `topics/` — выжимка по теме со ссылками на страницы PDF.
4. Проверить цитату: `python3 KB/tools/kb.py find "regex" -d <id>`; страницу целиком: `kb.py page <id> <N>`.

## Темы
| Тема | Страница | Главный источник |
|---|---|---|
| Нитридные MXene (что есть / чего нет) | [nitride-mxene](topics/nitride-mxene.md) | wang2023-si, yue2024, ngozichukwu2025 |
| Расплавы, Lewis-травление, Cl-терминация | [molten-salt](topics/molten-salt.md) | li2020, kruger2024 |
| Осцилляции → «поверхностный автомат» | [oscillations-and-state-machine](topics/oscillations-and-state-machine.md) | murakami2026, torii2024, sakai2002 |
| Плазма, TiCl4+N2, модель реактора | [plasma-cvd](topics/plasma-cvd.md) | rd2016 гл. «Nanopowders TiN», lopes-icp |
| MAX-фазы | [max-phases](topics/max-phases.md) | magnuson2017, zhou2021 |
| Синтез MXene (эталон) | [mxene-synthesis](topics/mxene-synthesis.md) | lim2022, downes2024 |
| Геометрия ограничения vs химия (формализм автора, `Inbox/LD`) | [geometry-over-chemistry](topics/geometry-over-chemistry.md) | Navrotsky 2003/2007, Hummer 2009 (внешняя сверка) |
| Периферия (энергетика и т.п.) | [peripheral](topics/peripheral.md) | — |

## Карта: как база связана с проектом
```mermaid
flowchart LR
  G[Цель: V-N MXene плёнка снизу вверх] --> M[Автомат: кольцевой счётчик 5-6 тактов]
  G --> S[Спейсер/терминация Cl,O,F]
  G --> P[Газ/плазма: N2, потоки]
  M --> O[oscillations-and-state-machine]
  S --> L[molten-salt]
  S --> N[nitride-mxene]
  P --> C[plasma-cvd]
  N -.пробел.-> X[GAPS: V2NTx, Talapin SI, термохимия VCl2]
  O -.пробел.-> Y[GAPS: газофазные осцилляторы]
```

## Правила базы
- Номера страниц в карточках — **страницы PDF**, не журнала.
- Поле `read` в шапке карточки: `targeted` — читались нужные разделы; `abstract` — только реферат (числа из таких карточек не цитировать без проверки).
- Дубликаты: 3 копии Magnuson & Mattesini 2017 (`magnuson2017-*`). Остальные файлы уникальны.
- Новые PDF → положить в `Inbox/refDoc/`, создать карточку по образцу, `kb.py check` (его же гоняет CI `.github/workflows/kb.yml`).
- Ответы внешних агентов (SEND) → `Inbox/replies/<agent>/`; Claude вносит проверенное в карточки и закрывает пункты GAPS.

- `Inbox/LD/` — 6 неопубликованных PDF автора (карточки `ld-*`): принцип важнее деталей, числа не цитировать без сверки (см. VERIFIED, раунд 2).
- **Проверенные факты и уровни доверия:** [VERIFIED.md](VERIFIED.md).
