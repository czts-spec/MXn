import json, numpy as np, time
from scipy.integrate import solve_ivp
d=json.load(open('scan_seed21.json')); rng=np.random.default_rng(5)
def rhs(t,y,P):
    tt,tc,p,w=y; I=(1+P['g']*tt)*(1+P['beta']*w)
    return [p*(1-tt)-P['kc']*I*tt,
            P['eps']*(p*(1-tc)-P['kb']*I*(1-tt)*tc),
            (P['Q']-P['S']*p-p*(P['ga']*(1-tt)+P['gb']*(1-tc)))/P['tau'],
            (tt-w)/P['tw']]
def osc(P,y0):
    T=30*max(P['tw'],P['tau'],1.0,1/P['eps'])
    try:
        s=solve_ivp(rhs,[0,T],y0,args=(P,),method='LSODA',rtol=1e-7,atol=1e-9,dense_output=True)
        if s.t[-1]<T*0.999: return None
        tail=s.sol(np.linspace(0.7*T,T,3000)); return float(tail[0].max()-tail[0].min()), float(tail[2].max()/ (tail[2].min()+1e-12))
    except Exception: return None
t0=time.time(); out={}
for cat in ('hopf_nostable','nostable_nofocus','hopf_with_stable'):
    items=[P for c,P in d['keep'] if c==cat]; idx=rng.choice(len(items),size=min(20,len(items)),replace=False); ok=tot=0
    for i in idx:
        P=items[i]; got=False; tested=False
        for _ in range(3):
            y0=[rng.uniform(0,1),rng.uniform(0,1),rng.uniform(0,P['Q']/P['S']),rng.uniform(0,1)]
            r=osc(P,y0)
            if r is not None:
                tested=True; got = got or (r[0]>0.02)
        tot+=tested; ok+=got
        if time.time()-t0>250: break
    out[cat]=(ok,tot); print(f"{cat:18s}: sustained oscillation (amp>0.02, >=1 of 3 random starts) in {ok} of {tot} tested",flush=True)
    if time.time()-t0>250: print('time budget'); break
