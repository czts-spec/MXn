agent: Perplexity   request: R-01, R-02, R-12 (частично; R-03–R-05, R-07, R-10, R-11 не закрыты в этом проходе)   date: 2026-12-08

items:
  - id: R-01.1
    claim: Искомая работа — Ngozichukwu, Kubitza, Hoagland, Birkel, Djire, “Synthesis, Characterization, and Electrochemical Behavior of Layered Vanadium Nitride MXene”, ACS Nano 19(38), 34438–34448 (2025).
    source: https://doi.org/10.1021/acsnano.5c14516
    where: заголовок/метаданные статьи
    verified: fetched
    confidence: high
    note: Статья опубликована 2025-09-20 online / 2025-09-30 issue; открыта PMC-версия и SI.

  - id: R-01.2
    claim: V2NTx получен методом oxygen-assisted molten salt etching (O2-MSE) из V2GaN; это top-down синтез, а не CVD-рост снизу вверх.
    source: https://doi.org/10.1021/acsnano.5c14516
    where: Abstract; Methods/Results
    verified: fetched
    confidence: high
    note: В доступных фрагментах термин “MNene” используется авторами для нитридного аналога MXene.

  - id: R-01.3
    claim: Режим термообработки/травления: нагрев до 550 °C со скоростью 5 °C/min, выдержка 30 min, непрерывный поток Ar 400 mL/min.
    source: https://doi.org/10.1021/acsnano.5c14516
    where: Experimental/Methods; SI
    verified: fetched
    confidence: high
    note: Это подтверждённые параметры печи; полный состав расплава и масса реагентов требуют чтения полного текста/SI.

  - id: R-01.4
    claim: SI доступен бесплатно: nn5c14516_si_001.pdf, объём 910.4 KB.
    source: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12490019/
    where: Supplementary Material
    verified: fetched
    confidence: high
    note: Прямая ссылка на SI указана на странице PMC; полный разбор SI (состав солей, выход, XPS, толщина) не выполнен в этом проходе.

  - id: R-01.5
    claim: В статье сопоставляются V2GaN и V2GaC MAX-фазы, O2-assisted molten-salt-treated V2NTx и V2CTx, а также delaminated V2NTx/V2CTx по XRD.
    source: https://doi.org/10.1021/acsnano.5c14516
    where: Supporting Information, перечень файлов
    verified: fetched
    confidence: high
    note: Это подтверждает, что исходная MAX-фаза — V2GaN; количественные параметры решётки и терминаций пока не извлечены.

  - id: R-02.1
    claim: Работа Talapin et al. — Wang, D. et al., “Direct synthesis and chemical vapor deposition of 2D carbide and nitride MXenes”, Science 379(6638), 1242–1247 (2023); DOI 10.1126/science.add9204.
    source: https://doi.org/10.1126/science.add9204
    where: титульные метаданные
    verified: fetched
    confidence: high
    note: Авторы включают Wang, Zhou, Filatov, Cho, Lagunas, Wang, Vaikuntanathan, Liu, Klie, Talapin.

  - id: R-02.2
    claim: Ti2NCl2 получен реакцией Ti-фольги с TiCl4 и N2 при температуре выше 600 °C.
    source: https://arxiv.org/pdf/2212.08922.pdf
    where: текст препринта, обсуждение Fig. 2B,C,E,S22
    verified: fetched
    confidence: high
    note: Препринт arXiv:2212.08922 соответствует статье Science 2023; точное значение T, давление и расходы в этом проходе не извлечены.

  - id: R-02.3
    claim: Ti2NCl2 описан как phase-pure nitride MXene, полученный direct synthesis / CVD-подходом.
    source: https://arxiv.org/pdf/2212.08922.pdf
    where: Abstract/Results
    verified: fetched
    confidence: high
    note: “Phase-pure” относится к заявленному продукту синтеза; независимая перепроверка фазового состава не проводилась.

  - id: R-02.4
    claim: Работа Talapin 2023 упоминается как источник CVD-подхода к Ti2CCl2 и Ti2NCl2 в последующей статье Nature Communications 2024.
    source: https://doi.org/10.1038/s41467-024-54815-9
    where: Introduction/references
    verified: fetched
    confidence: high
    note: Статья NC 2024 — кандидат на “работу-продолжение”; её данные по Zr/Nb/V-аналогам требуют отдельного чтения.

  - id: R-12.1
    claim: US4693805A — патент “Method and apparatus for sputtering a dielectric target or for reactive sputtering”, заявитель/изобретатель Fazle S. Quazi, BOE Ltd; filed 1986-02-14, granted 1987-09-15.
    source: https://patents.google.com/patent/US4693805A/en
    where: Bibliographic data; Abstract
    verified: fetched
    confidence: high
    note: Патент касается импульсного/плавающего RF-распыления, а не газового геттерирования как отдельного режима.

  - id: R-12.2
    claim: Fig. 4(A) — waveform для sputtering cycle; Fig. 4(B) — waveform для charge-removal cycle.
    source: https://patents.google.com/patent/US4693805A/en
    where: Brief Description of Drawing; Detailed Description
    verified: fetched
    confidence: high
    note: Осцилляция — чередование фазы распыления и короткой фазы снятия положительного заряда с мишени.

  - id: R-12.3
    claim: В типовом варианте PRF1 работает на 13.56 MHz с регулируемым duty cycle; типовой диапазон duty cycle основного источника — 60–90%.
    source: https://patents.google.com/patent/US4693805A/en
    where: Detailed Description; claims
    verified: fetched
    confidence: high
    note: Для duty cycle 80% период Fig. 4A описан как 0.8 периода несущей 13.56 MHz; период Fig. 4B — оставшиеся 0.2 периода.

  - id: R-12.4
    claim: Во время sputtering cycle мишень T и анод A электрически изолированы от заземлённой камеры (“floating”); это позволяет задавать разность потенциалов T–A независимо от площади мишени.
    source: https://patents.google.com/patent/US4693805A/en
    where: Detailed Description
    verified: fetched
    confidence: high
    note: Заявленная цель — повысить скорость распыления диэлектриков и избежать проблем RF self-bias.

  - id: R-12.5
    claim: Во время charge-removal cycle второй источник PRF2 на короткое время делает мишень положительной относительно вспомогательного электрода, привлекая электроны и снимая накопленный положительный заряд.
    source: https://patents.google.com/patent/US4693805A/en
    where: Detailed Description; Fig. 4B
    verified: fetched
    confidence: high
    note: Короткая фаза обоснована большей подвижностью электронов по сравнению с ионами.

  - id: R-12.6
    claim: Патент также заявляет применение схемы для reactive sputtering, например Al → Al2O3, с частотами 25–75 kHz для высокоскоростного реактивного распыления.
    source: https://patents.google.com/patent/US4693805A/en
    where: Detailed Description; Fig. 6
    verified: fetched
    confidence: high
    note: Это относится к reactive sputtering Al2O3, а не к осаждению V–N плёнок.

  - id: R-03.0
    claim: Термохимическая таблица ΔHf°298, S°298, Cp(T) для VCl2/VCl3/VCl4/VN/V2N/TiCl2/TiCl4/TiN/AlCl3 и N2→2N не заполнена.
    source: not applicable
    where: not applicable
    verified: not applicable
    confidence: low
    note: Требуются отдельные запросы к JANAF/NIST, CRC и Materials Project/OQMD; без двух независимых источников значения не приводятся.

  - id: R-04.0
    claim: Существование и параметры фаз V–N–Cl (VNCl, V2NCl2, V3N2Cl и др.), а также предсказанные аналоги Ti/Zr/Hf/Nb не установлены в этом проходе.
    source: not applicable
    where: not applicable
    verified: not applicable
    confidence: low
    note: Нужны запросы к ICSD/CCDC, Materials Project, OQMD, AFLOW и первичной литературе.

  - id: R-05.0
    claim: Систематическая таблица CVD/ALD нитрида ванадия (VCl4/NH3, TEMAV, TDMAV и др.) не составлена.
    source: not applicable
    where: not applicable
    verified: not applicable
    confidence: low
    note: Требуется отдельный литературный проход по прекурсорам, T-окнам, GPC, фазам V2N/VN и примесям Cl/C/O.

  - id: R-07.0
    claim: Данные по подложкам Al/Cu/Ru/Ni, фазовой диаграмме Al–V–N, рискам AlN и эпитаксии VN/V2N не собраны.
    source: not applicable
    where: not applicable
    verified: not applicable
    confidence: low
    note: Требуются отдельные поисковые запросы и чтение первичных статей; “V2AlN” пока не подтверждён как установленный материал в рамках этого прохода.

  - id: R-10.0
    claim: Протоколы травления V2AlC/V2GaC → V2C, выходы, терминации и XPS V 2p не систематизированы.
    source: not applicable
    where: not applicable
    verified: not applicable
    confidence: low
    note: Нужны отдельные запросы по HF, Lewis-acid molten salts и O2-MSE.

  - id: R-11.0
    claim: Данные по Cl/Br/I-терминированным Ti3C2 MXene (стабильность, десорбция, DFT/XPS) не собраны.
    source: not applicable
    where: not applicable
    verified: not applicable
    confidence: low
    note: Требуется отдельный поиск по Ti3C2Cl2, Ti3C2Br2 и I-терминациям.

