#!/usr/bin/env python3
"""N-атом и TiCl2 с Mask + повтор OQMD."""
import subprocess, json, os, time

OUT = '/home/z/my-project/scripts/nist'
os.makedirs(OUT, exist_ok=True)

PAGES = {
 'Natom_gas':   'https://webbook.nist.gov/cgi/cbook.cgi?ID=C17778880&Units=SI&Mask=1',
 'TiCl2_cond':  'https://webbook.nist.gov/cgi/cbook.cgi?ID=C10049066&Units=SI&Mask=2',
 'TiCl2_gas':   'https://webbook.nist.gov/cgi/cbook.cgi?ID=C10049066&Units=SI&Mask=1',
 'oqmd_V2N':    'https://oqmd.org/materials/composition/V2N',
 'oqmd_VNCl':   'https://oqmd.org/materials/composition/VNCl',
 'oqmd_V2NCl2': 'https://oqmd.org/materials/composition/V2NCl2',
 'oqmd_TiNCl':  'https://oqmd.org/materials/composition/TiNCl',
 'oqmd_NbNCl':  'https://oqmd.org/materials/composition/NbNCl',
 'oqmd_VCl3':   'https://oqmd.org/materials/composition/VCl3',
 'oqmd_VCl2':   'https://oqmd.org/materials/composition/VCl2',
 'oqmd_TiN':    'https://oqmd.org/materials/composition/TiN',
 'oqmd_VN':     'https://oqmd.org/materials/composition/VN',
}

def run(args, timeout=120):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)

for name, url in PAGES.items():
    try:
        run(['agent-browser', 'open', url])
        time.sleep(4.0)
        t = run(['agent-browser', 'get', 'title']).stdout.strip()
        r = run(['agent-browser', 'eval', 'document.body.innerText'])
        raw = r.stdout.strip()
        try:
            txt = json.loads(raw)
        except Exception:
            txt = raw
        with open(f'{OUT}/{name}.txt', 'w') as f:
            f.write(txt)
        print(f'{name:14s} | title: {t[:50]} | {len(txt)} chars')
    except Exception as e:
        print(f'{name:14s} | ERROR: {e}')
print('DONE')
