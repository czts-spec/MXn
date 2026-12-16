#!/usr/bin/env python3
"""Periodic vanadium chlorides: VCl2 (CdI2 type, P-3m1) and VCl3 (BiI3/CrCl3 type, R-3, built as ABC-stacked honeycomb layers, primitive rhombohedral cell).
usage: solid_vcl.py --phase VCl2|VCl3 [--mag spin] --out DIR [--dry]"""
import os, sys, json, math, re, time, shlex, subprocess, argparse
import numpy as np
from ase import Atoms
from ase.build import make_supercell
from ase.io import write, read
HERE = os.path.dirname(os.path.abspath(__file__)); PSP = os.environ.get('PSP_DIR', os.path.join(HERE, '..', 'pseudo')); PW = os.environ.get('PW_CMD', 'pw.x')
UPF = {'V': 'V.pbe-spnl-kjpaw_psl.1.0.0.UPF', 'Cl': 'Cl.pbe-nl-kjpaw_psl.1.0.0.UPF'}
def hexcell(a, c): return [[a, 0, 0], [-a / 2, a * math.sqrt(3) / 2, 0], [0, 0, c]]
def vcl2():
    return Atoms(['V', 'Cl', 'Cl'], scaled_positions=[(0, 0, 0), (1/3, 2/3, 0.25), (2/3, 1/3, -0.25)], cell=hexcell(3.60, 5.84), pbc=True)