not_found:
  - R-01: полный состав расплава, точная масса/мольное соотношение реагентов, выход, параметры решётки, терминации по XPS/EDS, толщина/число слоёв, примеси и комментарии о V2AlN — не извлечены из полного текста/SI. Пробовал: DOI статьи, PMC full text, SI filename, поисковые запросы “V2NTx V2GaN molten fluoride 550 ACS Nano 2025 DOI”, “10.1021/acsnano.5c14516 V2NTx V2GaN molten salt 550 supporting information”.
  - R-02: точные pressure, flow rates, partial pressures TiCl4/N2, substrate, time, growth rate, механизм рост–изгиб–отрыв и полная серия работ по V/Zr/Nb Cl-нитридам — не извлечены. Пробовал: DOI, arXiv PDF, OSTI, поисковый запрос “Talapin Science 2023 Ti2NCl2 chemical vapor deposition TiCl4 N2 DOI”.
  - R-03: термохимические величины и два независимых источника для каждого соединения — не найдены в этом проходе.
  - R-04: экспериментальные/вычислительные фазы V–N–Cl и их параметры — не найдены в этом проходе.
  - R-05: систематическая таблица CVD/ALD VN/V2N — не составлена.
  - R-07: подложки и интерфейсные реакции — не исследованы.
  - R-10: V2AlC/V2GaC → V2C — не исследовано.
  - R-11: Cl/Br/I-терминации Ti3C2 — не исследованы.
  - R-12: работа Berg–Nyberg и её Fig. 4a не идентифицированы; найден только US4693805A, где Fig. 4a относится к waveform sputtering cycle, а не к газовому геттерированию. Пробовал: “US4693805A Berg Nyberg Fig 4a oscillations gettering”, “US4693805A Fig. 4(A) waveform sputtering gettering oscillations”.

conflicts:
  - R-01: В запросе указано “расплав фторидов ~550 °C”; найденная статья описывает oxygen-assisted molten salt etching при 550 °C в Ar. Состав солей и наличие/роль фторидов из доступных фрагментов не подтверждены; нельзя утверждать, что расплав именно фторидный.
  - R-02: В запросе указано “>640 °C”; препринт прямо говорит “above 600 °C”. Это не обязательно противоречие, но точное пороговое значение и полный температурный диапазон требуют сверки с Science/SI.
  - R-12: Формулировка “осцилляции при распылении/газовом геттерировании” не соответствует найденному содержанию US4693805A: патент описывает чередование sputtering и charge-removal циклов, а не газовое геттерирование.