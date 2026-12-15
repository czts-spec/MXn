#!/usr/bin/env python3
"""usage: collect_solid.py RAW_DIR OUT_DIR -> formation energies of VCl2(s), VCl3(s) from V(bcc)+Cl2 for U=0 (with gas-derived corrections) and U=2 eV applied everywhere; sublimation cross-check."""
import json, glob, os, sys
H = os.path.dirname(os.path.abspath(__file__)); R0 = json.load(open(os.path.join(H, '..', 'data', 'refs.json'))); RY = R0['Ry_to_eV']; KC = 0.04336411
rd, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True); R = {}
for f in glob.glob(os.path.join(rd, '**', 'solid_*.json'), recursive=True):
    d = json.load(open(f)); R[(d['phase'], round(d.get('U', 0.0), 3))] = d
gasf = os.path.join(H, '..', '..', 'OUTPUT', 'vcl_gas', 'vcl_gas.json'); gas = json.load(open(gasf))['raw'] if os.path.exists(gasf) else {}
ECl2 = R0['Cl2']; GAS_ERR = {'VCl2': 0.623, 'VCl3': 0.302}; EXP_GAS = {'VCl3': -85.6 * KC}
out = {}; L = ['# Periodic vanadium chlorides (PBE+D3, FM, 45/360 Ry)', '', 'Delta_f E = [E(cell) - nV E(V bcc, same U) - nCl/2 E(Cl2)] / nV, eV per formula unit (0 K electronic, no ZPE).',
     'U=0: corrected = Delta_f E - gas-phase PBE error; U=2: Hubbard U=2.0 eV on V in all V-containing species (reproduces verified gas V-Cl bond energies within 0.1 eV).', '',
     '| phase | U | cell | vol/f.u. A3 | M_tot | Delta_f E | corrected (U=0 only) | converged |', '|---|---|---|---|---|---|---|---|']
for (ph, U), d in sorted(R.items()):
    if ph == 'Vbcc' or d.get('E_Ry') is None: continue
    ev = R.get(('Vbcc', U), {}).get('E_Ry', R0['V_bcc_1at'] if U == 0 else None)
    if ev is None: continue
    nV, nCl = d['nV'], d['nCl']; dfe = (d['E_Ry'] - nV * ev - nCl / 2 * ECl2) * RY / nV
    o = {'U': U, 'dfE_eV': round(dfe, 3), 'corrected_eV': round(dfe - GAS_ERR[ph], 3) if U == 0 else None, 'cellpar': d.get('cellpar'), 'vol_per_fu': round(d.get('volume_A3', 0) / nV, 2), 'M_tot': d.get('mag_total'), 'converged': d['converged'], 'fixed_cell': d.get('fixed')}
    gk = f'VCl3_M2_U{U:g}'
    if ph == 'VCl3' and gk in gas: o['sublimation_DFT_eV'] = round((gas[gk]['E_Ry'] - d['E_Ry'] / nV) * RY, 3)
    out[f'{ph}_U{U:g}'] = o; L.append(f"| {ph} | {U:g} | {d.get('cellpar')} | {o['vol_per_fu']} | {o['M_tot']} | {o['dfE_eV']} | {o['corrected_eV']} | {o['converged']} |")
L += ['', 'VCl3 sublimation implied by verified gas dHf (JPCA 2008) and the SECONDARY solid dHf (-580.7 kJ/mol): %.3f eV (cross-check only).' % (-580.7 / 96.485 * -1 + EXP_GAS['VCl3'])]
for k, o in out.items():
    if 'sublimation_DFT_eV' in o: L.append(f"{k}: DFT sublimation {o['sublimation_DFT_eV']} eV")
json.dump(out, open(os.path.join(od, 'solid_vcl.json'), 'w'), indent=1); open(os.path.join(od, 'solid_vcl.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
