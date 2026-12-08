Qwen4 request

Вычисления выполнены полностью (14.2 с, все файлы записаны; предупреждение pip про aiohttp — не ошибка расчёта, NEB отработал на ase 3.29.0). Теперь источники по R-08.



Выполнил поиск в интернете





Завершено размышление



```
agent: claude (код и математика)   request: R-13, R-08   date: 2026-12-09
```

Статус исполнения: R-13 (а,б) — **исполнено** в code_interpreter (python 3.10.9, numpy 2.2.6, scipy 1.15.3); (в) EMT-smoke — **исполнено** (ase 3.29.0, установлен через pip; предупреждение pip о конфликте aiohttp на расчёт не повлияло, прогон завершён за 14.2 с, все файлы на месте). QE `pw.x` недоступен — NEB для нитрида **не запускалось**, дана заготовка. Все числа ниже — из лога, не ожидания.

# R-13

## (а) Кольцевой счётчик: N≥5 необратимых «диодных» стадий + запаздывающее восстановление

**Модель** (цепь Гудвина, только прямые переходы = диодность; b=K=1, x*=10):

```
dx₁/dt = a/(1 + x_N(t−τ)^p) − x₁
dxᵢ/dt = xᵢ₋₁ − xᵢ,  i=2..N
```

Характеристическое уравнение: `(λ+1)^N = −G·e^(−λτ)`, петлевое усиление `G = p·θ`, `θ = x*^p/(1+x*^p)`.

**Критерий Хопфа (вывод + численная проверка):**

- τ=0: `G > sec(π/N)^N` (secant-условие циклического отрицательного feedback; Tyson–Othmer, memory), `ω_H = tan(π/N)`.
- τ>0: `N·atan(ω) + ωτ = π`, `G_c = (1+ω²)^(N/2)`, `p_c = G_c/θ`.
- **Необходимое условие: p>1 при любом τ** (т.к. G_c(τ)≥1 всегда). Диодность сама по себе автоколебаний не даёт.

| sec(π/N)^N | p_c (числ., Jacobian) | ω_H    | T_H=2π/ω_H [1/b] |        |
| ---------- | --------------------- | ------ | ---------------- | ------ |
| 3          | 8.0000                | 8.0000 | 1.7321           | 3.628  |
| 4          | 4.0000                | 4.0004 | 1.0000           | 6.283  |
| 5          | 2.8854                | 2.8892 | 0.7265           | 8.648  |
| 6          | 2.3704                | 2.3802 | 0.5774           | 10.883 |

Задержка восстановления снижает порог кооперативности (N=5):



| τ [1/b]   | 0     | 0.5   | 1     | 2     | 10    | 100   |
| --------- | ----- | ----- | ----- | ----- | ----- | ----- |
| p_c (N=5) | 2.889 | 2.337 | 2.023 | 1.684 | 1.187 | 1.085 |
| p_c (N=6) | 2.380 | 2.072 | 1.870 | 1.625 | 1.193 | 1.085 |
| T_H (N=5) | 8.65  | 9.91  | 11.10 | 13.35 | 29.86 | 210.0 |

Контрольные симуляции (ODE — LSODA; DDE — метод шагов, RK45, rtol 1e-8):



| N, p, τ   | G     | G_c   | амплитуда x₁      | период (симуляция) | T_H   |
| --------- | ----- | ----- | ----------------- | ------------------ | ----- |
| 5, 2.5, 0 | 2.492 | 2.885 | 0.0000 (затухает) | —                  | 8.65  |
| 5, 3.5, 0 | 3.499 | 2.885 | 25.49             | 9.33               | 8.65  |
| 6, 2.6, 0 | 2.593 | 2.370 | 18.06             | 11.27              | 10.88 |
| 5, 1.8, 1 | 1.772 | 2.004 | 0.0000 (затухает) | —                  | 11.10 |
| 5, 2.2, 1 | 2.186 | 2.004 | 19.89             | 11.58              | 11.10 |
| 5, 1.5, 2 | 1.454 | 1.650 | 0.0000 (затухает) | —                  | 13.35 |
| 5, 1.9, 2 | 1.876 | 1.650 | 35.45             | 14.25              | 13.35 |

Порог воспроизведён с двух сторон во всех 7 случаях. **Проектный вывод (inferred):** переключатель «отравление катализатора нитридом» даёт эффективную резкость p>1; при p≈2 автоколебания возможны уже при τ≳1/b; при p≈1.7 — при τ≳2/b. N=6 мягче N=5.

Код (ядро; полный исходник — в прогоне):

```
python
import numpy as np, math
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
th = lambda p: 1/(1+10.0**-p)                    # theta при x*=10, K=1
def hopf(n, tau):
    w = brentq(lambda w: n*math.atan(w)+w*tau-math.pi, 1e-12, 60)
    return w, (1+w*w)**(n/2)                    # omega_H, G_c
def rhs(y, xd, a, p):
    d = np.empty_like(y); d[0] = a/(1+xd**p)-y[0]; d[1:] = y[:-1]-y[1:]; return d
def sim_dde(n, p, tau, t_end=600.0):            # метод шагов
    a = 10.0*(1+10.0**p); yc = np.full(n, 10.0); yc[0] *= 1.01; sols = []
    for k in range(int(math.ceil(t_end/tau))):
        t0, t1 = k*tau, min((k+1)*tau, t_end)
        fun = (lambda t, y: rhs(y, 10.0, a, p)) if k == 0 else \
              (lambda t, y, pr=sols[k-1]: rhs(y, float(pr(t-tau)[-1]), a, p))
        s = solve_ivp(fun, (t0, t1), yc, rtol=1e-8, atol=1e-10, dense_output=True)
        sols.append(s.sol); yc = s.y[:, -1]
    return sols
# пример: n=5, p=2.2, tau=1 -> устойчивый предел. цикл, период ~11.6 (T_H=11.10)
```

## (б) KMC поверхностного автомата

Модель: 5 тактов `[V, N, V, Cl, reset]`; 3 типа сайтов-акцепторов (V, N, Cl) + reset. Постоянная подача 1/3:1/3:1/3 (состав не модулируется). Любое встраивание тактирует счётчик; совпавшая частица: E=0.27 эВ, несовпавшая: E=0.62 эВ; ν=10¹³ с⁻¹. Точный BKL (2 конкурирующих канала на такт), 256 ячеек × 2000 циклов на точку, seed 20261209. Определения: `r = exp(ΔE/kT)` (пошаговая селективность); `R_meas` = правильные/неправильные события (аналитика 5r/9); когерентность = длина серии полностью правильных циклов (цензурированные хвосты исключены → mean слегка занижен).



