import sys, os, json, math, subprocess, time
import numpy as np
import scipy
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
from scipy.signal import find_peaks

T0=time.time()
OUT=os.path.abspath("mxn_r13_out"); os.makedirs(OUT, exist_ok=True)
FILES=[]; LOG=[]
def log(*a):
    s=" ".join(str(x) for x in a); print(s); LOG.append(s)
def save(name, obj):
    p=os.path.join(OUT,name)
    if isinstance(obj,str): open(p,"w").write(obj)
    else: json.dump(obj, open(p,"w"), indent=1, default=float)
    FILES.append(p); return p

log("python", sys.version.split()[0], "| numpy", np.__version__, "| scipy", scipy.__version__)
kB=8.617333262e-5  # eV/K

# ================= R-13a: кольцевой счётчик, N необратимых стадий + запаздывающее восстановление =================
# dx1/dt = a/(1+(xN(t-tau)/K)^p) - b*x1 ; dxi/dt = b*x_{i-1} - b*xi  (b=1, K=1, x*=10 => theta~1)
# Хар-ка: (lam+1)^n = -G*exp(-lam*tau), G = p*theta. Хопф: n*atan(w)+w*tau=pi ; Gc=(1+w^2)^(n/2)
def theta(xs,p): u=xs**p; return u/(1.0+u)
def hopf(n,tau):
    w=brentq(lambda w: n*math.atan(w)+w*tau-math.pi, 1e-12, 60.0, xtol=1e-14)
    return w, (1.0+w*w)**(n/2.0)
def maxre(n,p):
    J=np.zeros((n,n))
    for i in range(n): J[i,i]=-1.0
    for i in range(1,n): J[i,i-1]=1.0
    J[0,n-1]=-p*theta(10.0,p)
    return float(np.linalg.eigvals(J).real.max())

log("\n== R-13a: порог Хопфа (tau=0): G=p*theta > sec(pi/n)^n ==")
log("n | sec(pi/n)^n | p_c(числ., Jacobian) | omega_H | T_H=2pi/omega [1/b]")
tabA=[]
for n in (3,4,5,6):
    secn=(1.0/math.cos(math.pi/n))**n
    pc=brentq(lambda p: maxre(n,p), 0.5, 20.0, xtol=1e-12)
    w,Gc=hopf(n,0.0)
    tabA.append(dict(n=n,sec_pow=secn,pc_num=pc,omega=w,T=2*math.pi/w))
    log(f"{n} | {secn:.4f} | {pc:.4f} | {w:.4f} | {2*math.pi/w:.3f}")

log("\n-- задержка восстановления tau [1/b]: p_c=(1+w^2)^(n/2)/theta --")
tabD=[]
for n in (5,6):
    for tau in (0.0,0.5,1.0,2.0,10.0,100.0):
        w,Gc=hopf(n,tau); pc=Gc
        for _ in range(60): pc=Gc/theta(10.0,pc)
        tabD.append(dict(n=n,tau=tau,omega=w,Gc=Gc,pc=pc,T=2*math.pi/w))
        log(f"n={n} tau={tau:6.1f}: omega={w:.4f} Gc={Gc:.4f} p_c={pc:.4f} T_H={2*math.pi/w:.2f}")
log("NB: Gc(tau)>=1 всегда => при p<=1 автоколебания невозможны ни при каком tau (равные b).")

def rhs_d(y,xd,a,p):
    d=np.empty_like(y); d[0]=a/(1.0+xd**p)-y[0]; d[1:]=y[:-1]-y[1:]; return d
def sim_ode(n,p,t_end=600.0):
    a=10.0*(1+10.0**p); x0=np.full(n,10.0); x0[0]*=1.01
    s=solve_ivp(lambda t,y: rhs_d(y,y[-1],a,p),(0,t_end),x0,method="LSODA",rtol=1e-8,atol=1e-10,dense_output=True)
    ts=np.linspace(t_end-150,t_end,30001); y=s.sol(ts)[0]
    amp=float((y.max()-y.min())/2); per=None
    if amp>1e-3:
        pk,_=find_peaks(y)
        if len(pk)>2: per=float(np.mean(np.diff(ts[pk])))
    return dict(n=n,p=p,tau=0.0,maxre=maxre(n,p),amp=amp,xmin=float(y.min()),xmax=float(y.max()),period=per),ts,y
