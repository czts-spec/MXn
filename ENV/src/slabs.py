#!/usr/bin/env python3
"""Substrate/film slab screening with Quantum ESPRESSO.
kinds: sub | film | film_nat | comb_v1 | comb_v2 | sub2 | nad_fcc | nad_hcp
 sub     : bare substrate slab, 1x1, 4 layers
 film    : free-standing V-N-V monolayer strained to the substrate lattice (reference for adhesion)
 film_nat: same at its natural lattice a=3.10 A (strain energy = film - film_nat)
 comb_v1 : V-N-V on substrate, V1 in fcc hollow, N in hcp hollow, V2 above the top substrate atom
 comb_v2 : same with V1 in hcp hollow, N in fcc hollow
 comb_v1_Cl / comb_v2_Cl : same plus one Cl on the top V layer (site above the V1 atom)
 sub2    : bare 2x2 slab (reference for N adsorption)
 nad_fcc/nad_hcp : one N atom (1/4 ML) in fcc / hcp hollow on 2x2 slab
Env: PW_CMD (default 'pw.x'), PSP_DIR (pseudo dir), results written to --out.
"""
import os, sys, json, math, re, time, shlex, subprocess, argparse
import numpy as np
from ase import Atoms
from ase.build import fcc111, hcp0001
from ase.constraints import FixAtoms
from ase.io import write, read
HERE = os.path.dirname(os.path.abspath(__file__))
PSP = os.environ.get('PSP_DIR', os.path.join(HERE, '..', 'pseudo'))
PW = os.environ.get('PW_CMD', 'pw.x')
LAT = json.load(open(os.path.join(HERE, '..', 'data', 'lattice.json')))
UPF = {'V':'V.pbe-spnl-kjpaw_psl.1.0.0.UPF','N':'N.pbe-n-kjpaw_psl.1.0.0.UPF','Cl':'Cl.pbe-nl-kjpaw_psl.1.0.0.UPF',
       'Al':'Al.pbe-n-kjpaw_psl.1.0.0.UPF','Cu':'Cu.pbe-dn-kjpaw_psl.1.0.0.UPF','Ru':'Ru.pbe-spn-kjpaw_psl.1.0.0.UPF'}
VAC = 16.0       # vacuum above slab, A
NL = 4           # substrate layers
H_V1, H_VN = 1.9, 1.0   # initial heights, A

def substrate(M, n=1, nl=NL):
    L = LAT[M]
    if L['struct'] == 'fcc':
        a = fcc111(M, size=(n, n, nl), a=L['a_cubic'], vacuum=None, orthogonal=False)
    else:
        a = hcp0001(M, size=(n, n, nl), a=L['a_hex'], c=L['c'], vacuum=None, orthogonal=False)
    return a

def layers(a, tol=0.3):
    z = a.positions[:, 2]; order = np.argsort(z); groups = []; cur = [order[0]]
    for i in order[1:]:
        if abs(z[i] - z[cur[-1]]) < tol: cur.append(i)
        else: groups.append(cur); cur = [i]
    groups.append(cur); return groups

def sites(a):
    """fractional xy of top atom site, hcp hollow (above 2nd-layer atom) and fcc hollow (the third site)."""
    gl = layers(a); sp = a.get_scaled_positions()
    top = sp[gl[-1][0], :2]; hcp = sp[gl[-2][0], :2]
    d = (hcp - top) % 1.0; fcc = (top + 2 * d) % 1.0
    return top % 1.0, hcp % 1.0, fcc % 1.0

def finish(a, vac=VAC):
    """set cell height, shift slab to z>=2, add dipole-correction info"""
    z = a.positions[:, 2]; a.positions[:, 2] = z - z.min() + 2.0
    c = a.positions[:, 2].max() + vac
    cell = a.cell.array.copy(); cell[2] = [0, 0, c]; a.set_cell(cell, scale_atoms=False); a.pbc = True
    return a

def add_at(a, symbol, frac_xy, z):
    cart = np.array(frac_xy) @ a.cell.array[:2, :2]
    a += Atoms(symbol, positions=[[cart[0], cart[1], z]])

