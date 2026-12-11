#!/usr/bin/env python3
"""Collect slab results -> adhesion energies and N adsorption energies. usage: collect.py RESULTS_DIR OUT_DIR"""
import json, glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); refs = json.load(open(os.path.join(HERE, '..', 'data', 'refs.json')))
RY = refs['Ry_to_eV']; EV_A2_TO_J_M2 = 16.0218
rd, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
R = {}
for f in glob.glob(os.path.join(rd, '**', '*.json'), recursive=True):
    d = json.load(open(f))
    if 'sub' in d and 'kind' in d: R[(d['sub'], d['kind'])] = d
out = {}
for M in sorted({k[0] for k in R}):
    g = lambda k: R.get((M, k), {}).get('E_Ry'); conv = {k: R.get((M, k), {}).get('converged') for k in ('sub','film','comb_v1','comb_v2','comb_v1_Cl','comb_v2_Cl','sub2','nad_fcc','nad_hcp')}
    o = {'converged': conv}; A = R.get((M, 'sub'), {}).get('area_A2')
    if all(g(k) is not None for k in ('sub', 'film')) and A:
        for v in ('comb_v1', 'comb_v2'):
            if g(v) is not None:
                W = (g('sub') + g('film') - g(v)) * RY
                o['W_adh_' + v] = {'eV_per_cell': round(W, 3), 'J_per_m2': round(W / A * EV_A2_TO_J_M2, 2)}
    for v in ('comb_v1', 'comb_v2'):
        if g(v + '_Cl') is not None and g(v) is not None:
            o['E_ads_Cl_' + v] = {'vs_half_Cl2_eV': round((g(v + '_Cl') - g(v) - 0.5 * refs['Cl2']) * RY, 3)}
    if g('sub2') is not None:
        for s in ('fcc', 'hcp'):
            if g('nad_' + s) is not None:
                o['E_ads_N_' + s] = {'vs_half_N2_eV': round((g('nad_' + s) - g('sub2') - 0.5 * refs['N2']) * RY, 3),
                                    'vs_N_atom_eV': round((g('nad_' + s) - g('sub2') - refs['N_atom_quartet']) * RY, 3)}
    out[M] = o
json.dump(out, open(os.path.join(od, 'slabs_results.json'), 'w'), indent=1)
lines = ['# Slab screening results (PBE+D3, 45/360 Ry, QE; film strained to substrate lattice)\n',
         '| Substrate | W_adh v1 (J/m2) | W_adh v2 (J/m2) | E_ads(N) fcc, vs 1/2 N2 (eV) | E_ads(N) hcp (eV) | E_ads(Cl) on film v1 (eV) | all converged |', '|---|---|---|---|---|---|---|']
for M, o in out.items():
    f = lambda k, kk: o.get(k, {}).get(kk, 'n/a')
    lines.append(f"| {M} | {f('W_adh_comb_v1','J_per_m2')} | {f('W_adh_comb_v2','J_per_m2')} | {f('E_ads_N_fcc','vs_half_N2_eV')} | {f('E_ads_N_hcp','vs_half_N2_eV')} | {f('E_ads_Cl_comb_v1','vs_half_Cl2_eV')} | {all(v for k, v in o['converged'].items() if not k.endswith('_Cl'))} |")
lines += ['', 'W_adh = (E_sub + E_film_strained - E_comb)/A, positive = film binds to substrate. v1: V1 in fcc hollow, N hcp; v2: V1 hcp, N fcc; V2 above top atom.',
          'E_ads(N) = E(slab+N) - E(slab 2x2) - 1/2 E(N2); negative = N prefers to bind to the surface (N2 activation/uptake).']
open(os.path.join(od, 'slabs_results.md'), 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
