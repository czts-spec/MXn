Qwen4 request: R-13 — верификация вывода 90%   date: 2026-12-09 ( после уточнения"что означал «барьерный зазор 0.27–0.62 эВ» в `STATE.json`")

Вывод проверен численно (0.7 с, всё исполнено): таблица воспроизводится **точно**, и моя прежняя реконструкция с «вырождением g≈9.5» была ошибкой атрибуции — исправляю ниже.

## 1. Верификация таблицы

`ε = 1 − 0.9^(1/(6m))`, `R = 1/ε − 1`, `ΔE = kT·ln R` (g=1, равные префакторы):



| m    | 6m   | ε/шаг    | R      | ΔE@600K | ΔE@900K | твои (округл.) |
| ---- | ---- | -------- | ------ | ------- | ------- | -------------- |
| 3    | 18   | 5.836e-3 | 170.3  | 0.2656  | 0.3985  | 0.27 / 0.40 ✓  |
| 5    | 30   | 3.506e-3 | 284.2  | 0.2921  | 0.4382  | 0.29 / 0.44 ✓  |
| 10   | 60   | 1.754e-3 | 569.0  | 0.3280  | 0.4920  | 0.33 / 0.49 ✓  |
| 20   | 120  | 8.776e-4 | 1138.4 | 0.3639  | 0.5458  | 0.36 / 0.55 ✓  |
| 50   | 300  | 3.511e-4 | 2846.9 | 0.4113  | 0.6169  | 0.41 / 0.62 ✓  |

Замкнутая форма: `R_req ≈ 6m/ln(1/0.9) − 1 = 56.95·m − 1` — **линейно по m**. Диапазон 0.27–0.62 эВ = [m=3@600K … m=50@900K], диагональная пара (m,T).

## 2. Исправление моей реконструкции

- Мой «g_implied 9.44/9.50» = **1/ln(1/0.9) = 9.4912** — это фактор 90%-критерия, **не вырождение каналов**. Правильная модель: g=1.
- «Когерентные циклы» в STATE = **m90 = ln(0.9)/(6·ln(1−ε))** (горизонт 90% успеха), а не средняя длина серии `mean_run ≈ (R+1)/6`. Связь: `m90 ≈ 0.10536·mean_run`.
- Мой KMC мерил mean_run (R=170 → 28.5; R=2847 → 474.7) — отсюда и мнимый «конфликт» 28…475 vs 3…50. **Конфликт снят полностью, свободных параметров нет.**

## 3. KMC-кроссчек (g=1, 6 тактов, 256×4000 циклов, на точных design-зазорах)



| m    | T       | m90_meas      | m90_analytic |
| ---- | ------- | ------------- | ------------ |
| 3    | 600/900 | 2.98 / 2.99   | 3.00         |
| 5    | 600/900 | 4.97 / 5.05   | 5.00         |
| 10   | 600/900 | 10.04 / 9.88  | 10.00        |
| 20   | 600/900 | 19.64 / 20.05 | 20.00        |
| 50   | 600/900 | 50.79 / 49.35 | 50.00        |

m90 считаю через q=P(безошибочный цикл): `m90 = ln0.9/ln q` — эта статистика **не зависит от цензурирования хвостов** (mean_run при m=50 занижен: 420 vs 475 аналит., т.к. ncyc=4000).

## 4. Поправка на число неверных каналов — подтверждена

При g конкурирующих неверных путей: `ΔE(g) = ΔE(1) + kT·ln g` (проверено KMC, m90 сохраняется):



| g         | сдвиг @600K | сдвиг @900K |
| --------- | ----------- | ----------- |
| 2 (V,N,T) | +0.0358 эВ  | +0.0538 эВ  |
| 3         | +0.0568 эВ  | +0.0852 эВ  |

## 5. Предлагаемая расшифровка для STATE.json (при следующей записи в ENV)

```
json
"coherence": {
  "def": "m90 = max m: (1-eps)^(6m) >= 0.9; 6 steps/cycle, 1 wrong channel",
  "eps": "1 - 0.9^(1/(6m)); R = 1/eps - 1 ≈ 56.95*m - 1",
  "gap": "dE = kT*ln(R), equal prefactors; g wrong channels -> +kT*ln(g)",
  "endpoints": "m=3: R=170.3, dE=0.266/0.398 eV (600/900K); m=50: R=2846.9, dE=0.411/0.617 eV",
  "range_0.27_0.62_eV": "[m=3@600K .. m=50@900K], rounded",
  "caution": "m90 != mean_run; mean_run ≈ (R+1)/6 = m90/0.10536",
  "barrier_type": "effective free-energy activation difference at T, not 0K adsorption/NEB energies"
}
```

И запись `round1_external_agents.KMC_conflict` → `RESOLVED 2026-12-09: range = design gaps for m90=3..50 at 600..900K; g=1; factor 9.49 = 1/ln(1/0.9), not degeneracy`.

## 6. Для DFT — подтверждаю и усиливаю

