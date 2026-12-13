#!/usr/bin/env python3
"""Free-standing V_{n+1}N_n T2 slabs (rock-salt (111) stacking, MXene series n=1,2,3,4) with in-plane cell relaxation (2Dxy).
Geometric operator = thickness n and termination T; energies give gamma_T(mu) and the critical thickness n_c (digest KB/topics/geometry-over-chemistry.md, G-14).
usage: nslab.py --n 2 --T Cl --out DIR [--dry]    T in none|Cl|O|F"""
import os, sys, json, math, re, time, shlex, subprocess, argparse
import numpy as np
from ase import Atoms
from ase.io import write, read
HERE = os.path.dirname(os.path.abspath(__file__)); PSP = os.environ.get('PSP_DIR', os.path.join(HERE, '..', 'pseudo')); PW = os.environ.get('PW_CMD', 'pw.x')
UPF = {'V': 'V.pbe-spnl-kjpaw_psl.1.0.0.UPF', 'N': 'N.pbe-n-kjpaw_psl.1.0.0.UPF', 'Cl': 'Cl.pbe-nl-kjpaw_psl.1.0.0.UPF', 'F': 'F.pbe-n-kjpaw_psl.1.0.0.UPF', 'O': 'O.pbe-n-kjpaw_psl.1.0.0.UPF'}
SITES = [(0.0, 0.0), (1/3, 2/3), (2/3, 1/3)]   # A, B, C close-packed positions
DZT = {'Cl': 1.55, 'F': 1.05, 'O': 0.95}        # initial T height above the outer V plane, A
def build(n, T, a=3.0, d=1.15, vac=16.0):
    cell = [[a, 0, 0], [-a/2, a*math.sqrt(3)/2, 0], [0, 0, 30.0]]; sym = []; fr = []; z = []
    for k in range(2*n + 1):
        sym.append('V' if k % 2 == 0 else 'N'); fr.append(SITES[k % 3]); z.append(k * d)
    if T != 'none':   # terminations continue the fcc (ABC) stacking = site above the metal atom of the opposite surface
        sym.append(T); fr.append(SITES[(-1) % 3]); z.append(-DZT[T])
        sym.append(T); fr.append(SITES[(2*n + 1) % 3]); z.append(2*n*d + DZT[T])
    zz = np.array(z) - min(z) + 3.0; cell[2] = [0, 0, zz.max() + vac]
    pos = [list(np.array(f) @ np.array(cell)[:2, :2]) + [zi] for f, zi in zip(fr, zz)]
    return Atoms(sym, positions=pos, cell=cell, pbc=True)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--n', type=int, required=True); ap.add_argument('--T', required=True); ap.add_argument('--out', default='results')
    ap.add_argument('--max_seconds', type=int, default=17000); ap.add_argument('--dry', action='store_true'); A = ap.parse_args(); os.makedirs(A.out, exist_ok=True)
    label = f'nslab_n{A.n}_{A.T}'; at = build(A.n, A.T)
    dmin = min(at.get_distances(i, [j for j in range(len(at)) if j != i], mic=True).min() for i in range(len(at)))
    print(label, len(at), 'atoms, min dist %.2f A' % dmin, flush=True)
    if A.dry: return
    syms = sorted(set(at.get_chemical_symbols()))
    inp = {'control': {'calculation': 'vc-relax', 'prefix': label, 'outdir': f'./tmp_{label}', 'pseudo_dir': os.path.abspath(PSP), 'max_seconds': A.max_seconds, 'nstep': 80,
                       'tprnfor': True, 'tstress': True, 'forc_conv_thr': 3e-3, 'etot_conv_thr': 5e-5},
           'system': {'ecutwfc': 45, 'ecutrho': 360, 'occupations': 'smearing', 'smearing': 'mv', 'degauss': 0.02, 'vdw_corr': 'dft-d3'},
           'electrons': {'conv_thr': 1e-6, 'mixing_beta': 0.3, 'electron_maxstep': 200}, 'ions': {}, 'cell': {'cell_dofree': '2Dxy', 'press_conv_thr': 0.5}}
    with open(f'{label}.in', 'w') as f: write(f, at, format='espresso-in', input_data=inp, pseudopotentials={s: UPF[s] for s in syms}, kpts=(10, 10, 1))
    t0 = time.time()
    with open(f'{label}.out', 'w') as o: subprocess.run(shlex.split(PW) + ['-in', f'{label}.in'], stdout=o, stderr=subprocess.STDOUT)
    txt = open(f'{label}.out').read(); E = [float(x) for x in re.findall(r'!\s+total energy\s+=\s+(-?\d+\.\d+)\s+Ry', txt)]
    res = dict(n=A.n, T=A.T, E_Ry=E[-1] if E else None, n_scf=len(E), done='JOB DONE' in txt, converged='End of BFGS Geometry Optimization' in txt, time_s=round(time.time() - t0), natoms=len(at), ncores=os.cpu_count())
    try: fin = read(f'{label}.out', format='espresso-out', index=-1); res['a_final'] = float(fin.cell.cellpar()[0]); write(os.path.join(A.out, label + '.final.xyz'), fin)
    except Exception as e: res['read_error'] = str(e)
    json.dump(res, open(os.path.join(A.out, label + '.json'), 'w'), indent=1); os.replace(f'{label}.out', os.path.join(A.out, label + '.out')); os.replace(f'{label}.in', os.path.join(A.out, label + '.in'))
    print(json.dumps(res)); sys.exit(0 if E else 1)
if __name__ == '__main__': main()