def vcl3(a_s=3.47, c_sand=5.78, zcl=1.45):
    A, B, C = (0, 0), (1/3, 2/3), (2/3, 1/3); sites = {'A': A, 'B': B, 'C': C}
    # sandwich k: Cl planes and V hole follow the ccp sequence (Cl: A C | B A | C B ; V: B, C, A)
    seq = [('A', 'B', 'C'), ('B', 'C', 'A'), ('C', 'A', 'B')]; sym = []; fr = []
    for k, (lo, v, hi) in enumerate(seq):
        z0 = k / 3.0; dz = zcl / (3 * c_sand)
        sym += ['Cl', 'V', 'Cl']; fr += [sites[lo] + (z0 - dz,), sites[v] + (z0,), sites[hi] + (z0 + dz,)]
    at = Atoms(sym, scaled_positions=fr, cell=hexcell(a_s, 3 * c_sand), pbc=True)
    sc = make_supercell(at, [[2, 1, 0], [-1, 1, 0], [0, 0, 1]])        # sqrt3 x sqrt3 R30
    pos = sc.get_scaled_positions(); keep = np.ones(len(sc), bool)
    # remove one V per sandwich; pattern of layer k = pattern of layer 0 translated by the sandwich shift (so the structure keeps rhombohedral translation symmetry)
    vidx = [i for i, s in enumerate(sc.get_chemical_symbols()) if s == 'V']; layers = {}
    for i in vidx: layers.setdefault(round(float(pos[i, 2]) * 3 % 3 - 0.0), []).append(i)   # z index 0,1,2
    cell = np.array(sc.cell); t_small = np.array([1/3, -1/3, 0.0]) @ np.array(at.cell)      # lateral shift B->C in cartesian
    v0 = [i for i in layers[0]][0]; target = sc.positions[v0, :2]
    for k in (0, 1, 2):
        want = target + k * t_small[:2]; best = min(layers[k], key=lambda i: np.linalg.norm(((sc.positions[i, :2] - want + 0.5 * (cell[0, :2] + cell[1, :2])) @ np.linalg.inv(cell[:2, :2]) % 1.0 - 0.5) @ cell[:2, :2]))
        keep[best] = False
    sc = sc[keep]
    try:
        import spglib
        cellp = spglib.find_primitive((np.array(sc.cell), sc.get_scaled_positions(), sc.numbers), symprec=0.05)
        if cellp is not None and len(cellp[2]) < len(sc): sc = Atoms(numbers=cellp[2], scaled_positions=cellp[1], cell=cellp[0], pbc=True)
    except Exception as e: print('spglib primitive failed:', e)
    return sc
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--phase', required=True); ap.add_argument('--out', default='results'); ap.add_argument('--max_seconds', type=int, default=17000); ap.add_argument('--dry', action='store_true'); ap.add_argument('--U', type=float, default=0.0); ap.add_argument('--fixed', action='store_true')
    A = ap.parse_args(); os.makedirs(A.out, exist_ok=True); label = f'solid_{A.phase}_U{A.U:g}'
    from ase.build import bulk
    at = {'VCl2': vcl2, 'VCl3': vcl3, 'Vbcc': lambda: bulk('V', 'bcc', a=2.97)}[A.phase]()
    dmin = min(at.get_distances(i, [j for j in range(len(at)) if j != i], mic=True).min() for i in range(len(at))) if len(at) > 1 else float('nan')
    nV = sum(s == 'V' for s in at.get_chemical_symbols()); nCl = len(at) - nV
    print(label, len(at), 'atoms', f'V{nV}Cl{nCl}', 'cell', at.cell.cellpar().round(2).tolist(), 'min dist %.2f A' % dmin, flush=True)
    if A.dry: return
    mag = {'VCl2': 3.0, 'VCl3': 2.0, 'Vbcc': 0.0}[A.phase]; at.set_initial_magnetic_moments([mag if s == 'V' else 0.0 for s in at.get_chemical_symbols()])
    k = {'VCl2': (8, 8, 5), 'VCl3': ((3, 3, 3) if A.fixed else (4, 4, 4)), 'Vbcc': (12, 12, 12)}[A.phase]; metal = A.phase == 'Vbcc'
    inp = {'control': {'calculation': ('relax' if A.fixed else 'vc-relax'), 'prefix': label, 'outdir': f'./tmp_{label}', 'pseudo_dir': os.path.abspath(PSP), 'max_seconds': A.max_seconds, 'nstep': 100, 'tprnfor': True, 'tstress': True,
                       'forc_conv_thr': 4e-3, 'etot_conv_thr': 1e-4},
           'system': {'ecutwfc': 45, 'ecutrho': 360, 'occupations': 'smearing', 'smearing': ('mv' if metal else 'gaussian'), 'degauss': (0.02 if metal else 0.005), 'vdw_corr': 'dft-d3'},
           'electrons': {'conv_thr': 1e-7, 'mixing_beta': 0.4, 'electron_maxstep': 300}, 'ions': {}, 'cell': {'press_conv_thr': 0.5, 'cell_dofree': 'all'}}
    if not metal: inp['system']['nspin'] = 2
    if A.phase == 'VCl2' and not A.fixed: inp['system']['nosym'] = True   # vc-relax of the FM hexagonal cell trips QE 'not orthogonal operation' otherwise
    with open(f'{label}.in', 'w') as f: write(f, at, format='espresso-in', input_data=inp, pseudopotentials={e: UPF[e] for e in sorted(set(at.get_chemical_symbols()))}, kpts=k)
    if A.U > 0:
        with open(f'{label}.in', 'a') as f: f.write('\nHUBBARD {atomic}\nU V-3d %g\n' % A.U)
    t0 = time.time()
    with open(f'{label}.out', 'w') as o: subprocess.run(shlex.split(PW) + ['-in', f'{label}.in'], stdout=o, stderr=subprocess.STDOUT)
    txt = open(f'{label}.out').read(); E = [float(x) for x in re.findall(r'!\s+total energy\s+=\s+(-?\d+\.\d+)\s+Ry', txt)]
    mg = re.findall(r'total magnetization\s+=\s+(-?\d+\.\d+)', txt)
    res = dict(phase=A.phase, U=A.U, fixed=A.fixed, nV=nV, nCl=nCl, E_Ry=E[-1] if E else None, n_scf=len(E), done='JOB DONE' in txt, converged='End of BFGS Geometry Optimization' in txt,
               mag_total=float(mg[-1]) if mg else None, time_s=round(time.time() - t0), ncores=os.cpu_count())
    try: fin = read(f'{label}.out', format='espresso-out', index=-1); res['cellpar'] = [round(float(x), 4) for x in fin.cell.cellpar()]; res['volume_A3'] = float(fin.get_volume()); write(os.path.join(A.out, label + '.final.xyz'), fin)
    except Exception as e: res['read_error'] = str(e)
    json.dump(res, open(os.path.join(A.out, label + '.json'), 'w'), indent=1); os.replace(f'{label}.out', os.path.join(A.out, label + '.out')); os.replace(f'{label}.in', os.path.join(A.out, label + '.in'))
    print(json.dumps(res)); sys.exit(0 if E else 1)
if __name__ == '__main__': main()