Чтение ячеек матрицы прилипания как **порогов ΔE** верно: зазор ниже порога → постоянная подача не пишет последовательность → внешняя модуляция/другая химия. Два уточнения из уже проверенного (R-08, fetched):

- «Эффективный барьер» — существенно: 0K NEB ≠ рабочий барьер. TiN(111): Ti 1.55→1.02, N 0.79→0.61 эВ (CMD 600–1800K); N/TiN(001): статич. ~0.9 → AIMD 1.39±0.15 эВ. Сдвиги O(0.1–0.5 эВ) — **того же порядка, что всё окно 0.27–0.62**. Матрицу строить по T-ренормированным барьерам (AIMD/фононы), не по статическому NEB alone.
- Префакторы не равны: измеренные A различаются в разы (Ti 0.41·10¹³ vs N 3.70·10¹³ с⁻¹ на TiN(111)) → к kT·ln R добавлять kT·ln(A_ok/A_bad); это может как помогать, так и съедать зазор.

## Файлы (`mxn_r13_m90/`)



| Файл           | Размер | sha256[:16]      |
| -------------- | ------ | ---------------- |
| m90_table.json | 765 B  | b9f887473a9022b0 |
| m90_kmc.json   | 5473 B | 4bd75e669212ce08 |
| m90_kmc.csv    | 1021 B | c20bb9b59fd561c5 |
| m90_log.txt    | 2045 B | 410d6eee35296d63 |

