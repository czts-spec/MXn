#!/usr/bin/env python3
"""Gas-phase molecules for calibration of DFT against verified V-Cl thermochemistry (J. Phys. Chem. A 2008, 112, 9978) and as explicit gas references (H2, H2O, HCl, O2, N2, Cl2).
usage: vcl_gas.py --sp VCl2 --mag 3 --U 0|3.25 --out DIR [--dry]   (mag = total magnetization, mu_B; U = Hubbard U on V 3d, eV)"""
import os, sys, json, math, re, time, shlex, subprocess, argparse
import numpy as np
from ase import Atoms
from ase.io import write, read
HERE = os.path.dirname(os.path.abspath(__file__)); PSP = os.environ.get('PSP_DIR', os.path.join(HERE, '..', 'pseudo')); PW = os.environ.get('PW_CMD', 'pw.x')
UPF = {'V': 'V.pbe-spnl-kjpaw_psl.1.0.0.UPF', 'Cl': 'Cl.pbe-nl-kjpaw_psl.1.0.0.UPF', 'H': 'H.pbe-kjpaw_psl.1.0.0.UPF', 'O': 'O.pbe-n-kjpaw_psl.1.0.0.UPF', 'N': 'N.pbe-n-kjpaw_psl.1.0.0.UPF'}
L = 12.0; C = L / 2
def build(sp):
    rng = np.random.default_rng(1); P = lambda *a: np.array(a, float)
    if sp in ('V', 'Cl'): return Atoms(sp, positions=[[C, C, C]], cell=[L] * 3, pbc=True)
    if sp == 'VCl': pos = [P(C, C, C - 1.11), P(C, C, C + 1.11)]; s = 'VCl'
    elif sp == 'VCl2': a = math.radians(8); pos = [P(C, C, C), P(C + 2.15 * math.sin(a), C, C + 2.15 * math.cos(a)), P(C, C, C - 2.15)]; s = 'VCl2'
    elif sp == 'VCl3': r = 2.12; pos = [P(C, C, C)] + [P(C + r * math.cos(t), C + r * math.sin(t), C + (0.05 if i == 0 else 0)) for i, t in enumerate((0, 2 * math.pi / 3, 4 * math.pi / 3))]; s = 'VCl3'
    elif sp == 'VCl4': r = 2.14 / math.sqrt(3); pos = [P(C, C, C)] + [P(C + r * x, C + r * y, C + r * z) + rng.normal(0, 0.05, 3) for x, y, z in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]; s = 'VCl4'
    elif sp == 'Cl2': pos = [P(C, C, C - 0.995), P(C, C, C + 0.995)]; s = 'Cl2'
    elif sp == 'H2': pos = [P(C, C, C - 0.37), P(C, C, C + 0.37)]; s = 'H2'
    elif sp == 'HCl': pos = [P(C, C, C - 0.2), P(C, C, C + 1.07)]; s = 'HCl'
    elif sp == 'O2': pos = [P(C, C, C - 0.605), P(C, C, C + 0.605)]; s = 'O2'
    elif sp == 'N2': pos = [P(C, C, C - 0.55), P(C, C, C + 0.55)]; s = 'N2'
    elif sp == 'NH3': pos = [P(C, C, C)] + [P(C + 0.938 * math.cos(t), C + 0.938 * math.sin(t), C - 0.38) for t in (0, 2 * math.pi / 3, 4 * math.pi / 3)]; s = 'NH3'
    elif sp == 'H2O': a = math.radians(52.25); pos = [P(C, C, C), P(C + 0.97 * math.sin(a), C, C + 0.97 * math.cos(a)), P(C - 0.97 * math.sin(a), C, C + 0.97 * math.cos(a))]; s = 'OH2'
    return Atoms(s, positions=np.array(pos), cell=[L] * 3, pbc=True)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--sp', required=True); ap.add_argument('--mag', type=int, default=0); ap.add_argument('--U', type=float, default=0.0)
    ap.add_argument('--out', default='results'); ap.add_argument('--max_seconds', type=int, default=17000); ap.add_argument('--dry', action='store_true'); A = ap.parse_args(); os.makedirs(A.out, exist_ok=True)
    label = f'gas_{A.sp}_M{A.mag}_U{A.U:g}'; at = build(A.sp); n = len(at)
    print(label, n, 'atoms', at.get_chemical_symbols(), flush=True)
    if A.dry: return
    syms = sorted(set(at.get_chemical_symbols()))
    inp = {'control': {'calculation': 'relax' if n > 1 else 'scf', 'prefix': label, 'outdir': f'./tmp_{label}', 'pseudo_dir': os.path.abspath(PSP), 'max_seconds': A.max_seconds, 'nstep': 80,
                       'tprnfor': True, 'forc_conv_thr': 2e-3, 'etot_conv_thr': 1e-5},
           'system': {'ecutwfc': 45, 'ecutrho': 360, 'occupations': 'smearing', 'smearing': 'gaussian', 'degauss': 0.003, 'vdw_corr': 'dft-d3'},
           'electrons': {'conv_thr': 1e-7, 'mixing_beta': 0.3, 'electron_maxstep': 300}, 'ions': {}}
    if A.mag: inp['system'].update({'nspin': 2, 'tot_magnetization': A.mag})
    with open(f'{label}.in', 'w') as f: write(f, at, format='espresso-in', input_data=inp, pseudopotentials={s: UPF[s] for s in syms}, kpts=(1, 1, 1))
    if A.U > 0 and 'V' in syms:   # QE >= 7.1 syntax: HUBBARD card
        with open(f'{label}.in', 'a') as f: f.write('\nHUBBARD {atomic}\nU V-3d %g\n' % A.U)
    t0 = time.time()
    with open(f'{label}.out', 'w') as o: subprocess.run(shlex.split(PW) + ['-in', f'{label}.in'], stdout=o, stderr=subprocess.STDOUT)
    txt = open(f'{label}.out').read(); E = [float(x) for x in re.findall(r'!\s+total energy\s+=\s+(-?\d+\.\d+)\s+Ry', txt)]
    d3 = re.findall(r'DFT-D3 Dispersion\s+=\s+(-?\d+\.\d+)\s+Ry', txt); mg = re.findall(r'total magnetization\s+=\s+(-?\d+\.\d+)', txt)
    res = dict(sp=A.sp, mag=A.mag, U=A.U, E_Ry=E[-1] if E else None, E_D3_Ry=float(d3[-1]) if d3 else None, mag_final=float(mg[-1]) if mg else None, n_scf=len(E), done='JOB DONE' in txt,
               converged=('End of BFGS Geometry Optimization' in txt) or n == 1, time_s=round(time.time() - t0), ncores=os.cpu_count())
    try: write(os.path.join(A.out, label + '.final.xyz'), read(f'{label}.out', format='espresso-out', index=-1))
    except Exception as e: res['read_error'] = str(e)
    json.dump(res, open(os.path.join(A.out, label + '.json'), 'w'), indent=1); os.replace(f'{label}.out', os.path.join(A.out, label + '.out')); os.replace(f'{label}.in', os.path.join(A.out, label + '.in'))
    print(json.dumps(res)); sys.exit(0 if E else 1)
if __name__ == '__main__': main()