| T [K] | ΔE [эВ] | r      | R_meas | 5r/9   | coh_mean | coh_med | coh_p90 | coh_max | q_meas |
| ----- | ------- | ------ | ------ | ------ | -------- | ------- | ------- | ------- | ------ |
| 600   | 0.35    | 870.7  | 484.2  | 483.7  | 91.6     | 64      | 215     | 692     | 0.9897 |
| 700   | 0.35    | 331.0  | 183.1  | 183.9  | 35.5     | 25      | 82      | 329     | 0.9731 |
| 750   | 0.35    | 224.9  | 124.9  | 124.9  | 24.3     | 17      | 56      | 262     | 0.9609 |
| 800   | 0.35    | 160.3  | 88.9   | 89.0   | 17.2     | 12      | 40      | 195     | 0.9455 |
| 900   | 0.35    | 91.2   | 50.7   | 50.7   | 9.7      | 7       | 23      | 102     | 0.9070 |
| 600   | 0.40    | 2290.1 | 1228.6 | 1272.3 | 212.9    | 156     | 470     | 1370    | 0.9959 |
| 900   | 0.40    | 173.7  | 97.1   | 96.5   | 18.8     | 13      | 44      | 185     | 0.9500 |

Сверка с ожиданиями (честно, без подгонки):

- Ожидание **R=170…2850** при 600–900 K ⇒ ΔE=0.398…0.411 эВ. Заявленный зазор 0.62−0.27=0.35 эВ даёт r=91…871 — **ниже** ожидания. Вариант ΔE=0.40 эВ (напр. 0.27/0.67) попадает: r=174…2290.
- Ожидание **coh≈3…50** (mean≈r/9) ⇒ ΔE=0.256…0.316 эВ. **Два ожидания несовместимы в одно-зазорной пуассоновской модели** (см. conflicts). Медианная когерентность при ΔE=0.35 попадает в 3–50 при T≥700 K.
- Барьерный клок даёт t_cycle≈0.04–0.24 нс — нефизично для роста; реальный клок задаётся потоком прекурсоров. r и когерентность от клока не зависят (inferred).

```
python
import numpy as np, math
kB = 8.617333262e-5; nu = 1e13; S = 5
rng = np.random.default_rng(20261209)
def kmc(T, E1=0.27, E2=0.62, cells=256, ncyc=2000):
    kT = kB*T; r = math.exp(-(E1-E2)/kT)
    pc = np.array([r/(r+2)]*4 + [r/(r+1)])          # 4 такта осаждения + reset
    steps = cells*ncyc*S
    corr = rng.random(steps) < pc[np.tile(np.arange(S), steps//S)]
    perfect = corr.reshape(cells, ncyc, S).all(axis=2)
    runs = []
    for row in perfect:
        bad = np.flatnonzero(~row)
        if len(bad): runs += (np.diff(np.concatenate(([-1], bad)))-1).tolist()
    runs = np.array(runs)
    return dict(r=r, R_meas=corr.sum()/max((~corr).sum(),1),
                coh_mean=runs.mean(), coh_med=np.median(runs), coh_max=runs.max())
for T in (600, 700, 750, 800, 900): print(T, kmc(T))   # порядок вызовов = таблица
```

## (в) NEB: ASE+QE

**EMT smoke-test — исполнено.** V, N, Cl в параметризацию EMT не входят, поэтому проверка цепочки NEB на Al-адатоме/Al(100) (2×2×3, 7 образов, FIRE, fmax 0.05): относительные энергии образов `[0, 0.0604, 0.1825, 0.2368, 0.1825, 0.0604, 0]` эВ → **барьер 0.2368 эВ**. Это проверка методологии, **не** барьер для нитридов.

```
python
from ase.build import fcc100, add_adsorbate
from ase.calculators.emt import EMT
from ase.constraints import FixAtoms
from ase.optimize import FIRE
from ase.mep import NEB                      # ase>=3.23; иначе from ase.neb import NEB
slab = fcc100('Al', size=(2,2,3), vacuum=7.0)
z = slab.positions[:,2]; slab.set_constraint(FixAtoms(mask=z < z.min()+2.5))
d = slab.cell[0,0]/2
ini = slab.copy(); add_adsorbate(ini,'Al',height=1.8,position=(d/2,d/2))
fin = slab.copy(); add_adsorbate(fin,'Al',height=1.8,position=(d/2+d,d/2))
for at in (ini,fin): at.calc = EMT(); FIRE(at,logfile=None).run(fmax=0.03,steps=300)
imgs = [ini]+[ini.copy() for _ in range(5)]+[fin]
for im in imgs[1:-1]: im.calc = EMT()
neb = NEB(imgs, method='improvedtangent'); neb.interpolate()
FIRE(neb,logfile=None).run(fmax=0.05,steps=400)
E = [im.get_potential_energy() for im in imgs]; print(max(E)-E[0])   # 0.2368 eV
```

**QE-заготовка — не запускалось (pw.x нет).** Файл `neb_qe_template.py`: VN(001) rocksalt 2×2×4 (a=4.13 Å — memory, сверить релаксацией), адатом N, bridge→bridge, CI-NEB; VN(111) полярный — нужна терминация/реконструкция + дипольная коррекция (см. R-08). Ключевые блоки:

```
python
from ase.build import bulk, surface, add_adsorbate
from ase.calculators.espresso import Espresso, EspressoProfile
profile = EspressoProfile(command="pw.x", pseudo_dir="./pseudo")
pp = {"V":"V.pbe-spn-kjpaw_psl.1.0.0.UPF", "N":"N.pbe-n-kjpaw_psl.1.0.0.UPF",
      "Cl":"Cl.pbe-n-rrkjus_psl.1.0.0.UPF"}          # TODO: имена сверить по каталогу
input_data = {"system":{"ecutwfc":60,"ecutrho":480,"occupations":"smearing",
              "degauss":0.01,"nspin":2,"starting_magnetization(1)":0.3,"input_dft":"PBE"},
              "electrons":{"conv_thr":1e-6,"mixing_beta":0.3}}
# DFT+U, QE>=7.1 — карточка (синтаксис ASE input_data["hubbard"] сверить с версией):
#   HUBBARD (ortho-atomic)
#   U V-3d 3.25        # старт из MP-практики; сканировать U=0..4 эВ
calc = Espresso(profile=profile, pseudopotentials=pp, input_data=input_data, kpts=(4,4,1))
slab = surface(bulk("VN", crystalstructure="rocksalt", a=4.13), (0,0,1),
               layers=4, vacuum=8.0).repeat((2,2,1))
# далее: FixAtoms нижних 2 слоёв, relax концов, NEB(climb=True), BFGS fmax=0.05
```

