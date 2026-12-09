# Нитридные MXene: что реально есть в refDoc

[← KB](../README.md) · [INDEX](../INDEX.md)

**Вывод в одну строку:** в refDoc нитридные MXene представлены только top-down (Ti4N3Tx из Ti4AlN3 в фторидном расплаве, 550 °C). **Ни bottom-up, ни ванадиевых нитридов нет** — это главный пробел базы (см. [GAPS](../GAPS.md)).

| Факт | Где | Статус |
|---|---|---|
| Нитридных MXene мало; нитридные MAX менее стабильны, HF не подходит | [lim2022](../cards/lim2022-synthesis.md) p4, p7 | в обзоре |
| Первый нитридный MXene Ti4N3Tx: Ti4AlN3 + LiF/NaF/KF, 550 °C | [kruger2024](../cards/kruger2024-moltensalt.md) p3, p9; [zhou2021](../cards/zhou2021-max-to-mxene.md) p17 | в двух обзорах; первоисточник (Urbankowski 2016) отсутствует |
| Деламинация Ti4N3Tx TBAOH | [zhou2021](../cards/zhou2021-max-to-mxene.md) p20 | вторично |
| Фторид-свободных расплавов для нитридных MXene не найдено; роль кислорода предполагается | [kruger2024](../cards/kruger2024-moltensalt.md) p10 | мнение авторов обзора |
| Кубический TiN вместо слоя — конкурент слоистой фазе при TiCl4+N2 (в плазме) | [rd2016](../cards/rd2016-proceedings.md) p471–474 | прямой аналог риска «rock-salt vs kinetic» |

Связь с STATE.json: пункты `literature_verified` (V2NTx ACS Nano 2025, Talapin Science 2023) **не подкреплены файлами в refDoc** → запросы R-01, R-02 в [SEND](../../SEND/REQUESTS.md).

## Обновление 2026-12-08 (новые PDF)
- Bottom-up Cl-нитрид: [wang2023-si](../cards/wang2023-si.md) (640 °C, ~2 sccm TiCl4, 0.5 sccm N2) и независимо [yue2024-gasphase](../cards/yue2024-gasphase.md) (650 °C; **NH3 не подходит**).
- Единственный V-нитридный MXene: [ngozichukwu2025-v2ntx](../cards/ngozichukwu2025-v2ntx.md) — top-down, O/OH-терминированный, Ga остаётся (~16%).
- Нерешено: V-аналог CVD Cl-нитрида в refDoc отсутствует → [P3 в SEND/tasks](../../SEND/tasks/perplexity/P3_non-ti-analogs.md).

## Идея для проекта из Yue 2024 (вывод, не измерение)
Yue получает активный газ **в отдельной горячей зоне** (TiCl4 над Ti-губкой, 1000 °C, TiCl4/Ti = 3 → TiCl3(g)), и только затем подаёт его с N2 в зону роста 600–700 °C. Для V аналог — V-губка + VCl4 → VCl3/VCl2(g). Это поднимает важность ΔHf(VCl2/VCl3) и летучести V-субхлоридов (G-03, задача P2) и снимает часть задачи «катализ/активация N на подложке» — активацию можно вынести из зоны роста.
