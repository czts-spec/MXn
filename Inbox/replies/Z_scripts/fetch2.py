#!/usr/bin/env python3
"""NIST поиск по имени/формуле для VCl2, TiCl2, N-атома + страницы OQMD."""
import subprocess, json, os, time

OUT = '/home/z/my-project/scripts/nist'
os.makedirs(OUT, exist_ok=True)

PAGES = {
 'search_VCl2':   'https://webbook.nist.gov/cgi/cbook.cgi?Formula=VCl2&NoIon=on&Units=SI',
 'search_TiCl2':  'https://webbook.nist.gov/cgi/cbook.cgi?Formula=TiCl2&NoIon=on&Units=SI',
 'search_N_atom': 'https://webbook.nist.gov/cgi/cbook.cgi?Name=nitrogen+atom&Units=SI',
 'search_V2N':    'https://webbook.nist.gov/cgi/cbook.cgi?Formula=V2N&NoIon=on&Units=SI',
 'oqmd_V2N':     'https://oqmd.org/materials/composition/V2N',
 'oqmd_VN':      'https://oqmd.org/materials/composition/VN',
 'oqmd_VNCl':    'https://oqmd.org/materials/composition/VNCl',
 'oqmd_V2NCl2':  'https://oqmd.org/materials/composition/V2NCl2',
 'oqmd_TiNCl':   'https://oqmd.org/materials/composition/TiNCl',
 'oqmd_NbNCl':   'https://oqmd.org/materials/composition/NbNCl',
 'oqmd_VCl3':    'https://oqmd.org/materials/composition/VCl3',
 'oqmd_VCl2':    'https://oqmd.org/materials/composition/VCl2',
}

def run(args, timeout=120):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)

for name, url in PAGES.items():
    try:
        run(['agent-browser', 'open', url])
        time.sleep(3.0)
        t = run(['agent-browser', 'get', 'title']).stdout.strip()
        r = run(['agent-browser', 'eval', 'document.body.innerText'])
        raw = r.stdout.strip()
        try:
            txt = json.loads(raw)
        except Exception:
            txt = raw
        with open(f'{OUT}/{name}.txt', 'w') as f:
            f.write(txt)
        print(f'{name:16s} | title: {t[:60]} | {len(txt)} chars')
    except Exception as e:
        print(f'{name:16s} | ERROR: {e}')
print('DONE')