# R-08 — items (по шаблону)

```
yaml
agent: claude   request: R-08   date: 2026-12-09
items:
  - id: R-08.1
    claim: "U_eff(V) = 3.25 эВ, калиброван ТОЛЬКО по оксидам (V2O3/VO2/V2O5); металлический VO из калибровки исключён"
    source: "https://docs.materialsproject.org/methodology/materials-methodology/calculation-details/gga+u-calculations/hubbard-u-values"
    where: "таблица Calibrated U, строка V; раздел Caveats"
    verified: fetched
    confidence: high
    note: "U для фазовой стабильности, не для барьеров/зон; зависит от псевдопотенциала; перенос на металлический VN не обоснован"
  - id: R-08.2
    claim: "метод калибровки U по oxidation energies: Wang, Maxisch, Ceder, PRB 73, 195107 (2006)"
    source: "doi:10.1103/PhysRevB.73.195107"
    where: "ref [3] на странице MP Hubbard U Values"
    verified: fetched
    confidence: high
    note: "DOI сверен по открытой странице MP; текст статьи не открывал"
  - id: R-08.3
    claim: "альтернатива переносу U: линейный отклик (самосогласованный U для конкретной среды)"
    source: "doi:10.1103/PhysRevB.71.035105"
    where: "Cococcioni & de Gironcoli, ref [2] на странице MP"
    verified: fetched
    confidence: high
    note: "DOI со страницы MP; статья не открывалась; рекомендация для VN/V2N — inferred"
  - id: R-08.4
    claim: "рекомендация для VN: baseline U=0 (металл), скан U=0..4 эВ; для V2N-монослоя тест U=2..4 эВ; величина ΔE(U) для VN/V2N в открытых источниках не найдена"
    source: "локальный вывод из R-08.1 (исключение металлического VO)"
    where: "-"
    verified: inferred
    confidence: medium
    note: "численной зависимости ΔE(U) нет — не выдумываю; см. not_found"
  - id: R-08.5
    claim: "объёмный B1-VN — немагнитный металл (Pauli-парамагнетик); сообщения о магнетизме относятся к наноструктурированному VN"
    source: "обзор 'Synthesis, electron transport properties of transition metal nitrides' (ResearchGate 272391653)"
    where: "сниппет поиска; полный текст не открыт"
    verified: memory
    confidence: medium
    note: "первичный источник сейчас не открыт; для V2N- MXene магнетизм зависит от терминации — не проверено"
  - id: R-08.6
    claim: "NEB TiN(111), FCC→HCP: Ti 1.907 эВ, N 1.006 эВ, Si 0.337/1.503 эВ (VASP)"
    source: "doi:10.1016/j.commatsci.2013.04.036"
    where: "Ren et al., Comput. Mater. Sci. 77 (2013) 102–107, Highlights"
    verified: fetched
    confidence: high
    note: "без дипольной коррекции (см. R-08.8); терминации указаны в тексте статьи, полный текст paywalled"
  - id: R-08.7
    claim: "NEB TiN(111) с дипольной коррекцией, 0 K: Ti fcc→hcp 1.76 (GGA)/1.80 (LDA) эВ; N 1.04/1.06 эВ; hcp→fcc: Ti 0.74, N 0.26 эВ (GGA)"
    source: "https://www.diva-portal.org/smash/get/diva2:951185/FULLTEXT01.pdf"
    where: "Sangiovanni et al., Surf. Sci. 649 (2016), Table 4"
    verified: fetched
    confidence: high
    note: "N подвижнее Ti на (111) — наоборот, чем на (001)"
  - id: R-08.8
    claim: "дипольная коррекция обязательна для полярных TiN(111); конечные T снижают эффективные барьеры: Ti 1.55→1.02±0.10 эВ, N 0.79→0.61±0.05 эВ (CMD 600–1800 K); A: Ti 0.41e13, N 3.70e13 с⁻¹"
    source: "https://www.diva-portal.org/smash/get/diva2:951185/FULLTEXT01.pdf"
    where: "абстракт; Table 5"
    verified: fetched
    confidence: high
    note: "0 K NEB ≠ эффективный Ea при рабочих T; γ(TiN): (001)~1.3, (111)~4.5–5.0 Дж/м² (excerpt Patsalas, MSE R 123 (2018), там же)"
  - id: R-08.9
    claim: "Ti-адатом/TiN(001): hopping между fourfold hollow по <100>; D_corr(T) = 4.5e-4 см²/с · exp(−0.55 эВ/kT)"
    source: "https://www.sciencedirect.com/science/article/abs/pii/S0039602814001010"
    where: "Sangiovanni et al., Surf. Sci. 627 (2014) 34–41, абстракт"
    verified: fetched
    confidence: high
    note: "абстракт прочитан в блоке 'Cited by' страницы Ren 2013; сама страница Surf. Sci. не открывалась"
  - id: R-08.10
    claim: "N/TiN(001): стабилен threefold-сайт (связь с N_surf); прецессия ~0.3 эВ (DFT); FFH→threefold 0.9 эВ (MEAM, обратный 5.1 — артефакт); обмен N_ad/N_surf: NEB DFT 0.60, AIMD 0.69±0.09, CMD 0.54±0.02 эВ; транспорт <110>: AIMD 1.39±0.15 эВ (A≈12e13); десорбция N2 парой N_ad/N_surf: AIMD 1.37±0.30 эВ; рекомбинация N_ad/N_ad ~2 эВ (редко)"
    source: "https://www.diva-portal.se/smash/get/diva2:760305/FULLTEXT01.pdf"
    where: "Sangiovanni et al., препринт DiVA:760305, §3.1–3.2, Fig. 4"
    verified: fetched
    confidence: high
    note: "T=1200–2500 K; N проходит лишь несколько ячеек до десорбции; анионные вакансии катализируют диссоциацию N2"
  - id: R-08.11
    claim: "N/VN(001): N-адатом стабилен atop-V, диффузия через FFH; обмен N_ad/N_surf → десорбция N2 → вакансия; вакансии катализируют диссоциативную хемосорбцию N2 (1600–2300 K)"
    source: "doi:10.1021/acs.jpcc.6b02652"
    where: "Sangiovanni et al., J. Phys. Chem. C 120 (2016) 12503–12516, абстракт"
    verified: fetched
    confidence: high
    note: "численных барьеров в абстракте нет; полный текст не извлечён"
  - id: R-08.12
    claim: "пары процессов с зазором ≈0.3 эВ на TiN(001) реальны: прецессия N ~0.3 vs обмен 0.60 эВ; FFH→threefold ~0.3 vs FFH→FFH ~0.6 эВ — порядок заявленного зазора 0.27–0.62 эВ правдоподобен"
    source: "локальный вывод из R-08.10"
    where: "-"
    verified: inferred
    confidence: medium
    note: "для VN чисел нет; перенос TiN→VN — гипотеза"
  - id: R-08.13
    claim: "типичные ошибки PBE+D3: D3 без экранирования завышает адсорбцию на металлах (нужен vdWsurf: Ruiz, Liu, Zojer, Scheffler, PRL 108, 146103 (2012)); Grimme D3: JCP 132, 154104 (2010), doi:10.1063/1.3382344; статические 0 K барьеры расходятся с эффективными при T в обе стороны (R-08.8 vs R-08.10)"
    source: "PRL 108, 146103 (2012); doi:10.1063/1.3382344"
    where: "-"
    verified: memory
    confidence: medium
    note: "статьи сейчас не открывал (существование подтверждено сниппетами); величина ошибки PBE для адсорбции ~0.1–0.3 эВ — memory, low"
```

