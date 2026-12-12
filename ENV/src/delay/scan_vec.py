# Vectorized fixed-point stability scan of the sputtering "multivibrator" model with slow restoring element w
# theta_t, theta_c, p, w ; I=(1+g*tt)*(1+beta*w); fixed points have w=tt
import numpy as np, sys, time
LO = dict(kc=(.05,50),kb=(.1,200),g=(.01,50),ga=(.1,200),gb=(.1,2000),S=(.05,20),tau=(.003,30),eps=(.02,50),beta=(.1,50),tw=(.3,300),Q=(.01,2000))
KEYS=list(LO)
def sample(rng,n):
    return {k:np.exp(rng.uniform(np.log(a),np.log(b),n)) for k,(a,b) in LO.items()}
def state(tt,P):
    I=(1+P['g']*tt)*(1+P['beta']*tt); p=P['kc']*I*tt/(1-tt); tc=p/(p+P['kb']*I*(1-tt)); return p,tc,I
def R(tt,P):
    p,tc,I=state(tt,P); return P['Q']-P['S']*p-p*(P['ga']*(1-tt)+P['gb']*(1-tc))
def jac(tt,P):
    a=1.0; p,tc,I=state(tt,P); w=tt; g,b=P['g'],P['beta']; kc,kb,eps=P['kc'],P['kb'],P['eps']
    n=len(tt); J=np.zeros((n,4,4))
    J[:,0,0]=-a*p-kc*(g*(1+b*w)*tt+I); J[:,0,2]=a*(1-tt); J[:,0,3]=-kc*(1+g*tt)*b*tt
    J[:,1,0]=-eps*kb*tc*(g*(1+b*w)*(1-tt)-I); J[:,1,1]=eps*(-a*p-kb*I*(1-tt)); J[:,1,2]=eps*a*(1-tc); J[:,1,3]=-eps*kb*tc*(1-tt)*(1+g*tt)*b
    J[:,2,0]=p*P['ga']/P['tau']; J[:,2,1]=p*P['gb']/P['tau']; J[:,2,2]=-(P['S']+P['ga']*(1-tt)+P['gb']*(1-tc))/P['tau']
    J[:,3,0]=1/P['tw']; J[:,3,3]=-1/P['tw']
    return J
def run_batch(rng,n,M=600):
    P=sample(rng,n); z=np.linspace(-14,14,M); tt=1/(1+np.exp(-z))
    Pg={k:v[:,None] for k,v in P.items()}
    Rg=R(tt[None,:],Pg); s=np.sign(Rg); ch=(s[:,:-1]*s[:,1:]<0)
    si,gi=np.where(ch); lo=z[gi].copy(); hi=z[gi+1].copy()
    Pb={k:v[si] for k,v in P.items()}; flo=R(1/(1+np.exp(-lo)),Pb)
    for _ in range(45):
        mid=0.5*(lo+hi); fm=R(1/(1+np.exp(-mid)),Pb); left=np.sign(fm)==np.sign(flo)
        lo=np.where(left,mid,lo); flo=np.where(left,fm,flo); hi=np.where(left,hi,mid)
    root=1/(1+np.exp(-0.5*(lo+hi)))
    ev=np.linalg.eigvals(jac(root,Pb))
    stable=np.all(ev.real<0,axis=1); focus=np.any((ev.real>1e-9)&(np.abs(ev.imag)>1e-9),axis=1)
    nroots=np.bincount(si,minlength=n); ns=np.bincount(si,weights=stable,minlength=n).astype(int)
    fo=np.bincount(si,weights=focus,minlength=n)>0
    # focus on a root while a stable root also exists / not
    return P,nroots,ns,fo
if __name__=='__main__':
    seed=int(sys.argv[1]); total=int(sys.argv[2]); tmax=float(sys.argv[3]); rng=np.random.default_rng(seed)
    t0=time.time(); done=0; cnt=dict(N=0,bistable=0,hopf=0,nostable=0,hopf_nostable=0,nostable_nofocus=0,hopf_with_stable=0); keep=[]
    while done<total and time.time()-t0<tmax:
        n=min(20000,total-done); P,nr,ns,fo=run_batch(rng,n); done+=n
        ns0=(nr>0)&(ns==0)
        cnt['N']+=n; cnt['bistable']+=int((ns>=2).sum()); cnt['hopf']+=int(fo.sum()); cnt['nostable']+=int(ns0.sum())
        cnt['hopf_nostable']+=int((fo&ns0).sum()); cnt['nostable_nofocus']+=int((ns0&~fo).sum()); cnt['hopf_with_stable']+=int((fo&(ns>0)).sum())
        for cat,m in (('hopf_nostable',fo&ns0),('nostable_nofocus',ns0&~fo),('hopf_with_stable',fo&(ns>0))):
            for i in np.where(m)[0]: keep.append((cat,{k:float(P[k][i]) for k in KEYS}))
    import json; json.dump(dict(counts=cnt,keep=keep),open(f'scan_seed{seed}.json','w'))
    print(cnt,'time %.0fs'%(time.time()-t0))
