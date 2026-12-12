"""Pure-delay version of the sputtering 'multivibrator': I=(1+g*tt)*(1+beta*tt(t-D)) instead of a first-order-lag slow element.
Linear stability with delay via loop transfer function H(s)=e1^T (sI-J0)^-1 u: first destabilizing delay D_crit = min over |H(iw)|=1 of (arg H mod 2pi)/w
(valid when the fixed point is stable at D=0). Compared with the lag model (same samples, D := tw)."""
import numpy as np, sys, time
from scan_vec import sample, state, R, jac
W = np.logspace(-5, 5, 600)
def crit_delay(J0, u, chunk=1500):
    n = len(J0); Dc = np.full(n, np.inf); I3 = np.eye(3)
    for a in range(0, n, chunk):
        b = min(n, a + chunk); A = (1j * W[None, :, None, None]) * I3 - J0[a:b, None, :, :]
        x = np.linalg.solve(A, np.broadcast_to(u[a:b, None, :, None], (b - a, len(W), 3, 1)).astype(complex))[..., 0, 0] if False else None
        sol = np.linalg.solve(A, np.broadcast_to(u[a:b, None, :, None].astype(complex), (b - a, len(W), 3, 1)))
        H = sol[:, :, 0, 0]                               # e1^T (iwI-J0)^-1 u
        m = np.abs(H) - 1.0; ch = (np.sign(m[:, :-1]) * np.sign(m[:, 1:]) < 0)
        ii, jj = np.where(ch)
        if len(ii):
            f = m[ii, jj] / (m[ii, jj] - m[ii, jj + 1]); w = np.exp(np.log(W[jj]) * (1 - f) + np.log(W[jj + 1]) * f)
            h = H[ii, jj] * (1 - f) + H[ii, jj + 1] * f; ang = np.mod(np.angle(h), 2 * np.pi); cand = ang / w
            tmp = np.full(b - a, np.inf); np.minimum.at(tmp, ii, cand); Dc[a:b] = tmp
    return Dc
def roots(P, M=600):
    n = len(P['kc']); z = np.linspace(-14, 14, M); tt = 1 / (1 + np.exp(-z)); Pg = {k: v[:, None] for k, v in P.items()}
    Rg = R(tt[None, :], Pg); s = np.sign(Rg); ch = (s[:, :-1] * s[:, 1:] < 0); si, gi = np.where(ch)
    lo = z[gi].copy(); hi = z[gi + 1].copy(); Pb = {k: v[si] for k, v in P.items()}; flo = R(1 / (1 + np.exp(-lo)), Pb)
    for _ in range(45):
        mid = 0.5 * (lo + hi); fm = R(1 / (1 + np.exp(-mid)), Pb); left = np.sign(fm) == np.sign(flo)
        lo = np.where(left, mid, lo); flo = np.where(left, fm, flo); hi = np.where(left, hi, mid)
    return si, 1 / (1 + np.exp(-0.5 * (lo + hi))), Pb
def batch(rng, n):
    P = sample(rng, n); si, root, Pb = roots(P); J = jac(root, Pb)
    # lag model (as before): all 4 eigenvalues
    ev = np.linalg.eigvals(J); st_lag = np.all(ev.real < 0, axis=1)
    # delay model: D = tw (same distribution), J0 = 3x3 block, u = sensitivity to w
    J0 = J[:, :3, :3]; u = J[:, :3, 3]; A0 = J0.copy(); A0[:, :, 0] += u
    st0 = np.all(np.linalg.eigvals(A0).real < 0, axis=1); st_del = np.zeros(len(si), bool)
    idx = np.where(st0)[0]
    if len(idx):
        Dc = crit_delay(J0[idx], u[idx]); st_del[idx] = Pb['tw'][idx] < Dc
    cnt = lambda st: np.bincount(si, weights=st, minlength=n).astype(int)
    nr = np.bincount(si, minlength=n)
    return n, int(((nr > 0) & (cnt(st_lag) == 0)).sum()), int(((nr > 0) & (cnt(st_del) == 0)).sum()), int((cnt(st_lag) >= 2).sum()), int((cnt(st_del) >= 2).sum())
if __name__ == '__main__':
    if sys.argv[1] == 'test':     # x' = -a x(t-tau): D_crit must be pi/(2a)
        a = 2.0; J0 = np.zeros((1, 3, 3)); J0[0] = np.diag([-1e-6, -10.0, -10.0]); u = np.array([[-a, 0, 0]])
        print('test: D_crit =', crit_delay(J0, u)[0], ' expected pi/(2a) =', np.pi / (2 * a)); sys.exit()
    seed, total, tmax = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); rng = np.random.default_rng(seed); t0 = time.time()
    tot = np.zeros(5, int)
    while tot[0] < total and time.time() - t0 < tmax:
        tot += np.array(batch(rng, 5000))
    N = tot[0]; print(f"N={N}  time {time.time()-t0:.0f}s")
    print(f"no stable state (oscillator candidates): lag model {tot[1]} ({tot[1]/N:.2e}), pure-delay model {tot[2]} ({tot[2]/N:.2e})")
    print(f"bistable (>=2 stable): lag {tot[3]} ({tot[3]/N:.2e}), delay {tot[4]} ({tot[4]/N:.2e})")