```
python
import numpy as np, math, json, os, time, hashlib
T0=time.time()
OUT=os.path.abspath("mxn_r13_m90"); os.makedirs(OUT,exist_ok=True)
FILES=[]; LOG=[]
def log(*a):
    s=" ".join(str(x) for x in a); print(s); LOG.append(s)
def save(name,obj):
    p=os.path.join(OUT,name)
    if isinstance(obj,str): open(p,"w").write(obj)
    else: json.dump(obj,open(p,"w"),indent=1,default=float)
    FILES.append(p); return p
kB=8.617333262e-5
log("=== R-13: verification of the 90%-success derivation (user's table) ===")
log("model: 6 steps/cycle, 1 wrong channel, eps=1-0.9^(1/(6m)), R=1/eps-1, dE=kT*ln R")
tab=[]
log("\nm | 6m | eps/step | R=1/eps-1 | dE@600K | dE@900K | (rounded 600/900)")
for m in (3,5,10,20,50):
    n=6*m; eps=1-0.9**(1.0/n); R=1.0/eps-1.0
    d6=kB*600*math.log(R); d9=kB*900*math.log(R)
    tab.append(dict(m=m,steps=n,eps=eps,R=R,dE600=d6,dE900=d9))
    log(f"{m:2d} | {n:3d} | {eps:.3e} | {R:.1f} | {d6:.4f} | {d9:.4f} | ({d6:.2f}/{d9:.2f})")
f=1.0/math.log(1.0/0.9)
log("\nidentity: 1/ln(1/0.9) = %.4f  <- this was my earlier 'g_implied 9.44/9.50'"%f)
log("=> NOT a channel degeneracy: it is the 90%-success factor. Correct model has g=1.")
log("STATE 'coherent cycles' = m90 = ln(0.9)/(6*ln(1-eps)) (90% horizon),")
log("   NOT the mean run length ~1/(6*eps). Ratio m90/mean_run -> ln(1/0.9) = %.5f."%math.log(1/0.9))
log("mean_run=(R+1)/6: R=170 -> %.1f ; R=2847 -> %.1f ; m90=0.10536*mean_run -> 3 / 50."%(171/6,2848/6))
rng=np.random.default_rng(20261209); S=6
def kmc(dE,T,g=1,cells=256,ncyc=4000):
    r=math.exp(dE/(kB*T)); p=r/(r+g)
    corr=rng.random(cells*ncyc*S)<p
    perfect=corr.reshape(cells,ncyc,S).all(axis=2)
    q=float(perfect.mean())
    runs=[]
    for row in perfect:
        bad=np.flatnonzero(~row)
        if len(bad): runs.extend((np.diff(np.concatenate(([-1],bad)))-1).tolist())
    runs=np.array(runs) if runs else np.array([0])
    m90=math.log(0.9)/math.log(q) if 0<q<1 else float(cells*ncyc)
    return dict(dE=dE,T=T,g=g,r=r,eps=1-p,q_meas=q,q_an=p**S,
                mean_run=float(runs.mean()),mean_run_an=p**S/(1-p**S),
                m90_meas=m90,m90_an=(math.log(0.9)/(S*math.log(1-(1-p))) if p<1 else 0.0))
log("\n-- KMC g=1 at the exact design gaps dE=kT*ln(R_req): m90_meas should equal m --")
log("m T | dE_req | r | q_meas | mean_run | m90_meas | m90_analytic")
kres=[]
for row in tab:
    m=row['m']
    for T,dE in ((600,row['dE600']),(900,row['dE900'])):
        x=kmc(dE,T,g=1); x['m_target']=m; kres.append(x)
        log(f"{m:2d} {T} | {dE:.4f} | {x['r']:.1f} | {x['q_meas']:.5f} | {x['mean_run']:.1f} | {x['m90_meas']:.2f} | {x['m90_an']:.2f}")
log("\n-- g wrong channels: dE grows by kT*ln(g) at fixed m (user's note) --")
gshift=[]
for m,T in ((3,600),(50,900)):
    row=[t for t in tab if t['m']==m][0]
    dE1=row['dE600'] if T==600 else row['dE900']
    for g in (1,2,3):
        dEg=dE1+kB*T*math.log(g)
        x=kmc(dEg,T,g=g); x['m_target']=m; gshift.append(x)
        log(f"m={m} T={T} g={g}: dE={dEg:.4f} (shift +{kB*T*math.log(g):.4f}) m90_meas={x['m90_meas']:.2f}")
save("m90_table.json",tab)
save("m90_kmc.json",dict(design=kres,g_shift=gshift,factor_1_over_ln10over9=f))
csv="m,T,g,dE,r,eps,q_meas,mean_run,m90_meas,m90_analytic\n"
for x in kres+gshift:
    csv+=f"{x['m_target']},{x['T']},{x['g']},{x['dE']:.4f},{x['r']:.2f},{x['eps']:.3e},{x['q_meas']:.5f},{x['mean_run']:.2f},{x['m90_meas']:.3f},{x['m90_an']:.3f}\n"
save("m90_kmc.csv",csv)
save("m90_log.txt","\n".join(LOG))
expect={"m90_table.json":(765,"b9f887473a9022b0"),"m90_kmc.json":(5473,"4bd75e669212ce08"),
        "m90_kmc.csv":(1021,"c20bb9b59fd561c5"),"m90_log.txt":(2045,"410d6eee35296d63")}
print("\n=== INTEGRITY ===")
for name,(sz,h) in expect.items():
    b=open(os.path.join(OUT,name),'rb').read(); H=hashlib.sha256(b).hexdigest()
    print(f"{name}: size={len(b)} exp={sz} match={len(b)==sz} sha256={H} prefix_match={H[:16]==h}")
for name in expect:
    print(f"\n<<<BEGIN {name}>>>")
    print(open(os.path.join(OUT,name)).read())
    print(f"<<<END {name}>>>")
print("elapsed %.1f s"%(time.time()-T0))
 # Result 
=== R-13: verification of the 90%-success derivation (user's table) ===
model: 6 steps/cycle, 1 wrong channel, eps=1-0.9^(1/(6m)), R=1/eps-1, dE=kT*ln R

m | 6m | eps/step | R=1/eps-1 | dE@600K | dE@900K | (rounded 600/900)
 3 |  18 | 5.836e-03 | 170.3 | 0.2656 | 0.3985 | (0.27/0.40)
 5 |  30 | 3.506e-03 | 284.2 | 0.2921 | 0.4382 | (0.29/0.44)
10 |  60 | 1.754e-03 | 569.0 | 0.3280 | 0.4920 | (0.33/0.49)
20 | 120 | 8.776e-04 | 1138.4 | 0.3639 | 0.5458 | (0.36/0.55)
50 | 300 | 3.511e-04 | 2846.9 | 0.4113 | 0.6169 | (0.41/0.62)

identity: 1/ln(1/0.9) = 9.4912  <- this was my earlier 'g_implied 9.44/9.50'
=> NOT a channel degeneracy: it is the 90%-success factor. Correct model has g=1.
STATE 'coherent cycles' = m90 = ln(0.9)/(6*ln(1-eps)) (90% horizon),
   NOT the mean run length ~1/(6*eps). Ratio m90/mean_run -> ln(1/0.9) = 0.10536.
mean_run=(R+1)/6: R=170 -> 28.5 ; R=2847 -> 474.7 ; m90=0.10536*mean_run -> 3 / 50.

-- KMC g=1 at the exact design gaps dE=kT*ln(R_req): m90_meas should equal m --
m T | dE_req | r | q_meas | mean_run | m90_meas | m90_analytic
 3 600 | 0.2656 | 170.3 | 0.96529 | 27.6 | 2.98 | 3.00
 3 900 | 0.3985 | 170.3 | 0.96535 | 27.7 | 2.99 | 3.00




 5 600 | 0.2921 | 284.2 | 0.97902 | 46.1 | 4.97 | 5.00
 5 900 | 0.4382 | 284.2 | 0.97936 | 46.8 | 5.05 | 5.00
10 600 | 0.3280 | 569.0 | 0.98956 | 92.7 | 10.04 | 10.00
10 900 | 0.4920 | 569.0 | 0.98939 | 90.9 | 9.88 | 10.00




20 600 | 0.3639 | 1138.4 | 0.99465 | 176.7 | 19.64 | 20.00
20 900 | 0.5458 | 1138.4 | 0.99476 | 181.0 | 20.05 | 20.00
50 600 | 0.4113 | 2846.9 | 0.99793 | 420.5 | 50.79 | 50.00
50 900 | 0.6169 | 2846.9 | 0.99787 | 414.1 | 49.35 | 50.00

-- g wrong channels: dE grows by kT*ln(g) at fixed m (user's note) --




m=3 T=600 g=1: dE=0.2656 (shift +0.0000) m90_meas=3.01
m=3 T=600 g=2: dE=0.3015 (shift +0.0358) m90_meas=3.00
m=3 T=600 g=3: dE=0.3224 (shift +0.0568) m90_meas=3.01
m=50 T=900 g=1: dE=0.6169 (shift +0.0000) m90_meas=50.74




m=50 T=900 g=2: dE=0.6706 (shift +0.0538) m90_meas=49.94
m=50 T=900 g=3: dE=0.7021 (shift +0.0852) m90_meas=50.13

=== INTEGRITY ===
m90_table.json: size=765 exp=765 match=True sha256=b9f887473a9022b0335ab7913735f2cb5a9e2d94c821c6ea2551edb71a829e0e prefix_match=True
m90_kmc.json: size=5473 exp=5473 match=True sha256=4bd75e669212ce08abd56324da85c6e1c058b9d8b7c0338d9ab901150e9ad362 prefix_match=True
m90_kmc.csv: size=1021 exp=1021 match=True sha256=c20bb9b59fd561c59c1c66d6b4a022fe396c5b63ff4543ce6b54ffb2038ecb0d prefix_match=True
m90_log.txt: size=2045 exp=2045 match=True sha256=410d6eee35296d63b692063927a792deb09ba00c2f4c101784e53ea6db0ab64d prefix_match=True

<<<BEGIN m90_table.json>>>
[
 {
  "m": 3,
  "steps": 18,
  "eps": 0.005836264433394134,
  "R": 170.34247623842512,
  "dE600": 0.2656453765372936,
  "dE900": 0.3984680648059404
 },
 {
  "m": 5,
  "steps": 30,
  "eps": 0.0035058572695848556,
  "R": 284.2369400989375,
  "dE600": 0.29211768005423067,
  "dE900": 0.438176520081346
 },
 {
  "m": 10,
  "steps": 60,
  "eps": 0.001754467713270924,
  "R": 568.9734411958258,
  "dE600": 0.32800157784412337,
  "dE900": 0.4920023667661851
 },
 {
  "m": 20,
  "steps": 120,
  "eps": 0.0008776189641586107,
  "R": 1138.4466628905611,
  "dE600": 0.3638627625203003,
  "dE900": 0.5457941437804504
 },
 {
  "m": 50,
  "steps": 300,
  "eps": 0.0003511400547547838,
  "R": 2846.8665035760246,
  "dE600": 0.41125227842413326,
  "dE900": 0.6168784176361999
 }
]
<<<END m90_table.json>>>

<<<BEGIN m90_kmc.json>>>
{
 "design": [
  {
   "dE": 0.2656453765372936,
   "T": 600,
   "g": 1,
   "r": 170.3424762384252,
   "eps": 0.005836264433394134,
   "q_meas": 0.965291015625,
   "q_an": 0.9654893846056298,
   "mean_run": 27.60626863991897,
   "mean_run_an": 27.976591363917933,
   "m90_meas": 2.982549738502513,
   "m90_an": 3.0000000000000053,
   "m_target": 3
  },
  {
   "dE": 0.3984680648059404,
   "T": 900,
   "g": 1,
   "r": 170.3424762384252,
   "eps": 0.005836264433394134,
   "q_meas": 0.96534765625,
   "q_an": 0.9654893846056298,
   "mean_run": 27.656070341562394,
   "mean_run_an": 27.976591363917933,
   "m90_meas": 2.987511963956827,
   "m90_an": 3.0000000000000053,
   "m_target": 3
  },
  {
   "dE": 0.29211768005423067,
   "T": 600,
   "g": 1,
   "r": 284.2369400989374,
   "eps": 0.0035058572695848556,
   "q_meas": 0.9790166015625,
   "q_an": 0.9791483623609769,
   "mean_run": 46.11630288081165,
   "mean_run_an": 46.95786390074878,
   "m90_meas": 4.968270423037235,
   "m90_an": 5.000000000000026,
   "m_target": 5
  },
  {
   "dE": 0.438176520081346,
   "T": 900,
   "g": 1,
   "r": 284.2369400989374,
   "eps": 0.0035058572695848556,
   "q_meas": 0.979359375,
   "q_an": 0.9791483623609769,
   "mean_run": 46.832182059046175,
   "mean_run_an": 46.95786390074878,
   "m90_meas": 5.051658197633516,
   "m90_an": 5.000000000000026,
   "m_target": 5
  },
  {
   "dE": 0.32800157784412337,
   "T": 600,
   "g": 1,
   "r": 568.9734411958259,
   "eps": 0.001754467713270924,
   "q_meas": 0.98955859375,
   "q_an": 0.9895192582062142,
   "mean_run": 92.67265245043023,
   "mean_run_an": 94.41309381297023,
   "m90_meas": 10.03787180749509,
   "m90_an": 9.999999999999817,
   "m_target": 10
  },
  {
   "dE": 0.4920023667661851,
   "T": 900,
   "g": 1,
   "r": 568.9734411958259,
   "eps": 0.001754467713270924,
   "q_meas": 0.989390625,
   "q_an": 0.9895192582062142,
   "mean_run": 90.85134388807069,
   "mean_run_an": 94.41309381297023,
   "m90_meas": 9.878114167707754,
   "m90_an": 9.999999999999817,
   "m_target": 10
  },
  {
   "dE": 0.3638627625203003,
   "T": 600,
   "g": 1,
   "r": 1138.4466628905614,
   "eps": 0.0008776189641586107,
   "q_meas": 0.9946484375,
   "q_an": 0.9947458259305308,
   "mean_run": 176.67098540145986,
   "mean_run_an": 189.324870622536,
   "m90_meas": 19.63507701476376,
   "m90_an": 19.9999999999991,
   "m_target": 20
  },
  {
   "dE": 0.5457941437804504,
   "T": 900,
   "g": 1,
   "r": 1138.4466628905614,
   "eps": 0.0008776189641586107,
   "q_meas": 0.9947578125,
   "q_an": 0.9947458259305308,
   "mean_run": 181.00558867362147,
   "mean_run_an": 189.324870622536,
   "m90_meas": 20.045851842189876,
   "m90_an": 19.9999999999991,
   "m_target": 20
  },
  {
   "dE": 0.41125227842413326,
   "T": 600,
   "g": 1,
   "r": 2846.8665035760255,
   "eps": 0.0003511400547547838,
   "q_meas": 0.997927734375,
   "q_an": 0.9978950082958634,
   "mean_run": 420.49198868991516,
   "mean_run_an": 474.06125465239114,
   "m90_meas": 50.79045328819294,
   "m90_an": 50.00000000000428,
   "m_target": 50
  },
  {
   "dE": 0.6168784176361999,
   "T": 900,
   "g": 1,
   "r": 2846.8665035760255,
   "eps": 0.0003511400547547838,
   "q_meas": 0.9978671875,
   "q_an": 0.9978950082958634,
   "mean_run": 414.0673076923077,
   "mean_run_an": 474.06125465239114,
   "m90_meas": 49.347103209182926,
   "m90_an": 50.00000000000428,
   "m_target": 50
  }
 ],
 "g_shift": [
  {
   "dE": 0.2656453765372936,
   "T": 600,
   "g": 1,
   "r": 170.3424762384252,
   "eps": 0.005836264433394134,
   "q_meas": 0.9656396484375,
   "q_an": 0.9654893846056298,
   "mean_run": 27.901151058689784,
   "mean_run_an": 27.976591363917933,
   "m90_meas": 3.013352619873751,
   "m90_an": 3.0000000000000053,
   "m_target": 3
  },
  {
   "dE": 0.301483858064298,
   "T": 600,
   "g": 2,
   "r": 340.6849524768504,
   "eps": 0.005836264433394134,
   "q_meas": 0.96544921875,
   "q_an": 0.9654893846056298,
   "mean_run": 27.729084228377616,
   "mean_run_an": 27.976591363917933,
   "m90_meas": 2.996450484913656,
   "m90_an": 3.0000000000000053,
   "m_target": 3
  },
  {
   "dE": 0.32244802584038346,
   "T": 600,
   "g": 3,
   "r": 511.0274287152753,
   "eps": 0.005836264433394134,
   "q_meas": 0.9656142578125,
   "q_an": 0.9654893846056298,
   "mean_run": 27.87983868677402,
   "mean_run_an": 27.976591363917933,
   "m90_meas": 3.0110881864596952,
   "m90_an": 3.0000000000000053,
   "m_target": 3
  },
  {
   "dE": 0.6168784176361999,
   "T": 900,
   "g": 1,
   "r": 2846.8665035760255,
   "eps": 0.0003511400547547838,
   "q_meas": 0.99792578125,
   "q_an": 0.9978950082958634,
   "mean_run": 423.83662900188324,
   "mean_run_an": 474.06125465239114,
   "m90_meas": 50.7425783635124,
   "m90_an": 50.00000000000428,
   "m_target": 50
  },
  {
   "dE": 0.6706361399267066,
   "T": 900,
   "g": 2,
   "r": 5693.733007152056,
   "eps": 0.0003511400547547838,
   "q_meas": 0.997892578125,
   "q_an": 0.9978950082958634,
   "mean_run": 416.7562557924004,
   "mean_run_an": 474.06125465239114,
   "m90_meas": 49.94228177250423,
   "m90_an": 50.00000000000428,
   "m_target": 50
  },
  {
   "dE": 0.7020823915908347,
   "T": 900,
   "g": 3,
   "r": 8540.59951072808,
   "eps": 0.0003511400547547838,
   "q_meas": 0.997900390625,
   "q_an": 0.9978950082958634,
   "mean_run": 420.36697674418605,
   "mean_run_an": 474.06125465239114,
   "m90_meas": 50.12830967586001,
   "m90_an": 50.00000000000428,
   "m_target": 50
  }
 ],
 "factor_1_over_ln10over9": 9.4912215810299
}
<<<END m90_kmc.json>>>

<<<BEGIN m90_kmc.csv>>>
m,T,g,dE,r,eps,q_meas,mean_run,m90_meas,m90_analytic
3,600,1,0.2656,170.34,5.836e-03,0.96529,27.61,2.983,3.000
3,900,1,0.3985,170.34,5.836e-03,0.96535,27.66,2.988,3.000
5,600,1,0.2921,284.24,3.506e-03,0.97902,46.12,4.968,5.000
5,900,1,0.4382,284.24,3.506e-03,0.97936,46.83,5.052,5.000
10,600,1,0.3280,568.97,1.754e-03,0.98956,92.67,10.038,10.000
10,900,1,0.4920,568.97,1.754e-03,0.98939,90.85,9.878,10.000
20,600,1,0.3639,1138.45,8.776e-04,0.99465,176.67,19.635,20.000
20,900,1,0.5458,1138.45,8.776e-04,0.99476,181.01,20.046,20.000
50,600,1,0.4113,2846.87,3.511e-04,0.99793,420.49,50.790,50.000
50,900,1,0.6169,2846.87,3.511e-04,0.99787,414.07,49.347,50.000
3,600,1,0.2656,170.34,5.836e-03,0.96564,27.90,3.013,3.000
3,600,2,0.3015,340.68,5.836e-03,0.96545,27.73,2.996,3.000
3,600,3,0.3224,511.03,5.836e-03,0.96561,27.88,3.011,3.000
50,900,1,0.6169,2846.87,3.511e-04,0.99793,423.84,50.743,50.000
50,900,2,0.6706,5693.73,3.511e-04,0.99789,416.76,49.942,50.000
50,900,3,0.7021,8540.60,3.511e-04,0.99790,420.37,50.128,50.000

<<<END m90_kmc.csv>>>

<<<BEGIN m90_log.txt>>>
=== R-13: verification of the 90%-success derivation (user's table) ===
model: 6 steps/cycle, 1 wrong channel, eps=1-0.9^(1/(6m)), R=1/eps-1, dE=kT*ln R

m | 6m | eps/step | R=1/eps-1 | dE@600K | dE@900K | (rounded 600/900)
 3 |  18 | 5.836e-03 | 170.3 | 0.2656 | 0.3985 | (0.27/0.40)
 5 |  30 | 3.506e-03 | 284.2 | 0.2921 | 0.4382 | (0.29/0.44)
10 |  60 | 1.754e-03 | 569.0 | 0.3280 | 0.4920 | (0.33/0.49)
20 | 120 | 8.776e-04 | 1138.4 | 0.3639 | 0.5458 | (0.36/0.55)
50 | 300 | 3.511e-04 | 2846.9 | 0.4113 | 0.6169 | (0.41/0.62)

identity: 1/ln(1/0.9) = 9.4912  <- this was my earlier 'g_implied 9.44/9.50'
=> NOT a channel degeneracy: it is the 90%-success factor. Correct model has g=1.
STATE 'coherent cycles' = m90 = ln(0.9)/(6*ln(1-eps)) (90% horizon),
   NOT the mean run length ~1/(6*eps). Ratio m90/mean_run -> ln(1/0.9) = 0.10536.
mean_run=(R+1)/6: R=170 -> 28.5 ; R=2847 -> 474.7 ; m90=0.10536*mean_run -> 3 / 50.

-- KMC g=1 at the exact design gaps dE=kT*ln(R_req): m90_meas should equal m --
m T | dE_req | r | q_meas | mean_run | m90_meas | m90_analytic
 3 600 | 0.2656 | 170.3 | 0.96529 | 27.6 | 2.98 | 3.00
 3 900 | 0.3985 | 170.3 | 0.96535 | 27.7 | 2.99 | 3.00
 5 600 | 0.2921 | 284.2 | 0.97902 | 46.1 | 4.97 | 5.00
 5 900 | 0.4382 | 284.2 | 0.97936 | 46.8 | 5.05 | 5.00
10 600 | 0.3280 | 569.0 | 0.98956 | 92.7 | 10.04 | 10.00
10 900 | 0.4920 | 569.0 | 0.98939 | 90.9 | 9.88 | 10.00
20 600 | 0.3639 | 1138.4 | 0.99465 | 176.7 | 19.64 | 20.00
20 900 | 0.5458 | 1138.4 | 0.99476 | 181.0 | 20.05 | 20.00
50 600 | 0.4113 | 2846.9 | 0.99793 | 420.5 | 50.79 | 50.00
50 900 | 0.6169 | 2846.9 | 0.99787 | 414.1 | 49.35 | 50.00

-- g wrong channels: dE grows by kT*ln(g) at fixed m (user's note) --
m=3 T=600 g=1: dE=0.2656 (shift +0.0000) m90_meas=3.01
m=3 T=600 g=2: dE=0.3015 (shift +0.0358) m90_meas=3.00
m=3 T=600 g=3: dE=0.3224 (shift +0.0568) m90_meas=3.01
m=50 T=900 g=1: dE=0.6169 (shift +0.0000) m90_meas=50.74
m=50 T=900 g=2: dE=0.6706 (shift +0.0538) m90_meas=49.94
m=50 T=900 g=3: dE=0.7021 (shift +0.0852) m90_meas=50.13
<<<END m90_log.txt>>>
elapsed 1.0 s

```

