#!/usr/bin/env python3
"""usage: collect_solid.py RAW_DIR OUT_DIR -> formation energies of VCl2(s), VCl3(s) from V(bcc)+Cl2, gas-derived corrections, sublimation cross-check."""
import json, glob, os, sys
H = os.path.dirname(os.path.abspath(__file__)); R0 = json.load(open(os.path.join(H, '..', 'data', 'refs.json'))); RY = R0['Ry_to_eV']; KC = 0.04336411
rd, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True); R = {}
for f in glob.glob(os.path.join(rd, '**', 'solid_*.json'), recursive=True):
    d = json.load(open(f)); R[d['phase']] = d
gasf = os.path.join(H, '..', '..', 'OUTPUT', 'vcl_gas', 'vcl_gas.json'); gas = json.load(open(gasf))['raw'] if os.path.exists(gasf) else {}
EV, ECl2 = R0['V_bcc_1at'], R0['Cl2']
GAS_ERR = {'VCl2': 0.623, 'VCl3': 0.302}     # DFT - exp of gas-phase formation energy (PBE, eV), from OUTPUT/vcl_gas
EXP_GAS = {'VCl3': -85.6 * KC}                # verified (JPCA 2008)
out = {}; L = ['# Periodic vanadium chlorides (PBE+D3, FM, 45/360 Ry)', '', 'Delta_f E = [E(cell) - nV E(V bcc) - nCl/2 E(Cl2)] / nV, eV per formula unit (0 K electronic). corrected = Delta_f E - (gas-phase DFT error of the same V oxidation state).', '',
     '| phase | a,b,c, A | volume/f.u. A3 | M_tot | Delta_f E | corrected | converged |', '|---|---|---|---|---|---|---|']
for ph, d in sorted(R.items()):
    if d.get('E_Ry') is None: continue
    nV, nCl = d['nV'], d['nCl']; dfe = (d['E_Ry'] - nV * EV - nCl / 2 * ECl2) * RY / nV
    o = {'dfE_eV': round(dfe, 3), 'corrected_eV': round(dfe - GAS_ERR[ph], 3), 'cellpar': d.get('cellpar'), 'vol_per_fu': round(d.get('volume_A3', 0) / nV, 2), 'M_tot': d.get('mag_total'), 'converged': d['converged']}
    if ph == 'VCl3' and 'VCl3_M2_U0' in gas:
        egas = gas['VCl3_M2_U0']['E_Ry']; sub = (egas - d['E_Ry'] / nV) * RY; o['sublimation_DFT_eV'] = round(sub, 3)
        o['sublimation_from_exp_eV'] = {'dHf_gas_verified': round(EXP_GAS['VCl3'], 3), 'dHf_solid_secondary_-580.7kJ/mol': round(-580.7 / 96.485, 3), 'implied': round(-580.7 / 96.485 * -1 + EXP_GAS['VCl3'], 3)}
    out[ph] = o; L.append(f"| {ph} | {d.get('cellpar')} | {o['vol_per_fu']} | {o['M_tot']} | {o['dfE_eV']} | {o['corrected_eV']} | {o['converged']} |")
for ph, o in out.items():
    if 'sublimation_DFT_eV' in o: L += ['', f"VCl3 sublimation energy: DFT {o['sublimation_DFT_eV']} eV; implied by verified gas dHf and SECONDARY solid dHf: {o['sublimation_from_exp_eV']['implied']} eV (cross-check only)."]
json.dump(out, open(os.path.join(od, 'solid_vcl.json'), 'w'), indent=1); open(os.path.join(od, 'solid_vcl.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