## Лог запуска (сжатый) и файлы

```
python 3.10.9 | numpy 2.2.6 | scipy 1.15.3 | ase 3.29.0
R-13a: 7/7 симуляций согласны с критерием Хопфа (табл. выше)
R-13b: 7 точек KMC, 256×2000 циклов каждая; R_meas vs 5r/9: ≤3.5% (статистика)
R-13c: NEB EMT barrier = 0.2368 eV (7 images); QE: не запускалось
elapsed: 14.2 s
```

| Файл (каталог `mxn_r13_out/`)       | Размер           |
| ----------------------------------- | ---------------- |
| goodwin_results.json                | 4096 B           |
| kmc_results.json / kmc_results.csv  | 3418 / 629 B     |
| neb_emt.traj / neb_emt_results.json | 13873 / 379 B    |
| neb_qe_template.py                  | 2446 B           |
| limit_cycles.png / selectivity.png  | 102298 / 40365 B |
| run_log.txt                         | 4260 B           |

## NOT_FOUND

- **U для V именно в VN/V2N и ΔE(U)**: запросы `vanadium nitride VN DFT Hubbard U magnetic ground state`, `V2N MXene DFT+U vanadium magnetic` — чисел нет; страница JPCC 128 (2024) «V2N MXene for Hydrogen Storage» не извлеклась. Кандидат: Moore et al. 2024, high-throughput U/J (escholarship qt24j1v5gc) — не открывал.
- **Магнитное состояние VN, первичный источник**: RG-обзор 272391653 — только сниппет; DFT-статья по B1-VN не открыта.
- **NEB-барьеры Cl на TiN(111)/VN(111)**: запрос `chlorine Cl adsorption diffusion TiN VN nitride surface DFT barrier` — найдено Cl/TiO2 (не то); указатель: MDPI Coatings 10, 712 (2020), TiCl4 на нитридах — не открывал, чисел нет.
- **NEB V-адатомов на VN и вообще VN(111)**: не найдено; есть только N/VN(001) AIMD (без чисел в абстракте).
- **QE pw.x**: недоступен в песочнице — NEB нитрида не запускалось.

## CONFLICTS

1. **Ожидания R-13б внутренне несовместимы**: R=170…2850 ⇒ ΔE≈0.40 эВ; coh=3…50 ⇒ ΔE≈0.26–0.32 эВ. Одна одно-зазорная модель оба диапазона при 600–900 K не даёт. Разрешение: либо разные определения R (пошаговое r vs событийное 5r/9), либо дополнительный канал decoherence (отравление/дрейф), либо ΔE≈0.40 и T≥800 K.
2. **Зазор 0.35 эВ vs ожидание R**: при 0.27/0.62 эВ r=91…871 — ниже 170…2850; вариант 0.27/0.67 (ΔE=0.40) попадает.
3. **Ti/TiN(111)**: 1.907 эВ (Ren 2013) vs 1.76 эВ GGA (Sangiovanni 2016) — авторы 2016 указывают на игнорирование дипольной коррекции в прежних DFT.
4. **Знак поправки конечных T**: Ti/N на (111) CMD снижает Ea (1.55→1.02; 0.79→0.61), а N<110>/TiN(001) AIMD повышает (~0.9 статич. → 1.39±0.15). Не усреднять — механизмы разные.
5. **MEAM-артефакт**: обратный барьер FFH←threefold 5.1 эВ и «неподвижные» N-адатомы в CMD — переоценка связи N_ad/N_surf самими авторами; классические потенциалы для N использовать осторожно.
6. **EMT 0.2368 эВ (Al/Al(100))** — только smoke-test; на нитриды не переносить.
7. 

Источники поиска

87

1.https://www.cond-mat.de/events/correl12/manuscripts/cococcioni.pdf

4 The LDA+U Approach: A Simple Hubbard Correction for Correlated

by M Cococcioni · Cited by 105 — One of the most well known and well documented failures of Density Functional Theory. (DFT) [1, 2] is certainly represented by Mott insulators .

2.https://escholarship.org/content/qt24j1v5gc/qt24j1v5gc.pdf

"High-throughput determination of Hubbard U and Hund J values for

by GC Moore · 2024 · Cited by 224 — This study provides a high-throughput computational analysis of the U and J values for transition metal d-electron states in a representative set of over 2000

3.https://laro.lanl.gov/view/pdfCoverPage?instCode=01LANL_INST&filePid=13163455050003761&download=true

First-principles investigation of uranium mononitride (UN)

by V Kocevski · Cited by 59 — We compare the crystallographic properties, density of states, the DFT X-ray photoelectron spectra and phonon dispersions calculated using the different

4.https://www.science.gov/topicpages/j/jahn-teller+lattice+distortions

jahn-teller lattice distortions

In LaCoO3, the thermal activation of the Co ions from a nonmagnetic ground state to an intermediate spin state gives rise to orbital degeneracy. This leads

5.https://pubs.aip.org/aip/apr/article-pdf/doi/10.1063/5.0039979/19739371/031305_1_online.pdf

Recent progress on 2D magnets: Fundamental mechanism,

by X Jiang · 2021 · Cited by 558 — This review covers the essential progress on 2D magnets, with an emphasis on the current understanding of the magnetic exchange interaction, the databases of 2D

6.https://www.diva-portal.org/smash/get/diva2:1642546/FULLTEXT04.pdf

Ab initio driven modeling of advanced nuclear fuels