def build(M, kind):
    if kind in ('film', 'film_nat'):
        L = LAT[M]; a0 = L['a_hex'] if kind == 'film' else 3.10
        # V-N-V monolayer in hex cell of substrate lattice
        cell = [[a0, 0, 0], [-a0/2, a0*math.sqrt(3)/2, 0], [0, 0, 16.0]]
        at = Atoms(['N', 'V', 'V'], scaled_positions=[(0, 0, 0.5), (1/3, 2/3, 0.5 - H_VN/16.0), (2/3, 1/3, 0.5 + H_VN/16.0)], cell=cell, pbc=True)
        return at
    n = 2 if kind in ('sub2', 'nad_fcc', 'nad_hcp') else 1
    nl = NL + (3 if kind.startswith('comb') else 0)  # build taller slab only to read stacking sites, then cut
    base = substrate(M, n, NL)
    top, hcp, fcc = sites(substrate(M, 1, NL))
    ztop = base.positions[:, 2].max()
    if kind.startswith('comb'):
        a = base.copy()
        v1, nn = (fcc, hcp) if kind.startswith('comb_v1') else (hcp, fcc)
        add_at(a, 'V', v1, ztop + H_V1)
        add_at(a, 'N', nn, ztop + H_V1 + H_VN)
        add_at(a, 'V', top, ztop + H_V1 + 2 * H_VN)
        if kind.endswith('_Cl'):   # Cl terminates the top V layer above the opposite-layer metal atom (site B, lowest in bulk V2NCl2)
            add_at(a, 'Cl', v1, ztop + H_V1 + 2 * H_VN + 1.55)
    elif kind in ('nad_fcc', 'nad_hcp'):
        a = base.copy(); s = fcc if kind == 'nad_fcc' else hcp
        # place N over the chosen hollow of the first 1x1 cell (fractional coords of the 2x2 cell are /2)
        add_at(a, 'N', (s[0] / 2, s[1] / 2), ztop + 1.2)
    else:
        a = base.copy()
    a = finish(a)
    gl = layers(a); fixed = [i for g in gl[:2] for i in g]
    a.set_constraint(FixAtoms(indices=fixed))
    return a

def kpts(kind): return (5, 5, 1) if kind in ('sub2', 'nad_fcc', 'nad_hcp') else (10, 10, 1)

def write_pw(a, label, kind, max_seconds):
    syms = sorted(set(a.get_chemical_symbols())); c = a.cell[2, 2]; zt = a.positions[:, 2].max()
    inp = {'control': {'calculation': 'relax', 'prefix': label, 'outdir': f'./tmp_{label}', 'pseudo_dir': os.path.abspath(PSP),
                       'max_seconds': max_seconds, 'nstep': 80, 'tprnfor': True, 'forc_conv_thr': 2e-3, 'etot_conv_thr': 1e-5,
                       'tefield': not kind.startswith('film'), 'dipfield': not kind.startswith('film')},
           'system': {'ecutwfc': 45, 'ecutrho': 360, 'occupations': 'smearing', 'smearing': 'mv', 'degauss': 0.02, 'vdw_corr': 'dft-d3'},
           'electrons': {'conv_thr': 1e-6, 'mixing_beta': 0.3, 'electron_maxstep': 200}, 'ions': {}}
    if not kind.startswith('film'):
        inp['system'].update({'edir': 3, 'emaxpos': float(round(float((zt + VAC / 2) / c), 3)), 'eopreg': 0.05, 'eamp': 0.0})
    from ase.io import write as awrite
    with open(f'{label}.in', 'w') as f:
        awrite(f, a, format='espresso-in', input_data=inp, pseudopotentials={s: UPF[s] for s in syms}, kpts=kpts(kind))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--sub', required=True); ap.add_argument('--kind', required=True)
    ap.add_argument('--out', default='results'); ap.add_argument('--max_seconds', type=int, default=18000); ap.add_argument('--dry', action='store_true')
    A = ap.parse_args(); os.makedirs(A.out, exist_ok=True)
    label = f'{A.sub}_{A.kind}'; at = build(A.sub, A.kind)
    write(os.path.join(A.out, label + '.start.xyz'), at)
    dmin = min(at.get_distances(i, [j for j in range(len(at)) if j != i], mic=True).min() for i in range(len(at)))
    print(label, len(at), 'atoms, cell', at.cell.cellpar().round(3).tolist(), 'min dist %.2f A' % dmin, flush=True)
    if A.dry: return
    write_pw(at, label, A.kind, A.max_seconds); t0 = time.time()
    with open(f'{label}.out', 'w') as o: subprocess.run(shlex.split(PW) + ['-in', f'{label}.in'], stdout=o, stderr=subprocess.STDOUT)
    txt = open(f'{label}.out').read()
    E = [float(x) for x in re.findall(r'!\s+total energy\s+=\s+(-?\d+\.\d+)\s+Ry', txt)]
    res = dict(sub=A.sub, kind=A.kind, E_Ry=E[-1] if E else None, n_scf=len(E), done='JOB DONE' in txt,
               converged='End of BFGS Geometry Optimization' in txt, time_s=round(time.time() - t0), natoms=len(at),
               area_A2=float(np.linalg.norm(np.cross(at.cell[0], at.cell[1]))))
    try: write(os.path.join(A.out, label + '.final.xyz'), read(f'{label}.out', format='espresso-out', index=-1))
    except Exception as e: res['read_error'] = str(e)
    json.dump(res, open(os.path.join(A.out, label + '.json'), 'w'), indent=1)
    os.replace(f'{label}.out', os.path.join(A.out, label + '.out')); os.replace(f'{label}.in', os.path.join(A.out, label + '.in'))
    print(json.dumps(res))
    if res['E_Ry'] is None:
        print('NO ENERGY: pw.x failed, see', label + '.out'); sys.exit(1)
if __name__ == '__main__': main()
