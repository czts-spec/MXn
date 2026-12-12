#!/usr/bin/env python3
"""usage: collect_ads.py RAW_DIR OUT_DIR  -> adsorption energies at fixed sites (1/4 ML) on the V-terminated V-N-V monolayer"""
import json, glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); refs = json.load(open(os.path.join(HERE, '..', 'data', 'refs.json'))); RY = refs['Ry_to_eV']
rd, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True); R = {}
for f in glob.glob(os.path.join(rd, '**', 'ads_*.json'), recursive=True):
    d = json.load(open(f)); R[(d['lat'], d['ads'], d['site'])] = d
ref = {'Cl': 0.5 * refs['Cl2'], 'N': 0.5 * refs['N2'], 'V': refs['V_bcc_1at']}; out = {}
for lat in sorted({k[0] for k in R}):
    e0 = R.get((lat, 'none', 'none'), {}).get('E_Ry'); o = {}
    for ads in ('Cl', 'N', 'V'):
        s = {}
        for site in ('top', 'bridge', 'hollowB', 'hollowN'):
            d = R.get((lat, ads, site))
            if d and d.get('E_Ry') is not None and e0 is not None:
                s[site] = {'E_ads_eV': round((d['E_Ry'] - e0 - ref[ads]) * RY, 3), 'converged': d.get('converged')}
        if s:
            best = min(s, key=lambda k: s[k]['E_ads_eV']); hol = [s[k]['E_ads_eV'] for k in ('hollowB', 'hollowN') if k in s]
            o[ads] = {'sites': s, 'best': best}
            if 'bridge' in s and hol: o[ads]['hop_barrier_proxy_eV'] = round(s['bridge']['E_ads_eV'] - min(hol), 3)
    out[lat] = o
json.dump(out, open(os.path.join(od, 'ads_results.json'), 'w'), indent=1)
L = ['# Adsorption on V-terminated V-N-V monolayer, 2x2 cell (1/4 ML), PBE+D3, 45/360 Ry', '', 'E_ads = E(ML+X) - E(ML) - ref;  ref: 1/2 Cl2, 1/2 N2, V bcc (condensation). Negative = binds.',
     'Adsorbate xy fixed at the site, z and film relaxed. hop_barrier_proxy = E(bridge) - E(best hollow): upper-bound estimate for hopping between hollows (not a NEB).', '']
for lat, o in out.items():
    L += [f'## lattice {lat}', '', '| adsorbate | top | bridge | hollowB (above V_b) | hollowN (above N) | best | hop barrier proxy |', '|---|---|---|---|---|---|---|']
    for ads, v in o.items():
        g = lambda s: v['sites'].get(s, {}).get('E_ads_eV', 'n/a')
        L.append(f"| {ads} | {g('top')} | {g('bridge')} | {g('hollowB')} | {g('hollowN')} | {v['best']} | {v.get('hop_barrier_proxy_eV', 'n/a')} |")
    L.append('')
open(os.path.join(od, 'ads_results.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
