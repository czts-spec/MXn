#!/usr/bin/env python3
"""usage: collect_nslab.py RAW_DIR OUT_DIR -> formation energies of V_{n+1}N_n T2 slabs vs bulk VN + V(bcc) + T2 gas; V-rich and N-rich limits; increment per added VN pair."""
import json, glob, os, sys
H = os.path.dirname(os.path.abspath(__file__)); R0 = json.load(open(os.path.join(H, '..', 'data', 'refs.json'))); RY = R0['Ry_to_eV']
rd, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True); R = {}
for f in glob.glob(os.path.join(rd, '**', 'nslab_*.json'), recursive=True):
    d = json.load(open(f)); R[(d['n'], d['T'])] = d
EVN, EV = R0['VN_rocksalt_2at'], R0['V_bcc_1at']; T2 = {'Cl': R0['Cl2'], 'F': R0['F2'], 'O': R0['O2_triplet']}
dHf_VN = (EVN - EV - 0.5 * R0['N2']) * RY          # formation energy of VN, negative
out = {}
for (n, T), d in sorted(R.items()):
    if d.get('E_Ry') is None: continue
    base = d['E_Ry'] - n * EVN - EV - (0 if T == 'none' else T2[T])
    out[f'n{n}_{T}'] = {'a_A': d.get('a_final'), 'converged': d.get('converged'), 'Delta_Vrich_eV': round(base * RY, 3), 'Delta_Nrich_eV': round(base * RY - dHf_VN, 3)}
for T in ('none', 'Cl', 'F', 'O'):
    ks = sorted(n for (n, t) in R if t == T and R[(n, t)].get('E_Ry') is not None)
    for n in ks:
        if n + 1 in ks: out[f'n{n}_{T}']['increment_to_n+1_eV'] = round((R[(n + 1, T)]['E_Ry'] - R[(n, T)]['E_Ry'] - EVN) * RY, 3)
json.dump(out, open(os.path.join(od, 'nslab_results.json'), 'w'), indent=1)
L = ['# Free-standing V(n+1)N(n)T2 slabs, in-plane relaxed, PBE+D3 45/360', '',
     'Delta = E(slab) - n E(VN bulk) - E(V bcc) - E(T2 gas)  [eV per 2D cell]; Vrich = mu_V of bulk V, Nrich = mu_V lowered by |dHf(VN)| (mu_N of N2 gas).',
     'increment = E(n+1)-E(n)-E(VN): extra energy of adding one VN pair relative to bulk VN (-> 0 for thick slabs, quantum-size/strain signal).', '',
     '| n | T | a, A | Delta V-rich | Delta N-rich | increment to n+1 | conv |', '|---|---|---|---|---|---|---|']
for k, v in out.items():
    n, T = k[1:].split('_'); L.append(f"| {n} | {T} | {v['a_A'] and round(v['a_A'], 3)} | {v['Delta_Vrich_eV']} | {v['Delta_Nrich_eV']} | {v.get('increment_to_n+1_eV', '')} | {v['converged']} |")
open(os.path.join(od, 'nslab_results.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
