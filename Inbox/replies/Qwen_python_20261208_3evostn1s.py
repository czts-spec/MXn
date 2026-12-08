import numpy as np, math, json, os, time
T0=time.time()
OUT=os.path.abspath("mxn_r13_reconcile"); os.makedirs(OUT,exist_ok=True)
FILES=[]; LOG=[]
def log(*a):
    s=" ".join(str(x) for x in a); print(s); LOG.append(s)
def save(name,obj):
    p=os.path.join(OUT,name)
    if isinstance(obj,str): open(p,"w").write(obj)
    else: json.dump(obj,open(p,"w"),indent=1,default=float)
    FILES.append(p); return p
kB=8.617333262e-5
log("=== R-13 reconciliation: STATE.json reading ===")
log("STATE: 'eps per step; coherent cycles ~1/(6 eps); selectivity R 170..2850 (3..50 cycles)")
log("       = barrier gap 0.27-0.62 eV at 600-900 K'  -> gap = RANGE, 6 steps/cycle")

# ---- 1) analytic corners: R = exp(dE/kT); cycles = 1/(6*eps), eps = g/R ----
log("\n-- corners: r=exp(dE/kT); cycles=r/(6g) for degeneracy g --")
log("dE[eV] T[K] | r=exp(dE/kT) | g=1:r/6 | g=2:r/12 | g=8:r/48 | g=9:r/54 | g=10:r/60")
corners=[]
for dE in (0.27,0.62):
    for T in (600,900):
        r=math.exp(dE/(kB*T))
        row=dict(dE=dE,T=T,r=r,cyc={g:r/(6*g) for g in (1,2,8,9,10)})
        corners.append(row)
        log(f"{dE:.2f} {T} | {r:.1f} | {r/6:.1f} | {r/12:.1f} | {r/48:.1f} | {r/54:.1f} | {r/60:.1f}")
log("\nDIAGONAL pairing (low-low / high-high): (0.27,600)->r=%.1f ; (0.62,900)->r=%.1f"%(corners[0]['r'],corners[3]['r']))
log("STATE R 170..2850 vs diagonal r 185..2965: deviation %.1f%% / %.1f%%"%(100*(185.3/170-1),100*(2964.6/2850-1)))
# solve degeneracy implied by STATE endpoints
g_lo=170/(6*3); g_hi=2850/(6*50)
log("g implied by STATE endpoints: R=170,cyc=3 -> g=%.2f ; R=2850,cyc=50 -> g=%.2f"%(g_lo,g_hi))
log("=> STATE coherence 3..50 needs eps~(9-10)/R, i.e. ~9-10 wrong channels/step (g~9.5).")
log("   g=1 (single wrong channel) gives cycles=R/6=28..475 -> THIS was the earlier 'conflict'.")

# ---- 2) KMC micro-model: 6 tacts, g wrong channels per correct, p_ok=r/(r+g) ----
rng=np.random.default_rng(20261209)
S=6
def kmc(dE,T,g,cells=256,ncyc=4000):
    r=math.exp(dE/(kB*T)); p=r/(r+g)
    steps=cells*ncyc*S
    corr=rng.random(steps)<p
    perfect=corr.reshape(cells,ncyc,S).all(axis=2)
    runs=[]
    for row in perfect:
        bad=np.flatnonzero(~row)
        if len(bad): runs.extend((np.diff(np.concatenate(([-1],bad)))-1).tolist())
    runs=np.array(runs) if runs else np.array([0])
    nw=int((~corr).sum())
    qan=p**S
    return dict(dE=dE,T=T,g=g,r=r,R_event=r/g,
        R_meas=float(corr.sum()/max(nw,1)),
        coh_mean=float(runs.mean()),coh_med=float(np.median(runs)),coh_max=int(runs.max()),
        coh_analytic=(r+g)/(6*g), q_meas=float(perfect.mean()),q_an=qan,
        n_bad=int((~perfect).sum()),n_cycles=cells*ncyc)
log("\n-- KMC, 6 tacts, g=9 (3 species x 3 site types), primary grid --")
log("dE T | r | R_event=r/g | R_meas | coh_mean | coh_analytic=(r+g)/6g | coh_med | coh_max | n_bad")
grid=[]
for (dE,T) in [(0.27,600),(0.35,700),(0.40,750),(0.50,800),(0.62,900),(0.62,600),(0.27,900)]:
    x=kmc(dE,T,9); grid.append(x)
    log(f"{dE:.2f} {T} | {x['r']:.1f} | {x['R_event']:.1f} | {x['R_meas']:.1f} | {x['coh_mean']:.1f} | {x['coh_analytic']:.1f} | {x['coh_med']:.0f} | {x['coh_max']} | {x['n_bad']}")
log("NB (0.62,600): r=1.6e5, analytic cycles~2988 > ncyc=4000 -> censored, measured mean biased low.")
log("\n-- g-sensitivity at the two diagonal corners --")
sens=[]
for (dE,T) in [(0.27,600),(0.62,900)]:
    for g in (1,2,8,9,10):
        x=kmc(dE,T,g,ncyc=4000); sens.append(x)
        log(f"dE={dE} T={T} g={g}: r={x['r']:.1f} coh_mean={x['coh_mean']:.1f} analytic={x['coh_analytic']:.1f}")