by H LIU · 2022 · Cited by 1 — With the development of clean energy sources such as nuclear power, it has become more important to use advanced nuclear fuels to improve economic.

7.https://docs.epw-code.org/PapersUsingEPW/Papers.html

Papers using EPW

DFT studies of the effect of magnetic ordering and Hubbard U on the properties of UN. Journal of Physics and Chemistry of Solids (2025). 1177. Xiao Zhang et al

8.https://pubs.acs.org/jpccck/article/128/4/1612/165706/V2N-MXene-for-Hydrogen-Storage-First-Principles

V2N MXene for Hydrogen Storage: First-Principles Calculations

by S Saharan · 2024 · Cited by 49 — monolayer and bilayer V2N MXenes have been studied for hydrogen storage performances through first-principles computations.

9.https://www.researchgate.net/publication/366071484_Exploring_a_novel_class_of_Janus_MXenes_by_first_principles_calculations_structural_electronic_and_magnetic_properties_of_Sc_2_CXT_X_O_F_OH_T_C_S_N·Jul17,2026

structural, electronic and magnetic properties of Sc 2 CXT, X = O, F, OH; T =

Exploring a novel class of Janus MXenes by first principles calculations: structural, electronic and magnetic properties of Sc 2 CXT, X = O, F,

10.https://arxiv.org/html/2609.02800v1·Sep2,2026

First Principle Analysis of the Magnetism and Electronic Structure

The electronic, magnetic, and mechanical properties of Fe 2XSi, where X is titanium (Ti) and vanadium (V), are investigated using computational

11.https://dspace.zcu.cz/bitstreams/5af3c71c-45f5-4fb5-8ccf-74f754fed7ea/download

Journal of Magnetism and Magnetic Materials

by M Fatima · 2025 · Cited by 6 — The DFT study confirmed that MnO2 adsorbed V2C MXene changed from nonmagnetic (in V2C MXene) to a strong ferromagnetic with a magnetic moment of

12.https://perso.uclouvain.be/jean-christophe.charlier/wp-content/papercite-data/pdf/champagne2018.pdf

Electronic and vibrational properties of V2C-based MXenes

by A Champagne · 2018 · Cited by 270 — First, the atomic structures of V2C-based MXene phases are optimized, and their respective dynamical stabilities are discussed. Second,

13.https://www.sciencedirect.com/science/article/abs/pii/S235221432200065X