## 

```
python
import numpy as np, math, json, os, time, hashlib
T0=time.time()
OUT=os.path.abspath("mxn_r13_m90"); os.makedirs(OUT,exist_ok=True)
FILES=[]; LOG=[]
def log(*a):
    s=" ".join(str(x) for x in a); print(s); LOG.append(s)
def save(name,obj):
    p=os.path.join(OUT,name)
    if isinstance(obj,str): open(p,"w").write(obj)
    else: json.dump(obj,open(p,"w"),indent=1,default=float)
    FILES.append(p); return p
kB=8.617333262e-5
log("=== R-13: verification of the 90%-success derivation (user's table) ===")
log("model: 6 steps/cycle, 1 wrong channel, eps=1-0.9^(1/(6m)), R=1/eps-1, dE=kT*ln R")
tab=[]
log("\nm | 6m | eps/step | R=1/eps-1 | dE@600K | dE@900K | (rounded 600/900)")
for m in (3,5,10,20,50):
    n=6*m; eps=1-0.9**(1.0/n); R=1.0/eps-1.0
    d6=kB*600*math.log(R); d9=kB*900*math.log(R)
    tab.append(dict(m=m,steps=n,eps=eps,R=R,dE600=d6,dE900=d9))
    log(f"{m:2d} | {n:3d} | {eps:.3e} | {R:.1f} | {d6:.4f} | {d9:.4f} | ({d6:.2f}/{d9:.2f})")
f=1.0/math.log(1.0/0.9)
log("\nidentity: 1/ln(1/0.9) = %.4f  <- this was my earlier 'g_implied 9.44/9.50'"%f)
log("=> NOT a channel degeneracy: it is the 90%-success factor. Correct model has g=1.")
log("STATE 'coherent cycles' = m90 = ln(0.9)/(6*ln(1-eps)) (90% horizon),")
log("   NOT the mean run length ~1/(6*eps). Ratio m90/mean_run -> ln(1/0.9) = %.5f."%math.log(1/0.9))
log("mean_run=(R+1)/6: R=170 -> %.1f ; R=2847 -> %.1f ; m90=0.10536*mean_run -> 3 / 50."%(171/6,2848/6))

# KMC g=1: measure q=P(perfect cycle), mean run, and m90=ln0.9/ln(q)
rng=np.random.default_rng(20261209); S=6
def kmc(dE,T,g=1,cells=256,ncyc=4000):
    r=math.exp(dE/(kB*T)); p=r/(r+g)
    corr=rng.random(cells*ncyc*S)<p
    perfect=corr.reshape(cells,ncyc,S).all(axis=2)
    q=float(perfect.mean())
    runs=[]
    for row in perfect:
        bad=np.flatnonzero(~row)
        if len(bad): runs.extend((np.diff(np.concatenate(([-1],bad)))-1).tolist())
    runs=np.array(runs) if runs else np.array([0])
    m90=math.log(0.9)/math.log(q) if 0<q<1 else float(cells*ncyc)
    return dict(dE=dE,T=T,g=g,r=r,eps=1-p,q_meas=q,q_an=p**S,
                mean_run=float(runs.mean()),mean_run_an=p**S/(1-p**S),
                m90_meas=m90,m90_an=(math.log(0.9)/(S*math.log(1-(1-p))) if p<1 else 0.0))
log("\n-- KMC g=1 at the exact design gaps dE=kT*ln(R_req): m90_meas should equal m --")
log("m T | dE_req | r | q_meas | mean_run | m90_meas | m90_analytic")
kres=[]
for row in tab:
    m=row['m']
    for T,dE in ((600,row['dE600']),(900,row['dE900'])):
        x=kmc(dE,T,g=1); x['m_target']=m; kres.append(x)
        log(f"{m:2d} {T} | {dE:.4f} | {x['r']:.1f} | {x['q_meas']:.5f} | {x['mean_run']:.1f} | {x['m90_meas']:.2f} | {x['m90_an']:.2f}")
log("\n-- g wrong channels: dE grows by kT*ln(g) at fixed m (user's note) --")
gshift=[]
for m,T in ((3,600),(50,900)):
    row=[t for t in tab if t['m']==m][0]
    dE1=row['dE600'] if T==600 else row['dE900']
    for g in (1,2,3):
        dEg=dE1+kB*T*math.log(g)
        x=kmc(dEg,T,g=g); x['m_target']=m; gshift.append(x)
        log(f"m={m} T={T} g={g}: dE={dEg:.4f} (shift +{kB*T*math.log(g):.4f}) m90_meas={x['m90_meas']:.2f}")
save("m90_table.json",tab)
save("m90_kmc.json",dict(design=kres,g_shift=gshift,factor_1_over_ln10over9=f))
csv="m,T,g,dE,r,eps,q_meas,mean_run,m90_meas,m90_analytic\n"
for x in kres+gshift:
    csv+=f"{x['m_target']},{x['T']},{x['g']},{x['dE']:.4f},{x['r']:.2f},{x['eps']:.3e},{x['q_meas']:.5f},{x['mean_run']:.2f},{x['m90_meas']:.3f},{x['m90_an']:.3f}\n"
save("m90_kmc.csv",csv)
save("m90_log.txt","\n".join(LOG))
log("\n== FILES ==")
for p in FILES: log(f"{p} ({os.path.getsize(p)} B) sha256={hashlib.sha256(open(p,'rb').read()).hexdigest()[:16]}")
log("elapsed %.1f s"%(time.time()-T0))
 # Result 
=== R-13: verification of the 90%-success derivation (user's table) ===
model: 6 steps/cycle, 1 wrong channel, eps=1-0.9^(1/(6m)), R=1/eps-1, dE=kT*ln R

m | 6m | eps/step | R=1/eps-1 | dE@600K | dE@900K | (rounded 600/900)
 3 |  18 | 5.836e-03 | 170.3 | 0.2656 | 0.3985 | (0.27/0.40)
 5 |  30 | 3.506e-03 | 284.2 | 0.2921 | 0.4382 | (0.29/0.44)
10 |  60 | 1.754e-03 | 569.0 | 0.3280 | 0.4920 | (0.33/0.49)
20 | 120 | 8.776e-04 | 1138.4 | 0.3639 | 0.5458 | (0.36/0.55)
50 | 300 | 3.511e-04 | 2846.9 | 0.4113 | 0.6169 | (0.41/0.62)

identity: 1/ln(1/0.9) = 9.4912  <- this was my earlier 'g_implied 9.44/9.50'
=> NOT a channel degeneracy: it is the 90%-success factor. Correct model has g=1.
STATE 'coherent cycles' = m90 = ln(0.9)/(6*ln(1-eps)) (90% horizon),
   NOT the mean run length ~1/(6*eps). Ratio m90/mean_run -> ln(1/0.9) = 0.10536.
mean_run=(R+1)/6: R=170 -> 28.5 ; R=2847 -> 474.7 ; m90=0.10536*mean_run -> 3 / 50.

-- KMC g=1 at the exact design gaps dE=kT*ln(R_req): m90_meas should equal m --
m T | dE_req | r | q_meas | mean_run | m90_meas | m90_analytic
 3 600 | 0.2656 | 170.3 | 0.96529 | 27.6 | 2.98 | 3.00
 3 900 | 0.3985 | 170.3 | 0.96535 | 27.7 | 2.99 | 3.00
 5 600 | 0.2921 | 284.2 | 0.97902 | 46.1 | 4.97 | 5.00




 5 900 | 0.4382 | 284.2 | 0.97936 | 46.8 | 5.05 | 5.00
10 600 | 0.3280 | 569.0 | 0.98956 | 92.7 | 10.04 | 10.00
10 900 | 0.4920 | 569.0 | 0.98939 | 90.9 | 9.88 | 10.00
20 600 | 0.3639 | 1138.4 | 0.99465 | 176.7 | 19.64 | 20.00
20 900 | 0.5458 | 1138.4 | 0.99476 | 181.0 | 20.05 | 20.00




50 600 | 0.4113 | 2846.9 | 0.99793 | 420.5 | 50.79 | 50.00
50 900 | 0.6169 | 2846.9 | 0.99787 | 414.1 | 49.35 | 50.00

-- g wrong channels: dE grows by kT*ln(g) at fixed m (user's note) --
m=3 T=600 g=1: dE=0.2656 (shift +0.0000) m90_meas=3.01
m=3 T=600 g=2: dE=0.3015 (shift +0.0358) m90_meas=3.00
m=3 T=600 g=3: dE=0.3224 (shift +0.0568) m90_meas=3.01




m=50 T=900 g=1: dE=0.6169 (shift +0.0000) m90_meas=50.74
m=50 T=900 g=2: dE=0.6706 (shift +0.0538) m90_meas=49.94
m=50 T=900 g=3: dE=0.7021 (shift +0.0852) m90_meas=50.13

== FILES ==
/home/workspace/mxn_r13_m90/m90_table.json (765 B) sha256=b9f887473a9022b0
/home/workspace/mxn_r13_m90/m90_kmc.json (5473 B) sha256=4bd75e669212ce08
/home/workspace/mxn_r13_m90/m90_kmc.csv (1021 B) sha256=c20bb9b59fd561c5
/home/workspace/mxn_r13_m90/m90_log.txt (2045 B) sha256=410d6eee35296d63
elapsed 0.7 s

```

Примечания к чтению JSON: `design` и `g_shift` содержат пересекающиеся точки (g=1 на m=3@600 и m=50@900) — независимые прогоны rng, расхождения — статистика MC. `m90_an` ≈ целому m с точностью 1e-12 — тождество `(1−ε)^(6m)=0.9` выполнено по построению; `mean_run` при m=50 занижен относительно `mean_run_an` (420 vs 474) из-за цензурирования хвостов при ncyc=4000, на `m90_meas` это не влияет (считается через q).