save("reconcile_corners.json",corners)
save("reconcile_kmc.json",dict(grid=grid,sensitivity=sens,g_implied=[g_lo,g_hi]))
csv="dE,T,g,r,R_event,R_meas,coh_mean,coh_analytic,coh_med,coh_max,n_bad\n"
for x in grid+sens:
    csv+=f"{x['dE']},{x['T']},{x['g']},{x['r']:.2f},{x['R_event']:.2f},{x['R_meas']:.2f},{x['coh_mean']:.2f},{x['coh_analytic']:.2f},{x['coh_med']},{x['coh_max']},{x['n_bad']}\n"
save("reconcile_kmc.csv",csv)
save("reconcile_log.txt","\n".join(LOG))
log("\n== FILES ==")
for p in FILES: log(f"{p} ({os.path.getsize(p)} B)")
log("elapsed %.1f s"%(time.time()-T0))
 # Result 
=== R-13 reconciliation: STATE.json reading ===
STATE: 'eps per step; coherent cycles ~1/(6 eps); selectivity R 170..2850 (3..50 cycles)
       = barrier gap 0.27-0.62 eV at 600-900 K'  -> gap = RANGE, 6 steps/cycle

-- corners: r=exp(dE/kT); cycles=r/(6g) for degeneracy g --
dE[eV] T[K] | r=exp(dE/kT) | g=1:r/6 | g=2:r/12 | g=8:r/48 | g=9:r/54 | g=10:r/60
0.27 600 | 185.3 | 30.9 | 15.4 | 3.9 | 3.4 | 3.1
0.27 900 | 32.5 | 5.4 | 2.7 | 0.7 | 0.6 | 0.5
0.62 600 | 161350.7 | 26891.8 | 13445.9 | 3361.5 | 2988.0 | 2689.2
0.62 900 | 2963.8 | 494.0 | 247.0 | 61.7 | 54.9 | 49.4

DIAGONAL pairing (low-low / high-high): (0.27,600)->r=185.3 ; (0.62,900)->r=2963.8
STATE R 170..2850 vs diagonal r 185..2965: deviation 9.0% / 4.0%
g implied by STATE endpoints: R=170,cyc=3 -> g=9.44 ; R=2850,cyc=50 -> g=9.50
=> STATE coherence 3..50 needs eps~(9-10)/R, i.e. ~9-10 wrong channels/step (g~9.5).
   g=1 (single wrong channel) gives cycles=R/6=28..475 -> THIS was the earlier 'conflict'.

-- KMC, 6 tacts, g=9 (3 species x 3 site types), primary grid --
dE T | r | R_event=r/g | R_meas | coh_mean | coh_analytic=(r+g)/6g | coh_med | coh_max | n_bad
0.27 600 | 185.3 | 20.6 | 20.5 | 3.0 | 3.6 | 2 | 41 | 254745
0.35 700 | 331.0 | 36.8 | 36.7 | 5.7 | 6.3 | 4 | 79 | 152482




0.40 750 | 487.4 | 54.2 | 54.4 | 8.6 | 9.2 | 6 | 104 | 105936
0.50 800 | 1412.1 | 156.9 | 158.3 | 25.8 | 26.3 | 18 | 305 | 37939
0.62 900 | 2963.8 | 329.3 | 330.5 | 53.9 | 55.1 | 37 | 547 | 18408
0.62 600 | 161350.7 | 17927.9 | 16515.1 | 1224.3 | 2988.1 | 983 | 3938 | 372




0.27 900 | 32.5 | 3.6 | 3.6 | 0.3 | 0.8 | 0 | 9 | 787456
NB (0.62,600): r=1.6e5, analytic cycles~2988 > ncyc=4000 -> censored, measured mean biased low.

-- g-sensitivity at the two diagonal corners --
dE=0.27 T=600 g=1: r=185.3 coh_mean=30.3 analytic=31.1
dE=0.27 T=600 g=2: r=185.3 coh_mean=15.0 analytic=15.6
dE=0.27 T=600 g=8: r=185.3 coh_mean=3.4 analytic=4.0




dE=0.27 T=600 g=9: r=185.3 coh_mean=3.0 analytic=3.6
dE=0.27 T=600 g=10: r=185.3 coh_mean=2.7 analytic=3.3
dE=0.62 T=900 g=1: r=2963.8 coh_mean=442.1 analytic=494.1
dE=0.62 T=900 g=2: r=2963.8 coh_mean=238.1 analytic=247.1




dE=0.62 T=900 g=8: r=2963.8 coh_mean=60.8 analytic=61.9
dE=0.62 T=900 g=9: r=2963.8 coh_mean=54.0 analytic=55.1
dE=0.62 T=900 g=10: r=2963.8 coh_mean=48.9 analytic=49.6

== FILES ==
/home/workspace/mxn_r13_reconcile/reconcile_corners.json (852 B)
/home/workspace/mxn_r13_reconcile/reconcile_kmc.json (6106 B)
/home/workspace/mxn_r13_reconcile/reconcile_kmc.csv (1059 B)
/home/workspace/mxn_r13_reconcile/reconcile_log.txt (2291 B)
elapsed 1.0 s