Revealing structural, mechanical, and electronic properties of M4C3 (M = Sc

by H Chibani · 2022 · Cited by 32 — MXene monolayers based on first-principle calculations. Two-dimensional transition metal carbides and nitrides, known as MXenes, electromagnetic interference

14.https://pubs.aip.org/aip/apr/article-pdf/doi/10.1063/5.0039979/19739371/031305_1_online.pdf

Recent progress on 2D magnets: Fundamental mechanism,

by X Jiang · 2021 · Cited by 558 — First of all, the magnetic properties of MXene are influenced by the total number of d electrons. The M site can be also occupied by the ordered double

15.https://www.science.gov/topicpages/f/first-principles+materials+study

first-principles materials study: Topics by

We use the first-principles calculation based on density functional theory (DFT) to investigate the hydrogen storage of Li decorated coronene graphene.

16.https://www.academia.edu/71020656/Double_transition_metal_MXenes_with_wide_band_gaps_and_novel_magnetic_properties

Double transition metal MXenes with wide band gaps and novel magnetic

The study systematically explores Ti-centered MXenes with various surface metals and terminations using density functional theory. TiCr2C2 is identified as a

17.https://hal.science/hal-02013007v1/file/PhysRevB.97.115439.pdf

Electronic and vibrational properties of V_2C-based MXenes

by A Champagne · 2018 · Cited by 270 — First, the atomic structures of V2C-based MXene phases are optimized, and their respective dynamical stabilities are discussed. Second,

18.https://link.aps.org/doi/10.1103/PhysRevB.97.035406

Effects of surface vibrations on interlayer mass transport: Ab initio

by DG Sangiovanni · 2018 · Cited by 26 — Adatom-descent energy barriers determined via ab initio. Ti interlayer transport on TiN(001) occurs essentially exclusively via direct hopping

19.https://link.aps.org/doi/10.1103/PhysRevB.86.155443

Dynamics of Ti, N, and TiN x (x=1-3) admolecule transport on TiN(001

by DG Sangiovanni · 2012 · Cited by 69 — Adatom diffusion barriers are calculated by DFT on relaxed TiN(001) slabs consisting of five atomic layers and six vacuum layers, for a total

20.https://www.sciencedirect.com/science/article/abs/pii/S0039602814001010

Ti adatom diffusion on TiN(001): Ab initio and classical molecular

by DG Sangiovanni · 2014 · Cited by 50 — Ti adatoms on TiN(001) surfaces migrate between neighboring fourfold hollow sites primarily along in-plane < 100 > channels. are used to determine diffusion

21.https://www.diva-portal.org/smash/get/diva2:760305/FULLTEXT01.pdf

Ab-initio and classical molecular dynamics simulations of N2

N adatoms are chemisorbed in threefold sites close to a N surface atom and between the two diagonally-opposed neighboring Ti surface atoms on TiN(001).

22.https://pmc.ncbi.nlm.nih.gov/articles/PMC7649840/

Anomalous versus Normal Room-Temperature Diffusion …… - PMC

by V Gervilla · 2020 · Cited by 33 — Ti Adatom Diffusion on TiN(001): Ab Initio and Classical Molecular Dynamics Simulations. …… Ti Adatom Descent Pathways and Rates from TiN/TiN(001) Islands.

23.https://www.scilit.com/publications/ea8c646fb35c331a202c529c25d17c71

Ti adatom diffusion on TiN(001): Ab initio and classical molecular

Ti adatom diffusion on TiN(001): Ab initio and classical molecular dynamics simulations. Authors: D.G. Sangiovanni. D.G. Sangiovanni. DED. Edström.

24.https://pubs.acs.org/jpccck/article/120/23/12503/846937/Ab-Initio-Molecular-Dynamics-Simulations-of

Ab Initio Molecular Dynamics Simulations of Nitrogen/VN(001

by DG Sangiovanni · 2016 · Cited by 57 — We use density-functional ab initio molecular dynamics to investigate the kinetics of N/VN(001) surface reactions at temperatures ranging from 1600 to 2300

25.https://www.researchgate.net/publication/319883547_Nonequilibrium_ab_initio_molecular_dynamics_determination_of_Ti_monovacancy_migration_rates_in_B_1_TiN

Nonequilibrium ab initio molecular dynamics determination of Ti

Ti adatoms on TiN(001) surfaces migrate between neighboring fourfold hollow sites primarily along in-plane < 100 > channels.

26.https://link.aps.org/doi/10.1103/PhysRevB.91.054301

Nitrogen vacancy, self-interstitial diffusion, and Frenkel-pair

by DG Sangiovanni · 2015 · Cited by 89 — We use ab initio and classical molecular dynamics (AIMD and CMD) based on the modified embedded-atom method (MEAM) potential to simulate

27.https://www.mdpi.com/2079-6412/13/6/1020

Adsorption and Surface Diffusion of Atomic Ru on TiN and SiO2

by C Ahn · 2023 · Cited by 6 — Ti Adatom Diffusion on TiN(001): Ab Initio and Classical Molecular Dynamics Simulations. Surf. Sci. 2014, 627, 34–41. [Google Scholar]

28.https://www.diva-portal.org/smash/get/diva2:951185/FULLTEXT01.pdf

N and Ti adatom dynamics on stoichiometric polar TiN(111)

by D Sangiovanni · 2016 · Cited by 42 — MEAM and DFT 0 K calculations are employed to estimate adatom adsorption energies, surface relaxation, and surface energies. Diffusion energy barriers and

29.https://www.sciencedirect.com/science/article/abs/pii/S0927025613002085

Adsorption and pathways of single atomistic processes on TiN (1 1

by Y Ren · 2013 · Cited by 24 — The adsorption and diffusion of single atom on TiN (1 1 1) surface were calculated by DFT. Research article N and Ti adatom dynamics on stoichiometric polar

30.https://www.mdpi.com/2079-6412/13/6/1020

Adsorption and Surface Diffusion of Atomic Ru on TiN and SiO2

by C Ahn · 2023 · Cited by 6 — In this study, we analyzed the adsorption and diffusion behavior of ruthenium atoms on SiO2 and TiN surfaces. DFT calculations were performed

31.https://link.aps.org/doi/10.1103/PhysRevB.97.035406

Effects of surface vibrations on interlayer mass transport: Ab initio

by DG Sangiovanni · 2018 · Cited by 26 — Ti adatom diffusion on TiN/TiN(001) islands. AIMD simulation results for Ti adatom dynamics at 2400 K on the larger TiN/TiN(001) islands

32.https://www.diva-portal.se/smash/get/diva2:760305/FULLTEXT01.pdf

Ab-initio and classical molecular dynamics simulations of N2

Edes is essentially equal to the N adatom surface diffusion barrier, Density functional theory (DFT) is commonly used to calculate adsorbate potential-energy

33.https://www.osti.gov/servlets/purl/1494812

Atomic and molecular adsorption on Ni(111)

by Y Bai · 2018 · Cited by 96 — diffusion on and in transition metal surfaces: A DFT study, Surf. the metal-nitrogen stretching mode on fcc (111) surfaces,

34.https://www.researchgate.net/publication/371166222_Adsorption_and_Surface_Diffusion_of_Atomic_Ru_on_TiN_and_SiO2_A_First-Principles_Study·Nov20,2026

(PDF) Adsorption and Surface Diffusion of Atomic Ru on TiN and SiO2

DFT calculations provide adsorption energies, atomic geometries, as well as diffusion barriers of H atoms on the RuO2(110) surface.

35.https://www.preprints.org/frontend/manuscript/5c544cbaf28df608f22e1a8b5823d707/download_pub·byMMAsadov·2025

DFT Calculation of the Electronic Properties of Cubic Ti3 Sb Crystals

The aim of this study was to perform DFT GGAS calculations of the adsorption energy of atomic nitrogen and the properties a “designer” for

36.https://www.sciencedirect.com/science/article/abs/pii/S1567173922000803

Neural network approach to diffusion of B and N adatoms on the Pt(111)

by K Yeo · 2022 · Cited by 6 — We report our investigation of the diffusions of boron and nitrogen adatoms on the Pt(111) surface by performing molecular dynamics simulations equipped with

37.https://pubs.aip.org/aip/jap/article/118/9/095705/141250/Structural-and-electronic-properties-of-AlN-0001·Sep2,2015

Structural and electronic properties of AlN(0001) surface under partial N

Properties of bare and nitrogen-covered Al-terminated AlN(0001) surface were determined using density functional theory (DFT) calculations.

38.https://docs.materialsproject.org/methodology/materials-methodology/calculation-details/gga+u-calculations/hubbard-u-values·Mar14,2023

Hubbard U Values

Details on Hubbard U corrections used by the Materials Project. Ceder. Oxidation energies of transition metal oxides within the GGA+U framework.

39.https://www.sciencedirect.com/science/article/pii/S277294942500021X

Accelerated discovery of vanadium oxide compositions: A WGAN-VAE

by D Ebrahimzadeh · 2025 · Cited by 15 — Hubbard U parameter set to 3.25 eV for the V 3d following established protocols for accurately describing electron correlations in vanadium oxides.

40.https://www.researchgate.net/publication/216328404_Oxidation_energies_of_transition_metal_oxides_within_theGGAUframework·Jul18,2026

Oxidation energies of transition metal oxides within theGGA+Uframework

The energy of a large number of oxidation reactions of 3d transition metal oxides is computed using the generalized gradient approach (GGA)

41.https://arxiv.org/html/2012.05306v1·Dec9,2020

The Breakdown of Mott Physics at "VO"_"2"^"" Surfaces

applied the Hubbard U parameter with U=3.25 eV to all calculations. Ceder, “Oxidation energies of transition metal oxides within the GGA+U

42.https://matsci.org/t/gga-u-recommended-u-values/669·Jul17,2017

GGA+U Recommended U-Values - Materials Project

Hello all, I was planning to implement the GGA+U correction scheme to study some compounds containing transition metals.

43.https://papers.ssrn.com/sol3/Delivery.cfm/a3761e65-e7ed-4c15-a80c-e8ab7bec8a1a-MECA.pdf?abstractid=5072718&mirid=1&type=2·Jan8,2025

Accelerated Discovery of Vanadium Oxide Compositions

We present an innovative inverse design framework ・ refined VAE utilizing voxel-based ・ vanadium oxides, WGAN, materials discovery, Beyond

44.https://escholarship.org/content/qt3g42h2g8/qt3g42h2g8.pdf?v=lg·byDSari·2023

Development of Novel Cathode Materials for Multivalent Batteries

A Hubbard U correction [85] of 3.25 eV for vanadium atoms was applied to account for strong electron-electron correlations.

45.https://perssongroup.lbl.gov/papers/richter_band_edge_2021.pdf

Band Edge Energy Tuning through Electronic Character Hybridization

by MH Richter · Cited by 18 — Recommended k-point grids and. Hubbard U values taken from the Materials Project database46 were used for each compound. The Hubbard U values

46.https://pmc.ncbi.nlm.nih.gov/articles/PMC9151783/

Towards universal neural network potential for material discovery

by S Takamoto · 2022 · Cited by 661 — For NNPs targeting crystal structures, the Materials Project, a large-scale materials database based on DFT calculations, is often used as a benchmark dataset.

47.https://arxiv.org/html/2101.00600v1

Adsorption of benzene, thiophene and xenon over coinage metal surfaces

Zojer, M. Scheffler, and A. Tkatchenko, “Density-functional theory with screened van der Waals interactions for the modeling of hybrid inorganic-organic

48.https://tcpunilu.com/pages/assets/img/Theses/RuizLopez-Thesis-Final_20160721.pdf

Density-Functional Theory with Screened van der Waals Interactions

by VGR LÓPEZ · Cited by 1 — An important part of this research is unveiling the influence of vdW interactions in the adsorption of organic molecules on metal surfaces [van Ruitenbeek,

49.https://www.researchgate.net/publication/291557894_Density-functional_theory_with_screened_van_der_Waals_interactions_applied_to_atomic_and_molecular_adsorbates_on_close-packed_and_non-close-packed_surfaces·Jan15,2016

(PDF) Density-functional theory with screened van der Waals interactions

In order to tackle this problem, we have developed a method within density-functional theory (DFT) to model screened van der Waals interactions

50.https://www.sciencedirect.com/science/article/am/pii/S0039602822002114

A comparative analysis of different van der Waals treatments for molecular

by S Rangarajan · 2023 · Cited by 20 — In this contribution, we perform a systematic comparative analysis of different density functional theory treatments (see methods for details) on the binding

51.https://onlinelibrary.wiley.com/doi/10.1155/2013/327839·Sep23,2013

Density Functional Theory with Modified Dispersion Correction for

Accurate molecular van der Waals interactions from ground-state electron density. Molecular adsorption on metal surfaces with van der Waals

52.https://arxiv.org/html/2410.11248v2·Aug13,2025

Towards chemical accuracy for chemi- and physisorption with an efficient

Waals (vdW) interaction. screened van der Waals interactions. Ruiz et al. (2012); Density-functional theory with screened van der Waals

53.https://orbilu.uni.lu/bitstream/10993/40826/1/149-vdW-review-ChemSocRev-2019.pdf

Theory and practice of modeling van der Waals interactions in electronic

by M STOEHR · 2019 · Cited by 238 — Throughout this work we will focus on approaches within the scope of DFT, being the main workhorse in first- principles modeling of molecules and materials, but

54.https://core.ac.uk/download/pdf/237200269.pdf

warwick.ac.uk/lib-publications Manuscript version: Author's

by RJ Maurer · Cited by 172 — Zojer E, Scheffler 2012. Density-Functional Theory with Screened van der Waals Interactions for the Modeling of Hybrid Inorganic-Organic Systems.

55.https://publication-theses.unistra.fr/public/theses_doctorat/2015/Xenioti_Dimitra_2015_ED182.pdf

Effect of electronic correlation on molecules adsorbed on metallic

Dispersion Interactions. Dispersion interactions, mostly referred to as van der Waals weak interactions, form a difficult benchmark within DFT. These

56.https://www.mdpi.com/1996-1944/13/21/4997

Electronic Structure of Rock Salt Alloys of Rare Earth and Group III Nitrides

by MJ Winiarski · 2020 · Cited by 7 — In this work, the electronic structure of rock salt alloys of RE and group III nitrides was investigated within the methods of the density

57.https://arxiv.org/pdf/0909.1245

arXiv:0909.1245v1 [cond-mat.mtrl-sci] 7 Sep 2009

by A Houari · 2009 · Cited by 64 — In the framework of density functional theory (DFT), the structural and magnetic properties of FeN mono nitride have been investigated using

58.https://www.sciencedirect.com/science/article/pii/S2772571526000070·byRWang·2026

Ti-based superconductors: Progress and perspectives

This work provides an overview of the crystal structure, electronic structure, and superconducting properties of those Ti-based superconductors.

59.https://lirias.kuleuven.be/retrieve/4db584e5-c16d-4d4e-bf39-150020b18a6a

UNCORRECTED PROOF

by R Mojica · 2022 · Cited by 10 — This contribution aims to get physical insight into the optical bandgap of transition metal nitroprussides, from experimental and DFT-theory based computed data

60.https://indico.cern.ch/event/30902/attachments/590304/812517/HFI_2010_Book_of_Abstracts_final.pdf·Sep17,2010

17 September 2010 BOOK OF ABSTRACTS - Indico

Here we study a series of Schiff base–copper complexes using electronic structure calculations in the framework of the Density Functional

61.https://www3.aps.anl.gov/haskel/PS/IotaApplPhysLett_90_042505.pdf

Electronic structure and magnetism in compressed 3d transition metals - Ov

by J Lang · 2007 · Cited by 169 — The authors present a systematic study of high-pressure effects on electronic structure and magnetism in 3d transition metals (Fe, Co, and Ni)

62.https://www.openmx-square.org/publications.html

Publications

A list of papers concerning the development of OpenMX and its applications. A Comparative Study of the Electronic Structure and Valley Physics in VNb3S6.

63.https://sites.nd.edu/nghimire/research/

Ghimire Research Group - Notre Dame Sites

Density functional theory (DFT) calculations. Electronic band structure calculations in this magnetic state display spin-split bands, confirming altermagnetism

64.https://www.researchgate.net/publication/272391653_Synthesis_electron_transport_properties_of_transition_metal_nitrides_and_applications

Synthesis, electron transport properties of transition metal nitrides

Magnetic and current density studies on nanostructured vanadium nitride material …… Magnetic susceptibility measurements show that TiN is Pauli-paramagnetic and

65.https://www.diva-portal.org/smash/get/diva2:1642546/FULLTEXT04.pdf

Ab initio driven modeling of advanced nuclear fuels

by H LIU · 2022 · Cited by 1 — With the development of clean energy sources such as nuclear power, it has become more important to use advanced nuclear fuels to improve economic.

66.https://arxiv.org/html/2312.03551v1·Dec6,2023

MXene Fe 2 C as a promising candidate for the 2D XY ferromagnet

In this work, we study electronic and magnetic properties of Fe 2C using the combination of DFT with the dynamic mean field theory (DMFT). We

67.https://www.researchgate.net/publication/336905129_Predicted_Magnetic_Properties_of_MXenes

Predicted Magnetic Properties of MXenes | Request PDF

Here, we review theoretical progress on understanding and predicting magnetic properties of MXenes. Predictions of intrinsic ground state ferromagnetic and

68.https://pmc.ncbi.nlm.nih.gov/articles/PMC12003185/

Magnons from time-dependent density-functional perturbation theory and

by L Binci · 2025 · Cited by 15 — Here, we present a fully first-principles approach for calculating spin-wave spectra based on time-dependent (TD) density-functional

69.https://arxiv.org/pdf/2411.09536

A Density Functional Theory Study of Magnetic Transition in MnO2

by M Fatima · 2024 · Cited by 7 — The DFT study confirmed that MnO2 adsorbed V2C MXene changed from nonmagnetic to a strong ferromagnetic with a magnetic moment of 4.48μB

70.https://www.frontiersin.org/journals/physics/articles/10.3389/fphy.2022.836959/full

On the Nature of Valence Charge and Spin Excitations via Multi-Orbital

by EM Been · 2022 · Cited by 3 — in this article we review an examination of valence charge and spin excitations via multi-orbital Hubbard models as way to determine the fundamental building

71.https://iramis.cea.fr/en/spec/lno/laboratoire-nano-magnetisme-et-oxydes-lno-2/publications-lno/

Publications LNO - CEA-Iramis

Spin electronics based magnetic sensors for biomagnetic measurements, Magnetic Insulator V. Magnetic Nanodisks Using a Ferromagnetic. Dynamic correlated Cu(2)

72.https://www.ehu.eus/en/web/gmmmt/publications

Publications - Magnetism and Magnetic Materials Group (GMMMT)

Magnetic nanoparticles offer many exciting possibilities in biomedicine, from cell imaging to cancer treatment. Vladimir V. Vas'kovskiy,

73.https://doi.ill.fr/10.5291/ILL-DATA.5-31-2707

10.5291/ILL-DATA.5-31-2707 - ILL Data Citation

Studies of the dependence of the magnetic moment with composition conclude that the magnetic interactions of the Mn atoms are very sensitive to the exact

74.https://pmc.ncbi.nlm.nih.gov/articles/PMC12697527/

Prediction of metal-free Stoner and Mott-Hubbard magnetism in …… - PMC

by H Yu · 2024 · Cited by 33 — Ferromagnetism and antiferromagnetism require robust long-range magnetic ordering, which typically involves strongly interacting spins

75.https://www.researchgate.net/publication/333838099_DFT_Study_on_Metamagnetics_b-MOH2_M_Mn_Fe_Co_Ni

(PDF) DFT Study on Metamagnetics β-M(OH)2 (M = Mn, Fe, Co, Ni)

PDF | First-principles calculations have been carried out in order to analyze the structural, vibrational, and magnetic properties in the A-type.

76.https://www.diva-portal.se/smash/get/diva2:760305/FULLTEXT01.pdf

Ab-initio and classical molecular dynamics simulations of N2

Anchored to underlying N terrace atoms,. N adatoms are significantly less mobile than Ti adatoms on TiN(001) [33; 40], and migrate between threefold sites along

77.https://www.science.gov/topicpages/g/gapped+fermi+surface

gapped fermi surface

Adsorption of nitrogen is dissociative with an energy gain of 6.05 eV/molecule … electrons are transferred from Al broken bond to topmost N adatom states.

78.https://www.researchgate.net/publication/6575302_Adsorption_Diffusion_and_Desorption_of_Chlorine_on_and_from_Rutile_TiO2110_A_Theoretical_Investigation

Adsorption, Diffusion and Desorption of Chlorine on and from Rutile TiO2

The adsorption, diffusion and desorption of chlorine … are investigated using ab initio density functional theory (DFT) calculations.

79.https://link.springer.com/article/10.1007/s44251-024-00053-6

Nitride coatings for environmental barriers: the key microscopic

by Q He · 2024 · Cited by 21 — Many nitride coatings have the inherent barrier function against the attack of environmental agents, Cl diffusion barrier

80.https://pubs.acs.org/jpccck/article/113/3/930/452012/A-Density-Functional-Study-of-Initial-Steps-in-the·Dec29,2008

A Density Functional Study of Initial Steps in the Oxidation of Early

This work presents a detailed and systematic study of the initial steps in the oxidation of early transition metal nitrides MN (M = Sc, Ti, and

81.https://www.mdpi.com/2079-6412/10/8/712

Adsorption of Titanium Halides on Nitride and Oxide Surfaces during

by J Park · 2020 · Cited by 25 — Herein, we present a density functional theory (DFT) study of the initial nucleation process of some titanium halide precursors (TiCl4, TiBr4,

82.https://media.sciltp.com/articles/2511002405/2511002405.pdf·Dec9,2025

Computational Studies for Aqueous Zinc-Ion Secondary Batteries

TiN reduces Zn2+ adsorption energy on VN surfaces and lowers diffusion energy barriers at interfacial regions, promoting faster ion transport.

83.https://pmc.ncbi.nlm.nih.gov/articles/PMC12622445/

Transition Metal Nitrides: Multifunctional Catalysts and …… - PMC

by N Kitchamsetti · 2025 · Cited by 42 — DFT analyses offer foundational insights into their multifunctional characteristics, ScN, TiN, and VN. O2 adsorption and subsequent dissociation on these

84.https://s-space.snu.ac.kr/bitstream/10371/187684/1/000000173313.pdf·by김상태·2022

저작자표시-비영리-변경금지 2.0 대한민국 이용자는 아래의 조건을

Among them, titanium nitride (TiN) has been employed as a metal gate and diffusion barrier because of its thermal stability and low electrical con- ductivity.

85.https://www.sciencedirect.com/journal/surface-science/vol/602/issue/10·May15,2008

Surface Science | Vol 602, Issue 10, Pages 1727-1920 (15 May 2008)

A single Au atom is placed on three adsorption sites on the surfaces; the stoichiometric surfaces, an oxygen vacancy and a Ce-vacancy. It is

86.https://www.cell.com/chem-catalysis/fulltext/S2667-1093(23)00455-4

Trends in electrocatalytic activity and stability of transition-metal nitrides

by H Mou · 2024 · Cited by 58 — This work explored the feasibility of TMN-supported Pt and Au electrocatalysts for H2 evolution over well-characterized thin films using

87.https://chemistry-europe.onlinelibrary.wiley.com/doi/10.1002/chem.202500971·May23,2025

Review of Metal Nitrides for Lithium–Sulfur Batteries: Design

The article explores the performance of lithium-sulfur batteries enhanced by metal nitrides, detailing the synthesis methods,