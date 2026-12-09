#!/usr/bin/env python3
"""Delay-kMC (Gillespie with scheduled delays) driven by transitions.yaml. Vectorized over independent trials.
usage: dkmc.py transitions.yaml [--gap 0.4] [--T 700] [--trials 20000] [--max_cycles 50] [--delay 0.0]"""
import sys, math, argparse, yaml, numpy as np
kB = 8.617333e-5
def load(path, gap=None, T=None, delay=None):
    d = yaml.safe_load(open(path)); g = d['gap_eV'] if gap is None else gap; T = d['meta']['T_K'] if T is None else T
    ring = d['ring']; idx = {s: i for i, s in enumerate(ring)}; idx['X'] = len(ring)
    chans = {i: [] for i in range(len(ring))}
    for c in d['channels']:
        base = 0.50
        ea = base + g if c['barrier_eV'] == 'gap' else float(c['barrier_eV'])
        rate = c['flux'] * c['prefactor'] * math.exp(-ea / (kB * T))
        chans[idx[c['from']]].append((idx[c['to']], rate, c['delay_s'] if delay is None else delay))
    return ring, chans
def run(ring, chans, trials, max_cycles, rng):
    L = len(ring); X = L; state = np.zeros(trials, int); steps = np.zeros(trials, int); t = np.zeros(trials); alive = np.ones(trials, bool)
    maxsteps = max_cycles * L
    for _ in range(maxsteps):
        st0 = state.copy()                      # snapshot: exactly one event per trial per iteration
        for s in range(L):
            m = alive & (st0 == s)
            if not m.any(): continue
            tg = np.array([c[0] for c in chans[s]]); rt = np.array([c[1] for c in chans[s]]); dl = np.array([c[2] for c in chans[s]])
            R = rt.sum(); n = m.sum()
            k = rng.choice(len(rt), size=n, p=rt / R)
            idxs = np.where(m)[0]
            t[idxs] += rng.exponential(1.0 / R, size=n) + dl[k]          # waiting time + scheduled delay (system deaf during delay)
            state[idxs] = tg[k]; steps[idxs] += 1
        alive = alive & (state != X)
        if not alive.any(): break
    return steps // L, alive, t
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('table'); ap.add_argument('--gap', type=float); ap.add_argument('--T', type=float)
    ap.add_argument('--trials', type=int, default=20000); ap.add_argument('--max_cycles', type=int, default=50); ap.add_argument('--delay', type=float)
    a = ap.parse_args(); rng = np.random.default_rng(1)
    ring, chans = load(a.table, a.gap, a.T, a.delay); cyc, alive, t = run(ring, chans, a.trials, a.max_cycles, rng)
    print(f"gap={a.gap} T={a.T}: mean coherent cycles (cap {a.max_cycles}) = {cyc.mean():.2f}; survive cap = {alive.mean():.3f}")
