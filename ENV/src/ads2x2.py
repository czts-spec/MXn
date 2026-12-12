#!/usr/bin/env python3
"""Adsorption at fixed sites on the V-terminated top surface of a free-standing V-N-V monolayer (2x2 cell, 1/4 ML adsorbate).
Adsorbate (x,y) fixed, z and all other atoms relaxed. lat: nat (a=3.10 A) | Ru (a=2.697 A, film coherent with Ru(0001)).
usage: ads2x2.py --lat nat --ads Cl --site hollowB --out DIR [--dry]"""
import os, sys, json, math, re, time, shlex, subprocess, argparse
import numpy as np
from ase import Atoms
from ase.constraints import FixCartesian
from ase.io import write, read
HERE = os.path.dirname(os.path.abspath(__file__)); PSP = os.environ.get('PSP_DIR', os.path.join(HERE, '..', 'pseudo')); PW = os.environ.get('PW_CMD', 'pw.x')
UPF = {'V': 'V.pbe-spnl-kjpaw_psl.1.0.0.UPF', 'N': 'N.pbe-n-kjpaw_psl.1.0.0.UPF', 'Cl': 'Cl.pbe-nl-kjpaw_psl.1.0.0.UPF'}
A0 = {'nat': 3.10, 'Ru': 2.697}; ZV = 0.95; VAC = 16.0
SITES = {'top': (2/3, 1/3), 'hollowB': (1/3, 2/3), 'hollowN': (0.0, 0.0), 'bridge': (1/6, 1/3)}   # 1x1 fractional xy; V_t at (2/3,1/3), V_b at (1/3,2/3), N at (0,0)
HEIGHT = {'Cl': {'top': 2.3, 'bridge': 1.9, 'hollowB': 1.55, 'hollowN': 1.6}, 'N': {'top': 1.7, 'bridge': 1.4, 'hollowB': 1.1, 'hollowN': 1.15},
          'V': {'top': 2.3, 'bridge': 2.0, 'hollowB': 1.8, 'hollowN': 1.85}}
def build(lat, ads, site):
    a = A0[lat]; cell = [[2*a, 0, 0], [-a, a*math.sqrt(3), 0], [0, 0, 30.0]]; pos = []; sym = []; z0 = 3.0 + ZV
    for i in range(2):
        for j in range(2):
            f = lambda x, y: ((x + i) / 2, (y + j) / 2)
            for s, (x, y), dz in (('N', (0, 0), 0.0), ('V', (1/3, 2/3), -ZV), ('V', (2/3, 1/3), ZV)):
                fx, fy = f(x, y); c = np.array([fx, fy]) @ np.array(cell)[:2, :2]; pos.append([c[0], c[1], z0 + dz]); sym.append(s)
    at = Atoms(sym, positions=pos, cell=cell, pbc=True); zt = z0 + ZV
    if ads != 'none':
        sx, sy = SITES[site]; c = np.array([sx / 2, sy / 2]) @ np.array(cell)[:2, :2]
        at += Atoms(ads, positions=[[c[0], c[1], zt + HEIGHT[ads][site]]]); at.set_constraint(FixCartesian(len(at) - 1, mask=(True, True, False)))
    zmax = at.positions[:, 2].max(); cell[2] = [0, 0, zmax + VAC]; at.set_cell(cell, scale_atoms=False); return at, zt
def write_pw(at, label, zt, ads, max_seconds):
    c = at.cell[2, 2]; zmax = at.positions[:, 2].max(); syms = sorted(set(at.get_chemical_symbols()))
    inp = {'control': {'calculation': 'relax', 'prefix': label, 'outdir': f'./tmp_{label}', 'pseudo_dir': os.path.abspath(PSP), 'max_seconds': max_seconds, 'nstep': 60,
                       'tprnfor': True, 'forc_conv_thr': 6e-3, 'etot_conv_thr': 1e-4, 'tefield': ads != 'none', 'dipfield': ads != 'none'},
           'system': {'ecutwfc': 45, 'ecutrho': 360, 'occupations': 'smearing', 'smearing': 'mv', 'degauss': 0.02, 'vdw_corr': 'dft-d3'},
           'electrons': {'conv_thr': 1e-6, 'mixing_beta': 0.3, 'electron_maxstep': 200}, 'ions': {}}
    if ads != 'none': inp['system'].update({'edir': 3, 'emaxpos': float(round(float((zmax + VAC / 2) / c), 3)), 'eopreg': 0.05, 'eamp': 0.0})
    with open(f'{label}.in', 'w') as f: write(f, at, format='espresso-in', input_data=inp, pseudopotentials={s: UPF[s] for s in syms}, kpts=(5, 5, 1))
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--lat', required=True); ap.add_argument('--ads', required=True); ap.add_argument('--site', default='none')
    ap.add_argument('--out', default='results'); ap.add_argument('--max_seconds', type=int, default=17000); ap.add_argument('--dry', action='store_true'); ap.add_argument('--restart_dir', default=''); A = ap.parse_args()
    os.makedirs(A.out, exist_ok=True); label = f'ads_{A.lat}_{A.ads}_{A.site}'; at, zt = build(A.lat, A.ads, A.site)
    if A.restart_dir:   # continue from the last geometry of an earlier (unconverged) run; adsorbate xy stays constrained
        rf = os.path.join(A.restart_dir, label + '.final.xyz')
        if os.path.exists(rf):
            prev = read(rf)
            if len(prev) == len(at): at.set_positions(prev.get_positions()); print('restart from', rf)
    dmin = min(at.get_distances(i, [j for j in range(len(at)) if j != i], mic=True).min() for i in range(len(at)))
    print(label, len(at), 'atoms, min dist %.2f A' % dmin, flush=True)
    if A.dry: return
    write_pw(at, label, zt, A.ads, A.max_seconds); t0 = time.time()
    with open(f'{label}.out', 'w') as o: subprocess.run(shlex.split(PW) + ['-in', f'{label}.in'], stdout=o, stderr=subprocess.STDOUT)
    txt = open(f'{label}.out').read(); E = [float(x) for x in re.findall(r'!\s+total energy\s+=\s+(-?\d+\.\d+)\s+Ry', txt)]
    res = dict(lat=A.lat, ads=A.ads, site=A.site, E_Ry=E[-1] if E else None, n_scf=len(E), done='JOB DONE' in txt, converged='End of BFGS Geometry Optimization' in txt,
               time_s=round(time.time() - t0), natoms=len(at), ncores=os.cpu_count(), pw_cmd=PW)
    try: write(os.path.join(A.out, label + '.final.xyz'), read(f'{label}.out', format='espresso-out', index=-1))
    except Exception as e: res['read_error'] = str(e)
    json.dump(res, open(os.path.join(A.out, label + '.json'), 'w'), indent=1); os.replace(f'{label}.out', os.path.join(A.out, label + '.out')); os.replace(f'{label}.in', os.path.join(A.out, label + '.in'))
    print(json.dumps(res)); sys.exit(0 if E else 1)
if __name__ == '__main__': main()