def sim_dde(n,p,tau,t_end=600.0):
    a=10.0*(1+10.0**p); x0=np.full(n,10.0); x0[0]*=1.01
    nseg=int(math.ceil(t_end/tau)); sols=[]; yc=x0.copy()
    for k in range(nseg):
        t0,t1=k*tau,min((k+1)*tau,t_end)
        if k==0: fun=lambda t,y: rhs_d(y,10.0,a,p)
        else:
            prev=sols[k-1]
            fun=lambda t,y,prev=prev: rhs_d(y,float(prev(t-tau)[-1]),a,p)
        s=solve_ivp(fun,(t0,t1),yc,method="RK45",rtol=1e-8,atol=1e-10,dense_output=True)
        sols.append(s.sol); yc=s.y[:,-1]
    ts=np.linspace(t_end-150,t_end,30001)
    y=np.array([sols[min(int(t//tau),len(sols)-1)](t)[0] for t in ts])
    amp=float((y.max()-y.min())/2); per=None
    if amp>1e-3:
        pk,_=find_peaks(y)
        if len(pk)>2: per=float(np.mean(np.diff(ts[pk])))
    return dict(n=n,p=p,tau=tau,amp=amp,xmin=float(y.min()),xmax=float(y.max()),period=per),ts,y

log("\n-- контрольные симуляции (ожидание: maxre>0 или G>Gc => предел. цикл) --")
sims=[]; curves={}
for (n,p,tau) in [(5,2.5,0.0),(5,3.5,0.0),(6,2.6,0.0),(5,1.8,1.0),(5,2.2,1.0),(5,1.5,2.0),(5,1.9,2.0)]:
    info,ts,y = sim_ode(n,p) if tau==0 else sim_dde(n,p,tau)
    w,Gc=hopf(n,tau); info["Gc"]=Gc; info["G"]=p*theta(10.0,p)
    sims.append(info); curves[(n,p,tau)]=(ts,y)
    per = f"{info['period']:.2f}" if info['period'] else "нет (затухает)"
    log(f"n={n} p={p} tau={tau}: G={info['G']:.3f} Gc={Gc:.3f} -> amp={info['amp']:.4f} period={per} (T_H={2*math.pi/w:.2f})")
save("goodwin_results.json", dict(hopf_tau0=tabA, hopf_delay=tabD, sims=sims))

# ================= R-13b: KMC поверхностного автомата (3 типа сайтов/частиц, зазор барьеров) =================
log("\n== R-13b: KMC, 5 тактов [V,N,V,Cl,reset], постоянная подача 1/3:1/3:1/3, nu=1e13 1/s ==")
log("модель: любое встраивание тактирует счётчик; совпавшая частица E=0.27 эВ, несовпавшая E=0.62 эВ;")
log("селективность r=k_c/k_w=exp(dE/kT); когерентность = длина серии полностью правильных циклов.")
nu=1e13; S=5
rng=np.random.default_rng(20261209)
def kmc(T,E1=0.27,E2=0.62,cells=256,ncyc=2000):
    kT=kB*T; e1=math.exp(-E1/kT); e2=math.exp(-E2/kT); r=e1/e2
    pcd=r/(r+2.0); pcr=r/(r+1.0)          # 4 осаждающих такта (1 из 3 совпадает) + reset
    pcyc=np.array([pcd]*4+[pcr])
    steps=cells*ncyc*S
    phases=np.tile(np.arange(S), steps//S)
    corr=rng.random(steps)<pcyc[phases]   # точный BKL: 2 конкурирующих канала на такт
    C=corr.reshape(cells,ncyc,S); perfect=C.all(axis=2)
    runs=[]
    for row in perfect:
        bad=np.flatnonzero(~row)
        if len(bad): runs.extend((np.diff(np.concatenate(([-1],bad)))-1).tolist())
    runs=np.array(runs) if runs else np.array([0])
    nw=int((~corr).sum())
    qan=pcd**4*pcr
    tcyc=4.0/(nu/3.0*(e1+2*e2))+1.0/(nu*(e1+e2))
    return dict(T=T,E1=E1,E2=E2,dE=round(E2-E1,3),r=r,
        R_meas=float(corr.sum()/max(nw,1)), R_events_analytic=5*r/9,
        q_meas=float(perfect.mean()), q_analytic=qan,
        coh_mean=float(runs.mean()), coh_median=float(np.median(runs)),
        coh_p90=float(np.percentile(runs,90)), coh_max=int(runs.max()),
        coh_mean_analytic=qan/(1-qan), cycle_time_s=tcyc, n_wrong=nw, n_cycles=cells*ncyc)
rows=[kmc(T) for T in (600,700,750,800,900)]
rowsV=[kmc(600,E2=0.67), kmc(900,E2=0.67)]   # вариант dE=0.40 эВ
log("T[K] | dE[эВ] | r=exp(dE/kT) | R_meas(события) | 5r/9 | coh_mean | coh_med | coh_p90 | coh_max | q_meas | t_cycle[нс]")
for x in rows+rowsV:
    log(f"{x['T']} | {x['dE']:.2f} | {x['r']:.1f} | {x['R_meas']:.1f} | {x['R_events_analytic']:.1f} | "
        f"{x['coh_mean']:.1f} | {x['coh_median']:.0f} | {x['coh_p90']:.0f} | {x['coh_max']} | {x['q_meas']:.4f} | {x['cycle_time_s']*1e9:.3f}")
dRlo=kB*900*math.log(170); dRhi=kB*600*math.log(2850)
dClo=kB*900*math.log(9*3); dChi=kB*600*math.log(9*50)
log(f"\nожидание R=170..2850 при 600-900K => dE={dRlo:.3f}..{dRhi:.3f} эВ (НЕ 0.35)")
log(f"ожидание coh=3..50 (mean~r/9) => dE={dClo:.3f}..{dChi:.3f} эВ => два ожидания несовместимы в одной 1-зазорной модели")
log("NB: барьерный клок ~0.2-0.5 нс/цикл нефизичен для роста; реальный клок = поток прекурсоров; r и когерентность от клока не зависят.")
save("kmc_results.json", dict(main=rows, variant_dE040=rowsV,
     implied_dE_from_R=[dRlo,dRhi], implied_dE_from_coh=[dClo,dChi]))
csv="T,dE,r,R_meas,R_5r9,coh_mean,coh_median,coh_p90,coh_max,q_meas,q_analytic,cycle_time_s\n"
for x in rows+rowsV:
    csv+=f"{x['T']},{x['dE']},{x['r']:.2f},{x['R_meas']:.2f},{x['R_events_analytic']:.2f},{x['coh_mean']:.2f},{x['coh_median']},{x['coh_p90']},{x['coh_max']},{x['q_meas']:.5f},{x['q_analytic']:.5f},{x['cycle_time_s']:.3e}\n"
save("kmc_results.csv", csv)

# ================= R-13c: NEB — EMT smoke test (ASE) + заготовка QE =================
log("\n== R-13c: NEB ==")
ase_ok=False
try:
    import ase; ase_ok=True
except Exception as e:
    log("ase import fail:", repr(e))
    try:
        subprocess.run([sys.executable,"-m","pip","install","-q","ase"],check=True,timeout=240)
        import ase; ase_ok=True
    except Exception as e2: log("pip install ase fail:", repr(e2))
neb_res=None
if ase_ok:
    try:
        from ase.build import fcc100, add_adsorbate
        from ase.calculators.emt import EMT
        from ase.constraints import FixAtoms
        from ase.optimize import FIRE
        from ase.io import write as awrite
        try: from ase.mep import NEB
        except Exception: from ase.neb import NEB
        log("ase", ase.__version__, "| EMT: Al адатом на Al(100) — V,N,Cl в EMT НЕТ, это только smoke-test цепочки NEB")
        slab=fcc100('Al',size=(2,2,3),vacuum=7.0)
        z=slab.positions[:,2]; slab.set_constraint(FixAtoms(mask=z<z.min()+2.5))
        d=slab.cell[0,0]/2.0
        ini=slab.copy(); add_adsorbate(ini,'Al',height=1.8,position=(d/2,d/2))
        fin=slab.copy(); add_adsorbate(fin,'Al',height=1.8,position=(d/2+d,d/2))
        for at in (ini,fin):
            at.calc=EMT(); FIRE(at,logfile=None).run(fmax=0.03,steps=300)
        imgs=[ini]+[ini.copy() for _ in range(5)]+[fin]
        for im in imgs[1:-1]: im.calc=EMT()
        neb=NEB(imgs); neb.interpolate()
        FIRE(neb,logfile=None).run(fmax=0.05,steps=400)
        E=[float(im.get_potential_energy()) for im in imgs]
        neb_res=dict(system="Al adatom / Al(100) 2x2x3, EMT", images=len(imgs),
                     energies_rel=[round(e-E[0],4) for e in E], barrier_eV=round(max(E)-E[0],4),
                     note="smoke-test методологии; НЕ барьер для нитридов")
        log("NEB EMT:", json.dumps(neb_res))
        p=os.path.join(OUT,"neb_emt.traj"); awrite(p,imgs); FILES.append(p)
        save("neb_emt_results.json", neb_res)
    except Exception as e:
        log("NEB EMT: не запускалось:", repr(e))
else:
    log("NEB EMT: не запускалось (ase недоступен)")

qe_template='''# neb_qe_template.py — ЗАГОТОВКА ASE+QE NEB (pw.x недоступен: НЕ ЗАПУСКАЛОСЬ)
# Система: адатом (V|N|Cl) на слэбе VN(001) rocksalt 2x2x4. VN(111) полярный — требует реконструкции/терминации, отдельная задача.
from ase.build import bulk, surface, add_adsorbate
from ase.constraints import FixAtoms
from ase.optimize import BFGS
from ase.calculators.espresso import Espresso, EspressoProfile
try: from ase.mep import NEB          # ASE >= 3.23
except ImportError: from ase.neb import NEB

a_VN = 4.13  # Å, memory — СВЕРИТЬ с DFT-релаксацией перед продакшеном
slab = surface(bulk("VN", crystalstructure="rocksalt", a=a_VN), (0,0,1), layers=4, vacuum=8.0).repeat((2,2,1))
z = slab.positions[:,2]; slab.set_constraint(FixAtoms(mask=z < z.min()+3.0))

profile = EspressoProfile(command="pw.x", pseudo_dir="./pseudo")
pp = {"V":"V.pbe-spn-kjpaw_psl.1.0.0.UPF",   # TODO: имена ПРОВЕРИТЬ по каталогу psl/SSSP
      "N":"N.pbe-n-kjpaw_psl.1.0.0.UPF",
      "Cl":"Cl.pbe-n-rrkjus_psl.1.0.0.UPF"}
input_data = {
 "control":{"calculation":"relax","tprnfor":True},
 "system":{"ecutwfc":60,"ecutrho":480,"occupations":"smearing","degauss":0.01,
           "nspin":2,"starting_magnetization(1)":0.3,"input_dft":"PBE"},
 "electrons":{"conv_thr":1e-6,"mixing_beta":0.3}}
# DFT+U: QE>=7.1 — карточка HUBBARD (ASE: input_data["hubbard"], синтаксис сверить с версией ASE):
#   HUBBARD (ortho-atomic)
#   U V-3d 3.25        # стартовое значение из MP-практики (memory), сканировать U=0..4 эВ
calc = Espresso(profile=profile, pseudopotentials=pp, input_data=input_data, kpts=(4,4,1))

ini = slab.copy(); add_adsorbate(ini, "N", height=1.5, position="bridge")  # позицию уточнить по симметрии
fin = slab.copy(); add_adsorbate(fin, "N", height=1.5, position="bridge")
fin.positions[-1] += slab.cell[0]/2   # переход в соседний эквивалентный сайт
for at in (ini, fin):
    at.calc = calc; BFGS(at).run(fmax=0.03)
images = [ini] + [ini.copy() for _ in range(5)] + [fin]
for im in images[1:-1]: im.calc = calc
neb = NEB(images, climb=True); neb.interpolate()
BFGS(neb).run(fmax=0.05)
E = [im.get_potential_energy() for im in images]
print("barrier, eV:", max(E)-E[0])
'''
save("neb_qe_template.py", qe_template)
log("QE-заготовка записана; pw.x отсутствует => NEB для нитрида: не запускалось.")

# ================= графики =================
try:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(10,3.5))
    for a_,key,ttl in [(ax[0],(5,3.5,0.0),"Goodwin N=5, p=3.5, tau=0"),(ax[1],(5,2.2,1.0),"N=5, p=2.2, tau=1 (delay)")]:
        ts,y=curves[key]; a_.plot(ts,y,lw=0.8); a_.set_title(ttl); a_.set_xlabel("t [1/b]"); a_.set_ylabel("x1")
    fig.tight_layout(); p=os.path.join(OUT,"limit_cycles.png"); fig.savefig(p,dpi=130); FILES.append(p); plt.close(fig)
    fig,ax=plt.subplots(figsize=(5.5,3.8))
    TT=np.linspace(500,1000,200); ax.semilogy(TT,np.exp(0.35/(kB*TT)),label="r=exp(0.35/kT)")
    ax.semilogy(TT,np.exp(0.40/(kB*TT)),"--",label="r=exp(0.40/kT)")
    ax.axhspan(170,2850,alpha=0.15,color="green",label="ожидание R 170..2850")
    ax.set_xlabel("T [K]"); ax.set_ylabel("r"); ax.legend(fontsize=8); ax.set_title("селективность vs ожидание")
    fig.tight_layout(); p=os.path.join(OUT,"selectivity.png"); fig.savefig(p,dpi=130); FILES.append(p); plt.close(fig)
    log("графики сохранены")
except Exception as e:
    log("matplotlib недоступен:", repr(e))

save("run_log.txt","\n".join(LOG))
log("\n== FILES ==")
for p in FILES: log(f"{p}  ({os.path.getsize(p)} B)")
log(f"elapsed: {time.time()-T0:.1f} s")
 # Result execute error ```