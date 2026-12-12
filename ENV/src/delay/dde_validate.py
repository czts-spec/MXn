#!/usr/bin/env python3
"""Integrate the pure-delay toy sputtering model (method of steps, LSODA per segment) for candidates flagged 'no stable state' by the
linear delay criterion, and for stable controls. Reports how many candidates really oscillate and how many controls do (false positives).
usage: dde_validate.py --seed S --cand N --ctrl M --out DIR [--tmax SECONDS]"""
import numpy as np, sys, json, time, argparse, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scan_vec import sample, jac
from dde_scan import roots, crit_delay
from scipy.integrate import solve_ivp
KEYS = ['kc', 'kb', 'g', 'ga', 'gb', 'S', 'tau', 'eps', 'beta', 'tw', 'Q']
def rhs(t, y, P, th):
    tt, tc, p = y; I = (1 + P['g'] * tt) * (1 + P['beta'] * th)
    return [p * (1 - tt) - P['kc'] * I * tt,
            P['eps'] * (p * (1 - tc) - P['kb'] * I * (1 - tt) * tc),
            (P['Q'] - P['S'] * p - p * (P['ga'] * (1 - tt) + P['gb'] * (1 - tc))) / P['tau']]
def integrate(P, y0, nseg=60, budget=20.0):
    D = P['tw']; segs = []; y = np.array(y0, float); t0 = time.time()
    def theta_delayed(t):
        s = t - D
        if s <= 0: return y0[0]
        k = min(int(s // D), len(segs) - 1); return segs[k].sol(s)[0]
    for k in range(nseg):
        a, b = k * D, (k + 1) * D
        sol = solve_ivp(lambda t, yy: rhs(t, yy, P, theta_delayed(t)), [a, b], y, method='LSODA', rtol=1e-6, atol=1e-9, dense_output=True)
        if not sol.success: return None
        segs.append(sol); y = sol.y[:, -1]
        if time.time() - t0 > budget: return None
    tt = np.concatenate([np.linspace(k * D, (k + 1) * D, 80)[:-1] for k in range(nseg)]); th = np.array([segs[min(int(x // D), nseg - 1)].sol(x)[0] for x in tt])
    n = len(th); w1 = th[int(0.55 * n):int(0.75 * n)]; w2 = th[int(0.8 * n):]
    a1, a2 = w1.max() - w1.min(), w2.max() - w2.min()
    return dict(amp_late=float(a2), amp_mid=float(a1), sustained=bool(a2 > 0.02 and a2 > 0.5 * a1))
def gather(rng, n_cand, n_ctrl, tmax):
    cand, ctrl = [], []; t0 = time.time()
    while (len(cand) < n_cand or len(ctrl) < n_ctrl) and time.time() - t0 < tmax:
        P = sample(rng, 20000); si, root, Pb = roots(P); J = jac(root, Pb); n = len(P['kc'])
        J0 = J[:, :3, :3]; u = J[:, :3, 3]; A0 = J0.copy(); A0[:, :, 0] += u
        st0 = np.all(np.linalg.eigvals(A0).real < 0, axis=1); st = np.zeros(len(si), bool); idx = np.where(st0)[0]
        if len(idx): st[idx] = Pb['tw'][idx] < crit_delay(J0[idx], u[idx])
        nr = np.bincount(si, minlength=n); ns = np.bincount(si, weights=st, minlength=n).astype(int)
        for i in np.where((nr > 0) & (ns == 0))[0]:
            if len(cand) < n_cand:
                j = np.where(si == i)[0][0]; cand.append(({k: float(P[k][i]) for k in KEYS}, [float(root[j]), float(Pb['kc'][j])]))
        for i in np.where((nr == 1) & (ns == 1))[0][:5]:
            if len(ctrl) < n_ctrl:
                j = np.where(si == i)[0][0]; ctrl.append(({k: float(P[k][i]) for k in KEYS}, [float(root[j]), 0.0]))
    return cand, ctrl
def fixed_state(P, tt):
    I = (1 + P['g'] * tt) * (1 + P['beta'] * tt); p = P['kc'] * I * tt / (1 - tt); tc = p / (p + P['kb'] * I * (1 - tt)); return [tt, tc, p]
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, default=1); ap.add_argument('--cand', type=int, default=40); ap.add_argument('--ctrl', type=int, default=40)
    ap.add_argument('--out', default='results'); ap.add_argument('--tmax', type=float, default=900); a = ap.parse_args(); rng = np.random.default_rng(a.seed); os.makedirs(a.out, exist_ok=True)
    cand, ctrl = gather(rng, a.cand, a.ctrl, a.tmax); res = {'seed': a.seed, 'cand': [], 'ctrl': []}
    for name, lst in (('cand', cand), ('ctrl', ctrl)):
        for P, (tt0, _) in lst:
            y0 = fixed_state(P, tt0); y0[0] = min(0.98, y0[0] + 0.05); out = integrate(P, y0)
            res[name].append({'P': P, 'result': out})
    summ = {}
    for name in ('cand', 'ctrl'):
        ok = [r['result'] for r in res[name] if r['result'] is not None]; summ[name] = {'n': len(res[name]), 'integrated': len(ok), 'sustained': sum(r['sustained'] for r in ok)}
    res['summary'] = summ; json.dump(res, open(os.path.join(a.out, f'dde_validate_seed{a.seed}.json'), 'w')); print(json.dumps(summ))
