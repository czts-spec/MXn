#!/usr/bin/env python3
"""usage: collect_vcl.py RAW_DIR OUT_DIR -> sequential V-Cl bond energies vs verified experiment (J. Phys. Chem. A 2008, 112, 9978; kcal/mol at 298 K)."""
import json, glob, os, sys
RY = 13.605693; KCAL = 0.04336411
EXP = {'D(V-Cl)': 102.9, 'D(ClV-Cl)': 113.5, 'D(Cl2V-Cl)': 79.8, 'D(Cl3V-Cl)': 69.5}   # kcal/mol, abstract of the paper
rd, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True); R = {}
for f in glob.glob(os.path.join(rd, '**', 'gas_*.json'), recursive=True):
    d = json.load(open(f)); R[(d['sp'], d['mag'], d['U'])] = d
def best(sp, U, pure):
    c = [(((d['E_Ry'] - (d['E_D3_Ry'] or 0.0)) if pure else d['E_Ry']), m) for (s, m, u), d in R.items() if s == sp and abs(u - U) < 1e-6 and d.get('E_Ry') is not None]
    return min(c) if c else (None, None)
out = {}; L = ['# Gas-phase V-Cl calibration (PBE, PAW, 45/360 Ry, 12 A box); lowest spin state per species', '',
     'BDE_DFT = E(fragment) + E(Cl) - E(molecule), electronic, no ZPE/thermal (expected uncertainty vs 298 K enthalpy about 0.1 eV).',
     'pure-PBE = total energy minus the D3 term printed by pw.x.', '']
for U in sorted({k[2] for k in R if k[0] == 'VCl'}):
    for pure in (True, False):
        e = {sp: best(sp, U if sp != 'Cl' else 0.0, pure) for sp in ('V', 'Cl', 'VCl', 'VCl2', 'VCl3', 'VCl4')}
        if any(v[0] is None for v in e.values()): continue
        chain = [('D(V-Cl)', 'V', 'VCl'), ('D(ClV-Cl)', 'VCl', 'VCl2'), ('D(Cl2V-Cl)', 'VCl2', 'VCl3'), ('D(Cl3V-Cl)', 'VCl3', 'VCl4')]
        key = f"U={U:g}_{'purePBE' if pure else 'withD3'}"; o = {'spins': {k: v[1] for k, v in e.items()}}; tot = 0
        L += [f'## {key}  (lowest-spin M: ' + ', '.join(f'{k}:{v[1]}' for k, v in e.items()) + ')', '', '| bond | DFT, eV | exp 298 K, eV | DFT-exp, eV |', '|---|---|---|---|']
        for name, a, b in chain:
            dft = (e[a][0] + e['Cl'][0] - e[b][0]) * RY; ex = EXP[name] * KCAL; o[name] = {'dft_eV': round(dft, 3), 'exp_eV': round(ex, 3), 'err_eV': round(dft - ex, 3)}; tot += dft - ex
            L.append(f"| {name} | {dft:.3f} | {ex:.3f} | {dft - ex:+.3f} |")
        o['sum_err_eV'] = round(tot, 3); L += [f'| sum (atomization of VCl4) | {sum(o[n]["dft_eV"] for n, _, _ in chain):.3f} | {sum(o[n]["exp_eV"] for n, _, _ in chain):.3f} | {tot:+.3f} |', '']; out[key] = o
L += ['## total energies (Ry) per spin state', '', '| species | M | U | E (Ry) | D3 (Ry) | converged |', '|---|---|---|---|---|---|']
for (sp, m, u), d in sorted(R.items()): L.append(f"| {sp} | {m} | {u:g} | {d.get('E_Ry')} | {d.get('E_D3_Ry')} | {d.get('converged')} |")
json.dump({'calibration': out, 'raw': {f'{k[0]}_M{k[1]}_U{k[2]:g}': v for k, v in R.items()}}, open(os.path.join(od, 'vcl_gas.json'), 'w'), indent=1)
open(os.path.join(od, 'vcl_gas.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[:40]))
