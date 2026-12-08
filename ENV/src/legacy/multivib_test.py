# Test: does "bistable target + cross feedback" (flip-flop topology) force oscillation?
# Model: theta_t (target nitride fraction), theta_c (collector), p (N2 pressure), w (slow delay element, optional)
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
rng = np.random.default_rng(1)
def lu(lo,hi): return float(np.exp(rng.uniform(np.log(lo),np.log(hi))))
def rhs(y,P,Q):
    tt,tc,p,w = y; I=(1+P["g"]*tt)*(1+P["beta"]*w)
    return np.array([P['a']*p*(1-tt)-P['kc']*I*tt,
                     P['eps']*(P['a']*p*(1-tc)-P['kb']*I*(1-tt)*tc),
                     (Q-P['S']*p-p*(P['ga']*(1-tt)+P['gb']*(1-tc)))/P['tau'],
                     (tt-w)/P['tw']])
def fixed_points(P,Q):
    xs=np.linspace(1e-6,1-1e-6,500)
    def state(tt):
        I=(1+P["g"]*tt)*(1+P["beta"]*tt)
        p=P['kc']*I*tt/(P['a']*(1-tt)); tc=P['a']*p/(P['a']*p+P['kb']*I*(1-tt))
        return p,tc
    def R(tt):
        p,tc=state(tt); return Q-P['S']*p-p*(P['ga']*(1-tt)+P['gb']*(1-tc))
    r=np.array([R(x) for x in xs]); out=[]
    for i in np.where(np.sign(r[:-1])*np.sign(r[1:])<0)[0]:
        tt=brentq(R,xs[i],xs[i+1]); p,tc=state(tt); out.append(np.array([tt,tc,p,tt]))
    return out
def classify(P,Q):
    fps=fixed_points(P,Q); ns=0; focus=False
    for y in fps:
        J=np.zeros((4,4)); 
        for j in range(4):
            h=1e-6*max(1,abs(y[j])); d=np.zeros(4); d[j]=h
            J[:,j]=(rhs(y+d,P,Q)-rhs(y-d,P,Q))/(2*h)
        ev=np.linalg.eigvals(J)
        if np.all(ev.real<0): ns+=1
        if np.any((ev.real>1e-9)&(abs(ev.imag)>1e-9)): focus=True
    return len(fps),ns,focus
def sample(withw):
    P=dict(a=1.0,kc=lu(.05,50),kb=lu(.1,200),g=lu(.01,50),ga=lu(.1,200),gb=lu(.1,2000),S=lu(.05,20),
           tau=lu(.003,30),eps=lu(.02,50),beta=(lu(.1,50) if withw else 0.0),tw=lu(.3,300))
    return P,lu(.01,2000)
for name,withw in [('B: + slow delay element w',True)]:
    N=6000; nb=nf=nnos=0; hits=[]
    for _ in range(N):
        P,Q=sample(withw); n,ns,foc=classify(P,Q)
        nb+= ns>=2; nf+= foc; nnos+= (n>0 and ns==0)
        if foc and ns==0: hits.append((P,Q))
    print(f"{name}: N={N}  bistable(>=2 stable states)={nb}  unstable-focus(Hopf)={nf}  no stable state={nnos}")
    if withw and hits:
        ok=0
        for P,Q in hits[:25]:
            y0=fixed_points(P,Q)[0]*1.02; s=solve_ivp(lambda t,y:rhs(y,P,Q),[0,60*max(P['tw'],1)],y0,method='LSODA',rtol=1e-8,atol=1e-10,dense_output=True)
            tail=s.sol(np.linspace(0.7*s.t[-1],s.t[-1],2000))[0]; ok+= (tail.max()-tail.min())>0.02
        print(f"   of first {min(25,len(hits))} candidates, sustained oscillation (amp>0.02) confirmed by integration: {ok}")
